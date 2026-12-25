# What a visitor cannot see and would still have to fetch: a vertex a hair off a rounder number, a pebble turned by a thousandth. thrift() rounds what a
# model is made of before export_site.py packs it. gzip then finds the same bytes again and again.
import math

import numpy as np

import flora
import sculpt
import tkit
from polish.west.kit import thin

DICED = ('stone-tufa', 'stone-plaster', 'stone-earth', 'stone-paving')  # cut in cells to carry shade: they keep them
SHAPES = {}                                                             # id of a shape: (the shape, held so its id stays its own; the rounded one)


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


def shape(g, placed):
    """g in as many triangles as show, its vertices on a grid: about 2 mm where it stands, and never finer than a hundred and twenty-eighth of itself."""
    if not len(g.V):
        return g
    if id(g) not in SHAPES:
        if isinstance(g, flora.Leafage):
            SHAPES[id(g)] = g, sprays(g, 1 / 64)
            return SHAPES[id(g)][1]
        whole, few = g, enough(g.tris, placed)
        if few < g.tris:
            g = thin(g, few)
        f, size = measure(g)
        grid = min(1 / 128, max(1 / 512, down(0.0022 / max(placed, 1e-4)))) if size != 1.0 or placed < 0.5 else 1 / 512
        V = f + np.round((g.V - f) / size / grid) * grid * size
        SHAPES[id(whole)] = whole, sculpt.Skin(V, g.L.reshape(-1, 3), g.N, g.K, g.ramp, g.finish) if isinstance(g, sculpt.Skin) else tkit.Geo(V, g.L, g.C)
        g = whole
    return SHAPES[id(g)][1]


def laid(g, M):
    """A scattered piece, its shape and its 4x4s rounded, as M sets them in the town."""
    f, size = measure(g.proto)
    half = max(float(np.abs(g.proto.V - f).max()) / size, 1e-6)
    turn = np.linalg.inv(M)
    scale = [float(np.linalg.norm((M @ T)[:3, :3], axis=0).max()) for T in g.mats]
    out = tkit.Scattered(g.V, g.L, g.C)
    out.proto = shape(g.proto, float(np.median(scale)) * size)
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
                new.append(laid(g, M))
            elif once and type(g) in (tkit.Geo, tkit.Scattered) and len(g.V):
                if g.tris > 300 and key[1] not in DICED:
                    g = thin(g, 0.6 * g.tris)
                V = np.round((g.V @ M[:3, :3].T + M[:3, 3]) * 512) / 512
                new.append(tkit.Geo((V - M[:3, 3]) @ turn[:3, :3].T, g.L, g.C))
            else:
                new.append(g)
        m.parts[key] = new
    return m


def coarse(m):
    """A tree of flora.py's: its leaves on a grid of a centimetre and a half, its wood on one of four millimetres and in two thirds of its triangles."""
    for geos in m.parts.values():
        for i, g in enumerate(geos):
            if isinstance(g, flora.Leafage):
                geos[i] = sprays(g, 1 / 64)
            elif g.tris > 1000:
                geos[i] = thin(g, 0.66 * g.tris)
    return m


def sprays(g, grid):
    """Leaves on cards, rounded: a card's corners, the way it faces, the shade in it."""
    N = np.round(g.N * 8) / 8
    K = g.K.copy()
    K[:, :3] = np.clip(np.round(K[:, :3] / 16) * 16, 0, 255)
    return flora.Leafage(np.round(g.V / grid) * grid, g.L, np.where(np.abs(N).sum(axis=1, keepdims=True) > 0, N, g.N), K)
