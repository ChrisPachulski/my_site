# The modelling kit for the room's furniture: what every world-models/<prop>.py is built with.
#
# Everything is made in the room's axes: metres at true size, +y up, the prop's front toward +z, what
# stands on the floor sunk 4 mm under y = 0. A prop is pieces, each a closed solid of one finish, in one or more
# named parts (what the station moves or repeats on its own). The kit bakes onto every corner what the room's one
# furniture material reads (src/world/stations/_made.js), all of a part in one draw call:
#   COLOR_0   r  how open the spot is to the light round it, 0.25 to 1
#             g  how much of an arris it is: 1 on a rounded edge a hand would rub, 0 on a face
#             b  which way the grain runs (0 x, 1 y, 2 z) and a number of the piece's own, of 80
#             a  the finish, KINDS
# A 'lit-<key>' piece is a self-lit line, drawn by the room in palette.role[<key>], and carries its place alone.
#
# The .glb is written here and not by Blender's exporter: places in 16 bits, normals and the bake in 8
# (KHR_mesh_quantization, which three reads as it is), a third of the exporter's bytes. No textures, UVs, text or Draco.
#
#   Blender --background --factory-startup --python world-models/<prop>.py -- [--out FILE] [--preview DIR]
import json
import math
import os
import struct
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

TAU = math.tau
TO_BLENDER = Matrix.Rotation(math.radians(90), 4, 'X')      # the room's +y up to Blender's +z up
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The finishes, by the number _made.js knows them by, and what the previews paint them with.
KINDS = {'stone': 0, 'marble': 1, 'dark': 2, 'oak': 3, 'bronze': 4, 'brass': 5, 'leather': 6, 'paper': 7, 'cloth': 8, 'walnut': 9}
PREVIEW = [(0.70, 0.67, 0.60), (0.82, 0.80, 0.76), (0.22, 0.22, 0.26), (0.36, 0.20, 0.10), (0.30, 0.24, 0.14), (0.66, 0.48, 0.20), (0.25, 0.10, 0.07), (0.85, 0.80, 0.66), (0.40, 0.12, 0.50), (0.30, 0.17, 0.09)]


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
# Profiles, and what is run or turned from them.

def prof(*items, n=4):
    """A moulding's profile as points. An item is a point (a, b), or a curve from the last point: ('h', a, b) a quarter round
    that sets out along a, ('v', a, b) one that sets out along b, ('t', a, b, out) a half round standing out by out."""
    pts = []
    for it in items:
        if not isinstance(it[0], str):
            pts.append((float(it[0]), float(it[1])))
            continue
        (a0, b0), (a1, b1) = pts[-1], it[1:3]
        for i in range(1, n + 1):
            t = i / n * math.pi / 2
            if it[0] == 'h':
                pts.append((a0 + (a1 - a0) * math.sin(t), b0 + (b1 - b0) * (1 - math.cos(t))))
            elif it[0] == 'v':
                pts.append((a0 + (a1 - a0) * (1 - math.cos(t)), b0 + (b1 - b0) * math.sin(t)))
        if it[0] == 't':
            for i in range(1, n + 2):
                t = i / (n + 1)
                pts.append((a0 + (a1 - a0) * t + it[3] * math.sin(math.pi * t), b0 + (b1 - b0) * (1 - math.cos(math.pi * t)) / 2))
    return pts


def turned(profile, segments=32):
    """prof() of (radius, y) from the foot up, closed on the axis at both ends and turned."""
    return lathe([(0.0, profile[0][1])] + list(profile) + [(0.0, profile[-1][1])], segments)


def fluted(r0, r1, y0, y1, flutes=20, deep=0.012, across=5, up=1):
    """A fluted shaft: its hollows round, a flat fillet a fifth as wide between."""
    bm = bmesh.new()
    rings = []
    for k in range(up + 1):
        t = k / up
        r, y = r0 + (r1 - r0) * t, y0 + (y1 - y0) * t
        row = []
        for j in range(flutes * across):
            u = 2 * (j % across) / (across - 1) - 1          # -1 to 1 over the hollow
            row.append(bm.verts.new(ring_point(r - deep * (1 - u * u), TAU * (j // across + 0.5 + 0.4 * u) / flutes, y)))
        rings.append(row)
    n = flutes * across
    for lo, hi in zip(rings, rings[1:]):
        for j in range(n):
            bm.faces.new((lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return bm


def ring(profile, w, d, plane='xz', at=(0, 0, 0), back=0.012, sides=False):
    """A moulding run round a rectangle w by d with mitred corners. profile is prof() of (out, up): out from the rectangle's
    edge, up the third axis. plane 'xz' runs it round a block standing on the floor, 'xy' round a panel on a wall, up
    toward the room. back: how far it is let in behind its edge. sides gives [(grain, shape)], a length a side."""
    inner = min(a for a, _ in profile) - back
    loop = list(profile) + ([(inner, profile[-1][1]), (inner, profile[0][1])] if plane == 'xz' else [(profile[-1][0], -back), (profile[0][0], -back)])
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]

    def spot(c, a, b):
        u, v = c[0] * (w / 2 + a), c[1] * (d / 2 + a)
        return Vector((u, b, v)) if plane == 'xz' else Vector((u, v, b))
    out = []
    whole = None if sides else bmesh.new()
    rows = None if sides else [[whole.verts.new(spot(c, a, b)) for a, b in loop] for c in corners]
    for i in range(4):
        bm = bmesh.new() if sides else whole
        lo, hi = ([bm.verts.new(spot(corners[k % 4], a, b)) for a, b in loop] for k in (i, i + 1)) if sides else (rows[i], rows[(i + 1) % 4])
        for j in range(len(loop)):
            k = (j + 1) % len(loop)
            bm.faces.new((lo[j], hi[j], hi[k], lo[k]))
        if sides:
            bm.faces.new(lo)
            bm.faces.new(list(reversed(hi)))
            out.append(('x' if i % 2 == 0 else ('z' if plane == 'xz' else 'y'), move(bm, *at)))
    return out if sides else move(whole, *at)


def sweep(points, section, scales=None, side=(0, 0, 1), closed=False):
    """A closed section [(a, b)] carried along points: a along side, b square to it and to the way it runs."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    n = len(pts)
    rows = []
    for i, p in enumerate(pts):
        way = (pts[(i + 1) % n] - pts[i - 1]) if closed or 0 < i < n - 1 else (pts[1] - pts[0] if i == 0 else pts[-1] - pts[-2])
        way.normalize()
        s = Vector(side)
        s = (s - way * s.dot(way)).normalized()
        u = way.cross(s)
        k = scales[i] if scales else 1.0
        rows.append([bm.verts.new(p + s * a * k + u * b * k) for a, b in section])
    m = len(section)
    for i in range(n if closed else n - 1):
        lo, hi = rows[i], rows[(i + 1) % n]
        for j in range(m):
            bm.faces.new((lo[j], lo[(j + 1) % m], hi[(j + 1) % m], hi[j]))
    if not closed:
        bm.faces.new(list(reversed(rows[0])))
        bm.faces.new(rows[-1])
    return bm


def circle(r, n=8):
    return [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n)]


def square(w, h, b=0.0):
    """A w by h section, its corners cut by b."""
    x, y = w / 2, h / 2
    if b <= 0:
        return [(-x, -y), (x, -y), (x, y), (-x, y)]
    return [(-x + b, -y), (x - b, -y), (x, -y + b), (x, y - b), (x - b, y), (-x + b, y), (-x, y - b), (-x, -y + b)]


def spline(points, each=4):
    """A Catmull-Rom curve through the points, each spans to a gap."""
    P = [Vector(p) for p in points]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(each):
            t = k / each
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


def prism(outline, depth, bevel=0.003, axis='z'):
    """An outline [(u, v)] made depth thick and centred on 0 along axis: u, v are x, y for 'z', z, y for 'x', x, z for 'y'."""
    bm = bmesh.new()
    put = {'z': lambda u, v, w: (u, v, w), 'x': lambda u, v, w: (w, v, u), 'y': lambda u, v, w: (u, w, v)}[axis]
    lo = [bm.verts.new(put(u, v, -depth / 2)) for u, v in outline]
    hi = [bm.verts.new(put(u, v, depth / 2)) for u, v in outline]
    n = len(outline)
    a, b = bm.faces.new(list(reversed(lo))), bm.faces.new(hi)
    for j in range(n):
        bm.faces.new((lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0:
        rims = list({e for f in (a, b) for e in f.edges} | {e for e in bm.edges if e.calc_face_angle(0.0) > 1.0})
        bmesh.ops.bevel(bm, geom=rims, offset=bevel, segments=1, affect='EDGES', profile=0.5, clamp_overlap=True)
    return bm


def boss(r, h, at=(0, 0, 0), way='z', n=10, waist=0.0):
    """A round boss or a nail's head, its base on at and its dome toward way ('x', '-x', 'y', 'z', '-z')."""
    p = [(0, -0.002), (r, -0.002), (r, h * 0.25), (r * 0.86, h * 0.62), (r * 0.5, h * 0.93), (0, h)] if not waist else [(0, -0.002), (r, -0.002), (r, h * 0.2), (r * 0.82, h * 0.34), (r * 0.62, h * 0.36), (r * 0.62, h * 0.55), (r * 0.42, h * 0.86), (0, h)]
    bm = lathe(p, n)
    turnings = {'y': None, 'z': ('x', 90), '-z': ('x', -90), 'x': ('z', -90), '-x': ('z', 90)}[way]
    if turnings:
        turn(bm, *turnings)
    return move(bm, *at)


def flower(r, low, high, n=8):
    """A round of n petals about +z, their middles raised, on a disc closed under it."""
    bm = bmesh.new()
    rows = []
    for k, z in ((1.0, 0.10), (0.86, 0.72), (0.55, 1.0), (0.26, 0.35)):
        rows.append([bm.verts.new((r * k * (1.0 if i % 2 else (0.80 if k > 0.5 else 0.94)) * math.sin(math.pi * i / n), r * k * (1.0 if i % 2 else (0.80 if k > 0.5 else 0.94)) * math.cos(math.pi * i / n), low + (high - low) * z * (1.0 if i % 2 else 0.25))) for i in range(2 * n)])
    foot = [bm.verts.new((v.co.x, v.co.y, low - 0.003)) for v in rows[0]]
    for a, b in zip([foot] + rows, rows):
        for i in range(2 * n):
            k = (i + 1) % (2 * n)
            bm.faces.new((a[i], b[i], b[k], a[k]))
    bm.faces.new(foot)
    bm.faces.new(rows[-1])
    return bm


def arc(r0, r1, a0, a1, y0, y1, step=0.75):
    """A block on the rotunda's circle: radii r0 to r1, bearings a0 to a1 (degrees, 0 at -z, clockwise from above), y0 to y1."""
    return arc_run([(r0, y0), (r1, y0), (r1, y1), (r0, y1)], a0, a1, step)


def arc_run(section, a0, a1, step=0.75):
    """A closed section [(radius, y)] carried round the rotunda's circle between two bearings."""
    bm = bmesh.new()
    n = max(1, round(abs(a1 - a0) / step))
    rows = []
    for i in range(n + 1):
        b = math.radians(a0 + (a1 - a0) * i / n)
        rows.append([bm.verts.new((r * math.sin(b), y, -r * math.cos(b))) for r, y in section])
    m = len(section)
    for lo, hi in zip(rows, rows[1:]):
        for j in range(m):
            bm.faces.new((lo[j], lo[(j + 1) % m], hi[(j + 1) % m], hi[j]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    return bm


# ---------------------------------------------------------------------------------------------
# The prop.

def spread_over(rays):
    """Ways even over a half sphere about z, more of them near it."""
    out = []
    for i in range(rays):
        u = (i + 0.5) / rays
        r, a = math.sqrt(u), i * 2.39996323
        out.append((r * math.cos(a), r * math.sin(a), math.sqrt(1.0 - u)))
    return out


def meets(tree, start, way, reach):
    """Whether a ray meets a face from its outside. A corner sunk in another piece looks out through that piece's skin."""
    at, normal, _, _ = tree.ray_cast(start, way, reach)
    return at is not None and normal.dot(way) < 0


class Prop:
    """A prop: its pieces by part. budget is the triangle ceiling."""

    def __init__(self, name, budget=12000):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name = name
        self.budget = budget
        self.parts = {}
        self.folds = {}
        self.count = 0

    def fold(self, part, axes):
        """The part is the same on both sides of x = 0 ('x'), or of x = 0 and z = 0 ('xz'): the file keeps the half, or the
        quarter, above nought, and prop() in _made.js makes the rest. Said before the part's first piece."""
        self.folds[part] = axes

    def add(self, kind, bm, part='main', grain=None, smooth=52.0, dice_to=None):
        """One piece of one finish; the bmesh is used up. Faces meeting at under smooth degrees shade as one, the larger
        face's way counting for more, so a narrow chamfer shades as a rounded edge. grain: 'x', 'y' or 'z', which way a
        board runs (the longest way it has, unless told)."""
        if kind not in KINDS and not kind.startswith('lit-'):
            fail(f'{self.name}: no finish {kind}')
        if dice_to:
            dice(bm, dice_to)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        lo, hi = bounds(bm)
        size = hi - lo
        for a in self.folds.get(part, ''):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, 0, 0), plane_no=[float(a == k) for k in 'xyz'])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        axis = 'xyz'.index(grain) if grain else max(range(3), key=lambda i: size[i])
        bm.verts.index_update()
        V = np.array([v.co[:] for v in bm.verts])
        T = np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        self.count += 1
        self.parts.setdefault(part, []).append({'kind': kind, 'V': V, 'T': T, 'axis': axis, 'seed': self.count * 37 % 80, 'fold': self.folds.get(part, ''), 'smooth': math.cos(math.radians(smooth))})

    def bake(self, pieces, rays, reach, ground, edge):
        """Every piece's corners as [place, normal, (r, g, b, a)] and its triangles over them."""
        made = [p for p in pieces if p['kind'] in KINDS]
        points, faces = [], []
        for p in made:
            base = len(points)
            points.extend(map(tuple, p['V']))
            faces.extend(tuple(int(i) + base for i in t) for t in p['T'])
        if ground is not None:
            base = len(points)
            points.extend([(-9, ground, -9), (9, ground, -9), (9, ground, 9), (-9, ground, 9)])
            faces.append((base + 3, base + 2, base + 1, base))
        if not made:
            return
        tree = BVHTree.FromPolygons(points, faces)
        out_ways, in_ways = spread_over(rays), spread_over(12)
        for p in made:
            V, T = p['V'], p['T']
            A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
            cross = np.cross(B - A, C - A)
            area = np.linalg.norm(cross, axis=1)
            N = cross / np.maximum(area, 1e-12)[:, None]
            longest = np.maximum.reduce([np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1), np.linalg.norm(A - C, axis=1)])
            narrow = area / np.maximum(longest, 1e-9) < 0.009
            middle = (A + B + C) / 3
            at = [[] for _ in V]
            for f, t in enumerate(T):
                for v in t:
                    at[v].append(f)
            own = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in T])
            keys, corners, tris = {}, [], []
            for f, t in enumerate(T):
                if any(middle[f]['xyz'.index(a)] < 0 for a in p['fold']):
                    continue
                tri = []
                for v in t:
                    near = [g for g in at[v] if N[g] @ N[f] > p['smooth']]
                    n = (N[near] * area[near, None]).sum(axis=0)
                    n = n / max(np.linalg.norm(n), 1e-12)
                    key = (int(v), *np.round(n, 2), bool(narrow[f]))
                    if key not in keys:
                        keys[key] = len(corners)
                        corners.append([V[v], n, [], []])
                    c = corners[keys[key]]
                    way = middle[f] - V[v]
                    c[2].append(V[v] + way * min(0.4, 0.014 / max(np.linalg.norm(way), 1e-9)))
                    c[3].append(N[f])
                    tri.append(keys[key])
                tris.append(tri)
            for c in corners:
                place = Vector(np.mean(c[2], axis=0))
                n = Vector(c[1]).normalized()
                flat = Vector(np.mean(c[3], axis=0)).normalized()
                t = n.orthogonal().normalized()
                b = n.cross(t)
                start = place + n * 0.002
                met = sum(1 for x, y, z in out_ways if meets(tree, start, t * x + b * y + n * z, reach))
                t = flat.orthogonal().normalized()
                b = flat.cross(t)
                start = place - flat * 0.0004
                thin = sum(1 for x, y, z in in_ways if own.ray_cast(start, t * x + b * y - flat * z, edge)[0] is not None)
                c[2] = 0.25 + 0.75 * (1.0 - met / rays)
                c[3] = min(1.0, thin / 12 * 1.7)
            p['corners'], p['tris'] = corners, tris

    def finish(self, rays=28, reach=0.22, ground=0.0, edge=0.007, free=()):
        """Bakes every part (each alone: a part may be moved), the floor at height ground shading it but for the parts in free."""
        for name, pieces in self.parts.items():
            self.bake(pieces, rays, reach, None if name in free else ground, edge)
        tris = sum(len(p['T']) for ps in self.parts.values() for p in ps)
        print('TRIS', tris, flush=True)
        if tris > self.budget:
            print(f'WARNING: {self.name} is {tris} triangles, over its budget of {self.budget}', flush=True)
        return tris

    def write(self, path):
        """The .glb: a node a part, its one 'made' primitive and one for each lit line."""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        blob, views, accessors, materials, meshes, nodes = bytearray(), [], [], [], [], []

        def view(data, stride=None, target=34962):
            while len(blob) % 4:
                blob.append(0)
            views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data), 'target': target, **({'byteStride': stride} if stride else {})})
            blob.extend(data)
            return len(views) - 1

        def accessor(**a):
            accessors.append(a)
            return len(accessors) - 1

        def material(name):
            if name not in materials:
                materials.append(name)
            return materials.index(name)
        for name, pieces in self.parts.items():
            fold = self.folds.get(name, '')
            for p in pieces:
                if p['kind'] not in KINDS:
                    p['T'] = np.array([t for t in p['T'] if all(p['V'][t].mean(axis=0)['xyz'.index(a)] >= 0 for a in fold)], dtype=int).reshape(-1, 3)
            pieces = [p for p in pieces if len(p['tris'] if p['kind'] in KINDS else p['T'])]
            every = np.concatenate([[c[0] for c in p['corners']] if p['kind'] in KINDS else p['V'][np.unique(p['T'])] for p in pieces])
            lo, hi = every.min(axis=0), every.max(axis=0)
            # Places are whole tenths of a millimetre, which gzip likes; from the fold itself on an axis folded, so its other
            # side is the same numbers below nought.
            mid = np.round([0.0 if a in fold else (l + h) / 2 for a, l, h in zip('xyz', lo, hi)], 4)
            if max(np.abs([lo - mid, hi - mid]).max(axis=0)) > 3.27:
                fail(f'{self.name}: {name} is over 6.5 m across')

            def place(P):
                q = np.zeros((len(P), 4), dtype='<i2')
                q[:, :3] = np.round((np.array(P) - mid) * 1e4)
                return accessor(bufferView=view(q.tobytes(), 8), componentType=5122, normalized=True, count=len(P), type='VEC3', min=q[:, :3].min(axis=0).tolist(), max=q[:, :3].max(axis=0).tolist())

            def indices(I):
                # Each index as how far it is under the next unused one: a corner used for the first time is 0. A third of
                # the file's gzipped bytes otherwise; prop() in _made.js counts them back.
                high, coded = 0, []
                for i in I:
                    coded.append(high - i)
                    high += i == high
                I = coded
                a = np.array(I, dtype='<u4' if max(I) > 65534 else '<u2')
                return accessor(bufferView=view(a.tobytes(), None, 34963), componentType=5125 if a.itemsize == 4 else 5123, count=len(a), type='SCALAR')
            prims = []
            made = [p for p in pieces if p['kind'] in KINDS]
            if made:
                P, N, K, I = [], [], [], []
                for p in made:
                    base = len(P)
                    P += [c[0] for c in p['corners']]
                    N += [[*[int(v) for v in np.clip(np.round(c[1] * 32) * 4, -127, 127)], 0] for c in p['corners']]
                    K += [[round(c[2] * 25) * 10, round(c[3] * 6) * 42, p['axis'] * 80 + p['seed'], KINDS[p['kind']] * 16 + 8] for c in p['corners']]
                    I += [base + i for t in p['tris'] for i in t]
                order = {}                                  # corners in the order they are first used
                for i in I:
                    order.setdefault(i, len(order))
                I = [order[i] for i in I]
                back = sorted(order, key=order.get)
                P, N, K = ([X[i] for i in back] for X in (P, N, K))
                prims.append({'attributes': {'POSITION': place(P),
                                             'NORMAL': accessor(bufferView=view(np.array(N, dtype='i1').tobytes(), 4), componentType=5120, normalized=True, count=len(N), type='VEC3'),
                                             'COLOR_0': accessor(bufferView=view(np.array(K, dtype='u1').tobytes(), 4), componentType=5121, normalized=True, count=len(K), type='VEC4')},
                              'indices': indices(I), 'material': material('made')})
            for key in sorted({p['kind'] for p in pieces} - set(KINDS)):
                P, I = [], []
                for p in pieces:
                    if p['kind'] == key:
                        I += [len(P) + int(i) for t in p['T'] for i in t]
                        P += list(p['V'])
                order = {}
                for i in I:
                    order.setdefault(i, len(order))
                P = [P[i] for i in sorted(order, key=order.get)]
                prims.append({'attributes': {'POSITION': place(P)}, 'indices': indices([order[i] for i in I]), 'material': material(key)})
            called = name + ('_' + fold if fold else '')
            meshes.append({'name': called, 'primitives': prims})
            nodes.append({'name': called, 'mesh': len(meshes) - 1, 'translation': [round(float(v), 6) for v in mid], 'scale': [3.2767] * 3})
        while len(blob) % 4:
            blob.append(0)
        doc = {'asset': {'version': '2.0', 'generator': 'world-models/kit.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
               'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'materials': [{'name': m} for m in materials],
               'accessors': accessors, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
        text = json.dumps(doc, separators=(',', ':')).encode()
        text += b' ' * (-len(text) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack('<II', len(text), 0x4E4F534A) + text + struct.pack('<II', len(blob), 0x004E4942) + blob)
        print('WROTE', os.path.relpath(path, ROOT), os.path.getsize(path), flush=True)

    def preview(self, outdir, views, size=900):
        """Quick look renders in Workbench: each finish in a flat colour times its bake. views is
        {name: (camera position, target, fov degrees[, part])} in the room's axes. Writes <outdir>/<prop>-<view>.png."""
        os.makedirs(outdir, exist_ok=True)
        scene = bpy.context.scene
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.display.shading.light = 'STUDIO'
        scene.display.shading.color_type = 'VERTEX'
        scene.display.shading.show_backface_culling = True
        scene.render.resolution_x, scene.render.resolution_y = size, round(size * 0.7)
        cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
        scene.collection.objects.link(cam)
        scene.camera = cam
        shown = {}
        for name, pieces in self.parts.items():
            for p in pieces:
                mesh = bpy.data.meshes.new(name)
                lit = p['kind'] not in KINDS
                V = p['V'] if lit else np.array([c[0] for c in p['corners']])
                T = p['T'].tolist() if lit else p['tris']
                mesh.from_pydata([tuple(TO_BLENDER @ Vector(v)) for v in V], [], T)
                layer = mesh.color_attributes.new('shade', 'FLOAT_COLOR', 'POINT')
                for i in range(len(V)):
                    layer.data[i].color = (0.6, 0.25, 1.0, 1.0) if lit else (*[min(1.0, k * p['corners'][i][2] * (1 + 0.6 * p['corners'][i][3])) for k in PREVIEW[KINDS[p['kind']]]], 1.0)
                mesh.color_attributes.active_color = layer
                if not lit:
                    for f in mesh.polygons:
                        f.use_smooth = True
                    mesh.normals_split_custom_set_from_vertices([(TO_BLENDER.to_3x3() @ Vector(c[1])).normalized() for c in p['corners']])
                ob = bpy.data.objects.new(name, mesh)
                scene.collection.objects.link(ob)
                shown.setdefault(name, []).append(ob)
        for name, (at, target, fov, *only) in views.items():
            for part, obs in shown.items():
                for ob in obs:
                    ob.hide_render = bool(only) and part not in only
            pos, aim = TO_BLENDER @ Vector(at), TO_BLENDER @ Vector(target)
            cam.location = pos
            cam.rotation_euler = (aim - pos).to_track_quat('-Z', 'Y').to_euler()
            cam.data.angle = math.radians(fov)
            scene.render.filepath = os.path.join(outdir, f'{self.name}-{name}.png')
            bpy.ops.render.render(write_still=True)
            print('PREVIEW', scene.render.filepath, flush=True)


def run(name, build, views=None, shade=None, budget=12000):
    """The whole of a prop file's main: build(prop) adds the pieces, then the bake, the .glb (to
    public/world/models/<name>.glb unless --out says otherwise) and, with --preview DIR, the views."""
    args = arguments()
    prop = Prop(name, budget)
    build(prop)
    prop.finish(**(shade or {}))
    prop.write(args['out'] or os.path.join(ROOT, 'public', 'world', 'models', name + '.glb'))
    if args['preview']:
        prop.preview(args['preview'], views or {'quarter': ((1.6, 1.4, 2.2), (0, 0.4, 0), 40)})
