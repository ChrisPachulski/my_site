# The instanced export: python export_instanced.py [--slice forecourt|town] [--out DIR]
#
# Same generators, same detail as the boards, but nothing repeated is written twice:
#   parts.glb                 every piece that scatter() lays more than once, one mesh each
#   instances.bin / .json     for each model and layer: which part, which material, and a 3x4 matrix an instance
#   <model>-<layer>.glb       what is left: the geometry that is made once, with the baked shade
#   cast-parts.glb            every distinct part of every figure at unit size, one mesh each
#   cast.json                 the skeletons, and each figure as a list of (part, bone, material) and a size
#   manifest.json             triangles and bytes, beside what the baked export of the same things weighs
# A figure's parts are each rigid to one bone, so the site needs no skinning: a part is a node under
# its bone. Two figures of different heights share parts; so do all the dragons.
import hashlib
import json
import os
import sys

os.environ['TOWN_LOD'] = os.environ.get('TOWN_LOD', 'board')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy                                                   # noqa: E402
import numpy as np                                           # noqa: E402

import cast as C                                             # noqa: E402
import cast_place                                            # noqa: E402
import export                                                # noqa: E402
import layout                                                # noqa: E402
import palette                                               # noqa: E402
import tkit                                                  # noqa: E402

FORECOURT = {'models': ('rotunda', 'fountain', 'line', 'ground', 'table-tavern', 'forge', 'mensa'),
             'figures': ('dog-wait', 'wyrmling-wait', 'player-d0', 'player-n0', 'caster', 'badger-smith', 'changer', 'raccoon-banker'),
             'ground': lambda x, z: abs(x) <= 38.0 and z <= 80.2}


def key_of(g, unit=1.0):
    h = hashlib.sha1()
    h.update(np.round(g.V / unit, 4).astype(np.float32).tobytes())
    h.update(g.L.astype(np.int32).tobytes())
    h.update(g.C.astype(np.int16).tobytes())
    return h.hexdigest()[:12]


def write_many(path, meshes):
    """One .glb holding each (name, Geo) as its own mesh."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = export.preview_material('stone-travertine')
    for name, g in meshes:
        mesh = tkit.mesh_from(g, name, smooth=38.0)
        mesh.materials.append(mat)
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(ob)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True, export_normals=True, export_texcoords=False, export_tangents=False,
                              export_materials='NONE', export_vertex_color='NONE', export_draco_mesh_compression_enable=False, export_cameras=False, export_lights=False,
                              export_animations=False, export_extras=False)
    return os.path.getsize(path)


def main(argv):
    which = argv[argv.index('--slice') + 1] if '--slice' in argv else 'forecourt'
    out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(tkit.kit.ROOT, 'public', 'world', 'models', 'town-' + which)
    os.makedirs(out, exist_ok=True)
    items = layout.town()
    cast_items = cast_place.cast()
    models = {}
    for group in (items, cast_items):
        for model, M, reg, *tag in group:
            if model.name not in C.REGISTRY:
                models.setdefault(model.name, model)
    if which == 'forecourt':
        models = {n: m for n, m in models.items() if n in FORECOURT['models']}
        rigs = {n: C.REGISTRY[n] for n in FORECOURT['figures']}
    else:
        rigs = dict(C.REGISTRY)

    parts, index, blob = {}, {}, []
    man = {'slice': which, 'lod': tkit.LOD, 'static': {}, 'baked_triangles': 0, 'instances': 0, 'instanced_triangles_drawn': 0}
    check = {'verts': 0, 'sum': np.zeros(3), 'baked_verts': 0, 'baked_sum': np.zeros(3)}
    offset = 0
    for name, model in models.items():
        keep = FORECOURT['ground'] if (which == 'forecourt' and name == 'ground') else None
        for layer in tkit.LAYERS:
            static, recs = {}, []
            for (lay, mat), geos in model.parts.items():
                if lay != layer:
                    continue
                for g in geos:
                    if isinstance(g, tkit.Scattered) and len(g.mats) > 1:
                        mats = [M for M in g.mats if keep is None or keep(M[0, 3], M[2, 3])]
                        if keep is None:
                            check['baked_verts'] += len(g.V)
                            check['baked_sum'] += g.V.sum(axis=0)
                        else:
                            B = np.concatenate([g.proto.V @ M[:3, :3].T + M[:3, 3] for M in mats]) if mats else np.zeros((0, 3))
                            check['baked_verts'] += len(B)
                            check['baked_sum'] += B.sum(axis=0)
                        # a mirroring matrix would turn an instance inside out: those use the part's mirror image instead
                        flip = np.diag([-1.0, 1.0, 1.0, 1.0])
                        for proto, group in ((g.proto, [M for M in mats if np.linalg.det(M[:3, :3]) > 0]), (g.proto.mirrored('x'), [M @ flip for M in mats if np.linalg.det(M[:3, :3]) < 0])):
                            if not group:
                                continue
                            k = key_of(proto)
                            parts.setdefault(k, proto)
                            A = np.array([M[:3, :] for M in group], dtype=np.float32)
                            # check: the part through its matrices is the baked geometry (vertex count and centroid)
                            R = np.concatenate([proto.V @ M[:3, :3].T + M[:3, 3] for M in A.astype(np.float64)])
                            check['verts'] += len(R)
                            check['sum'] += R.sum(axis=0)
                            blob.append(A.tobytes())
                            recs.append({'part': k, 'material': mat, 'count': len(group), 'offset': offset})
                            offset += A.nbytes
                            man['instances'] += len(group)
                            man['instanced_triangles_drawn'] += proto.tris * len(group)
                            man['baked_triangles'] += proto.tris * len(group)
                    else:
                        if keep is not None:
                            c = (g.V.min(axis=0) + g.V.max(axis=0)) / 2
                            if not keep(c[0], c[2]):
                                continue
                        static.setdefault(mat, []).append(g)
                        man['baked_triangles'] += g.tris
            if recs:
                index.setdefault(name, {})[layer] = recs
            if static:
                merged = {mat: tkit.merge(gs) for mat, gs in static.items()}
                order = list(merged)
                shades = dict(zip(order, export.shade([merged[k] for k in order], floor=name != 'hills')))
                fn = '%s-%s.glb' % (name, layer)
                size = export.write_glb(os.path.join(out, fn), fn[:-4], merged, shades)
                man['static'][fn[:-4]] = {'triangles': sum(g.tris for g in merged.values()), 'bytes': size}
    man['verify'] = {'instanced_vertices': check['verts'], 'baked_vertices': check['baked_verts'], 'centroid_error_m': float(np.abs(check['sum'] / max(1, check['verts']) - check['baked_sum'] / max(1, check['baked_verts'])).max())}
    order = sorted(parts)
    man['parts'] = {'files': 1, 'unique': len(order), 'triangles': sum(parts[k].tris for k in order), 'bytes': write_many(os.path.join(out, 'parts.glb'), [(k, parts[k]) for k in order]) if order else 0}
    with open(os.path.join(out, 'instances.bin'), 'wb') as f:
        f.write(b''.join(blob))
    with open(os.path.join(out, 'instances.json'), 'w') as f:
        json.dump({'layout': '3x4 float32 row-major, the room\'s axes', 'models': index}, f)
    man['instances_bytes'] = offset + os.path.getsize(os.path.join(out, 'instances.json'))

    # the cast: distinct parts at unit size, and figures as recipes
    cparts, figures, skeletons = {}, {}, {}
    baked = 0
    for name, rig in rigs.items():
        u = rig.unit
        sk = hashlib.sha1(json.dumps([[b, p, [round(v / u, 4) for v in h]] for b, (p, h) in rig.bones.items()]).encode()).hexdigest()[:10]
        skeletons.setdefault(sk, {b: {'parent': p, 'head': [round(v / u, 4) for v in h]} for b, (p, h) in rig.bones.items()})
        recipe = []
        for bone, mat, g in rig.parts:
            k = key_of(g, u)
            if k not in cparts:
                cparts[k] = tkit.Geo(g.V / u, g.L, g.C)
            recipe.append([k, bone, mat])
            baked += g.tris
        figures[name] = {'skeleton': sk, 'size': round(u, 4), 'parts': recipe}
    corder = sorted(cparts)
    man['cast'] = {'figures': len(figures), 'skeletons': len(skeletons), 'baked_triangles': baked, 'unique_parts': len(corder), 'unique_triangles': sum(cparts[k].tris for k in corder),
                   'part_uses': sum(len(f['parts']) for f in figures.values()),
                   'bytes': (write_many(os.path.join(out, 'cast-parts.glb'), [(k, cparts[k]) for k in corder]) if corder else 0)}
    with open(os.path.join(out, 'cast.json'), 'w') as f:
        json.dump({'skeletons': skeletons, 'figures': figures}, f)
    man['cast']['bytes'] += os.path.getsize(os.path.join(out, 'cast.json'))
    man['static_total'] = {'files': len(man['static']), 'triangles': sum(v['triangles'] for v in man['static'].values()), 'bytes': sum(v['bytes'] for v in man['static'].values())}
    man['town_bytes'] = man['static_total']['bytes'] + man['parts']['bytes'] + man['instances_bytes']
    man['town_unique_triangles'] = man['static_total']['triangles'] + man['parts']['triangles']
    palette.write_json(os.path.join(out, 'town-palette.json'))
    with open(os.path.join(out, 'manifest.json'), 'w') as f:
        json.dump(man, f, indent=1)
    print(json.dumps({k: v for k, v in man.items() if k != 'static'}), flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
