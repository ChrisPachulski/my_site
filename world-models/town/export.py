# The town's built artefacts: python export.py [--out DIR] [--only name,name] [--no-shade]
#
# Writes, at the 'web' level of detail (TOWN_LOD=web is set here):
#   <out>/<model>-<layer>.glb    every model's layers that hold anything: positions, normals, the baked
#                                shade as COLOR_0, one primitive a material, materials by name
#   <out>/cast/<figure>.glb      every figure in its bind pose with its armature and weights
#   <out>/town.json              where each model stands, each register's occupants, anchors, cameras
#   <out>/town-palette.json      every material key with both registers' colours
#   <out>/manifest.json          triangles and bytes of each file, and the totals
# The room's rules hold (world-models/README.md): no textures, no UVs, no text, no Draco.
import json
import math
import os
import sys

os.environ['TOWN_LOD'] = os.environ.get('TOWN_LOD', 'web')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy                                                   # noqa: E402
import numpy as np                                           # noqa: E402
from mathutils import Vector                                 # noqa: E402
from mathutils.bvhtree import BVHTree                        # noqa: E402

import cast as C                                             # noqa: E402
import cast_place                                            # noqa: E402
import kit                                                   # noqa: E402
import layout                                                # noqa: E402
import palette                                               # noqa: E402
import tkit                                                  # noqa: E402

RAYS = 12


def preview_material(key):
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    rgb = palette.colour(key, 'day')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.85
    bsdf.inputs['Metallic'].default_value = 0.0
    m.diffuse_color = (*rgb, 1.0)
    return m


def shade(geos, reach=0.6, floor=True):
    """The room's occlusion bake (kit.Prop.shade_in) over a model's layer: every vertex counts the
    rays over the half of the sky it faces that meet the model or the ground within reach. Gives
    one array of shades a Geo, in vertex order."""
    pts, faces = [], []
    for g in geos:
        base = len(pts)
        pts.extend(Vector(p) for p in g.V)
        i = 0
        for c in g.C:
            faces.append([base + int(k) for k in g.L[i:i + c]])
            i += c
    if floor:
        base = len(pts)
        pts.extend(Vector(p) for p in ((-400, 0, -400), (400, 0, -400), (400, 0, 400), (-400, 0, 400)))
        faces.append([base, base + 1, base + 2, base + 3])
    tree = BVHTree.FromPolygons(pts, faces)
    spread = []
    for i in range(RAYS):
        u = (i + 0.5) / RAYS
        r, a = math.sqrt(u), i * 2.39996323
        spread.append((r * math.cos(a), r * math.sin(a), math.sqrt(1.0 - u)))
    out = []
    for g in geos:
        # vertex normals from the faces
        N = np.zeros_like(g.V)
        i = 0
        for c in g.C:
            idx = g.L[i:i + c]
            a, b, d = g.V[idx[0]], g.V[idx[1]], g.V[idx[2]]
            n = np.cross(b - a, d - a)
            N[idx] += n
            i += c
        ln = np.linalg.norm(N, axis=1)
        ln[ln == 0] = 1.0
        N /= ln[:, None]
        s = np.ones(len(g.V))
        for k in range(len(g.V)):
            n = Vector(N[k])
            t = n.orthogonal().normalized()
            b = n.cross(t)
            start = Vector(g.V[k]) + n * 0.004
            met = sum(1 for x, y, z in spread if tree.ray_cast(start, t * x + b * y + n * z, reach)[0] is not None)
            s[k] = 0.35 + 0.65 * (1.0 - met / RAYS)
        out.append(s)
    return out


def write_glb(path, name, parts, shades=None, armature=None, groups=None):
    """One .glb from {material: Geo}. shades is {material: per-vertex array}; armature and groups
    ({material: per-vertex bone names}) make it a skinned one."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = []
    for mat, g in parts.items():
        mesh = tkit.mesh_from(g, name + '-' + mat, smooth=38.0)
        mesh.materials.append(preview_material(mat))
        if shades is not None:
            layer = mesh.color_attributes.new('shade', 'BYTE_COLOR', 'CORNER')
            s = shades[mat][g.L]
            layer.data.foreach_set('color', np.repeat(s, 4).reshape(-1, 4).__mul__(np.array([1, 1, 1, 0])).__add__(np.array([0, 0, 0, 1])).astype(np.float32).ravel())
            mesh.color_attributes.active_color = layer
            mesh.color_attributes.render_color_index = 0
        ob = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        if groups is not None:
            names = groups[mat]
            for bone in sorted(set(names)):
                vg = ob.vertex_groups.new(name=bone)
                vg.add([i for i, b in enumerate(names) if b == bone], 1.0, 'REPLACE')
        obs.append(ob)
    if len(obs) > 1:
        with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]):
            bpy.ops.object.join()
    ob = obs[0]
    ob.name = ob.data.name = name
    if armature is not None:
        arm = bpy.data.objects.new(name + '-rig', bpy.data.armatures.new(name + '-rig'))
        bpy.context.scene.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='EDIT')
        made = {}
        heads = {b: kit.TO_BLENDER @ h for b, (p, h) in armature.items()}
        kids = {}
        for b, (p, h) in armature.items():
            kids.setdefault(p, []).append(b)
        for b, (p, h) in armature.items():
            eb = arm.data.edit_bones.new(b)
            eb.head = heads[b]
            ch = kids.get(b, [])
            tail = heads[ch[0]] if ch else heads[b] + (heads[b] - heads[p]) * 0.5 if p else heads[b] + Vector((0, 0, 0.1))
            if (tail - heads[b]).length < 1e-4:
                tail = heads[b] + Vector((0, 0, 0.05))
            eb.tail = tail
            made[b] = eb
        for b, (p, h) in armature.items():
            if p:
                made[b].parent = made[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        ob.parent = arm
        mod = ob.modifiers.new('rig', 'ARMATURE')
        mod.object = arm
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=armature is None, export_normals=True, export_texcoords=False, export_tangents=False,
                              export_materials='EXPORT', export_vertex_color='ACTIVE' if shades is not None else 'NONE', export_all_vertex_colors=False,
                              export_active_vertex_color_when_no_material=True, export_draco_mesh_compression_enable=False, export_cameras=False, export_lights=False,
                              export_animations=False, export_skins=armature is not None, export_extras=False)
    return os.path.getsize(path)


def main(argv):
    out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(kit.ROOT, 'public', 'world', 'models', 'town')
    only = argv[argv.index('--only') + 1].split(',') if '--only' in argv else None
    do_shade = '--no-shade' not in argv
    os.makedirs(out, exist_ok=True)
    items = layout.town()
    cast_items = cast_place.cast()
    manifest = {'lod': tkit.LOD, 'models': {}, 'cast': {}}
    town = {'floor': layout.FLOOR, 'placements': [], 'cast': [], 'cameras': layout.CAMERAS, 'branches': {}}
    seen = {}
    for is_cast, group in ((False, items), (True, cast_items)):
        for model, M, reg, *tag in group:
            entry = {'model': model.name, 'matrix': [round(float(v), 5) for v in np.array(M).ravel()], 'only': reg}
            if tag and tag[0]:
                entry['tag'] = tag[0]
            (town['cast'] if is_cast else town['placements']).append(entry)
            if model.name not in seen and model.name not in C.REGISTRY:   # a posed figure is written once, as its rig
                seen[model.name] = model
    import civic
    town['branches'] = {k: v for k, v in civic.BRANCHES.items()}
    town['anchors'] = {name: {a: [round(v, 3) for v in xyz] for a, xyz in m.anchors.items()} for name, m in seen.items() if m.anchors}
    town['lights'] = {name: [{'layer': lay, 'at': [round(float(v), 3) for v in at], 'key': key, 'watts': watts} for lay, at, key, watts, radius in m.lights] for name, m in seen.items() if m.lights}
    for name, model in seen.items():
        if only and name not in only:
            continue
        merged = model.merged()
        for layer in tkit.LAYERS:
            parts = {mat: g for (lay, mat), g in merged.items() if lay == layer}
            if not parts:
                continue
            shades = None
            if do_shade:
                # the register's layer is shaded with the shell under it, so a roof darkens the wall it sits on
                order = list(parts)
                under = [g for (lay, mat), g in merged.items() if lay == 'shell'] if layer != 'shell' else []
                vals = shade([parts[k] for k in order] + under, floor=name not in ('hills',))
                shades = dict(zip(order, vals))
            path = os.path.join(out, '%s-%s.glb' % (name, layer))
            size = write_glb(path, '%s-%s' % (name, layer), parts, shades)
            tris = sum(g.tris for g in parts.values())
            manifest['models']['%s-%s' % (name, layer)] = {'triangles': tris, 'bytes': size, 'materials': sorted(parts)}
            print('%s-%s: %d triangles, %d kB' % (name, layer, tris, size // 1024), flush=True)
    # the cast, rigged
    for name, rig in C.REGISTRY.items():
        if only and name not in only:
            continue
        by_mat, groups = {}, {}
        for bone, mat, g in rig.parts:
            by_mat.setdefault(mat, []).append((bone, g))
        parts = {mat: tkit.merge([g for _, g in lst]) for mat, lst in by_mat.items()}
        groups = {mat: [b for b, g in lst for _ in range(len(g.V))] for mat, lst in by_mat.items()}
        path = os.path.join(out, 'cast', name + '.glb')
        size = write_glb(path, name, parts, None, rig.bones, groups)
        manifest['cast'][name] = {'triangles': rig.tris(), 'bytes': size, 'bones': len(rig.bones), 'materials': sorted(parts)}
        print('cast/%s: %d triangles, %d bones, %d kB' % (name, rig.tris(), len(rig.bones), size // 1024), flush=True)
    for group in ('models', 'cast'):
        manifest[group + '_total'] = {'files': len(manifest[group]), 'triangles': sum(v['triangles'] for v in manifest[group].values()), 'bytes': sum(v['bytes'] for v in manifest[group].values())}
    with open(os.path.join(out, 'manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=1)
    with open(os.path.join(out, 'town.json'), 'w') as f:
        json.dump(town, f, indent=1, default=lambda o: list(o))
    palette.write_json(os.path.join(out, 'town-palette.json'))
    print('TOTAL models', manifest['models_total'], 'cast', manifest['cast_total'], flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
