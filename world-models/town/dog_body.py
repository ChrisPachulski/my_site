# A dog's skin for the site from a sculpted or generated standing body, whose file stays outside the repository.
#   blender --background --factory-startup --python dog_body.py -- NAME SOURCE.glb LITRES OUT
# The source: one closed skin with a picture on it, standing, its nose along +z in glTF's frame. Writes OUT/<name>-skin.glb:
#   skin      6,000 to 8,000 triangles in metres, true size (LITRES is its weight in water), feet on y = 0, sockets open, one hide for a sheet: cut along the throat, the
#             belly, the insides of the legs and under the tail; the head apart where the strap lies, and the ears' insides
#   collar    the strap that lay on it
#   extras    eyes: [{ at, r, look }]
import json
import math
import os
import struct
import sys
import heapq

sys.dont_write_bytecode = True
import bmesh                                                # noqa: E402
import bpy                                                  # noqa: E402
import numpy as np                                          # noqa: E402
from mathutils import Vector                                # noqa: E402
from mathutils.bvhtree import BVHTree                       # noqa: E402

unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)      # noqa: E731


def ease(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# All is worked out at Poppy's size, and grown to the dog's own at the end.
SIZE = 5.0
LEG = 0.052                                                 # metres over the ground where a leg is cut off for the sheet
HEAD, EARS = 2.0, 1.3                                       # how much closer the sheet's texels lie on the head, and inside the ears, than on the body


# What a dog's own source needs told, in metres at that size. strap: whether a face's colour (0 to 1) is the collar's. eye: half the opening's width and height.
DOGS = {
    'poppy': {'strap': lambda c: (c[:, 2] > c[:, 0] * 1.02) & (c[:, 2] > 0.22), 'eye': (0.0082, 0.0066, 0.0102), 'strap_wide': 0.0088, 'litres': 5.0,
              'flaps': (0.027, -0.112, -0.078, -0.020)},
    # eye_at: where one is from the nose's tip, for whom no dark spot tells it. belly: a lump to take off: how far either side, from and to along the body, and up to what height
    # flaps: two folds on the throat that are the tool's: how far either side, from and to behind the nose's tip, and from what depth under it down
    'ruby': {'strap': lambda c: (c[:, 0] > c[:, 1] * 1.7) & (c[:, 2] > c[:, 1] * 0.95) & (c[:, 0] > 0.22), 'eye': (0.0082, 0.0066, 0.0102), 'eye_at': (0.0248, 0.0311, -0.0596),
             'strap_wide': 0.0110, 'litres': 6.8, 'under_wide': 0.0175, 'dim': 0.80, 'belly': (0.020, -0.128, -0.030, 0.112)},
    'moose': {'strap': lambda c: (c[:, 2] > c[:, 0] * 1.15) & (c[:, 1] > c[:, 0] * 1.05), 'eye': (0.0080, 0.0062, 0.0100), 'eye_at': (0.0246, 0.0314, -0.0602),
              'strap_wide': 0.0080, 'litres': 8.2, 'dim': 0.72, 'belly': (0.026, -0.155, -0.036, 0.118)},
}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    o = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
    me = o.data
    V = np.array([o.matrix_world @ v.co for v in me.vertices])
    V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], axis=1)      # y up, as the site has it
    me.calc_loop_triangles()
    T, L = np.array([t.vertices[:] for t in me.loop_triangles]), np.array([t.loops[:] for t in me.loop_triangles])
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2)[L]
    im = next(i for i in bpy.data.images if i.size[0] > 0)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[..., :3]
    _, first, one = np.unique(np.round(V * 1e5).astype(int), axis=0, return_index=True, return_inverse=True)
    T = one.ravel()[T]
    ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    return V[first], T[ok], uv[ok], px


def volume(V, T):
    return float(np.einsum('ij,ij->i', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])).sum() / 6)


def normals(V, T):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, T[:, k], f)
    return unit(N), unit(f), np.linalg.norm(f, axis=1) / 2


def edges(T):
    return np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1), axis=0)


def mean_of(V, E, n):
    s, c = np.zeros((n, V.shape[1])), np.zeros(n)
    np.add.at(s, E[:, 0], V[E[:, 1]]); np.add.at(s, E[:, 1], V[E[:, 0]])
    np.add.at(c, E.ravel(), 1)
    return s / np.maximum(c, 1)[:, None]


def smooth(V, E, much, times):
    """Taubin's: small lumps go, the size stays. much: 0 to 1 a corner."""
    for _ in range(times):
        for k in (0.50, -0.53):
            V = V + (mean_of(V, E, len(V)) - V) * (k * much)[:, None]
    return V


def mean_smooth(V, E, times):
    for _ in range(times):
        V = V + (mean_of(V, E, len(V)) - V) * 0.5
    return V


def soft(on, E, times):
    w = on.astype(float)
    for _ in range(times):
        w = 0.5 * w + 0.5 * mean_of(w[:, None], E, len(w))[:, 0]
    return np.where(w > 0.02, w, 0)


def filled(V, E, free):
    """The free corners put where a skin stretched over what is left would have them, its bend going on (biharmonic)."""
    at = np.nonzero(free)[0]
    n = len(V)
    ring = free.copy()
    for _ in range(3):
        ring[E[ring[E[:, 0]], 1]] = True
        ring[E[ring[E[:, 1]], 0]] = True
    near = np.nonzero(ring)[0]
    back = np.full(n, -1); back[near] = np.arange(len(near))
    A = np.zeros((len(near), len(near)))
    e = back[E]; e = e[(e >= 0).all(axis=1)]
    A[e[:, 0], e[:, 1]] = A[e[:, 1], e[:, 0]] = -1
    A[np.arange(len(near)), np.arange(len(near))] = -A.sum(axis=1)
    A = A.T @ A
    f, k = back[at], np.setdiff1d(np.arange(len(near)), back[at])
    V = V.copy()
    V[at] = np.linalg.solve(A[np.ix_(f, f)] + 1e-9 * np.eye(len(f)), -A[np.ix_(f, k)] @ V[near[k]])
    return V


def thinned(V, T, dear, tris):
    """Fewer triangles by collapsing edges, dear (0 to 1 a corner) kept closer."""
    me = bpy.data.meshes.new('thin')
    me.from_pydata(V.tolist(), [], T.tolist())
    o = bpy.data.objects.new('thin', me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    g = o.vertex_groups.new(name='dear')
    for i, w in enumerate(1 - np.clip(dear, 0, 1)):
        g.add([i], float(w), 'REPLACE')
    m = o.modifiers.new('d', 'DECIMATE')
    m.ratio, m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = tris / len(T), 'dear', 1.0, True
    d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    d.calc_loop_triangles()
    V, T = np.array([v.co[:] for v in d.vertices]), np.array([t.vertices[:] for t in d.loop_triangles])
    bpy.data.objects.remove(o)
    return V, T


def tidied(V, T, times=6, taken=frozenset()):
    """The slivers out of it: an edge between two triangles turned the other way where that makes the worse of them better and leaves the surface where it is.
    taken: edges there are already, outside T."""
    fit = lambda a, b, c: 4 * math.sqrt(3) * np.linalg.norm(np.cross(b - a, c - a)) / 2 / max(((b - a) ** 2).sum() + ((c - b) ** 2).sum() + ((a - c) ** 2).sum(), 1e-18)      # noqa: E731
    T = [tuple(t) for t in T.tolist()]
    for _ in range(times):
        at, done, turned = {}, set(), 0
        for i, t in enumerate(T):
            for k in range(3):
                at[(t[k], t[(k + 1) % 3])] = i
        for (a, b), i in list(at.items()):
            j = at.get((b, a))
            if j is None or a > b or i in done or j in done:
                continue
            c, d = next(v for v in T[i] if v not in (a, b)), next(v for v in T[j] if v not in (a, b))
            if (c, d) in at or (d, c) in at or (min(c, d), max(c, d)) in taken:
                continue
            A, B, C, D = V[a], V[b], V[c], V[d]
            was, now = min(fit(A, B, C), fit(B, A, D)), min(fit(A, D, C), fit(D, B, C))
            n1, n2, m1, m2 = np.cross(B - A, C - A), np.cross(A - B, D - B), np.cross(D - A, C - A), np.cross(B - D, C - D)
            flat = unit(n1) @ unit(n2) > (0.80 if was > 0.12 else 0.3)
            if now > was * 1.15 and flat and m1 @ (n1 + n2) > 0 and m2 @ (n1 + n2) > 0:
                T[i], T[j] = (a, d, c), (d, b, c)
                done |= {i, j}
                turned += 1
                for e in ((a, b), (b, a)):
                    at.pop(e, None)
        if not turned:
            break
    return np.array(T)


def tree(V, T):
    return BVHTree.FromPolygons(V.tolist(), T.tolist())


def onto(bvh, P):
    return np.array([bvh.find_nearest(Vector(p))[0][:] for p in P])


def loop_of(T):
    """The open edges as rings of corners, each in its order."""
    half = {(a, b) for t in T.tolist() for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
    after = {b: a for a, b in half if (b, a) not in half}
    out = []
    while after:
        a = next(iter(after))
        ring = [a]
        while after.get(ring[-1]) is not None:
            b = after.pop(ring[-1])
            if b == ring[0]:
                break
            ring.append(b)
        out.append(ring)
    return out


def bridged(outer, inner, V):
    """Triangles between two rings that run the same way round: outer the hole's edge, inner the new one."""
    a, b = list(outer), list(inner)
    s = int(np.argmin([np.linalg.norm(V[a[0]] - V[j]) for j in b]))
    b = b[s:] + b[:s]
    out, i, j = [], 0, 0
    while i < len(a) or j < len(b):
        ni, nj = a[(i + 1) % len(a)], b[(j + 1) % len(b)]
        go = j >= len(b) or (i < len(a) and np.linalg.norm(V[ni] - V[b[j % len(b)]]) <= np.linalg.norm(V[nj] - V[a[i % len(a)]]))
        if go:
            out.append((a[i % len(a)], ni, b[j % len(b)])); i += 1
        else:
            out.append((a[i % len(a)], nj, b[j % len(b)])); j += 1
    return out


def socketed(V, T, bvh, at, look, wide, high):
    """An eye's opening cut in the skin: an almond, its edge on the skin, a lid's thickness in and a pouch behind it."""
    x = unit(np.cross([0, 1, 0], look)); y = np.cross(look, x)
    q = V - at
    u, v, w = q @ x, q @ y, q @ look
    inside = lambda k: ((u / (wide * k)) ** 2 + (v / (high * k)) ** 2 < 1) & (w > -0.016)      # noqa: E731
    T = T[~inside(1.22)[T].any(axis=1)]
    rings = [r for r in loop_of(T) if np.linalg.norm(V[r].mean(axis=0) - at) < 0.012]
    assert len(rings) == 1, 'the socket is %d holes' % len(rings)
    n = 18
    a = np.arange(n) * 2 * math.pi / n
    almond = np.stack([np.cos(a) * wide, np.sin(a) * high * (1 - 0.22 * np.cos(a) ** 4)], axis=1)
    rim = onto(bvh, at + almond[:, :1] * x + almond[:, 1:] * y + look * 0.001)
    lay = [rim, rim - look * 0.0010 + (at - rim - ((at - rim) @ look)[:, None] * look) * 0.03, rim - look * 0.0045 + (rim - at - ((rim - at) @ look)[:, None] * look) * 0.10]
    base = len(V)
    V = np.concatenate([V, *lay])
    new = [list(range(base + k * n, base + (k + 1) * n)) for k in range(3)]
    ring = rings[0]
    turn = lambda r: np.cross(V[r] - at, np.roll(V[r], -1, axis=0) - at).sum(axis=0) @ look      # noqa: E731
    if turn(new[0]) * turn(ring) < 0:
        new = [r[::-1] for r in new]
    more = bridged(ring, new[0], V) + bridged(new[0], new[1], V) + bridged(new[1], new[2], V)
    more = np.array(more)
    f = np.cross(V[more[:, 1]] - V[more[:, 0]], V[more[:, 2]] - V[more[:, 0]])
    first = len(ring) + n
    if (f[:first] @ look).sum() < 0:
        more = more[:, ::-1]
    return V, np.concatenate([T, more])


# -- welds: where the source has grown together what only touched, an ear and the cheek under it, there is a ring in the skin

def rings_of(V, T, root):
    """Closed ways from root that cut no piece out of the skin, two for each ring in it."""
    E = edges(T)
    l = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
    near = [[] for _ in V]
    for k, ((i, j), c) in enumerate(zip(E.tolist(), l.tolist())):
        near[i].append((j, c, k)); near[j].append((i, c, k))
    best, come, heap = {root: 0.0}, {root: (None, None)}, [(0.0, root)]
    while heap:
        d, i = heapq.heappop(heap)
        if d > best[i]:
            continue
        for j, c, k in near[i]:
            if d + c < best.get(j, 9.0):
                best[j], come[j] = d + c, (i, k)
                heapq.heappush(heap, (d + c, j))
    used = {k for _, k in come.values() if k is not None}
    number = {e: k for k, e in enumerate(map(tuple, E.tolist()))}
    faces = {}
    for f, t in enumerate(T.tolist()):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            faces.setdefault(number[(min(a, b), max(a, b))], []).append(f)
    top = list(range(len(T)))

    def head(a):
        while top[a] != a:
            top[a] = top[top[a]]
            a = top[a]
        return a
    out = []
    for k in sorted((k for k in faces if k not in used), key=lambda k: -(best[E[k, 0]] + best[E[k, 1]] + l[k])):      # the longest go into the other tree first
        a, b = head(faces[k][0]), head(faces[k][-1])
        if a != b:
            top[a] = b
            continue
        way_ = []
        for i in E[k].tolist():
            p = [i]
            while come[p[-1]][0] is not None:
                p.append(come[p[-1]][0])
            way_.append(p[::-1])
        a, b = way_
        n = 0
        while n + 1 < min(len(a), len(b)) and a[n + 1] == b[n + 1]:
            n += 1
        loop = a[n:] + b[n + 1:][::-1]
        out.append((float(np.linalg.norm(V[loop] - V[np.roll(loop, -1)], axis=1).sum()), loop))
    return sorted(out, key=lambda o: o[0])


def unwelded(V, T):
    """The rings cut through where they are thinnest, and both ends closed."""
    while True:
        E = edges(T)
        g = 1 - (len(np.unique(T)) - len(E) + len(T)) // 2
        if g <= 0:
            return V, T
        bvh = tree(V, T)

        def solid(loop):
            """Whether the middle of a way round is in the flesh: then it goes round a weld, and not round the gap beside it."""
            p = Vector(V[loop].mean(axis=0))
            n = 0
            for d in ((0.31, 0.92, 0.23), (-0.62, 0.17, 0.77), (0.12, -0.33, -0.94)):
                d, o, hits = Vector(d).normalized(), p.copy(), 0
                while hits < 40:
                    h = bvh.ray_cast(o, d)
                    if h[0] is None:
                        break
                    hits, o = hits + 1, h[0] + d * 1e-6
                n += hits % 2
            return n >= 2
        found, seeds = {}, [int(V[:, 1].argmax())]
        for turn in range(4):
            more = []
            for s in seeds:
                for l, loop in rings_of(V, T, s):
                    found[frozenset(loop)] = (l, loop)
                    more.append((l, loop))
            pick = sorted(more, key=lambda o: o[0])[:6]
            seeds = sorted({v for _, loop in pick for v in loop[::max(1, len(loop) // 5)]})[:26]
        welds = sorted((o for o in found.values() if solid(o[1])), key=lambda o: o[0])
        l, loop = welds[0]
        print('WELD %.0f mm round, at %s; %d rings' % (l * 1000, V[loop].mean(axis=0).round(3), g))
        # cut: the faces to its left keep its corners, those to its right get their own
        after = dict(zip(loop, loop[1:] + loop[:1]))
        at = {}
        for f, t in enumerate(T.tolist()):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                at[(a, b)] = f
        wall = {(a, b) for a, b in after.items()} | {(b, a) for a, b in after.items()}
        ring = set(loop)
        right, st = set(), [at[(b, a)] for a, b in after.items()]
        while st:
            f = st.pop()
            if f in right:
                continue
            right.add(f)
            t = T[f].tolist()
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                if (a, b) not in wall and (a in ring or b in ring):
                    st.append(at[(b, a)])
        twin = {v: len(V) + i for i, v in enumerate(loop)}
        V = np.concatenate([V, V[loop]])
        T = T.copy()
        for f in right:
            T[f] = [twin.get(v, v) for v in T[f].tolist()]
        mid = V[loop].mean(axis=0)
        V = np.concatenate([V, [mid, mid]])
        m1, m2 = len(V) - 2, len(V) - 1
        T = np.concatenate([T, [(b, a, m1) for a, b in after.items()], [(twin[a], twin[b], m2) for a, b in after.items()]])


# -- the sheet

def way(V, E, cost, a, b):
    """The cheapest way along edges from corner a to any of b."""
    near = [[] for _ in V]
    for (i, j), c in zip(E.tolist(), cost.tolist()):
        near[i].append((j, c)); near[j].append((i, c))
    b = set(b)
    best, come, heap = {a: 0.0}, {}, [(0.0, a)]
    while heap:
        d, i = heapq.heappop(heap)
        if i in b:
            out = [i]
            while out[-1] != a:
                out.append(come[out[-1]])
            return out[::-1]
        if d > best[i]:
            continue
        for j, c in near[i]:
            if d + c < best.get(j, 1e9):
                best[j], come[j] = d + c, i
                heapq.heappush(heap, (d + c, j))
    raise ValueError('no way')


def eared(V, T, F, bvh, box, s, out=np.array([1.0, 0, 0])):
    """The ears: what is thin and hangs off the head, in the box, on side s; out: to the left of the head. Gives (0 for the rest, 1 for the side toward the head, 2 for the other), what is an ear, and the edges' faces."""
    m = V[T].mean(axis=1)
    thin = np.zeros(len(T), dtype=bool)
    for i in np.nonzero(box)[0]:
        hit = bvh.ray_cast(Vector(m[i] - F[i] * 0.0008), Vector(-F[i]), 0.020)
        thin[i] = hit[0] is not None and F[hit[2]] @ F[i] < -0.2
    by = {}
    for i, t in enumerate(T.tolist()):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            by.setdefault((min(a, b), max(a, b)), []).append(i)
    pairs = np.array([v for v in by.values() if len(v) == 2])

    def settled(on, times):
        for _ in range(times):
            k = np.zeros(len(T))
            np.add.at(k, pairs[:, 0], on[pairs[:, 1]]); np.add.at(k, pairs[:, 1], on[pairs[:, 0]])
            on = np.where(k >= 2, True, np.where(k <= 1, False, on)) & box
        return on
    thin = settled(thin, 6)
    link = {}
    for a, b in pairs.tolist():
        link.setdefault(a, []).append(b); link.setdefault(b, []).append(a)

    def patches(on):
        left, out = set(np.nonzero(on)[0].tolist()), []
        while left:
            st = [left.pop()]
            got = list(st)
            while st:
                for j in link.get(st.pop(), []):
                    if j in left:
                        left.discard(j); st.append(j); got.append(j)
            out.append(got)
        return sorted(out, key=len)

    def whole(on, few):
        """The largest patch of it, with no small holes."""
        out = np.zeros(len(T), dtype=bool)
        got = patches(on)
        if got:
            out[got[-1]] = True
        for p in patches(~out):
            if len(p) < few:
                out[p] = True
        return out
    kind = np.zeros(len(T), dtype=int)                      # 0 the rest, 1 inside an ear, 2 the other side of it
    for side in (-1, 1):
        ear = whole(thin & (s == side), 60)
        at_ = m[ear].mean(axis=0)
        flat = np.linalg.svd(m[ear] - at_, full_matrices=False)[2][2]
        flat = flat * np.sign(flat @ out) * -side           # toward the head
        face = F @ flat
        for _ in range(3):                                  # which way it looks, as a whole and not triangle by triangle
            k = np.zeros(len(T)); c_ = np.zeros(len(T))
            np.add.at(k, pairs[:, 0], face[pairs[:, 1]]); np.add.at(k, pairs[:, 1], face[pairs[:, 0]]); np.add.at(c_, pairs.ravel(), 1)
            face = 0.5 * face + 0.5 * k / np.maximum(c_, 1)
        inner = whole(ear & (face > 0.05), 40) & ear
        outer = whole(ear & ~inner, 40) & ear & ~inner
        kind[inner], kind[outer] = 1, 2
        for p in patches(ear & (kind == 0)):                # what is left over goes to what it touches most
            to = [kind[j] for i in p for j in link.get(i, []) if j not in p]
            kind[p] = np.bincount(to, minlength=3).argmax() if to else 0
        print('EAR', side, 'inside', int(((kind == 1) & (s == side)).sum()), 'outside', int(((kind == 2) & (s == side)).sum()))
    return kind, thin | (kind > 0), by


def hide(V, T, N, F, marks):
    """The edges the skin is cut along: the throat, the belly and under the tail; up the inside of each leg to it, and round each leg; each ear at its root and along its rim."""
    E = edges(T)
    d = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
    mid, n = V[E].mean(axis=1), unit(N[E].mean(axis=1))
    at = lambda p: int(np.linalg.norm(V - p, axis=1).argmin())      # noqa: E731
    cut = set()
    bvh = tree(V, T)

    def add(path):
        for i, j in zip(path, path[1:]):
            cut.add((min(i, j), max(i, j)))
        return path
    down = np.maximum(0, n @ unit(np.array([0, 0.9, -0.35])))
    middle = d * (1 + (np.abs(mid[:, 0]) / 0.0025) ** 1.5 + 14 * down)
    spine = []
    for a, b in zip(marks['under'], marks['under'][1:]):
        spine += add(way(V, E, middle, at(a), [at(b)]))
    c, up = marks['ring']                                   # under the strap, all the way round
    round_ = d * (1 + (np.abs((mid - c) @ up) / 0.0015) ** 1.5)
    x = unit(np.cross(up, [1.0, 0, 0]))
    ring = [min((j for j in range(len(V)) if abs((V[j] - c) @ up) < 0.006 and np.linalg.norm(V[j] - c) < 0.075), key=lambda j: -(unit(V[j] - c) @ w)) for w in (x, [1.0, 0, 0], -x, [-1.0, 0, 0])]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        add(way(V, E, round_, a, [b]))
    behind = np.maximum(0, -(n @ unit(np.array([0, -0.3, 1.0]))))
    tail = d * (1 + (np.abs(mid[:, 0]) / 0.003) ** 1.5 + 14 * behind)
    spine += add(way(V, E, tail, at(marks['under'][-1]), [at(marks['tail'])]))
    for p in marks['soles']:
        s = np.sign(p[0])
        inner = d * (1 + 9 * np.maximum(0, n[:, 0] * s + 0.55) ** 2 * 4)
        add(way(V, E, inner, at(p), spine))
    for p in marks['legs']:                                 # and round each leg, so that the sheet can be filled
        level = d * (1 + (np.abs(mid[:, 1] - p[1]) / 0.005) ** 1.5)
        hits = [bvh.ray_cast(Vector(p), Vector(w), 0.06)[0] for w in ((1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1))]
        ring_ = [at(np.array(h)) for h in hits]
        for a, b in zip(ring_, ring_[1:] + ring_[:1]):
            add(way(V, E, level, a, [b]))
    kind, thin, by = eared(V, T, F, bvh, marks['ears'](V[T].mean(axis=1)), np.sign(V[T].mean(axis=1)[:, 0]))
    for e, v in by.items():
        if len(v) == 2 and kind[v[0]] != kind[v[1]]:
            cut.add(e)
    near = {j for e, v in by.items() if len(v) == 2 and kind[v[0]] != kind[v[1]] for j in e}
    for side, a in ((1, ring[1]), (-1, ring[3])):           # and from under each ear down to the strap, so the head can open
        add(way(V, E, d, a, [j for j in near if V[j, 0] * side > 0]))
    return cut, kind == 1, thin


def unwrapped(V, T, cut):
    me = bpy.data.meshes.new('hide')
    me.from_pydata(V.tolist(), [], T.tolist())
    for e in me.edges:
        e.use_seam = (min(e.vertices), max(e.vertices)) in cut
    o = bpy.data.objects.new('hide', me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    tried = []
    for how in ({'method': 'MINIMUM_STRETCH', 'iterations': 60, 'no_flip': True}, {'method': 'MINIMUM_STRETCH', 'iterations': 60, 'no_flip': False}, {'method': 'ANGLE_BASED'}, {'method': 'CONFORMAL'}):
        for fill in (True, False):
            for relax in (0, 300):
                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_all(action='SELECT')
                bpy.ops.uv.unwrap(fill_holes=fill, margin=0.0, **how)
                if relax:
                    bpy.ops.uv.select_all(action='SELECT')
                    bpy.ops.uv.minimize_stretch(fill_holes=fill, blend=0.0, iterations=relax)
                bpy.ops.object.mode_set(mode='OBJECT')
                uv = np.zeros(len(me.loops) * 2)
                me.uv_layers.active.data.foreach_get('uv', uv)
                tried.append(uv.reshape(-1, 3, 2))
    bpy.data.objects.remove(o)
    # each piece from the way that left it truest: no triangle turned over, none on another
    of, out = pieces(T, tried[0]), tried[0].copy()
    for i in range(of.max() + 1):
        m = of == i
        marks = [untrue(V, T[m], uv[m]) for uv in tried]
        k = int(np.argmin(marks))
        out[m] = tried[k][m]
        print('PIECE %d of %d triangles: way %d, %.3f (the others %s)' % (i, m.sum(), k, marks[k], ' '.join('%.2f' % v for v in marks)))
    for i in range(of.max() + 1):
        out[of == i] = parted(out[of == i], 'piece %d' % i)
    return out


def parted(uv, name, n=1600, gap=1.5):
    """A piece whose edges lie a little on each other: those edges pushed apart, what is round them going along."""
    lo, size = uv.reshape(-1, 2).min(axis=0), np.ptp(uv.reshape(-1, 2), axis=0).max()
    key = np.round((uv - lo) / size * 1e6).astype(int).reshape(-1, 2)
    P, C = np.unique(key, axis=0, return_inverse=True)
    P, C = P / 1e6 * n, C.reshape(-1, 3)
    E = edges(C)
    first = 0
    for turn in range(80):
        own, hits = {}, []
        for t, c in enumerate(C):
            p = P[c]
            a, b = np.floor(p.min(axis=0)).astype(int), np.ceil(p.max(axis=0)).astype(int)
            gy, gx = np.mgrid[a[1]:b[1] + 1, a[0]:b[0] + 1]
            s = np.stack([(p[(k + 1) % 3, 0] - p[k, 0]) * (gy + 0.37 - p[k, 1]) - (p[(k + 1) % 3, 1] - p[k, 1]) * (gx + 0.41 - p[k, 0]) for k in range(3)])
            m = (s > 1e-6).all(axis=0) | (s < -1e-6).all(axis=0)
            for q in zip(gy[m].tolist(), gx[m].tolist()):
                if q in own:
                    hits.append((own[q], t))
                own[q] = t
        first = first or len(hits)
        if not hits:
            break
        # the two sides: what hangs together among the triangles that lie on each other
        bad = sorted({t for h in hits for t in h})
        side, groups = {}, []
        for t in bad:
            if t in side:
                continue
            st, side[t] = [t], len(groups)
            got = [t]
            while st:
                a = set(C[st.pop()].tolist())
                for u in bad:
                    if u not in side and len(a & set(C[u].tolist())) > 1:
                        side[u] = len(groups); st.append(u); got.append(u)
            groups.append(got)
        push = np.zeros_like(P)
        for a, b in {tuple(sorted((side[x], side[y]))) for x, y in hits}:
            if a == b:
                continue
            way_ = unit(P[C[groups[a]]].mean(axis=(0, 1)) - P[C[groups[b]]].mean(axis=(0, 1)))
            for g, s in ((a, 1), (b, -1)):
                w = np.zeros(len(P)); w[C[groups[g]].ravel()] = 1
                for _ in range(14):
                    w = np.maximum(w * (w >= 1), 0.5 * w + 0.5 * mean_of(w[:, None], E, len(P))[:, 0])
                push += s * gap * w[:, None] * way_
        P = P + push
    print('PARTED %s: %d spots lay on others, %d turns' % (name, first, turn))
    return P[C] / n * size + lo


def pieces(T, uv):
    top = {}

    def root(a):
        while top.setdefault(a, a) != a:
            top[a] = top[top[a]]
            a = top[a]
        return a
    keys = [[(a, *b) for a, b in zip(t, u)] for t, u in zip(T.tolist(), np.round(uv * 1e6).astype(int).tolist())]
    for k in keys:
        top[root(k[0])] = root(k[1]); top[root(k[1])] = root(k[2])
    names = {}
    return np.array([names.setdefault(root(k[0]), len(names)) for k in keys])


def stretch(V, T, uv):
    """Of each triangle on the sheet: the most and the least that it is stretched, at the piece's own scale, and whether it is turned over."""
    e1, e2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
    X = unit(e1)
    x2 = (e2 * X).sum(1)
    y2 = np.linalg.norm(e2 - x2[:, None] * X, axis=1)
    a, b, l1 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0], np.linalg.norm(e1, axis=1)
    cx = a / np.maximum(l1, 1e-9)[:, None]
    cy = (b - cx * x2[:, None]) / np.maximum(y2, 1e-9)[:, None]
    J = np.stack([cx, cy], axis=2)
    area, det = l1 * y2 / 2, np.linalg.det(J)
    k = math.sqrt(area.sum() / max((np.abs(det) * area).sum(), 1e-12))
    S = np.linalg.svd(J, compute_uv=False) * k
    return S, det < 0, area


def untrue(V, T, uv):
    S, over, area = stretch(V, T, uv)
    S = np.maximum(S, 1e-3)
    turned = min(over.sum(), (~over).sum())
    return float((area * (S ** 2 + S ** -2).sum(axis=1) / 4).sum() / area.sum()) + 0.5 * turned + 40 * overlap(uv)


def overlap(uv, n=700):
    """The share of the piece where one part of it lies on another."""
    lo = uv.reshape(-1, 2).min(axis=0)
    q = (uv - lo) / np.ptp(uv.reshape(-1, 2), axis=0).max() * (n - 1)
    hits = np.zeros((n, n), dtype=np.int16)
    for p in q:
        a, b = np.floor(p.min(axis=0)).astype(int), np.ceil(p.max(axis=0)).astype(int)
        gy, gx = np.mgrid[a[1]:min(b[1] + 1, n), a[0]:min(b[0] + 1, n)]
        c = np.stack([(p[(i + 1) % 3, 0] - p[i, 0]) * (gy + 0.37 - p[i, 1]) - (p[(i + 1) % 3, 1] - p[i, 1]) * (gx + 0.41 - p[i, 0]) for i in range(3)])
        hits[a[1]:min(b[1] + 1, n), a[0]:min(b[0] + 1, n)] += ((c > 0).all(axis=0) | (c < 0).all(axis=0))
    return float((hits > 1).sum() / max((hits > 0).sum(), 1))


def grown(m, r):
    """A mask, r cells wider all round."""
    out = m.copy()
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    ok = x * x + y * y <= (r + 0.3) ** 2
    h, w = m.shape
    for dy, dx in zip(y[ok].tolist(), x[ok].tolist()):
        out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] |= m[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


SPOTS = np.array([(i / 12, j / 12, 1 - (i + j) / 12) for i in range(13) for j in range(13 - i)])


def nested(shapes, k, sheet, pad, cells=256, turns=24, names=None, known=None):
    """Each shape (triangles, in metres of its own) laid by its real outline as low as it goes, k sheets to a metre. Gives [(turn, shift)], or None where they do not go in.
    known: the outlines there are already at this k, by names."""
    r = max(1, math.ceil(pad / 2 / (sheet / cells)))
    full, f, out = np.zeros((cells, cells)), 2 * cells, []
    known = {} if known is None else known
    for i_, q in enumerate(shapes):
        best = None
        there = np.fft.rfft2(full, (f, f))
        for a in range(turns):
            key = (names[i_] if names else i_, a)
            if key not in known:
                c, s = math.cos(a * 2 * math.pi / turns), math.sin(a * 2 * math.pi / turns)
                R = np.array([[c, -s], [s, c]])
                p = q @ R * k * cells
                lo = p.reshape(-1, 2).min(axis=0)
                at = (SPOTS @ (p - lo)).reshape(-1, 2).astype(int)
                w, h = at.max(axis=0) + 1 + 2 * r
                m = None
                if w <= cells and h <= cells:
                    m = np.zeros((h, w), dtype=bool)
                    m[at[:, 1] + r, at[:, 0] + r] = True
                    m = grown(m, r)
                known[key] = (m, R, lo)
            m, R, lo = known[key]
            if m is None:
                continue
            h, w = m.shape
            hit = np.fft.irfft2(there * np.conj(np.fft.rfft2(m.astype(float), (f, f))), (f, f))[:cells - h + 1, :cells - w + 1]
            free = np.argwhere(hit < 0.5)
            if len(free):
                mark = (free[:, 0] + h) * cells + free[:, 1]
                i = mark.argmin()
                if best is None or mark[i] < best[0]:
                    best = (mark[i], free[i], m, R, lo)
        if best is None:
            return None
        _, (y, x), m, R, lo = best
        full[y:y + m.shape[0], x:x + m.shape[1]] += m
        out.append((R, (np.array([x, y]) + r - lo) / cells))
    return out


def packed(V, T, uv, dense, sheet=1024, pad=10, orders=30):
    """Every piece laid by its outline, dense(its triangles) times as large as the plainest. Gives (uv, metres the sheet is wide where dense is 1, the piece of each triangle)."""
    of = pieces(T, uv)
    real = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
    a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    drawn = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
    masks = [of == i for i in range(of.max() + 1)]
    shapes = [uv[m] * math.sqrt(real[m].sum() / drawn[m].sum()) * dense(m) for m in masks]
    spare = np.array([[[0, 0], [1, 0], [1, 1]], [[0, 0], [1, 1], [0, 1]]]) * 48 / sheet      # a square for the strap's leather (dog_pack.py)
    size = [np.prod(np.ptp(q.reshape(-1, 2), axis=0)) for q in shapes]
    luck, best, known = np.random.default_rng(4), (0.0, None, None), {}
    for turn in range(orders):
        order = sorted(range(len(shapes)), key=lambda i: -size[i] * (luck.uniform(0.35, 1.6) if turn else 1.0))

        def lay(k):
            if known.get('k') != k:
                known.clear()
                known['k'] = k
            return nested([shapes[i] for i in order] + [spare / k], k, sheet, pad, names=[*order, -1], known=known)      # noqa: B023
        lo, hi = best[0] * 1.004 or 0.3, 3.0
        got = lay(lo)
        if got is None:
            continue
        while hi / lo > 1.004:
            mid = min((lo + hi) / 2, lo * 1.25)
            it = lay(mid)
            lo, hi, got = (mid, hi, it) if it else (lo, mid, got)
        best = (lo, order, got)
    k, order, got = best
    uv = uv.copy()
    for i, (R, by) in zip(order, got):
        uv[masks[i]] = shapes[i] @ R * k + by
    return uv, 1 / k, of


def strapped(V, T, ring_at, ring_n, wide, thick=0.0016, n=40):
    """The collar: a flat strap round the neck where the plane cuts it. Gives (corners, triangles)."""
    bvh = tree(V, T)
    x = unit(np.cross(ring_n, [0, 0, 1.0])); y = np.cross(ring_n, x)
    rows = []
    for k in range(n):
        a = k * 2 * math.pi / n
        out = x * math.cos(a) + y * math.sin(a)
        r = []
        for s in (-1, 1):
            hit = bvh.ray_cast(Vector(ring_at + ring_n * s * wide / 2), Vector(out), 0.2)[0]
            r.append(np.array(hit) if hit else ring_at + out * 0.03)
        rows.append((r, out))
    P = []
    for (r, out) in rows:
        P += [r[0] + out * 0.0004, r[0] + out * (0.0004 + thick), r[1] + out * (0.0004 + thick), r[1] + out * 0.0004]
    P = np.array(P).reshape(n, 4, 3)
    for _ in range(3):
        P = 0.5 * P + 0.25 * (np.roll(P, 1, axis=0) + np.roll(P, -1, axis=0))
    P += np.stack([unit(P.mean(axis=1) - P.mean(axis=(0, 1)))] * 4, axis=1) * 0.0006
    T_ = []
    for k in range(n):
        for j in range(4):
            a, b, c, d = k * 4 + j, k * 4 + (j + 1) % 4, ((k + 1) % n) * 4 + (j + 1) % 4, ((k + 1) % n) * 4 + j
            T_ += [(a, b, c), (a, c, d)]
    P, T_ = P.reshape(-1, 3), np.array(T_)
    return P, T_ if volume(P - P.mean(axis=0), T_) > 0 else T_[:, ::-1]


def put_glb(path, nodes, extras):
    """nodes: {name: {attribute: array, 'indices': array}}."""
    blob, views, access, meshes = b'', [], [], []
    kinds = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}
    comps = {'f': 5126, 'H': 5123, 'I': 5125, 'B': 5121, 'b': 5120}

    def put(a, target):
        nonlocal blob
        a = np.ascontiguousarray(a)
        blob += b'\0' * (-len(blob) % 4)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, 'target': target})
        blob += a.tobytes()
        one = {'bufferView': len(views) - 1, 'componentType': comps[a.dtype.char], 'count': len(a), 'type': kinds[1 if a.ndim == 1 else a.shape[1]]}
        if a.dtype.char == 'f':
            one.update(min=np.atleast_1d(a.min(axis=0)).tolist(), max=np.atleast_1d(a.max(axis=0)).tolist())
        access.append(one)
        return len(access) - 1
    for name, parts in nodes.items():
        meshes.append({'name': name, 'primitives': [{'attributes': {k: put(v, 34962) for k, v in parts.items() if k != 'indices'}, 'indices': put(parts['indices'].astype(np.uint32).ravel(), 34963)}]})
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes))), 'extras': extras}], 'nodes': [{'mesh': i, 'name': k} for i, k in enumerate(nodes)], 'meshes': meshes, 'accessors': access, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    head = json.dumps(doc, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    blob += b'\0' * (-len(blob) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(head) + len(blob)) + struct.pack('<II', len(head), 0x4E4F534A) + head + struct.pack('<II', len(blob), 0x004E4942) + blob)


def stood(V, T):
    """A source at SIZE litres, in the middle and on all four feet. Gives (corners, how much it was scaled)."""
    k = (SIZE / 1000 / volume(V, T)) ** (1 / 3)
    V = V * k
    V[:, 1] -= V[:, 1].min()
    V[:, 0] -= (V[:, 0].min() + V[:, 0].max()) / 2
    toes = [V[(V[:, 2] > 0) == front] for front in (True, False)]
    toes = [f[f[:, 1].argmin()] for f in toes]
    lean = math.atan2(toes[0][1] - toes[1][1], toes[0][2] - toes[1][2])
    if abs(lean) > 0.012:
        c, s = math.cos(lean), math.sin(lean)
        V = V @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
        V[:, 1] -= V[:, 1].min()
        print('LEVELLED by %.1f degrees' % math.degrees(lean))
    return V, k


def main(name, source, litres, out):
    own = DOGS[name]
    V, T, uv, px = load(source)
    big = (litres / SIZE) ** (1 / 3)
    V, k = stood(V, T)
    print('SIZE %.3f m long, %.3f high, %.3f wide, scale %.4f, %.2f litres' % (np.ptp(V[:, 2]), np.ptp(V[:, 1]), np.ptp(V[:, 0]), k, volume(V, T) * 1000))
    h, w = px.shape[:2]
    spots = np.concatenate([uv.mean(axis=1, keepdims=True), 0.5 * uv + 0.5 * uv.mean(axis=1, keepdims=True)], axis=1)
    tone = px[(spots[..., 1] * h).astype(int).clip(0, h - 1), (spots[..., 0] * w).astype(int).clip(0, w - 1)].mean(axis=1)
    V, T = unwelded(V, T)
    tone = np.concatenate([tone, np.tile(tone.mean(axis=0), (len(T) - len(tone), 1))])
    mid = V[T].mean(axis=1)
    nose = V[V[:, 2].argmax()]
    E = edges(T)
    N, F, area = normals(V, T)

    # the eyes: the dark spot on each side of the face
    eyes = []
    wide, high, ball = own['eye']
    for s in (-1, 1):
        lit = tone.mean(axis=1)
        at = np.array([s * 0.024, nose[1] + 0.0290, nose[2] - 0.0715])
        for reach in (0.013, 0.011, 0.010, 0.010):
            m2 = np.linalg.norm(mid - at, axis=1) < reach
            at = np.average(mid[m2], axis=0, weights=area[m2] * np.exp(-((lit[m2] - lit[m2].min()) / 0.07) ** 2))
        if 'eye_at' in own:
            at = mid[np.linalg.norm(mid - (nose * [0, 1, 1] + np.array(own['eye_at']) * [s, 1, 1]), axis=1).argmin()]
        look = unit(N[np.linalg.norm(V - at, axis=1) < 0.010].mean(axis=0))
        eyes.append((at, look))
        print('EYE', 'LR'[s < 0], at.round(4), look.round(2), int(m2.sum()))
    # one face: both eyes where the middle of the two is
    mir = np.array([-1, 1, 1])
    at = (eyes[1][0] + eyes[0][0] * mir) / 2
    look = unit(eyes[1][1] + eyes[0][1] * mir)

    # the strap: its plane, then the skin under it as if it had not been there
    band = own['strap'](tone) & (mid[:, 2] < nose[2] - 0.07) & (mid[:, 2] > 0) & (mid[:, 1] > 0.13) & (np.abs(mid[:, 0]) < 0.06)
    c = np.median(mid[band], axis=0)
    for _ in range(6):
        P = mid[band]
        _, _, R = np.linalg.svd(P - c, full_matrices=False)
        n = R[2] * np.sign(R[2][1])
        band = band & (np.abs((mid - c) @ n) < 0.010)
        c = np.average(mid[band], axis=0, weights=area[band])
    q = (V - c) @ n
    r = np.linalg.norm(V - c - q[:, None] * n, axis=1)
    print('STRAP', int(band.sum()), 'faces at', c.round(3), 'way', n.round(2))
    under = (np.abs(q) < own.get('under_wide', own['strap_wide'] * 0.95)) & (r < 0.075)
    V = filled(V, E, under)
    V = smooth(V, E, np.where(under, 1.0, 0.0), 4)
    # lumps that are the tool's: two flaps on the throat, the painted eyes' balls, where the strap pushed the skin up at the withers
    if 'flaps' in own:
        half, back, front, under_ = own['flaps']
        at_ = V - nose
        lump = (np.abs(V[:, 0]) < half) & (at_[:, 2] > back) & (at_[:, 2] < front) & (at_[:, 1] < under_) & ((V - c) @ n > 0.010)
        V = filled(V, E, lump)
        print('FLAPS', int(lump.sum()), 'corners')
    for s in (-1, 1):
        V = filled(V, E, np.linalg.norm(V - at * [s, 1, 1], axis=1) < 0.0085)
        V = V + (mean_smooth(V, E, 5) - V) * soft(np.linalg.norm(V - at * [s, 1, 1], axis=1) < 0.013, E, 2)[:, None]
    shape = V.copy()                                                # from here on the head stays where it is: that is the dog's likeness
    N = normals(V, T)[0]
    x, y, z = V.T
    q = (V - c) @ n
    flank = (np.abs(x) > 0.020) & (z < -0.045) & (z > -0.165) & (y > 0.095) & (y < 0.165)
    withers = (np.abs(x) < 0.040) & (q < 0) & (np.linalg.norm(V[:, 1:] - V[np.where((np.abs(x) < 0.01) & (N[:, 1] > 0.5) & (q < -0.006) & (z < c[2]), z, -9).argmax()][1:], axis=1) < 0.026) & (N[:, 1] > 0.1)
    for lump, times in ((withers, 40), (flank, 14)):
        V = V + (mean_smooth(V, E, times) - V) * soft(lump, E, 4)[:, None]

    if 'belly' in own:                                              # as a dog has it that is clothed in the town
        half, back, front, under_ = own['belly']
        N = normals(V, T)[0]
        lump = (np.abs(V[:, 0]) < half) & (V[:, 2] > back) & (V[:, 2] < front) & (V[:, 1] < under_) & (V[:, 1] > 0.05)
        V = filled(V, E, lump)
        V = V + (mean_smooth(V, E, 12) - V) * soft(lump, E, 4)[:, None]
        print('BELLY', int(lump.sum()), 'corners')
    # the weave and the lumps out of it, less where there is something to lose
    dface = np.linalg.norm(V - (nose + [0, 0, -0.045]), axis=1)
    much = 1 - 0.80 * ease(0.075, 0.045, dface) - 0.0
    much = much * (1 - 0.90 * ease(0.040, 0.022, V[:, 1]))
    before = V.copy()
    V = smooth(V, E, np.clip(much, 0.12, 1), 10)
    off = V - shape
    far = np.linalg.norm(off, axis=1)
    most = 0.00006 + 0.00016 * ease(0.035, 0.070, dface) + 0.020 * ease(0.026, 0.010, (V - c) @ n)
    V = shape + off * np.minimum(1, most / np.maximum(far, 1e-9))[:, None]
    print('SMOOTHED by %.2f mm, at the most %.1f; %.2f litres' % (np.linalg.norm(V - before, axis=1).mean() * 1000, np.linalg.norm(V - before, axis=1).max() * 1000, volume(V, T) * 1000))
    whole = tree(V, T)

    # fewer triangles, the face and the feet dearer
    dear = 0.24 + 0.40 * ease(0.150, 0.070, dface) + 0.60 * ease(0.062, 0.050, dface) + 0.45 * ease(0.045, 0.025, V[:, 2] - V[:, 2].min()) + 0.55 * ease(0.050, 0.025, V[:, 1]) + 0.50 * ease(0.044, 0.052, np.abs(V[:, 0])) * ease(0.17, 0.19, V[:, 1])
    W, U = thinned(V, T, dear, own.get('tris', 7650))
    U = tidied(W, U)
    for s in (1, -1):
        W, U = socketed(W, U, whole, at * [s, 1, 1], look * [s, 1, 1], wide, high)
    used = np.unique(U)
    back = np.full(len(W), -1); back[used] = np.arange(len(used))
    W, U = W[used], back[U]
    U = tidied(W, U)
    W[:, 1] -= W[:, 1].min()
    N, F, area = normals(W, U)

    # the marks the hide is cut by, found on the skin itself
    bvh = tree(W, U)

    def ray(p, d):
        hit = bvh.ray_cast(Vector(p), Vector(d), 2.0)[0]
        return np.array(hit) if hit else None
    zs = np.linspace(W[:, 2].min() + 0.35 * np.ptp(W[:, 2]) * 0.52, c[2] - 0.005, 7)
    belly = [ray((0, 0.0, z), (0, 1, 0)) for z in zs]
    breast = [ray((0, y, 1.0), (0, 0, -1)) for y in np.linspace(belly[-1][1] + 0.03, c[1] - 0.012, 3)]
    chin = [ray((0, 0.0, z), (0, 1, 0)) for z in (nose[2] - 0.055, nose[2] - 0.025)]
    lip = ray((0, nose[1] - 0.017, 1.0), (0, 0, -1))
    line = [p for p in [lip, *chin[::-1], *breast[::-1], *belly[::-1]] if p is not None]
    tip = W[W[:, 2].argmin()]
    low = W[:, 1] < 0.006
    soles = []
    for s in (-1, 1):
        for front in (True, False):
            m = low & (W[:, 0] * s > 0) & ((W[:, 2] > W[:, 2].mean() - 0.02) == front)
            soles.append(W[m].mean(axis=0) * [1, 0, 1])
    legs = []
    for p in soles:                                                 # the middle of each leg, a hand's breadth under the belly's line
        m = W[(np.abs(W[:, 1] - LEG) < 0.006) & (np.abs(W[:, 0] - p[0]) < 0.028) & (np.abs(W[:, 2] - p[2]) < 0.045) & (W[:, 0] * p[0] > 0)]
        legs.append(np.array([(m[:, 0].min() + m[:, 0].max()) / 2, LEG, (m[:, 2].min() + m[:, 2].max()) / 2]))
    head_z = nose[2] - 0.13
    ears = lambda m: (np.abs(m[:, 0]) > 0.026) & (m[:, 1] > c[1] - 0.02) & (np.abs(m[:, 2] - head_z) < 0.055)      # noqa: E731
    cut, inside, ear = hide(W, U, N, F, {'under': line, 'tail': tip, 'soles': soles, 'legs': legs, 'ears': ears, 'ring': (c, n)})
    flat = unwrapped(W, U, cut)
    over_ring = (W[U].mean(axis=1) - c) @ n > 0
    dense = lambda m: 1.0 if over_ring[m].mean() < 0.5 else EARS if inside[m].mean() > 0.5 else HEAD      # noqa: E731
    flat, sheet, of = packed(W, U, flat, dense)
    # how true it lies: the two ways a triangle is stretched, against its piece's own scale
    all_ = range(of.max() + 1)
    S = np.concatenate([stretch(W, U[of == i], flat[of == i])[0] for i in all_])
    turned = sum(min(o.sum(), (~o).sum()) for o in (stretch(W, U[of == i], flat[of == i])[1] for i in all_))
    e1, e2 = flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]
    print('SHEET %.3f m wide; mm a texel at 1024: body %.2f, head %.2f; %.0f%% used; pieces %s; turned over %d; one on another %.4f; stretch 5%%, half, 95%%: %s, %s' % (
        sheet, sheet / 1.024, sheet / 1.024 / HEAD, 50 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(), np.bincount(of).tolist(), turned, overlap(flat, 1400), np.percentile(S[:, 1], [5, 50, 95]).round(2), np.percentile(S[:, 0], [5, 50, 95]).round(2)))

    P, Q = strapped(W, U, c + [0, 0, 0], n, own['strap_wide'])
    key = np.concatenate([U.reshape(-1, 1), np.round(flat.reshape(-1, 2) * 65535).astype(int)], axis=1)
    apart, index = np.unique(key, axis=0, return_inverse=True)
    i = apart[:, 0]
    fl = lambda a: a.astype(np.float32)      # noqa: E731
    look_ = [unit(look * [s, 1, 1]) for s in (1, -1)]
    balls = [{'at': (at * [s, 1, 1] - l * (ball * 0.80)).round(5).tolist(), 'r': ball, 'look': l.round(4).tolist()} for s, l in zip((1, -1), look_)]
    CN = normals(P, Q)[0]
    W, P, c, sheet = W * big, P * big, c * big, sheet * big
    balls = [{'at': [round(v * big, 5) for v in e['at']], 'r': round(e['r'] * big, 5), 'look': e['look']} for e in balls]
    at, nose = at * big, nose * big
    print('GROWN %.3f times: %.3f m long, %.3f high' % (big, np.ptp(W[:, 2]), np.ptp(W[:, 1])))
    put_glb(os.path.join(out, name + '-skin.glb'), {
        'skin': {'POSITION': fl(W[i]), 'NORMAL': fl(N[i]), 'TEXCOORD_0': fl(np.stack([apart[:, 1] / 65535, 1 - apart[:, 2] / 65535], axis=1)), 'indices': index.ravel()},
        'collar': {'POSITION': fl(P), 'NORMAL': fl(CN), 'indices': Q},
    }, {'eyes': balls, 'sheet': sheet, 'closer': {'head': HEAD, 'ears inside': EARS}, 'collar': {'at': c.round(5).tolist(), 'way': n.round(4).tolist()}})
    np.savez(os.path.join(out, name + '-skin.npz'), corner=i, sheet_at=np.stack([apart[:, 1] / 65535, 1 - apart[:, 2] / 65535], axis=1), index=index.ravel(), strap=P, strap_t=Q, balls=json.dumps(balls), sheet=sheet, V=W, T=U, uv=flat, inside=inside, ear=ear, of=of, eye=at, look=look, ring=c, ring_way=n, nose=nose, cut=np.array(sorted(cut)), paint=np.where(np.isin(np.arange(len(W)), U[inside])[:, None], [0.3, 0.6, 0.85], [0.72, 0.56, 0.44]))
    print('SKIN %d corners, %d triangles, open rings %d, %.2f litres' % (len(W), len(U), len(loop_of(U)), volume(W, U) * 1000))


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    main(a[0], a[1], float(a[2]), a[3])
