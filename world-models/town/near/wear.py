# What he has on and what of him is seen, as light shapes: the two cloths thinned out of the ones that fell (tunic.py, mantle.py), a belt, sandals, his roll, and his own skin where
# it shows. finish.py paints them and writes the file.
#   shapes(BODY, TUNIC, MANTLE) -> {name: Piece}, what else finish.py wants
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TAU = 2 * math.pi
THICK = 0.0036                                               # the cloth's edge


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def smooth(x, a=0.0, b=1.0):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tris(F):
    F = np.asarray(F)
    return F if F.shape[1] == 3 else np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])


def normals(V, T):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, T[:, k], f)
    return unit(N)


class Piece:
    """Corners V, triangles T, normals N, a place on its sheet for each corner (uv, metres on the cloths'), its bones' weights W, what it is of (kind)."""
    def __init__(self, V, T, uv, N=None, W=None, kind=0, open_=None):
        self.V, self.T, self.uv = np.asarray(V, float), np.asarray(T, int), np.asarray(uv, float)
        self.N = normals(self.V, self.T) if N is None else np.asarray(N, float)
        self.W, self.kind = W, np.broadcast_to(np.asarray(kind), (len(self.V),)).copy()
        self.open = np.ones(len(self.V)) if open_ is None else open_


def joined(ps):
    off = np.cumsum([0] + [len(p.V) for p in ps[:-1]])
    out = Piece(np.concatenate([p.V for p in ps]), np.concatenate([p.T + o for p, o in zip(ps, off)]), np.concatenate([p.uv for p in ps]), np.concatenate([p.N for p in ps]), np.concatenate([p.W for p in ps]) if ps[0].W is not None else None)
    out.kind, out.open = np.concatenate([p.kind for p in ps]), np.concatenate([p.open for p in ps])
    return out


def eased(X, links, times=3, k=0.35, keep=None):
    """The small shiver a falling cloth is stopped in, taken out."""
    X = X.copy()
    n = np.bincount(links.ravel(), minlength=len(X))[:, None]
    for _ in range(times):
        s = np.zeros_like(X)
        np.add.at(s, links[:, 0], X[links[:, 1]])
        np.add.at(s, links[:, 1], X[links[:, 0]])
        X += k * (s / n - X)
    return X


def edges(Q):
    E = np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), axis=1)
    return np.unique(E, axis=0)


def tree(*ones):
    V, F, n = [], [], 0
    for v, f in ones:
        V += [Vector(p) for p in v]
        F += [tuple(int(i) + n for i in t) for t in f]
        n = len(V)
    return BVHTree.FromPolygons(V, F)


def sky(bvh, P, N, rays=72, far=0.55, off=0.004):
    """How much of what is round a spot is open, 0 to 1, the rays thicker about its normal."""
    k = np.arange(rays) + 0.5
    r, a = np.sqrt(k / rays), k * math.pi * (3 - 5 ** 0.5)
    D = np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1)
    T = unit(np.cross(N, np.where(np.abs(N[:, 1:2]) < 0.9, [[0, 1.0, 0]], [[1.0, 0, 0]])))
    B = np.cross(N, T)
    out = np.zeros(len(P))
    for i in range(len(P)):
        o = Vector(P[i] + N[i] * off)
        way = D @ np.stack([T[i], B[i], N[i]])
        s = 0.0
        for d in way:
            hit = bvh.ray_cast(o, Vector(d), far)[3]
            s += 1.0 if hit is None else (hit / far) ** 1.5 * 0.6
        out[i] = s / rays
    return out


def thin(V, F, uv, many, dear=None):
    """A sheet in about that many triangles, its places on the cloth going with it. uv: a corner of a face each. dear: corners that are to keep more of them; few, or none are left for the rest."""
    me = bpy.data.meshes.new('thin')
    me.from_pydata([tuple(p) for p in V], [], [tuple(int(i) for i in f) for f in F])
    layer = me.uv_layers.new(name='uv')
    layer.data.foreach_set('uv', np.asarray(uv, float).reshape(-1, 2).ravel())
    ob = bpy.data.objects.new('thin', me)
    bpy.context.scene.collection.objects.link(ob)
    t = ob.modifiers.new('t', 'TRIANGULATE')
    t.quad_method = 'SHORTEST_DIAGONAL'
    m = ob.modifiers.new('d', 'DECIMATE')
    m.ratio, m.use_collapse_triangulate = min(1.0, many / sum(len(f) - 2 for f in F)), True
    if dear is not None:
        g = ob.vertex_groups.new(name='dear')
        g.add([int(i) for i in np.flatnonzero(~dear)], 1.0, 'REPLACE')
        g.add([int(i) for i in np.flatnonzero(dear)], 0.0, 'REPLACE')
        m.vertex_group, m.vertex_group_factor = 'dear', 6.0
    out = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    P = np.zeros(len(out.vertices) * 3)
    out.vertices.foreach_get('co', P)
    I = np.zeros(len(out.loops), int)                         # noqa: E741
    out.loops.foreach_get('vertex_index', I)
    U = np.zeros(len(out.loops) * 2)
    out.uv_layers[0].data.foreach_get('uv', U)
    P, T, U = P.reshape(-1, 3), I.reshape(-1, 3), U.reshape(-1, 2)
    ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(ob)
    N = normals(P, T)
    key = np.concatenate([I[:, None], np.round(U * 4000).astype(int)], axis=1)      # a corner on a seam is one for each side of it
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return P[I[first]], back.reshape(-1, 3), U[first], N[I[first]]


def rounded(V, F, uv, FT):
    """A body's squares each made four, its form drawn smooth through them: corners, squares, and each square's places on the sheet."""
    me = bpy.data.meshes.new('round')
    me.from_pydata([tuple(p) for p in V], [], [tuple(int(i) for i in f) for f in F])
    layer = me.uv_layers.new(name='uv')
    layer.data.foreach_set('uv', uv[FT].reshape(-1, 2).ravel())
    ob = bpy.data.objects.new('round', me)
    bpy.context.scene.collection.objects.link(ob)
    s = ob.modifiers.new('s', 'SUBSURF')
    s.levels, s.uv_smooth, s.boundary_smooth = 1, 'PRESERVE_BOUNDARIES', 'PRESERVE_CORNERS'
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    out = e.to_mesh()
    P, I, U = np.zeros(len(out.vertices) * 3), np.zeros(len(out.loops), int), np.zeros(len(out.loops) * 2)      # noqa: E741
    out.vertices.foreach_get('co', P)
    out.loops.foreach_get('vertex_index', I)
    out.uv_layers[0].data.foreach_get('uv', U)
    P, Q, U = P.reshape(-1, 3), I.reshape(-1, 4), U.reshape(-1, 4, 2)
    e.to_mesh_clear()
    bpy.data.objects.remove(ob)
    return P, Q, U


def rimmed(p, on, kind, spot=None):
    """The thickness of a cloth along its hems: on(uv) says which corners lie on one. spot: which corners are one place, where two parts of the sheet are sewn together, so that the hem goes on over the seam."""
    E = np.concatenate([p.T[:, [0, 1]], p.T[:, [1, 2]], p.T[:, [2, 0]]])
    k = np.sort(E, axis=1)
    _, i, n = np.unique(k, axis=0, return_index=True, return_counts=True)
    E = E[i[n == 1]]
    h = on(p.uv)
    E = E[h[E[:, 0]] & h[E[:, 1]]]
    third = {}
    for t in p.T:
        for a in range(3):
            third[(t[a], t[(a + 1) % 3])] = t[(a + 2) % 3]
    c = np.array([third[tuple(e)] for e in E])
    A, B, C = p.V[E[:, 0]], p.V[E[:, 1]], p.V[c]
    way = unit(B - A)
    out = unit((A + B) / 2 - C - way * (((A + B) / 2 - C) * way).sum(1, keepdims=True))
    # one way out for each corner, or the rim would be a chain of facets
    O = np.zeros_like(p.V)
    np.add.at(O, E[:, 0], out)
    np.add.at(O, E[:, 1], out)
    if spot is not None:
        whole = np.zeros((spot.max() + 1, 3))
        np.add.at(whole, spot, O)
        O = whole[spot]
    O = unit(O)
    ids = np.unique(E)
    new = np.full(len(p.V), -1)
    new[ids] = np.arange(len(ids))
    m = len(ids)
    P0, N0, o = p.V[ids], p.N[ids], O[ids]
    rows = [P0 + 0 * N0, P0 + o * THICK * 0.5 - N0 * THICK * 0.35, P0 - N0 * THICK]
    ns = [unit(N0 + 0.6 * o), o, unit(-N0 + 0.6 * o)]
    V, N = np.concatenate(rows), np.concatenate(ns)
    T = []
    for r in range(2):
        a, b = new[E[:, 0]] + r * m, new[E[:, 1]] + r * m
        T += [np.stack([b, a, a + m], 1), np.stack([b, a + m, b + m], 1)]
    q = Piece(V, np.concatenate(T), np.tile(p.uv[ids], (3, 1)), N, np.tile(p.W[ids], (3, 1)), kind, np.tile(p.open[ids], 3))
    return joined([p, q])


# -- small things

def swept(P, out, wide, thick, uv0, uvs, closed=False, bow=0.0):
    """A strap along points P, its face toward out: rounded over at both edges. uvs: (along, across) sizes on the sheet; uv0 where it begins."""
    P, out = np.asarray(P, float), np.asarray(out, float)
    n = len(P)
    way = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0))
    out = unit(out - way * (out * way).sum(1, keepdims=True))
    side = np.cross(way, out)
    w = np.broadcast_to(np.asarray(wide, float).reshape(-1, 1), (n, 1)) / 2
    prof = [(-1.0, 0.0, -1, 0.1), (-1.0, 0.62, -0.85, 0.5), (-0.84, 1.0, -0.35, 0.95), (0.0, 1.0 + bow, 0, 1), (0.84, 1.0, 0.35, 0.95), (1.0, 0.62, 0.85, 0.5), (1.0, 0.0, 1, 0.1)]
    V = np.stack([P + side * w * a + out * thick * b for a, b, _, _ in prof], 1)
    N = np.stack([unit(side * a + out * b) for _, _, a, b in prof], 1)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    if closed:
        V, N = np.concatenate([V, V[:1]]), np.concatenate([N, N[:1]])
        s = np.append(s, s[-1] + np.linalg.norm(P[-1] - P[0]))
    m = len(prof)
    uv = np.stack(np.broadcast_arrays(uv0[0] + (s / s[-1])[:, None] * uvs[0], uv0[1] + (np.array([a for a, *_ in prof])[None] * 0.5 + 0.5) * uvs[1]), -1)
    if not closed:                                            # its ends are closed too
        for at, s_ in ((0, -1), (-1, 1)):
            j = 0 if at == 0 else len(V)
            low = np.repeat((P[at] + way[at] * s_ * thick * 0.35)[None], m, 0) + (V[at] - P[at]) * [1.0, 1.0, 1.0] * 0.96
            low = low - out[at] * ((low - P[at]) @ out[at])[:, None] * 0.9
            V, N, uv = np.insert(V, j, low, 0), np.insert(N, j, unit(N[at] * 0.4 + way[at] * s_), 0), np.insert(uv, j, uv[at], 0)
    I = np.arange(len(V) * m).reshape(len(V), m)              # noqa: E741
    a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    V, N, uv = V.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    over = (f * N[T].sum(1)).sum(1) < 0
    T[over] = T[over][:, ::-1]
    return Piece(V, T, uv, N)


def rod(P, r, uv0, uvs, sides=12, caps=True):
    P = np.asarray(P, float)
    r = np.broadcast_to(np.asarray(r, float), (len(P),))
    way = unit(np.gradient(P, axis=0))
    a = unit(np.cross(way[0], [0.3, 0.9, 0.2]))
    V, N, uv = [], [], []
    for i in range(len(P)):
        a = unit(a - way[i] * (a @ way[i]))
        b = np.cross(way[i], a)
        t = np.linspace(0, TAU, sides + 1)
        ring = np.outer(np.cos(t), a) + np.outer(np.sin(t), b)
        V.append(P[i] + ring * r[i])
        N.append(ring)
        uv.append(np.stack([np.full(sides + 1, uv0[0] + uvs[0] * i / (len(P) - 1)), uv0[1] + uvs[1] * t / TAU], 1))
    I = np.arange(len(P) * (sides + 1)).reshape(len(P), -1)   # noqa: E741
    q = [I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()]
    T = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)])
    p = Piece(np.concatenate(V), T, np.concatenate(uv), np.concatenate(N))
    f = np.cross(p.V[T[:, 1]] - p.V[T[:, 0]], p.V[T[:, 2]] - p.V[T[:, 0]])
    if (f * p.N[T].sum(1)).sum() < 0:
        p.T = p.T[:, ::-1]
    out = [p]
    if caps:
        for i, s in ((0, -1), (len(P) - 1, 1)):
            ring = V[i][:-1]
            c = Piece(np.concatenate([[P[i]], ring]), [(0, 1 + k, 1 + (k + 1) % sides) for k in range(sides)], np.concatenate([[[uv0[0], uv0[1]]], np.stack([uv0[0] + 0.004 * np.cos(np.arange(sides)), uv0[1] + 0.004 * np.sin(np.arange(sides))], 1)]), np.tile(way[i] * s, (sides + 1, 1)))
            if np.cross(c.V[2] - c.V[1], c.V[0] - c.V[1]) @ (way[i] * s) < 0:
                c.T = c.T[:, ::-1]
            out.append(c)
    return joined(out)
