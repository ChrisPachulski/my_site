# The cast's kit: figures and small things whose named parts stay separate objects, so the engine can
# turn them at their joints (SPEC.md, "Lane B"). It borrows the room kit's shapes
# (world-models/kit.py, unchanged) and adds what a jointed figure needs: nodes with an origin and a
# parent, lofts between hand-drawn sections, convex hulls, and a shade baked node by node.
#
# Everything is drawn in the figure's own frame, standing at rest: metres, +y up, front toward +z,
# the figure's left at +x. A node's "at" is its joint in that same frame, so a part is drawn where it
# is seen and the kit moves it to its joint as it is written.
import json
import math
import os
import struct
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import kit                                                  # noqa: E402

kit.KINDS = ('stone', 'lit', 'paint', 'glow')
kit.PREVIEW = {**kit.PREVIEW, 'paint': ((0.60, 0.50, 0.40), 0.85), 'glow': ((1.0, 0.75, 0.35), 0.6)}
OUT = os.path.join(kit.ROOT, 'public', 'world', 'village')


# ---------------------------------------------------------------------------------------------
# Shapes.

def loft(rings, paint=None, caps=(True, True)):
    """A skin over rings of points (all of one length; a ring of one point is a tip). paint(i, j) gives
    the material index of the quad between rings i and i + 1 at column j. caps says which ends are
    closed: an end sunk in another solid is left open, which saves its triangles."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = max(len(r) for r in rows)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for j in range(n):
            k = (j + 1) % n
            corners = []
            for v in (a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]):
                if v not in corners:
                    corners.append(v)
            if len(corners) > 2:
                bm.faces.new(corners).material_index = paint(i, j) if paint else 0
    ends = [bm.faces.new(r) if len(r) > 2 else None for r in (rows[0], rows[-1])]
    for i, face in zip((0, len(rows) - 2), ends):
        if face and paint:
            face.material_index = paint(i, 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)       # while it is closed: add() leaves an open skin as it is
    bmesh.ops.delete(bm, geom=[f for f, keep in zip(ends, caps) if f and not keep], context='FACES_ONLY')
    return bm


def sec(z, w, lo, hi, top=0.55, bot=0.55, upper=0.66, lower=0.36):
    """One section of a head or a body seen from the front: w half its width, lo and hi its bottom
    and top. Ten points: the top's middle, the crown's edge, the widest pair, the under edge, the
    bottom's middle, and the same back up the other side. mirrored() says which column is which."""
    h = hi - lo
    half = [(0, hi), (w * top, hi - h * 0.05), (w, lo + h * upper), (w * 0.97, lo + h * lower), (w * bot, lo + h * 0.04), (0, lo)]
    return [Vector((x, y, z)) for x, y in half] + [Vector((-x, y, z)) for x, y in half[-2:0:-1]]


def mirrored(pick):
    """A loft's paint for sec() rings, told once for both sides: pick(i, c), c = 0 the crown, 1 the
    brow, 2 the cheek, 3 the jowl, 4 the underside."""
    return lambda i, j: pick(i, j if j < 5 else 9 - j)


def oval(y, rx, rz, n=16, fold=0.0, z=0.0, square=0.85, lift=0.0, uneven=0.0):
    """A level ring of cloth: rx by rz, every other point pushed out by fold (a pleat), lift raising
    its front. uneven shifts the pleats so they do not read as a gear."""
    ring = []
    for i in range(n):
        a = kit.TAU * i / n + uneven * math.sin(i * 2.4) * (i % 2)
        k = 1 + (fold * (1 + 0.45 * math.sin(i * 1.7)) if i % 2 else -fold * 0.6)
        s, c = math.sin(a), math.cos(a)
        ring.append(Vector((rx * k * math.copysign(abs(s) ** square, s), y + lift * max(0.0, c), z + rz * k * math.copysign(abs(c) ** square, c))))
    return ring


def tube(points, radii, n=8, turn=0.5, paint=None, caps=(True, True)):
    """A limb through points; each radius a number, or (across, fore and aft). A radius of 0 is a tip."""
    pts = [Vector(p) for p in points]
    rings = []
    side = None
    for i, (p, r) in enumerate(zip(pts, radii)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 0, 1))
        side = (side - t * side.dot(t)).normalized()
        up = t.cross(side)
        ra, rb = r if isinstance(r, tuple) else (r, r)
        if ra == 0:
            rings.append([p])
            continue
        rings.append([p + side * (ra * math.cos(kit.TAU * (j + turn) / n)) + up * (rb * math.sin(kit.TAU * (j + turn) / n)) for j in range(n)])
    return loft(rings, paint, caps)


def hull(points):
    """The solid stretched over a handful of points: planes, for brows, muzzles, hands."""
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    done = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=list({v for v in done['geom_interior'] + done['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts[:], edges=bm.edges[:])
    return bm


def both(points):
    """A hull's points and their mirror images: a piece that straddles the middle."""
    return [Vector(p) for p in points] + [Vector((-p[0], p[1], p[2])) for p in points]


def bead(r, at=(0, 0, 0), n=8, m=4):
    """A faceted ball or egg: r a number or (x, y, z)."""
    rx, ry, rz = r if isinstance(r, tuple) else (r, r, r)
    bm = kit.lathe([(math.sin(math.pi * k / m) if 0 < k < m else 0, -math.cos(math.pi * k / m)) for k in range(m + 1)], n)
    bmesh.ops.scale(bm, vec=(rx, ry, rz), verts=bm.verts)
    return kit.move(bm, *at)


def gem(w, h, deep, n=8, flat=0.6):
    """A low dome facing +z, w by h half sizes: an eye, a nose pad. Its back is open: sink it."""
    def ring(k, z):
        return [Vector((w * k * math.cos(kit.TAU * (i + 0.5) / n), h * k * math.sin(kit.TAU * (i + 0.5) / n), z)) for i in range(n)]
    return loft([ring(1, -deep), ring(flat, deep)], caps=(False, True))


def slab(outline, thick, inset=0.12, leaf=False):
    """A flat shape (x, y points round its edge) with thickness, its faces drawn in for a chamfer. A
    leaf is only the front half, open behind, to lie on another."""
    mid = sum((Vector(p) for p in outline), Vector((0, 0))) / len(outline)
    def ring(k, z):
        return [Vector((*(mid + (Vector(p) - mid) * k), z)) for p in outline]
    if leaf:
        return loft([ring(1, -thick / 2), ring(1 - inset, thick / 2)], caps=(False, True))
    return loft([ring(1 - inset, -thick / 2), ring(1, 0), ring(1 - inset, thick / 2)])


def sheet(points, faces, thick):
    """A skin with thickness over flat faces that share points (a wing): one closed solid."""
    pts = [Vector(p) for p in points]
    normals = [Vector() for _ in pts]
    for f in faces:
        n = (pts[f[1]] - pts[f[0]]).cross(pts[f[2]] - pts[f[0]]).normalized()
        for i in f:
            normals[i] += n
    bm = bmesh.new()
    over = [bm.verts.new(p + n.normalized() * thick / 2) for p, n in zip(pts, normals)]
    under = [bm.verts.new(p - n.normalized() * thick / 2) for p, n in zip(pts, normals)]
    edges = {}
    for f in faces:
        bm.faces.new([over[i] for i in f])
        bm.faces.new([under[i] for i in reversed(f)])
        for a, b in zip(f, f[1:] + f[:1]):
            edges[frozenset((a, b))] = None if frozenset((a, b)) in edges else (a, b)
    for e in edges.values():
        if e:
            bm.faces.new((over[e[1]], over[e[0]], under[e[0]], under[e[1]]))
    return bm


def ribbon(path, ridges=5, high=0.02, low=0.008):
    """A length of folded cloth laid along path: [(point, outward, width)]. Its face is ridges and
    troughs that run its length; its back is flat."""
    pts = [Vector(p) for p, _, _ in path]
    rings = []
    for i, (_, out, width) in enumerate(path):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out = Vector(out)
        out = (out - t * out.dot(t)).normalized()
        across = t.cross(out)
        face = [pts[i] + across * (width * (k / (ridges - 1) - 0.5)) + out * (high if k % 2 else low) for k in range(ridges)]
        rings.append(face + [pts[i] + across * (width * 0.46) - out * 0.012, pts[i] - across * (width * 0.46) - out * 0.012])
    return loft(rings)


def fin(z0, z1, y0, y1, tip, thick=0.02):
    """A blade standing on the middle line: a crest, a spine, a tuft. tip is (y, z)."""
    t = thick / 2
    return hull([(t, y0, z0), (-t, y0, z0), (t, y1, z1), (-t, y1, z1), (0, *tip)])


def face_to(bm, at, toward, roll=0.0):
    """Turns a shape drawn facing +z to face toward, rolled by degrees first, and moves it to at."""
    z = Vector(toward).normalized()
    x = Vector((0, 1, 0)).cross(z).normalized()
    turn = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    bm.transform(Matrix.Translation(Vector(at)) @ turn @ Matrix.Rotation(math.radians(roll), 4, 'Z'))
    return bm


def pose(bm, at, rx=0, ry=0, rz=0):
    """Turns about the origin (degrees: z, then x, then y) and moves to at."""
    for axis, a in (('z', rz), ('x', rx), ('y', ry)):
        if a:
            kit.turn(bm, axis, a)
    return kit.move(bm, *at)


def flip(bm):
    return kit.mirror(bm.copy())


# ---------------------------------------------------------------------------------------------
# What the heads share. Drawn on the left (+x) and mirrored.

def eyes(f, node, at, toward, w, h, slit=None, lid=0.0, socket=1.45, look=(0, 0)):
    """An animal's eyes: a dark socket sunk in the head, the iris in it (glow-eye: dark by day, lit at
    night), a dark pupil: round, or a slit this wide (a share of w). lid rolls the eye, in degrees."""
    n = Vector(toward).normalized()
    p = Vector(at)
    f.pair(node, 'paint-dark', face_to(gem(w * socket, h * socket, 0.004, 8, 0.86), p, toward, lid))
    f.pair(node, 'glow-eye', face_to(gem(w, h, 0.0045, 8, 0.66), p + n * 0.0035, toward, lid))
    pupil = gem(w * (slit or 0.56), h * (0.84 if slit else 0.56), 0.0035, 6, 0.6)
    f.pair(node, 'paint-dark', face_to(pupil, p + n * 0.0072 + Vector((look[0], look[1], 0)), toward, lid))


def ear(f, node, outline, at, rx=0, ry=0, rz=0, thick=0.022, outer='paint-fur', inner='paint-fur2', small=0.66, drop=0.0):
    """An ear with thickness: the shell, and the inside of it as a smaller leaf standing proud."""
    f.pair(node, outer, pose(slab(outline, thick), at, rx, ry, rz))
    low = min(p[1] for p in outline)
    leaf = [(x * small, low + (y - low) * small + drop) for x, y in outline]
    f.pair(node, inner, pose(kit.move(slab(leaf, 0.010, 0.16, True), 0, 0, thick / 2), at, rx, ry, rz))


def scruff(f, wide=0.080, key='paint-fur'):
    """The fur that comes down over the biped's neck and lies on its collar in points."""
    rings = []
    for y, r, spike in ((0.085, 0.80, 0), (0.030, 1.04, 0), (-0.018, 1.26, 0.014), (-0.030, 1.05, 0.014)):
        ring = oval(y, wide * r, wide * r * 0.86, 12, 0, -0.008)
        rings.append([Vector((p.x * (1.10 if j % 2 and spike else 1), p.y - (spike if j % 2 else -spike), p.z * (1.10 if j % 2 and spike else 1))) for j, p in enumerate(ring)])
    f.add('head', key, loft(rings, caps=(False, False)))


def head_run(name, build, tail=None, size=1.0, **shade):
    """A head file's main: the head at the origin (its neck joint) and, with tail, a tail whose
    origin is its root in the frame of the biped's pelvis: hang it on the pelvis as it comes. size
    draws the head larger than life about the neck: the town's folk are toys."""
    def both_nodes(f):
        f.node('head')
        build(f)
        bmesh.ops.scale(f.nodes['head']['bm'], vec=(size, size, size), verts=f.nodes['head']['bm'].verts)
        if tail:
            f.node('tail', None, tail[0])
            tail[1](f)
    run(name, both_nodes, 850, {'front': ((0, 0.16, 1.3), (0, 0.12, 0), 24), 'quarter': ((0.75, 0.25, 0.95), (0, 0.12, 0), 24)}, **{'reach': 0.09, **shade})


# ---------------------------------------------------------------------------------------------
# The figure.

def write_glb(path, nodes):
    """The .glb, written here and not by Blender's exporter: the 5.2 exporter gives the baked shade to a
    mesh's first material only and white to the rest. Nodes keep their names, joints and parents; the
    shade is four bytes a corner. nodes is Figure.nodes once finished."""
    doc = {'asset': {'version': '2.0', 'generator': 'world-models/village/cast/_kit.py'}, 'scene': 0, 'scenes': [{'name': 'Scene', 'nodes': []}],
           'nodes': [], 'meshes': [], 'materials': [], 'accessors': [], 'bufferViews': [], 'buffers': []}
    body = bytearray()

    def put(data, target, kind, form, count, **more):
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(body), 'byteLength': len(data), 'target': target})
        body.extend(data + b'\0' * (-len(data) % 4))
        doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': form, 'count': count, 'type': kind, **more})
        return len(doc['accessors']) - 1

    painted = {}
    names = sorted(nodes)
    for name in names:
        n = nodes[name]
        at = n['at'] - (nodes[n['parent']]['at'] if n['parent'] else Vector())
        entry = {'name': name}
        if at.length > 1e-7:
            entry['translation'] = [round(v, 6) + 0.0 for v in at]
        if n.get('turn'):
            entry['rotation'] = [math.sin(n['turn'] / 2), 0, 0, math.cos(n['turn'] / 2)]
        below = [i for i, other in enumerate(names) if nodes[other]['parent'] == name]
        if below:
            entry['children'] = below
        if not n['parent']:
            doc['scenes'][0]['nodes'].append(len(doc['nodes']))
        doc['nodes'].append(entry)
        mesh = n['object'].data
        if mesh is None:
            continue
        mesh.calc_loop_triangles()
        shade = mesh.color_attributes['shade'].data
        parts = {}
        for t in mesh.loop_triangles:
            corners, index = parts.setdefault(t.material_index, ({}, []))
            for loop in t.loops:
                p, q = mesh.vertices[mesh.loops[loop].vertex_index].co, mesh.corner_normals[loop].vector
                key = (p.x, p.z, -p.y, *(round(v, 4) + 0.0 for v in (q.x, q.z, -q.y)), round(shade[loop].color[0] * 255))
                index.append(corners.setdefault(key, len(corners)))
        primitives = []
        for slot in sorted(parts):
            corners, index = parts[slot]
            key = mesh.materials[slot].name
            if key not in painted:
                painted[key] = len(doc['materials'])
                doc['materials'].append({'name': key, 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 0.85}})
            rows, count = list(corners), len(corners)
            if count > 65535:
                kit.fail(f'{name}: {count} corners in one part, too many for a short index')
            points = [struct.pack('<3f', *r[:3]) for r in rows]
            exact = [struct.unpack('<3f', p) for p in points]
            primitives.append({'attributes': {
                'POSITION': put(b''.join(points), 34962, 'VEC3', 5126, count, min=[min(p[i] for p in exact) for i in range(3)], max=[max(p[i] for p in exact) for i in range(3)]),
                'NORMAL': put(b''.join(struct.pack('<3f', *Vector(r[3:6]).normalized()) for r in rows), 34962, 'VEC3', 5126, count),
                'COLOR_0': put(b''.join(bytes((r[6], r[6], r[6], 255)) for r in rows), 34962, 'VEC4', 5121, count, normalized=True),
            }, 'indices': put(struct.pack(f'<{len(index)}H', *index), 34963, 'SCALAR', 5123, len(index)), 'material': painted[key]})
        entry['mesh'] = len(doc['meshes'])
        doc['meshes'].append({'name': mesh.name, 'primitives': primitives})
    doc['buffers'].append({'byteLength': len(body)})
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(body)) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(body), b'BIN\0') + body)
    print('WROTE', os.path.relpath(path, kit.ROOT), os.path.getsize(path), flush=True)


class Figure:
    """One .glb of named nodes. node() declares a joint, add() hangs solids on it, finish() bakes and
    parents, write() writes."""

    preview = kit.Prop.preview

    def write(self, path):
        write_glb(path, self.nodes)

    def __init__(self, name, budget):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name, self.budget = name, budget
        self.nodes = {}                                     # in order: {name: {parent, at, bm, mats}}
        self.mats = {}

    def node(self, name, parent=None, at=(0, 0, 0)):
        if parent and parent not in self.nodes:
            kit.fail(f'{self.name}: {name} hangs on {parent}, which is not declared')
        self.nodes[name] = {'parent': parent, 'at': Vector(at), 'bm': bmesh.new(), 'mats': []}
        return name

    def material(self, key):
        if key not in self.mats:
            kind = key.split('-', 1)[0]
            if kind not in kit.KINDS or '-' not in key:
                kit.fail(f'{self.name}: material {key!r} is not of a known kind')
            rgb, rough = kit.PREVIEW[kind]
            m = bpy.data.materials.new(key)
            m.use_nodes = True
            bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
            bsdf.inputs['Roughness'].default_value = rough
            self.mats[key] = m
        return self.mats[key]

    def add(self, node, materials, bm, smooth=0.0):
        """One solid on a node; the bmesh is used up. materials is a name, or the list the solid's
        material indices count into. Facets stay facets unless smooth (degrees) says otherwise."""
        names = [materials] if isinstance(materials, str) else materials
        to = self.nodes[node]
        for name in names:
            self.material(name)
        if all(len(e.link_faces) == 2 for e in bm.edges):
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        used = sorted({f.material_index for f in bm.faces})
        for i in used:
            if names[i] not in to['mats']:
                to['mats'].append(names[i])
        slot = {i: to['mats'].index(names[i]) for i in used}
        for f in bm.faces:
            f.material_index = slot[f.material_index]
            f.smooth = smooth > 0
        for e in bm.edges:
            e.smooth = smooth > 0 and len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(smooth)
        mesh = bpy.data.meshes.new('adding')
        bm.to_mesh(mesh)
        bm.free()
        to['bm'].from_mesh(mesh)
        bpy.data.meshes.remove(mesh)

    def pair(self, nodes, materials, bm, smooth=0.0):
        """A solid drawn on the left (+x) and its mirror image: on nodes (left, right), or both on one."""
        left, right = (nodes, nodes) if isinstance(nodes, str) else nodes
        self.add(right, materials, flip(bm), smooth)
        self.add(left, materials, bm, smooth)

    def bake(self, name, others, reach, rays, ground, least):
        """Each corner looks out over the half of the sky its facet faces and counts what it meets of
        its own node and of others (the parts that stand by it at rest) within reach."""
        points, faces = [], []
        for n in (name, *others):
            src = self.nodes[n]['bm']
            src.verts.index_update()
            base = len(points)
            points.extend(v.co.copy() for v in src.verts)
            faces.extend([base + v.index for v in f.verts] for f in src.faces)
        if ground:
            base = len(points)
            points.extend(Vector(p) for p in ((-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)))
            faces.append([base, base + 1, base + 2, base + 3])
        tree = BVHTree.FromPolygons(points, faces)
        spread = []
        for i in range(rays):
            u = (i + 0.5) / rays
            r, a = math.sqrt(u), i * 2.39996323
            spread.append((r * math.cos(a), r * math.sin(a), math.sqrt(1.0 - u)))
        bm = self.nodes[name]['bm']
        flat = []
        for f in bm.faces:
            mid = f.calc_center_median()
            for loop in f.loops:
                n = loop.vert.normal if f.smooth else f.normal
                t = n.orthogonal().normalized()
                b = n.cross(t)
                start = loop.vert.co.lerp(mid, 0.08) + n * 0.0012
                met = sum(1 for x, y, z in spread if tree.ray_cast(start, t * x + b * y + n * z, reach)[0] is not None)
                s = least + (1 - least) * (1.0 - met / rays)
                flat.extend((s, s, s, 1.0))
        self.nodes[name]['shade'] = flat

    def finish(self, near=None, reach=0.12, rays=28, ground=False, least=0.38):
        """Bakes each node (near: {node: the nodes that shade it too}), turns everything to Blender's
        axes and parents it. Prints the tree and the triangles."""
        near = near or {}
        for name, n in self.nodes.items():
            n['bm'].normal_update()
        for name, n in self.nodes.items():
            if n['bm'].faces:
                self.bake(name, near.get(name, ()), reach, rays, ground, least)
        total = 0
        for name, n in self.nodes.items():
            data = None
            tris = sum(len(f.verts) - 2 for f in n['bm'].faces)
            if tris:
                data = bpy.data.meshes.new('mesh-' + name)  # never a node's own name: three keeps names unique
                n['bm'].transform(kit.TO_BLENDER @ Matrix.Translation(-n['at']))
                n['bm'].to_mesh(data)
                for key in n['mats']:
                    data.materials.append(self.mats[key])
                data.color_attributes.new('shade', 'BYTE_COLOR', 'CORNER').data.foreach_set('color', n['shade'])
                data.color_attributes.active_color_index = 0
                data.color_attributes.render_color_index = 0
            n['bm'].free()
            ob = bpy.data.objects.new(name, data)
            bpy.context.scene.collection.objects.link(ob)
            above = self.nodes[n['parent']] if n['parent'] else None
            ob.parent = above['object'] if above else None
            ob.location = kit.TO_BLENDER @ (n['at'] - (above['at'] if above else Vector()))
            ob.rotation_euler = (n.get('turn', 0.0), 0, 0)      # about x, the one axis both frames share
            n['object'] = ob
            total += tris
            print(f"NODE {name} < {n['parent'] or '-'} at {tuple(round(v, 3) for v in n['at'])} {tris} triangles", flush=True)
        print('TRIS', total, flush=True)
        if total > self.budget:
            print(f'WARNING: {self.name} is {total} triangles, over its budget of {self.budget}', flush=True)


def run(name, build, budget=2500, views=None, **shade):
    """A model file's main: build(figure), the bake, the .glb and, with --preview DIR, quick views."""
    args = kit.arguments()
    figure = Figure(name, budget)
    build(figure)
    figure.finish(**shade)
    figure.write(args['out'] or os.path.join(OUT, name + '.glb'))
    if args['preview']:
        figure.preview(args['preview'], views or {'quarter': ((1.6, 1.5, 2.6), (0, 0.6, 0), 40)})
