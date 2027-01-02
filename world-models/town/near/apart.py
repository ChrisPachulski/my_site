# A cloth that fell through itself is taken out of itself again: where two of its layers cross, the line they cross along is drawn shorter until it is gone (after Volino and Magnenat-Thalmann,
# Resolving surface collisions through intersection contour minimization, 2006), and then they are held a little apart. Inside Blender, whose tree finds the crossings.
#   apart(P, T, on, gap, rounds, body) -> P      P: corners; T: triangles; on: each corner's place on the flat cloth, metres, so that neighbours are not taken for layers; body: (corners, triangles) of the skin, which it is then not pulled into
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree

import wear

NEAR = 0.014                                                 # closer than this on the cloth two triangles are neighbours


def dot(a, b):
    return (a * b).sum(-1)


def crossed(P, T, on):
    """Edges that go through a triangle: the triangle they are of, which of its edges, the triangle they go through."""
    tree = BVHTree.FromPolygons(P.tolist(), T.tolist(), epsilon=0.0)
    a = np.array(tree.overlap(tree), int).reshape(-1, 2)
    mid = on[T].mean(1)
    a = a[~(T[a[:, 0]][:, :, None] == T[a[:, 1]][:, None]).any((1, 2)) & (np.linalg.norm(mid[a[:, 0]] - mid[a[:, 1]], axis=1) > NEAR)]
    found = []
    for k in range(3):
        p, q = P[T[a[:, 0], k]], P[T[a[:, 0], (k + 1) % 3]]
        o, u, v = P[T[a[:, 1], 0]], P[T[a[:, 1], 1]], P[T[a[:, 1], 2]]
        u, v, e = u - o, v - o, q - p
        h = np.cross(e, v)
        d = dot(u, h)
        d = np.where(np.abs(d) < 1e-16, 1e-16, d)
        s = p - o
        x, c = dot(s, h) / d, np.cross(s, u)
        y, z = dot(e, c) / d, dot(v, c) / d
        ok = (x >= 0) & (y >= 0) & (x + y <= 1) & (z >= 0) & (z <= 1)
        found.append(np.column_stack([a[ok, 0], np.full(ok.sum(), k), a[ok, 1]]))
    return np.concatenate(found)


def spread(P, n, at, D):
    """The mean of what is asked of each corner."""
    out, many = np.zeros_like(P), np.zeros(n)
    for c in range(at.shape[1]):
        np.add.at(out, at[:, c], D)
        np.add.at(many, at[:, c], 1)
    return out / np.maximum(many, 1)[:, None], many > 0


def kept_out(body, P):
    """A function that puts back what has come nearer to the body than it was, or into it: a sleeve was pulled through the arm. What began inside the skin is left as it is."""
    V, F = np.asarray(body[0], float), np.asarray(body[1], int)
    tree = BVHTree.FromPolygons(V.tolist(), F.tolist(), epsilon=0.0)

    def over(P):
        hit = [tree.find_nearest(p.tolist(), 0.08) for p in P]
        ok = np.array([q[0] is not None for q in hit])
        at, n = np.zeros_like(P), np.zeros_like(P)
        at[ok], n[ok] = [q[0] for q in hit if q[0] is not None], [q[1] for q in hit if q[0] is not None]
        return ok, at, n, dot(P - at, n)
    ok, _, _, high = over(P)
    least = np.where(ok & (high > 0), np.minimum(high, 0.002), np.where(ok, -9, 0.002))

    def put(P):
        ok, at, n, high = over(P)
        low = ok & (high < least) & (least > 0)
        P = P.copy()
        P[low] += n[low] * (least - high)[low][:, None]
        return P, int(low.sum())
    return put


def apart(P, T, on, gap=0.0016, rounds=160, step=0.0018, say='', body=None):
    P, T = np.asarray(P, float).copy(), np.asarray(T, int)
    out = kept_out(body, P) if body is not None else None
    pushed = 0
    E3 = np.sort(np.stack([T, np.roll(T, -1, 1)], -1), -1)
    E, where = np.unique(E3.reshape(-1, 2), axis=0, return_inverse=True)
    where = where.reshape(-1, 3)
    of = np.full((len(E), 2), -1)                            # the one or two triangles at each edge
    for k in range(3):
        for t, e in enumerate(where[:, k]):
            of[e, 0 if of[e, 0] < 0 else 1] = t
    long, begun = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1), P.copy()
    many = []
    for turn in range(rounds):
        x = crossed(P, T, on)
        many.append(len(x))
        if not len(x):
            break
        N = wear.unit(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]))
        e, f = where[x[:, 0], x[:, 1]], x[:, 2]
        _, one = np.unique(e * len(T) + f, return_index=True)
        e, f = e[one], f[one]
        way, n, G = wear.unit(P[E[e, 1]] - P[E[e, 0]]), N[f], np.zeros((len(e), 3))
        for c in (0, 1):
            t = of[e, c]
            r = np.cross(n, N[t])
            size = np.linalg.norm(r, axis=1)
            r = r / np.maximum(size, 1e-9)[:, None]
            into = P[T[t]].mean(1) - P[E[e, 0]]
            into = into - way * dot(into, way)[:, None]
            r = r * np.sign(dot(r, into))[:, None]
            s = dot(way, n)
            s = np.where(np.abs(s) < 0.05, np.copysign(0.05, s), s)
            G += (r - (dot(way, r) / s)[:, None] * n) * ((t >= 0) & (size > 1e-6))[:, None]
        G = G / np.sqrt(1 + dot(G, G))[:, None] * step
        a, ona = spread(P, len(P), E[e], G)
        b, onb = spread(P, len(P), T[f], -G)
        D = (a + b) / np.maximum(ona.astype(float) + onb, 1)[:, None]
        P += wear.eased(D, E, 2, 0.5) * 1.6
        for _ in range(4):                                    # no thread gets longer or shorter for it
            d = P[E[:, 1]] - P[E[:, 0]]
            now = np.linalg.norm(d, axis=1)
            d *= (0.5 * (now - long) / np.maximum(now, 1e-9))[:, None]
            pull = np.zeros_like(P)
            np.add.at(pull, E[:, 0], d)
            np.add.at(pull, E[:, 1], -d)
            P += pull / np.maximum(np.bincount(E.ravel(), minlength=len(P)), 1)[:, None] * 1.2
        if out and turn % 5 == 4:
            P, now_ = out(P)
            pushed = max(pushed, now_)
    if out:
        P, now_ = out(P)
        print('BODY', say, 'put back out of the skin: at most', max(pushed, now_), 'corners at once')
    kept = P
    for _ in range(12):                                       # and a little room between what lies on each other, as long as nothing crosses for it
        go = np.zeros_like(P)
        far, i = cKDTree(P).query(P, k=12, distance_upper_bound=gap * 3)
        N = wear.normals(P, T)
        ok = np.isfinite(far)
        j = np.where(ok, i, 0)
        other = ok & (np.linalg.norm(on[j] - on[:, None], axis=2) > NEAR)
        off = P[:, None] - P[j]
        up = (off * N[j]).sum(-1)
        need = np.where(other & (np.abs(up) < gap), (gap - np.abs(up)) * np.where(up < 0, -1, 1), 0) * 0.5
        best = np.abs(need).argmax(1)
        row = np.arange(len(P))
        go = N[j[row, best]] * need[row, best][:, None]
        P = P + wear.eased(go, E, 1, 0.5)
    last = len(crossed(P, T, on))
    if last > many[-1]:
        P, last = kept, many[-1]
    print('APART', say, 'crossed', many[:1], '->', many[len(many) // 4:len(many) // 4 + 1], '->', last, 'in', len(many), 'rounds, moved at most', np.linalg.norm(P - begun, axis=1).max().round(4))
    return P


def whole(p, on):
    """Corners that are double because the sheet has a seam there, as one: first of each, and which of them each is."""
    _, first, back = np.unique(np.round(p, 6), axis=0, return_index=True, return_inverse=True)
    return first, back.ravel()