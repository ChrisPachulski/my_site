# What the makers of the odeon's side share: earth that knows what stands on it, and pieces laid by matrix.
import math

import bmesh
import bpy
import numpy as np

import flora
import sculpt
import tkit
from polish import fronts, square

lay, size, made = square.lay, square.size, square.made


def footed(m, spots, mat='stone-earth', y=-0.026, layer='shell'):
    """The earth under and round what stands on it, each (x, z, half its length, half its width, yaw): the district's own ground is five metres to a
    cell and takes no shade from what stands there; this skin over it has corners enough for the builder to work one out at. In the frame of the model."""
    for x, z, a, b, yaw in spots:
        n = 10
        rings = [[(0.0, 0.0)] * n]
        for out in (0.04, 0.50):
            ring = []
            for i in range(n):
                t = tkit.TAU * i / n
                c, s = math.cos(t), math.sin(t)
                p = 2 / 5                                                  # between a round and a square
                ring.append((math.copysign(abs(c) ** p, c) * max(0.05, a + (out if out > 0 else out * min(a, b))), math.copysign(abs(s) ** p, s) * max(0.05, b + (out if out > 0 else out * min(a, b)))))
            rings.append(ring)
        V = [(0.0, y, 0.0)] + [(u, y - 0.006 * (k == len(rings) - 2), v) for k, ring in enumerate(rings[1:]) for u, v in ring]
        L, C = [], []
        for i in range(n):
            j = (i + 1) % n
            L += [0, 1 + j, 1 + i]
            C.append(3)
            for k in range(len(rings) - 2):
                p0, p1 = 1 + k * n, 1 + (k + 1) * n
                L += [p0 + i, p0 + j, p1 + j, p1 + i]
                C.append(4)
        m.add(mat, square.facing(tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.array(C, dtype=np.int64)), 'y').xf(tkit.place(x, 0, z, yaw)), layer)


def lantern(m, M, watts=130.0, kind=None, pool=0.0, size=1.0):
    """A lantern of the piazza's makers hung at M: by day its glass is glass, after hours it burns. kind: 0 square with candles bare, 1 six-sided, 2 a globe in hoops, 3 tall.
    pool: the light it lays on the ground under it, from nearer the ground than it hangs."""
    kind = int(7 * abs(M[0][3]) + 3 * abs(M[2][3])) % 2 if kind is None else kind % 2       # two kinds, and the same one by day and at night
    fronts.lantern(m, M, 'day', 0.0, False, size, kind)
    fronts.lantern(m, M, 'night', watts, True, size, kind)
    if pool:
        m.light((np.array(M) @ [0, -1.35, 0, 1.0])[:3], 'lit-window', pool, 0.1, 'night')


def bracket(m, M, u, y, out=0.7, watts=130.0):
    """The same on a wrought bracket, on a wall whose frame is M."""
    fronts.bracket_lantern(m, M, u, y, 'day', out, 0.0, False)
    fronts.bracket_lantern(m, M, u, y, 'night', out, watts, True)


# -- what a visitor downloads is by the corner: shapes are modelled finely and given fewer triangles here, by their size

def pieces_of(L, C, n):
    """Which connected piece each face of a shape is in."""
    root = list(range(n))

    def find(a):
        while root[a] != a:
            root[a] = a = root[root[a]]
        return a
    i, first = 0, []
    for c in C:
        a = find(int(L[i]))
        for v in L[i + 1:i + c]:
            root[find(int(v))] = a
        first.append(int(L[i]))
        i += c
    return np.array([find(a) for a in first])


def fewer(V, T, count):
    """Triangles T over corners V brought down to about count, the flattest given up first: (V, T)."""
    mesh = bpy.data.meshes.new('fewer')
    mesh.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, t)) for t in T])
    o = bpy.data.objects.new('fewer', mesh)
    bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new('fewer', 'DECIMATE')
    mod.ratio = count / len(T)
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm = bmesh.new()
    bm.from_mesh(done)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    out = np.array([tuple(v.co) for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces], dtype=np.int64).reshape(-1, 3)
    bm.free()
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(mesh)
    bpy.data.meshes.remove(done)
    return out


def room(size, share):
    """How many triangles a connected piece so many metres long is worth."""
    return 14 if size < 0.045 else 40 * max(1.0, share) if size < 0.12 else share * (40 + 430 * size ** 0.6)


def leaner(g, k, share=1.0):
    """A shape with its large round pieces made of fewer triangles. k: how much it is enlarged where it is laid."""
    if isinstance(g, flora.Leafage):
        return g
    skin = isinstance(g, sculpt.Skin)
    if skin:                                                           # made with a corner for every way it faces: joined again
        _, first, same = np.unique(np.round(g.V, 5), axis=0, return_index=True, return_inverse=True)
        L = same.ravel()[g.L].reshape(-1, 3)
        L = L[(L[:, 0] != L[:, 1]) & (L[:, 1] != L[:, 2]) & (L[:, 0] != L[:, 2])]
        g = tkit.Geo(g.V[first], L.ravel(), np.full(len(L), 3, dtype=np.int64))
    if g.tris < 60:
        return eased(g, 66.0) if skin else g
    T, i = [], 0
    owner = np.repeat(pieces_of(g.L, g.C, len(g.V)), np.maximum(np.asarray(g.C) - 2, 0))
    for c in g.C:
        T += [(g.L[i], g.L[i + j], g.L[i + j + 1]) for j in range(1, c - 1)]
        i += c
    T = np.array(T, dtype=np.int64)
    Vs, Ts, base, cut = [], [], 0, False
    for one in np.unique(owner):
        t = T[owner == one]
        used, local = np.unique(t, return_inverse=True)
        v, t = g.V[used], local.reshape(-1, 3)
        most = room(float(np.ptp(v, axis=0).max()) * k, share)
        if (len(t) > 44 or len(t) > 14 and most < 15) and most < 0.92 * len(t):
            v, t = fewer(v, t, max(most, (0.35 if share > 0.3 else 0.12) * len(t)))
            cut = True
        Vs.append(v)
        Ts.append(t + base)
        base += len(v)
    if not cut:
        return eased(g, 66.0) if skin else g
    V, T = np.concatenate(Vs), np.concatenate(Ts)
    out = tkit.Geo(V, T.ravel(), np.full(len(T), 3, dtype=np.int64))
    return eased(out, 66.0) if skin else out


def whole(m, name, make, Ms):
    """A thing of many stuffs made once, by make(model, matrix), and laid at each of Ms."""
    if name not in WHOLE:
        sub = tkit.Model(name)
        make(sub, np.eye(4))
        WHOLE[name] = [(layer, mat, tkit.merge([tkit.Geo(g.V, g.L, g.C) for g in geos if not isinstance(g, tkit.Scattered)]) if any(not isinstance(g, tkit.Scattered) for g in geos) else None, [g for g in geos if isinstance(g, tkit.Scattered)]) for (layer, mat), geos in sub.parts.items()]
    for layer, mat, one, many in WHOLE[name]:
        if one is not None:
            lay(m, mat, one, Ms, layer)
        for g in many:
            lay(m, mat, g.proto, [np.asarray(M) @ np.asarray(x) for M in Ms for x in g.mats], layer)


WHOLE = {}                                                              # name -> its shapes, by layer and stuff
FINE = {}                                                               # id of a shape -> (the shape, how much more than its size's share it is worth): carving that is looked in the face


def fine(g, share=2.6):
    FINE[id(g)] = (g, share)
    return g


def eased(g, degrees=52.0):
    """A shape whose bevels are rounded by its light: a corner's normal is the mean of the faces that turn into one another there by less than an angle,
    each weighed by its area, so a slab's flat stays flat and its bevel rolls over. A bevelled block is then 24 vertices to fetch, and was 96."""
    if isinstance(g, (sculpt.Skin, flora.Leafage)) or g.tris < 12:
        return g
    mesh = tkit.mesh_from(g, 'eased', smooth=30.0)
    mesh.calc_loop_triangles()
    n, m = len(mesh.loop_triangles), len(mesh.loops)
    loops, vi, co = np.empty(n * 3, dtype=np.int32), np.empty(m, dtype=np.int32), np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.loop_triangles.foreach_get('loops', loops)
    mesh.loops.foreach_get('vertex_index', vi)
    mesh.vertices.foreach_get('co', co)
    bpy.data.meshes.remove(mesh)
    V = co.reshape(-1, 3).astype(np.float64) @ np.array(tkit.kit.TO_BLENDER.to_3x3().inverted()).T
    T = vi[loops].reshape(-1, 3).astype(np.int64)
    face = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    unit = face / np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-14)
    at = {}
    for i, t in enumerate(T.tolist()):
        for k, v in enumerate(t):
            at.setdefault(v, []).append((i, k))
    least, N = math.cos(math.radians(degrees)), np.zeros((n, 3, 3))
    for near in at.values():
        ids = [i for i, _ in near]
        close = unit[ids] @ unit[ids].T > least
        for _ in range(3):
            close = close @ close
        total = close.astype(np.float64) @ face[ids]
        for (i, k), s in zip(near, total):
            N[i, k] = s
    N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-14)
    N = np.round(N * 5) / 5                                               # as many ways to face as a coarse globe has: few enough for the gzip to find them again
    N[np.linalg.norm(N, axis=2) < 0.5] = (0, 1, 0)
    return sculpt.Skin(V, T, N.reshape(-1, 3), np.zeros(len(T) * 3), None, None)


def copied(g):
    """The same shape with corners of its own, as makers keep theirs."""
    if isinstance(g, sculpt.Skin):
        return sculpt.Skin(g.V.copy(), g.L.reshape(-1, 3), g.N, np.zeros(len(g.L)), None, None)
    return g if isinstance(g, flora.Leafage) else tkit.Geo(g.V.copy(), g.L, g.C)


def notched(g):
    """A shape laid many times over, its corners on a lattice a thousandth of it wide: what is finer is noise that no gzip can pack."""
    if isinstance(g, flora.Leafage):
        return g
    lo, wide = g.V.min(axis=0), float(np.ptp(g.V, axis=0).max())
    step = wide / (128 if wide < 0.09 else 256 if wide < 0.45 else 512 if wide < 1.2 else 1024 if wide < 3.2 else 2048)
    g.V = lo + np.round((g.V - lo) / step) * step
    return g


def joined(g):
    """A shape whose faces were made each with corners of its own, its corners shared: only so can its light run over an edge."""
    _, first, same = np.unique(np.round(g.V, 5), axis=0, return_index=True, return_inverse=True)
    return tkit.Geo(g.V[first], same.ravel()[g.L], g.C)


def best(p, k, share):
    """A shape as it is stored. A carving keeps the slopes its field gave it, which join at every corner: thinned, its faces part again, and it is more to
    fetch and no longer a face. So is any other skin that would come out no smaller."""
    skin, of = isinstance(p, sculpt.Skin), id(p)
    if skin and of in FINE:
        return p
    if of in FINE:
        p = joined(p)
    lean = eased(leaner(p, k, 0.2 * FINE[of][1] if of in FINE else share))
    return p if skin and corners_of(p) <= corners_of(lean) else lean


def spared(models, share=0.092):
    """What the district's models are given to a visitor as: large round shapes leaner(), each once however many models lay it; and a shape that is
    laid just twice is laid a third time as a speck, since export_site.py stores what is laid less than three times over again at each place."""
    for m in models:                                                   # what a lamp is made of is there by day and at night: fetched once
        for (layer, mat), geos in list(m.parts.items()):
            if layer != 'day' or mat.startswith('lit-') or ('night', mat) not in m.parts:
                continue
            other = m.parts[('night', mat)]
            for g in [g for g in geos if isinstance(g, tkit.Scattered)]:
                twin = next((h for h in other if isinstance(h, tkit.Scattered) and h.proto is g.proto and len(list(h.mats)) == len(list(g.mats)) and np.allclose(list(h.mats), list(g.mats))), None)
                if twin is not None:
                    geos.remove(g)
                    other.remove(twin)
                    m.parts.setdefault(('shell', mat), []).append(g)
    crated(models)
    uses, new = {}, {}
    for m in models:
        for geos in m.parts.values():
            for g in geos:
                if isinstance(g, tkit.Scattered):
                    n, k = uses.get(id(g.proto), (0, 0.0))
                    uses[id(g.proto)] = n + len(list(g.mats)), max(k, max(float(np.linalg.norm(M[:3, :3], axis=0).max()) for M in g.mats))
    for m in models:
        for geos in m.parts.values():
            for i, g in enumerate(geos):
                if not isinstance(g, tkit.Scattered):
                    geos[i] = best(g, 1.0, share)
                    continue
                p, (n, k) = g.proto, uses[id(g.proto)]
                if id(p) not in new:
                    new[id(p)] = notched(copied(best(p, k, share)))
                mats = list(g.mats)
                if n == 2 and new[id(p)].tris > 90 and np.linalg.det(mats[0][:3, :3]) > 0:
                    mats.append(mats[0] @ np.diag([0.002, 0.002, 0.002, 1.0]))
                    uses[id(p)] = 3, k
                if new[id(p)] is not p or len(mats) != len(list(g.mats)):
                    s = tkit.scatter(new[id(p)], mats)
                    s.mats = mats if len(mats) > 1 else g.mats
                    geos[i] = s
    rows = {}
    for m in models:                                                   # a shape laid costs some 190 bytes of the file's text wherever it is laid, and once more for itself:
        for (layer, mat), geos in m.parts.items():                      # what is small and laid few times is cheaper made over again at each place
            for g in geos:
                if isinstance(g, tkit.Scattered) and not isinstance(g.proto, flora.Leafage):
                    r = rows.setdefault(id(g.proto), [g.proto, 0, set()])
                    r[1] += len(list(g.mats))
                    r[2].add((layer, mat))
    over = {i for i, (p, n, where) in rows.items() if isinstance(p, sculpt.Skin) and n >= 3 and (n - 1) * 6.0 * corners_of(p) < 250 * (1 + len(where))}
    for m in models:
        for geos in m.parts.values():
            for i, g in enumerate(geos):
                if isinstance(g, tkit.Scattered) and id(g.proto) in over:
                    geos[i] = square.skins([g.proto.xf(M) for M in g.mats])
    return models


def corners_of(g):
    """How many vertices a Skin is, stored."""
    return len(np.unique(np.concatenate([np.round(g.V[g.L], 4), np.round(g.N * 60)], axis=1), axis=0))



def crated(models, longest=3.6):
    """Every small box among what stands once, laid as the one box there is, turned and drawn out: a board, a slat, a sill is then ten bytes, and was a hundred and twenty.
    A bevel under a few centimetres of thickness goes with it. The box lies along its x, as sawn timber does here (yards.plank), its least side up."""
    cube = made('one-box', lambda: geo_box())
    for m in models:
        for (layer, mat), geos in list(m.parts.items()):
            if mat.startswith(('lit-', 'stone-glass')):
                continue
            laid = []
            for i, g in enumerate(geos):
                if isinstance(g, (tkit.Scattered, flora.Leafage)):
                    continue
                C, N = np.asarray(g.C), getattr(g, 'N', None)
                first = np.repeat(np.cumsum(C) - C, C - 2)                # every face as a fan
                step = np.arange(len(first)) - np.repeat(np.cumsum(C - 2) - (C - 2), C - 2)
                F = np.stack([g.L[first], g.L[first + step + 1], g.L[first + step + 2]], axis=1)
                same = np.unique(np.round(g.V, 5), axis=0, return_inverse=True)[1].ravel()
                owner = pieces_of(F.ravel(), np.full(len(F), 3), len(g.V))
                keep = np.ones(len(F), dtype=bool)
                for one in np.unique(owner):
                    at = np.flatnonzero(owner == one)
                    if len(at) > 60 or len(at) < 12:
                        continue
                    M = as_box(g.V[F[at]], len(np.unique(same[F[at]])), longest)
                    if M is not None:
                        laid.append(M)
                        keep[at] = False
                if keep.all():
                    continue
                if not keep.any():
                    geos[i] = None
                    continue
                used, F2 = np.unique(F[keep], return_inverse=True)
                geos[i] = sculpt.Skin(g.V[used], F2.reshape(-1, 3), N.reshape(-1, 3, 3)[keep].reshape(-1, 3), np.zeros(3 * int(keep.sum())), None, None) if N is not None else eased(tkit.Geo(g.V[used], F2.ravel(), np.full(int(keep.sum()), 3, dtype=np.int64)))
            geos[:] = [g for g in geos if g is not None]
            if laid:
                s = tkit.scatter(cube, laid if len(laid) > 1 else laid * 2)
                s.mats = laid
                geos.append(s)
    return models


def geo_box():
    return tkit.geo(tkit.block(-0.5, 0.5, -0.5, 0.5, -0.5, 0.5, bevel=0))


def as_box(A, corners, longest):
    """The 4x4 that makes the one box of triangles A (n x 3 x 3), or None if they are no box."""
    if not 8 <= corners <= 32:
        return None
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    area = np.linalg.norm(face, axis=1)
    unit = face / np.maximum(area[:, None], 1e-14)
    a = unit[int(area.argmax())]
    square_on = np.abs(unit @ a) < 0.02
    if not square_on.any():
        return None
    b = unit[int((area * square_on).argmax())]
    b = b - a * (a @ b)
    b /= np.linalg.norm(b)
    R = np.stack([a, b, np.cross(a, b)])
    P = A.reshape(-1, 3) @ R.T
    lo, hi = P.min(axis=0), P.max(axis=0)
    wide = hi - lo
    full = float(np.einsum('ij,ij->i', A[:, 0] - A[0, 0], face).sum()) / 6
    if wide.max() > longest or wide.min() < 0.0015 or corners > 8 and wide.min() > 0.13 or abs(full) < 0.84 * wide.prod() or abs(full) > 1.02 * wide.prod():
        return None
    order = np.argsort(wide)                                              # least up, longest along x
    X, Y = R[order[2]], R[order[0]]
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2] = X * wide[order[2]], Y * wide[order[0]], np.cross(X, Y) * wide[order[1]]
    M[:3, 3] = (lo + hi) / 2 @ R
    return M


def on_lattice(rows):
    """What stands once, on a lattice of two millimetres in the town's frame (more in a group over a hundred and thirty metres long). export_site.py gives each group's mesh its
    own unit, a 32767th of half its length: two points with no surface let the length out until the lattice is a whole number of units, and the gzip finds the
    same steps again."""
    spans, once_ = {}, []
    for m, M, only, group in rows:
        M = np.asarray(M, dtype=np.float64)
        for (layer, _), geos in m.parts.items():
            for i, g in enumerate(geos):
                if only or isinstance(g, (tkit.Scattered, flora.Leafage)):
                    continue
                W = g.V @ M[:3, :3].T + M[:3, 3]
                lo, hi, *_ = spans.get((group, layer), (W.min(axis=0), W.max(axis=0)))
                spans[(group, layer)] = np.minimum(lo, W.min(axis=0)), np.maximum(hi, W.max(axis=0)), geos, M
                once_.append(((group, layer), geos, i, g, W, np.linalg.inv(M)))
    step = {key: 0.001 * max(2, math.ceil((float((hi - lo).max()) / 2 + 0.003) / 32.767)) for key, (lo, hi, *_) in spans.items()}
    for key, geos, i, g, W, back in once_:
        V = np.round(W / step[key]) * step[key] @ back[:3, :3].T + back[:3, 3]
        geos[i] = sculpt.Skin(V, g.L.reshape(-1, 3), g.N, g.K, None, None) if isinstance(g, sculpt.Skin) else tkit.Geo(V, g.L, g.C)
    for key, (lo, hi, geos, M) in spans.items():
        k, whole = int(np.argmax(hi - lo)), 32767 * step[key]
        half = whole / math.floor(whole / ((hi - lo)[k] / 2 + 0.003))
        mid, back, ends = np.round((lo + hi) / 2 / step[key]) * step[key], np.linalg.inv(M), np.zeros((2, 3))
        ends[0, k], ends[1, k] = -half, half
        geos.append(sculpt.Skin((mid + ends) @ back[:3, :3].T + back[:3, 3], [(0, 0, 1)], np.tile((0.0, 1.0, 0.0), (3, 1)), np.zeros(3), None, None))
    return rows


def unhidden(rows, wall=38.72):
    """Less what nobody can see: the undersides of what stands on the ground or lies on the stage, and the backs of what hangs on the houses' long wall."""
    def tells(V, M):
        W = V @ M[:3, :3].T + M[:3, 3]
        n = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0])
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-14) * (1 if np.linalg.det(M[:3, :3]) > 0 else -1)
        lo, hi = W.min(axis=1), W.max(axis=1)
        stage = (hi[:, 1] < 1.20) & (lo[:, 1] > 1.0) & (lo[:, 0] > 36.5) & (hi[:, 0] < 42.6) & (lo[:, 2] > 6) & (hi[:, 2] < 22)
        return (n[:, 1] < -0.8) & ((hi[:, 1] < 0.10) | stage) | (n[:, 0] < -0.8) & (hi[:, 0] < wall) & (lo[:, 0] > 38.4) & (lo[:, 2] > 37) & (hi[:, 2] < 79)

    seen_, new = {}, {}
    for m, M, _, _ in rows:
        for geos in m.parts.values():
            for g in geos:
                if isinstance(g, tkit.Scattered) and isinstance(g.proto, sculpt.Skin) and not isinstance(g.proto, flora.Leafage):
                    V = g.proto.V[g.proto.L.reshape(-1, 3)]
                    hid = seen_.get(id(g.proto), (None, np.ones(len(V), dtype=bool)))[1]
                    for x in g.mats:
                        if not hid.any():
                            break
                        x = np.asarray(x)
                        if abs(x[0, 0]) > 0.005 or np.linalg.norm(x[:3, :3]) > 0.01:                # a speck hides nothing
                            hid = hid & tells(V, np.asarray(M) @ x)
                    seen_[id(g.proto)] = g.proto, hid
    less = lambda g, hid: g if not hid.any() or hid.all() else sculpt.Skin(*(lambda used, at: (g.V[used], at.reshape(-1, 3)))(*np.unique(g.L.reshape(-1, 3)[~hid], return_inverse=True)), g.N.reshape(-1, 3, 3)[~hid].reshape(-1, 3), np.zeros(3 * int((~hid).sum())), None, None)      # noqa: E731
    for m, M, _, _ in rows:
        for geos in m.parts.values():
            for i, g in enumerate(geos):
                if isinstance(g, tkit.Scattered):
                    if id(g.proto) in seen_:
                        p, hid = seen_[id(g.proto)]
                        if id(p) not in new:
                            new[id(p)] = less(p, hid)
                        mats = g.mats
                        if new[id(p)] is not p:
                            s = tkit.scatter(new[id(p)], list(mats) if len(mats) > 1 else [mats[0], mats[0]])
                            s.mats = mats
                            geos[i] = s
                elif isinstance(g, sculpt.Skin):
                    geos[i] = less(g, tells(g.V[g.L.reshape(-1, 3)], np.asarray(M)))
    return rows
