# Outside the Workshop: detail spec

Second pass on the storyboard's town. The framework is unchanged: one plan, two registers, ten places, the commit graph as the street map. This pass replaces the blockout with modelled architecture, props and cast, and re-renders all 20 boards in both registers.

Every number below is measured from the scripts in `world-models/town/` on 2026-12-21. Nothing in the site's source has changed.

## 1. What changed

| | Blockout (previous boards) | This pass, board level | This pass, web level |
|---|--:|--:|--:|
| Town, Office hours (triangles as placed) | 39,832 | 1,479,096 | 380,464 |
| Town, After hours | 45,632 | 1,300,904 | 397,148 |
| Cast, Office hours | 26,055 | 201,578 | 118,846 |
| Cast, After hours | 52,676 | 219,452 | 147,668 |
| Distinct models | not recorded | 70 | 70, in 133 `.glb` files |
| Distinct figures | not recorded | 133 | 133 rigged `.glb` files |

- Blockout figures are the storyboard's own table (shell plus register layer; cast).
- **Board level** is what the 40 renders show: every tile, flute and voussoir is geometry.
- **Web level** is the same generators at `TOWN_LOD=web`: same silhouettes, coarser repeats. It is what `export.py` writes.
- Web level is 8.7 to 9.6 times the blockout's town and 2.8 to 4.6 times its cast. Section 8 says where that sits against the storyboard's proposed budgets.

## 2. How it is built

- **Same route as the room's props**: headless Blender scripts, GLB out, materials by name, shade baked to vertex colour, no textures, no UVs, no text, no Draco.
- **On top of `world-models/kit.py`**, unchanged. The town's additions are in `world-models/town/tkit.py`.
- **Three layers a model** (storyboard rule one):
  - `shell`: masonry that never changes
  - `day`: Office hours' dressing
  - `night`: After hours' dressing
- **One `.glb` a layer.** A register loads `shell` plus its own layer. Collision, paths and cameras need `shell` only.
- **Deterministic.** Seeds are strings hashed with CRC32 (Python's own `hash()` is salted per run and is not used).
- **Axes**: the room's. Metres, +y up, the Workshop's centre at the origin, south toward +z. The town's ground is y = 0; the Workshop's floor is 0.45 m above it, reached by two treads.

### Files

| File | What it holds |
|---|---|
| `tkit.py` | Geometry as arrays (`Geo`), `scatter`, `loft`, `tube`, `prism`, mouldings, `column`, `voussoirs`, `slab_grid`, the layered `Model` |
| `palette.py` | Every material key with both registers' colours and glow |
| `parts.py` | Walls with openings, both registers' windows, doors, both roofs, dormers, chimneys, timber framing, jetties, lanterns, awnings, cornices |
| `buildings.py` | `house()`: every shop row and street house is one call |
| `civic.py` | The Workshop's exterior, fountain, ground, the line, wall, gate, aqueduct, hills |
| `places.py` | Odeon, fold, garden, shrine, the schola's porch and tower, dovecote |
| `props.py` | Stalls, tables, cart, laundry and lamp lines, forge, oven, counting table, busts, signs, braziers |
| `flora.py` | Cypress, stone pine, olive, box, vines, flower beds, lit mushrooms |
| `cast.py` | Four rigs, 15 head kinds, wardrobe, 16 biped poses and the animal poses |
| `cast_place.py` | Who stands where in each register; what each board shows of the companion and the sky |
| `layout.py` | The plan: every placement, and the 20 cameras |
| `stage.py`, `boards.py` | The storyboard's shaders, lights, sky and renders. The site does not use these |
| `export.py` | GLBs, `town.json`, `town-palette.json`, `manifest.json` |

### Commands

    python world-models/town/boards.py day night --out DIR     # the 40 boards
    python world-models/town/boards.py night --only 05,09      # some of them
    python world-models/town/export.py --out DIR               # every .glb and the three .json files
    TOWN_SAMPLES=12 TOWN_SCALE=50 python .../boards.py day     # a quick look

- Run here with the `bpy` 5.2.6 Python module. The scripts import `bpy` first, so they also run as `blender --background --python`.
- `scripts/build-world-models.mjs` does not know about `town/` yet. Wiring it in is a site change and was left alone.

## 3. Materials

- The room's rule holds: `stone-<key>` is a matte surface the register re-tints, `lit-<key>` is self-lit.
- 78 keys, 64 `stone-` and 14 `lit-`. All are in `palette.py` and written to `town-palette.json` as `{day, night, finish, glow}`.
- A `lit-` key can be unlit in one register. `lit-line` is bronze by day and light after hours: one material, one mesh.
- `finish` only tells the storyboard's shader how to vary a flat colour (each stone, tile or leaf gets its own tone from its mesh island; plaster stains slowly). The site paints by key alone.
- **New to `src/world/palette.js`**: a `town` table for these keys. Not written into the site.

| Family | Keys |
|---|---|
| Masonry | travertine, marble, granite, tufa, brick, lead, plaster, plaster-ochre, plaster-rose, dado, paving, paving-inset, basalt, earth, grass, hill, dark |
| Register dressing | tile, slate, timber, timber-dark, infill, thatch |
| Metal, clay, cloth | bronze, iron, gold, clay, rope, cloth-violet, -red, -cream, -blue, -ochre, -green, -brown, -teal, bread |
| Growth | leaf-cypress, leaf-pine, leaf-olive, leaf-box, bark, fruit-red, fruit-gold, fruit-plum |
| Cast | skin, skin-deep, hair, hair-grey, fur-tan, -brown, -grey, -white, -black, -fox, -green, scale-teal, -red, -gold, membrane, horn, beak, feather, eye |
| Self-lit | line, node, window, lamp, fire, ember, violet, cyan, magenta, water, wisp, eye, seal, beam |

## 4. Architecture: what is now modelled

### The house generator (9 buildings)

| Part | Shell | Office hours | After hours |
|---|---|---|---|
| Ground floor | 0.5 m walls with real openings, plinth, red dado with a stone line, quoins, string course | | |
| Shop arch | Voussoirs with keystone and imposts, a dark room behind, masonry counter with sunk jars, shelves of pots | Cloth awning with scalloped valance on poles | Iron bracket lantern |
| Door | Stone frame with hood, two boarded leaves, ledges, studs, ring pulls | | |
| Small window | Stone frame, iron bars | | Lit from inside |
| Upper storey | | Plaster wall, window with sill on corbels, hood, wooden lattice, louvred shutters (some ajar), modillion cornice | Jettied 0.5 m on joist ends and a bressummer; posts, rails, braces and saltires over infill; leaded casements, flower boxes, plank shutters |
| Roof | | Tegulae with imbrices, antefixes, hip and ridge cover tiles, rafter ends | Slate courses of varied width, ridge roll, bargeboards, framed gables, finials, dormers, brick chimneys with pots |
| Burrow door (domus) | Round-headed opening | Plain boarded door | Round green door, brass knob and hinges, lit mat |

### Fixed works

- **The Workshop**: drum 15.6 m in radius with plinth and three cornices; 25 brick relieving arches; 6 slits lit violet after hours; six stepped rings; lead dome with 48 standing seams to a bronze oculus rim; the joining block; door case with bronze leaves folded open.
- **Portico**: 16 fluted Corinthian columns (24 flutes, two rows of leaves, volutes, hollow-sided abacus) on Attic bases; architrave in three fasciae; dentils; cornice; pediment with raking cornice and modillions; the seal (bronze by day, lit after hours); acroteria; tiled roof; coffered ceiling beams.
- **Inside, as a stand-in only**: floor, cornice, a coffered dome of 5 rings by 28 with three steps a coffer. Enough for boards 02 and 20. The real room is not rebuilt here.
- **Piazza**: 30 fields of staggered slabs between inset bands, each slab its own stone with an open joint.
- **Cardo**: cambered basalt stones with cart ruts, travertine kerbs, raised footways, three sets of stepping stones.
- **The line**: bronze strip 0.34 m wide standing 12 mm proud, a ring round the fountain, 11 nodes. It rides the road's crown on the cardo.
- **Fountain**: octagonal basin on two steps with moulded rim and panelled faces, baluster, two bowls, bronze pine cone with scales, 16 falling streams.
- **Wall**: coursed tufa blocks of varied length on the north, west and south, coping, merlons with gabled caps.
- **Gate**: two towers with plinths, string courses and merlons; arrow loops; guard-room doors; double arch; portcullis down; banners (red, then violet); braziers after hours.
- **Aqueduct**: 30 arches on piers with pilaster strips, brick voussoirs both faces, string course, channel with water (lit after hours).

### Places

| # | Place | Modelled |
|---|---|---|
| 1 | Fold | 41 stakes with 7 woven withies, hurdle gate, trough, hay, shed (tiled by day, thatched after hours) |
| 2 | Odeon | 5 tiers in half rings with nosings, 3 radial stairs, end walls, orchestra, stage with niched front, scaenae frons of three doors with two orders of columns, niches with busts, hangings, 9 lip lamps after hours |
| 3 | West row | House generator, 6 shop bays; two tavern tables with stools, board game by day, cards and mugs after hours |
| 4 | Smithy | House; hearth under a brick hood and stack, coal bed, bellows, anvil on a stump, quench trough, tool rack |
| 5 | Counting house | House; table with coin stacks, abacus, balance, strongbox; the hoard after hours (260 coins) |
| 6 | Schola | House with gabled roof; porch of 6 Tuscan columns, lean-to roof, lecterns, scroll rack; round tower with candle-snuffer roof after hours |
| 7 | Shrine | Podium with mouldings, 7 steps between cheek walls, 6 Corinthian columns, cella with pilasters and bronze doors, entablature with dentils, pediment, tiled roof, altar; 6 herms by day, empty plinths after hours; lanterns in the old olive after hours |
| 8 | Domus | House, 3 storeys by day, burrow door |
| 9 | Garden | Coped walls, arched gate with open leaves, 4 beds edged in stone and box, pool, pergola on 4 columns with vines, urns, bench; flowers by day, lit mushrooms after hours |
| 10 | Dovecote | Tower with 5 ledges of nest holes each side, counter under an arch, pigeonhole rack with letters, a seed scoop; tiled pyramid by day, slate spire with lantern after hours |

### Measured, by part

| Part | Board: shell | day | night | Web: shell | day | night | Web kB |
|---|--:|--:|--:|--:|--:|--:|--:|
| The Workshop: drum, dome, portico, doors | 173,336 | 0 | 128 | 46,000 | 0 | 128 | 1,702 |
| Ground, paving, cardo, the line | 57,788 | 0 | 0 | 5,288 | 0 | 0 | 226 |
| Fountain | 4,992 | 0 | 0 | 2,560 | 0 | 0 | 97 |
| Town wall and gate | 149,080 | 568 | 876 | 26,024 | 80 | 388 | 1,184 |
| Aqueduct | 50,652 | 0 | 0 | 27,208 | 0 | 0 | 1,225 |
| 1 Fold | 10,484 | 8,480 | 444 | 2,708 | 396 | 228 | 179 |
| 2 Odeon | 43,844 | 712 | 1,180 | 12,644 | 64 | 532 | 500 |
| 3 West row (Grandline) and its tables | 18,588 | 108,584 | 81,118 | 15,140 | 17,428 | 20,202 | 2,601 |
| 4 Smithy and forge (recask) | 7,774 | 51,088 | 38,138 | 4,518 | 8,980 | 12,706 | 1,303 |
| 5 Counting house and mensa (mortgage-ops) | 7,668 | 49,224 | 48,662 | 4,640 | 8,836 | 13,898 | 1,367 |
| Bakery and oven | 12,160 | 50,748 | 36,390 | 8,596 | 9,312 | 11,658 | 1,436 |
| 6 Schola, porch and tower (Research Loop) | 19,912 | 87,748 | 68,816 | 9,444 | 13,400 | 18,076 | 1,993 |
| 7 Shrine and the old olive (Family Tree) | 46,484 | 2,664 | 264 | 9,384 | 2,664 | 264 | 468 |
| 8 Domus (Raine’s Handbook) | 8,436 | 90,952 | 56,930 | 5,744 | 22,580 | 17,174 | 2,230 |
| 9 Walled garden (Evergreen) | 23,162 | 8,088 | 41,674 | 6,710 | 3,528 | 12,998 | 1,051 |
| 10 Dovecote (x-bookmarks + claude-sync) | 23,204 | 18,788 | 3,890 | 2,404 | 1,844 | 2,098 | 333 |
| Cardo houses: two insulae, south-east house | 27,984 | 193,480 | 118,104 | 18,936 | 43,528 | 37,128 | 4,854 |
| Street dressing: stalls, cart, lines, braziers, benches, amphorae, pots | 28,056 | 13,224 | 9,542 | 20,644 | 4,468 | 6,314 | 1,533 |
| Trees: 9 pines, 14 cypresses, 12 olives inside; 22 outside | 71,296 | 0 | 0 | 13,916 | 0 | 0 | 136 |
| Hills | 9,848 | 0 | 0 | 848 | 0 | 0 | 23 |
| **All of the above, as placed** | **794,748** | **684,348** | **506,156** | **243,356** | **137,108** | **153,792** | **24,441** |

- Board level: Office hours is shell plus day; After hours is shell plus night.
- Web kB is the sum of that part's `.glb` files, all three layers.

## 5. Cast

### Rigs

| Rig | Bones | Figures | Triangles, board (min / median / max) | Triangles, web | Web kB, all |
|---|--:|--:|--:|--:|--:|
| Biped | 19 | 105 | 2,320 / 2,696 / 3,804 | 1,400 / 1,684 / 2,628 | 12,595 |
| Quadruped | 16 | 10 | 1,280 / 1,362 / 2,240 | 840 / 892 / 980 | 719 |
| Dragon | 30 | 14 | 3,472 | 2,432 | 2,485 |
| Bird | 9 | 4 | 344 / 1,192 / 1,202 | 164 / 788 / 798 | 236 |

- **Figures carry no baked shade.** Their `.glb` files hold positions, normals, joints and weights.
- **Rigid skinning.** Every part is bound to one bone at weight 1; joints are overlapping balls, so a pose is one matrix a bone and nothing tears. `export.py` writes each figure in its bind pose with armature and vertex groups.
- **One dragon rig at six sizes**: pocket drake 0.2, hatchling 0.3, hoard drake 0.34, wyrmling 0.42, roosting drake 0.5, great dragon 6.8 (wings about 34 m). The great dragon is 16 times the wyrmling; the storyboard said 14.
- **Four figures are over the proposed 2,500 at web level**: the two legionaries and the two dragon-kin, at 2,628 with armour, helmet and crest.
- **No clips.** Idle, move and react are not authored. The boards use the static poses in `cast.py`.
- **Held things are not on the rigs**: staff, crook, hammer, spear, shield, lyre, peel, mask, jar, bowl, orb and satchel are placed in the hand at pose time, for the boards only.

### What a figure is made of

- **Human head**: skull, jaw, nose, ears, eyes, brows; three hair styles (cropped, dressed with a knot, fringe and beard).
- **Animal heads (14)**: boar, cat, mouse, badger, raccoon, owl, stag, hedgehog, crow, goat, fox, frog, bear, dragon-kin. Each has its own muzzle, ears and marks (tusks, mask, stripe, antlers, horns, spines, facial discs).
- **Dress**: tunic, robe, toga with the fold over the left shoulder, seated; pleated hems; belt, sash, cloak, apron, banded armour.
- **Hats**: helmet with crest, pointed hat, straw hat, baker's cap, wreath, hood, veil.
- **Tails**: thin, brush, ringed, scaled, curled, stub.
- **Quadrupeds**: dog, sheep (wool clumps), donkey (mane, long ears), cat, pack lizard (spines, splayed legs).
- **Dragon**: 4-bone neck, jaw, horns, brow ridges, frills, teeth, back spines, 5-bone tail with a blade, clawed feet, wings of three fingers with scalloped membranes in three panels.
- **Birds**: eagle, pigeon, crow and bat; feathered wings in two bones.

### Slots

Every slot in the storyboard's cast table is filled in both registers on the same spot, facing the same way, in the same pose.

| Where | Office hours | After hours |
|---|---|---|
| Fold | Shepherd with a crook, black dog, 8 sheep | Goat with a lit crook, 7 hatchlings in the fold and 1 on the fence |
| Odeon | Actor with a mask, 6 seated | Cat illusionist, 5 lights, 6 seated |
| Tavern table | Two players, a watcher | Boar, cat, a mouse |
| Anvil | Bronze-caster, a boy at the bellows | Badger smith, a mouse at the bellows |
| Counting table | Money-changer, client | Raccoon, client, a drake on the hoard |
| Schola steps | Scholar, 4 listeners (one a child) | Owl sage with a light, 4 listeners |
| Shrine | Priestess | Stag druid with a lit staff, 9 lanterns in the olive |
| Domus door | Mother and child | Mouse family of three |
| Garden | Gardener, cat on the wall | Hedgehog gardener, pocket drake |
| Dovecote | Courier, 7 pigeons | Crow postmaster, 9 bats |
| Steps | Dog | Wyrmling |
| Fountain rim | Lyre player | Frog bard |
| Piazza floor | 11 pigeons | 16 wisps |
| Cardo | Donkey, cart, driver | Pack lizard, cart, driver |
| Cardo | Two children and a hoop | Two mice and a wisp |
| Bakery | Baker with a peel | Bear baker |
| Gate | Two legionaries | Two dragon-kin |
| Stalls (3) | Seller and customer each | Seller and customer each |
| About the town | 12 townspeople | 12 animal folk |
| Pediment and dome | Eagle | Great dragon |
| Aqueduct | Running water | 3 roosting drakes, the channel lit |

- **Added beyond the table**: the second tavern table (2 seated), the bellows boy, a fourth listener, 12 townspeople, two more stalls' sellers and customers.

## 6. Light and atmosphere (boards only)

- **Office hours**: physical sky, sun at 41 degrees in the south-west; 3 lamps (forge, oven, the room's stand-in light).
- **After hours**: indigo sky with three aurora curtains in the page's cyan, magenta and violet, and stars; a cool moon from the south-east; 96 lamps.
- **Every lamp is listed in `town.json`** under `lights`, by model, with its layer, position, colour key and watts: lanterns, lamp strings, braziers, the forge, the fountain, garden beds, stage, tower, dovecote, the oculus and the seal.
- **Not in the file**: the three lamps carried by figures (the goatherd's crook, the owl's light, the druid's staff). They are set at pose time.
- **Bloom** is added after the render, to stand in for the site's glow pass.
- Renders: Cycles on CPU, 1600 by 900, 22 samples by day and 36 after hours, denoised, AgX.

## 7. Delivered

| What | Where | Count |
|---|---|--:|
| Boards | `boards/NN-name-{day,night}.webp` in the storyboard | 40 |
| Scripts | `world-models/town/*.py` | 14 |
| Models | `models/<name>-<layer>.glb` | 133 |
| Rigged figures | `models/cast/<name>.glb` | 133 |
| Plan | `models/town.json`: 132 placements, 174 cast placements, anchors, lights, the line's branches, 20 cameras | 1 |
| Palette | `models/town-palette.json` | 1 |
| Manifest | `models/manifest.json`: triangles, bytes and materials of every file | 1 |

## 8. Budgets

| Measure | Storyboard proposal | Web level, measured | Verdict |
|---|--:|--:|---|
| Triangles a figure | 2,500 | median 1,684, max 2,628 | 4 of 133 over, by 128 |
| Town triangles, one register | none set (blockout 39,832 and 45,632) | 380,464 day, 397,148 night | 8.7 to 9.6 times the blockout |
| Cast triangles, one register | none set (blockout 26,055 and 52,676) | 118,846 day, 147,668 night | 2.8 to 4.6 times the blockout |
| Model files | none set | 24,647 kB in 133 files | No budget to compare |
| Cast files | none set | 16,037 kB in 133 files | No budget to compare |
| Room's prop budgets (2.5 MB, 90,000 triangles) | for the room | not comparable | The town is a second scene |

- **Where web-level triangles go** (Office hours): the nine houses hold 46% of the town (upper storeys and roofs), the Workshop 12%, wall, gate and aqueduct 14%.
- **Cast files are the larger risk**: 133 figures at about 120 kB each. Figures on one rig share a skeleton but not a mesh.
- **Three ways down, none taken here**:
  - Instance the house parts (one window, one tile strip, drawn many times) instead of baking each house to its own mesh.
  - Build the cast from shared body meshes with swapped heads and tint by material, instead of one mesh a figure.
  - Add a third level below `web` for the cardo's far end and the aerial.
- **Not measured**: draw calls, memory, frame time. Those need the engine.

## 9. Not done

- **The original scene script was not recoverable.** It is in an untracked `storyboard/` folder on your machine. The town was rebuilt from the approved boards and the plan image at 8.3 px to the metre.
- **Framing drift**: all 20 cameras were re-authored by eye from the old boards. Board 03 stands in the portico between two columns, not in the doorway.
- **Chosen here, where the old boards did not settle it**: the odeon is 5 tiers and 9.65 m in outer radius, to clear the aqueduct; the garden gate is 3.6 m wide; the shrine's herms and the old olive stand on its cardo side, where board 08 sees them; the line's branch to the odeon ends at the north side entrance.
- **Animation clips**: none.
- **Collision**: not built. `shell` layers are what it would rasterize.
- **Faces and hands**: modelled, simple. Hands are mittens with a thumb. No painted character sheets were made.
- **Interior**: a stand-in. Boards 02 and 20 do not show the real room.
- **Sound**: not designed.
- **Site wiring**: `build-world-models.mjs`, `palette.js`, loaders, the airlock. Untouched.
