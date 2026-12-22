# The town

What stands outside the Workshop's south door: the storyboard's Roman town by Office hours and
its dragons and animal folk After hours. Headless Blender scripts are the source; the boards and
the `.glb` files are built artefacts. The method is the room's (`world-models/README.md`,
`world-models/kit.py`), and this folder stands on that kit without changing it.

`DETAIL-SPEC.md` beside this file says what is modelled, what it measures and what is not done.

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

- What the site loads is `export_site.py` (run by `node scripts/build-village-models.mjs`): the forecourt slice, three files, format at
  the top of the script. `export.py` and `export_instanced.py` are not used by the site.
- `boards.py` needs `cv2` for its bloom, which Blender's own Python lacks.

## Rules a model follows

- Metres at true size, +y up, front toward +z, standing on y = 0, centred on x = 0 and z = 0.
  `layout.py` places it in the town, whose origin is the Workshop's centre with south toward +z.
- Three layers: `shell` (never changes), `day`, `night`. Put a piece in a register's layer only if
  that register alone has it. Collision, paths and cameras are authored against `shell`.
- Materials are `stone-<key>` or `lit-<key>` from `palette.py`. A key not in that table fails the build.
- Every piece is a closed solid of one material. No textures, no UVs, no text.
- A generator reads `tkit.web()` wherever it repeats something small (tiles, slates, flutes,
  lattices, studs) and makes fewer, larger ones at the web level. The silhouette does not change.
- Seeds go through `tkit.rng()` and `tkit.h()`, never Python's `hash()`.

## Adding a house

One entry in `layout.HOUSES`:

    'name': (width, depth, centre x, centre z, yaw, [bays], dict(options))

A bay is `{'kind': 'arch' | 'door' | 'round' | 'window' | 'blank'}`. Options are `buildings.house()`'s
keywords: `plaster`, `floors`, `day_roof`, `night_roof`, `awnings`, `dormers`, `chimneys`, `jet`.

## Adding one of the cast

`cast.biped(name, species=..., dress=..., cloth=..., hat=..., ...)` gives a `Rig`; `rig.pose(POSE)`
gives a `Model`. `cast_place.pair(M, day, night)` puts two occupants on one spot. A figure's parts
are each bound to one bone, so any pose is a rotation a bone.
