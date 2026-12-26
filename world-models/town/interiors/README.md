# The insides

A building of the town that a visitor walks into. The smithy was the first, then the tavern, the assay room, the shrine, the counting house and the library; `BUILDINGS.md` beside this has the rest, what each would hold and in what order to build them.
What an inside costs a visitor who never goes near its door is nothing: its code and its one file are asked for when they come within 14 m of it.

## How it goes together

| File | What it is |
|---|---|
| `rooms.py` | A room as the building round it needs to know it: its inner walls, its door, the windows that show from inside |
| `hollow.py` | Opens the building up while the town is built: takes out what filled the room, cuts the way in, hangs two leaves (`door-<id>-0` and `-1` in `town-shell.glb`) |
| `room.py` | The kit an inside is made with: `add()` a piece, set the lights, `write()`. It leaves out every face that no eye on the floor reaches, and bakes the light with Cycles |
| `paints.py` | The paints by number, and what light each gives back in the bake. `src/world/village/interiors/paints.js` has the same names in the same order, and what they look like |
| `things.py` | Shapes more than one room uses, and `fitted(room, day, walls)`: a chair, a book, a candle, a chest, a sconce, bottles, cards, made into yours |
| `shapes.py` | Shapes more than one room is made of: flat pieces with holes, vessels, lamps, gears, a head of the townspeople's or the folk's as one skin |
| `faces.py` | Faces cut as one closed solid (`sculpt.py`): people's masks, the folk's portraits, two reliefs on a round ground. `cut()` gives a skin the triangles it asks for; the town's own figures get a third of theirs (`sculpt.LEVEL`) |
| `<id>.py` | The room itself. `smithy.py` is the one to copy from for a room open to its roof, `tavern.py` for one under a ceiling |
| `pack.py` | The bake to `public/world/village/interiors/<id>-<day or night>.room`, gzipped |
| `src/world/village/interiors/plan.js` | The same room for the walk: door, walls, what stands in it, what can be asked |
| `.../interiors/index.js` | The gate: who is near which door, the leaves, what is fetched when, what is drawn. Nothing in it is about one room but its list |
| `.../interiors/inside.js`, `look.js`, `air.js` | Fetched with the room: the reader, the one material, and flames, sparks, steam and light in dust |
| `.../interiors/<id>.js` | The room's light (`LOOK`) and what its things do (`make`). `smithy.js`, `shrine.js`, `counting-house.js`, `library.js` |
| `.../interiors/pictures.js` | What a room may have painted, laid or glazed: a mosaic floor, a fresco, cards, glazed ware, lit glass. Shader code that is only in the rooms whose `LOOK` asks for it (`pictures`) |
| `.../interiors/many.js` | For what a room draws and does not fetch: one shape many times over (the shrine's 167 leaves, the engine's 720 beads), the flames of small lamps (`wicks()`, from the room's spot `flames`), and writing laid on a flat piece |

**The light** is baked, three greys a spot, one for each of the room's sources (the smithy's are the fire, the sun or the lamps, and what comes in by the door). Walls and floor carry it in a map, everything
else on its corners. The site tints each and turns it up and down, so a fire flickers and a bellows floods the room, and no lamp is worked out as it is drawn. Highlights and what metal shows of the room are
worked out as one moves. So a room is about a dozen draw calls, and with no opening in the view nothing of the town is drawn.

## A new room, step by step

1. **Pick the opening.** `BUILDINGS.md` names one. Stand in front of it on the site first: whatever stands before it (a forge stood before the smithy's own small door) decides it. Tell whoever else works on that front.
2. **`rooms.py`.** Add an entry. `faces` is the way the front looks. `front` and `inner` are the planes of its wall's two faces: `front` is the house's centre less half its depth (`layout.py` HOUSES),
   `inner` half a metre in (`buildings.py` T). `mid`, `w` and `spring` are the opening's (its bay in HOUSES). `room` is what you want of the inside, at least 2 cm in from `inner`; small and full beats large
   and empty: the smithy's 9.3 by 11.2 m is as large as a room should be. `windows` are the front's own, so their panes can be seen out of.
   Two rooms may be in one house. A bay a visitor walks in by goes in `WAY_IN` (`../polish/walls.py`) too, so that the kerb ends at its jambs.
   A door with a lintel is `square`, with `spring` its height. `leaves: 'own'` hangs the doors the building's model has already (the shrine's bronze ones). A room whose floor is over the ground outside
   gives it as `floor`, in `plan.js` too, and every other height in both, in the room's script and in its `.js` is over that floor. `cut`: how far the room's own niches reach into the building's walls.
   `blind`: a dark sheet over the front, where a porch open to its rafters would show the room's vault over the wall.
   It cannot cut a door into a wall that has no opening, and it only reaches the forecourt's houses: a district's go through `export_site.py write_district()`, which has yet to call `hollow.opened()`.
   A piece that is laid three times in the town is written as one shared part, and a shared part does not swing: that is why each door pull is forged a little wider or narrower (`leaf()`).
3. **`node scripts/build-village-models.mjs shell day night`** (5 to 15 minutes). `hollow.py` stops the build if something it does not know stands across the way in. Look at the front by both registers with the door shut:
   it should be the front it was, with a door in it.
4. **`plan.js`.** The same numbers, and `solids` and `things`. Give every thing something of its own to do; one of them opens what the owner has written (`post`). With the solids alone the room can be walked: do that
   before modelling, with boxes. `verb` is one word for working a thing, as the HUD says it. A front may look any way; `wide` stops a leaf that would swing into a wall, and `way` is how the check
   comes to a door that something stands before. Leave 0.75 m between things, since a body is 0.61 m across and comes at 9 m/s.
5. **`<id>.py`.** Copy `smithy.py`, keep `fabric()` and `truss()` if they fit, and write the rest. Work in this order: the room's shell and its three lights; the one thing seen from the door; the things that are worked; then
   what is within arm's reach; then the walls. A piece whose corners go through a function of yours may come out mirrored, and a mirrored face bakes black: `bmesh.ops.recalc_face_normals` first. A bevel on every edge near the eye: `look.js` finds it and wears it bright. Nothing round with fewer than 20 sides within 2 m. By night keep the plan and change who works there.
   `to='name'` puts a piece in a mesh of its own, which turns about `room.pivot('name', at)`; `room.spot()` hands a place to the site's code.
6. **`node scripts/build-interior.mjs <id> --quick`** (two minutes) after every change, and **`node scripts/shoot-interior.mjs DIR --id <id>`** with stands of your own. Most of a day's time is this loop: look, write down the ten worst, fix.
7. **`<id>.js`.** `LOOK` by register (tints, gains, where the sources are; `fire` with no width where there is no hearth) and `make()` with `verb` ('work' or 'read'), `says`, `press` and `update`; add it to `ROOMS` in `inside.js`. What has been done to a thing is kept in `state`, which outlives a register switch.
   `LOOK` may also say what the plaster does: `bare` and `whole` (less of it fallen, and none over the dado), `rim` (how wide its broken edge is), `lines` (painted panels), `leaf` (how strongly the door's leaves are lit).
   Light is kept at a model's corners, so a big flat face needs rings or `dice`, or a lamp's shade crosses it as a black wedge; one half hidden behind something needs it too, or its hidden triangle is left out and shows as a hole.
   A new surface is a KIND in `paints.js` and a branch in `look.js`, or in `pictures.js` if few rooms have it. A `.room` file carries its paints' names, so the list may grow without a new bake. For a face or a figure take `statuary` or `wax`: the stones' grain hides a carving's forms.
   Words, figures and glass are the site's to draw (`many.js`): they cost no bytes and stay sharp, and a figure is worked out there, not typed.
   So are many small things of one kind. The library's 900 rolls and books are one triangle each in its file, in a mesh of their own (`library.py dot()`): where it is, which way it looks, how large, and the light baked there. `library.js built()` makes each of them in full, in the
   room's own material. What the site makes this way is not in the 60,000, but it is drawn: `check-interior.mjs` holds a view to 120,000. A room may also bring its own `pictures` (a KIND's branch as text in its `LOOK`), so that no other room makes that code.
8. **`node scripts/build-interior.mjs <id>`** for the real bake (four minutes or more a register), then the check.

## The budget

One room, one register: **350 kB gzipped, 60,000 triangles, no more than 300 kB of it images.** `build-interior.mjs` prints both and fails over either. Where it goes in the smithy: about a ninth the light map, a quarter the
places of the corners, a sixth their normals, a sixth their light, a tenth the triangles. What saved most, in order: leaving out faces nobody sees (a fifth of them), triangles coded by the edge they stand on, one normal
for corners that look nearly the same way, and paints that take their pattern from where they are, not from the file. When over: `room.py` prints what each function of yours spent.

## The check

`node scripts/check-interior.mjs --url http://localhost:PORT/` against a dev server. By keys it walks in from the piazza and out again, floods the floor, runs at the walls, works every thing, opens the post, and fails if a byte of the inside is asked
for from further than `near`. A thing's post is known by its title. A new room needs nothing added to it but, if it stands by something outside that can be asked, a line like the smithy's for its forge.
`node scripts/measure-interior.mjs --id <id>` walks in as on a first visit, times every frame, and says how long after the first request the door begins to open.
