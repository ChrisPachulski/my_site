# The kit the room's carved parts (order.py) are made with: world-models/kit.py as it stood before the furniture's
# kit replaced it, kept here because order.py makes Blender objects a piece at a time and the new kit does not.
# Not a prop: the build skips files whose names start with an underscore.
# The modelling kit for the room's props: what every world-models/<prop>.py is built with. Adapted
# from herdr-world's droid kit (~/herdr-world/world/droids/kit.py): the same shapes and the same
# occlusion bake, cut down to what furniture needs, plus the room's material naming rule.
#
# Everything is made in the room's axes: metres at true size, +y up, the prop's front toward +z,
# what stands on the floor on y = 0, centred on x = 0 and z = 0 unless the prop says otherwise.
# It is turned to Blender's axes only as it is written. A prop is one object whose pieces are
# closed solids of one material each; the .glb holds positions, normals, the baked occlusion as
# vertex colour (COLOR_0) and one primitive per material. No textures, no UVs, no text, no Draco.
#
# Materials are named for the room to re-tint them at load, so one .glb serves night and day:
#   stone-<key>   a stone surface; the room paints it palette.stone[<key>] (trim, seam, floor, ...)
#   lit-<key>     a self-lit line; the room paints it palette.role[<key>] (violet, sapphire, ...)
# The colours given here are only what the previews show.
#
#   Blender --background --factory-startup --python world-models/<prop>.py -- [--out FILE] [--preview DIR]
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

TAU = math.tau
TO_BLENDER = Matrix.Rotation(math.radians(90), 4, 'X')      # the room's +y up to Blender's +z up
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KINDS = ('stone', 'lit')

# What the previews paint each kind with; the room repaints them all.
PREVIEW = {'stone': ((0.62, 0.60, 0.58), 0.85), 'lit': ((0.55, 0.30, 0.95), 0.4)}

# The baked shade's colour attribute. The name is the glTF attribute's own and must stay so: Blender
# 5.2's exporter keeps the colours of a mesh's second and later materials only where the attribute's
# name equals the name it exports under, and writes white for them otherwise.
SHADE = 'COLOR_0'


def arguments():
    """What follows "--" on Blender's command line: {'out': FILE or None, 'preview': DIR or None}."""
    rest = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    found = {'out': None, 'preview': None}
    for i, word in enumerate(rest):
        key = word[2:]
        if key in found and i + 1 < len(rest):
            found[key] = rest[i + 1]
        elif word.startswith('--') and key not in found:
            fail('unknown option ' + word)
    return found


def fail(message):
    print('FAILED: ' + message, flush=True)
    sys.exit(1)


# ---------------------------------------------------------------------------------------------
# Shapes. Each gives back a new bmesh in the room's axes; angles are in radians unless a name
# says degrees, measured round +y from the front (+z) toward +x.

def ring_point(r, a, y=0.0):
    return Vector((r * math.sin(a), y, r * math.cos(a)))


def lathe(profile, segments=48):
    """A profile of (radius, y) points turned round the y axis, listed up the outside and back down
    the inside (radius to the right, y up), so faces look outward; a point of radius 0 is a pole."""
    bm = bmesh.new()
    rings = []
    for r, y in profile:
        if abs(r) < 1e-9:
            rings.append([bm.verts.new((0.0, y, 0.0))] * segments)
        else:
            rings.append([bm.verts.new(ring_point(r, TAU * j / segments, y)) for j in range(segments)])
    for low, high in zip(rings, rings[1:]):
        for j in range(segments):
            k = (j + 1) % segments
            corners = []
            for v in (low[j], low[k], high[k], high[j]):
                if v not in corners:
                    corners.append(v)
            if len(corners) >= 3:
                bm.faces.new(corners)
    return bm


def box(w, h, d, at=(0, 0, 0), bevel=0.004):
    """A solid box w across (x), h high (y), d deep (z), centred on at, every edge chamfered."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts)
    b = min(bevel, w * 0.45, h * 0.45, d * 0.45)
    if b > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect='EDGES', profile=0.5)
    return move(bm, *at)


def block(x0, x1, y0, y1, z0, z1, bevel=0.004):
    """box() by its extents, which is how furniture is drawn: from here to there."""
    return box(x1 - x0, y1 - y0, z1 - z0, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), bevel)


def cylinder(r, h, at=(0, 0, 0), segments=32, bevel=0.003, r2=None):
    """A solid upright cylinder (a frustum with r2 as its top radius), its rims chamfered, centred on at."""
    top = r if r2 is None else r2
    b = min(bevel, r * 0.45, top * 0.45, h * 0.45)
    bm = lathe([(0, -h / 2), (r - b, -h / 2), (r, -h / 2 + b), (top, h / 2 - b), (top - b, h / 2), (0, h / 2)], segments)
    return move(bm, *at)


# ---------------------------------------------------------------------------------------------
# Changing a shape. Each changes the bmesh it is given and gives it back.

def move(bm, x=0.0, y=0.0, z=0.0):
    bmesh.ops.translate(bm, vec=(x, y, z), verts=bm.verts)
    return bm


def turn(bm, axis, degrees, about=(0, 0, 0)):
    bmesh.ops.rotate(bm, verts=bm.verts, cent=about, matrix=Matrix.Rotation(math.radians(degrees), 3, axis.upper()))
    return bm


def mirror(bm, axis='x'):
    """The other side's copy: the shape mirrored across the plane through the origin, in place."""
    i = 'xyz'.index(axis)
    for v in bm.verts:
        v.co[i] = -v.co[i]
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


def copy(bm):
    return bm.copy()


def join(*parts):
    """Several shapes as one bmesh (the others are freed). Use it for pieces of one material."""
    into = parts[0]
    for other in parts[1:]:
        mesh = bpy.data.meshes.new('joining')
        other.to_mesh(mesh)
        other.free()
        into.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
    return into


def carve(bm, cutter, keep='DIFFERENCE'):
    """bm with cutter cut out of it (DIFFERENCE), what they share (INTERSECT) or both as one
    (UNION), by Blender's exact boolean. Both must be closed solids. The cutter is freed."""
    def stand(shape, name):
        mesh = bpy.data.meshes.new(name)
        shape.to_mesh(mesh)
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        return ob
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(cutter, faces=cutter.faces)
    a, b = stand(bm, 'carve-a'), stand(cutter, 'carve-b')
    cutter.free()
    mod = a.modifiers.new('carve', 'BOOLEAN')
    mod.operation = keep
    mod.solver = 'EXACT'
    mod.object = b
    done = bmesh.new()
    done.from_object(a, bpy.context.evaluated_depsgraph_get())
    for ob in (a, b):
        mesh = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(mesh)
    bm.free()
    return done


def dice(bm, step):
    """Cuts the shape into slices no wider than step along each axis, so the occlusion bake (which
    shades vertices) has vertices to shade across large flat faces. Costs triangles: use the
    largest step that still shows the shade (furniture: 0.08 to 0.15 m)."""
    lo, hi = bounds(bm)
    for i, normal in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        span = hi[i] - lo[i]
        cuts = int(math.ceil(span / step)) - 1
        for k in range(cuts):
            at = [0.0, 0.0, 0.0]
            at[i] = lo[i] + span * (k + 1) / (cuts + 1)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=at, plane_no=normal)
    return bm


def bounds(bm):
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    return lo, hi


# ---------------------------------------------------------------------------------------------
# The prop.

class Prop:
    """A prop: its pieces, each a closed solid of one material. paints is {material name: (r, g, b)
    or None}; a name must be stone-<key> or lit-<key> (see the top of this file). budget is the
    triangle ceiling (the spec's 12000 a prop)."""

    def __init__(self, name, materials, budget=12000):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name = name
        self.budget = budget
        self.pieces = []
        self.mats = {}
        for key in materials:
            kind = key.split('-', 1)[0]
            if kind not in KINDS or '-' not in key:
                fail(f'{name}: material {key!r} is not stone-<key> or lit-<key>')
            rgb, rough = PREVIEW[kind]
            m = bpy.data.materials.new(key)
            m.use_nodes = True
            bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            shade = m.node_tree.nodes.new('ShaderNodeVertexColor')     # colour times shade, as the room paints it: the exporter
            shade.layer_name = SHADE                                   # writes the shade of the materials that use it
            tint = m.node_tree.nodes.new('ShaderNodeMix')
            tint.data_type, tint.blend_type = 'RGBA', 'MULTIPLY'
            tint.inputs['Factor'].default_value = 1.0
            colors = [s for s in tint.inputs if s.type == 'RGBA']
            colors[1].default_value = (*rgb, 1.0)
            m.node_tree.links.new(shade.outputs['Color'], colors[0])
            m.node_tree.links.new(next(s for s in tint.outputs if s.type == 'RGBA'), bsdf.inputs['Base Color'])
            bsdf.inputs['Roughness'].default_value = rough
            bsdf.inputs['Metallic'].default_value = 0.0
            m.diffuse_color = (*rgb, 1.0)
            self.mats[key] = m

    def add(self, material, bm, smooth=30.0):
        """One piece of one material; the bmesh is used up. Faces meeting at under smooth degrees
        shade as one surface; sharper edges stay crisp (a chamfer at 45 degrees stays a facet)."""
        if material not in self.mats:
            fail(f'{self.name}: no material {material}')
        if not bm.faces:
            bm.free()
            return
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        limit = math.radians(smooth)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < limit
        mesh = bpy.data.meshes.new(f'{self.name}-{material}-{len(self.pieces)}')
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(self.mats[material])
        ob = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        self.pieces.append(ob)

    def shade_in(self, rays=24, reach=0.25, floor=0.12, ground=True, against=(), least=0.35, bend=1.0):
        """Bakes onto every vertex how open it is to the light round it (herdr-world's bake): each
        vertex looks out along rays spread over the half of the sky it faces and counts those that
        meet the prop (or, with ground, the floor at y = 0) within reach. Creases, the underside of
        a top, the feet and the inside of a recess come out darker. floor is a height under which
        it darkens a little more (contact with the floor); 0 leaves that out. against: four-cornered
        faces of what the piece is set on (a wall, a slab), for the rays only. least is the shade where
        nothing is open, bend how fast it gets there. The room multiplies each surface's colour by it (COLOR_0)."""
        from mathutils.bvhtree import BVHTree
        points, faces = [], []
        for ob in self.pieces:
            base = len(points)
            points.extend(v.co.copy() for v in ob.data.vertices)
            faces.extend([base + i for i in p.vertices] for p in ob.data.polygons)
        if ground:                                         # the floor the prop stands on, for the rays only
            base = len(points)
            points.extend(Vector(p) for p in ((-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)))
            faces.append([base, base + 1, base + 2, base + 3])
        for corners in against:
            base = len(points)
            points.extend(Vector(p) for p in corners)
            faces.append([base, base + 1, base + 2, base + 3])
        tree = BVHTree.FromPolygons(points, faces)
        spread = []
        for i in range(rays):                              # even over the hemisphere, more of them near the normal
            u = (i + 0.5) / rays
            r, a = math.sqrt(u), i * 2.39996323
            spread.append((r * math.cos(a), r * math.sin(a), math.sqrt(1.0 - u)))
        for ob in self.pieces:
            mesh = ob.data
            shades = []
            for v in mesh.vertices:
                n = v.normal
                t = n.orthogonal().normalized()
                b = n.cross(t)
                start = v.co + n * 0.0015
                met = sum(1 for x, y, z in spread if tree.ray_cast(start, t * x + b * y + n * z, reach)[0] is not None)
                low = max(0.0, min(1.0, (floor - v.co.y) / floor)) if floor > 0 else 0.0
                shades.append((least + (1.0 - least) * (1.0 - met / rays) ** bend) * (1.0 - 0.25 * low))
            layer = mesh.color_attributes.new(SHADE, 'BYTE_COLOR', 'CORNER')
            flat = []
            for loop in mesh.loops:
                s = shades[loop.vertex_index]
                flat.extend((s, s, s, 1.0))
            layer.data.foreach_set('color', flat)
            mesh.color_attributes.active_color = layer
            mesh.color_attributes.render_color_index = 0

    def finish(self, **shade):
        """Bakes the shade, joins every piece into one object named for the prop and turns it to
        Blender's axes. Prints TRIS and gives back the triangle count."""
        if not self.pieces:
            fail(f'{self.name}: no pieces')
        self.shade_in(**shade)
        obs = self.pieces
        if len(obs) > 1:
            with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]):
                bpy.ops.object.join()
        ob = obs[0]
        ob.data.transform(TO_BLENDER)
        ob.name = ob.data.name = self.name
        self.object = ob
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print('TRIS', tris, flush=True)
        if tris > self.budget:
            print(f'WARNING: {self.name} is {tris} triangles, over its budget of {self.budget}', flush=True)
        return tris

    def write(self, path):
        """The .glb: positions, normals, the baked shade (COLOR_0, on every material's primitive; see
        SHADE) and the materials by name."""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True, export_normals=True,
                                  export_texcoords=False, export_tangents=False, export_materials='EXPORT',
                                  export_vertex_color='MATERIAL', export_all_vertex_colors=False,
                                  export_draco_mesh_compression_enable=False, export_cameras=False, export_lights=False, export_animations=False,
                                  export_extras=False)
        print('WROTE', os.path.relpath(path, ROOT), os.path.getsize(path), flush=True)

    def preview(self, outdir, views, size=900, ground=True):
        """Quick look renders in Workbench (no lights to set up, a second or two each): the shade
        shown as the vertex colour, so what the bake did is what you see. views is
        {name: (camera position, target, fov degrees)} in the room's axes. Writes
        <outdir>/<prop>-<view>.png."""
        os.makedirs(outdir, exist_ok=True)
        scene = bpy.context.scene
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.display.shading.light = 'STUDIO'
        scene.display.shading.color_type = 'VERTEX'
        scene.display.shading.show_cavity = False
        scene.display.shading.show_backface_culling = True
        scene.render.resolution_x = size
        scene.render.resolution_y = round(size * 9 / 16)
        scene.render.film_transparent = False
        cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
        scene.collection.objects.link(cam)
        scene.camera = cam
        floor = bpy.data.objects.new('floor', bpy.data.meshes.new('floor'))
        bm = box(8, 0.02, 8, (0, -0.011, 0), bevel=0)
        bm.transform(TO_BLENDER)
        bm.to_mesh(floor.data)
        bm.free()
        scene.collection.objects.link(floor)
        floor.hide_render = not ground
        for name, (at, target, fov) in views.items():
            pos, aim = TO_BLENDER @ Vector(at), TO_BLENDER @ Vector(target)
            cam.location = pos
            cam.rotation_euler = (aim - pos).to_track_quat('-Z', 'Y').to_euler()
            cam.data.sensor_fit = 'VERTICAL'
            cam.data.angle = math.radians(fov)
            scene.render.filepath = os.path.join(outdir, f'{self.name}-{name}.png')
            bpy.ops.render.render(write_still=True)
            print('PREVIEW', scene.render.filepath, flush=True)
        bpy.data.objects.remove(floor)


def run(name, build, materials, views=None, shade=None, budget=12000):
    """The whole of a prop file's main: build(prop) adds the pieces, then the bake, the .glb (to
    public/world/models/<name>.glb unless --out says otherwise) and, with --preview DIR, the views."""
    args = arguments()
    prop = Prop(name, materials, budget)
    build(prop)
    prop.finish(**(shade or {}))
    prop.write(args['out'] or os.path.join(ROOT, 'public', 'world', 'models', name + '.glb'))
    if args['preview']:
        prop.preview(args['preview'], views or {'quarter': ((1.6, 1.4, 2.2), (0, 0.4, 0), 40)})