# The insides

A building of the town that a visitor walks into. The smithy was the first, then the tavern, the assay room, the shrine, the counting house, the library and the bakery round the forecourt, the domus, the first in a district, the east tenement across the street from it, the gate house at the south gate, the two towers of that gate, the post at the end of the street, the west tenement on the street, and the players' house behind the odeon, the only one that was built to be walked into; `BUILDINGS.md` beside this has the rest, what each would hold and in what order to build them.
What an inside costs a visitor who never goes near its door is nothing: its code and its one file are asked for when they come within 14 m of it.

## How it goes together

| File | What it is |
|---|---|
| `rooms.py` | A room as the building round it needs to know it: its inner walls, its door, the windows that show from inside |
| `hollow.py` | Opens the building up while the town is built: takes out what filled the room, cuts the way in, hangs its leaves (`door-<id>-0` and `-1`, in `town-shell.glb` or in the district's own three files) |
| `room.py` | The kit an inside is made with: `add()` a piece, set the lights, `write()`. It leaves out every face that no eye on the floor reaches, and bakes the light with Cycles |
| `paints.py` | The paints by number, and what light each gives back in the bake. `src/world/village/interiors/paints.js` has the same names in the same order, and what they look like |
| `things.py` | Shapes more than one room uses, and `fitted(room, day, walls)`: a chair, a book, a candle, a chest, a sconce, bottles, cards, made into yours |
| `shapes.py` | Shapes more than one room is made of: flat pieces with holes, vessels, lamps, gears, a head of the townspeople's or the folk's as one skin |
| `faces.py` | Faces cut as one closed solid (`sculpt.py`): people's masks, the folk's portraits, two reliefs on a round ground. `cut()` gives a skin the triangles it asks for; the town's own figures get a third of theirs (`sculpt.LEVEL`) |
| `<id>.py` | The room itself. `smithy.py` is the one to copy from for a room open to its roof, `tavern.py` for one under a ceiling, `domus.py` for one in a district |
| `pack.py` | The bake to `public/world/village/interiors/<id>-<day or night>.room`, gzipped |
| `src/world/village/interiors/plan.js` | The same room for the walk: door, walls, what stands in it, what can be asked |
| `.../interiors/index.js` | The gate: who is near which door, the leaves, what is fetched when, what is drawn. Nothing in it is about one room but its list. It holds a room back until the building it is in stands, which for a district's is when that district has come |
| `.../interiors/inside.js`, `look.js`, `air.js` | Fetched with the room: the reader, the one material, and flames, sparks, steam and light in dust |
| `.../interiors/<id>.js` | The room's light (`LOOK`) and what its things do (`make`). `smithy.js`, `shrine.js`, `counting-house.js`, `library.js`, `gatehouse.js` |
| `.../interiors/pictures.js` | What a room may have painted, laid or glazed: a mosaic floor, a fresco, cards, glazed ware, lit glass. Shader code that is only in the rooms whose `LOOK` asks for it (`pictures`) |
| `.../interiors/sets.js` | Photographs laid over a room's own paints, for a room whose `LOOK` has `photos`, and what the furniture of every room is made of: boards sawn from a trunk with a real wood's pores over them (`wood`), blocks veined right through (`stone`). Then a scanned head's surface (`scans`) and an old painting let into a wall (`letIn()`). `../SOURCES.md` says where each is from and that it is free |
| `scan.py` | A museum's scan cut to a few thousand triangles, most of them on its face, and its surface laid out as a picture. `cast()` gives it to a room |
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
   gives it as `floor`, in `plan.js` too, and every other height in both, in the room's script and in its `.js` is over that floor. `loft`: a room that goes on up over its walls into a roof or a spire, a register each, as heights and half-widths from the wall's head up; `top` is then the wall's head. `cut`: how far the room's own niches reach into the building's walls.
   `blind`: a dark sheet over the front, where a porch open to its rafters would show the room's vault over the wall.
   `district` names the district a building is in (`south`, `east`, `west`), in `plan.js` too; without it the building is the forecourt's.
   `leaves: 'module:function'` hangs doors of the building's own making, which may differ by register: see "In a district" below.
   It cannot cut a door into a wall that has no opening.
   A piece of the forecourt that is laid three times is written as one shared part, and a shared part does not swing: that is why each door pull is forged a little wider or narrower (`leaf()`). A district's leaves are written by themselves (`export_site.py hung()`) and have no such trap.
3. **`node scripts/build-village-models.mjs shell day night`** (5 to 15 minutes), or for a district its name: `... south`. `hollow.py` stops the build if something it does not know stands across the way in. Look at the front by both registers with the door shut:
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
   A face nobody's eye reaches is left out, and from close up that shows on small round things standing in one another (a dog in its bed, a cushion in its ring) as black slivers: `room.add(..., soft=True)` keeps whatever stands next to a face that is seen. A cupboard one looks up into needs a ceiling and a small lamp turned up at it.
   A new surface is a KIND in `paints.js` and a branch in `look.js`, or in `pictures.js` if few rooms have it. A `.room` file carries its paints' names, so the list may grow without a new bake. For a face or a figure take `statuary` or `wax`: the stones' grain hides a carving's forms.
   Words, figures and glass are the site's to draw (`many.js`): they cost no bytes and stay sharp, and a figure is worked out there, not typed.
   So are many small things of one kind. The library's 900 rolls and books are one triangle each in its file, in a mesh of their own (`library.py dot()`): where it is, which way it looks, how large, and the light baked there. `library.js built()` makes each of them in full, in the
   room's own material. What the site makes this way is not in the 60,000, but it is drawn: `check-interior.mjs` holds a view to 120,000. A room may also bring its own `pictures` (a KIND's branch as text in its `LOOK`), so that no other room makes that code.
8. **`node scripts/build-interior.mjs <id>`** for the real bake (four minutes or more a register), then the check.

## In a district

What a room behind a district's door needs over one on the forecourt. The domus is the one to read: `rooms.py` and `plan.js` under `domus`, `polish/south/houses.py domus_door()`, and `git log` for what each took.

1. **`district` in both lists.** That is all the machinery asks. The door is cut as the district is exported, its leaves are in the district's files, and the gate asks for the room only when the visitor is near *and* the building stands. If the district never comes, the door never opens and nothing is fetched.
2. **The leaves.** By default the forecourt's plank pair. If the front has a door of its own that must stay the same, split its maker in two: what swings, and what stays in the wall. `domus_door()` returns `[(k, layer, material, Geo, M)]`:
   `k` 0 or 1 for the leaf at the lower or the upper jamb, None for what stays put; `layer` `day`, `night` or `shell`; `M` from the front's own frame (x along the wall from the door's middle, y up, z out). One leaf may fill the whole way (the round door has only `k` 1). 3,500 triangles a register, counted as they are built.
   The makers of the front then leave the old door out, or it stands behind the new one: `door()` answers None for it.
3. **What stands across the way.** `hollow.py` lets a plinth, a kerb (`WAY_IN` in `../polish/walls.py`) and weeds go, and stops the build for anything else by name. Move that thing in the district's own files.
4. **One solid by register.** Where day and night hang different leaves, an open leaf stops a body in only one of them: `only: 'day'` or `only: 'night'` on that entry of `solids`.
5. **A street is narrow.** `near` 14 covers the whole width of one, so a visitor who walks past fetches the room; that is meant, as it is on the forecourt. The check looks for its far stand along the door's line and, if a house is there, up and down the street.
6. **The thrifty exporters.** `polish/<district>/__init__.py` may merge what stands into one mesh and write some without normals. Leaves do not go through it. Nothing else of yours should need to know.
7. **Look at the shut front in both registers against the district's last pictures**, then `node scripts/build-village-models.mjs --check`: a cut front costs the district a few kB, and its limit is shared.

**In a day.** The domus took an afternoon with the machinery made in the same hours. The order that worked: lists and a cut front first; `<id>.py` whole, in one go, from a plan on paper with every place in metres; `--quick`; then `<id>.js` whole; then look, and cut triangles before finishing anything, since a first model comes out at twice the budget.
Count them by the line that spends them, not by the function. What was cheap to lose: bevels under 6 mm, rings on what stands above the eye, sides of anything thinner than a finger, the far side of what stands against a wall.
What a fresh pair of eyes found first in it, so look there before you ask anybody: words a rail or a lid stood across; the shade of a small thing smeared over the big one it touches (light the small one a hand's breadth away with `lit_at`, it is only baked there); a leaf or a cloth that dips into what it lies on; one ornament stamped in every panel; anything that is lit where it lies and dark where it is shown (`lit_at` again).
Let the shader paint what is flat (a wall, a floor, a rug): the domus's garden, floor and rug are a few kB of code and a few hundred triangles, and are what one sees first. Put such a branch in the room's own `.js` (`LOOK.pictures`, as `domus.js` does) so no other room carries it.
Writing on a thing: `paper()` for what is said once; for what changes, `rig.redraw()` on the same sheet. Neither adds itself to the room: `group.add()` it. `THREE` here holds only what `src/world/rig.js` lists; a room that throws is asked for again every few seconds, and the reason is a warning in the console.

**Behind a shop's arch.** What the east tenement met that the domus had not. The shops either side have rooms of their own (`../polish/insides.py`), drawn 2.65 m deep; a room's rectangle that reaches one takes it out of the street's view, so between two of them a room is as wide as is left (4.2 m there) and goes back instead.
The shop that had the arch is left out by its own district (`shop_counter()` in `polish/south/houses.py`): with the floor at 0.14 its counter's foot is under the room, and `hollow.py` stops at it. So do a drift of earth at the jamb and a sign's bracket over the keystone. In a narrow room the leaves stand open slantwise to the side walls: `wide: [122, 122]`, and a `from`/`to` solid each.
Only the paints in `pack.py` FINE keep a place of their own on a piece (a sheet's lines, a spray's needles). A new paint is not in it: the tenement draws both as kinds `card` and `back`, whose branches it sets before those of `pictures.js`.
`lit_at` moves the piece for the bake, so it shades what it is moved before: the back of a case lit from 0.4 m out left every roll in it black. A board that runs on behind shelves takes its light from corners no lamp reaches: line each hole by itself.
A picture that turns over is lit on one side only: turn it half way, change what is on it, and bring it back. What is said once goes on one sheet (`tenement.js posted()`): eighteen texts were eighteen draw calls, and the check allows 40.

## The budget

One room, one register: **350 kB gzipped, 60,000 triangles, no more than 300 kB of it images.** `build-interior.mjs` prints both and fails over either. Where it goes in the smithy: about a ninth the light map, a quarter the
places of the corners, a sixth their normals, a sixth their light, a tenth the triangles. What saved most, in order: leaving out faces nobody sees (a fifth of them), triangles coded by the edge they stand on, one normal
for corners that look nearly the same way, and paints that take their pattern from where they are, not from the file. When over: `room.py` prints what each function of yours spent.

## The check

`node scripts/check-interior.mjs --url http://localhost:PORT/` against a dev server. By keys it walks in from the piazza and out again, floods the floor, runs at the walls, works every thing, opens the post, and fails if a byte of the inside is asked
for from further than `near`. A thing's post is known by its title. A room in a district is walked the same way, once its district has come. A new room needs nothing added to it but, if it stands by something outside that can be asked, a line like the smithy's for its forge.
`node scripts/measure-interior.mjs --id <id>` walks in as on a first visit, times every frame, and says how long after the first request the door begins to open.

## What the gate house added

- **A street's own door, hung.** Its leaves are the street's, split from their frame by where they stand (`polish/south/houses.py gate_house_parted()`): what is inside the opening swings, the rest is laid as at the other doors. The dark sheet behind them goes. Nails and pulls are made again in fewer faces, since a pair of leaves has 3,500.
  A door with a sill gives the room its floor: 0.4 here, and every height of the door in `rooms.py` is over that.
- **A neighbour's back room.** The toll's arch in the same front had a dark room behind it that reached 0.24 m into this one, and its lid hung over the floor. It is narrower on that side now (`polish/south/houses.py dark_room()`).
- **A room's name and its house's.** `hollow.py` looks for a piece named as the room is, to hang the sill with, if no plinth was parted: the frame's model is called `gatehouse`.
- **`state.open` is the door's** (`index.js`). A room that keeps something open calls it something else.
- **Glass one sees through** is not in `look.js`: the glass dome in the corner is a small material of the room's own, drawn by `gatehouse.js`. So are the 194 lamps, in the room's own material: a KIND that is told by one uniform how far a front has gone, and by each lamp's tone when it is reached.
- **What stands on a big stone face is baked off it** (`lit_at`): the loopholes, the plate over the gate. Light is kept a corner at a time, so a small thing against a large block turns the whole block sooty.
- **An edge drawn by a noise** (where plaster has come down) is as wide on the screen as `fwidth` says, not as a number does: a fixed width is a pale halo where the noise is slow.
- **Shade under furniture** is finer than the light map keeps: the floor's own surface darkens at the desk's legs and under the bench, whose places are written there by hand. Move either in `gatehouse.py` and move it there too.
- **Figures** are in `gatehousefolk.py` (a boar, a clockwork beetle, a hound, a helmet with its cloak), each a function that gives (paint, shape) pairs about its own middle.

## What the players' house added

- **A building made for its room.** `polish/east/house.py` builds it outside, `rooms.py` has it like any other. `top` is the ceiling at its low side, 3.0: a lean-to's tiles over its high side are not the room's to take out.
- **A ceiling that falls.** `lid(x)` in `odeon.py` says how high it is; the rafters, the slot and the lamps ask it.
- **A picture that moves** is a card with a shader of its own (`STAGED` in `odeon.js`): six plays drawn by one function, on the end wall, the cards, the three frames and the glasses of the wheel. What is written over it is a sheet drawn again only when it changes.
- **What is said once is one sheet.** `once()` in `odeon.js` puts every sign on one canvas and one mesh: 12 signs, one draw.
- **Cloth** is `draped()` in `odeon.py`: rows of points in, a sheet out whose light runs over its folds unbroken, also from the stuff to its trim. A robe is a table of its outline (`CUTS`) and two waves of folds.
- **What is painted on a carved thing** (a mask's eyes, mouth and hairline) is drawn by its shader from where it is on the mask. By the corners' tones its edge is as ragged as the triangles are.
- **A ring of many sides still shows corners.** `pack.py` puts every corner on a grid of 1.8 mm (`GRAIN`), and a side of 13 mm is turned by that.
- **Look back at the open door from every corner.** The town outside is drawn only then, and what of it stands in the room shows only then. The odeon's stone foot ends on the very plane of this room's east wall: the wall stands 3.5 mm before it.
- **Light is kept a corner at a time**, so a bar whose only corners are inside the knobs at its ends is black all along, and so is a dish whose rim is let into its frame. Give it corners in the open.
- **Shade under furniture** is written by hand in the floor's surface here too: move the couch, the button, the lantern, the stool, the code or the tour in `odeon.py`, and move it in `odeon.js` (`OVAL`).

## What the post added

- **A room taller than one storey** (`loft` in `rooms.py`): `hollow.py` clears the walls up to `top` as ever, and over it only the faces that look down, within the widths given, so the roof keeps the side the street sees. The rest of the shaft is the room's own: `cap()` and `spire()` in `post.py`.
- **Light down a shaft**: `room.area(..., spread=22)` throws a narrow beam from an opening deep in a roof.
- **Grain that follows a shape**: `room.add(..., lay=f)`, f from the corners to where each is along and across the grain. The hulls' planks run from stem to stern by it, and the basket's weave round its belly.
- **Where the triangles went** is printed after `unseen()` by the function that made them. A `--quick` build looks from 14 places and not 70: it counts about 4,000 too few, and leaves holes in far nests that the full one has not. `tkit.ball`'s 2 is 80 triangles and its 3 is 320.
- **Niches need `cut`** in `rooms.py`: the building's own wall stands 2 to 6 cm behind the room's, and without it a black wedge of it shows in a niche. In the front wall it does not reach: the arch's edges run up through that, so the post's four low nests there are shuttered (`shut` in `post.py`).
- **A bar narrower than 15 mm** has no bevel (`framed()`): less than a pixel of one glitters in dashes.

## What the west tenement added

- **One of each, laid four times.** A door, a crank, a rope, a hatch, a name's plate, a pair of boots and one brass pin are in `bellhall`'s file once. `bellhall.js flock()` lays them (four doors, eight names, a hundred and four pins), a draw each; the four birds, five pieces to a bird, one wing turned and sized for all eight places, and their perches are one draw. It moves a copy by working its corners out again, only while it moves. The file holds 65,800 triangles by night and the view from the door 116,100, of the 128,000 the check allows: count both.
  Its light is the one place's it was baked at; `light()` turns a copy up or down. Give the bake the other three as `room.shade()`.
- **A piece of a wall, and not a panel.** What a museum has of a painted wall is often a fragment with a broken edge, and its photograph shows the photographer's ground round it. `bellhall.js` has that edge as 95 points traced from the photograph (`EDGE`; `sets.js outline()` makes `broken()` of it, how far inside it a spot is), so that the piece hangs in the outline it broke in: plaster's own section along the edge, a band of new lime that is never thinner than a finger and here and there laps over it, a narrow shade under it. A spot well inside asks nothing and costs nothing.
- **A face wears its picture whichever way its few triangles look.** Where a lid turns under, a corner's way is so far from the surface's that `true_` let go of the picture there, and the lids broke into dark specks. On the face the picture sees all there is, so it is let go of only at the hair (`keep` in `sets.js HEAD`, for every head now).
- **A palette in one paint.** What has its door's colour is one paint (`bellhallvoice`) whose tone says which of eleven colours and at whose door, so a name can change hands without a paint each. The site writes the tone, since a byte in the file is too coarse for it.
- **Four lights that are not baked.** A bird that sings lights the wall, the floor and the doors round it in its own colour: `rung()`, in the kinds that are this room's own, from `uCards` (how strongly) and `uHot` (which colour, eleven to the place). The one lamp of `look.js` (`uExtra`) follows the loudest for everything else.
- **Something said by light** is worked out twice from one table (`VOICES`): in the code for the bird's wings and beak, in the shader for the slate and the rings, so the three agree.
- **A piece that `lit_at` moves throws its shade where it is moved to.** The boots, lit a quarter of a metre out, left a black round on the floor there. A few centimetres, or nothing.
- **A board behind other things** goes black at the corners they cover, and the black runs out from under them: light it a centimetre proud of what is let into it.
- **A rope through an eye.** A bird's rope is three meshes: arm to eye, eye to wool, and what hangs at its end. `birdsNow()` draws the first two out and lets the third down by what the first has lost, so the rope stays tied however far the arm goes and hangs between two doors, not before one.
- **Two causes of speckle.** A piece's place on its paint is kept in sixteen bits that come round every 64: one that lies across a multiple of 64 is stippled from end to end. `bellhall.py` moves such a piece along before it writes (its last lines); `room.py` could do it for every room. And light that is nought at all three corners of a face can come a hair under nought between them, which `pow()` in `look.js` turns into black dots: `bellhall.js` lifts it to 0.002.
- **A leaf that turns** goes from one curve to another (`curl()`): turned stiffly about the spine it went through the page it was to lie on.

## What the gate's towers added

- **A door in a solid.** The towers are `civic.py`'s and were one block each. `civic.py doorway()` takes the way in out of the mass, `guard_door()` sets jambs, lintel and step round it; `hollow.py` does the rest from `rooms.py`, with leaves that are made (`leaves: 'module:function'`, `polish/south/towers.py`) and not parted from a front.
- **One shell, two rooms.** `towerkit.py` (walls, floor, a vault closing on a barred shaft, the slit, frames, lamps, a book) and `towers.js` (how they are painted, what is written, the leaf that turns). A room gives it its inks and a few words of code; the kinds `watchwall`, `watchfloor`, `watchvault` and `watchview` are both rooms'.
- **Two buildings, one gate.** A box that hides (`box` in `plan.js`) also stops a visitor's reach: the gate house's comes 0.75 m into the east tower, so a thing on that wall says where it is a little out from it.
- **`near` is over 11** in a passage: the leaves close at `near + 4`, and the way in from the street is longer than it looks.
- **A leaf that turns has two sides**, each made as it lies when it is seen, so each has the right light: the letter's leaf is two sheets on one hinge (`customs.py letter()`). What lies under it is lit beside the desk (`lit_at`), or the leaf's shade stays on it.
- **A long face whose middle nobody sees is left out** even if its end shows (a flag's pole in its cloth): make the end a piece of its own. A flat sheet cut small for its light wants `soft=True`, or it has teeth where something lies on it.
- **Where the triangles went**: a chain's links, rings of rope and rivets. A ring of 10 by 4 reads as one of 14 by 5 when it is as thick as a finger.
- **A corner under a piece is baked black**, and the black runs out as far as the next corner. So mouldings are mitred where walls meet (`towerkit.mitred()`), a rib begins on the cornice and not in it, a panel is cut round what is laid into it (`customs.py round_lozenge()`), and leaves on a round foot stand a millimetre off it.
- **A room's own lines of code** (`FLOORED_`, `BANDED_`, `WALLED_` in `towers.js shell()`) are put in before the inks are looked for, so they may use any ink of the room.
- **A line seen only from outside** is the town's, not the room's: the town is not drawn once a visitor has the door behind them. In the watch it was the end of the gate house's back wing, 8 cm through the far wall (`polish/south/towers.py cut_at()`).

## What the furniture is made of

Tables, chairs, shelves, chests, frames, counters and pillars are one shared thing in `sets.js`, and a room only says which of its paints is which: `photographed({ wood: [{ paints: ['walnut'], ...MADE.polished }], stone: [{ paints: ['marble'] }, { paints: ['verde'], ...STONES.verde }] })`, and `set.photos.grained(parts)` as the first line of its `make()`. No bake: it works on the room's file as it is.

- **`MADE` is how a wood was finished**: `polished` for a rich desk, `waxed` for what is in use, `scrubbed` for a work table, `hewn` for beams and a workshop. `STONES` has the town's marbles. Whatever a room wants otherwise it writes after them; `TIMBER` and `BLOCK` have every setting with what it is for. The colour stays the paint's own.
- **`grained()` finds the boards.** What hangs together in the mesh is one board (two triangles with a side in common; four have it where two boards touch). Its grain runs the way its script gave it (`grain`), or, of a paint that carries none, the long way. Each gets its own number, its middle and its way, written over the place on the piece that nothing else reads any more. A piece that was bent (a hoop, a round table's rim) keeps the place it came with.
- **The wood is a solid.** Its rings go through it, so a side shows arches, an end shows rounds, and at an edge the two meet. The photograph (`sets/wood`, 50 kB) lies over that along the grain, for pores and fibres, and fades where it is too fine for the screen.
- **A vein is a sheet through the block, bent a little** (a warped plane), so on a side it runs on, turns the corner, and never closes. Drawn as the contour of a noise it curls into loops, and two readers who did not know which was which took the old stone for the better one.
- **Marble's veins lie under the polish** (`deep`), so they shift a little against the surface as one walks by. It draws with no picture at all: a room pays nothing for it.
- **Porphyry has crystals, not chips** (`fleck`): one to a cell, turned its own way and cut through wherever the face meets it, so few are large. The cells lie askew to every face, or the crystals stand in rows.
- **look.js draws nothing under it**: `made` is true on whatever is all of this wood or stone, and the paint's own kind is skipped there. A new setting that leaves some of a paint to the old drawing has to say so in `ofWood()` or `ofStone()`.
- **A paint that is a wall's too** (the gate house's stone) takes `near: [[x, z]]`: only what stands there is a block.
- Painted wood, bronze, cloth and pottery are not in this, nor are floors.

## A portrait or a painting in a room

Every room has both. What it needs, in order:

**The portrait.**

1. A scan whose own page says CC0 or public domain, its row in `../SOURCES.md` first. An entry in `scan.py SCANS`: `high` in metres (the files have no unit; a head is 0.21 to 0.27 m from chin to crown), `front` which way it looks in the file, `face` where its triangles are to be thick, `locks` how thick they are where hair or a wreath is cut deep. Leave `locks` out and only how far a spot is from the face counts; keep it under 1, for at 1.0 no such triangle is ever let go and the count stops far over what was asked (0.95 is fine). `faces` in place of `face` for two heads in one, though the odeon's pair came out better with one `face` and `locks`: its ears, beards and hair make the outline; `bow` for a head that looks down, whose lids and lips the picture would else meet aslant (the shader then holds a spot upright as `lifted()` does before it looks it up).
2. `blender --background --python world-models/town/interiors/scan.py -- RAW name`, then its name in `RELIEFS` of `scripts/make-photos.py` and `python3 scripts/make-photos.py name` with `PHOTO_RAW=RAW`. That is a mesh of about 130 kB for the repository and a picture of about 55 kB for the visitor.
3. In the room's script: `room.add('statuary', cast('name'), G, to='bust')`, `room.pivot('bust', spot(G))` and `room.close = ['bust']`. The pivot is the head's own axis: the picture is laid round it. `close` keeps its places to 0.8 mm and its light in steps of 3 of 255; at a room's usual 1.8 mm and 9 a face is blotched. A triangle of it costs 3.8 bytes gzipped, so 10,000 are about 38 kB: give the room its line in `MORE` and `WIDE` of `build-interior.mjs`, and look first at what else could go (turned knobs, backs of things, rings nobody counts).
4. In the room's `.js`, as `photos` of its `LOOK`: `photographed({ day, painting: 'name', scans: [{ scan: 'name', high, gaze }], laid })`, made once for the day and once for after hours. `scan` and `painting` are folders of `public/world/village/sets`; `gaze` is the yaw it stands at in the script, in radians; for a head that bows, `bow`, `down` and `ahead` as its .json has them. It dresses every carved thing whose paint is as rough as `statuary` or rougher: where the room has another, `where` says which is the head.
   Then set what is otherwise with this head than with most: `sets.js HEAD` has every setting with what it is for, and what it is unless you say so. In this order: `face` (its foot and top as shares of the height, half its width in metres), or `loose` as a line of shader code, for where the hair begins; `bare` for where the picture ends (under the neck, at a turned foot); `flat` for a bald nape, a cloak or a helmet; then `tint`, `light` and `rough`, by day and after hours, against the room's lamps. That was all the assay room and the tavern needed.
   Only after that the others, one at a time, each looked at from an arm's length by day and after hours. What it looks like, and what to turn:
   - lids, lips or a brim crackle: `fold` and `soft` up (the stair hall has 3 and 1.5). Hair gone to mush: the second of the pair down.
   - white specks at lids and locks: something is weighed by `true_` that should be by `wide_` (distance alone); in `own` do as `HEAD` does.
   - a hollow in the hair shines: `most` and `ridge` down, `deep` up. Hair drawn in ink: `cut` down.
   - a mouth or a chin drawn like hair: the foot of `face` lies too high, for it has to be under the chin. Hard brown patches on a shoulder or a neck: `flat` there, and `brown` down.
   - torn edges where a lock or a fold ends: `torn` down. White or black specks at lids and in drilled curls: `torn` up, to [0.2, 0.4], which is off (the assay office, the post). Shoulders plain where they should have folds: `past` up; streaks on them: `past` down to where the blue ends (0.16 m).
   - a face in flats: `near`, the first pair, up; the shade of one thing on another behind it: down.
   What only this head has (a helmet's eyes, a light that rakes a beard) goes in `own`, shader code that comes last and may use every name above it.
5. A plinth with 0.75 m left round it (a solid in `plan.js`), a plain dark ground behind it, a small lamp or a window to one side. Lit from in front a face is flat.

**Why it does not show its triangles.** Four things did, each by itself: the way the surface looks (it is in the picture), the hollows (worked out from the same picture's blue, how far a spot is from the axis less how far its surroundings are), the shade `look.js` puts on whatever is carved (done again by the picture's normals, not the corners'), and the locks that hang free of the neck, where the picture shows the lock and the neck behind it must not wear it. There the corners hold, so `scan.py` keeps the scan's own normal at each. The first three cost no triangle; try them before adding any.

**The painting.**

1. A photograph of the whole wall or panel, public domain on its own page; its row in `../SOURCES.md`; an entry in `PAINTINGS` of `make-photos.py` with the frame cut off. 700 px a metre is enough at arm's length: 1856 px for 2.62 m, at quality 58, is 243 kB, and it is by far the dearest thing here.
2. `painting: 'name'` (step 4 above), and in the code of that wall a branch for where it hangs, near its true size. `letIn({ w, big, ... })` of `sets.js` writes the two parts that are the same in every room: `.edge` (where a spot is on the piece, `w`; how far inside its frame, `out_`; the broken edge, `e`) and `.lies` (bed, piece, the shade at its edge, how high and how dull it lies). Between the two the room paints into `t` what it has round it, by `out_`: a border, a ruled line, its own panel closed again. After them `col = t; h = h_;`, `rough` 0.94 and no `coat` where `kept_`. `tone` is the one thing to set by eye for each register: what is done to its colours, `old_`, so that the room's lamps show it as its photograph does.
   A piece cut square lies a little deeper than the wall (`lip`, on the `side` the lamp is). A fragment stands proud of it in new lime (`proud`, `gap`, `lap`): give the line it broke along to `outline()`, that to `photographed({ head })`, and `line: true`.
   Every such branch asks `uPhotos > 0.5`: if a picture does not come the wall is as it was, so what the painting replaces must still be drawn. A round-headed ground for the marble is `arched(c, half its width)`, an old dark paint on it `grounded(colour, s, ga, gb)`; every room with `photos` has both.
3. A painting needs light that does not glare: the domus turns down what comes in by the window beside it (`L3.z`), and by night has two small lamps hung before it.
4. **The drawn wall beside it has to age.** Real paint next to a clean shader makes the shader look cut out of paper. `AGED` in `domus.js` is what cured it: edges of uneven softness (`px` raised by a slow noise while the wall is painted), a hand's tremble in the places, a wash of shade and a few twigs under each crown so that no leaf floats, a dark mass behind the hedge with only some of its leaves picked out, leaves that end inside their own cell and are never cut off straight, paint that runs out along a stroke, no glints and no ruled midribs; then, over all of it, the wall's tone through the thin places, rubbed off the high spots, a few flakes a hand wide, and long cracks that wander and stop (`craze()`) that go through picture, border and foot alike. Keep it off small dark grounds: pale flecks on navy are camouflage.

**Photographs over the paints.** Ask first whether they show. In the domus each set was put beside the same stand without it, unlabelled, before somebody who had not seen the room. Wood won all eight pairs and marble both: the drawn grain ripples like moire, the real one does not. Plaster under limewash and on brick could not be told from none, plaster on the painted walls lost to the drawn grain, and a terrazzo made a crisp floor ragged. Only the first two are here, and of the marble only its colour, faintly, on a portrait.

- **A set goes on a floor or a wall by its paint** (`sets.js photographed({ lay })`; furniture has a way of its own, below): which paints wear it, how wide one picture lies, how strongly its colour, its lean and its roughness show. The set's mean is taken out, so a paint keeps its colour. `mixed` for a wide wall, `rows` and `cells` for boards and panels, each cut from elsewhere in the picture.
- **Two grains across each other are neither.** `sets.js` takes the drawn grain of a floor's boards off again where a photograph lies on it (`INSTEAD`); joints, wear and tone stay. `photo` in a room's own code lowers a set where it should not lie.
- **A wood needs no relief of its own** (`pores` in `SETS`): what is dark in it is a pore, so its slope is read off its colour. 50 kB in place of 170.
- **A real grain shows which way a timber lies**, which a drawn one hid: a rail along a side wall wants `grain='z'`, a board that goes round a corner `grain='level'`, a frame laid as one piece a `lay` of its own (`domus.py framed()`), or its uprights look like stacked chips.
- **After hours a relief shows three times as much**, since every light rakes.
- **A head that bows** wants the middle of its face in front of the axis: `front` in `scan.py` is which way he looks, not his shoulders, and `face` is his nose, or lips and lids get the few triangles of a neck (`antinous-dionysus`; the tavern turns him back by `GAZE`). With `bow` the picture sees lids and lips straight on; `bow`, `down` and `ahead` from its .json go in its `scans` entry (`BUST` in `tavern.js`): the shader does as `lifted()` does and brings the way it finds back. What the wreath's few triangles have lost is drawn from the picture: how the way it leans changes from spot to spot is hollow or ridge (`cut` in `sets.js HEAD`).
- **Many "photographs" are not.** See the end of `../SOURCES.md` before downloading.
