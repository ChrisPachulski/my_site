# The town

What stands outside the Workshop's south door: the storyboard's Roman town by Office hours and
its dragons and animal folk After hours. Headless Blender scripts are the source; the boards and
the `.glb` files are built artefacts. The method is the room's (`world-models/README.md`,
`world-models/kit.py`), and this folder stands on that kit without changing it.

`DETAIL-SPEC.md` beside this file is the boards' own specification: what is modelled for them, what it measures and what is not done.
What the site shows of the town is made by the same scripts, and by the ones under "What the site loads".

## Commands

From the repo root, with Blender 5.2 (`blender --background --python FILE -- ARGS`) or the `bpy`
5.2 Python module (`python FILE ARGS`):

    python world-models/town/boards.py day night --out DIR      # the storyboard's 40 boards
    python world-models/town/boards.py night --only 05,09       # some of them
    python world-models/town/export.py --out DIR                # .glb files and the three .json files

- `TOWN_LOD=board|web` picks the level of detail. `boards.py` defaults to `board`, `export.py` to `web`.
- `TOWN_SAMPLES` and `TOWN_SCALE` (percent of 1600 by 900) make a quick look.
- `--resume` on `boards.py` skips boards already on disk.
- The builds are deterministic: the same scripts give the same geometry.

- `export.py` and `export_instanced.py` are not used by the site.
- `boards.py` needs `cv2` for its bloom, which Blender's own Python lacks.

## What the site loads

`export_site.py` writes the forecourt, and the town's other districts one at a time (`districts/<id>.py`), from the repo root by `node scripts/build-village-models.mjs` (`--check` runs only its checks):
`town-shell.glb`, which never changes, and `town-day.glb` and `town-night.glb`, a register's dressing, lamps and figures. The format is at the top of the
script, **except the south's**: `polish/south/__init__.py` sets its own function over `export_site.write_layer()` as that district is built, so what `write_layer()` or `Glb.mesh()`
is changed to do reaches the south through it (see "The south's own makers" below); `src/world/README.md` ("The village") says what the site does with it.

    blender --background --python world-models/town/export_site.py -- --layers shell --out DIR    # one of the three
    blender --background --python world-models/town/export_site.py -- --cast --out DIR            # the figures again, in files that are there
    ... -- --cast --district east --layers day --only east-first,east-actor --out DIR             # these two alone, the rest of the file as it was
    blender --background --python world-models/town/export_site.py -- --district south --out DIR    # a district's three

It works at the boards' level of detail, leaves out what nobody in the piazza can see, and moves a few things (`BESIDE`, `civic.RING`, `left_out()`).
`--cast` leaves everything but the figures byte for byte as it was. The twelve files of the forecourt and the districts, and `backdrop.glb`, are byte for byte the same each time they are built from the same sources by the same Blender (seen with 5.3.1).
What makes it differ is an order taken from where things lie in memory: going through a Python `set` of bmesh elements or by `id()` (use `dict.fromkeys`), adding to a bmesh after a bevel without `tkit.tidy()`,
`bmesh.ops.solidify` called bare (use `tkit.thicken()`), and `hash()` of a string or `random` without a seed (use `tkit.h()` and `tkit.rng()`).

**Faces nobody can see.** A house's back against its neighbour's, a column's end under its capital, a tile under the next: about a tenth of what is laid. Make things whole, and do not take such faces out by hand:
`node scripts/bury-village-faces.mjs` finds them, by drawing the town from everywhere a visitor can stand and from where its light comes, and writes into each built file which they are. The site does not draw them
(`src/world/village/buried.js`). Its head says how it looks and how it is read. It needs a graphics card and most of an hour, so it is run once, after the last build before a landing.
A file built again has no list till then, and the build takes out each list that file had a part in: they are drawn whole, never with a hole.
What it costs the picture (2026-12-29, 329 stands at 1440 x 900): more than half are the same to the pixel, the others differ in about eight of 1.3 million by day. They are far off, where `bundle.js` draws a coarser level whose corners have moved and a hidden face used to show through the crack;
to keep such faces there costs 0.1 to 0.4 ms a frame. `build-village-models.mjs --check` says which files are, and fails for a list that is out of date.

| File | What it makes for the site |
|---|---|
| `districts/` | A file each district past the forecourt: what stands there besides what `layout.py` places, and who. |
| `forecourt.py` | The cast: who stands where in each register, their pose, and the work they do over and over. By Office hours seven Romans and three dachshunds; after hours seven animal folk and the wyrmling. |
| `people.py` | A person: body, hands reached to what they work at, tunic, toga, cloak, apron, made in the pose they hold. |
| `heads.py` | Heads: the Romans', and cat, boar, mouse, badger, raccoon and fox. `THROAT` says how each kind's coat lies on its throat (`collar()`, on the head's bone); the neck has a coat of its own under it (`people.bust()`), so that nothing gapes when a chin is lifted. |
| `dachshunds.py` | The three dachshunds, grown and smooth: one body, and in `DOGS` what makes each of them itself: build, head, ears, nose, eyes, coat, collar. |
| `companions.py` | The wyrmling, and what the sleepers and hatchlings share with it. |
| `sculpt.py` | What those are sculpted with: solids as distance fields, blended and carved, then skinned (`mould()`) with normals from the solid itself. The lion's mask and the olive's bole are made with it too. |
| `flora.py` | The trees. See below. |
| `detail.py` | What use and time have put on the forecourt: shop goods, climbers, strings of lamps, the porch's carving, the lion's mask on each face of the basin (`lion()`), weeds, and the twigs and grass under the trees. |
| `interiors/` | The rooms that are walked into, each a `.room` file of its own with its light baked in, by `node scripts/build-interior.mjs <id>`. `hollow.py` there opens the building up as the town is built. Its `README.md` is the recipe, `BUILDINGS.md` the list of what else could have one. |
| `detail_maps.py` | `src/world/village/detail.webp`: six small tiling maps from CC0 scans. |
| `near/` | The old man by the fountain as he is within nine metres (`src/world/village/near.js`): his body from MakeHuman's (`SOURCES.md`), his tunic and mantle let fall over it. Each script's first lines say what it is given, and FIGURE.json is what `node near/figure.mjs talk-a` gives, his bones, pose and gesture as the town has them, and who he is from `near/people/talk-a/person.json`; in order `body.py`, `tunic.py` (mesh 8 mm), `mantle.py` (8.5), `shape.py`, `paint.py`, `pack.py`, then `avifenc` as `make.sh` says. The two cloths are cut by `measures.py` to the wearer's own joints, or as "clothes" in person.json says; they fall in plain Python 3.11, not in Blender (`make-cloths.sh`, with a grey picture by `look.py`). The old man's own tunic cannot be made again from the scripts as they are: his fallen cloths are kept in village-refs, `frames/near-samples/talk-a-cloths/`. `NEAR_LIBS` is a folder with numba and scipy for Python 3.11, Blender 4.5's own too. Anybody else begins as a `near/people/NAME/person.json` (years, sex, build, skin, hair: the first lines of `person.py`, `skin.py` and `hair.py` say what it may hold), and `make-plain.sh` shows them in a plain tunic (`plain.py`), sandals and, if they have one, a veil (`veil.py`), before any clothes of their own are made; `shoot-turn.mjs` takes the pictures. The `proof-` people are only for trying the tools: they are not in the town. |
| `polish/` | The forecourt's own makers. See below. |
| `polish/east/` | The odeon's side's makers, called by `districts/east*.py`. `src/world/README.md` ("The east") says which file makes what. |

`cast.py` and `cast_place.py` are the boards' cast. The site takes the eagle and the hoard's drake from them as they stand. The great
dragon is made in `polish/temple.py` (`great_dragon()`), over the lines `SHAPE` in `src/world/village/dragon.js`; `cast.py` has only the boards' first one. `roost.py` makes what sleeps and
perches in the districts, once each: a young drake for the aqueduct (over `DRAKE` in the same file), a dove for the dovecote, a hen for the coop. The site lays them out and moves them (`flyers.js`), so
`polish/west/backs.py` `hens()` leaves only their feathers. Its groups are named `roost-<what>@flyers`: without the `@` the south makes them one with its street.

### The forecourt's own makers

What a visitor walks up to between the porch and the street is made by `polish/`, a file a sort of thing. Each has an `install()` that sets its
functions over the boards' own (`props.stall`, `parts.awning`, `detail.ivy` and so on) before `layout.py` asks for them. `export_site.py` calls it for the
forecourt alone, so the boards and the other three districts keep the plain ones, and a function of the kits may still be changed for all of them.

| File | What it makes |
|---|---|
| `fronts.py` | Awnings, hanging signs, lanterns and brackets, strings of lamps, street shrines, and the shops' insides. |
| `walls.py` | Doors, windows and shutters, casements and flower boxes, grilles, pipes, climbers, the kerb, joists, eaves. A climber is `patch()`, fourteen leaves laid like tiles, set down where `clothe()` says; the west, the south and the east use the same two. Each leaf is a card (`cards()`, a `flora.Leafage`), and its paint says which leaf the site cuts out of it. |
| `walls.py` `washing()` | What hangs on every line in the town: eight cuts, pegged out by `pegged()` and hung by `hang()` on a rope that sinks where the load is (`laden()`). Its stuff is `stone-wash-<hue>`: what is made of it is moved by the wind, and must hang under a line that `src/world/village/wind.js` `LINES` has. Move a line here and move it there: the console says how many corners are under none. |
| `market.py` | The three stalls, each a trade of its own in each register, and the cart. |
| `trades.py` | The oven and its loaves, the forge, the money-changer's table and chest, the tavern's tables. |
| `square.py` | The fountain, the benches, the braziers, the jars, the pots and what grows in them, what lies on the paving. |
| `folk.py` | The cast's arms and hands, what each carries of a trade, and the drake on the hoard. Its grids (`lay()`, `bar()`, `ribbon()`) are what cloth, hair and horn are laid with. |
| `faces.py` | The people's heads, hair, beards and necks. |
| `cloth.py` | What everybody wears, person or beast, and their legs and feet. |
| `temple.py` | The Workshop's outside: the pediment's carving, its palmettes, the podium's foot and what is planted along it, four lanterns in its front, and the great dragon's wings and body. |
| `library.py` | The library porch's steps, its cupboard of scrolls with a lamp and its two reading desks; the shrine's altar, bronze doors and ancestors. |
| `insides.py` | The six shops that are looked into and not walked into, each a room of its own: a brick hearth, green boards, Pompeii's red, a cabinet of glass, white tile and an oven, a vaulted cellar. It takes out `parts.dark_room()`'s and stands its own there. |
| `jars.py` | The jars by the fronts, no two groups alike, and the pots: an oak tub, a glazed urn, a jar cut down, swagged clay. |
| `edges.py` | What was bare over people's heads and past the paving: dormers and chimney stacks after hours; vents, a hatch, a nest and a terrace on the tiles by day; the coffers and the lamp of the shrine's porch, the wreath and palmettes of its gable; slabs and garlands on the Workshop's columns; bushes, a low border and lanterns on crooks round the two olives. Goes last: it sets its own over `walls.py`'s, `temple.py`'s and `beds.py`'s. |
| `beds.py` | Flowers along the paving's northern edge; after hours small lit mushrooms among them and lanterns in the two olives. |

- `export_site.py` cuts a big plain piece of a house's wall small (`diced()`), which turns an open sheet to either side: lay one with `tkit.scatter(sheet, [np.eye(4)])`, as `insides.py` does, and it is left whole.
- `TOWN_POLISH=market,walls` builds with those alone, and `TOWN_POLISH=` with none.
- `TOWN_SHADE_KEEP=FILE` keeps the shade a build worked out at each spot; a build given `TOWN_SHADE=FILE` reads it, and works out only what is not in it. That is for a
  look while modelling: build what the site loads without either.
- The paints made for them are the last block of `TOWN` in `palette.py` and in `src/world/village/paint.js`.

### The south's own makers

`polish/south/` does for the street what `polish/` does for the forecourt, in the process that builds the south and no other. Each module has `install()`, `own()` (what it
adds to the plan) and `GONE` (the first coat's models it takes the place of). `TOWN_SOUTH=houses,wares` builds with those alone.

| File | What it makes |
|---|---|
| `houses.py` | The four houses, eight shops by trade, doors, signs, awnings, drains, climbers, the burrow's door and what stands by it. |
| `wares.py` | What stands along the street, the news and the notices, the road's wear, and the street's mouth. |
| `gate.py` | The gate and its watch, the toll, the dovecote that is the post. |
| `garden.py` | The walls and what is painted on them, the beds, the pergola, the pool, the niche, the mushrooms after hours. |
| `__init__.py` | How the south is written: fewer faces, and fewer bytes. |

How it is written, all in `__init__.py`, set over `export_site.write_layer()` by `install()` when `own()` is first asked for:
- `thrifty()` puts all that stands in one group and thins each shape by its size and by how near an eye comes to it (`FACES`, `MOST`, `seen_from()`). A shape made with few faces
  already is handed to `whole()` and left alone: a round thing at arm's reach is better drawn with ten sides than thinned to six.
- `plainer()` leaves out which way each corner faces. The site works it out from the faces round the corner (`creased()`): those that meet at less than `CREASE` degrees are one
  surface. That number and `EDGE` in `src/world/village/batch.js` are the same number, and `foretold()` there undoes `foretold()` here: change neither alone.
- The build prints `WAYS`: the shapes whose facing the site gets furthest from what the generator meant, in degrees.

### The west's own makers

`polish/west/` makes the west and the north along the wall again, from arm's reach: `districts/west.py` says where each thing stands (`SPOTS`, `MADE`, `own()`), a module here makes it.
`install()` sets a fold and a stair over the boards' before `layout.py` asks for them; `districts/west.py` calls it, and only when `export_site.py` was started with `--district west`.

| File | What it makes |
|---|---|
| `rotunda.py` | What the Workshop's drum wears behind the porch: aedicules, pilasters, carved panels, windows, brackets, palmettes, a creeper, what is planted at its foot. The drum itself is `civic.py`'s and is in the piazza's files; this stands on its face, in the west's. |
| `wall.py` | The towers (`core()` what is alike in all four, `tower(k)` what is one's own) and their guard posts, the stairs, the rail, the fire baskets, the lamps, and what is in the wall's arches (`SPRINGS`, `SHRINES`, `WHEELS`, `SEATS`: written again in `src/world/village/districts/west.js`, for what a visitor cannot walk through). |
| `fold.py` | The wattle fence, the hurdle, the trough, bales, and the shed: tiles by day, reed after hours. |
| `ground.py` | The paths' stones, grass and flowers, bushes, roots and what trees let fall, the keeper's small things and the nests, and `shaded()`: the earth again in small cells under a thing, to carry the shade of its foot. |
| `yard*.py` | The builders' yard: crane, scaffold, lodge, cart, board, stock, banker. |
| `backs*.py` | Behind the taverns and in the field: washing, packing, well, hen house, back wall, beds, barn, harvest, vines. |
| `kit.py` | What they share: a climber for any wall, garlands, candles, moss, rings of lit mushrooms, and `thin()`: a shape in fewer triangles. |
| `thrift.py` | What is done to all of it before it is packed: vertices and 4x4s on a grid the eye cannot see, fewer triangles where that saves bytes or many of them, a tree's leaves in the order of where they are. |

Hay and thatch, sand, and dug earth have finishes and paints of their own (`hay` and `grit` in `finish.js`; `stone-hay`, `stone-sand` and `stone-soil` in `paint.js`).

`TOWN_WEST=crane,lodge` builds only those of `own()`, and of the plan only the wall and the ground; `TOWN_PLAN=fold,row-west` adds others of the plan. It is a look at a few things in a minute, never what the site loads.

### Trees

A cypress, a stone pine or an olive is a crown, its wood, and leaves over the crown:

- the crown is a solid: a cypress is fourteen upright flames pressed into one, a pine a pad of needles on each of eight limbs, an olive rounded masses at the ends of its boughs;
- the wood is grown to meet it: `bole()` for a trunk with ridges and a foot of roots, `limb()` for what leaves it. The olive's bole is several stems wound together, with its boughs grown out of it;
- `sow()` sets cards over the crown's skin and gives them as one mesh, a `Leafage`: each corner has the crown's normal, how deep in the crown it is, and its card's number. The site's shader
  cuts the leaves out (`src/world/village/finish.js`, `CUTOUT`).

`export_site.py` makes one young tree of each kind, and the old olive by the library, and lays it whole wherever `layout.py` has one, turned and sized. So a tree by the paving and one at the wall are the
same tree, and another costs a visitor about a hundred bytes, but its triangles count toward the builder's limit each time. At the web's level of detail a tree is a plain lump.

## Rules a model follows

- Metres at true size, +y up, front toward +z, standing on y = 0, centred on x = 0 and z = 0.
  `layout.py` places it in the town, whose origin is the Workshop's centre with south toward +z.
- Three layers: `shell` (never changes), `day`, `night`. Put a piece in a register's layer only if
  that register alone has it. Collision, paths and cameras are authored against `shell`.
- Materials are `stone-<key>` or `lit-<key>` from `palette.py`. A key not in that table fails the build.
- Every piece is a closed solid of one material, but for the cards that leaves, grass, fire and falling water are cut from. No textures, no UVs, no text.
- A generator reads `tkit.web()` wherever it repeats something small (tiles, slates, flutes,
  lattices, studs) and makes fewer, larger ones at the web level. The silhouette does not change.
- Seeds go through `tkit.rng()` and `tkit.h()`, never Python's `hash()`.

## Adding a house

One entry in `layout.HOUSES`:

    'name': (width, depth, centre x, centre z, yaw, [bays], dict(options))

A bay is `{'kind': 'arch' | 'door' | 'round' | 'window' | 'blank'}`. Options are `buildings.house()`'s
keywords: `plaster`, `floors`, `day_roof`, `night_roof`, `awnings`, `dormers`, `chimneys`, `jet`.

## Adding one of the boards' cast

`cast.biped(name, species=..., dress=..., cloth=..., hat=..., ...)` gives a `Rig`; `rig.pose(POSE)`
gives a `Model`. `cast_place.pair(M, day, night)` puts two occupants on one spot. A figure's parts
are each bound to one bone, so any pose is a rotation a bone.

### People and creatures, met at a metre

The makers of `folk.py`, `faces.py` and `cloth.py` are for the figures of all four districts: `export_site.py` puts them in place for a district's cast alone (`dressed()`).
`people.RICH` is how many triangles they lay: 0.82 on the piazza, 0.49 in a district. A figure is 13 to 19 thousand there and 9 to 14 here.

- What is finer than a triangle is drawn by the shader and costs no bytes: a person's brows, lashes, the edge of the lips, stubble, blood in the cheeks and the lines years leave.
  `faces.card()` writes where they go beside the figure's bones (`face`), and `fgFace()` in `src/world/village/figures.js` draws them by the same curves the head is sculpted to
  (`brow_y()`, `LID`, `lips()`). Change one and change the other.
- `mould(dear=)` spends triangles where a face is looked at. Pass `hold=0.15` with it: at its old weight the decimator never let those corners go, and a skull went flat for them.
- A face is its numbers (`skin`, `years`, `nose`, `jaw`, `wide`, `brow` ...) and a little more that follows from them (`own()`): the chin's length, the eyes' opening, the tone of the
  skin. Change a number and all of those change with it.
- Those numbers also choose one of eleven forms (`FORMS`, `form_of()`): youth, lean, grown, heavy, elder, stout, woman, maid, matron, crone and child. A form is the skull, the bridge and tip of the
  nose, how full the cheeks are and what the mouth does. A child's has a larger skull, a short nose and no brow; its hair is laid over the skull it has (`hairs()`). The tufts along the brow and the temples lie on scalp and face both: on the scalp alone they sank into the made heads.
- One head serves several people, so each who borrows one is changed: `mien` (how broad, high and deep the head is, and the jaw), `years`, and for the body `build` (breadth, depth, belly,
  limbs, and a child's neck), `frame` (a longer neck, lower shoulders) and `stoop` (degrees). They are numbers in the file and weigh nothing. Keep its breadth and limbs between 0.86 and 1.16: at 1.26 and
  more the sleeves came away from the body, and blind readers took the broad man for a caricature. A stoop above 9 opens a toga behind the elbow.
- To look at one: build it with `--only` into a folder of your own, then `node scripts/shoot-figures.mjs <dir> --only <id> --models <that folder>`. `TOWN_LAID=<file>` keeps where the forge and
  the tables stand between builds, which the piazza's figures otherwise wait minutes for.
- **Who sits** has a lap of its own (`cloth.lap()`), found row by row with rays; where belly and thigh meet the rays cross, and `spanned()` puts the rows back in order, or the cloth lies torn over itself. A hand that rests on a knee
  is an open one, laid on the cloth: a fist lent from somebody with a stick is a stump there, and `palm` (`forecourt.like()`) gives that wearer the lender's other hand in a mirror. Look at everybody who borrows a body, not at its owner alone.
- **What nobody sees of them is left out** (`polish/unseen.py`, called at the end of each `cast()`): fur and hair roots, the backs of eyes, the inside of a closed hand, skin and cloth under other cloth.
  A triangle stays if a ray from it gets out in any pose of its own figure or of anybody who borrows from that one; 2 cm more stay under every edge below the head, and what is held and the
  cloth the site sews stay whole. A new way to move or to lend (`figures.js`) needs its pose in `moods()` or its case in `views()`, or it can open a hole. A figure made with `--only` keeps
  everything, since who borrows from it is not there: make the whole cast again before the files are committed.

## Adding one of the site's figures

A function in `forecourt.py` that makes a `Person`, sets its pose, reaches its hands (`rests()`, `both_ends()`) and dresses it (`person()`), and an entry in `DAY` or `NIGHT`
with the stand it takes. `src/world/village/plan.js` must have the same figure in `CAST` at the same place, and `posts.js` what it opens; `tests/unit/village.test.mjs` holds them together.

### The company: who is about besides the keepers

`COMPANY` in `forecourt.py`, and the one in `districts/south_people.py` for the street, hold everybody there is nothing to ask. A person made from nothing is 40 to 80 kB in the file and one of these is one
or two, because each is built as a pose, a skeleton and what is in the hands, and the site lends the rest (`lent()` in `src/world/village/figures.js`; `src/world/README.md`, "Who is about").

- **An entry** is `'name-d': (x, z, faces, somebody('name-d', height, breadth, pose, lend))`, and the same with `-n` for the animal in that place after hours. `lend` says whose body, whose head, whose hands
  (`limbs`), and `dye`: the lender's cloth by name, then a ramp from `WORN`. Both lenders must be in the same file, so the street borrows from the street.
- **What is held** is made by the pose, and is in the file once: give `holds='whoever-d'` to the second one who carries the same thing in the same hand. Such a figure keeps one tiny face, because
  `export_site.py` cannot write a node without any.
- **Hands do not close.** They are lent as they were made: `client` has a fist and a point, `watcher-d` a fist and a cup, the smiths a grip in each. Choose the lender for what is to be held.
  The build prints `REACH` when a hand misses what it reaches for.
- **What hangs** was made for one arm's position. A toga or a cloak wants `draped()`, which holds that arm so; under an apron or a cloak that is left off its shade is still baked in.
- **Everybody has something of their own** to do or to hold: a roll, a purse, tablets, a lantern, a staff, a loaf, a hand on the hip. A tail that comes through a tunic is left off with `less=('tail',)`.
- **After every build of the figures**, before it is committed: `node world-models/town/near/check-torn.mjs`. It draws every plain figure from 24 places and refuses clothes that are torn worse than in the town
  that was last accepted (`near/torn.json`). Whoever borrows a body tears with it: new feet for one sitting player opened the teller's skirt. Look at the town too; when it is taken, `--accept` writes the new numbers.
  It does not see the coarse copies drawn far off.
- **After it, and after anybody or anything is moved**: `node world-models/town/near/check-inside.mjs`, two minutes, no browser. It says who stands in a stall, a table, a step or one another, by day and after hours, how deep and
  with what. What they sit on, hold or lean on is allowed by name in `near/inside.json`, each with a depth it may not pass. `LOOK=folder` writes pictures; `ONLY=seller-a MOVE=0.3,0,20` asks of another place before it is built.
- **No bell, seen or heard**, and nothing that could pass for one. `node world-models/town/near/check-bells.mjs` measures every shape in the built files, in seconds, and refuses what is broad at its foot and drawn in above; lanterns with
  their light in them, lids, chimney caps and the like are allowed by name and size in `near/bells.json`. It runs with the unit tests. It does not see the rooms behind the doors: look there yourself.
- **Grey hair of somebody near** (`near/people/NAME/person.json`, `"hair"`). `"grey"` does not make grey: it draws that share of the hairs darker. It stays so because everybody signed was
  made with it. Grey at the temples is `"temples"`; `check-person.py` warns when both are there.
- **Colour.** Most of `WORN` is wool and linen as they came, or dyed once and washed since. A strong colour (`people.CLOTH`) goes on one in ten.

**The walk.** `strolling()`, `bowling()` and `chasing()` only set the arms and what they carry. The legs, the path and the pace are the site's (`walk()` in `figures.js`), from the plan.

**The flock.** `pigeon()` is one bird on nine bones, with a closed wing (`fold`) and an open pair (`wing`, `tip`), of which the site shows one or the other. Only the left leg and wings are made: the site turns them over. Four coats and twelve birds are made of it there (`flock()`).
`quill()` makes the open wing: nine flight feathers on the arm with the two bars across, nine on the hand, each lying half over the next, nearly white underneath.
