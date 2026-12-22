# Looks at the cast as it will be worn: reads the built .glb files, assembles, paints and poses them,
# and renders each from a visitor's eye (3 m off, 1.6 m up). Not a model; it writes only pictures.
#
#   Blender --background --factory-startup --python world-models/village/cast/_look.py -- OUTDIR [shot ...]
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MODELS = os.path.join(ROOT, 'public', 'world', 'village')
UP = Matrix.Rotation(math.radians(90), 4, 'X')
PAINT = {'dark': '#2e2a28', 'horn': '#e8dcc0', 'shoe': '#5a3d28', 'eye': '#ffd23a', 'wood': '#7a5a3c', 'iron': '#55524e', 'white': '#f4f1ea', 'dado': '#b5583c', 'gold': '#e0b23c', 'bronze': '#9a7436',
         'wall': '#cfc8ba', 'trim': '#d8d2c6', 'seam': '#a59d90', 'inset': '#b5ad9f', 'floor': '#c0b8a8', 'massing': '#c4bcae', 'ember': '#ff7a2a', 'lantern': '#ffb45a', 'clay': '#b7714a', 'void': '#3a2f28',
         'awningViolet': '#7a3fb0', 'awningRed': '#a8402e', 'fruit': '#c7452f', 'cryo': '#2fe3e6', 'magenta': '#ff4fc0', 'violet': '#b45cff', 'lime': '#b8f03a', 'awningCream': '#f1e6c8'}

# Angles are radians about x at each node; the engine's own poses can start from these.
ARMS_DOWN = {'armL': 0.06, 'armR': -0.06, 'forearmL': -0.22, 'forearmR': -0.30}
HOLD = {'armL': -0.45, 'armR': -0.45, 'forearmL': -1.10, 'forearmR': -1.10}
POSES = {
    'stand': ARMS_DOWN,
    'hold': HOLD,
    'sit': {'legL': -1.571, 'legR': -1.571, 'shinL': 1.571, 'shinR': 1.571, 'armL': -0.55, 'armR': -0.65, 'forearmL': -0.95, 'forearmR': -0.85},
    'strike': {'armR': -2.45, 'forearmR': -0.65, 'armL': -0.55, 'forearmL': -0.95, 'torso': -0.05},
    'struck': {'armR': -1.04, 'forearmR': -0.02, 'armL': -0.55, 'forearmL': -0.95, 'torso': 0.38},
    'point': {'armR': -1.45, 'forearmR': -0.12, 'armL': 0.06, 'forearmL': -0.25},
    'walk': {'legL': -0.40, 'legR': 0.36, 'shinL': 0.12, 'shinR': 0.45, 'armL': 0.35, 'armR': -0.35, 'forearmL': -0.2, 'forearmR': -0.4},
}
SEAT = 0.49                                                 # the pelvis's height on a 0.40 stool


def person(pose, colors, head='human', long=True, scale=1.0, hammer=False, at=(0, 0, 0), yaw=0.0):
    c = dict(colors)
    if head != 'human':
        c.setdefault('fur2', '#f1e7d6')
        c['skin'] = c['fur']
    return {'pose': pose, 'colors': c, 'head': head, 'long': long, 'scale': scale, 'hammer': hammer, 'at': at, 'yaw': yaw}


TOGA = {'cloth': '#f4f1ea', 'drape': '#f6f1e6', 'skin': '#d9a37c', 'hair': '#3b2a1e'}
SHOTS = {
    'roman-robe': [person('stand', TOGA)],
    'roman-tunic': [person('stand', {'cloth': '#a8402e', 'skin': '#d9a37c', 'hair': '#3b2a1e'}, long=False)],
    'roman-walk': [person('walk', {'cloth': '#a8402e', 'skin': '#d9a37c', 'hair': '#3b2a1e'}, long=False)],
    'client-day': [person('point', {'cloth': '#3e5f8a', 'drape': '#f6f1e6', 'skin': '#b9825e', 'hair': '#3b2a1e'})],
    'smith-day': [person('strike', {'cloth': '#7b5a3f', 'skin': '#d9a37c', 'hair': '#3b2a1e'}, long=False, hammer=True)],
    'smith-struck': [person('struck', {'cloth': '#7b5a3f', 'skin': '#d9a37c', 'hair': '#3b2a1e'}, long=False, hammer=True)],
    'player-day': [person('sit', {'cloth': '#a8402e', 'skin': '#d9a37c', 'hair': '#3b2a1e'}, long=False)],
    'banker-day': [person('sit', {**TOGA, 'hair': '#8a8a86'})],
    'boar': [person('stand', {'fur': '#6a4a3a', 'cloth': '#4a3426'}, 'boar', False)],
    'boar-sit': [person('sit', {'fur': '#6a4a3a', 'cloth': '#4a3426'}, 'boar', False)],
    'cat': [person('stand', {'fur': '#8a8a96', 'cloth': '#5a2d8a'}, 'cat')],
    'cat-sit': [person('sit', {'fur': '#8a8a96', 'cloth': '#5a2d8a'}, 'cat')],
    'mouse': [person('hold', {'fur': '#b0a79a', 'cloth': '#3a4a7a'}, 'mouse', scale=0.62)],
    'badger': [person('strike', {'fur': '#4a4a52', 'fur2': '#e8e4dc', 'cloth': '#4a3426'}, 'badger', False, hammer=True)],
    'raccoon': [person('stand', {'fur': '#77777f', 'fur2': '#e8e4dc', 'cloth': '#5a2d8a'}, 'raccoon')],
    'raccoon-sit': [person('sit', {'fur': '#77777f', 'fur2': '#e8e4dc', 'cloth': '#5a2d8a'}, 'raccoon')],
    'drake': [person('point', {'fur': '#3f6a5a', 'fur2': '#c9a23a', 'cloth': '#7a2a2a'}, 'drake', False, 1.18)],
    'dog': [{'model': 'dog', 'colors': {'fur': '#b98a54', 'fur2': '#f0e4cc'}}],
    'wyrmling': [{'model': 'wyrmling', 'colors': {'scale': '#2f8a8a', 'belly': '#bfe8d0', 'wing': '#1f5a6a'}}],
    'tavern-day': [{'model': 'tavern-table', 'show': 'day'}, person('sit', {'cloth': '#a8402e', 'skin': '#d9a37c', 'hair': '#3b2a1e'}, long=False, at=(-1, 0, 0), yaw=math.pi / 2),
                   person('sit', {'cloth': '#7b5a3f', 'skin': '#d9a37c', 'hair': '#3b2a1e'}, long=False, at=(1, 0, 0), yaw=-math.pi / 2)],
    'tavern-night': [{'model': 'tavern-table', 'show': 'night'}, person('sit', {'fur': '#6a4a3a', 'cloth': '#4a3426'}, 'boar', False, at=(-1, 0, 0), yaw=math.pi / 2),
                     person('sit', {'fur': '#8a8a96', 'cloth': '#5a2d8a'}, 'cat', at=(1, 0, 0), yaw=-math.pi / 2)],
    'counting-day': [{'model': 'counting-table', 'show': 'day'}, person('sit', {**TOGA, 'hair': '#8a8a86'}, at=(0, 0, -1))],
    'counting-night': [{'model': 'counting-table', 'show': 'night'}, person('sit', {'fur': '#77777f', 'fur2': '#e8e4dc', 'cloth': '#5a2d8a'}, 'raccoon', at=(0, 0, -1))],
    'smithy-day': [{'model': 'anvil'}, person('struck', {'cloth': '#7b5a3f', 'skin': '#d9a37c', 'hair': '#3b2a1e'}, long=False, hammer=True, at=(-0.80, 0, 0.32), yaw=1.951 + 0.28)],
    'furnace': [{'model': 'furnace'}],
}
FAR = {'tavern-day': (4.2, 0.6), 'tavern-night': (4.2, 0.6), 'counting-day': (4.0, 0.6), 'counting-night': (4.0, 0.6), 'smithy-day': (3.6, 0.7), 'furnace': (6.0, 1.6), 'dog': (2.2, 0.38), 'wyrmling': (2.2, 0.38), 'drake': (3.4, 0.95)}
FACES = {'roman-robe': 1.60, 'banker-day': 1.20, 'boar': 1.60, 'cat': 1.60, 'mouse': 1.0, 'badger': 1.60, 'raccoon': 1.60, 'drake': 1.88, 'dog': 0.68, 'wyrmling': 0.60}

AHEAD = {'dog': 0.33, 'wyrmling': 0.33}


def linear(css):
    return [((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in (int(css[i:i + 2], 16) for i in (1, 3, 5))]


def paint(ob, colors):
    for slot in ob.material_slots:
        name = slot.material.name.split('.')[0]
        key = name.split('-', 1)[1]
        css = colors.get(key) or PAINT.get(key, '#ff00ff')
        m = bpy.data.materials.new(name + css)
        m.use_nodes = True
        nodes, links = m.node_tree.nodes, m.node_tree.links
        bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
        shade = nodes.new('ShaderNodeVertexColor')
        shade.layer_name = ob.data.color_attributes[0].name
        mix = nodes.new('ShaderNodeVectorMath')
        mix.operation = 'MULTIPLY'
        mix.inputs[1].default_value = linear(css)
        links.new(shade.outputs['Color'], mix.inputs[0])
        links.new(mix.outputs[0], bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = 0.85
        if name.startswith('glow-'):
            bsdf.inputs['Emission Color'].default_value = (*linear(css), 1)
            bsdf.inputs['Emission Strength'].default_value = 1.4
        slot.material = m


def bring(model, colors):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, model + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH':
            paint(o, colors)
    return {o.name.split('.')[0]: o for o in new}


def turn(ob, x=0.0, y=0.0):
    at = ob.matrix_basis.copy()
    ob.matrix_basis = Matrix.Translation(at.to_translation()) @ (UP @ (Matrix.Rotation(y, 4, 'Y') @ Matrix.Rotation(x, 4, 'X')) @ UP.inverted()) @ at.to_quaternion().to_matrix().to_4x4()


def place(root, at=(0, 0, 0), yaw=0.0, scale=1.0):
    root.matrix_basis = (UP @ Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, 'Y') @ Matrix.Scale(scale, 4) @ UP.inverted()) @ root.matrix_basis


def hide(ob):
    for o in (ob, *ob.children_recursive):
        o.hide_render = True


def assemble(who):
    if 'model' in who:
        parts = bring(who['model'], who.get('colors', {}))
        for register in ('day', 'night'):
            if register in parts and who.get('show') not in (None, register):
                hide(parts[register])
        return
    body = bring('biped', who['colors'])
    head = bring('head-' + who['head'], who['colors'])
    head['head'].parent = body['neck']
    if 'tail' in head:
        head['tail'].parent = body['pelvis']
    sitting = who['pose'] == 'sit'
    for name in ('robe', 'tunic'):
        if sitting or (name == 'robe') != who['long']:
            hide(body[name])
    if not who['colors'].get('drape'):
        hide(body['drape'])
    if who['hammer']:
        bring('hammer', {})['hammer'].parent = body['gripR']
    for name, x in POSES[who['pose']].items():
        turn(body[name], x)
    if sitting:
        body['pelvis'].location.z = SEAT
    place(body['pelvis'], who['at'], who['yaw'], who['scale'])


def main():
    rest = sys.argv[sys.argv.index('--') + 1:]
    outdir, wanted = rest[0], rest[1:] or list(SHOTS)
    os.makedirs(outdir, exist_ok=True)
    for shot in wanted:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for who in SHOTS[shot]:
            assemble(who)
        scene = bpy.context.scene
        scene.render.engine = 'BLENDER_EEVEE'
        scene.view_settings.view_transform = 'Standard'
        scene.render.resolution_x, scene.render.resolution_y = 640, 720
        world = scene.world = bpy.data.worlds.new('sky')
        world.use_nodes = True
        back = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
        back.inputs[0].default_value, back.inputs[1].default_value = (0.62, 0.70, 0.82, 1), 0.55
        sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
        sun.data.energy, sun.data.color, sun.data.angle = 2.6, (1, 0.93, 0.82), 0.03
        sun.rotation_euler = Vector((-0.55, 0.62, -0.75)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(sun)
        bpy.ops.mesh.primitive_plane_add(size=40)
        ground = bpy.data.materials.new('ground')
        ground.use_nodes = True
        next(n for n in ground.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.42, 0.38, 0.32, 1)
        bpy.context.object.data.materials.append(ground)
        cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
        cam.data.sensor_fit = 'VERTICAL'
        scene.collection.objects.link(cam)
        scene.camera = cam
        far, aim = FAR.get(shot, (3.0, 0.56 if any(w.get('scale', 1) < 0.8 for w in SHOTS[shot]) else 0.90))
        views = {'front': (0, far, aim, 42), 'quarter': (38, far, aim, 42), 'side': (90, far, aim, 42), 'back': (205, far, aim, 42)}
        if shot in FACES:
            views['face'] = (24, far, FACES[shot], 13)
        for view, (deg, r, y, fov) in views.items():
            a = math.radians(deg)
            pos, target = UP @ Vector((r * math.sin(a), 1.6, r * math.cos(a))), UP @ Vector((0, y, AHEAD.get(shot, 0) if view == 'face' else 0))
            cam.location = pos
            cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
            cam.data.angle = math.radians(fov)
            scene.render.filepath = os.path.join(outdir, f'{shot}-{view}.png')
            bpy.ops.render.render(write_still=True)
        print('LOOKED', shot, len(views), flush=True)


main()
