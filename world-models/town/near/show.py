# A look at what is being made: shots([{V, F, uv, image, color}], 'out.png') draws it from a few sides, side by side.
import math
import os

import bpy
import numpy as np

SIDES = [(20, 2.6, 0.95, 45), (-65, 2.6, 0.95, 45), (110, 2.6, 0.95, 45), (200, 2.6, 0.95, 45)]      # degrees round, how far, how high it looks, millimetres


def up(V):
    V = np.asarray(V, float)
    return np.stack([V[:, 0], -V[:, 2], V[:, 1]], axis=1)


def mesh(name, V, F, uv=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(up(V).tolist(), [], [list(map(int, f)) for f in F])
    if uv is not None:
        co, idx = uv
        layer = me.uv_layers.new(name='uv')
        layer.data.foreach_set('uv', np.asarray(co, float)[np.concatenate([np.asarray(f) for f in idx])].ravel())
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def paint(ob, color=(0.6, 0.6, 0.6), image=None, rough=0.7):
    m = bpy.data.materials.new(ob.name)
    m.use_nodes = True
    n = m.node_tree.nodes['Principled BSDF']
    n.inputs['Base Color'].default_value = (*color, 1)
    n.inputs['Roughness'].default_value = rough
    if image:
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(image)
        m.node_tree.links.new(t.outputs['Color'], n.inputs['Base Color'])
    ob.data.materials.clear()
    ob.data.materials.append(m)


def shots(things, out, sides=None, size=(700, 1100), clear=True):
    if clear:
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        for i, t in enumerate(things):
            paint(mesh('thing%d' % i, t['V'], t['F'], t.get('uv')), t.get('color', (0.6, 0.6, 0.6)), t.get('image'), t.get('rough', 0.7))
    s = bpy.context.scene
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 3.6, 0.02, (math.radians(48), 0, math.radians(35))
    s.collection.objects.link(sun)
    s.world = s.world or bpy.data.worlds.new('w')
    s.world.use_nodes = True
    s.world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.65, 0.8, 1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0.55
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = 'CYCLES', 24, True
    try:
        bpy.context.preferences.addons['cycles'].preferences.compute_device_type = 'METAL'
        bpy.context.preferences.addons['cycles'].preferences.get_devices()
        for d in bpy.context.preferences.addons['cycles'].preferences.devices:
            d.use = True
        s.cycles.device = 'GPU'
    except Exception as e:
        print('no card', e)
    s.view_settings.view_transform = 'AgX'
    s.render.resolution_x, s.render.resolution_y = size
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    s.collection.objects.link(cam)
    s.camera = cam
    files = []
    for i, side in enumerate(sides or SIDES):
        deg, far, high, mm, *more = side
        x, z = more or (0, 0.05)
        a = math.radians(deg)
        look = np.array([x, -z, high])
        pos = look + np.array([math.sin(a) * far, -math.cos(a) * far, far * 0.12])
        import mathutils
        cam.location = pos
        cam.rotation_euler = (mathutils.Vector(look - pos)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens, cam.data.clip_start = mm, 0.02
        s.render.filepath = out.replace('.png', '-%d.png' % i)
        bpy.ops.render.render(write_still=True)
        files.append(s.render.filepath)
    rows = []
    for f in files:
        im = bpy.data.images.load(f)
        P = np.empty(size[0] * size[1] * 4, np.float32)
        im.pixels.foreach_get(P)
        rows.append(P.reshape(size[1], size[0], 4))
        os.remove(f)
    im = bpy.data.images.new('all', size[0] * len(files), size[1])
    im.pixels.foreach_set(np.concatenate(rows, 1).ravel())
    im.filepath_raw, im.file_format = out, 'PNG'
    im.save()
    print('LOOK', out)
