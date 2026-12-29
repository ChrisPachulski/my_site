# The town's modelling kit: what every world-models/town/*.py is built with. It stands on the room's
# kit (world-models/kit.py: box, block, cylinder, lathe, carve, dice and the axes) and adds what a
# town needs that furniture does not: geometry kept as arrays so a roof of two thousand tiles costs
# a matrix product, lofts, mouldings, arches, columns, and a Model with three layers.
#
# Axes are the room's: metres at true size, +y up, front toward +z (south), the Workshop's centre at
# the origin. A model is built in its own frame (its front toward +z, standing on y = 0, centred on
# x = 0) and placed in the town by layout.py.
#
# Layers. Rule one of the storyboard is "one plan, the register dresses it", so every model has
#   shell   what never changes: masonry, ground floors, paving, the fountain
#   day     Office hours' dressing: tiled Roman storeys, awnings, laundry
#   night   After hours' dressing: jettied timber storeys, slate, lanterns
# and exports one .glb per layer that has anything in it.
#
# Materials keep the room's rule (kit.py): stone-<key> is a matte surface the register paints,
# lit-<key> is a self-lit one. The town's keys and both registers' colours are in palette.py.
#
# Detail. Every generator takes the level from tkit.LOD:
#   'board'  what the storyboard renders: every tile, flute and voussoir modelled
#   'web'    what ships: the same silhouettes at about a sixth of the triangles
import math
import os
import random
import sys

import bpy                                                   # before bmesh: as a module, bpy brings it
import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit                                                   # noqa: E402
from kit import TAU, cylinder, lathe, move, turn, mirror, copy, join, carve, dice, bounds  # noqa: E402,F401

LOD = os.environ.get('TOWN_LOD', 'board')
LAYERS = ('shell', 'day', 'night')
RAD = math.pi / 180


def web():
    return LOD == 'web'


def rng(seed):
    return random.Random(str(seed))


def h(seed, mod=97):
    """A small number from any seed, the same in every run (Python's own hash of a string is not)."""
    import zlib
    return zlib.crc32(str(seed).encode()) % mod


# ---------------------------------------------------------------------------------------------
# Geo: geometry as arrays. V is (n, 3) float64, L the faces' vertex indices end to end, C how many
# each face has. Everything a Model holds is a Geo; a bmesh becomes one with geo().

class Geo:
    __slots__ = ('V', 'L', 'C')

    def __init__(self, V, L, C):
        self.V, self.L, self.C = V, L, C

    def xf(self, M):
        """This geometry through a 4x4 (numpy or mathutils); a mirroring one turns the faces over."""
        M = np.array(M, dtype=np.float64)
        V = self.V @ M[:3, :3].T + M[:3, 3]
        if np.linalg.det(M[:3, :3]) < 0:
            return Geo(V, *_flip(self.L, self.C))
        return Geo(V, self.L, self.C)

    def at(self, x=0.0, y=0.0, z=0.0, yaw=0.0, scale=1.0):
        """Scaled, turned yaw degrees round +y (from +z toward +x) and moved."""
        return self.xf(place(x, y, z, yaw, scale))

    def mirrored(self, axis='x'):
        S = np.eye(4)
        i = 'xyz'.index(axis)
        S[i, i] = -1
        return self.xf(S)

    @property
    def tris(self):
        return int((self.C - 2).sum())


def _flip(L, C):
    out = L.copy()
    start = 0
    for c in C:
        out[start:start + c] = L[start:start + c][::-1]
        start += c
    return out, C


def place(x=0.0, y=0.0, z=0.0, yaw=0.0, scale=1.0):
    a = yaw * RAD
    c, s = math.cos(a), math.sin(a)
    sc = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    M = np.array([[c, 0, s, x], [0, 1, 0, y], [-s, 0, c, z], [0, 0, 0, 1]], dtype=np.float64)
    M[:3, 0] *= sc[0]
    M[:3, 1] *= sc[1]
    M[:3, 2] *= sc[2]
    return M


def rot(axis, degrees):
    return np.array(Matrix.Rotation(degrees * RAD, 4, axis.upper()))


def shift(x=0.0, y=0.0, z=0.0):
    M = np.eye(4)
    M[:3, 3] = (x, y, z)
    return M


OPEN = 1                                                            # a face's material_index: one side of an open sheet, already turned the way it looks


def geo(bm, free=True):
    """A bmesh as a Geo, its faces made to look outward. The bmesh is freed."""
    if isinstance(bm, Geo):
        return bm
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index != OPEN])
    bm.verts.index_update()
    V = np.array([v.co[:] for v in bm.verts], dtype=np.float64).reshape(-1, 3)
    L, C = [], []
    for f in bm.faces:
        C.append(len(f.verts))
        L.extend(v.index for v in f.verts)
    if free:
        bm.free()
    return Geo(V, np.array(L, dtype=np.int64), np.array(C, dtype=np.int64))


def merge(geos):
    geos = [g for g in geos if g is not None and len(g.C)]
    if not geos:
        return Geo(np.zeros((0, 3)), np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64))
    offs = np.cumsum([0] + [len(g.V) for g in geos[:-1]])
    return Geo(np.concatenate([g.V for g in geos]), np.concatenate([g.L + o for g, o in zip(geos, offs)]),
               np.concatenate([g.C for g in geos]))


class Scattered(Geo):
    """What scatter() gives: the baked geometry, and beside it the one piece and the matrices it was
    laid through. Boards use the first; the instanced export uses the second, so a roof of two
    thousand tiles ships as one tile and two thousand matrices."""
    __slots__ = ('proto', 'mats')

    def xf(self, M):
        g = Geo.xf(self, M)
        M = np.array(M, dtype=np.float64)
        out = Scattered(g.V, g.L, g.C)
        out.proto, out.mats = self.proto, [M @ m for m in self.mats]
        return out


def scatter(proto, mats):
    """One Geo set down through each 4x4 in mats: how tiles, slates, stones and leaves are laid."""
    mats = [np.array(M, dtype=np.float64) for M in mats]
    g = merge([proto.xf(M) for M in mats])
    out = Scattered(g.V, g.L, g.C)
    out.proto, out.mats = proto, mats
    return out


def to_bm(g):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in g.V]
    i = 0
    for c in g.C:
        try:
            bm.faces.new([vs[k] for k in g.L[i:i + c]])
        except ValueError:
            pass
        i += c
    return bm


# ---------------------------------------------------------------------------------------------
# Shapes the room's kit does not have. Each gives a bmesh in the room's axes.

def tidy(bm):
    """The same bmesh with no holes in it, its corners and faces in the order they had. Blender's bevel gives back the elements it did away with in the order they
    lay in memory, which is another one each build, and what is added next (join, dice) is put in those holes: the shape was the same and its corners were not."""
    mesh = bpy.data.meshes.new('tidy')
    bm.to_mesh(mesh)
    bm.clear()
    bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    return bm


def thicken(bm, thick):
    """A sheet made thick, its faces in one order. bmesh.ops.solidify (Blender 5.3.1) gives the same points in the same order every time, but its faces in another
    order, and its edges the other way about, in 185 to 196 of 200 calls: it goes through them by where they lie in memory. No point is moved or rounded here:
    the faces are laid again by the numbers of their corners. No two faces have the same corners, so there is no tie to break, and two corners at one spot are
    told apart by their numbers, not by where they are. The faces' ways are worked out first: a face made by hand has none, and solidify then lays the back on the front."""
    bm.normal_update()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    bm.verts.index_update()
    points = [v.co[:] for v in bm.verts]
    faces = sorted((tuple(v.index for v in f.verts), f.material_index, f.smooth) for f in bm.faces)
    bm.clear()
    verts = [bm.verts.new(p) for p in points]
    for corners, material, smooth in faces:
        f = bm.faces.new([verts[i] for i in corners])
        f.material_index, f.smooth = material, smooth
    return bm


def bev(bm, offset, segments=1):
    if offset > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=offset, segments=segments, affect='EDGES', profile=0.5)
        tidy(bm)
    return bm


def box(w, h, d, at=(0, 0, 0), bevel=0.004):
    """kit.py's, tidy."""
    bm = kit.box(w, h, d, at, bevel)
    return tidy(bm) if bevel > 0 else bm


def block(x0, x1, y0, y1, z0, z1, bevel=0.004):
    """kit.py's, tidy."""
    bm = kit.block(x0, x1, y0, y1, z0, z1, bevel)
    return tidy(bm) if bevel > 0 else bm


def prism(poly, a0, a1, axis='y', bevel=0.0):
    """A polygon pushed along an axis from a0 to a1. poly is [(u, v)]: along 'y' they are (x, z),
    along 'z' (x, y), along 'x' (z, y). Concave is fine."""
    bm = bmesh.new()

    def pt(u, v, a):
        return {'y': (u, a, v), 'z': (u, v, a), 'x': (a, v, u)}[axis]
    lo = [bm.verts.new(pt(u, v, a0)) for u, v in poly]
    hi = [bm.verts.new(pt(u, v, a1)) for u, v in poly]
    n = len(poly)
    bm.faces.new(lo)
    bm.faces.new(hi[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bev(bm, bevel)


def loft(rings, loop=False, caps=True, ring_closed=True):
    """Skin over rings of points (each the same count). loop joins the last ring to the first (a
    moulding round a building); caps close the ends otherwise."""
    bm = bmesh.new()
    rs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    pairs = list(zip(rs, rs[1:])) + ([(rs[-1], rs[0])] if loop else [])
    for a, b in pairs:
        for i in range(n if ring_closed else n - 1):
            j = (i + 1) % n
            try:
                bm.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError:
                pass
    if caps and not loop and ring_closed:
        bm.faces.new(rs[0])
        bm.faces.new(rs[-1][::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tube(path, radius, segments=8, caps=True):
    """A round bar along a path of points; radius is one number or one per point."""
    pts = [Vector(p) for p in path]
    rad = radius if isinstance(radius, (list, tuple)) else [radius] * len(pts)
    rings = []
    up = Vector((0, 1, 0))
    prev_n = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = prev_n - d * prev_n.dot(d) if prev_n is not None else d.cross(up)
        if n.length < 1e-6:
            n = d.cross(Vector((1, 0, 0)))
        n.normalize()
        b = d.cross(n)
        prev_n = n
        rings.append([p + (n * math.cos(TAU * k / segments) + b * math.sin(TAU * k / segments)) * rad[i] for k in range(segments)])
    return loft(rings, caps=caps)


def ball(r, at=(0, 0, 0), sub=2, squash=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=squash, verts=bm.verts)
    return move(bm, *at)


def cone(r, h, at=(0, 0, 0), segments=12, r2=0.0):
    prof = [(0, 0), (r, 0), (r2, h)] + ([(0, h)] if r2 > 0 else [])
    if r2 == 0:
        prof = [(0, 0), (r, 0), (0, h)]
    return move(lathe(prof, segments), *at)


def ring_moulding(profile, x0, x1, z0, z1):
    """A moulding run all round a rectangle in plan, mitred at the corners. profile is a closed
    polygon of (out, y): out is how far it stands off the rectangle's face."""
    corners = ((x0, z0, -1, -1), (x1, z0, 1, -1), (x1, z1, 1, 1), (x0, z1, -1, 1))
    rings = [[(x + sx * o, y, z + sz * o) for o, y in profile] for x, z, sx, sz in corners]
    return loft(rings, loop=True)


def run_moulding(profile, p0, p1, side=1.0):
    """A straight moulding from p0 to p1 in plan ((x, z) each), standing off to the left of the run
    (side 1) or the right (-1), its ends cut square."""
    (ax, az), (bx, bz) = p0, p1
    d = Vector((bx - ax, 0, bz - az)).normalized()
    out = Vector((d.z, 0, -d.x)) * side
    rings = [[(x + out.x * o, y, z + out.z * o) for o, y in profile] for x, z in (p0, p1)]
    return loft(rings)


def arch_outline(w, spring, n=14, rise=None, pointed=False):
    """The outline (x, y) of an opening w wide whose arch springs at height spring: up the left jamb,
    over the arch, down the right. rise is the arch's height (half the width for a round one)."""
    r = w / 2
    rise = r if rise is None else rise
    pts = [(-r, 0.0)]
    for i in range(n + 1):
        a = math.pi - math.pi * i / n
        pts.append((r * math.cos(a), spring + rise * math.sin(a)))
    pts.append((r, 0.0))
    return pts


def arch_cutter(w, spring, z0, z1, n=14, rise=None, at_x=0.0, y0=-0.05):
    pts = arch_outline(w, spring, n, rise)
    pts[0] = (pts[0][0], y0)
    pts[-1] = (pts[-1][0], y0)
    return move(prism(pts, z0, z1, 'z'), at_x, 0, 0)


def voussoirs(w, spring, depth, thick=0.32, n=11, z=0.0, proud=0.03, key=1.35, rise=None, gap=0.012, bevel=0.012):
    """The cut stones of a round arch, each its own block, the keystone taller and prouder. Front
    face at z + proud, running back depth. Gives a list of bmeshes."""
    r = w / 2
    rise = r if rise is None else rise
    out = []
    for i in range(n):
        a0 = math.pi - math.pi * i / n - gap / r
        a1 = math.pi - math.pi * (i + 1) / n + gap / r
        is_key = i == n // 2
        t = thick * (key if is_key else 1.0)
        pr = proud * (2.0 if is_key else 1.0)

        def p(a, rad_out):
            return ((r + rad_out) * math.cos(a) * 1.0, spring + (rise + rad_out) * math.sin(a))
        poly = [p(a0, 0), p(a1, 0), p(a1, t), p(a0, t)]
        out.append(bev(prism(poly, z + pr - depth, z + pr, 'z'), bevel))
    return out


def acanthus(w, h, out, r):
    """One leaf of a Corinthian capital, growing up from its foot and curling over toward +z: a creased sheet, its
    midrib proud and the folds either side sunk, wide at two thirds and narrow where it turns over."""
    bm = bmesh.new()
    rows = []
    for y, z, k in ((0.0, 0.10, 0.80), (0.22, 0.13, 1.06), (0.36, 0.15, 0.74), (0.58, 0.24, 1.12), (0.72, 0.34, 0.70), (0.88, 0.60, 0.92), (0.99, 0.94, 0.52), (0.82, 1.14, 0.2)):      # its edge cut into lobes
        rows.append([bm.verts.new((w * k * x, h * y, out * z + r * f * (1.0 if y else 0.4))) for x, f in ((-1.0, 0.0), (-0.42, -0.06), (0.0, 0.09), (0.42, -0.06), (1.0, 0.0))])
    for lo, hi in zip(rows, rows[1:]):
        for i in range(4):
            bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i])).material_index = OPEN
    return bm


def column(h, r, flutes=20, order='tuscan', seg=None, entasis=0.14):
    """A column h high whose shaft is r at the foot: base, shaft (fluted when flutes > 0, swelling a
    little and narrowing to the neck) and capital. order: 'tuscan' (echinus and abacus),
    'corinth' (a bell with two rows of leaves under a hollow-sided abacus). Gives {part: bmesh}:
    'shaft', 'base', 'capital'."""
    if web():
        flutes = 0 if flutes < 16 else flutes // 2
    base_h = r * 0.9
    cap_h = r * (2.3 if order == 'corinth' else 1.0)
    y0, y1 = base_h, h - cap_h
    n = seg or (flutes * 4 if flutes else (12 if web() else 20))
    rings = []
    steps = 4 if web() else 5
    for k in range(steps + 1):
        t = k / steps
        y = y0 + (y1 - y0) * t
        rr = r * (1.0 - entasis * t ** 1.8 + 0.012 * math.sin(math.pi * min(1.0, t * 3)))
        ring = []
        for j in range(n):
            a = TAU * j / n
            f = 1.0
            if flutes:
                u = (j % 4) / 4.0                                   # four points a flute: arris, in, deep, in
                f = 1.0 - 0.075 * (0.0, 0.75, 1.0, 0.75)[j % 4] * (1.0 if 0 < k < steps else 0.0)
                del u
            ring.append((rr * f * math.sin(a), y, rr * f * math.cos(a)))
        rings.append(ring)
    shaft = loft(rings)
    s = 24 if not web() else 12
    # Attic base: plinth, torus, scotia, torus.
    base = join(box(r * 2.9, r * 0.3, r * 2.9, (0, r * 0.15, 0), bevel=0.01),
                lathe([(0, r * 0.3), (r * 1.34, r * 0.3), (r * 1.42, r * 0.4), (r * 1.34, r * 0.52), (r * 1.2, r * 0.56),
                       (r * 1.14, r * 0.66), (r * 1.22, r * 0.72), (r * 1.26, r * 0.8), (r * 1.18, r * 0.88), (r * 1.02, r * 0.92), (0, r * 0.92)], s))
    rn = r * (1.0 - entasis)
    yc = h - cap_h
    if order == 'corinth':
        parts = [lathe([(0, yc - 0.02), (rn * 1.0, yc - 0.02), (rn * 1.12, yc + r * 0.06), (rn * 1.0, yc + r * 0.14), (rn * 0.98, yc + r * 0.5),
                        (rn * 1.08, yc + r * 1.3), (rn * 1.42, yc + r * 1.95), (0, yc + r * 1.95)], s)]
        for row, (ny, lh, count) in enumerate(((yc + r * 0.12, r * 0.82, 8), (yc + r * 0.62, r * 1.02, 8))):
            if web():
                continue
            for k in range(count):
                a = TAU * (k + 0.5 * row) / count
                leaf = acanthus(r * 0.33, lh, r * (0.30 + 0.16 * row), r)
                move(leaf, 0, ny, rn * (1.0 + 0.14 * row))
                turn(leaf, 'y', math.degrees(a))
                parts.append(leaf)
        for k in range(4):                                          # the volutes at the corners
            if web():
                break
            v = lathe([(0, -r * 0.17), (r * 0.09, -r * 0.17), (r * 0.13, -r * 0.06), (r * 0.23, -r * 0.06), (r * 0.31, -r * 0.13), (r * 0.31, r * 0.13), (r * 0.23, r * 0.06), (r * 0.13, r * 0.06), (r * 0.09, r * 0.17), (0, r * 0.17)], 9)
            turn(v, 'z', 90)
            turn(v, 'y', 45)
            move(v, rn * 1.2, yc + r * 1.68, rn * 1.2)
            turn(v, 'y', 90 * k)
            parts.append(v)
        ab = r * 1.62
        poly = []
        for k in range(4):                                          # the abacus: hollow sides, cut corners
            a = TAU * k / 4 + TAU / 8
            cx, cz = math.sin(a), math.cos(a)
            px, pz = math.sin(a + TAU / 4), math.cos(a + TAU / 4)
            poly += [(ab * 1.24 * cx - 0.13 * r * px, ab * 1.24 * cz - 0.13 * r * pz), (ab * 1.24 * cx + 0.13 * r * px, ab * 1.24 * cz + 0.13 * r * pz)]
            mx, mz = math.sin(a + TAU / 8), math.cos(a + TAU / 8)
            poly.append((ab * 0.82 * mx, ab * 0.82 * mz))
        parts.append(prism(poly, yc + r * 1.95, h, 'y', 0.008))
        capital = join(*parts)
    else:
        capital = join(lathe([(0, yc - 0.01), (rn, yc - 0.01), (rn * 1.08, yc + r * 0.05), (rn * 1.0, yc + r * 0.1), (rn * 1.0, yc + r * 0.3),
                              (rn * 1.1, yc + r * 0.36), (rn * 1.34, yc + r * 0.66), (0, yc + r * 0.66)], s),
                       box(r * 2.9, cap_h - r * 0.66, r * 2.9, (0, h - (cap_h - r * 0.66) / 2, 0), bevel=0.012))
    return {'shaft': shaft, 'base': base, 'capital': capital}


def steps(w, depth, rise, count, at=(0, 0, 0), nose=0.02):
    """count steps climbing toward -z, the lowest one's front edge at z = 0; each a slab with a nosing."""
    parts = []
    for i in range(count):
        parts.append(block(-w / 2, w / 2, -0.02, rise * (i + 1), -depth * (i + 1) - 0.0, -depth * i + nose, bevel=0.012))
    return move(join(*parts), *at)


def planks(x0, x1, y0, y1, z, thick=0.05, count=5, gap=0.012, bevel=0.008, vertical=True):
    """A boarded face (a door leaf, a shutter): boards side by side, each its own piece."""
    parts = []
    for i in range(count):
        if vertical:
            a = x0 + (x1 - x0) * i / count + gap / 2
            b = x0 + (x1 - x0) * (i + 1) / count - gap / 2
            parts.append(block(a, b, y0, y1, z - thick / 2, z + thick / 2, bevel=bevel))
        else:
            a = y0 + (y1 - y0) * i / count + gap / 2
            b = y0 + (y1 - y0) * (i + 1) / count - gap / 2
            parts.append(block(x0, x1, a, b, z - thick / 2, z + thick / 2, bevel=bevel))
    return join(*parts)


def slab_grid(x0, x1, z0, z1, y, nx, nz, thick=0.12, joint=0.018, bevel=0.012, jitter=0.0, seed=0, stagger=False):
    """Paving: nx by nz slabs, each its own stone with a chamfer and an open joint; jitter drops
    each by a few millimetres so the floor is not one plane."""
    r = rng(seed)
    proto = geo(block(-0.5, 0.5, -thick, 0.0, -0.5, 0.5, bevel=0))
    mats = []
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    for k in range(nz):
        zc = z0 + dz * (k + 0.5)
        if stagger and k % 2:                                     # a half slab at each end of every other course
            cells = [(x0, x0 + dx / 2)] + [(x0 + dx * (i + 0.5), x0 + dx * (i + 1.5)) for i in range(nx - 1)] + [(x1 - dx / 2, x1)]
        else:
            cells = [(x0 + dx * i, x0 + dx * (i + 1)) for i in range(nx)]
        for a, b in cells:
            mats.append(place((a + b) / 2, y - r.random() * jitter, zc, 0, (b - a - joint, 1, dz - joint)))
    return scatter(proto, mats)


# ---------------------------------------------------------------------------------------------
# The Model: layers of materials of geometry.

class Model:
    def __init__(self, name):
        self.name = name
        self.parts = {}                                             # (layer, material) -> [Geo]
        self.lights = []                                            # (layer, (x, y, z), key, watts, radius): the lamps it carries
        self.anchors = {}                                           # name -> (x, y, z, yaw): where figures and props stand

    def add(self, material, shape, layer='shell'):
        if shape is None:
            return self
        if isinstance(shape, (list, tuple)):
            for s in shape:
                self.add(material, s, layer)
            return self
        g = geo(shape)
        if len(g.C):
            self.parts.setdefault((layer, material), []).append(g)
        return self

    def light(self, at, key='lamp', watts=40.0, radius=0.08, layer='night'):
        self.lights.append((layer, tuple(at), key, watts, radius))

    def anchor(self, name, x, y, z, yaw=0.0):
        self.anchors[name] = (x, y, z, yaw)

    def take(self, other, M=None, layer=None):
        """Another model's parts set into this one through M (a prop built once and used here)."""
        for (lay, mat), geos in other.parts.items():
            for g in geos:                                          # one by one: a scattered piece stays scattered
                self.parts.setdefault((layer or lay, mat), []).append(g.xf(M) if M is not None else g)
        for lay, at, key, watts, radius in other.lights:
            p = np.array([*at, 1.0])
            if M is not None:
                p = np.array(M) @ p
            self.lights.append((layer or lay, tuple(p[:3]), key, watts, radius))
        return self

    def merged(self):
        return {k: merge(v) for k, v in self.parts.items()}

    def tris(self):
        out = {lay: 0 for lay in LAYERS}
        for (lay, _), geos in self.parts.items():
            out[lay] += sum(g.tris for g in geos)
        return out

    def materials(self):
        return sorted({m for _, m in self.parts})


def mesh_from(g, name, smooth=32.0):
    """A Blender mesh from a Geo, turned to Blender's axes, shaded smooth under the angle."""
    mesh = bpy.data.meshes.new(name)
    V = g.V @ np.array(kit.TO_BLENDER.to_3x3()).T
    mesh.vertices.add(len(V))
    mesh.vertices.foreach_set('co', V.astype(np.float32).ravel())
    mesh.loops.add(len(g.L))
    mesh.loops.foreach_set('vertex_index', g.L.astype(np.int32))
    mesh.polygons.add(len(g.C))
    starts = np.concatenate([[0], np.cumsum(g.C)[:-1]]).astype(np.int32)
    mesh.polygons.foreach_set('loop_start', starts)
    mesh.polygons.foreach_set('loop_total', g.C.astype(np.int32))
    mesh.polygons.foreach_set('use_smooth', np.ones(len(g.C), dtype=bool))
    mesh.update(calc_edges=True)
    mesh.validate(verbose=False)
    if smooth:
        mesh.set_sharp_from_angle(angle=smooth * RAD)
    return mesh
