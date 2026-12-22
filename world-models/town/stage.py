# The stage: what turns Models into a Blender scene and the scene into boards. Only the storyboard
# uses it; the site never sees these shaders, it paints by material key (palette.py).
#
#   Stage(register)            an empty scene for 'day' or 'night'
#   stage.put(model, M)        the model's shell layer and the register's layer, set down through M
#   stage.render(cam, path)    one 1600 x 900 board in Cycles, then the bloom the site's glow pass gives
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import kit
import palette
import tkit

W, H = 1600, 900


def _nodes(mat):
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return nt


def shader(key, register):
    """The board's shader for a material key. Colour comes from the palette; the finish adds what a
    flat colour lacks: each stone, tile or leaf its own tone (Random Per Island), slow staining in
    plaster, a grain to catch the light. No image textures, no UVs."""
    day, night, finish, glow_day, glow_night = palette.TOWN[key]
    rgb = palette.colour(key, register)
    glow = glow_night if register == 'night' else glow_day
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = _nodes(m)
    N = nt.nodes.new
    out = N('ShaderNodeOutputMaterial')
    if finish == 'beam':                                            # light in the air: seen, casting nothing
        em = N('ShaderNodeEmission')
        em.inputs['Color'].default_value = (*rgb, 1.0)
        em.inputs['Strength'].default_value = glow
        tr = N('ShaderNodeBsdfTransparent')
        lw = N('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.25
        mixs = N('ShaderNodeMixShader')
        fac = N('ShaderNodeMath')
        fac.operation = 'MULTIPLY'
        fac.inputs[1].default_value = 0.5
        nt.links.new(lw.outputs['Facing'], fac.inputs[0])
        inv = N('ShaderNodeMath')
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 0.55
        nt.links.new(fac.outputs[0], inv.inputs[1])
        nt.links.new(inv.outputs[0], mixs.inputs['Fac'])
        nt.links.new(tr.outputs[0], mixs.inputs[1])
        nt.links.new(em.outputs[0], mixs.inputs[2])
        nt.links.new(mixs.outputs[0], out.inputs['Surface'])
        return m
    bsdf = N('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    geom = N('ShaderNodeNewGeometry')
    coord = N('ShaderNodeTexCoord')

    vary, stain, bump, rough, metal, scale = {
        'stone':   (0.10, 0.10, 0.10, 0.82, 0.0, 6.0),
        'brick':   (0.20, 0.08, 0.12, 0.88, 0.0, 9.0),
        'plaster': (0.02, 0.16, 0.05, 0.92, 0.0, 1.3),
        'tile':    (0.26, 0.10, 0.10, 0.78, 0.0, 10.0),
        'slate':   (0.22, 0.08, 0.08, 0.50, 0.0, 10.0),
        'wood':    (0.16, 0.14, 0.14, 0.72, 0.0, 14.0),
        'earth':   (0.04, 0.18, 0.10, 0.96, 0.0, 0.5),
        'metal':   (0.06, 0.14, 0.04, 0.38, 0.9, 12.0),
        'cloth':   (0.05, 0.08, 0.04, 0.95, 0.0, 20.0),
        'leaf':    (0.30, 0.10, 0.00, 0.80, 0.0, 3.0),
        'scale':   (0.14, 0.10, 0.06, 0.42, 0.1, 30.0),
        'gloss':   (0.0, 0.0, 0.0, 0.12, 0.0, 1.0),
        'glass':   (0.04, 0.0, 0.0, 0.25, 0.0, 1.0),
        'water':   (0.0, 0.0, 0.0, 0.04, 0.0, 1.0),
        'flat':    (0.04, 0.05, 0.0, 0.85, 0.0, 8.0),
        'beam':    (0, 0, 0, 1, 0, 1),
    }[finish]

    base = N('ShaderNodeRGB')
    base.outputs[0].default_value = (*rgb, 1.0)
    # Each island its own value, and a little of its own hue.
    hsv = N('ShaderNodeHueSaturation')
    ramp_v = N('ShaderNodeMapRange')
    ramp_v.inputs['To Min'].default_value = 1.0 - vary
    ramp_v.inputs['To Max'].default_value = 1.0 + vary * 0.6
    nt.links.new(geom.outputs['Random Per Island'], ramp_v.inputs['Value'])
    ramp_h = N('ShaderNodeMapRange')
    ramp_h.inputs['To Min'].default_value = 0.5 - vary * 0.08
    ramp_h.inputs['To Max'].default_value = 0.5 + vary * 0.08
    nt.links.new(geom.outputs['Random Per Island'], ramp_h.inputs['Value'])
    nt.links.new(ramp_h.outputs[0], hsv.inputs['Hue'])
    nt.links.new(ramp_v.outputs[0], hsv.inputs['Value'])
    nt.links.new(base.outputs[0], hsv.inputs['Color'])
    # Slow staining, in the object's own space so it holds still.
    noise = N('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale * 0.22
    noise.inputs['Detail'].default_value = 5.0
    noise.inputs['Roughness'].default_value = 0.62
    nt.links.new(coord.outputs['Object'], noise.inputs['Vector'])
    st = N('ShaderNodeMapRange')
    st.inputs['From Min'].default_value = 0.3
    st.inputs['From Max'].default_value = 0.7
    st.inputs['To Min'].default_value = 1.0 - stain
    st.inputs['To Max'].default_value = 1.0 + stain * 0.4
    nt.links.new(noise.outputs['Fac'], st.inputs['Value'])
    mul = N('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    nt.links.new(hsv.outputs['Color'], mul.inputs['A'])
    nt.links.new(st.outputs[0], mul.inputs['B'])
    col = mul.outputs['Result']
    nt.links.new(col, bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if bump > 0:
        fine = N('ShaderNodeTexNoise')
        fine.inputs['Scale'].default_value = scale * 4.0
        fine.inputs['Detail'].default_value = 6.0
        nt.links.new(coord.outputs['Object'], fine.inputs['Vector'])
        b = N('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = 0.02
        nt.links.new(fine.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])
    if finish == 'cloth':
        bsdf.inputs['Sheen Weight'].default_value = 0.4
    if finish == 'water':
        bsdf.inputs['Roughness'].default_value = 0.05
        bsdf.inputs['Specular IOR Level'].default_value = 0.9
        wave = N('ShaderNodeTexNoise')
        wave.inputs['Scale'].default_value = 5.0
        nt.links.new(coord.outputs['Object'], wave.inputs['Vector'])
        b = N('ShaderNodeBump')
        b.inputs['Strength'].default_value = 0.25
        b.inputs['Distance'].default_value = 0.05
        nt.links.new(wave.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])
    if glow > 0:
        nt.links.new(base.outputs[0], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = glow
    return m


def look_at(ob, pos, aim):
    p, a = kit.TO_BLENDER @ Vector(pos), kit.TO_BLENDER @ Vector(aim)
    ob.location = p
    ob.rotation_euler = (a - p).to_track_quat('-Z', 'Y').to_euler()


class Stage:
    def __init__(self, register):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.register = register
        self.scene = bpy.context.scene
        self.mats = {}
        self.meshes = {}                                            # (model name, layer, material) -> mesh
        self.keep = []
        self.tags = {}                                              # tag -> objects: what a board may hide or show
        self.count = 0
        self.tris = 0
        self.light_count = 0
        cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
        self.scene.collection.objects.link(cam)
        self.scene.camera = cam
        self.cam = cam
        self._render_settings()
        (self._night_world if register == 'night' else self._day_world)()

    # -- what stands on the stage

    def material(self, key):
        if key not in self.mats:
            if key not in palette.TOWN:
                kit.fail('no such material in palette.TOWN: ' + key)
            self.mats[key] = shader(key, self.register)
        return self.mats[key]

    def put(self, model, M=None, only=None, tag=None):
        """The model's shell and this register's layer, through the 4x4 M (the room's axes). only
        ('day' or 'night') keeps a whole model to one register: a cast member, a lantern string."""
        if only and only != self.register:
            return
        M = np.eye(4) if M is None else np.array(M)
        B = np.array(kit.TO_BLENDER)
        Mb = B @ M @ np.linalg.inv(B)
        from mathutils import Matrix
        for (layer, mat), g in model.merged().items():
            if layer not in ('shell', self.register):
                continue
            key = (id(model), layer, mat)                             # by the model itself: two poses of one rig share a name
            self.keep.append(model)
            if key not in self.meshes:
                mesh = tkit.mesh_from(g, '/'.join((model.name, layer, mat)))
                mesh.materials.append(self.material(mat))
                self.meshes[key] = mesh
            ob = bpy.data.objects.new(model.name + '.' + str(self.count), self.meshes[key])
            ob.matrix_world = Matrix(Mb.tolist())
            self.scene.collection.objects.link(ob)
            if tag:
                self.tags.setdefault(tag, []).append(ob)
            self.count += 1
            self.tris += g.tris
        for layer, at, lkey, watts, radius in model.lights:
            if layer not in ('shell', self.register):
                continue
            p = M @ np.array([*at, 1.0])
            self.lamp(p[:3], lkey, watts, radius)

    def lamp(self, at, key='lit-lamp', watts=40.0, radius=0.08):
        day, night, *_ = palette.TOWN[key]
        data = bpy.data.lights.new('lamp', 'POINT')
        data.energy = watts
        data.color = palette.colour(key, self.register)
        data.shadow_soft_size = radius
        ob = bpy.data.objects.new('lamp', data)
        ob.location = kit.TO_BLENDER @ Vector(at)
        self.scene.collection.objects.link(ob)
        self.light_count += 1

    # -- the sky and the light

    def _render_settings(self):
        s = self.scene
        s.render.engine = 'CYCLES'
        s.cycles.device = 'CPU'
        s.cycles.samples = int(os.environ.get('TOWN_SAMPLES', 22 if self.register == 'day' else 36))
        s.cycles.use_adaptive_sampling = True
        s.cycles.adaptive_threshold = 0.05
        s.cycles.adaptive_min_samples = 8
        s.cycles.use_denoising = True
        s.cycles.max_bounces = 5
        s.cycles.diffuse_bounces = 3
        s.cycles.glossy_bounces = 2
        s.cycles.transmission_bounces = 2
        s.cycles.caustics_reflective = False
        s.cycles.caustics_refractive = False
        s.cycles.sample_clamp_indirect = 6.0
        if os.environ.get('TOWN_FAST_GI', '1') == '1':               # bounced light past the first hit from occlusion: a third off the time, no visible loss here
            s.cycles.use_fast_gi = True
            s.cycles.fast_gi_method = 'REPLACE'
            s.cycles.ao_bounces_render = 2

        s.render.resolution_x, s.render.resolution_y = W, H
        s.render.resolution_percentage = int(os.environ.get('TOWN_SCALE', 100))
        s.render.image_settings.file_format = 'PNG'
        s.render.use_persistent_data = True
        s.view_settings.view_transform = 'AgX'
        try:
            s.view_settings.look = 'AgX - Medium High Contrast' if self.register == 'day' else 'AgX - Base Contrast'
        except TypeError:
            pass
        s.render.threads_mode = 'AUTO'

    def _day_world(self):
        w = bpy.data.worlds.new('day')
        w.use_nodes = True
        self.scene.world = w
        w.light_settings.distance = 14.0
        nt = w.node_tree
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        sky = nt.nodes.new('ShaderNodeTexSky')
        sky.sky_type = 'MULTIPLE_SCATTERING'
        sky.sun_elevation = math.radians(41)
        sky.sun_rotation = math.radians(-128)                       # the sun in the south-west, mid-afternoon
        sky.sun_size = math.radians(1.6)
        sky.sun_intensity = 0.5
        sky.air_density = 1.0
        sky.aerosol_density = 0.5
        sky.ozone_density = 2.0
        sky.altitude = 80
        nt.links.new(sky.outputs[0], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 0.13
        self.scene.view_settings.exposure = -0.95

    def _night_world(self):
        """After hours' sky: indigo to the page's night colour at the horizon, the aurora's three
        washes (palette.js aurora: cryo, magenta, violet) in slow curtains, and stars."""
        w = bpy.data.worlds.new('night')
        w.use_nodes = True
        self.scene.world = w
        w.light_settings.distance = 14.0
        nt = w.node_tree
        N = nt.nodes.new
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        coord = N('ShaderNodeTexCoord')
        sep = N('ShaderNodeSeparateXYZ')
        nt.links.new(coord.outputs['Generated'], sep.inputs[0])
        # Height above the horizon, 0 to 1.
        up = N('ShaderNodeMapRange')
        up.inputs['From Min'].default_value = -0.05
        up.inputs['From Max'].default_value = 1.0
        nt.links.new(sep.outputs['Z'], up.inputs['Value'])
        grad = N('ShaderNodeValToRGB')
        grad.color_ramp.elements[0].position = 0.0
        grad.color_ramp.elements[0].color = (0.020, 0.018, 0.045, 1)
        grad.color_ramp.elements[1].position = 1.0
        grad.color_ramp.elements[1].color = (0.010, 0.010, 0.050, 1)
        mid = grad.color_ramp.elements.new(0.3)
        mid.color = (0.030, 0.034, 0.120, 1)
        nt.links.new(up.outputs[0], grad.inputs['Fac'])
        # The curtains: noise stretched tall, banded by height.
        mapping = N('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value = (0.9, 0.9, 0.16)
        nt.links.new(coord.outputs['Generated'], mapping.inputs['Vector'])

        def curtain(seed, lo, hi, colour, strength):
            n = N('ShaderNodeTexNoise')
            n.inputs['Scale'].default_value = 2.6
            n.inputs['Detail'].default_value = 4.0
            n.inputs['Distortion'].default_value = 1.4
            n.noise_dimensions = '4D'
            n.inputs['W'].default_value = seed
            nt.links.new(mapping.outputs[0], n.inputs['Vector'])
            band = N('ShaderNodeValToRGB')
            band.color_ramp.elements[0].position = 0.38
            band.color_ramp.elements[0].color = (0, 0, 0, 1)
            band.color_ramp.elements[1].position = 0.80
            band.color_ramp.elements[1].color = (1, 1, 1, 1)
            nt.links.new(n.outputs['Fac'], band.inputs['Fac'])
            h = N('ShaderNodeValToRGB')
            h.color_ramp.elements[0].position = lo
            h.color_ramp.elements[0].color = (0, 0, 0, 1)
            h.color_ramp.elements[1].position = hi
            h.color_ramp.elements[1].color = (0, 0, 0, 1)
            peak = h.color_ramp.elements.new((lo + hi) / 2)
            peak.color = (1, 1, 1, 1)
            nt.links.new(up.outputs[0], h.inputs['Fac'])
            mul = N('ShaderNodeMath')
            mul.operation = 'MULTIPLY'
            nt.links.new(band.outputs['Color'], mul.inputs[0])
            nt.links.new(h.outputs['Color'], mul.inputs[1])
            c = N('ShaderNodeMix')
            c.data_type = 'RGBA'
            c.blend_type = 'MIX'
            c.inputs['A'].default_value = (0, 0, 0, 1)
            c.inputs['B'].default_value = (*[v * strength for v in colour], 1)
            nt.links.new(mul.outputs[0], c.inputs['Factor'])
            return c.outputs['Result']

        total = grad.outputs['Color']
        for seed, lo, hi, colour, strength in ((1.3, 0.10, 0.42, (0.10, 0.85, 0.95), 0.16), (4.1, 0.22, 0.62, (0.95, 0.20, 0.75), 0.14),
                                               (7.7, 0.30, 0.85, (0.55, 0.25, 1.00), 0.12)):
            add = N('ShaderNodeMix')
            add.data_type = 'RGBA'
            add.blend_type = 'ADD'
            add.inputs['Factor'].default_value = 1.0
            nt.links.new(total, add.inputs['A'])
            nt.links.new(curtain(seed, lo, hi, colour, strength), add.inputs['B'])
            total = add.outputs['Result']
        # Stars: the sharp tips of a fine noise, seen only by the camera.
        star = N('ShaderNodeTexVoronoi')
        star.inputs['Scale'].default_value = 260.0
        nt.links.new(coord.outputs['Generated'], star.inputs['Vector'])
        tip = N('ShaderNodeMapRange')
        tip.inputs['From Min'].default_value = 0.0
        tip.inputs['From Max'].default_value = 0.035
        tip.inputs['To Min'].default_value = 1.0
        tip.inputs['To Max'].default_value = 0.0
        nt.links.new(star.outputs['Distance'], tip.inputs['Value'])
        lp = N('ShaderNodeLightPath')
        gate = N('ShaderNodeMath')
        gate.operation = 'MULTIPLY'
        nt.links.new(tip.outputs[0], gate.inputs[0])
        nt.links.new(lp.outputs['Is Camera Ray'], gate.inputs[1])
        gate2 = N('ShaderNodeMath')
        gate2.operation = 'MULTIPLY'
        nt.links.new(gate.outputs[0], gate2.inputs[0])
        nt.links.new(up.outputs[0], gate2.inputs[1])
        sadd = N('ShaderNodeMix')
        sadd.data_type = 'RGBA'
        sadd.blend_type = 'ADD'
        nt.links.new(gate2.outputs[0], sadd.inputs['Factor'])
        nt.links.new(total, sadd.inputs['A'])
        sadd.inputs['B'].default_value = (4.0, 4.2, 5.0, 1)
        nt.links.new(sadd.outputs['Result'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 1.6
        # The moon: a cool key from the south-east so walls facing the piazza keep a shape.
        moon = bpy.data.lights.new('moon', 'SUN')
        moon.energy = 0.42
        moon.color = (0.62, 0.70, 1.0)
        moon.angle = math.radians(2.5)
        ob = bpy.data.objects.new('moon', moon)
        self.scene.collection.objects.link(ob)
        look_at(ob, (60, 70, 130), (0, 0, 60))
        self.scene.view_settings.exposure = 1.1

    def show(self, visible):
        """Tagged objects are rendered only when their tag is in visible; untagged ones always are."""
        for tag, obs in self.tags.items():
            for ob in obs:
                ob.hide_render = tag not in visible

    # -- the camera and the board

    def aim(self, cam):
        c = self.cam
        c.data.type = 'ORTHO' if cam.get('ortho') else 'PERSP'
        if cam.get('ortho'):
            c.data.ortho_scale = cam['ortho']
        c.data.sensor_fit = 'VERTICAL'
        c.data.angle = math.radians(cam.get('fov', 50))
        c.data.clip_start = 0.05
        c.data.clip_end = 3000
        look_at(c, cam['pos'], cam['look'])
        if cam.get('roll'):
            c.rotation_euler.rotate_axis('Z', math.radians(cam['roll']))
        c.data.dof.use_dof = bool(cam.get('focus'))
        if cam.get('focus'):
            c.data.dof.focus_distance = cam['focus']
            c.data.dof.aperture_fstop = cam.get('fstop', 2.0)

    def render(self, cam, path, size=None):
        self.aim(cam)
        s = self.scene
        s.render.resolution_x, s.render.resolution_y = size or (W, H)
        s.render.filepath = path
        bpy.ops.render.render(write_still=True)
        bloom(path, self.register)
        return path


def bloom(path, register):
    """The glow the site's bloom pass gives its lit materials (glow.js), put on after the render:
    what is brighter than paper bleeds a little by day and a good deal after hours."""
    import cv2
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        return
    h, w = img.shape[:2]
    lum = img.max(axis=2)
    thresh, gain = (252, 0.12) if register == 'day' else (205, 0.95)
    mask = np.clip((lum.astype(np.float32) - thresh) / (255 - thresh), 0, 1)
    bright = (img.astype(np.float32) * mask[..., None]).astype(np.uint8)
    small = cv2.resize(bright, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    acc = np.zeros_like(small, dtype=np.float32)
    for sigma, wgt in ((3, 0.5), (9, 0.35), (24, 0.3)):
        acc += cv2.GaussianBlur(small, (0, 0), sigma).astype(np.float32) * wgt
    glow = cv2.resize(np.clip(acc * gain * 2.2, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_LINEAR)
    out = 255 - ((255 - img.astype(np.uint16)) * (255 - glow.astype(np.uint16)) // 255)
    cv2.imwrite(path, out.astype(np.uint8))
