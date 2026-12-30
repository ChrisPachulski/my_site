# The study's shelf and the owner's three dachshunds on it (station about, src/world/stations/about.js): cast bronzes, one
# standing, one sitting, one lying down, each on a small marble plinth; an oak shelf with a moulded edge on three
# scroll brackets. The dogs are the town's (world-models/town/companions.py), set in a pose and thinned.
#
# Parts: 'stand', 'sit' and 'lie', each centred on its plinth's top with its head toward +x, the shelf's face 0.04 under
# it; 'shelf', its top at y = 0, the wall at z = 0, 2.6 long and 0.3 deep.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'town'))
import bmesh                                                # noqa: E402
import numpy as np                                          # noqa: E402
import bpy                                                  # noqa: E402
import companions                                           # noqa: E402

SCALE = 0.415                                               # of the town's dog: 0.34 m from nose to tail


def cast(prop, name, pose, tris=760):
    """One dog as bronze: its rig's parts where the pose puts them, made one skin and thinned."""
    rig, poses = companions.dachshund(name)
    companions.held(rig, pose)
    ways = rig.matrices(poses[pose])
    down = poses['down'].get(pose, 0.0)
    S = np.diag([SCALE, SCALE, SCALE, 1.0])
    S[:3, 3] = (0, down * SCALE - 0.0025, 0.045 * SCALE)
    bm = bmesh.new()
    for bone, material, g in rig.parts:
        if material in ('stone-eye', 'stone-skin'):
            continue
        g = g.posed([ways[n] for n in rig.bones]).xf(S) if hasattr(g, 'B') else g.xf(S @ np.array(ways[bone]))
        spots = [bm.verts.new(v) for v in g.V]
        for t in g.L.reshape(-1, 3):
            if len(set(t.tolist())) == 3 and not bm.faces.get([spots[i] for i in t]):
                bm.faces.new([spots[i] for i in t])
    if pose == 'lie':                                       # that body is open where it meets the ground and the strap, and a cast is of solids
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(pose)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(pose, mesh)
    bpy.context.scene.collection.objects.link(ob)
    skin = ob.modifiers.new('skin', 'REMESH')
    skin.mode, skin.voxel_size = 'VOXEL', 0.0017
    calm = ob.modifiers.new('calm', 'SMOOTH')
    calm.factor, calm.iterations = 0.5, 2
    bpy.context.view_layer.update()
    whole = len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) * 2
    thin = ob.modifiers.new('thin', 'DECIMATE')
    thin.ratio = tris / whole
    done = bmesh.new()
    done.from_object(ob, bpy.context.evaluated_depsgraph_get())
    bpy.data.objects.remove(ob)
    prop.add('bronze', kit.turn(done, 'y', 90), pose, smooth=80)


def build(prop):
    prop.fold('shelf', 'x')
    for name, pose in (('dachshund-1', 'stand'), ('dachshund-2', 'sit'), ('dachshund-1', 'lie')):
        cast(prop, name, pose)
        prop.add('dark', kit.ring(kit.prof((0.012, -0.0405), (0.012, -0.030), ('v', 0.002, -0.020), (0.0, -0.020), (0.0, -0.008), ('v', 0.006, -0.002), (0.006, 0.0)), 0.330, 0.120), pose)
        prop.add('dark', kit.block(-0.166, 0.166, -0.03, 0.0, -0.061, 0.061, bevel=0), pose)
    # The shelf.
    prop.add('walnut', kit.block(-1.30, 1.30, -0.030, 0, 0.0, 0.300, bevel=0.004), 'shelf', grain='x', dice_to=0.6)
    edge = kit.prof((0.262, -0.062), (0.268, -0.062), ('v', 0.284, -0.040), (0.288, -0.040), (0.288, -0.028), (0.24, -0.028), (0.24, -0.062))
    prop.add('walnut', kit.prism(edge, 2.572, bevel=0, axis='x'), 'shelf', grain='x')
    for s in (-1, 1):
        prop.add('walnut', kit.block(*sorted((s * 1.262, s * 1.284)), -0.058, -0.028, 0.0, 0.262, bevel=0.003), 'shelf', grain='z')
    prop.add('walnut', kit.block(-1.24, 1.24, -0.115, -0.029, 0.0, 0.022, bevel=0.004), 'shelf', grain='x', dice_to=0.6)
    # A bracket: a scroll from the wall to under the edge.
    way = [(z, y) for z, y in ((0.0, -0.300), (0.040, -0.300), (0.052, -0.282), (0.048, -0.262), (0.060, -0.225), (0.095, -0.170), (0.150, -0.118), (0.205, -0.098), (0.232, -0.088), (0.244, -0.068), (0.240, -0.029), (0.0, -0.029))]
    for x in (-0.94, 0.0, 0.94):
        prop.add('walnut', kit.move(kit.prism(way, 0.058, bevel=0.004, axis='x'), x=x), 'shelf', grain='y')
        prop.add('bronze', kit.boss(0.017, 0.010, (x, -0.090, 0.226), 'z', n=10, waist=1), 'shelf')
        for s in (-1, 1):
            prop.add('walnut', kit.move(kit.turn(kit.lathe([(0, 0), (0.030, 0), (0.030, 0.006), (0.020, 0.008), (0.012, 0.004), (0, 0.006)], 12), 'z', -90 * s), x + s * 0.028, -0.268, 0.034), 'shelf')


if __name__ == '__main__':
    kit.run('dogs', build,
            views={'stand': ((0.15, 0.22, 0.6), (0, 0.06, 0), 40, 'stand'), 'sit': ((0.15, 0.22, 0.6), (0, 0.06, 0), 40, 'sit'), 'lie': ((0.15, 0.22, 0.6), (0, 0.04, 0), 40, 'lie'), 'shelf': ((0.7, -0.35, 0.9), (0.4, -0.1, 0.1), 45, 'shelf')},
            shade={'reach': 0.10, 'ground': -0.04, 'free': ('shelf',)})
