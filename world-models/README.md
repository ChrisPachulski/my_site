# World models

The room's modelled props: headless Blender scripts are the source, the `.glb` files in
`public/world/models/` are built artefacts. The shell of the room stays procedural; only furniture and
objects that read better modelled than drawn come from here (SPEC.md, "Modelled props"). The method is
herdr-world's (`~/herdr-world/world/droids/kit.py`, `world/ships/blender/README.md`).

## The one command

From the repo root:

    node scripts/build-world-models.mjs

That rebuilds every prop, checks each `.glb` and the budgets, and exits 1 with a `FAILED:` line when
anything is wrong. `node scripts/build-world-models.mjs table chair` rebuilds only those;
`--preview DIR` also renders quick Workbench views of each prop into DIR (the shade shows as the
vertex colour). Blender comes from `BLENDER`, else the platform's default install
(`/Applications/Blender.app/...` on macOS, the newest `Program Files\Blender Foundation\Blender *` on
Windows, `blender` on the PATH elsewhere). Built with Blender 5.2 LTS. The builds are deterministic:
the same scripts give byte-identical files, so a rebuild with no change shows no diff.
**Not certain with Blender 5.3.1:** what is added to a bmesh after a bevel (`join`, `dice`) can lie in another order each time, the shape being the same. `kit.py` has no mend for it; the town's is `tidy()` in `town/tkit.py`. Look at that before the room is built again.

What it prints, per prop: `<prop>: N triangles, K kB, materials ...`, then the totals against the
budgets. Lines starting `FAILED:` or `WARNING:` come from Blender or from the checks.

`room/order.py` is the one script that is not a prop: the parts of the room's own architecture that are carved
or repeat, several objects in one `order.glb`, set in place by `src/world/order.js` (`src/world/README.md`, "The order").
Build it with `node scripts/build-world-models.mjs room/order`.

## Adding a prop

1. Write `world-models/<prop>.py` (copy `table.py`): a `build(prop)` that adds pieces, and a main
   that calls `kit.run('<prop>', build, [materials], views=..., shade=...)`.
2. Run `node scripts/build-world-models.mjs <prop> --preview /tmp/look` and look at the views.
3. In the station, load it with `await rig.loadModel('<prop>')`, re-tint it by material name (below),
   and keep the code-built stand-in for when the model does not load (it resolves null; nothing is
   logged as an error). `src/world/stations/table.js` is the worked example: `models()` loads with
   the fallback, `painter()` re-tints, and each piece is either the model or its stand-in.
4. Prove it: `node world-models/compare.mjs <station> [cam ...]` renders the station's cameras
   (walk and close by default) in the real engine, night and day, code-built on the left and
   modelled on the right, into `world-models/evidence/<station>-<cam>-<mode>.png`, and prints the
   draw calls and triangles of each half. Look at every pair. A model replaces its stand-in only
   where it is plainly better; if it is not, leave the station on its stand-in and say so.

## Coordinates

Metres at true size, +y up, the prop's front toward +z, what stands on the floor at y = 0, centred
on x = 0 and z = 0. That is the station's local frame, so a prop drops in where its stand-in stood
(the table's playing surface is at y = 0.68 in both). The kit turns it to Blender's axes only as it
writes.

## Materials: named, re-tinted by the room

One `.glb` serves night and day: the room paints each material by its name at load.

| name | the room paints it |
|---|---|
| `stone-<key>` | `rig.stone(palette.stone[<key>], { ao: true })`: trim, seam, floor, wall, inset, ... |
| `lit-<key>` | `rig.lit(palette.role[<key>], strength)`: violet, sapphire, fire, cryo, ... |

The build fails on any other name. The colours in the `.glb` are only what the previews show.

## Rules of the geometry

- Every piece is a closed solid of one material (`prop.add(material, bmesh)`).
- No two faces in one plane on top of each other: they flicker. Stand a piece at least a
  millimetre proud or sink it; never flush.
- Pieces sink into what they sit on: a foot goes 1 cm under the floor, a rail 3 mm into its post.
- Chamfers sized to the thing: 5 to 8 mm on a slab, 3 to 4 mm on a post. The room's vocabulary is
  crisp stepped planes: no curved mouldings, no ornament.
- No text, no images, no UVs in a model: words stay on the station's canvas textures.
- `kit.dice(bm, step)` before a large flat piece: the occlusion is baked per vertex, so a big face
  needs vertices across it to show the shade. 0.12 to 0.15 m suits furniture.
- Budgets: 300 kB and 12000 triangles a prop; 2.5 MB and 90000 triangles for all props. The build
  checks them. A piece costs about 43 to 58 bytes a triangle.

## The kit (`kit.py`)

Shapes, each a new bmesh in the room's axes:
- `box(w, h, d, at, bevel)`, `block(x0, x1, y0, y1, z0, z1, bevel)` (by its extents)
- `cylinder(r, h, at, segments, bevel, r2)`, `lathe(profile, segments)`

Changing a shape: `move`, `turn(bm, axis, degrees, about)`, `mirror(bm, axis)`, `copy`, `join(*parts)`
(one material only), `carve(bm, cutter, keep)` (exact boolean: DIFFERENCE, INTERSECT, UNION),
`dice(bm, step)`, `bounds(bm)`.

The prop: `Prop(name, materials, budget)` with `add(material, bm, smooth=30)`; `finish(rays, reach,
floor, ground)` bakes the shade (each vertex counts the rays over its hemisphere that meet the prop
or the floor within `reach`; `floor` is a height under which it darkens a little more) and joins the
pieces; `write(path)`; `preview(dir, views)`. `run(name, build, materials, views, shade, budget)` is
the whole of a prop file's main.

The shade lands in COLOR_0 as 0.35 (closed in) to 1.0 (open), multiplied into the stone's colour in
the room.

## Props

| prop | station | triangles | size |
|---|---|---|---|
| `table` | table: the stone top with the playmat recess and the violet hairline round its edge, the reveal under it, the trestle base | 3092 | 131 kB |
| `chair` | table: the two seats (one model, placed twice) | 1332 | 76 kB |
| `edu-plaque` | education: a plaque's mount (one model, placed once per entry): the back panel, the two-step frame round the recessed slab, the sill with the violet hairline under its lip | 1724 | 79 kB |
| `resume-plaque` | resume: a commit plaque's mount on the gallery (one model, placed once per landing): the body, the frame round its room face, the coping, the stepped foot with the violet hairline along its lip | 2780 | 123 kB |
| `room/order` | the room itself: a pilaster, the newel, a baluster, the gallery's console, the pine cone, a rosette, the string's scroll | 5583 | 287 kB |
