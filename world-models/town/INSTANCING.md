# Instanced export (forecourt slice)

`python world-models/town/export_instanced.py --slice forecourt --out DIR`

Same generators and the same detail as the boards. Nothing repeated is written twice.

| File | Holds |
|---|---|
| `parts.glb` | Each piece that `tkit.scatter()` lays more than once, one mesh each, named by content hash |
| `instances.json`, `instances.bin` | Per model and layer: part, material key, count, byte offset; one 3x4 float32 matrix an instance, in the room's axes |
| `<model>-<layer>.glb` | Geometry made once, with baked shade (as `export.py` writes it) |
| `cast-parts.glb` | Every distinct part of every figure at unit size |
| `cast.json` | Skeletons (bone, parent, head at unit size) and each figure as `[part, bone, material]` rows plus a size |
| `manifest.json` | Triangles and bytes |

- A figure's parts are each rigid to one bone, so a part is a node under its bone: no skinning.
- Figures of different heights share parts; all dragon sizes share one set.
- A mirroring placement uses the part's mirror image, so no instance matrix has a negative determinant.
- Instanced parts carry no baked shade (one mesh, many places). Static files still do.
- `--slice town` runs every model. House parts (windows, shutters, lattices, framing, voussoirs) are not yet laid with `scatter()`, so that slice is still heavy.
