# Sculpting for the cast: solids as distance fields, blended into one another the way clay is, then skinned.
#
#   ell(), cap(), path(), slab() ...   a solid (Field): how far each point is from its surface, below 0 inside
#   blend(k, ...), carve(a, b, k)      joined or cut, the seam rounded over k metres
#   mould(field, step, tris, ...)      its surface as a Skin: meshed on a step grid, thinned to about tris
#                                      triangles, each corner's normal taken from the solid itself, so a few
#                                      hundred triangles shade like the thousands they were thinned from
#
# A Skin is a tkit.Geo (triangles) that also carries its normals, its finish (figures.js: skin, fur, weave ...)
# and its colour: a place on a ramp of [by day, after hours] colours, corner by corner. lines cuts the
# triangles along where a function is 0, so a stripe or a lip has an edge and not a row of teeth.
import math

import bpy
import numpy as np

import tkit

F32 = np.float32
LEVEL = 0.37                                                          # of the triangles each part asks for, how many it gets: what a visitor's connection pays for


class Field:
    def __init__(self, d, lo, hi):
        self.d, self.lo, self.hi = d, np.array(lo, dtype=float), np.array(hi, dtype=float)

    def shifted(self, extra):
        """The same solid with extra(points) metres added to every distance: more is thinner."""
        return Field(lambda P: self.d(P) + extra(P), self.lo - 0.02, self.hi + 0.02)

    def fat(self, r):
        return Field(lambda P: self.d(P) - r, self.lo - r, self.hi + r)

    def through(self, M):
        """This solid moved by a 4x4 that turns and shifts, and may size evenly."""
        M = np.array(M, dtype=float)
        k = float(np.linalg.norm(M[:3, 0]))
        back = np.linalg.inv(M)
        C = np.array([[x, y, z, 1] for x in (self.lo[0], self.hi[0]) for y in (self.lo[1], self.hi[1]) for z in (self.lo[2], self.hi[2])]) @ M.T
        return Field(lambda P: k * self.d((P @ back[:3, :3].T + back[:3, 3]).astype(F32)), C[:, :3].min(axis=0), C[:, :3].max(axis=0))


def turned(rx=0.0, ry=0.0, rz=0.0):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def ell(c, r, turn=None):
    c = np.array(c, dtype=F32)
    r = np.array([r] * 3 if isinstance(r, (int, float)) else r, dtype=F32)
    R = None if turn is None else np.array(turned(*turn) if len(turn) == 3 and np.ndim(turn) == 1 else turn, dtype=F32)

    def d(P):
        q = P - c if R is None else (P - c) @ R
        a = np.sqrt(((q / r) ** 2).sum(axis=1))
        b = np.sqrt(((q / (r * r)) ** 2).sum(axis=1))
        return a * (a - 1.0) / np.maximum(b, 1e-6) if r.max() > r.min() else a * r[0] - r[0]
    m = float(r.max()) if R is not None else r
    return Field(d, c - m, c + m)


def cap(a, b, ra, rb=None):
    rb = ra if rb is None else rb
    return path([a, b], [ra, rb])


def path(pts, radii, flat=None):
    """A round bar through points. flat (a direction, k) draws it thin along a direction: its section is k times as deep there."""
    A = np.array([list(p) for p in pts], dtype=F32)
    r = np.array([radii] * len(A) if isinstance(radii, (int, float)) else radii, dtype=F32)
    if flat is not None:
        n = np.array(flat[0], dtype=F32)
        n = n / np.linalg.norm(n)
        S = (np.eye(3) + (1.0 / flat[1] - 1.0) * np.outer(n, n)).astype(F32)
        B = A @ S.T
    else:
        S, B = None, A

    def d(P):
        q = P if S is None else P @ S.T
        out = np.full(len(q), 1e3, dtype=F32)
        for a, b, ra, rb in zip(B, B[1:], r, r[1:]):
            ab = b - a
            t = np.clip(((q - a) @ ab) / max(float(ab @ ab), 1e-12), 0, 1)
            out = np.minimum(out, np.sqrt(((q - a - t[:, None] * ab) ** 2).sum(axis=1)) - (ra + (rb - ra) * t))
        return out * (1.0 if flat is None else max(flat[1], 0.35))
    m = float(r.max())
    return Field(d, A.min(axis=0) - m, A.max(axis=0) + m)


def curve(pts, n=12):
    """Points along a smooth line through pts (Catmull-Rom)."""
    P = [np.array(p, dtype=float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * P[i]) + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t * t + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3))
    return out + [P[-2]]


def along(values, n):
    """len(values) numbers stretched over n places."""
    return [float(v) for v in np.interp(np.linspace(0, len(values) - 1, n), range(len(values)), values)]


def slab(lo, hi, r=0.0):
    c, h = (np.array(lo) + np.array(hi)) / 2, (np.array(hi) - np.array(lo)) / 2 - r
    c, h = c.astype(F32), h.astype(F32)

    def d(P):
        q = np.abs(P - c) - h
        return np.sqrt((np.maximum(q, 0) ** 2).sum(axis=1)) + np.minimum(q.max(axis=1), 0) - r
    return Field(d, lo, hi)


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    e = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - e * e * k * 0.25


def meets(out, f, P, limit, k):
    """smin(out, f, k), f worked out only where it can matter: a small feature of a head is asked about by the spots round it."""
    q = np.maximum(np.maximum(f.lo.astype(F32) - P, P - f.hi.astype(F32)), 0)
    near = np.sqrt((q * q).sum(axis=1)) * 0.9 < limit
    if near.all():
        return smin(out, f.d(P), k)
    if near.any():
        out = out.copy()
        out[near] = smin(out[near], f.d(P[near]), k)
    return out


def blend(k, *fields):
    def d(P):
        out = fields[0].d(P)
        for f in fields[1:]:
            out = meets(out, f, P, out + k + 0.004, k)
        return out
    return Field(d, np.min([f.lo for f in fields], axis=0) - k * 0.25, np.max([f.hi for f in fields], axis=0) + k * 0.25)


def carve(a, b, k=0.0):
    def d(P):
        out = -a.d(P)
        return -meets(out, b, P, out + k + 0.004, k)
    return Field(d, a.lo, a.hi)


def within(a, b, k=0.0):
    """Only what is inside both."""
    return Field(lambda P: -smin(-a.d(P), -b.d(P), k), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi))


def both(f):
    """A solid made on the left side (x > 0), and its mirror image."""
    m = max(abs(f.lo[0]), abs(f.hi[0]))
    return Field(lambda P: f.d(np.concatenate([np.abs(P[:, :1]), P[:, 1:]], axis=1)), [-m, *f.lo[1:]], [m, *f.hi[1:]])


def mirrored(f):
    return Field(lambda P: f.d(P * np.array([-1, 1, 1], dtype=F32)), [-f.hi[0], *f.lo[1:]], [-f.lo[0], *f.hi[1:]])


def noise(P, size, seed=0):
    """Smooth random numbers, -1 to 1, that change over size metres."""
    q = P / size + seed * 17.31
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)

    def h(o):
        n = (i[:, 0] + o[0]) * 73856093 ^ (i[:, 1] + o[1]) * 19349663 ^ (i[:, 2] + o[2]) * 83492791
        n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
        return (n % 10007) / 5003.0 - 1.0
    out = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                out = out + h((x, y, z)) * np.where(x, f[:, 0], 1 - f[:, 0]) * np.where(y, f[:, 1], 1 - f[:, 1]) * np.where(z, f[:, 2], 1 - f[:, 2])
    return out


class Skin(tkit.Geo):
    """Triangles with a normal and a place on a colour ramp at every corner."""
    __slots__ = ('N', 'K', 'ramp', 'finish')

    def __init__(self, V, T, N, K, ramp, finish):
        T = np.asarray(T, dtype=np.int64).reshape(-1, 3)
        super().__init__(V, T.ravel(), np.full(len(T), 3, dtype=np.int64))
        self.N, self.K, self.ramp, self.finish = N, K, ramp, finish

    def xf(self, M):
        M = np.array(M, dtype=np.float64)
        T, N, K = self.L.reshape(-1, 3), (self.N @ np.linalg.inv(M[:3, :3])), self.K
        N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
        if np.linalg.det(M[:3, :3]) < 0:
            T, K = T[:, ::-1], K.reshape(-1, 3)[:, ::-1].ravel()
            N = N.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)
        return Skin(self.V @ M[:3, :3].T + M[:3, 3], T, N, K, self.ramp, self.finish)


B = 8                                                                 # grid cells along a block's side


def nets(field, step):
    """The surface as quads, one vertex a grid cell it crosses (surface nets). Only blocks near it are worked out."""
    lo = field.lo - 2.5 * step
    blocks = np.ceil((field.hi + 2.5 * step - lo) / (step * B)).astype(int)
    n = blocks * B + 1
    G = np.stack(np.meshgrid(*[np.arange(b) for b in blocks], indexing='ij'), axis=-1).reshape(-1, 3)
    mid = field.d((lo + (G + 0.5) * B * step).astype(F32))
    D = np.full(n, 1.0, dtype=F32)
    off = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), axis=-1).reshape(-1, 3)
    near = np.abs(mid) < step * B * 1.25
    for g, m in zip(G[~near], mid[~near]):
        if m < 0:
            D[g[0] * B:g[0] * B + B + 1, g[1] * B:g[1] * B + B + 1, g[2] * B:g[2] * B + B + 1] = -1.0
    at = G[near]
    for s in range(0, len(at), 700):
        I = (at[s:s + 700, None, :] * B + off[None]).reshape(-1, 3)
        D[I[:, 0], I[:, 1], I[:, 2]] = field.d((lo + I * step).astype(F32))
    S = D < 0
    c8 = [S[x:n[0] - 1 + x, y:n[1] - 1 + y, z:n[2] - 1 + z] for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    some, every = np.logical_or.reduce(c8), np.logical_and.reduce(c8)
    cells = np.argwhere(some & ~every)
    number = np.full(some.shape, -1, dtype=np.int64)
    number[cells[:, 0], cells[:, 1], cells[:, 2]] = np.arange(len(cells))
    total, count = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for axis in range(3):
        e = np.eye(3, dtype=int)[axis]
        u, w = [np.eye(3, dtype=int)[k] for k in range(3) if k != axis]
        for p in (0, 1):
            for q in (0, 1):
                a = cells + p * u + q * w
                b = a + e
                da, db = D[a[:, 0], a[:, 1], a[:, 2]], D[b[:, 0], b[:, 1], b[:, 2]]
                x = (da < 0) != (db < 0)
                t = np.where(x, da / np.where(x, da - db, 1), 0)
                total += (a + t[:, None] * e) * x[:, None]
                count += x
    V = lo + total / count[:, None] * step
    quads = []
    for axis in range(3):
        e = np.eye(3, dtype=int)[axis]
        u, w = np.eye(3, dtype=int)[(axis + 1) % 3], np.eye(3, dtype=int)[(axis + 2) % 3]
        end = [slice(None)] * 3
        end[axis] = slice(0, -1)
        nxt = [slice(None)] * 3
        nxt[axis] = slice(1, None)
        E = np.argwhere(S[tuple(end)] != S[tuple(nxt)])
        E = E[(E[:, (axis + 1) % 3] > 0) & (E[:, (axis + 2) % 3] > 0) & (E[:, (axis + 1) % 3] < n[(axis + 1) % 3] - 1) & (E[:, (axis + 2) % 3] < n[(axis + 2) % 3] - 1)]
        q = np.stack([number[tuple((E - x).T)] for x in (u + w, w, 0 * u, u)], axis=1)
        inside = S[tuple(E.T)]
        quads.append(np.where(inside[:, None], q, q[:, ::-1]))
    return V, np.concatenate(quads)


def slope(field, V, h):
    g = np.stack([field.d((V + h * e).astype(F32)).astype(float) - field.d((V - h * e).astype(F32)) for e in np.eye(3)], axis=1)
    return g / (2 * h)


def thinned(V, Q, tris, dear=None, hold=1.0):
    """The mesh collapsed to tris triangles, the last of all where dear(points) nears 1. hold: how much that outweighs the shape: at 1 what is not dear
    goes to nothing first; at 0.0002 a face keeps its skull and a finer mesh round its eyes."""
    mesh = bpy.data.meshes.new('mould')
    mesh.from_pydata(V.tolist(), [], Q.tolist())
    o = bpy.data.objects.new('mould', mesh)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('thin', 'DECIMATE')
    m.ratio = min(1.0, tris / (2 * len(Q)))
    m.use_collapse_triangulate = True
    if dear is not None:
        g = o.vertex_groups.new(name='spend')
        w = np.round(1.0 - np.clip(dear(V.astype(F32)), 0, 1 if hold == 1.0 else 0.8), 1)      # at 0 a corner is never let go, and enough of those leave nothing for the rest
        for v in np.unique(w):
            g.add(np.flatnonzero(w == v).tolist(), float(v), 'REPLACE')
        m.vertex_group, m.vertex_group_factor = 'spend', hold
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    done.calc_loop_triangles()
    T = np.empty(len(done.loop_triangles) * 3, dtype=np.int32)
    done.loop_triangles.foreach_get('vertices', T)
    X = np.empty(len(done.vertices) * 3, dtype=np.float32)
    done.vertices.foreach_get('co', X)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(mesh)
    bpy.data.meshes.remove(done)
    return X.reshape(-1, 3).astype(float), T.reshape(-1, 3).astype(np.int64)


def split(V, T, g):
    """The triangles cut along g(points) = 0."""
    s = g(V.astype(F32)).astype(float)
    s[np.abs(s) < 1e-7] = 1e-7
    V, made, out = list(V), {}, []

    def cross(a, b):
        key = (min(a, b), max(a, b))
        if key not in made:
            t = s[a] / (s[a] - s[b])
            made[key] = len(V)
            V.append(V[a] + (V[b] - V[a]) * t)
        return made[key]
    for a, b, c in T:
        up = [s[a] > 0, s[b] > 0, s[c] > 0]
        if all(up) or not any(up):
            out.append((a, b, c))
            continue
        while (s[a] > 0) == (s[b] > 0) or (s[a] > 0) == (s[c] > 0):     # a is the corner alone on its side
            a, b, c = b, c, a
        p, q = cross(a, b), cross(a, c)
        out += [(a, p, q), (p, b, c), (p, c, q)]
    return np.array(V), np.array(out, dtype=np.int64)


def mould(field, step, tris, ramp=None, finish='skin', tint=None, lines=(), eps=None, dear=None, light=None, hold=1.0):
    """A solid's skin. ramp: [(day, night), ...]; tint(points) gives each spot's place on it, 0 to len - 1.
    lines: [(g, place)]: where g(points) > 0 the colour is place outright, with a clean edge.
    dear(points), 0 to 1: where to spend the triangles: round an eye, a mouth, a hem.
    eps: over how far a slope is taken, more is softer. light: the solid the normals are taken from, when a calmer
    one than the shape itself shades better (hair in locks)."""
    V, Q = nets(field, step)
    if not len(Q):
        raise SystemExit('sculpt: nothing there: an empty solid')
    V, T = thinned(V, Q, max(24, tris * LEVEL), dear, hold)
    h = step * 0.6
    for _ in range(2):                                                  # thinning lifts a corner off the surface: put back
        g = slope(field, V, h)
        d = field.d(V.astype(F32)).astype(float)
        V = V - g * np.clip(d / np.maximum((g ** 2).sum(axis=1), 0.05), -step, step)[:, None]
    for g, _ in lines:
        V, T = split(V, T, g)
    N = slope(light or field, V, eps or h)
    N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    A = V[T]
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    if float((face * N[T].mean(axis=1)).sum()) < 0:
        T = T[:, ::-1]
        A = V[T]
    K = np.zeros(len(T) * 3) if tint is None else np.asarray(tint(V.astype(F32)), dtype=float)[T].ravel()
    mid = A.mean(axis=1).astype(F32)
    for g, place in lines:
        K.reshape(-1, 3)[g(mid) > 0] = place
    return Skin(V, T, N[T].reshape(-1, 3), K, ramp, finish)


def shell(g, ramp, finish, tint=0.0, smooth=50.0):
    """A plain Geo (a prop, a lathe) as a Skin: its own normals, one colour."""
    import export_site
    P, N, vi = export_site.corners(tkit.geo(g), smooth)
    return Skin(P, np.arange(len(P)).reshape(-1, 3), N, np.full(len(P), float(tint)), ramp, finish)
