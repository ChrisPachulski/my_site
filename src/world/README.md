# The room

The 3D room behind the page: a rotunda with a station for each section of the site, built in
plain three.js (0.187), no scene framework. The page stays the product. Every word is still in
the prerendered DOM. The canvas is `aria-hidden` decoration, plus an opt-in walk mode. If
anything here fails, the page falls back to the site as it was.

The build was specified in `SPEC.md` and its gates measured in `implementation-notes.md`. Both
sit at the repo root and are ignored by git, so the numbers that matter are copied into Budgets
below. This file describes what is in the code.

## Files

| File | What it does |
|---|---|
| `src/components/World.jsx` | The only React surface. Decides what the visitor gets, mounts the canvas or the still, sets `data-world` on `<html>`, feeds scroll, mode and bridge state to the engine, and loads walk mode on request. |
| `src/world/engine.js` | The runtime: the renderer, the scene for the register on screen (night or day; the other is built when the visitor reaches for the switch, or at a switch), frames drawn on demand, the document camera, tweens, the halo breath, resize, visibility, context loss, disposal. Its header lists the API. |
| `src/world/bridge.js` | Page to room. In the main bundle, with no dependencies; with no room it is a no-op store. |
| `src/world/content.js` | The site's content (`src/content/`, the post catalog, the duelling table's cards) in the shape the stations take. Its checks (and `LIMITS`, what the room can hold) throw one Error naming every problem before any station builds. Plain node can import it. |
| `src/world/rig.js` | The only module that imports `three`. Colour, fonts, stone and lit materials, canvas signs and text (`canvasTex`, `redraw`, `resFor`, `inkGlow`), `loadModel`. Stations get it as `ctx.rig`. |
| `src/world/palette.js` | Both registers' colours as CSS strings. The page tokens and accents are copied from `src/styles.css`; the stone, sky and light tones are the room's own. |
| `src/world/shell.js`, `pantheon.js` | The room itself: floor, wall, bays, gallery slab and stair, dome and oculus, the inscriptions. Also `anchors()` (where each station stands) and `SLOTS`. |
| `src/world/order.js`, `mould.js` | The order over all of it, pilasters to cornice, attic, vaults, stair and rails, and the mouldings it is run from (see [The order](#the-order)). |
| `src/world/openings.js` | What `openings.glb` holds, set down: the slits' windows and what is seen through them, the door's passage, the gallery's underside. A lazy chunk. |
| `src/world/marble.js`, `bronze.js` | The order's second stone and its metal. |
| `src/world/paving.js`, `mirror.js` | The floor: its coloured stones, what shades it, and what its polish gives back (see [Stone, floor and light](#stone-floor-and-light)). A chunk of its own, loaded with the room's fonts. |
| `src/world/shade.js`, `shade.webp`, `bounce-day.webp`, `bounce-night.webp`, `scripts/bake-room-light.mjs` | The room's soft light, worked out from its own geometry, and the script that does it (see [Stone, floor and light](#stone-floor-and-light)). |
| `src/world/stone.webp`, `scripts/room-stone-maps.py` | The four stone maps every surface of the room reads, and the script that makes them from CC0 scans. |
| `src/world/floor.webp`, `scripts/room-floor-maps.py` | The floor's own four maps (veins in a net, veins in a run, crystals, wear), and the script that draws them from numbers. |
| `src/world/dome.js` | The dome's age: lifts, streaks, patches and soot, over the dome and the ring at the oculus. In the floor's chunk. |
| `src/world/sky.js`, `lights.js`, `glow.js` | The sky through the oculus and slits, the lights per mode (one hero light per station, one that lights each bay's own stone, and the oculus's), selective bloom. |
| `src/world/stations/` | One module per station; `index.js` imports them all and checks the contract. `_cardface.js` draws the site's card (face and back) for the card, contact and table stations; `_made.js` gives the furniture its material, models and shade ([Modelled props](#modelled-props)). |
| `src/world/world.css` | The page over the room: the split layout, the scrims, the hand-over of the page's hero and contact cards to the room's. Loaded with the page. |
| `src/world/walk.js` | Walk mode's controller, its own chunk. |
| `src/components/WalkHud.jsx`, `src/world/walk.css` | Walk mode's page side: the entry control, the HUD, the docked panel. The seam between them and `walk.js` is written at the top of `walk.css`. |
| `src/components/ghostmatch/table-state.js` | The match as the duelling table shows it, emitted by GhostMatch over the bridge. |
| `src/world/village/` | The walled town outside the south door, walk mode's alone and a chunk of its own (see [The village](#the-village)). |
| `src/world/doorway.js`, `scripts/render-door-stills.mjs` | What the south door shows before walk mode, and the script that draws its two stills (see [The door and the oculus](#the-door-and-the-oculus)). A lazy chunk. |
| `src/world/flight.js` | What crosses the oculus at each switch of the register. A lazy chunk. |
| `world-models/`, `scripts/build-world-models.mjs` | The modelled props: one script per prop, Blender's (`.py`) or node's (`.mjs`), built to `public/world/models/<prop>.glb`. |
| `scripts/render-world-stills.mjs` | Renders the fallback stills to `public/world/`. |
| `scripts/check-world-content.mjs` | Runs `content.js`'s checks first in `npm run build`; content that would not fit fails the build. |

## What a visitor gets

`World.jsx` decides once WebGL2 has been probed, and again when the viewport or a preference
changes:

| `data-world` | When | What shows |
|---|---|---|
| `live` | WebGL2 without a major performance caveat, a viewport at least 1040 px wide, a fine pointer, no reduced-motion preference | The real-time room. Its chunks (three, the engine, the stations) are mounted only now, after hydration; the head guess has usually preloaded them. |
| `still` | A smaller or coarse-pointer screen, reduced motion, or WebGL2 only in software | One prerendered frame of the room (`public/world/room-<night\|day>-<landscape\|portrait>.webp`) at 60% under a full 86% scrim. The layout is unchanged. |
| absent | No WebGL2, forced colours, or no JavaScript | The page as it was. `world.css` does nothing. |

The server render and the first client render never contain the room, because `App` mounts
`World` lazily after hydration. Anything that fails sends the visitor to the page as it was:
the chunk, the context, a shader, a frame, or a station's `update`. `data-world` is cleared,
the canvas unmounts, and one `console.warn` is logged. A lost WebGL context is restored by the
engine. `world.css` is screen-only and off in print and forced colours.

- Loading: when the head guess below says yes, it also preloads the room's chunks (World, engine,
  three, GLTFLoader, WalkHud and its CSS) and every model at low priority, beside the page's own
  JS. In a build the models are the gzipped copies under `assets/models` (see below). The engine
  starts every model at once (`rig.warmModels`) before the first register is built, so it does
  not depend on the preload. If World's chunk fails to load, `App.jsx` takes the split away
  itself, keeping the visitor's place.

At 1040 px and up, where the room will run, each home section takes the hero's split. The
layout does not wait for the room: a script in the page's head (`vite.config.js`,
`SPLIT_GUESS`) shares the live media query in `eligibility.js` with `World.jsx`, repeats its WebGL2 probe and sets `data-world-split`
on `<html>` before the first paint. `World.jsx` removes it, keeping the visitor's place, when
the room is not to run or fails. The document sits in a column on one side, over a side
scrim, and the station is on the other side:

- document on the left: hero, skills, projects, writing
- document on the right: about, MTGBAN, resume, contact

The scrims are 72% of the page colour on document sides at night and 86% on the hero. By day
every scrim is 92%, and the header bar is 97% in both registers. A live window narrower than
1040 px keeps the page as it was, over a full scrim.

## The order

After the Pantheon: a pilaster of the Corinthian order either side of every bay and of the door, on a pedestal that runs round
the piers as their plinth; an entablature over it that runs on as a string course and carries the bay's label in its frieze; an
attic of narrow piers, panels and windows with bronze gratings that climbs with the gallery; the great entablature under the
dome, with the inscription in its frieze. Each bay has a coffered vault on a segmental arch over an impost, closed by a lunette. The
door's reveal is panelled and its head coffered, and past a bronze casing the passage out to the town is lined with the same stone, its
bronze leaves folded back against it. The slits are glazed in bronze bars.

- **Proportions** (metres). Shaft 0.44 wide (D); pedestal 0.42; base 0.24, 0.55 D; capital 0.51, 1.16 D; seven flutes, each three
  times its fillet. Entablature 0.62. Attic 4.96 to 9.24. Vault: span 5, rise 1.05, 7 by 4 coffers. Everything keeps the clear 5 x 4.2
  opening of the bays and the door.
- **A moulding is a profile**: a line of points, straight pieces and quarter rounds, written at the top of `order.js` as (out, up) in steps of
  5 mm, the smallest thing seen from where a visitor stands (`profile` in `mould.js` says how to read one). `mould.js`
  runs it round the drum (`ring`), along a course with its returns (`course`), round a panel (`frame`) or a disc (`disc`), on a surface that is
  flat (`plane`), the drum's (`drum`), an arch's or a disc's (`arch`) or a vault's (`vault`). Its shade is worked out once from the profile itself, by rays across the line.
- **What is modelled** is one file of objects from each of two scripts, over the shared shapes in `world-models/room/_carve.py`: `order.py` (the pilaster's foot,
  shaft and capital, rosettes, the scrolls under the treads, the newel, the wall rail's brackets and ends) and `fittings.py` (the gallery's consoles, the corbels
  under the signs, and the rail's castings: posts, the knots where its bars cross, the clasps on them, the low rail's feet, the socket in the newel, the pine cone). It comes with the props' load; without it the walls stand plain
  between the mouldings, and nothing else changes. Its pedestal is the plinth's profile over again: change both.
- **A plainer twin.** A part with a `<part>-far` beside it (capital, rosette) is drawn by that one past 9 m (`FAR`): both lie in one mesh, and it picks its
  range as it is drawn, by the distance to the mesh's middle.
- **The bronze** (`bronze.js`) goes dark where a casting is closed in and bright where it is rubbed: a cast part's green is its shade less how much of an
  arris it is, and a face that looks up is worn too. A lamp's glint on it is held down, more so at night, or one post stands white among brown ones.
- **What is cast is one mesh** for a ramp of the gallery and two for the stair (`cut`): what has a plainer twin, with the clasps, which are not drawn past `FAR`
  (`FAR_CAST` on the gallery), and what is drawn at any distance.
- **The stair is worn**: `treadWear` in `shell.js` hollows each tread by 16 to 28 mm, and the nosing over it goes down with it. Its stone keeps the five reads of
  a soft shadow still (`still`), where three turns them by a noise that shows as a weave on a wide flat tread.
- **`openings.glb`** is drawn by `world-models/room/openings.mjs` in node, with `mould.js` and the room's own measures (through Vite), so the page fetches
  its shapes and none of the code that makes them. A mesh is named `<group>-<material>-<set>`, a set being the turns it stands at (`openings.js`).
  Build it again after a change to `ROOM` or to a profile it repeats (its pedestal is order.js's).
- **The passage is out of the sun's shadow map**, so nothing would shade it: its normals have the sun's part taken out (`lee`). Its floor is the room's own paving, laid in `openings.js` in place of the model's `sill` pieces, and the paving's shader puts it out of the sun past z 14.4.
- **The slits by day** look on a painted country, worked out in the glass's shader and moved by where the visitor stands; after hours the glass is clear on the aurora.
- **The walk reads this geometry** (`walk.js`, bodies from 0.3 to 1.85 m): a moulding that stands out into the room between those heights takes 5 cm off where a visitor can stand.
  The plinths that run on past the bays' mouths are lower than that, and the stair's balustrade is `offPath`.
- **Repeats** (a bay, a pier, an eighth of the cornice, a landing with its ramp) are made once and set round as meshes of one geometry, so a
  view draws only those it sees. The whole of it is built once and kept for both registers (under 50 ms); a register brings its own materials.
- **The education bay's entablature** is cut under the stair that passes over it (`cap` in `order.js`), as the lintel was.
- **Windows** in the attic are cut through the wall by `shell.js` where `windows(bearing)` in `order.js` says.
- **`fine(material)`** goes round every material the order is drawn in. A moulding across the room is thinner than a pixel, and the
  shade and normal carried on past such a triangle's corners came out as dots of black and white along every line; read at the
  covered part of the pixel (`centroid`), they do not.
- **By day the sun finds every gap.** A ring's chords are not the dome's: a profile that closes against the wall or the dome ends
  behind it (a negative "out"), or a row of bright specks shows on the floor.

## The document camera

`engine.SECTIONS` maps each page section to the station whose `doc` camera is its pose. `railAt()` in
`World.jsx` turns native scroll into a place on that rail: a whole number while a section
holds the screen, a fraction while the next one rises into view. There is no scroll-jacking or
snapping. Each end is fitted to the screen as it is (Phase 8), and the engine owns the path between
them and when the camera is on it (Phase 7):

- **Fit** (`fit()` in `engine.js`; Phase 8). Each station declares a `subject`, a box (or several)
  in its own frame round the props that carry its section, beside its `cams`. `World.jsx`
  measures the room side of the screen per section, `regionsAt()`:
  - the viewport less the nav, and less the section's column and its scrim's short fade (the
    solid scrim, `--world-solid`, stops at the column's edge and `--world-fade`, 48 to 120 px over six eased stops, ends
    it, so the room's side is everything beside the fade at any width and no prop sits under it);
  - for the match, the part left of its dock;
  - then it passes these to `engine.setRegions()` on every scroll frame (a no-op unless they changed).

  From the `doc` pose's own place, the camera looks at the subject's centre. The focal length is
  set so the subject's projected box fills 84% of the region on its tighter axis, and a lens shift
  (`setViewOffset`) puts the box's centre on the region's centre. A shifted lens keeps the camera's
  place and the subject's perspective, so the composition follows the column's side and the
  screen's aspect without moving the camera into anything.
  - The field is held between 12 and 96 degrees.
  - Without the split layout (under 1040 px) there are no regions, and the authored pose stands.
  - The fit is redone on a resize, a register switch, or a change of region. Moves interpolate the
    shift and the field with the aim.
  - `storyboard/qa-rail.mjs framing` measures the result from the live camera and the page.

- **Path** (`travel()` in `engine.js`). Each move draws back, turns and goes in. The position runs
  on a spline through two pulled-back knots, each 4 m behind its end pose, kept 5.5 to 8.5 m from
  the centre and 0.8 m higher, so the middle of a move stands in the open floor and looks across the
  room rather than along a wall. The heading turns from the first station to the next over the
  middle of the move, the short way unless the two are more than 150 degrees apart, in which case it
  turns the way the camera travels. The fov widens by up to 8 degrees mid-move. `MOVES` overrides
  this per move where the defaults framed a pier, the stair or the card's back (about to skills,
  skills to feature, writing to contact).
- **Follow.** The rail chases the scroll position with a critically damped follow (`FOLLOW_S`
  0.18 s, no overshoot), capped per move so the camera never passes 60 m/s or 600 degrees a
  second on that move's fastest stretch (`CAM_MAX`): a fast wheel drags the camera through the
  room at a pace the eye can follow, rather than letting it skip. It stops requesting frames once
  it is within `SETTLED` of the scroll position.
- **Jump.** A nav link, a hash link, or the page moving more than `JUMP_GAP` (1.2) sections at
  once while the camera is at rest is one direct move from where the camera is to the target's
  pose, 0.9 to 1.7 s by distance and turn, without the stations in between. If the page keeps
  moving, the jump's end follows it, and a lock keeps the jump's way round from flipping. `World.jsx` catches the click and calls
  `engine.jump(i)`, then ignores the smooth scroll's own scroll events until it lands.
- **No pops.** A docHide sign wants to change once the camera is leaving its station or arriving
  at it: the rail is within a section of the sign, and so is the end of the move under way. The
  change is made out of the frame, or from a third of the way into the move under way. One still
  waiting when a move ends is made on the next move's first frame. It falls to rest only when the
  camera never got that far. The light pool fades a leaving light out over 200 ms, then the next
  one in, slot by slot.
- **Probe.** In development only, `engine.probe` (and `window.__world`) gives `poseAt(t)` (with the
  lens shift), `jumpPose`, `poseOf('edu'|'table')`, `subjects()`, `lens()` (the projection's off-axis terms: 0 in
  walk mode) and `state()`;
  `storyboard/qa-rail.mjs` uses it for the gates.

Two state-driven moves override the rail, each eased over 600 ms on the same path:

- resume `view: 'education'` moves the resume section's camera to the education bay (`education.cams.doc`, fitted
  to the resume section's region);
- the GhostMatch match open on the page holds the table's `doc` camera (fitted to the room left of the
  match's dock) until it closes.

When the other register is ready (the visitor reached for the switch first), the mode switch (Office hours / After hours) is one circular wipe from the switch across the page and the room (`modeWipe.js`, a `world:wipe` event). Otherwise it crossfades the room, from a held frame of the
outgoing register, on the page's own colour transition. One register is in memory, and the other
only while a switch is likely:
- The pointer coming onto the switch or moving over it, a press or a touch on it, keyboard focus in
  it, or a key there (`World.jsx`, `engine.prepare()`) builds the other register then, between the
  page's frames, so a click finds it ready and the room's fade starts with the page's transition.
- It is kept until 10 s (`HOLD_MS`) after the last of these, and so is the register a switch left
  behind, for a visitor who switches back. Then it is freed.
- A switch with no warning (a click with no pointer, another tab) builds the register at the
  switch, under the held frame, also between the page's frames.

A freed register's shader programs are kept, so a register built again compiles almost nothing
(see [Budgets](#budgets) for both).

Frames are drawn only on input (scroll, resize, a mode change, a bridge change, a tween). The
one exception is the halo breath: the wall's violet slot and, by night, the card's aura, a
colour-only sine with a 7 s period, drawn at 10 fps while the tab is visible and the canvas is
on screen.

A page nobody has touched for a minute sleeps (`SLEEP_S` in `engine.js`; 0 turns it off): no
pointer, key, wheel, scroll or window focus, and no step in walk mode. The breath, the town's people
and its water stop where they are and nothing is drawn; the next touch sets them going from that
point (`engine.asleep()`, `engine.slept()`), so nothing jumps.

## The station contract

A station is a module in `src/world/stations/` that exports:

- `id`: the same as its key in `stations/index.js`.
- `build(ctx)`: returns a `THREE.Group`, or a promise of one; the engine awaits it. The group is
  built in the station's local frame, and the engine places it at the station's anchor
  (`shell.anchors()`). For a bay, that frame has the mouth's centre on the floor at the origin, the
  bay running back to z = -3.5, and the visitor at +z. The card, the resume station (graph and gallery) and the sky use the
  world frame.
- `cams`: `walk` and `close` are required (`index.js` checks). Two others matter:
  - `doc` is required for a station on the document rail. It is also the education bay's pose
    for the resume section's Education view and the table's pose while a match is open.
  - `doc-day` replaces `doc` by day.

  Each camera is `{ pos, look, fov }`, and the engine reads only those three. The `side`,
  `hide` and `mode` keys some cameras carry are notes from the storyboard. Walk mode also reads
  `table.cams.seat`.
- `notes`: `see`, `input`, `modelled`, `content`, `fallback` in plain words. Nothing reads it at run time.
  `notes.input` is the binding description of what the station's inputs do.
- `hero` (optional): replaces the station's default hero light in `lights.js`. The engine
  reads it straight after `build`.
- `subject` (optional): what the `doc` camera fits to the room side of the screen (Phase 8).
  It is a box `{ min, max }`, or an array of boxes, given in the same frame as `build`'s group:
  - the station's local frame for a bay;
  - the world frame for the card and the resume station's sign.

  Several boxes fit the union of their corners. They are for props apart from each other, or along
  a curve, where one box would be mostly the empty space between them.
  - **Box the props, not the bay.** The box is round the things that carry the section (the book,
    the cabinet, the balance, the pictures, the graph, the sheet), tight to them. The floor, the
    walls and the depth between the mouth and the back wall are not the subject: a box round them is filled to 84% instead, and on
    a wide screen the props become a fifth of the room's side with their type under 8 px at 2560.
  - **Who reads it.** When a room is built, `engine.js` (`buildRoom`) turns it into world
    corners. `fit()` then aims the `doc` pose at their centre and sets the focal length and lens
    shift from the region `World.jsx` measures. `storyboard/qa-rail.mjs framing` reads the same
    corners through `probe.subjects()`.
  - **Which stations.** A station on the document rail declares one, and so do education and
    the table (their `doc` poses are the Education view and the match's hold).
  - **Without one**, the authored `doc` pose stands unfitted.

`ctx` is `{ THREE, rig, palette, mode, content, state, landings, anchor, asset, texture, tween,
shell: { parts } }`:

- `mode` is `'night'` or `'day'`.
- `state` is the whole bridge snapshot at build, keyed by station.
- `asset(path)` resolves a `public/` path against the site's base URL.
- `texture(url)` loads an sRGB texture that the build waits for.

Text is never put in a model: every word is drawn on a canvas texture from `content`, in the
site's own type families (`rig.font`).

**`group.userData.stopUpdates()`.** Optional cleanup before the engine disposes a room’s textures. Cancel delayed updates and invalidate in-flight loads here, as the projects and writing stations do.

**`group.userData.update(state)`.** The engine calls it with one argument, the station's own
bridge state:

- It is called on every change, and with the current snapshot right after a register is built
  or switched in (a mode switch, a context restore).
- The education station takes the resume state. Sky takes nothing. The table takes the match
  state from GhostMatch.
- The same state twice must not restart a move.
- A throw from `update` drops the visitor to the page as it was.

**`ctx.tween(ms, step)`**, which returns `cancel`:

- `step(k)` runs once per animation frame, before the frame is drawn, with `k` rising from 0
  to 1 on an ease-out cubic. The last call is `step(1)`, unless `cancel()` came first; then
  the value stays where it was.
- Frames are requested only while a tween runs.
- While a register is being built, or its snapshot applied, and for `ms <= 0`, the tween lands
  at once: `step(1)` is called synchronously and `cancel` is a no-op. So calling it from
  `build` is safe.
- Stations use 180 to 320 ms.

**`object.userData.docHide = true`** hides that object while the document camera is on the
station, where the page sets the same words beside the frame. About (the headline page), skills
(the headline over the cabinet) and resume (the gallery plaques' faces and the frieze over the
door) use it.

## The bridge

`src/world/bridge.js`:

- `emit(station, patch)` merges a patch into that station's state and notifies subscribers only
  on a real change.
- `subscribe(fn)` returns an unsubscribe.
- `snapshot()` returns a copy of everything.
- `hover(station, key, value)` gives a control the four handlers that make focus count as hover.
- `isLive` and `watchLive` let a component know whether the live room is up.

The canvas stays `pointer-events: none` in document mode: the page's own controls are the inputs.

| Station | State the page emits | Emitted by | What the room does |
|---|---|---|---|
| card | `flipped`, `tilt {x, y}` each -1..1; `eye {x, y, z}` or null | the hero card; `eye` from walk mode's controller alone | turns over; leans toward the pointer; in walk mode turns to the eye and sizes itself by its distance |
| about | `fact` (row index or null) | the About fact rows | lifts that row on the grimoire |
| skills | `row` (index or null) | the skills proof grid | lights that cubby of the proof cabinet, brings its objects forward and steps the other five back |
| engine | `step` (index or null) | the MTGBAN pipeline nodes | the beam tips toward the pointed step, from nearly level at step 0 to its rest tilt at the last, and settles (`stations/engine.js`) |
| projects | `category`, `hover`, `open` (project id or null) | the project tabs and case cards | hangs a case study's pictures on the exhibit wall: the open one, else the one the pointer rests on, else the first of the category; the lights go down on the old pictures and up on the new |
| resume | `view` ('experience' or 'education'), `commit` (hash or null) | the resume tabs and commit cards | lights that commit's row on the sign over the door (HEAD when none) and its plaque on the gallery; the Education view moves the camera to the education bay, whose plaques light by the same `commit` |
| writing | `hover` (post slug or null), `topic` (topic id or null) | the post tiles, archive rows and topic filter | sets the pointed post on the broadside once the pointer settles (a 380 ms wipe from the top); at rest the newest post, or the newest in the chosen topic |
| contact | `focus`, `sent`, `name`, `email`, `msg` (only their lengths are read) | the contact form | focus brings the card a little toward the visitor; typing warms the ring and the card's glow as the message grows; sending turns the card once, back and round to its face. What is typed is never drawn. |
| table | `{ phase, turn, life, hand, board, stack, last, open }` | GhostMatch, through `table-state.js` | shows the match: the same cards, life totals and turn as the DOM game; a match left before its end sends the table back to its staged position |

## Walk mode

Walk mode is opt-in: `src/world/walk.js` (the controller, its own chunk), `src/components/WalkHud.jsx`
and `src/world/walk.css` (the HUD, its own chunk, fetched only under the live room). A failure to
fetch either leaves the page whole. `storyboard/qa-walk.mjs` drives all of it in both registers:
24 steps by the nav and the panels, then the stair by keys and drags alone, then Q and E and the
card (see [The checks](#the-checks)).

**Entry and exit.**
- The "Walk the workshop" control shows only under `data-world="live"`. Pressing it, or a
  `#walk` URL, fetches the controller's chunk and enters.
- The page's sections fade and are made inert, and the nav stays as the HUD's top bar.
- "Read as page", Escape with no panel open, or the browser's Back leave walk mode. If the
  visitor leaves at the station whose section they entered from, the page returns to the same
  scroll position and focus. Otherwise it lands at the nearest station's section, with focus on it.

**Moving.**
- The visitor is first person at eye height 1.6 m. W A S D or the arrow keys walk, Shift runs,
  and the mouse looks. Both are herdr-world's walker's (`~/herdr-world/world/walker.js`), as the
  owner asked on 2026-12-02.
- The mouse is captured (pointer lock on the room's canvas) on entering by "Walk the workshop", on
  a click on the room, and on the first step or turn from the keyboard. Every movement turns the
  view, 0.0022 radians a pixel (`LOOK`), the pitch held to 1.2 radians either way. While it is
  captured there is no cursor: a dot marks the centre of the view, and hover, a click and F work
  from it as they do at the cursor. Escape frees it (the browser does that; the controller marks
  that Escape handled, so it does not also leave). It is freed whenever the page needs the cursor:
  a panel, the table, the docked match, a dialog, leaving, a lost focus; keys do not take it back
  while one of those is open, and a click on the room does. The mouse looks without the lock too
  (owner, 2026-12-03, on a frame whose strip said "click to look": "this sucks"): where the browser
  gives none (a `#walk` load, a panel closed by a key and a window come back to are no gesture;
  headless Chromium never), the cursor's own travel over the room turns the view at the same
  rate, the cursor hidden and the dot pointing, and the next click or step takes the lock. Only
  an Escape hands the cursor back (`handed`), until a click on the room or a step.
  `html[data-walk-look]` says which (`mouse`, `free`), and the HUD's key strip with it: "mouse
  looks / Esc frees the cursor", "click to look".
- Walking, the night room is lit to be walked (same owner note: the stair, the paving, the
  doorways and the bay signs were lost in the dark from the floor): the hemisphere fill times
  `palette.light.walkFill` (2.3) and a point light of `lantern` candela (55, reaching 13 m) carried
  0.35 m over the eye and `lanternBack` (0.9 m) behind it (at the eye itself, 40 cd burnt out any
  stone the visitor stood against), both eased in and out with walk mode's hand-over (`engine.js`, where the
  camera is placed). The document's room and the stills are as they were; by day both are off.
- The pace is herdr-world's, figure for figure (owner, 2026-12-03, "Fix the found": the open
  question was scaled or literal): rest to `WALK` (9 m/s) in 0.15 s, then a build to `JOG` (18)
  over 1.6 s while a move key stays held; Shift runs at `RUN` (30), reached at 200 m/s2 (0.15 s from
  rest). A change of move keys underway is eased over 0.05 s (`SWAY`), before the view turns it, so the mouse never lags. Until then the three were
  scaled by eye height (1.6 / 2.3, so 6.26, 12.52 and 20.87) to pass the floor at herdr-world's
  rate on screen; its eye is higher, so here the same figures look faster. A release brakes with
  a 0.02 s time constant, so a run stops in 0.6 m. The lens opens by up to 8 degrees with speed
  over `WALK`, eased over 0.12 s, and closes at rest. A stride starts at the key's press, not the
  next frame, and is walked in sub-steps of about 8 cm, so a run's 50 cm a frame never steps over
  a wall, the card's disc, the parapet or a step's edge.
- Outdoors a stair is taken at no more than `CLIMB` (3.5) m/s of height at any pace, up or down
  (`climbing`), so the eye, which trails the feet by 0.09 s, stays over its steps. A slope under 0.3 holds nobody.
- Pushing at something saves up no pace: whoever covers under 35% of a stride (`STUCK`) falls to
  `WALK` and builds from there once clear, as they do off the top of the indoor stair, and the lens
  opens by the way really covered. Sliding along a wall keeps the pace.
- Space jumps (SPEC.md, "Phase 12"; the owner asked for it here and in herdr-world, and the
  figures are the ones given to its walker): `JUMP` 7 m/s up against `GRAVITY` 20 m/s2, so 1.2 m,
  and down by `FALL` 30, 0.64 s in all, integrated exactly for any frame length (`fly`). A Space in the last 0.1 s of the
  fall (`EARLY`) jumps again on landing, and the eye dips 4 cm as it lands. One jump a press, and only while the
  mouse looks: with the cursor handed back, a panel open or a field focused, Space is the page's
  key. Walking carries on in the air; the jump is the eye over wherever the feet stand, and
  opens no new places. Under the stair the head stops short of the soffit.
- Q turns the view left and E right (SPEC.md, "Phase 8"), as herdr-world's walker does: pi
  radians a second at first (`TURN`), rising to 5 pi / 3 (`FAST_TURN`) over the first 0.3 s held
  (`TURN_UP`), so a tap is a few degrees and a quarter turn takes 0.36 s. They work standing,
  walking (W with Q walks a curve), seated, on the stair and on the gallery, and alongside the mouse.
  The turn runs on the keys' own clock (`spun`, from each event's time stamp), so a second held
  is the same turn at any frame rate. A key typed into a field, or with a panel open, is not a
  turn.
- The page's nav links glide the camera to a station along the floor, up the stair, and landing
  to landing, in 700 ms eased out (quartic), as herdr-world's glides are; so does a click on a
  station too far to act on, and sitting at the table and standing up. The view turns straight
  from where it looked to the end's on the same ease. (It used to look along the route, over 0.7
  to 4.5 s; at 700 ms that whipped round every corner at up to 19,000 degrees a second. Turned
  straight, the fastest is 1,011 degrees a second, a half turn, about herdr-world's own.)
- Collision is by footprint. On the first entry the room's triangles at body height are
  rasterized once, top down, into 5 cm grids (the floor, and the stair and gallery). Each grid
  becomes a distance field, and the visitor slides along whatever it meets.

**The stair** (SPEC.md, "Phase 7" and "Phase 11").
- The stair is climbed by keys: W toward it from the floor before its foot gets on, W carries on
  up to landing 1 and round the gallery to HEAD, and W the other way or S comes back down.
- It is a stone flight built into the wall (`shell.js`; the owner, 2026-12-03, on a frame of
  thin slabs floating off the wall with the stele across their foot: "fix these stairs"). 28
  solid steps with closed risers and a nosing stand over one smooth soffit, and the string on the
  room side is cut to them, so the flight shows its profile. The pitch is what the wall leaves:
  5.0 m in the 22 degrees between the door and the first landing, about 46 degrees.
- It is one width from the first step to the last (the owner, 2026-12-07, on a flight a metre
  wide with a fan of returned steps piled at its foot and its top steps flared to the landing:
  "just make the whole staircase wider"). Its open edge stands on the first landing's own edge
  (`ROOM.stair.edge`, `ROOM.gallery.landingInner`, 10.85 m) for all 28 steps, so the flight is
  2.1 m wide against the wall at 12.97 m. The first landing does not taper on the stair's side
  (`galleryInner`, bearings 214 to 225): the flight arrives at the slab's full width, and the
  slab, its rail and its hairline start where the flight ends. A face closes the flight's head
  from its soffit to the slab's underside. The door's pilaster takes the wall side of the lowest
  four steps.
- Both ends are open (same owner, 2026-12-03: "the problem with the stairs is the entrance and
  exit being cut off"). The foot is the flight's own first step, 2.1 m long, entered from the
  floor before it, from the door side or from the room; the top is the landing's full width. The
  education portal's entablature is laid in short lengths that stop under the flight's
  soffit (`cap` in `order.js`), so nothing stands up through the steps.
- The gallery's balustrade comes down the whole open edge to a newel at the first riser, its top
  rail 0.9 m over the nosings on the gallery rail's own line, and runs straight into the
  gallery's rail at the landing, the trace on its top rail with it; the hairline on the string
  runs from just over the floor at the foot into the slab's. The wall's handrail starts past the
  door's pilaster, returns to the wall at both ends and stands on a stub every few steps between.
  The stele stands before the flight on the room side at bearing 205, its centre
  0.91 m inside the open edge (radius 9.94).
- The stair is walked on a lane, not in the distance field alone: `lane()` reads, at every
  quarter degree from 186.5 to 217.5, the span of radius the path's grid leaves free
  (`STAIR_CLEAR`, a body turned to climb; the floor's `CLEAR` at the two ends). Its room side is
  `pathInner`: the apron before the foot (`APRON`, a metre inside the open edge, room for the
  funnel), then the open edge, which holds the visitor a hand's width off the rail. On the
  flight the span is 11.18 to 12.65 m, the flight's width less a body and the wall's mouldings; at the foot,
  beside the door's pilaster, 11.16 to 12.25 m. The balustrade and the wall's handrail are marked
  `userData.offPath` and left out of the path's grid, and stand in the floor's, so nobody walks
  through them from the room: a visitor heading at the flight's side is stopped by the string or
  the balustrade and slides along it, and where the soffit is over the head (past bearing 201)
  walks under the flight.
- Where the lane's edge jogs by more than `LANE.jog` from one row to the next (the door's
  pilaster beside the foot), the visitor is drawn across to the next row's span before going on.
- Past each end of the stair the lane opens as a funnel, a metre aside per metre along. A visitor
  on the floor before the foot, or on landing 1, who heads for the stair within 75 degrees of its
  line is caught and drawn in; turning away hands them back where they stand.
- On the lane a step goes along the stair at `STAIR_PACE` of walking pace (1.62 m/s whatever the
  walk is set to: about nine steps a second, the flight in about 3 s), and no faster for a jog or
  a run; aside only within the span, so nobody leaves the steps. The eye follows `walkY`: each
  step climbed across the middle of its going, eased. It is a function of where the visitor
  stands, so nothing is drawn at rest.
- The path's grid cuts each triangle to the band a body fills where the triangle lies, and on the
  stair halves it until that band is true to 10 cm (`pathTriangle`). Cut whole, a lintel under
  the top treads shut them.
- The glide's nodes on the stair run down the lane's middle. A glide stopped on the stair leaves
  the visitor on the lane, the eye easing from the glide's ramp onto the tread.

**The card turns to the visitor** (SPEC.md, "Phase 8").
- On every move the controller emits the eye's place as `card.eye` through the bridge (and
  `null` on leaving). `stations/card.js` turns the card and its aura about the upright to face
  it, as herdr-world's signs do (`upright.js`, `faceEye`).
- Its size follows the eye's distance part of the way: (distance / `GROW.seen`) to the power
  `GROW.power` (10.5 m, the entry stand, where the card is its built size; 0.5). So it is larger
  from the gallery (1.16 at HEAD) and smaller close up (0.55 at three metres), and on screen it
  still grows as the visitor comes nearer and shrinks as they leave. herdr-world's rule, distance
  over a set distance, kept it the same size on screen from everywhere.
- Close up it is held to `GROW.fill` (0.75) of the height of walk mode's 60 degree view, from
  about two and a half metres in, so it never swamps the visitor. `GROW.least` and `GROW.most`
  (0.2, 1.2) bound it whatever the eye.
- It grows about its foot, 0.6 m over the seal, until its centre would come down to a standing
  eye (`LEVEL`, 1.6 m). Smaller than that it stays before the visitor's face: its centre at
  `LEVEL` and `SIGHT` (6.5 cm) higher for each metre they stand off. That is about half way between a
  level gaze and the gaze the entry stand leaves a visitor who walks straight in (0.11 rad up),
  so under either the card stands clear of the nav above it and the key strip below. Tilt, the
  flip, the day card, the aura and the lights go on as before, inside the turn.
- It eases to the visitor over 700 ms on entering, follows them over 160 ms, and eases back to
  the document pose on leaving, where the stand is the identity: document mode draws the card
  exactly as it did. A look round from one spot moves nothing, so nothing is drawn at rest.
- Because the card faces whoever walks up, its footprint in the floor's grid is a disc of 0.7 m
  round its upright (`CARD_KEEP`), not the slab as built: the nearest stand is a metre away.
- The card casts the room's shadows (two spots by night, the sun by day), and the engine draws
  shadow maps on build and on change only. While the card turns to the eye, and while it eases
  home after a walk, the controller asks for the maps again with each frame, the last with the
  card at rest; a register switched in mid-walk gets one such frame too. Nothing is drawn again
  once the card stands still. (herdr-world's signs cast no shadow; this card's is the room's one.)
- By day the shell's wall, bays and door carry a back that is drawn only into the sun's shadow map
  (`shadeMat` in `shell.js`): unseen faces a quarter metre behind the ones the room shows.
  Without them the map held single thin sheets, and its bias let a sawtooth of sunlight through
  wherever another surface met one: along the stair's treads and the gallery's slab at the wall,
  and round the bays' inner edges (found looking at the stair, 2026-12-07). Walk mode's plan
  skips them, and by night they are not built.

**At a station.**
- Hover and click on a station's props drive the page's own controls and the bridge, so the
  page and the room stay one state.
- F, or a click within 7 m, opens that station's section as the docked panel; further away, a
  click glides there first. With the mouse captured, the click and F act on what the centre of
  the view is on (F falls back to the station the visitor is at). The panel is the page's own element, not a copy. Focus moves into
  it, Escape closes it, and focus returns.
- At the duelling table, the visitor sits (`table.cams.seat`) and the game opens as the panel.

**The seam.** State lives in attributes on `<html>`: `data-walk`, `data-walk-station`,
`data-walk-panel` and `data-walk-look`. Requests travel as one `walk:request` window event
(`enter`, `exit`, `close`).
The full contract is at the top of `walk.css`.

**The docked game.** Whenever the room is live, in document mode and in walk mode alike, the
open GhostMatch match docks as the panel on the right: GhostMatch sets `html[data-match="open"]`,
`walk.css` places it, and `ghostmatch.css` fits it and fades the nav and sections. At 1440 x 900
it sits at 746, 84, 662 x 724. The document camera holds the table's `doc` pose beside it while it
is open. The match keeps its own focus trap and Escape (an `aria-modal` dialog that makes the rest of
the page inert). With the still or no room, the match is the full-screen overlay it always was.

## Adding a station

1. Write `src/world/stations/<id>.js` with `id`, `build(ctx)`, `cams` (`walk`, `close`, and
   `doc` if it has a page section) and `notes`. Use `ctx.rig` for materials and text, and put
   no strings in it that the site does not already have: add them to `src/content/` and adapt
   them in `src/world/content.js`.
2. Add it to `STATIONS` in `src/world/stations/index.js`. The order there is the build order.
3. Give it a place:
   - For a bay, add it to `SLOTS` in `src/world/shell.js`. Each bay's entry is a bearing.
   - For a free station, add it to `anchors()` in the same file.
4. If it has a page section, add `{ id, station }` to `SECTIONS` in `src/world/engine.js` and the
   section's id to `SECTION_IDS` in `src/components/World.jsx`, in scroll order.
5. If its content has a capacity (places, racks, rows), add it to `LIMITS` and `check()` in
   `src/world/content.js`, and leave a note beside the array in `src/content/site.js`.
6. Draw each face once, at what its closest camera needs: `rig.sign(..., { ppm, res })` or
   `rig.canvasTex` sized with `rig.resFor`, lit with `rig.inkGlow`, never a second glow canvas
   (see [Sign textures and memory](#sign-textures-and-memory)).
7. If the page drives it, emit from the page's control with `emit` or `hover` from `bridge.js`
   (every emit from a control keyboard and screen-reader users can reach). Then add the
   station's key to `BRIDGED` in `src/world/engine.js`.
8. For walk mode, add it to `STATIONS` in `src/components/WalkHud.jsx`, and its section to
   `SECTION_STATION` in `src/world/walk.js`. If its props take hover or open a panel, also add it
   to `HOVER_KEYS` and `PANELS` in the same file.
9. Re-render the stills if the room's look from the door changed.

## Modelled props

The furniture is modelled in Blender by scripts: `world-models/<prop>.py` over the kit, `world-models/kit.py`, built to
`public/world/models/<prop>.glb`. (`world-models/README.md` describes the kit before 2026-12-23, when each prop named
`stone-<key>` materials; what is here is what holds.)

| prop | station | what it is |
|---|---|---|
| `table`, `chair` | table | an oak trestle table with brass corners; a walnut klismos chair with a leather seat, placed twice |
| `lectern`, `dogs` | about | the walnut lectern (`stand`, `desk`), the book's boards and page blocks; the shelf and the three bronze dogs |
| `cabinet` | skills | the oak case, and the `crate`, `monitor` and `pole` its counts are made of |
| `scale` | engine | the marble dais, the brass column (`base`, `front`), the `beam`, a pan in its bow (`hang`, used twice) |
| `rail` | writing | the rod, brackets, clips and lamp the sheet hangs from |
| `pedestal` | contact | the fluted marble drum and the bronze clamp under the card |
| `edu-plaque`, `resume-plaque` | education, resume | a plaque's mount, one a degree; a commit's mount, one a landing (its corbels are the order's) |
| `frame` | projects | the picture lamp over each frame (`hood`, `cap`, `arm`) |
| `stele`, `graph` | resume | the altar before the stair; the frame round the sign over the door |

- Rebuild every prop: `node scripts/build-world-models.mjs`. It checks each GLB and the budgets and exits 1 on a
  `FAILED:` line. Name props to rebuild only those; `--preview DIR` renders views. Blender comes from `BLENDER`, else the
  platform's default install.
- **One material.** `stations/_made.js` paints every prop, and what a station builds itself (`dress()`), with one
  material and one program a register. The kit bakes four numbers into each vertex (`COLOR_0`): how open the spot is, how
  much of a rubbed edge, which way the grain runs with the piece's own number, and the finish (`KIND`: stone, marble,
  dark, oak, bronze, brass, leather, paper, cloth, walnut; the same list as `KINDS` in the kit; and `carved`, for what a station runs itself: see below). The shader works out grain,
  veins, patina, wear and dirt from the spot's place in metres and `stations/made.webp`, three tiling grey maps (built by
  `world-models/materials/made_maps.py` from CC0 scans by ambientCG: Wood051, Marble012, Metal046A). No UVs, no textures in a model.
- **Wood** has its end grain (years about a heart, checks) wherever a face lies across the piece's own grain, pores along it, and pale rubbed edges. By night
  the foot glow reaches it through its own colour only, and its paint is kept off red, or the violet light makes it mauve.
- **Carved mouldings.** `moulded(THREE, geo, axis, beads, bold, band)` gives a run of moulding a gilt ornament cut by the shader (`mdCut`: beads and reels, or water
  leaves), relief and shade, for no triangles: the picture frames' two bands. `band` says how far across the moulding each corner lies.
- **Loading.** `await prop(ctx, '<prop>', glow)` gives the model's parts by name, each in its own group, or null when the
  file does not load; the station then stands plain `blocks()` in. `lit-<key>` primitives become `rig.lit` lines.
- **Shade.** `contact(ctx, parent, footprints, { y | wall, out, k, soft })` lays the shade under what stands or behind what hangs.
  Whatever stands is let a few millimetres into what it stands on.
- **Words on stone.** `inked(ctx, face, ground, w, h, y)` makes a face's words, by day, ink on a marble field. The canvas is not redrawn.
- **Small files.** The writer in the kit keeps places in 16 bits (`KHR_mesh_quantization`), codes each index as its distance
  under the next new one, and keeps a symmetric part as its half or quarter (`prop.fold(part, 'x' | 'xz')`, in the node's name);
  `prop()` undoes the last two. Another loader sees scrambled triangles.
- GLTFLoader is in its own chunk, fetched with the first model. A build gzips every GLB into
  `assets/models/<prop>-<hash>.glb.gz` (`vite.config.js`), because the host sends a .glb uncompressed; `loadModel` fetches that
  and gunzips it itself, and tries the raw file once if that fails. Dev serves the raw files.

Look at a change where a visitor stands: `node scripts/shoot-room.mjs <outdir> --url <dev server>` shoots the 17 stands in both
registers with their draw calls and triangles, and `--close` the 23 stands up against the furniture and the order's made things.

## The stills

`node scripts/render-world-stills.mjs`

Run it by hand after the room's look from the door changes; it is not part of the Netlify
build. It starts the dev server and renders the room from the door in headless Chromium, with the GPU flags this machine
needs. It writes four files to `public/world/`: `room-night-landscape.webp`,
`room-night-portrait.webp`, `room-day-landscape.webp` and `room-day-portrait.webp`, at 1600
x 900 and 780 x 1688. Each is kept under 250 kB by lowering the quality. Playwright comes from
the project if installed, else `PLAYWRIGHT_DIR`, else the global npm root. `CHROMIUM_PATH` names a
Chromium-family browser to launch when Playwright's own download is missing or a version off.

## The checks

**`scripts/check-world-content.mjs`** runs first in `npm run build`, so Netlify runs it too. It
imports `src/world/content.js`, whose `check()` holds the site's content to what the room can
show. On any problem it exits 1 and names the data, where it lives and the limit, for example:

    FAILED: the room's content does not hold together:
      EXPERIENCE (src/content/site.js) has 8 entries; the gallery has 7 landings, one commit each (fewer is fine: the lowest landings stay bare)

The capacities are `LIMITS` in `content.js`, and `src/content/site.js` has a note beside each array
that has one. A station that can absorb more or fewer entries does so instead of throwing: the
gallery takes fewer than seven commits and leaves its lowest landings bare. Before this check, a
limit was enforced only when the room built in a visitor's browser, so an edit that broke it
passed the build and removed the room for everyone.

What `LIMITS` holds, each with the file the room fixes it in:

| Key | The limit |
|---|---|
| `landings` | at most 7 entries in `EXPERIENCE`, one per gallery landing (`shell.js`); a commit's text has no length limit: its plaque wraps the role, narrows a wide line and scales the whole commit down until it fits the band the mount leaves open (`stations/resume.js`) |
| `educationPlaques` | 1 to 5 entries in `EDUCATION`, on the education bay's wall |
| `hang` | at most 9 shots a project, and at least a shot or a cover, for the exhibit wall; at most 10 projects (`projects.js`) |
| `cardType`, `cardMana` | the card's type line within 352 px; mana symbols the face has pips for: a number, U, R, W or B (`_cardface.js`) |
| `table` | every card the scripted match can put down is in `cards.js`; per side at most 6 lands, 5 permanents, a hand of 10; a stack of 8 (`table.js`) |
| `about` | "one" to "four" dachshunds in the About copy; fact keys of 10 characters or fewer; fact rows that fit the grimoire's right page at its smallest type, `FIT_MIN` (exact: the face is mono); headline about 70 and first paragraph about 600 characters (estimates) (`about.js`) |
| `skills` | 1 to `MAX_ROWS` (6) skills, one cubby each (`skills.js`) |
| `skills` (proof) | each proof figure a count or a version the cabinet can make as things, within a board's top line at its smallest type, and spans and fields within a track and a field (`skills.js`, `src/lib/skillProof.js`) |

The study and cabinet numbers are exported by those stations, which compute them from their
own geometry, and `content.js` imports them, so the check and the layout cannot drift apart. The
lines marked as estimates are ceilings with margin for proportional type that the check cannot measure.

Widths are checked only for mono text, whose advance (0.6 em for JetBrains Mono) needs no font
file. Text set in Inter Tight or Instrument Serif (the card's rules and name, the broadside's
post, the table cards' rules) is not measured: plain node has no canvas. The About page carries
character-count estimates instead, as above.
The hero card's face repeats the page's card, so an overflow there shows on the page too, and the
table cards clip at four lines.

The checks below are run by hand. They live in `storyboard/`, which is untracked and not ignored;
whether it is committed is the owner's call. The browser checks need a served build
(`npm run build`, then `npx vite preview --port 4319`) and Playwright (`PW` is the path to its
`index.mjs`). The exceptions are the stair part of `qa-walk.mjs` and all of `qa-rail.mjs`, which
read development-only hooks and so need the dev server (`npx vite --port <port>`).

- **`storyboard/qa-text.mjs`** compares the prerendered pages of two builds:
  `node storyboard/qa-text.mjs <baseline-dist> <this-dist>`. Build master and this branch each
  into their own `dist`. Per page, it prints whether the visible text is equal and how many
  opening tags differ, ignoring hashed asset names. It exits 1 if any page's text differs.
- **`storyboard/qa-linkage.mjs`** drives each of the page's controls in headless Chromium at
  1440 x 900 and screenshots the room before and after:
  - Command: `PW=<playwright index.mjs> URL=http://localhost:4319/ OUT=<dir> node storyboard/qa-linkage.mjs [night|day]`.
  - It writes `<mode>-<station>-0.png` (before) and `<mode>-<station>-1.png` (after) per check,
    and prints one JSON summary, console errors included.
  - Last run: 14 of 14 controls, both registers.
- **`storyboard/qa-walk.mjs`** drives walk mode end to end at 1440 x 900:
  - Command: `PW=<playwright index.mjs> URL=http://localhost:4319/ OUT=<dir> [EXE=<Chromium binary>] node storyboard/qa-walk.mjs [night|day]`.
  - It enters from the page, glides to each station by the nav, opens each station's panel with F
    and closes it with Escape, walks by keys, drags, exits and goes Back. It saves a frame per step
    and prints one JSON summary: the attributes on `<html>`, where focus is, the document before
    and after, and console errors.
  - It then ends with the stair gate, by keys and drags only:
    - from the entry stand up the stair to landing 1 (eye 6.6 m), along the gallery to HEAD
      (10.2 m) and back down to the floor (1.6 m);
    - three more approaches to the stair's foot, each of which must get on;
    - no frames drawn at rest on the stair beyond the floor's.
    `stair.pass` in the summary is true only if every part held.
  - It then runs the Phase 8 block in the same walk: Q and E held a second each, W with Q, "queue"
    typed into the contact form, the card's facing, size and share of the view from sixteen stands
    and from HEAD, its shadow maps drawn again while it turns and not at rest, and its document
    pose after leaving. `phase8.pass` in the summary is true only if every check held.
  - Then the pace and the mouse (`pace.pass`): W held reaches `WALK` by 0.15 s and `JOG` by
    1.75 s (within a frame), Shift gives `RUN`, a release stops within half a metre, the lens
    opens with speed and shuts at rest, the stair's flight takes as long running as walking, and
    nothing is drawn at rest after a run. Headless Chromium never grants pointer lock, so here the
    mouse looks without it: the HUD must say "mouse looks", show the dot, and 100 px of travel with
    no button held turn the view 0.22 rad. Then the collision probe (`pace.collision`): from 82 stands, 1.5 s each at `RUN` in
    30 Hz frames into the wall (head on and sliding), the card's disc, each bay's sides, the
    gallery's parapet and the stair's open edge, every sub-step checked against the walkable field
    (and the same stands at walking pace in 60 Hz frames, for comparison).
  - With `EXE`, the pointer lock (`lock.pass`) in a headed window (its focus emulated and brought
    to the front; the browser grants the lock only to a focused window): captured on entry by the
    page's control, the dot and "Esc frees the cursor" shown, a `movementX` of 1000 px turning
    the view 2.2 rad, hover and a click acting from the centre, Escape freeing the cursor without
    leaving, W capturing again, the mouse let go by a panel (and not taken back by keys while it is
    open), a click on the room capturing again, sitting at the table and leaving letting it go.
    While that runs the window holds this machine's real mouse for about twenty seconds.
  - The stair part reads where the visitor is from `window.__walk`, which only the dev server has,
    so run the whole script against `npx vite`, not a build.
  - Last run (dev server, 2026-12-02, after the herdr-world pace and mouse): 24 steps in both
    registers, nav glides arriving in 0.73 to 0.85 s (700 ms and the script's polling), focus
    returned after every panel, no console errors; `stair.pass`, `phase8.pass` and `pace.pass`
    true in both. W reached `WALK` on the first frame past 0.15 s and `JOG` by 1.77 to 1.87 s
    (headless frames of up to 150 ms, clamped at 100); a run stopped in 0.42 m; the stair's
    flight took 2.88 s walking and 2.85 s running. `lock.pass` was true in both registers; a run
    in which this machine's real mouse moved, or the window lost focus, fails it (the browser then
    refuses the lock with WrongDocumentError), so run it with the machine left alone.
  - Phase 7 run (dev server): all seven glides arrived and `stair.pass` was true, both registers.
- **`storyboard/qa-rail.mjs`** checks the document camera's rail (Phase 7) in the live room:
  - Command: `PW=<playwright index.mjs> URL=http://127.0.0.1:<port>/ OUT=<dir> [EXE=<browser binary>] node storyboard/qa-rail.mjs [night|day] [gates]`.
  - It needs the dev server: it reads `engine.probe` through `window.__world`, which a build does not have.
  - `gates` is a comma list, all by default:
    - `probe`: each move, both jumps, the education view and the table's hold at 48 samples, with
      clearance from every solid mesh (0.5 m or more) and the first surface on the line of
      sight (2 m or more over the middle 70%);
    - `wheel`: 100 px notches down the page and back, the camera per frame, the worst
      frame-to-frame change, when frames stop, and `cutsAtRest` (docHide changes made in view at
      rest, which must be 0);
    - `nav`: Home to Contact and back by the nav, as one move each, listing any station framed on the way;
    - `sheets`: nine frames per move, composed three by three into `OUT`;
    - `frametime`: frame intervals while scrolling.
  - Run `wheel`, `nav` and `frametime` headed (`EXE`, else Playwright's Chromium): headless
    Chromium ticks at 12 Hz.
  - Last run: every gate passed in both registers. Peak per-frame step was 0.98 m and 9.8 degrees,
    the camera stopped within 0.5 s of the last notch, nav moves took 1.33 to 1.36 s, and
    `cutsAtRest` was 0, including four runs at once under a load average of 21.

Lint with `npx eslint src scripts`. The baseline is 17 problems, all from before the room.

## The door and the oculus

**The town ahead of the walk.** As soon as the room is up `World.jsx` has walk mode's chunk make its
plan, fetch the town and lay its pieces at the page's idle times (`walk.prepare()`, `engine.annex(make, { ahead })`), so the door is open when the visitor comes to walk.
What holds the card is drawn for it one thing at a time, each only when nobody has touched the page for `HANDS_OFF_MS`, and none in the first moment of the
page (`still()` in `engine.js`). The shadows come after them: a question to a card that is busy holds the page's thread. The first draw of the wall, the stone, the
floor and the crowd (a material's `userData.long`) holds it a quarter to six tenths of a second each on a first visit, and nothing on the page moves meanwhile: those four go last, one at a
time, each only once nobody has touched the page for `REST_MS` and the one before has been done for as long. No program made ahead spares that draw: the browser says when
a program is linked (KHR_parallel_shader_compile, three's `compileAsync`), and the card makes its own code of it when something is first drawn. Beside a page left
alone the town stands about thirteen seconds after the room. A hand on its way to the walk button (`walk.prepare(true)`) has what is left at once: one a frame, never two
together, so that the page is seen to move between. The shadows wait for them then too (`hush()`): their meshes handed to a busy card held the page for all of them in one stop, 1.4 s. Tried and not taken: a plain
material until the real one is there (it can be told apart from any distance), and the big ones in a dozen small ones (as long again in all, and up to a millisecond a frame).
Only the register
on screen is built, again after a switch; the page does not draw it. Not for a visitor who saves data, on a slow connection or with little memory.
Who walks sooner hurries it (`engine.hurry()`), may walk into the doorway meanwhile (`ROPE` in `walk.js`: as far as the still at its end holds; a change of either needs `CELLS` in `doorway.js` looked at again, from there), and the HUD says
there that the town is on its way.

**The people at the hand-over.** The door does not wait for everybody's own body: those on the square stand there made of a coarse copy (`coarse()` in
`figures.js`, a corner every 35 mm), alive and to be asked, and get their own within a second or two of the town standing, all in one step (`fill()` in `village/index.js`). From the
doorway nobody is nearer than eighteen metres. In the still they have a layer of their own (`people` in `CELLS`), upright and where the town has them when it comes, since nobody walks before it stands.

**The door.** Once the room is up the engine fetches `doorway.js` (a chunk of its own) and one picture,
`public/world/door-<day|night>.webp`, 80 kB at most; the other register's comes when that register is built. A visitor who saves data, is on a slow line
or has little memory gets no more of the town than that until they walk; for the others its files follow (above). The passage out to the porch, with its bronze leaves, is the room's own
(`openings.glb`) and is drawn from the start. The picture is an atlas (`CELLS`): the porch's floor and the inlaid line seen flat, and the columns, the
fountain and the town behind seen from one place, `EYE`. One pane closes the passage's far end, and its shader follows
each line of sight through it to the floor, the columns' planes, the piazza or the fronts round it, and reads there what was seen
of that spot. So the columns slide over the town as the camera moves, and from `EYE` it is the town's own frame.

- **The passage is the same before the town stands and after.** Two things of the town's reached into it: three of its lamps after hours, which the engine
  burns from the start of a walk and then hands over (`PORCH` in `engine.js`; `check-door.mjs` holds them to the town's own), and the open door, by which
  the carried light goes even while it is shut (`floor.open` in `walk.js`).
- The numbers in the shader (the columns' rows, the ground 0.45 m down) are the town's plan
  (`village/plan.js`, `world-models/town/civic.py`). When the town changes, run `node scripts/render-door-stills.mjs`; when those move, change them here too.
- On the document's rail the door is in view at rest only in the resume section, from above; it passes by on the way from about to skills
  and from writing to contact.
- Entering walk mode, the still stays until the town stands behind it, then goes in 0.6 s (`place()` in `engine.js`, `DOOR_FADE_S`). Leaving, it is
  back before the town is hidden. What still differs: the polished floor's reflections, water and figures that move, and a little sharpness.

**The oculus.** At each switch of the register `flight.js` runs one crossing: a flock by day (3.6 s), the dragon after hours (5.2 s). It is fetched when
the visitor reaches for the switch. It runs on the engine's tween, so frames are asked for only while it lasts, a second switch
replaces the first one's, and there is none under reduced motion. No section's camera has the oculus itself in its frame, so the page shows
the crossing by its light: the flock is in the sun's shadow map (any tween by day redraws it), and its shadows run over the sun's disc on the floor; the
dragon dims the pool, the shaft and the stone's fill, and its shadow goes over the seal. A visitor in walk mode can look up.

A register comes up outdoors with its town or not at all, all round the rotunda (`out` in `engine.js`' `setView()`): the old picture is held till then. In the room it comes at once and its town after it. If a town cannot be built, whoever is outdoors is back in the room, before the shut door (`homeAgain()` in `walk.js`).

**Checks**: `node scripts/check-door.mjs --url <server>` (requests, one flight a switch, no frames after it, the hand-over; against a build, only the
requests), `tests/e2e/door.spec.js`, `tests/unit/door.test.mjs`; `node scripts/shoot-village.mjs <dir> --door` takes the frames to judge by eye.

## The village

Outside the south door, in walk mode only, is a walled town. First the forecourt: the Workshop's front and porch, the steps,
a piazza with a fountain, the houses round it, and people. Past it, still empty of people, are the street to the gate, a garden, an odeon,
a sheepfold, the ground round the back of the rotunda and a walk along the top of the wall (see Districts). By day it is Roman, with three dachshunds by the steps; after hours the same plan
is kept by animal folk, a wyrmling and the dragon on the roof. Its people, and many of its things, each open a piece of writing. It is `src/world/village/`, a chunk of its own that
`walk.js` fetches, with its models, the first time walk mode is entered. The page without walk mode asks for none of it; its door shows
a still of it ([The door and the oculus](#the-door-and-the-oculus)).

| File | What it does |
|---|---|
| `plan.js` | The plan as plain data: the ground, the columns, what stands in the way, the inlaid line, the cast (`CAST`), and the things that can be asked (`THINGS`). Node, the checks and the engine read the same numbers; the models are built from `world-models/town/layout.py`, and the two must agree. |
| `paint.js` | `TOWN`: what each of the town's materials is painted with, per register. `PAINT`, `GLOW` and `TUNED` are the backdrop's. The lights' colours and strengths. |
| `districts/` | The town past the forecourt, a file each district: what stands there, what stops a visitor, what they meet and what it opens. `index.js` there says what each entry is. |
| `sight.js` | What of the still geometry a frame draws: the chunks in the view and not behind a house, the nearest first, each at the level its distance asks for. |
| `index.js` | `createVillage(engine)`: builds a register's village (`build`), drives its frames, and answers what the centre of the view is on. |
| `ground.js` | Where one may stand: the clearance to the nearest solid thing, computed from the plan, the height underfoot, and the way round. No three, no DOM. |
| `posts.js` | `POSTS`: which piece of writing each figure and thing opens; `placeSign()`: where its sign stands in the view. No three, no DOM. |
| `companion.js` | What the lead dachshund and its two friends, or the wyrmling, are doing. No three, no DOM. |
| `batch.js`, `bundle.js` | `lays()`: the pieces the files lay many times (tiles, slabs, dentils, columns, leaves), written out where they stand. `makeBundle()`: a district's things joined into a few meshes, painted on their vertices, each drawn a chunk of ground at a time in one call. See What is not drawn. |
| `material.js` | The material that draws them all, compiled in a few sorts. |
| `wind.js` | What moves cloth: one gust that comes down the street and on over the piazza, and the lines the wash hangs on. Runs in the vertex shader of what stands (`material.js`); after hours at half strength, and not at all for who asked for less motion (`vlLift`, `index.js`). |
| `distance.js` | What is too far to walk to: the mountains, and by day the clouds and the air. See The distance. |
| `finish.js` | What each surface is made of, as shader source: `FINISH`, one per kind (slab, plaster, drum, wood, leaf and so on). See Surfaces. |
| `figures.js` | A figure from its model: its bones, the pose it holds, and how it moves from there. One mesh, its parts turned in the vertex shader. |
| `dragon.js` | After hours: the great dragon on the Workshop's roof, and its three young asleep on the aqueduct. How they move, and the shaders of their scales and the skin of their wings. `SHAPE` and `DRAKE` are the lines `world-models/town/` sculpts them over. |
| `flyers.js` | What flies and what roosts: bats and the garden's fireflies after hours, swallows by day, and in both the dovecote's doves and the coop's hens. They go by a clock that counts frames, so nothing jumps after a sleep; under reduced motion they stay where they are, and what was in the air is put away. |
| `sound.js` | What the town sounds like, once a visitor asks for it. See The sound. |
| `standins.js` | Plain things of the right size for a file that does not load, and for a district that is not in yet. |

**The insides.** The smithy, the tavern, the assay room, the shrine and the counting house are walked into: `interiors/` has them, and `world-models/town/interiors/README.md` is how another is made.
`interiors/index.js` is the one file of it that comes with the town, a gate that knows where the doors are. Whoever comes straight at one at a jog or a run finds it open: its leaves start 0.6 s before they are there and its room is fetched 1.6 s before, up to 24 m off (`STRAIGHT`). Else, within 14 m of one (the middle of the piazza is
26.6 m off; at a walk of 9 m/s that is 1.6 s) it imports `inside.js` and fetches the room's one file for the register on screen; the leaves swing at 12 m, once the room is there, and shut
behind a visitor 15 m off. Someone who stays further away pays for the gate and two door leaves. The light is baked into the file in three parts, one a source, which the site turns up
and down; there is one material and no lamp. Inside, with no door or window in the view, the town is not drawn, and with one it is cut to what shows through it.
Its things are worked before they are read: `verb()` in `interiors/<id>.js` answers `work` until one is done, `read` after, if it has a post. The HUD
puts the thing's own word for it by the F key (`verb` in `interiors/plan.js`: strike, pour, turn), or Work.
Its programs are made while its file is on the way: `engine.js` gives the annex `ctx.prime(root)`, which has them compiled off the thread and draws a dot with each, first over one bare corner in
the room's material, then over all that came. Before that, the frame that first showed an inside held a first visit's page for a third of a second; `node scripts/measure-interior.mjs` times it.
What comes once the town stands goes the same way before it is put in the scene: the dogs' fur (`fur.js`), and each later district's people, glows and roosting beasts (`land()` in
`index.js`). The ribbons of the fur are first drawn from 5 m off, and held a first visit's page for 0.13 to 0.23 s in the porch's mouth. `node scripts/measure-first-use.mjs` walks the
whole town twice and names every program that is made or first drawn on the way.

**Into the room and out of it.** `engine.annex(make)` has the village built into the register on screen, and
into each one built after it while walk mode is on, so a register switch, by the wipe or the crossfade, carries it as it
carries the room. `engine.annex(null)` on leaving: registers built for the page go without. A register that has one
keeps it, hidden, until it is freed. A village that fails to load or build is one `console.warn`; the door
stays shut and shows its still.

**The room does not change for it.** Its meshes cast into none of the room's shadow maps, and its lights reach nothing
inside. Seen from inside, it is drawn in the doorway and nowhere else: a drum round the room with the door cut out
of it (`blind()`) is laid into the depth buffer before the town and taken out after it, so the slit windows still show
the sky. The threshold's old apron (`door-apron`, `shell.js`) is hidden while walking, where the porch's paving lies. From
outside, the room is drawn only where the door shows it (each mesh's box against the doorway's four planes, by
`layers`), less what would be under some 16 pixels from there (`LEAST`). The backs of its bays stand 0.66 m outside the drum's wall, so this holds on every frame;
what is not shown still casts in the room's shadow maps, whose cameras see a layer more (`UNSEEN`). From inside, with the door in the
view, the room's own walls and stairs are asked for by their boxes too (`trim()`). Outdoors the card is told the visitor stands at the door:
turning it would draw those maps with every step.

**The sound.** Nothing struck that rings on is heard in the town, but for the smith's hammer. Off until the HUD's button (or M) turns it on, and remembered on the device; until then no file is asked for and no `AudioContext` made, and after that only while walking.
`sound.js` has all of it: `SOUNDS`, what each file is; `HEARD`, how loud, from how far and how often; `spotsOf()`, where, out of the plans. What moves is asked of the live thing: the dragon is heard as it breathes out,
the smith, seldom and only near the smithy, as his arm comes down, a door as it opens, the pigeons and the wyrmling where they are. The donkey is heard where it stands (the cast's figure `donkey`) and the beetle not at all; it and the hatchlings answer a hand (`gave()`, `figures.js`). The wings are the young drake's (`drake-aloft` in the scene), while it is visible. Who is not there is not heard.
A register's files are fetched when it is on screen (684 kB by day, 581 after hours); a switch fades one into the other. Indoors the town is lower and has no top; with the tab hidden, the page asleep or walk mode over it fades
and the context is suspended. A file that is missing, or a browser that refuses, is silence. The files are made by `node scripts/build-village-sounds.mjs --from <takes>`, which makes them equally loud and closes the loops
(`--check` looks at them as they are); the takes are not in the repository. `tests/unit/village-sound.test.mjs` holds files, places and behaviour together.

**The ground.** Walking has a third level, `town`, beside the floor and the path. Its clearance comes from
`ground.js`, read through the same `room()` as the grids, so sliding, jumping, running and the carried lamp are the room's own.
The floor's grid is opened through the door's reveal once the village stands, and the two hand over at z 14.3, in
the middle of it. The steps are a ramp from z 31.2 to 32.4. The nav's glides come in by the door; leaving walk mode from
outdoors is a cut, since the camera's way back runs through a wall.

**Districts.** The town is the forecourt (`plan.js`, the `town-*` models) and three districts, each by its id: `south` (the street, the gate, the
garden, the dovecote), `east` (the odeon, the aqueduct) and `west` (the fold, the back of the rotunda, the walls' walk). A district is four files,
and no other district's work touches them:

| | |
|---|---|
| `src/world/village/districts/<id>.js` | its plan: solids, heights, ways, cast, things, posts, lamps |
| `world-models/town/districts/<id>.py` | what is built there besides what `layout.py` places, and its occupants |
| `public/world/village/<id>-shell.glb`, `<id>-day.glb`, `<id>-night.glb` | its models |
| `scripts/village/<id>.mjs` | its stands to photograph, the ways walked by keys and what must stop a visitor |

To add one, add those, a line in each folder's index, a limit in `scripts/build-village-models.mjs`, and open the ground: `TOWN` in `plan.js` is how
far a visitor may go. One outside the gate needs the portcullis taken from `south.js` too.

Entering walk mode fetches the forecourt alone. The others follow at once, nearest first, and each is swapped in whole. Until then its walls and
houses are the backdrop's plain ones, and its steps, seats and blocks are drawn from its plan (`districtStandin()`), so the ground is right before the
models are. `village.settled()` resolves once all are in. A piece in the forecourt's files that stands in a district's ground is in a group named
`<group>@<id>`: it takes that district's light once it is in. Each district has its own shadow map, lamps and lamp grid; the pool lights stay on
the forecourt, so a district's lamps are drawn by the shader alone.

**The west, along the wall.** Four parts, all in `districts/west.js` and `world-models/town/districts/west.py`; `world-models/town/polish/west/` makes the things,
`west_cast.py` whoever is there:

- the fold: its keeper, seven ewes and two dachshund pups; after hours a goat, hatchlings in nests of twigs, one on the bales by the way in, and a nest of eggs where the pups' basket is by day.
  A hay barn behind it;
- the builders' yard behind the rotunda: a crane whose wheel somebody walks, a scaffold, the masons' lodge, a cart packed with a whole kit, a board of rows and columns;
- behind the taverns: washing on two lines, crates and a bundle, a well, a coop, wood and wine jars by the back doors, kitchen beds, olives coming in, a walled plot of vines;
- the wall: four towers with a guard post on each, open to the walk, fire baskets and lamps, a rail on the town's side. A brick arcade runs along its inner face (`civic.py`), and
  some of its arches have something in them: two wall fountains, four shrines, climbers, seats, cart wheels;
- the back of the rotunda: `polish/west/rotunda.py` hangs aedicules, windows, garlands and creepers on the drum that `civic.py` makes for the piazza's file.

Nine posts are kept here, and `tests/unit/village-west.test.mjs` names them. Five rules, each learnt from a check:

- the spots are written twice, in `west.js` and `west.py`, and must agree;
- people come before the flock in `cast`: the shader gives only the first ten bodies a shadow. The flock's shadow is a body hidden in each fleece (`flock_shade()`);
- `figures.js` moves bones by a person's names, so a ewe's neck is called `spine` and a hatchling's wings `upperarm`, `forearm` and `hand`;
- 56 lamps are the most a district may show, its neighbours' within reach included. The west has 54 of its own after hours: another there takes one away;
- what stands against the wall or by a tower's door is in `polish/west/wall.py` (`SPRINGS`, `SHRINES`, `WHEELS`, `SEATS`) and again in `west.js` (`FOOT`, `POSTED`);
- a bush stops a visitor by its stems, and `check-village.mjs` finds one that does not: those of the open ground are in `ground.py` (`SHRUBS`) and those at the drum's foot in
  `rotunda.py` (`foot()`), and again in `west.js` (`SHRUBS`, `PLANTED`).

`polish/west/thrift.py` rounds and thins what is made before it is packed. The files are 625 kB for both
registers and 381 (day) or 384 (night) kB gzipped, at the most the west was given. The three trees' leaves are 60 kB of it and come from `flora.py`.

**The east** (`districts/east.js`). Three places: the odeon (its building is `odeon()` in `places.py`), the water side, where the aqueduct
(`civic.py`) is tapped into a tank with four lions, a trough, a gutter and two clocks, and the yards behind the smithy, the counting house and
the bakery. What stands there besides is in files beside `east.py`:

| | |
|---|---|
| `east_stage.py` | the masks' and the muse's carving, and the list of what stands round the odeon |
| `east_water.py` | the tank, its trough and gutter, the plumber's pipes |
| `east_yards.py` | the ground, the yards' order, where the flagged way and its posts run |
| `east_cast.py` | the five who are met, by day and after hours. `SPOTS` there and `cast` in `east.js` hold the same places: change both |
| `east_parts.py` | a piece made once and laid many times (`once`), a bush, a drift of grass |
| `polish/east/` | what a visitor walks up to, a file a place: `odeon` (floor, stage, front), `scene` (the painted wall and what is on the boards), `seats`, `house` (the players' house, whose inside is `interiors/odeon.py`), `store` (their store), `clock`, `water` (lions, jets, lead, moss), `piers`, `way`, `yards`, `garden`, `backs` (the houses' long wall), `masons`, `green` (bushes), `far`; `kit` is what they share |

The district's bytes are its limit. `own()` in `east.py` passes everything it made through `polish/east/kit.py`: `spared()` thins round shapes to what their size is
worth (`fine()` keeps a carving that is looked in the face), rounds bevels by their normals (`eased()`: a bevelled block is 24 vertices, and was 96), puts what is
the same by day and at night in the shell, and makes small, seldom laid shapes in place, and lays every small box as one shared box (`crated()`); `unhidden()` drops what the ground or a wall hides; `on_lattice()` puts single things on
a grid of two millimetres, which gzip packs better. A new maker needs none of this itself. `square.facing()` turns a face by its first three corners, so a sheet of more, hollow there, can come out face down and unseen: look at it from above. Those on the seats
sit on the second row with their feet on the first: `seated()` in `east_cast.py` bends the legs for the 0.42 m between rows. Why each post
is where it is stands beside its line in `posts`.

**The south.** `south.js` says who and what is met there, and which post each opens. Its models come from `world-models/town/polish/south/`, the
street's own makers: `houses.py` (the four houses, their shops, doors, signs and what climbs them), `wares.py` (the card seller, the urn, the draper, the news, the
notices, crates and baskets, the road, and the street's mouth), `gate.py` (the gate and its watch, the toll, the dovecote that is the post) and `garden.py`. Beside
`districts/south.py`, `south_street.py` and `south_garden.py` still make what those do not name in their `GONE`, and `south_people.py` makes six people and a sleeper a
register. The boards keep the planting `places.py` gives the garden; the site has this one. What to know before changing it:
- It may show 56 lamps after hours (`LAMP_ROOM`, `material.js`), counted once those near each other are one (`together()`), and 28 to a cell of its grid: past either the last on
  the list go dark, the second without a word. `SPENT` in `polish/south/__init__.py` lists the kit's lamps it does without. The
  piazza takes a neighbour's lamp only where it reaches one of its `areas` (`FORECOURT`, `index.js`): the square, the beds beside the porch, and the back walls of the library and
  the shrine, which the posts behind them light. It shows 56 after hours, all it may: one more there puts out the farthest of its neighbours'.
- Nothing solid may stand north of z 90: a district's solids end at its bounds (`tests/unit/village.test.mjs`).
- Its footways, road and beds take their contact shade from a foot map of their own (`STREET`, `batch.js`), as the piazza's paving does from `FOOT`.
- The bytes are the limit, 1,300 kB a register, and the GLB's own index is a tenth of them: a piece laid is about 190 bytes before it has any
  shape. So a climber's flowers are laid in tufts (`tufts()`), roofs in runs of four with a tone for each (`courses()` in `buildings.py`), and a street's windows,
  shutters and posts are one of each (`keep()`). These hold for the four houses named in `STREET` there and no others.
- What is sculpted of its figures is made at a fifth of the triangles its parts ask for (`SHARE`), where the forecourt's have 0.37; what is laid goes by `people.RICH`. A thin shell (a veil, a hat) needs a coarser
  step to thin at all; a small part that comes apart is made at the forecourt's share (`bib()`), and heads at more than bodies (`fine()`).
- What climbs is one card a sprig (`sprigs()`), and so is grass: the shader finds its way over a cut-out card by the size of the piece it is in, so two cards
  merged into one piece come out as smears.
- Lanterns within 4.2 m of each other light as one, from between them (`together()`, `index.js`). One hung round a corner from another puts both lights inside the
  house. The gate's torches are lit as lamps (`lit-window`): a `lit-fire` has a halo two metres wide, which hid the flame.
- A figure's place is in `south.js` and in `AT` in `south_people.py`; `tests/unit/village-south.test.mjs` holds them together.
- `check-village.mjs` asks for the forecourt's posts. `node scripts/village/south.mjs --url <address>` asks for the south's.

**What is not drawn** (`bundle.js`, `sight.js`). A district's things are joined into one mesh for each sort of finish (`SORTS`, `finish.js`), and its triangles stand in the index by chunk: a
square of ground 6 m a side, or one tree. A frame draws of it, in one call (`WEBGL_multi_draw`; a call a run where the browser has none):
- the chunks in the view and not wholly behind a house (`HIDES`, `hides`), the nearest first and the ground last, so little is shaded twice. A house does not hide what touches it from
  nearer than 45 m: a shop's shelves and inner walls show through its arches. A box in `HIDES` is a wall that is there, with no door in it;
- of a chunk the sides that face the eye (`sided()`): the town is square to the axes, and a wall or a slope that looks away is a run of the index left out;
- each at one of five levels. A level is the same corners with those in one cell of a grid joined, 0.028 to 0.36 m wide, and what is then flat left out; it costs its index and
  nothing a visitor fetches. It is drawn from where its cell is about a pixel (`ROUGH`). Never joined: two paints, two facings, two tiles, near by two depths of shade, and a figure's two
  dyes. A strip thinner than a cell stays if it covers one (a window's bar), and a bulb keeps a cell of its own size (`LIT`);
- of a tree or a bush fewer cards from 60 m (`THIN`; sooner from up on the wall). Its cards are in an order of no meaning, so any first part of them is a thinner crown;
- a roof's tiles to 96 m and its plain slopes from there; a house's small things to there, or their boxes past it (`KIND`).

A figure is not drawn behind a house, has fewer corners the smaller it is on the screen (`FINE` and `LEAN` in `figures.js`), and past 60 m is a still likeness of itself in its district's mesh (`likeness()`). The room, through its door, goes
when a house hides the doorway, and round the back of the rotunda. A camera that `sight.js` has not seen (the stills script's) gets the whole of a bundle at its finest.

**Light.** Fragments outdoors take the engine's lights as the room's stone does, and four things more, all uniforms of
the register (`material.js`, `OPEN` in `index.js`):
- the sun: the room's own directional light at 0.66 of its strength. By night there is a moon, in this shader alone;
- a shadow map of the still geometry, 2048 square, drawn once when the register is built. Figures throw theirs as capsules,
  worked out in the shader;
- the open sky's fill, in place of most of the room's hemisphere light and environment, less where the models' bake says little
  sky is seen (under the porch, an awning, an eave);
- every lantern, fire and node of the inlaid line. They are pool lights (`engine.js`, `POINT_SLOTS`), scored so that the
  side of the door the visitor stands on comes first. What the pool is not carrying of a lantern is drawn by the
  same law in the shader, so the count of lights never changes and none goes out as the slots change hands. Lanterns that hang
  together are one light, and the shader reads only the lamps that reach the patch it is on (`lampGrid()`): 12 by 48 patches a district, in a small picture, one read a lamp.
  Every lamp a spot goes through, in reach or not, is about a tenth of a millisecond of a frame after hours; with 4 by 5 patches it went through 17 where 4 reached it.

By night light on a surface is bent under a ceiling, lower for strong colour (`BEND`, `material.js`), so what stands next to
a lantern or a fire keeps its hue and stays out of the bloom; and a lamp is nearer white on a figure than on stone.

The aurora is worked out once and read three times: `aurora.js` has its shape, `sky.js` (`paintSky()`) draws it into two pictures of the sky, a sharp one a strip at a
time and a small soft one, and the sky, the stars and the wet stone read those. Which upper windows are lit after hours is told in two places that must agree:
`NIGHT` and `BETWEEN` in `world-models/town/polish/walls.py`, which build them, and `ROWS` in `finish.js`, which lays the light of the piazza's two rows on their walls.

The sky is the room's. As the visitor comes out through the porch it opens (`sky.js`, `open`): by day the dimmed low sky
the slits need gives way to a bluer one, and the village lays its own haze and fair-weather cloud over it.

**The Workshop's porch.** Its floor, shafts and bases are the model's plain shapes; what makes them stone is `finish.js`, by where a spot is
(`plan.js`, `COLUMNS`, `ANTAE`), so it costs no triangle and no byte.
- The floor (`marble`, between the wall at z 19 and the first step at 31.2) is four rows of whole squares, 3.09 by 3.05 m, a square of porphyry and a round of
  granite turn about, in slabs with 2 mm joints. The veins, crystals and wear are the room's own floor maps (`rig.js` `FLOOR_MAPS`), which are on the
  card already.
- The shafts (`granite`) have 24 flutes turned in the shader over the model's flat strips, with round ends; the bases' rolls and hollow are turned the same way
  (`vlTilt`), and the antae and the door's case have theirs cut in a flat face, so in outline they are still blocks.
- By day two things light what stands in its shade (`material.js`): the sky by its open sides, and the sunlit strip of paving along its front.
- What it reflects is worked out (`vlPorch()`): the sixteen shafts, the wall, the door, the ceiling and the open side, not the bare sky.

**The way line.** The room's commit graph carried out of the door, over the porch and the piazza, round the fountain and down the street to a node at each
place (`plan.js`, `TRACE`: every run by its middle, 220 mm wide throughout). `wayLine()` in `index.js` draws all of it, nodes and all, the forecourt's part
with the forecourt and the street's with the south, into the piles that stand already. The models' own strips and nodes (`lit-line`, `lit-node`, from
`world-models/town/civic.py`) are left out as they load (`lineless()`).
- It is plates about 1.2 m long, a run cut into equal ones, 28 round the ring, with a square casting at each corner and wherever a branch leaves the main line.
  Each is one of many (`vVlOwn`), and `finish.js` (`brass`) cuts its joints, beads and screws from its place on itself, so a plate may lie any way round or
  stand on a riser. The ring's plates and the castings are told from the rest by how long they are.
- Its face is 6 mm over whatever it is let into (`PROUD`). Off the threshold it comes down 60 mm in a double curve over 1.6 m (`FALL`); it comes up the
  50 mm onto the street's setts in another over 0.8 m (`RISE`), since a plate up that face showed as a block's end. Up the street's east kerb, and down off the footway's end by the post, it is cast in the same curve (`cast()`),
  there on a bed of stone; the porch's steps it climbs with a plate up each face. Each stepping stone in its way (`TRACE.stones`) has a length of it let into its top. The
  ground a visitor walks on (`ground.js`) knows nothing of it.
- By day it is bronze (`vlMetal`), and so is a node's rim: darker than the paving in full sun, its tone in blotches and not in streaks along its length,
  which read as a board's grain. After hours the field between its beads is the cyan light, held in the bronze, and lights the stone beside
  it: `vlWay()` in `material.js` is how far a spot is from any of `TRACE`. Move a run there and its plates, its light and its node follow.
- The door's still and the line drawn over its threshold (`../doorway.js`, `LINE`) have its width of their own.

**The distance** (`distance.js`). The mountains, in both registers, and the day's clouds are painted once by the card when a register is built, into
panoramas laid out by bearing and height (8192 x 640 and 4096 x 1024), and a frame reads them back with one or two looks a pixel. So the clouds are
marched through and the mountains are a worn height field with its own shadows and haze, and neither costs a frame anything or a visitor a byte. Both
are looked up by the way a pixel is seen, so they stand as far off from the wall's walk as from the piazza. They are drawn after the town, over
what sky is left; the mountains' mesh stands between the near hills and the stars, which are 570 m from the eye (`sky.js`). The plain and
the near hills are the backdrop's mesh, its facets smoothed as it is loaded (`smoothed()`). The trees, hedges and farms on it and the aqueduct's run past
the walls are `detail.py`'s `hillside()`: its `country()` tells the ground's height by the backdrop's own triangles, so a change to `swell()` or
`slope()` there is made in both. The country's roads are lines the shader draws (`finish.js`, `hill`) and `detail.py`'s `off_road()` keeps free. A far
tree is one card, and half its width in metres tells the shader what it is: under 1.55 a cypress, to 2.3 scrub, to 3.25 an olive, over that a tree.
After hours the mist, the aurora's rim on the crests and three far villages' windows are painted into the same panorama; the ember's light in the pass
is added as it is read back, and breathes. The windows and road lanterns nearer by are points, listed among `town-night.glb`'s lamps as `lit-far`
(`detail.py`'s `lamps()`, whose number is the glow's width in tenths of a metre): `index.js`'s `afar()` puts them in the halos' one draw, and they light no ground.

**Surfaces.** No UVs, and one image: `detail.webp`, six small tiling maps (stone, plaster, wood, bark, ground, rock) in a grey strip, which
`index.js` unpacks three to a texture and both registers share. `world-models/town/detail_maps.py` makes it from CC0 scans. `vlMap()` lays a
map in world space, twice, at sizes that do not share a repeat. A texture unwrapped for one model stays out. A material in `paint.js` names
a finish, and `finish.js` works it out from where the spot stands in the world: courses and joints, wear, stains, relief, how rough it is and how much it mirrors. So two walls of one
paint are never alike, and only the maps add to what a visitor fetches. Rules to keep when adding one:
- a pattern fades out where a pixel covers more than it (`fine`, `mid`, `wide`), or it crawls as the visitor walks;
- a piece that is one of many knows its place on itself and a number of its own (`vVlOwn`, `vVlSeed`), which is where its shade comes from;
- a finish belongs to one sort (`SORTS`), and each sort is a program and a draw call a district. With all of them in one program every surface was a quarter to a half dearer, whichever it was:
  a new finish goes in the smallest sort that will have it, and only `floor` and `stone` can mirror;
- a map's slope goes in `vlRise`, not in `hgt`: a height read by `dFdx` has one slope for every four pixels, and shows as blocks close to;
- noise is read from a table of random numbers the card draws once (`randoms()`); worked out in the shader it doubled the frame. A card blends what it reads in 256 steps: within a metre or so a height
  of them was a stair, and its slopes lay in contour lines on the fountain's rim and in its water. So `vlN2()`, which heights are made of, has a table four times as fine (`fine`, half floats, 2 MB) with the smooth blend already in it, and reads that once. Blended in the shader for every surface it cost 2.8 ms on the piazza, and behind a test for near pixels still 1 to 4 on the street; a table eight times as fine cost 0.7. Between its spots the finer table runs straight, which shows as squares in a mirror and as a crease on a tall thin run: the basin's water and the fountain's drips blend their own (`vlExact()`);
  `vlNoise()` leaves it to the card, and is for colour or for what is finer than a pixel;
- a loop over the lamps in every pixel is dear: `vlMirror` over 0.02 puts a pixel through the one in `vlGlints()`, and the wet street has only the lamps in view in it (`mirrored()`, `sight.js`), which won
  about 1 ms of a frame. Do not write a second such loop, nor wet a wide floor that needs none; a lamp looked up by a number from another list is as dear as the whole loop, so the list itself is made short;
- work done in every pixel adds up, text that no pixel runs costs next to nothing: from one landing to the next richer finishes took 1.9 ms by day at the street's mouth, no single one to blame. Time a new one there;
- after hours the paving is wet (`MIRROR`): it shows the sky, the rows' lit windows and every lantern, from their places and not from a second render;
- leaves, grass and the far trees are plain cards with their shape cut out in the shader (`CUTOUT`, the sort `cards`), their edges smoothed
  by the canvas's own samples where it has them. They take light without highlights (`hit`, `material.js`). A leaf thinner than a pixel runs together with its neighbour, so there are fewer and larger ones
  further off, and past that the whole tuft. `batch.js` lays scrub, pots and grass two to four times over (`AGAIN`), which costs nothing to fetch;
- a tree's leaves are one mesh, laid whole at each tree of its kind (`vlSown`). They are sculpted as a crown (`flora.py`, `sow()`): a card takes the light by the
  crown's normal there and not its own, is darker the deeper it sits, and `leaves()` in `batch.js` sets one or two more beside it as the mesh is made. The shadow map takes cards whole, so a
  leaf looks for its shade 0.4 m out from the crown;
- fire and falling water are laid over what is behind them (the sort `soft`), after everything solid and into no shadow map. Water over a bowl's lip is a curved
  ribbon whose pattern is told by when a drop left the lip, so it stretches as it falls; a lion's spout is a thin tube, clear in its middle and bright at its rim;
- the fountain's light is kept in by its basin's wall (`vlOver()`, `material.js`): lamps have no shadows, and it lit the lions' faces through the stone;
- big stonework (`ashlar`) is laid by `vlLaid()`, in courses and lengths that never repeat, and stained by where it stands: under the town wall's string and its spouts, under the aqueduct's channel
  and imposts, under the odeon's coping. Those heights and places are written in the shader and again in `civic.py`, `places.py` and `polish/west/wall.py`: move one and move the other. The aqueduct's ring stones
  and the bricks of the wall's arches are the shader's alone, on one plain ring each. The Workshop's own walls take the same finish without the wear (`wild` 0);
- plaster comes off in plates, the finish coat before the rough one, and a coin's face is struck by `bronze` on any piece as small as one;
- what stands on the piazza is seen from above once as the models come in, and the feet of it are a small map (`footing()`, `batch.js`, 768 dots a side, made in the browser and not fetched)
  that the paving takes a soft dark line from: a slab has no corners under a jar's foot to carry the shade itself;
- glaze, glass, bronze and copper answer to where they are looked at from with a bright window of sky and an edge. Copper and bronze have a brown tarnish in clouds, gone where they are handled; a glaze
  is thick and dark low down, thin at a rim, and stops short of the foot;
- glass (`glass`) and, by day, the empty part of a phial (`phial`) are drawn solid and show a stand-in for what is behind them, worked out and not rendered: `vlBehind()` (in `MIRROR`) follows the ray to the
  paving, the fronts or the sky, or in a shop to a dark wall. A phial's liquid stands level in it: honey, wine and oil by day, with the light coming through, and after hours its own light;
- clay (`clay`) is thrown ware: rings from the potter's fingers, lime come out on it, a dark foot. A jar over about 0.2 m from its middle has shallower rings. Every jar is a `stone-clay` paint
  (`-red`, `-buff`, `-ochre`, `-rose`, `-pale`); one painted as plaster or cloth looks like plaster or cloth;
- `vlTurned()` gives a turned piece of a dozen sides the light of a round one. It needs the piece's own place (`vVlOwn`) and one that is as wide as it is deep, so not a jug with a handle in its mesh;
- fruit (`fruit`) tells its kinds by the paint's hue: a plum's bloom, an apple's sunny side, a peach's blush, a lemon's pores, a melon's bands (`stone-melon`, the one green with next to no blue in it). A new fruit paint falls
  in one of these by its colour. Its shape goes by the same paint (`KIND`, `polish/fronts.py`), and it knows its own place (`KNOWS`, `batch.js`): a stalk is drawn at its top, a peach's seam down its +z side, where the cleft is.
  A ham's rind is `stone-ham`, dull, and its dark meat (`stone-meat`) leather; hemp (`sacking`, the paint `stone-rope`) is a coarse open weave on a sack and strands on a rope; `stone-bronze-old` is bronze that hangs in smoke. A basket is one closed wall (`square.woven()`) and its rows are the paint's (`wicker`), some of them red with bark;
- cheese (`cheese`) is ivory where it is cut and a ridged rind where it is round, and `stone-rind` is rind all over; a loaf's crumb is `stone-cheese` too, so a round is given a rind only on the stalls and in the shops. Papyrus (`paper`)
  is tan, of crossed strips; by the bakery the same paint is flour and is drawn white there;
- painted wood is worn to the timber along its edges, so a small thing with much edge (a book's cover) is given cloth or leather and not `stone-paint-*`;
- by day the light that comes back into the shade is the sun's own, off the ground before a spot: `vlOffGround()` (`material.js`) asks the shadow map at twelve places round there whether the sun lies
  on it, as far out as the spot is high. So a wall is lit from under an awning's edge, a soffit over a sunny street is bright and one over a yard in shade is not, and `vlShaded()` adds the sky's
  share, cool, on what looks up. A few clouds lay their shade on the ground (`CLOUDS`, `vlCloud()`), or the open square was one light from end to end: they stand where they are, soft by some
  metres. A shop is lit through its arch, less the deeper in; the shrine's porch, which has its back to the sun, from the square before its steps;
- the piazza's stones (`slab`) are most of one bed, their joints of any width and by day full of sand; a cart's two tracks run from the street to the bakery and toward the west row, and the ground
  round the fountain is wet, more on the side the pails are carried off by. After hours the square's upper storeys and its trees have some of the aurora on them, and people a rim of it (`material.js`), or
  from across the square there is a sky and no town; a front is dark and blue between its
  lanterns, darker under what juts over it, and dims toward the eaves; a lantern's pool is soon spent (`vlHearth()`), and a fire lights nothing more hard by it than a pace off;
- figures (`VL_PARTS`) have none of `finish.js`'s variables: `figures.js` gives them their own (`GRAIN`: fur, cloth, leather, scale) and draws a person's brows, lashes, lips and stubble on
  the skin (`fgFace()`), where the figure's file says (`face`; `world-models/town/README.md`, "People and creatures, met at a metre").

The small modelled things (goods in the shops, shrines, climbers, lamps on strings, the porch's carving, the lions and the water) are `world-models/town/detail.py`.
It also takes the place of three of the boards' generators, for the forecourt alone: a shop's counter and shelves, the money-changer's table and the fountain.
What a visitor walks up to in the forecourt is made again by `world-models/town/polish/`, from arm's reach (see Models).

**The limit in milliseconds.** A frame of the town may take 1.0 ms more than on master for a whole landing and 0.4 ms more for one lane's branch, at each of the stands of
`node scripts/time-village.mjs`, by day and by night (its head says how to run and read it): each side five times, alone in a browser of its own, and of its blocks of 20 frames the mean of the quickest quarter. Each branch is timed before it goes into the next landing, and the landing before it goes to master.
Other programs may draw on the card meanwhile, but no second timing (`card.lock`, in the script's head); nobody stops another lane's job.
Nobody sees the sum from inside one lane: what each adds is too small to notice, and 1.9 ms came of it once. Over the limit, take out or make plainer; master's own time is not raised to fit.
A landing is timed with its lists of the faces nobody can see: `node scripts/bury-village-faces.mjs` after its last build (`world-models/town/README.md`, "Faces nobody can see"). They are worth a millisecond or more.

**Frames.** While the visitor is outside, or can see out of the door, a frame follows 34 ms after the last, so at most 30 a
second at rest; none while the tab is hidden, or once the page sleeps (The document camera, above). Inside with the door out of the frame, only the breath draws.
**The resolution follows the frames.** A frame's time goes with its pixels, and a screen of two device pixels has four to the CSS pixel. So while the visitor walks or looks round and
the card is slow, the room is drawn at 1.5 (`STEPS` in `steady.js`), and whole again 0.3 s after the view stands, or at once when a panel
or a post opens. From one time down to the next are 3 s at least (`DOWN_MS`), so it does not flicker. A machine that keeps up stays at 2.
- *Slow* is the card's own time, told by a fence behind each frame of a move (`clock()`), not the gap between drawings: the middle frame over 16 ms for 0.4 s, with frames missed for it.
  A single long frame changes nothing. Up again only when a frame of the next step would take under 11.5 ms for two seconds, and later each time that did not hold. A slow page (its script, not the
  card) changes nothing either.
- Always whole: the page's own room, the way in, the door's opening, a switch of the register, the floor's picture of the room (`mirror.js`), and everything until the last district is in and for 1.5 s after.
- The canvas keeps its size. A new size makes the page wait for every frame the card still has: 40 to 70 ms on a Radeon Pro 5700, a stumble at each change. The room is drawn in the canvas's
  corner, copied off it and laid over the whole (`createEasel()`), before the glow, which stays at its own size; a change then costs nothing that can be measured.
- What is drawn as dots (stars, sparks, steam) has its size in pixels, so it is scaled with the ratio (`dotsTo()`). A new kind of dots needs a `size` attribute or a `uPx` uniform for that.
- The checks open a screen of one pixel, where there are no steps. One that asks for two calls `engine.hold(2)` first, or its pictures and times do not compare; `hold(null)` lets go, `ratio()` says what is drawn.
  `node scripts/check-steady.mjs` times each step, a change, and a walk with and without.

What the centre of the view is on is a ray through the whole room: it is asked with every frame while the visitor moves and for 0.7 s after, and four times a second at rest (`PICK_REST_MS`, `walk.js`).

**People and things.** Aim at one of the cast within 7 m ("Ask"), or at a thing ("Read": the tables, the forge, the oven, the stalls, the
library, the fountain, the benches, the braziers and the rest of `THINGS`; a few can be read from further off, the eagle and the dragon on the roof from across the piazza).
A sign shows the title of its post, whole inside the view, over the thing or beside it, and never on the head of anybody within 4 m: it goes over or beside that, or under it as the last way,
keeps the way it took till that leads nowhere, and glides when it takes another (`placeSign()`; `tests/unit/village-signs.test.mjs`). F or a click opens that post in the
page's own reader, at its own address; Escape closes it and gives the visitor back the spot they stood on and the way they looked. `POSTS` is the one place that says which opens what, and
every slug in it is in the catalogue. Opening a keeper's post counts them as met.

**The companion.** Aim at it, up to 30 m off: "Call". By day it is the first of three dachshunds, and the other two go where it goes, settling near it
and clear of each other. Called from where they lie they get up one after another, half a second apart, and step out of each other's way; to a visitor who stands
they come at a trot. After hours the wyrmling comes alone. It follows 2 m behind and to one side; when the
visitor has stood for 2 s, and it by them for one, it leads to the nearest keeper not yet met, stops 2 m short and looks back. F again, at it or at nothing
outdoors, and it sits and stays. It waits on the porch while the visitor is in the room.

**Who is about.** Besides those who can be asked, some thirty people stand, sit and walk on the piazza and six in the street, each with an animal villager in the same place after hours
(`CAST` in `plan.js`, `cast` in `districts/south.js`; `verb: null`). They cost a kilobyte or two each, because they are re-dressed from the figures already in the file:
- **Re-dressing.** Such a figure's node holds only what it carries, its bones and its pose, and in its extras `like`: `{ body, head, limbs, size, dye, less }`. `lent()` in `figures.js` takes the
  body's parts from one figure and the head from another *of the same file*, bone by bone, sized to this one. The skin of the arms, hands and feet takes the colours and the finish that come with
  the head, so a badger's head has a badger's hands. `dye` gives a cloth, named by its middle colour by day, another ramp; `less` leaves cloths off. What a lender holds is not lent, but it is
  best not to leave off an apron or a cloak: the shade baked under it shows.
- **Shoulders and elbows.** A tunic comes from its file as a yoke and two sleeves, cut for the arms its first wearer holds; on other arms they gaped, or stood up like the end of a pipe. `tailored()` makes
  one surface of them, for borrowed clothes and a figure's own alike: the yoke is cut back round the joint and the sleeve straight across, and from each spot of the one rim a curve goes to the other, leaving
  both the way the cloth there goes. The rims' own corners are used, in their order, so there is nothing to gape. A long sleeve is joined at the elbow in the same way, unless the arm is straight. The rows
  between turn with the arm by shares, each on a bone that no file has: `makeFigure()` works them out after the figure's own (`JOINTS`, `slings`), ten of them, so somebody in a tunic has at most
  `PARTS` less ten. A lining runs round the other way than the outside, by which the two rims are told apart. Judge a change from in front and from behind, on an arm that hangs, one on
  the hip and one that carries something on the head; the coarse bodies go without. A sleeve is still taken from the lender's other side, in a mirror, where that arm is held more like the wearer's (`lent()`).
- **Folds and builds.** `built()` makes a body broader, deeper or thinner by `like.build`, and `like.mien` and `like.years` do the same for a head (`fgMien` in the shader).
  Every tunic hangs in folds from the shoulder and the belt (`fgPleats()`), a sitter's only above the belt; they are drawn, not modelled. What shines as a ball is made round here (`ballOf()`).
- **Further off** (`thinned()`) corners are brought together cell by cell. Where two kinds of cloth or two parts meet, both sides are joined to the same corner, or the seam gapes at ten metres; round
  the neck the cells stay at 2 cm, or the trim is rags; and the lightest corner stands for its cell, or a sleeve's lining paints its outside dark. A face whose corners moved past each other is turned round again (`turned()`). Look at a change to the clothes from ten metres as well as from one.
- **What they hold** is lent too: `like.holds` names whoever has the same basket, purse, staff, loaf or lantern in the same hand, so that it is in the file once. It is turned from the lender's pose to
  this one's, and hangs plumb. `like.plumb` does so for a cloak that was draped on somebody bent over a table, and draws in its flare (`DRAWN`).
- **One draw.** `throng()` puts everybody of a district, keepers and pigeons too, in one geometry on one material, and writes how their parts are turned, where they stand and what their face is into a
  small picture, a row to each, that the shader reads. Their own meshes stay in the scene, undrawn (their material is not visible): they say who is seen and at which level, and carry the shades and glows. So a change to how a figure is
  shaded goes in `dress()`, which serves both ways of drawing (the companion and its friends are still drawn by themselves).
- **Cloth, coat and skin** are drawn in `fgRelief()` by what a pixel can still show: thread and slub to 3 mm, the yarn's streaks to a centimetre, creases to 25 mm; past that nothing of it is worked out.
  Wool fades toward its own grey (`fgWorn`) and is dusty low down, after hours a third as much (`FG_WASH`), or a dye was clouds by lamplight. A coat is strands along the limb and hardly raised:
  raised, it was bark, and a blind reader put the old one before it.
- **A light that is carried** (a lantern, the owl's orb: `shining()`) lights whoever carries it, and nobody else: `fgLamp` in the figure's row of the book, `LAMP` strong. A borrowed arm is not drawn as far as
  a sleeve covers it (`lent()`), for an arm thicker than its sleeve came through the cloth.
- **To add one**: a line in `COMPANY` in `world-models/town/forecourt.py` (or `south_people.py`), day and night, with a pose function, who lends, and dyes from `WORN`: undyed wool and linen, ochre, rust,
  madder, dull blue, with a strong colour (`people.CLOTH`) on one in ten. The same place goes in the plan; the unit tests hold the two together. No two within sight of each other have
  body, head and colours the same. A toga or a cloak hangs right on the arm it was made for and no other: `draped()` holds it so. The library's owl and frog have heads of their own on lent bodies (`head_of()`).
- **One more of a kind.** `like: { whole }` takes every part of another figure of the file, in a pose and at a size of its own, with `dye` for its hide and `shut` for closed eyes: the fold's
  sleeper, its gold hatchling and the one at the bowl are the two that are modelled there (`LITTER` in `west_cast.py`). `shut` closes a lent head's eyes too.
- **The odeon's audience** is `LISTENERS` in `districts/east.js` and `COMPANY` in `east_cast.py`: eight on the seats, their legs as the lender's, because a lap's cloth was laid over those. `claps` gives
  one a burst of clapping.
- **Lights that float over a hand** are bones named `orb0` to `orb2` with a lit ball each. A figure that can be asked shows a glow round what it carries only if its model says `glows`.
- **Shadows.** The shader has room for six in a district (`BODIES`): the six nearest the visitor, each in a slot of their own (`nearest()` in `index.js`). One who comes 1.2 m nearer than another takes the
  slot when that one's shadow has shrunk away, about half a second later, so none jumps. `shade` gives everybody a soft spot underfoot and, by day, a long one away from the sun,
  that dark (`shaded()`), which fades as the shader's comes (`cede()`). Whoever has no `shade` has a shadow only if they are among a district's first ten. Those of a district who stand share one draw call for it, which hangs on whoever of them walks: a district with nobody who walks shows none.
- **Walking.** `path`, `pace`, `from` (how far along it at first), `free` (which arms swing), `robe` (a long dress, or the register in which it is one: shorter steps, and no faster than such steps go). They give way to each other and stop for a visitor who is before them. Nobody
  can be stopped by them or ask them: `at`, where everybody of the cast is solid, is put in something solid already. They step up on to what is higher; what rolls goes round it, so the children's hoop
  passes between the street's crossing stones (`ROUND` in `districts/south.js`, `CROSSING` in `plan.js`).
- **Their feet stay where they are put.** `strider()` puts a foot down at a place in the town and leaves it there till it is lifted; the hips ride on the leg that stands, knee and ankle are worked out from hip and foot, and the round of
  steps is as long as the leg's reach asks for. So nobody's steps are set: a change of `pace` or of a leg changes how many they take. The shoulders turn against the hips and the neck gives it back, half as much for who holds something up.
  `rover()` says where they are: the path with its corners rounded (`wayOf()`), and after 1.2 s in front of a visitor who stands still a way round them, on the side with room by `ground.js`; the children only wait. They give way to each other only if they would come within arm's length, and only where there is level room for it.
  They go slower into a sharp bend, and a foot that would pull the hips down there is let go. Of two on one path the one with `behind` keeps so many metres back, closes up when the first is stopped and lets it come past at the turn; the first waits when it is eight ahead.
  `tests/unit/village-walkers.test.mjs` holds the feet, the hips, the steps a minute, the paths, the way round a visitor and the two children's distance, without a browser.
- **Skirts and legs.** The figures come without thighs. Under a robe the shin ends just over the hem (`tuck()`), or it came through; who walks in a short tunic is given thighs (`thigh()`), and the cloth gives way to them in
  the vertex shader (`GIVE`, by the knees `walk()` writes in the figure's row of the book). A child's tunic is cut into smaller pieces for that (`finer()`). Judge a change from the front, at every part of a step.
- **Who looks.** Heads turn to a visitor one after another, each from as far, as late and as much as is their own (`heeds()`). The two nearest go on looking, and so does whoever can be asked or stroked; the rest glance and go back to what they do.
- **The cart's beast** (`world-models/town/districts/south_beasts.py`), a donkey by day and a beetle after hours, stands in the shafts, which hang in its harness: `SHAFT` there is the line the cart has them on (`polish/market.py`), so move both.
  The foot it has up is at `HELD`, and the carter's hands (`south_people.py`, `mending()`) are set by that. Ears and feelers are the bones `ear.L` and `ear.R`, which `people()` twitches; the kite of the child who runs behind is a bone at the fist, `kite`, swung in `walk()`.
- **A hand on a beast.** Who has `touch` in the cast takes one: within 2.7 m the dot says Stroke, and F calls `touch()` in `figures.js`. It leans into the hand, turns head and ears to the visitor,
  breathes in and out again, and its tail goes (`giving()`; `turn` in the cast is how far its head may go to each side). A long beast's `touch` lists uprights to aim at, [how far before its middle, half its width].
  One that sleeps (`calm` 0) stirs besides when somebody comes within 2.4 m, and so does one with `stirs`: the pups, whose F is their basket's story. The dovecote's doves look at whoever stops in the street before them, and one of them goes up (`flyers.js`). None of it has a sound.
- **A light they carry** (a lantern, the owl's, a hoop) is a glow and a pool on level ground (`shining()`), one draw for all the lights of one bearer. It lights nothing else.
- **From further off** everybody, keepers too, is drawn with fewer corners by one rule (`thinned()`, `LEAN`): corners closer together than a step are one from where that step is 4 mm to each metre of distance (`FINE`), 3 pixels of a page 900 high. One number makes all of them coarser or finer. The dogs alone keep `levelsOf()`, which is finer. Eyes keep finer cells, and writing in a hand stays whole. Both sides are drawn at once:
  fronts first and then the backs that show was timed (2026-12-29) and was no quicker anywhere, at the odeon's stage 0.3 ms slower. Past eight metres one of the crowd is posed on every second frame, past twelve on every third. Past fifteen a still likeness
  stands for whoever neither walks nor carries a light (`far`, `sight.js`), all of them in the one draw call of the district's cast. One who walks is gone past fifty-five, at 24 pixels, and a pigeon on the ground past twenty (`gone`).
  Keepers move until sixty. The piazza's frame
  is held by this: whoever adds people measures it (`shoot-village.mjs --cost`).
- **After hours** their cloth is a little paler and warmer than its dye, and along the edges turned from the eye they take the aurora and the lamps behind them (`dress()` in `figures.js`).
  From three metres off to seven and a half a dark coat gets grey in it and its pale marks get paler, on a face the most (`fgOff`, `fgFar`), or a badger was headless at eight metres; from close by it is black. `likeness()` has the same sum for who stands far off: change both.
- **Room round them.** A group leaves a visitor a way round every pair, and nobody stands before a door, a stall or where a caption is read. `check-village.mjs` sets a spot aside as somebody's only if
  they are seen there and it is within their radius and the visitor's: a solid with nobody in it still fails.
- **The pigeons**, by day: `flock()`, three birds to a mesh, one bird in the file in four coats. They walk, peck, and go up for the next of their `roosts` when a visitor comes within two metres.

**Models.** Thirteen files in `public/world/village/`, built by `node scripts/build-village-models.mjs` (`--check` runs only its checks):
- `town-shell.glb`, `town-day.glb`, `town-night.glb`, from `world-models/town/export_site.py`: masonry, trees and the ground, which never change, and each
  register's dressing, lamps and occupants, all at the storyboard's level of detail. The figures are sculpted (`people.py`, `heads.py`, `companions.py`, on `sculpt.py`), and
  `export_site.py -- --cast` makes them again alone, leaving the rest of the file as it was. A visitor fetches the shell and the register on screen; the other register's file comes when it is first built.
  What stands in the forecourt is made by `world-models/town/polish/`, one file per kind of thing (the shop fronts, the walls, the market, the trades,
  the fountain and jars, the figures, the Workshop's outside, the library's porch, the beds), which take the shared kit's place there and nowhere else.
- `<id>-shell.glb`, `<id>-day.glb`, `<id>-night.glb`: the same for each other district, by the same script's `--district <id>`.
- `backdrop.glb`, from `world-models/village/arch/backdrop.py`: the plain and the near hills, and the plain walls, houses and aqueduct that stand until the districts are in. The hills stay within 300 m of the
  piazza: the mountains stand past them (`distance.js`), and past those the room's stars.

The format is at the top of `export_site.py`. In short: a piece laid three times or more is in the file once with a list of where it stands;
positions are 16 bit and normals 8; an index list is stored as steps, which gzip packs to a third, and in a file whose scene says `planes` every list
is stored column by column, points and normals as steps too, a quarter less again: `batch.js` `unstep()` turns it all back, and another viewer shows these files
scrambled. The south's files go further (`world-models/town/README.md`, "The south's own makers"): they hold no corner's way of facing, and each point as how far it
is from where its neighbours foretell it. `foretold()` and `creased()` in `batch.js` put both back, for a mesh whose extras say `foretold`. `COLOR_0` holds the crevice shade, how much sky the spot sees, the piece's own tone, and a fourth number: a figure's bone, the way a board's grain runs, or
which corner of which card a leaf is.
A build gzips them beside the room's (`vite.config.js`), and the head guess does not preload them. What it gzips is not the glTF but a shorter copy (`src/world/terse.js`): names, offsets and extremes that can be counted are left out,
a lay's matrices are whole numbers, and bytes of one kind lie together through the whole file. That is a seventh less to fetch; `rig.js` makes the same glTF of it again, number for number, in slices (`pace.js`), and takes the plain file if the copy is damaged or the browser cannot gunzip.
`--check` weighs those copies. A change to how `export_site.py` names, orders or pools things has to be made in `terse.js` too: `terse()` gives null for a file it cannot say again exactly, and that file is sent as it is.

**Checks**, against a dev server (`npx vite --port 5191 --strictPort`), which has `window.__village` and `window.__walk`:
- `node scripts/check-village.mjs`: both registers, 99 checks each: what a page load asks for, the walk out by keys and back,
  what stops the visitor, the companion and its friends, the post each figure and thing opens and the spot it gives back, each sign whole in the view, a register switch outdoors, frames at rest, leaving;
  how the districts come in, each one's walks and stops, and the whole plan against what is drawn, a spot every 0.25 m (`scripts/village/survey.mjs`). `--town` runs the town's alone, `--district <id>` one district's, `--switch` the switches of the register alone, outdoors and in, with the town's chunk held back (`scripts/village/switch.mjs`).
- `node scripts/check-sound.mjs`: the town's sound, both registers: nothing of it before a visitor asks, not while the town is made ahead either; then the button, the files, how it grows, moves and dulls, a hidden tab, a switch, leaving. It reads the smith's arm and the dragon's breath: run it when `figures.js` or `dragon.js` changes. How it sounds is for a person.
- `node scripts/check-interior.mjs`: the insides, both registers: nothing fetched before a visitor is near, in and out by keys, the floor flooded from the door, every thing worked, its post opened, and the phone. `node scripts/measure-interior.mjs --id smithy`: what the walk in holds up, on a first visit. `node scripts/shoot-interior.mjs <dir>` photographs them.
- `node scripts/shoot-village.mjs <dir>`: the forecourt's stands and the districts' (`--district <id>` for one's, `--forecourt` for every place of the forecourt from arm's reach) in both registers at 2576 x 1079 and 1440 x 900, with draw calls and
  triangles, for a person to judge; `--models <dir>` tries models before they are put in place; `--cost` times a frame at each against `look-back`. Its `look-back` stands where the storyboard's board 04 does; `near-` and `under-` are close to a tree or a lion's mask. `--cast` takes the figures.
- `node scripts/shoot-figures.mjs <dir>`: every person and creature of the town from the same written spots: its face from a metre at its own eye height, from half round, its hands, the whole of it, and from where it is
  first seen. For a before and an after side by side; `--only`, `--shots`, `--mode` and `--models <dir>` narrow it.
- `node scripts/time-village.mjs --base <folder>`: a frame's milliseconds against another commit's, at four stands or, with `--stand all`, at nine, half the minutes by day and half by night (The limit in milliseconds, above);
- `node scripts/measure-walk.mjs <url>`: what the walk costs, on a dev server, a build or the live page: the start and what holds the page's
  thread in it (`--cold`: as on a first visit), frames and processor time at rest at four stands and over a fixed walk; `--other <url>` measures a second build in turn with the first.
- `node scripts/compare-walk.mjs <before> <after> <dir>`: ten stands of two dev servers laid over each other by pixels, with the clock held.
- `tests/unit/village-east.test.mjs`: that each of the east's posts has its thing or figure, and that the built files hold everybody, in node.
- `tests/unit/village-bundle.test.mjs`: that a bundle holds every triangle once, that a frame draws what is in the view and nothing behind a house, that every finish has a program, and that a list stored in columns and steps comes back as it was, in node.
- `tests/unit/village.test.mjs`: the ground and the companion, that the models' figures stand where the plan has them, and that every figure and thing has a post, in node.

Measured on the dev server, 2026-12-24, at 2576 x 1079, from `look-back`: 129 draw calls and 895,125 triangles by day, 121 and
887,668 after hours, the room in the doorway included. Every stand was to stay under 160 calls and 800,000 triangles; since the forecourt was made again from arm's reach three are over: `look-back` in both registers,
`wall-walk` after hours (944,730, the whole town in one view) and, by its calls, `porch-front` by day (168, nearly all of them the room's). On an M4 Pro the ten dearest stands take 20 to 34 ms a frame at that size, 0.42 to 0.61 of what they did before the bundles.
Laying them out has its price: on 2026-12-23 the districts were in 3.5 s after walk mode was entered, where they were in 1.4, and the page holds about 100 MB more.
The whole town's still geometry is 36 meshes by day and 35 by night. Gzipped, entering by
day fetches 2,614 kB and after hours 2,557 kB (271 kB of either is `detail.webp`); the other three districts, after it, 2,675 and 2,642 kB. The
builder's limits are at the top of `scripts/build-village-models.mjs`: the first entry may weigh what it did before the town was opened and two fifths of the forecourt's own files more, and draw 1,300,000 triangles
(1,289,892 by day, 1,271,698 after hours; a frame draws a part of them). The panoramas of The distance are memory on the card and not bytes fetched: 8192 x 640 and, by day, 4096 x 1024, four bytes a pixel.

## Stone, floor and light

**Stone.** `rig.stone(css, o)` draws every stone, and bronze and wood if asked. `o.finish` names what it is made of:
`travertine` (a pale colour's default), `basalt` (a dark one's), `marble`, `granite`, `plaster` (the dome's), `bronze`,
`wood`; `FINISH` in `rig.js` has each one's numbers. The grain is `stone.webp`, four small maps in one texture's channels,
read in world space, so geometry needs no UVs. `o.upright` runs a grain up the piece. The room's own big faces (`o.grain` or
`o.joints`) also take stains, water runs and dust at the foot (`o.age`), and `o.footAo` gives a pier the wall's bed joints
(`o.beds`). Horizontal faces over 3.9 m, and the door's sill, are jointed as slabs. Every pattern fades where a pixel covers more than it.

**The dome** has more than that (`dome.js`, which `rig.js` takes in as `DOME_AGE` for whatever carries the aurora, `o.halo2`: the
dome and the ring at the oculus). The lifts it was poured in are 0.62 m high, sixteen lengths to a lift, each its own tone; water has run
down from the oculus, soot lies low, and here and there a metre or two is a patch in another mix. A coffer has a stain of its own, or the stains lie over ribs and recesses like a sheet. What turns with the bearing is read
off the direction (`way`), never off the angle, or a seam shows at the south.

A coffer's shade is worked out at each spot (`COFFER` in `dome.js`) from where in its coffer the spot lies: across it, up it and how many steps
deep, which `mirror.js` `shadeCoffers` gives each corner as the attribute `sbCell`, in the order `pantheon.js` lays them down (a change to
`cofferedDome` or to its margins has to be made there too). The head's lip throws an edge down over each step, further on the deeper ones, so it breaks on every step;
it is longest on the side the sun stands over. After hours the low rings are lit from the cornice, so there the foot throws it, softly.
`shadeCoffers` also cuts the smaller coffers deeper, each ring by 0.175 of a step more than the one under it, or from the floor their steps close up.

**The floor**: which stone lies where is worked out from where a spot is (`paving.js`), and the bays' floors are the same material. What
is in the stones is `floor.webp`, four maps of 1024 px in one texture's channels, about 2 m of marble a tile:

- Two are veins, broken in a net or drawn out in a run (one marble slab in four): big lumps parted by threads, and swarms where small lumps float in the dark. A vein is kept as how deep inside it a spot is, a half at its edge, and the shader
  cuts it (`cut`), so its edge is sharp at any distance, and one map gives busy slabs and quiet ones. Each slab reads its own place in
  the map, turned its own way; some of the squares are two slabs butted. Along its length a vein swells, thins and fades, and stains the
  stone beside it grey or ochre (the same map read blurred). The yellow marble reads the second map for a trace of rust; its clouds and pale feathers are noise.
- One is porphyry's crystals, read at 0.34 m a tile and, turned, at 0.28 m, now the one and now the other (one tile alone showed as a lattice), and again at 1.9 m for lumps of an older rock; the granite reads it too, under two sizes of
  `stone.webp`'s granite.
- One is wear: cracks (over 0.7), scuffs and pits (under 0.34). One marble slab in six may carry a crack, one in ten of the red and grey, half of them mended in brown. Half the
  discs are sawn from two blocks.
- By night the marble is dark and the same veins are pale, each as strong as it is by day.

The door's floor is the same material: a threshold in three lengths of the marble, 60 mm up, and past it smaller squares in two files either side of the
town's line. `sill` in the shader is that part. After hours it takes under half the room's polish, so the aurora through the door is a sheen on it and
no patches of colour, and the town's line lights the stone either side of it.

Its polish and its day colours are `stone.paving` in `palette.js`, but for the red porphyry (`PORPHYRY`) and the four stones after hours (`NIGHT`), which are in
`paving.js`: under blue and violet light they need more colour than they show. Slabs lie within 0.05 degrees of true and take nearly the same polish, so a reflection runs on across a joint; it is
duller where feet go, sharp near what stands on the floor and softer further off. By day the
floor gives back four times what stone would straight down and less than it would aslant (`pvShine`, `pvFar`): pale walls on pale stone hardly show, and a far floor that is all reflection is a veil. By night what has no colour gives less, or a page of
white words is a pale block on the floor. Three things are made when a register is built (`mirror.js`):

- `contactMap`: 1024 square, one channel: how much broad light reaches each spot past what stands on the floor or hangs under 1.5 m.
- `shadeCoffers`: each corner of a coffer told where in it it lies (The dome, above).
- `createMirror`: the room seen from the middle of its floor, four sides and up, and the card, in one picture (a side 800 x 400, up 512 square). A mirrored ray is met
  with the drum, a bay or the dome, and what is there is looked up. The pictures are drawn one after another in the canvas's corner, and each copied to its place, in the task of the
  first frame, which is then drawn over them: drawn to a target, three would compile every material a second time. What stands on
  the open floor (the table) is not in them, a sign the page has hidden (`docHide`) is, and a station that changes later is shown as it was.

**Light.** Most of what models the room is one spot light in the oculus (`light.sky` in `palette.js`), in both registers. Its shadow map
(2048 square, 25 mm a texel on the wall) is drawn once (`shadeSky`) and holds everything solid but what hangs clear of the wall: the
gallery, its consoles, its plaques and every rail, which `engine.js` hides while it is drawn. Under a light as wide as the oculus
their shade has no edge, and a map that knows only a point cut it out in black. What moves later throws no shade by it. The dome is
over its cone, so its shade is worked out in `rig.js` (`SB_SHADE`). Each bay has a point light in the
colour of what is lit in it (`SHINE` in `lights.js`). `rig.js` patches three's light loop so that a lamp giving a spot nothing
is skipped: most of the light pool's slots are out, and each cost a full highlight.

**The soft light** (`shade.js`) is what lamps and one shadow map cannot give: recesses that lose the broad light, the wide shade under
the gallery, and light thrown back. `node scripts/bake-room-light.mjs --url <dev server>` stands the built room in cells of 8 cm, walks
rays through them on the GPU (a few seconds) and writes three pictures, 115 kB together:

- `shade.webp`: how open each spot is to the room, and how much of the oculus's disc it sees. One grid for both registers.
- `bounce-day.webp`, `bounce-night.webp`: by day what comes off the sun's disc on the paving, in at the south door and from the
  picture lamps; after hours what comes off the lit bays, the windows, the lamps and the foot line. `sources()` in the script says
  where each shines, in what colour and how strongly.

The grids wrap the ring from 10.4 m out to the bays' backs, up to 10.4 m, closest set at the wall's face. Every `rig.stone` reads them
a hand's breadth off its face: the openness dims the hemisphere, the environment and the foot line's glow, the oculus's share is laid
over the sky light's shadow, the bounce is added on the side that faces it. `soften()` gives the bronze and the lintels' labels the same.
`light.soft` in `palette.js` sets how strongly (`back` is over the peak the script prints for each bounce: when a new bake moves the peak,
move `back` with it), and how far the sky's light leans to the side away from the sun, so one side of the
room is lit and the other shaded. **Run the bake again when a wall, a cornice, the gallery, a station's large pieces or the sun's hour
change**. `node scripts/bake-room-light.mjs --check` says whether they still fit: it stands the room in the bake's cells and holds what fills them
against what the last bake saw (`shade.fit.json`), and exits 1 when the room has moved (a bracket that should throw no shade and does is
enough). It needs the dev server and a graphics card, so it is not in the build: run it with the room's other checks. Mouldings under 8 cm are not in them; their shade is the vertex
shade's and the shadow map's. The floor and the dome do not read them.
The door's outer end stands past the sun's shadow map and under the porch's roof: by day the stone's upright faces there (`SHADE_UNDER`, from
14.6 m south) lose the sun and most of the room's own light, as the passage's floor does in `paving.js`, or the jambs stand white from the porch.

By day the pool on the paving has a beam of its own (`light.beam`), a narrow cone from far up the sun's way: the town takes its
sunlight from the room's sun (`village/material.js`), so that cannot be raised for the room alone.

**The glow** is laid on as a screen, under a ceiling, and the card's aura fades to nothing for an eye within 1.4 m of the card.

`node scripts/shoot-room.mjs <dir>` takes nineteen stands in each register, with draw calls and triangles, for a person to judge.

## Sign textures and memory

Every word in the room is a canvas texture, so the canvases are most of the room's memory: about
5.3 MB of GPU memory per megapixel with its mip chain. Three rules in `rig.js` keep them down.

- **The canvas goes after upload.** `rig.canvasTex(w, h, draw, { mips, keep })` shrinks its canvas
  to 1 x 1 once three has uploaded it; only the GPU copy stays, and the size is kept in
  `texture.userData.size`. A face repainted after the build goes through
  `rig.redraw(texture, draw)`, which brings the canvas back for that one upload. `keep: true` is
  only for a texture that outlives a room. `mips: false` drops the mip chain (a third less) for a
  face never seen smaller than it is drawn.
- **Drawn at what the closest camera needs.** `rig.resFor(dist, { fov })` is the pixels a metre a
  face needs seen face-on from `dist` metres by a camera of that field of view on an 1800 px tall
  view (900 CSS px at the engine's top pixel ratio of 2). `rig.sign` takes the layout scale as
  `ppm` and the density to draw at as `res`. The resume and education stations size every face
  with `needRes` (`stations/resume.js`): the most any of the station's cameras in front of the
  face asks for, 64 when none is.
- **One canvas, its own light.** `rig.inkGlow(material, { ground, lo, hi, tint, tintK, wash, halo })`
  derives a face's self light from its map: the map's colour wherever it leaves the ground colour,
  over a distance `lo` to `hi` in linear RGB. It replaces the second, glow-only canvas the signs
  used to carry. Faces that are dimmer on purpose (secondary ink) get a larger `hi`.

`grep -ln "resFor\|inkGlow" src/world` lists the files that follow the last two rules.

## Budgets

Last measured values, by the orchestrator on the final production build (`implementation-notes.md`,
"Phase 3 (walk mode) and Phase 5 (hardening)"; the memory accounting is
`storyboard/reviews/memory-report.md`). Frame times are from headed Brave on an Apple M4 Pro at
120 Hz; headless Chromium on that machine ticks at 12 Hz, so its numbers are not frame rates.

| Thing | Budget | Last measured |
|---|---|---|
| Initial JS growth over master | 4 kB gzip | +3.1 kB (140,532 B against 137,395 B) |
| CSS growth over master | 12 kB | +11.1 kB raw (main CSS 119,418 B) |
| World chunks (three, engine, stations, loader, walk) | 290 kB gzip (raised from 270 kB on 2026-12-23 for the room's third round, on the owner's word that more may be spent; from 260 kB on 2026-12-20 for the relit room; not checked by the build) | 278.3 kB (278,348 B by gzip -9, 2026-12-23, the four lanes merged: three 153,751, engine and stations 106,886, loader 3,919, walk 13,792); the room's lazy chunks beside them: paving 13,903, openings 2,641 |
| Night frame, document mode | 16.7 ms p95, under 400 draw calls | **missed by 0.1 ms**: frame interval p95 16.8 ms (median 8.3); render with a forced GPU sync p95 20.1 ms; at most 235 draw calls. It holds 60 fps and drops some 120 Hz frames. |
| Day frame | 16.7 ms p95 | frame interval p95 9.5 ms, render p95 8.8 ms; at most 212 draw calls |
| Walk mode frame | 16.7 ms p95 | p95 9.0 to 9.9 ms walking, dragging and gliding; one long task of 119 ms at entry |
| One prop | 300 kB, 12,000 triangles | largest file `openings.glb`, 232.0 kB on disk, 8,450 triangles; most triangles `scale.glb`, 11,560 (2026-12-23) |
| All props | 2.5 MB, 120,000 triangles (raised from 90,000 on 2026-12-23 for the room's third round) | 16 GLBs, 1,304 kB on disk, 91,465 triangles (2026-12-23: the furniture's twelve and `frame.glb`; the room's `order.glb`, `openings.glb` and `fittings.glb`, 101, 75 and 74 kB gzipped) |
| Stills | 250 kB each | 88 to 128 kB (re-rendered 2026-12-20) |
| Memory, room live, all browser processes | master + 600 MB | **missed by about 50 MB**: master 446 MB, the room 1,098 MB at rest (+652 MB). After a scroll, 1,211 MB; master grows too (Chrome's tile cache), so like for like the room is +620 to +700 MB. Before Phase 5: 3,697 MB. |
| Idle | no frames without input, apart from the breath at 12 fps or less | the breath at 10 fps, night and day |

**Memory, where it goes** (night, at rest):
- GL textures and render targets: 296 MB. About 217 MB of that is the station faces and the
  frieze, 21 MB the floor (its mask of lines; 43 before its stone was worked out in the shader), 16 MB the two spot shadows, 18 MB the oculus light's, and the rest the bloom chain, the glow
  target and the environment.
- Canvas compositing: 88 MB. ANGLE, Metal and page compositing: about 130 MB, which the runtime
  lane could not reduce.
- By day the sun's 2048 shadow map adds 32 MB.

The cuts left, measured and reverted:
- antialiasing off: still about 7 MB over, with visible stair-stepping;
- mipmaps off on the faces: under budget, but text aliases at a distance;
- untested: greyscale faces stored as one channel plus a tint, estimated 50 to 80 MB, which
  touches every station.

Counted by the allocation calls (2026-12-23, 1440 x 900 at 2x), the new stone, floor and light add 5.9 MB in either register: 280.3 to
286.2 by day, 303.2 to 309.1 after hours. The soft light's three grids add 5.8 MB by their sizes (512 x 64 x 28 at two bytes, twice
512 x 40 x 24 at four); the bounce of the register not on screen is held in that, and goes to the card only once it is drawn.

The memory budget's miss was accepted at the end of the run. Whether to take one of these cuts is the owner's call.

**Registers and switches.** Only the mode on screen is in memory, apart from the hold in
[The document camera](#the-document-camera): from the moment the visitor reaches for the switch
until `HOLD_MS` (10 s) after they last did, the other register is built or kept as well, about one
room's memory more. Counted with `renderer.info.memory.textures` on the dev server: 160 textures
at night, 303 while the day register is held, 160 again 11.5 s after the pointer left; 144 by day.

**Programs, ahead of their first use.** three makes a material's program when it is first drawn and
reads it back in the same step, so the page waits out every compile in turn. `buildRoomNow()` asks for
all of them together before anything is drawn (`ask()`: the screen's, the shadow maps', the glow's, the
contact picture's, the card alone as `mirror.js` draws it), waits off the thread until the browser says
they are done, and only then reads each one (`made()`). A program is told from another by more than
its material: the number of lights in the scene, whether it draws to the screen, the fog, what its
geometry carries. One asked for with any of these different is made for nothing, and the real one
stalls as before. After a change to what is drawn, a first visit shows it:
`node scripts/measure-walk.mjs <url> --start --cold --profile <dir>` with `onFirstUse` near the top.
The environment's four (`lights.js`) and three small ones of the town's are still made one by one.
A program that is made still has the card's own code to come, at the first draw with it, and that holds
up every picture of the page: `primed()` draws a dot with each before the first frame, as soon as its
program is there, and waits for the card between them; for the town, before it is shown. Where the canvas is seen the dots go into the room's
own next frame (`inFrame()`): each had a frame of the room to itself, and with a visitor looking round meanwhile the card was given more than it
could do, and every frame waited a tenth of a second and more until they stood still. The town's programs are asked for as its build begins
(`ctx.early`, one small thing of each kind, `village/index.js`), not when it is done. A build shares the thread by `pace.js`: 10 ms at a time, and
where a frame takes longer than that, as long as the frame did, up to 40.

Measured 2026-12-28, production builds side by side, 1440 x 900, every shader new (`salt()`), on a busy Mac, the walk button pressed at once. Seconds from
the click to the forecourt and its open door, and to the last district:

| | Before | After |
|---|---|---|
| Standing still, day / night | 4.3, 6.2 / 5.0, 7.1 | 3.0, 5.2 / 3.4, 5.7 |
| Turning round all the while, day / night | 8.9, 29.8 / 8.5, 40.3 | 3.1, 5.4 / 3.3, 6.0 |
| Turning, the processor slowed six times, day | 20.1, 190 | 14.7, 36.6 |

How a register is made ready before it is shown (`warm()` in `engine.js`), the first as well as one for a
switch, in slices of about `SLICE_MS` (10 ms) between the page's frames, at idle times when built ahead:
- its programs compiled for the screen, station by station (made already, above);
- each program's link status and uniforms read back;
- its textures uploaded;
- one frame drawn to the screen for its shadow maps and glow, with the register on screen drawn over
  it in the same task. Drawn to a render target instead, three would compile every material a
  second time, for the target's tone mapping and colour space, and leave the screen's programs to
  the switch's first frame. The first register skips this step: nothing is on the screen yet.

**Kept programs.** three frees a program once the last material using it is disposed. A freed
register's materials are therefore kept, undisposed and without their textures, one set per mode,
until a register of that mode is freed again. Its geometry, textures, shadow maps, environment and
glow targets are freed as before. `renderer.info.programs` holds 54 to 65 programs across both
registers. A register built again compiles 4 programs by day and 13 to 15 by night, against 30 and
41 without the kept set. The rest are the environment's (`lights.js`) and, by night, the glow's
(`glow.js`), whose materials those modules dispose themselves.

Measured 2026-12-03 on production builds, headless Chromium (ANGLE Metal) at 2576 x 1079, six
alternating switches per run: master three runs each way, the change three runs with the pointer
on the switch first and five without:

| Per switch | Before (master) | Pointer on the switch 600 ms first | No warning |
|---|---|---|---|
| Main thread blocked (long tasks) in the 1.5 s after the click | 212 to 405 ms | 0 | 0 to 50 ms |
| Longest task | 208 to 284 ms | none over 50 ms | at most 50 ms |
| Click to the room's first changed frame | 415 to 544 ms | 56 to 303 ms | 179 to 543 ms |

- Headless Chromium here draws frames 20 to 150 ms apart, so the room's first change, one frame
  after the page's first, reads as up to about 300 ms. With the pointer on the switch first, the fade
  starts on the page transition's own start time, so none of it is skipped. Without warning the
  fade still starts late rather than skip more than a quarter of the page's colour transition.
- The page's own click task (React and the theme's style recalculation) is 21 to 26 ms.
- With a GPU shader cache that has never seen these shaders (a new browser profile on a machine
  that has not compiled them), the first switch to each register on master blocked for 5.8 to
  7.2 s, nearly all of it waiting in `getProgramInfoLog`. Not measured since the change.
  `measure-walk.mjs --cold` makes every shader one the system has never seen, for any url.
