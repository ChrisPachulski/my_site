# Shapes more than one inside is made of: flat pieces with holes, faces between two lines, turned vessels, coins and lamps, heads.
import math

import bmesh
import bpy
import numpy as np

import tkit
from tkit import TAU, ball, geo, lathe, loft, tube, turn


def sheet(outline, holes, to, way):
    """A flat piece with holes in it, one face thick. outline, holes: (u, v) lists; to(u, v) -> [x, y, z]; way: the side it is seen from."""
    bm = bmesh.new()
    for ring in [outline, *holes]:
        vs = [bm.verts.new(to(u, v)) for u, v in ring]
        for a, b in zip(vs, vs[1:] + vs[:1]):
            bm.edges.new((a, b))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:])
    bm.verts.index_update()
    V = np.array([v.co[:] for v in bm.verts])
    T = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) @ np.array(way, dtype=float)
    T[N < 0] = T[N < 0][:, ::-1]
    return tkit.Geo(V, T.ravel().astype(np.int64), np.full(len(T), 3, dtype=np.int64))


def strip(a, b, toward):
    """The faces between two lines of as many points, looking toward a spot (or, for a function, the way it gives for a face's middle)."""
    V = np.array(list(a) + list(b), dtype=float)
    n, F = len(a), []
    for i in range(n - 1):
        q = [i, i + 1, n + i + 1, n + i]
        P = V[q]
        w = np.cross(P[2] - P[0], P[3] - P[1])
        mid = P.mean(axis=0)
        d = np.array(toward(mid)) if callable(toward) else np.array(toward, dtype=float) - mid
        F.append(q if w @ d > 0 else q[::-1])
    return tkit.Geo(V, np.array(F, dtype=np.int64).ravel(), np.full(len(F), 4, dtype=np.int64))


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(math.radians(a0), math.radians(a1), n + 1)]


def ring(r, bar, n=20, seg=6, squash=1.0):
    return loft([[((r + bar * math.cos(a)) * math.cos(t), bar * math.sin(a), (r + bar * math.cos(a)) * math.sin(t) * squash) for a in (TAU * k / seg for k in range(seg))] for t in (TAU * j / n for j in range(n))], loop=True)


def bowl(r, h, seg=26):
    return lathe([(0, 0.004), (r * 0.42, 0), (r * 0.46, 0.008), (r * 0.80, h * 0.42), (r, h * 0.96), (r + 0.004, h), (r - 0.008, h), (r * 0.76, h * 0.46), (r * 0.40, 0.020), (0, 0.016)], seg)


def jug(h, r, neck, lip, seg=24):
    return lathe([(0, 0), (r * 0.52, 0), (r * 0.56, 0.01), (r * 0.60, 0.02), (r * 0.94, h * 0.30), (r, h * 0.44), (r * 0.93, h * 0.58), (r * 0.60, h * 0.74), (neck, h * 0.82), (neck * 0.98, h * 0.90), (lip, h * 0.985), (lip, h), (lip - 0.008, h), (neck - 0.008, h * 0.88), (0, h * 0.80)], seg)


def head(which, tris, k, bare=False):
    """One of the townspeople's own heads (heads.py) as one skin of so many triangles: a human's, its looks a dict, or one of the folk's, its kind a name. bare: no hair."""
    import heads
    made = [g for m, g in heads.beast(which) if m != 'stone-fur-white'] if isinstance(which, str) else [g for _, g in heads.human(skin='a', **which)][:3 if bare else None]
    V, T, base = [], [], 0
    for g in made:
        g = g if isinstance(g, tkit.Geo) else geo(g)
        start = 0
        for c in g.C:
            f = g.L[start:start + c] + base
            T += [(f[0], f[j], f[j + 1]) for j in range(1, c - 1)]
            start += c
        V.append(g.V)
        base += len(g.V)
    P, inv = np.unique(np.round(np.concatenate(V), 4), axis=0, return_inverse=True)
    Q = inv.ravel()[np.array(T)]
    Q = Q[(Q[:, 0] != Q[:, 1]) & (Q[:, 1] != Q[:, 2]) & (Q[:, 0] != Q[:, 2])]
    me = bpy.data.meshes.new('head-%d' % k)
    me.from_pydata(P.tolist(), [], Q.tolist())
    o = bpy.data.objects.new('head-%d' % k, me)
    bpy.context.scene.collection.objects.link(o)
    thin = o.modifiers.new('thin', 'DECIMATE')
    thin.ratio = min(1.0, tris / len(Q))
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    V = np.array([v.co[:] for v in done.vertices])
    F = [list(p.vertices) for p in done.polygons]
    bpy.data.objects.remove(o)
    return tkit.Geo(V, np.array([i for f in F for i in f], dtype=np.int64), np.array([len(f) for f in F], dtype=np.int64))


def coiled(tris=3000, step=0.0062):
    """A small old dragon asleep in its own coil, its chin on it toward +z: 0.62 m across. -> (its hide, its horns, its eyes)"""
    import sculpt as S
    line = []
    for u in np.linspace(0, 1, 40):
        a = 0.5 + TAU * 1.55 * u
        r = 0.292 - 0.075 * u + 0.05 * max(0.0, 0.10 - u) * 10 * 0.4
        line.append((r * math.cos(a), 0.012 + 0.052 * min(1.0, u * 2.4) + 0.075 * max(0.0, u - 0.45), r * math.sin(a)))
    neck = S.curve([line[-1], (-0.055, 0.158, -0.105), (0.030, 0.172, 0.010), (0.050, 0.158, 0.120), (0.052, 0.150, 0.185)], 6)
    path = line + [tuple(p) for p in neck[1:]]
    thick = [0.003, 0.012, 0.022, 0.034, 0.046, 0.058, 0.066, 0.066, 0.058, 0.044, 0.034, 0.030, 0.027]
    radii = S.along(thick, len(path))
    f = S.path(path, radii)
    head_ = S.blend(0.012, S.ell((0.052, 0.154, 0.212), (0.036, 0.026, 0.044)), S.ell((0.053, 0.144, 0.262), (0.022, 0.0155, 0.034)), S.ell((0.053, 0.138, 0.284), (0.019, 0.012, 0.014)))
    head_ = S.blend(0.006, head_, *[S.path([(0.052 + s * 0.020, 0.171, 0.240), (0.052 + s * 0.032, 0.173, 0.206), (0.052 + s * 0.030, 0.168, 0.180)], [0.006, 0.009, 0.005]) for s in (-1, 1)], *[S.ell((0.053 + s * 0.009, 0.153, 0.289), (0.0050, 0.0045, 0.0060)) for s in (-1, 1)])
    head_ = S.carve(head_, S.path([(0.052 - 0.034, 0.137, 0.232), (0.052 - 0.018, 0.134, 0.280), (0.053, 0.133, 0.302), (0.052 + 0.018, 0.134, 0.280), (0.052 + 0.034, 0.137, 0.232)], 0.0022), 0.003)
    f = S.blend(0.016, f, head_)
    wing = S.blend(0.010, S.ell((0.150, 0.122, -0.055), (0.100, 0.014, 0.135), (6, 24, -20)), *[S.path(S.curve([(0.075, 0.158, -0.150), (0.150 + 0.030 * k, 0.140 - 0.012 * k, -0.075 + 0.020 * k), (0.130 + 0.050 * k, 0.108 - 0.022 * k, 0.050 - 0.010 * k)], 4), S.along([0.012, 0.009, 0.003], 9)) for k in range(3)])
    f = S.blend(0.012, f, wing)
    spines = []
    for k in range(6, len(path) - 3, 2):
        p, r = np.array(path[k]), radii[k]
        out = np.array([p[0], 0, p[2]]) / max(1e-6, math.hypot(p[0], p[2])) * 0.35 if k < 40 else np.zeros(3)
        spines.append(S.path([tuple(p + [0, r * 0.8, 0] + out * r), tuple(p + [0, r + 0.016 + 0.10 * r, 0] + out * r * 1.3)], [0.30 * r + 0.002, 0.0012]))
    f = S.blend(0.005, f, *spines)
    face = np.array([0.052, 0.155, 0.235])
    level, S.LEVEL = S.LEVEL, 1.0                                   # at arm's length it has all it asks for
    hide = S.mould(f, step, tris, None, 'skin', lambda P: np.clip(0.18 + 3.6 * (P[:, 1] - 0.02) + 0.25 * np.exp(-((P - face) ** 2).sum(axis=1) * 300), 0, 1), dear=lambda P: np.clip(1.2 - np.linalg.norm(P - face, axis=1) / 0.075, 0, 1) * 0.9)
    S.LEVEL = level
    horns = [tube([(0.052 + s * 0.020, 0.174, 0.196), (0.052 + s * 0.036, 0.196, 0.160), (0.052 + s * 0.050, 0.202, 0.118)], [0.0085, 0.0060, 0.0012], 7) for s in (-1, 1)]
    eyes = [ball(0.0062, (0.052 + s * 0.0305, 0.161, 0.231), 1, (0.7, 0.55, 1.1)) for s in (-1, 1)]
    return hide, horns, eyes


def flame(at=0.062, high=0.078, wide=0.0105):
    """A lamp's flame, its foot at a height."""
    return loft([[(r * math.cos(b), h, r * math.sin(b)) for b in (TAU * i / 5 for i in range(5))] for h, r in ((at, 0.4 * wide), (at + 0.23 * high, wide), (at + high, 0.001))])


def lamp():
    """A bronze lamp with one spout toward +x: its bronze, and where its flame stands."""
    return [lathe([(0.040, 0), (0.030, 0.014), (0.056, 0.034), (0.063, 0.052), (0.040, 0.073), (0.028, 0.067), (0, 0.066)], 24), tube([(0.045, 0.046, 0), (0.090, 0.050, 0), (0.118, 0.060, 0)], [0.024, 0.016, 0.017], 10), geo(turn(ring(0.026, 0.006, 10, 4), 'x', 90)).xf(tkit.shift(-0.080, 0.060, 0))], (0.120, 0.112, 0.0)


def gear(r, teeth, thick=0.05, spokes=6, hub=0.16):
    """A wheel with teeth, about z: a rim, spokes that swell at both ends, a hub. Its pitch circle is r."""
    a = TAU / teeth
    d = min(0.30 * a * r, 0.06)
    out = []
    for k in range(teeth):
        for t, rr in ((-0.27, r - d), (-0.13, r + d * 0.8), (0.13, r + d * 0.8), (0.27, r - d)):
            out.append((rr * math.cos(a * (k + t)), rr * math.sin(a * (k + t))))
    m = len(out)
    inner = [(0.80 * r * math.cos(TAU * i / m), 0.80 * r * math.sin(TAU * i / m)) for i in range(m)]
    rim = loft([[(*inner[i], -thick / 2), (*out[i], -thick / 2), (*out[i], thick / 2), (*inner[i], thick / 2)] for i in range(m)], loop=True)
    arms = [geo(loft([[(x, s * w, z) for s, z in ((-1, -0.32 * thick), (1, -0.32 * thick), (1, 0.32 * thick), (-1, 0.32 * thick))] for x, w in ((hub * r, 0.075 * r), (0.45 * r, 0.036 * r), (0.83 * r, 0.070 * r))])).xf(tkit.rot('z', 360 * k / spokes)) for k in range(spokes)]
    boss = geo(turn(lathe([(0, -0.6 * thick), (hub * r * 1.25, -0.6 * thick), (hub * r * 1.25, 0.6 * thick), (hub * r * 0.8, 0.85 * thick), (0, 0.95 * thick)], 20), 'x', 90))
    return [rim, *arms, boss]
