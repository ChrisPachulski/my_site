# What a visitor cannot see and would still have to fetch: a vertex a hair off a rounder number, a pebble turned by a thousandth. thrift() rounds what a
# model is made of before export_site.py packs it. gzip then finds the same bytes again and again.
import math
import zlib

import bpy
import numpy as np

import flora
import sculpt
import tkit
from polish.west.kit import WHOLE, thin

DICED = ('stone-tufa', 'stone-plaster', 'stone-earth', 'stone-paving')  # cut in cells to carry shade: they keep them
SHAPES = {}                                                             # id of a shape, its share: (the shape, held so its id stays its own; the rounded one)


def down(x):
    """The power of two at or under x."""
    return 2.0 ** math.floor(math.log2(x))


def foot(V):
    """export_site.py's own: the point a shape is packed about."""
    lo, hi = V.min(axis=0), V.max(axis=0)
    return np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])


def measure(g):
    """(foot, the size export_site.py divides a small shape by)"""
    size = float(np.ptp(g.V, axis=0).max())
    return foot(g.V), size if size < 2.0 and g.tris >= 30 else 1.0


def enough(tris, placed):
    """How many triangles a shape needs where it stands, placed metres across: under half of a richly made small thing's, half of a middling one's."""
    if placed < 0.42:
        return max(90, 0.42 * tris) if tris > 120 else tris
    if placed < 2.0:
        return max(200, 0.50 * tris) if tris > 240 else tris
    return max(400, 0.60 * tris)


def packed(g):
    """About how many bytes a shape takes as export_site.py packs it: a turned leg in even rings can take fewer whole than thinned."""
    if isinstance(g, sculpt.Skin):
        P, N = g.V[g.L], g.N
    else:
        mesh = tkit.mesh_from(g, 'tmp', smooth=38.0)
        mesh.calc_loop_triangles()
        at = np.array([t.loops[:] for t in mesh.loop_triangles]).ravel()
        P = np.array([v.co[:] for v in mesh.vertices])[np.array([k.vertex_index for k in mesh.loops])[at]]
        N = np.array([n.vector[:] for n in mesh.corner_normals])[at]
        bpy.data.meshes.remove(mesh)
    rows = np.concatenate([np.round(P / max(float(np.ptp(P, axis=0).max()) / 512, 1 / 512)), np.round(N * 63)], axis=1).astype(np.int64)
    _, first, back = np.unique(rows, axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first)
    rank = np.empty(len(order), dtype=np.int64)
    rank[order] = np.arange(len(order))
    step = lambda A: (lambda d: np.where(d < 0, -2 * d - 1, 2 * d))(np.diff(A, axis=0, prepend=0)).astype(np.uint16)
    return sum(len(zlib.compress(np.ascontiguousarray(step(A)).view(np.uint8).reshape(len(A), -1).T.tobytes(), 9)) for A in (rows[first[order]], rank[back.ravel()][:, None]))


def lighter(g, few, uses=1):
    """g in few triangles, if that saves bytes, or many triangles."""
    if few >= g.tris or id(g) in WHOLE:
        return g
    h = thin(g, few)
    return h if uses * (g.tris - h.tris) > 2500 or packed(h) < packed(g) else g


def shape(g, placed, uses=1, woven=False, share=1.0):
    """g in as many triangles as show, its vertices on a grid: about 2 mm where it stands, and never finer than a hundred and twenty-eighth of itself.
    share: how much of that it is given, where nobody can come near."""
    if not len(g.V):
        return g
    key = id(g), share
    if key not in SHAPES:
        if isinstance(g, flora.Leafage):
            SHAPES[key] = g, sprays(g, 1 / 64)
            return SHAPES[key][1]
        whole = g
        g = lighter(g, max(0.8 * g.tris if woven else 0, enough(g.tris, placed) if share == 1.0 else max(40, share * enough(g.tris, placed))), uses)      # a basket in half its triangles is a crumpled one
        f, size = measure(g)
        grid = min(1 / 128, max(1 / 512, down(0.0022 / max(placed, 1e-4)))) if size != 1.0 or placed < 0.5 else 1 / 512
        V = f + np.round((g.V - f) / size / grid) * grid * size
        SHAPES[key] = whole, sculpt.Skin(V, g.L.reshape(-1, 3), g.N, g.K, g.ramp, g.finish) if isinstance(g, sculpt.Skin) else tkit.Geo(V, g.L, g.C)
    return SHAPES[key][1]


def laid(g, M, woven=False, crowded=False):
    """A scattered piece, its shape and its 4x4s rounded, as M sets them in the town.
    crowded: it is one of the drum's, which come into a view all at once. Three metres up, out of reach, a row of many or a rich
    one does with half; a window's bars or a scroll in half its triangles is a broken one."""
    f, size = measure(g.proto)
    half = max(float(np.abs(g.proto.V - f).max()) / size, 1e-6)
    turn = np.linalg.inv(M)
    scale = [float(np.linalg.norm((M @ T)[:3, :3], axis=0).max()) for T in g.mats]
    out = tkit.Scattered(g.V, g.L, g.C)
    out.proto = shape(g.proto, float(np.median(scale)) * size, list.__len__(g.mats), woven, 0.5 if crowded and (list.__len__(g.mats) > 40 or g.proto.tris > 300) and min((M @ T @ np.array([*f, 1.0]))[1] for T in g.mats) > 3.0 else 1.0)
    out.mats = type(g.mats)()
    for T, s in zip(g.mats, scale):
        A = M @ T
        at, R, across = (A @ np.array([*f, 1.0]))[:3], A[:3, :3] * size, s * size * half * 2
        fine = max(1 / 1024, down(max(0.002, across / 64 if across < 0.5 else 0.0) / half))
        near = 1 / 64 if at[1] < 0.08 and across < 0.6 else 1 / 256
        R, at = np.round(R / fine) * fine / size, np.round(at / near) * near
        if abs(np.linalg.det(R)) < 0.2 * abs(np.linalg.det(A[:3, :3])):
            R = A[:3, :3]                                         # so thin that rounding would flatten it
        B = np.eye(4)
        B[:3, :3], B[:3, 3] = R, at - R @ f
        out.mats.append(turn @ B)
    return out


def thrift(m, M=np.eye(4), once=True):
    """The model m, as M sets it in the town, rounded. once: no other 4x4 sets it, so its lone pieces can be rounded where they stand."""
    M = np.array(M, dtype=float)
    turn = np.linalg.inv(M)
    for key, geos in m.parts.items():
        new = []
        for g in geos:
            if isinstance(g, tkit.Scattered) and len(g.mats) > 1:
                new.append(laid(g, M, key[1] == 'stone-wicker', m.name == 'drum-dress'))
            elif once and type(g) in (tkit.Geo, tkit.Scattered) and len(g.V):
                if g.tris > 300 and key[1] not in DICED:
                    g = lighter(g, 0.6 * g.tris)
                V = np.round((g.V @ M[:3, :3].T + M[:3, 3]) * 512) / 512
                new.append(tkit.Geo((V - M[:3, 3]) @ turn[:3, :3].T, g.L, g.C))
            elif type(g) is tkit.Geo and key[1] not in DICED:
                new.append(shape(g, float(np.ptp(g.V, axis=0).max()), 4))
            else:
                new.append(g)
        m.parts[key] = new
    return m


def coarse(m):
    """A tree of flora.py's: its leaves on a grid of a centimetre and a half and three quarters of them, its wood in half of its triangles."""
    for geos in m.parts.values():
        for i, g in enumerate(geos):
            if isinstance(g, flora.Leafage):
                geos[i] = sprays(g, 1 / 64, 0.74)
            elif g.tris > 1000:
                geos[i] = thin(g, 0.50 * g.tris)
    return m


def sprays(g, grid, share=1.0):
    """Leaves on cards, rounded: a card's corners, the way it faces, the shade in it. The cards are put in order of where they are, so that each is packed
    as a small step from the last; the site takes them in an order of its own (batch.js leaves())."""
    cards = np.round(g.V.reshape(-1, 4, 3) / grid) * grid
    many = len(cards)
    kept = np.sort(np.random.default_rng(many).permutation(many)[:round(share * many)])
    cell = np.floor((cards[kept, 0] - cards[:, 0].min(axis=0)) / 0.30).astype(np.int64)
    code = sum(((cell >> bit) & 1) @ np.array([1, 2, 4]) << (3 * bit) for bit in range(7))
    kept = kept[np.argsort(code, kind='stable')]
    N = np.round(g.N * 8) / 8
    N = np.where(np.abs(N).sum(axis=1, keepdims=True) > 0, N, g.N).reshape(-1, 6, 3)[kept].reshape(-1, 3)
    K = g.K.copy()
    K[:, :3] = np.clip(np.round(K[:, :3] / 16) * 16, 0, 255)
    L = (np.arange(len(kept))[:, None] * 4 + g.L[:6]).ravel()
    return flora.Leafage(cards[kept].reshape(-1, 3), L, N, K.reshape(-1, 6, 4)[kept].reshape(-1, 4))
