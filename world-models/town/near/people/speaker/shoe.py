# The poet's shoes, after the muleteer's (people/mouth-a) and the schoolmaster's (people/knot-a/shoe.py): soft dark leather closed over the toes and up to the ankle, on one thin sole, a pair of straps crossed over the instep and tied in front.
# The upper is his own foot let out by the leather's thickness, its toes covered in one; so it fits whatever foot body.py gives him.
#   shoe(V, F, N, foot, W) in Blender: V, F, N his body, foot which of its corners are of this foot and shin, W the bones' row it goes with. Gives a Piece of leather.
import math

import numpy as np
from mathutils import Vector
from scipy.spatial import ConvexHull, cKDTree

import wear
from plain import solid, trimmed
from shape import HIDE, SIDE, drawn, footprint
from wear import Piece, TAU, joined, smooth, swept, unit

Y = np.array([0, 1.0, 0])
UPPER, SOLE, EDGE, STRAPS = (SIDE + 0.02, 1.665, 0.36, 0.20), (SIDE + 0.45, 1.665), (SIDE + 0.02, 1.612), (SIDE + 0.02, 1.41)      # where on the sheet each lies, before DROP


def closed(V, F):
    """Part of a body with its hole shut: a skin remesh can go round."""
    ids, back = np.unique(F, return_inverse=True)
    P, F = V[ids], back.reshape(-1, F.shape[1])
    E = np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])])
    k, n = np.unique(np.sort(E, 1), axis=0, return_counts=True)
    rim = E[np.isin(E @ [1, len(P)], k[n == 1] @ [1, len(P)]) | np.isin(E @ [len(P), 1], k[n == 1] @ [1, len(P)])]
    return np.concatenate([P, [P[np.unique(rim)].mean(0)]]), [tuple(f) for f in F] + [(b, a, len(P)) for a, b in rim]


def shoe(V, F, N, foot, W, seed=1):
    q = np.random.default_rng(seed)
    V = V - Y * (V[foot, 1].min() - 0.0100)                  # his pose holds a foot a finger off the ground: the shoe stands on it, and the leg goes in that much less deep
    low = V[foot & (V[:, 1] < 0.040)]
    c = low[:, [0, 2]] - low[:, [0, 2]].mean(0)
    way = np.linalg.svd(c, full_matrices=False)[2][0]
    way = np.array([way[0], 0, way[1]]) * (1 if way[1] > 0 else -1)
    side = np.array([way[2], 0, -way[0]])
    k = np.ptp(low @ way) / 0.262                             # the measures below are a grown man's
    back = (low @ way).min()
    along = lambda P: (P @ way - back) / (0.262 * k)          # noqa: E731    0 at the heel, 1 at the toes
    mine = foot & (V[:, 1] < 0.21 * k)
    P0, F0 = closed(V + N * 0.0066, F[mine[F].all(1)])
    toes = V[foot & (V[:, 1] < 0.060 * k) & (along(V) > 0.60)]
    toes = np.concatenate([toes + d * 0.0068 for d in (way * 1.5, side, -side, Y * 0.9)])
    hull = ConvexHull(toes)
    out = np.einsum('ij,ij->i', np.cross(toes[hull.simplices[:, 1]] - toes[hull.simplices[:, 0]], toes[hull.simplices[:, 2]] - toes[hull.simplices[:, 0]]), hull.equations[:, :3]) < 0
    T0 = hull.simplices.copy()
    T0[out] = T0[out][:, ::-1]
    P, Q = solid([(P0, F0), (toes, [tuple(t) for t in T0])], 0.0030, 22)
    top = 0.169 * k + 0.012 * k * smooth(along(P[Q].mean(1)), 0.10, 0.30)      # the collar, a little higher before than behind
    mid = P[Q].mean(1)
    under = wear.normals(P, wear.tris(Q))[Q].mean(1)[:, 1] < -0.45
    P, Q = trimmed(P, Q[(mid[:, 1] > 0.0095) & (mid[:, 1] < top) & ~(under & (mid[:, 1] < 0.045 * k))], 14)
    E, many = np.unique(np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1).reshape(-1, 2), 1), axis=0, return_counts=True)
    rim = np.unique(E[many == 1])
    rim = rim[P[rim, 1] < 0.05 * k]
    far, i = cKDTree(P[rim][:, [0, 2]]).query(P[:, [0, 2]])
    P[:, 1] -= (P[rim][i][:, 1] - 0.0075) * smooth(np.hypot(far, P[:, 1] - P[rim][i][:, 1]), 0.024, 0.0)      # its edge drawn down all round into the seam, at the arch too
    n = wear.normals(P, wear.tris(Q))
    t = along(P)
    over = smooth(n[:, 1], 0.15, 0.7)
    for at, deep, lean in ((0.655, 0.0013, 0.10), (0.695, 0.0017, -0.05), (0.735, 0.0011, 0.06)):      # it has bent there for years
        P = P - n * (deep * np.exp(-((t - at - lean * ((P - low.mean(0)) @ side) / 0.09 * 0.2) / 0.013) ** 2) * over)[:, None]
    P = P + n * (0.0010 * np.sin(P @ way * 46 + 1.3 * seed) * np.sin(P[:, 1] * 70 + seed) * smooth(P[:, 1], 0.03, 0.06))[:, None]      # and sits loose about the ankle
    axis = low.mean(0) @ side
    turn = np.arctan2(P @ side - axis, np.maximum(P[:, 1] - 0.012, 0.0) + 0.012) / math.pi + 0.5
    uv = np.stack([UPPER[0] + UPPER[2] * t.clip(-0.05, 1.05) * 0.9, UPPER[1] + UPPER[3] * turn], 1)
    p, T, u, m = wear.thin(P, Q, uv[Q], 2600)
    upper = Piece(p, T, u, m, np.tile(W, (len(p), 1)))
    upper = wear.rimmed(upper, lambda _: upper.V[:, 1] > 0.05, HIDE)
    # the sole, cut to it, sewn on under it
    under = P[P[:, 1] < 0.030]
    ring = footprint(np.stack([under @ way, under @ side], 1), 0.0040, 72)
    o = unit(np.stack([np.roll(ring[:, 1], -1) - np.roll(ring[:, 1], 1), np.roll(ring[:, 0], 1) - np.roll(ring[:, 0], -1)], 1))
    o = -o if ((ring - ring.mean(0)) * o).sum() < 0 else o
    s = np.arange(72) / 72
    ring = ring + o * (0.0006 * np.sin(TAU * (3 * s + q.random())) + 0.0004 * np.sin(TAU * (8 * s + q.random())))[:, None]
    at = lambda r, y: way * r[:, :1] + side * r[:, 1:] + Y * np.reshape(y, (-1, 1))      # noqa: E731
    tip = 0.0035 * smooth((ring[:, 0] - back) / (0.262 * k), 0.82, 1.02)
    rows = [at(ring - o * a, b + tip) for a, b in ((0.0012, 0.0004), (0, 0.0020), (0, 0.0070), (0.0012, 0.0088), (0.0085, 0.0095))]
    lean = [at(o, np.full(72, y)) for y in (-0.6, -0.1, 0.1, 0.9, 6.0)]
    uv = [np.stack([EDGE[0] + 0.76 * np.abs(2 * s - 1), np.full(72, EDGE[1] + y)], 1) for y in (0, 0.006, 0.022, 0.027, 0.045)]
    I = np.arange(5 * 72).reshape(5, 72)                      # noqa: E741
    a, b, c_, d = I[:-1].ravel(), np.roll(I[:-1], -1, 1).ravel(), np.roll(I[1:], -1, 1).ravel(), I[1:].ravel()
    sole = Piece(np.concatenate(rows), np.concatenate([np.stack([a, b, c_], 1), np.stack([a, c_, d], 1)]), np.concatenate(uv), unit(np.concatenate(lean)))
    f = np.cross(sole.V[sole.T[:, 1]] - sole.V[sole.T[:, 0]], sole.V[sole.T[:, 2]] - sole.V[sole.T[:, 0]])
    wrong = (f * sole.N[sole.T].sum(1)).sum(1) < 0
    sole.T[wrong] = sole.T[wrong][:, ::-1]
    # the straps
    bvh = wear.tree((P, Q))
    parts = [upper, sole]

    def hoop(c0, n0, up, reach, wide, whole=False, off=0.0):
        n0 = unit(n0)
        up = unit(up - n0 * (up @ n0))
        right = np.cross(up, n0)
        got = []
        for g in (np.linspace(0, TAU, 73)[:-1] if whole else np.radians(np.linspace(-reach, reach, 61))):
            r = up * math.cos(g) + right * math.sin(g)
            hit = bvh.ray_cast(Vector(c0 + r * 0.16), Vector(-r), 0.16)[0]
            if hit is not None and (whole or hit[1] > 0.012):
                got.append(np.array(hit))
        got = np.array(got)
        hub = got.mean(0)
        for _ in range(60 if whole else 9):                   # drawn tight
            mean = (np.roll(got, 1, 0) + np.roll(got, -1, 0)) / 2
            if not whole:
                mean[[0, -1]] = got[[0, -1]]
            e = unit(got - hub)
            got = got + e * np.maximum(((mean - got) * e).sum(1, keepdims=True), 0)
        if not whole:
            got = np.concatenate([[got[0] - Y * 0.006], got, [got[-1] - Y * 0.006]])
        got = drawn(got, closed=whole)
        e = unit(got - hub - n0 * ((got - hub) @ n0)[:, None])
        n = len(got)
        parts.append(swept(got + e * (0.0002 + off), e, wide * k * (1 + (0 if whole else 0.09) * np.sin(np.linspace(0, 8, n) + q.random() * 6)), 0.0021, (STRAPS[0] + 0.3 * q.random(), STRAPS[1] + 0.035 * q.integers(0, 5)), (0.35, 0.030), whole))
    ank = V[foot & (V[:, 1] > 0.085 * k) & (V[:, 1] < 0.105 * k)].mean(0)
    step = lambda x, y: way * (back + 0.262 * k * x) + side * axis + Y * y * k      # noqa: E731
    hoop(step(0.46, 0.030), way * 0.85 + side * 0.52 + Y * 0.12, Y, 118, 0.0115)
    hoop(step(0.46, 0.030), way * 0.85 - side * 0.52 + Y * 0.12, Y, 118, 0.0115, off=0.0021)
    hoop(ank + Y * 0.006, Y + way * 0.16, way, 180, 0.0105, True, 0.0004)
    hoop(ank + Y * 0.017, Y - way * 0.05, way, 180, 0.0100, True, 0.0010)
    knot = np.array(bvh.ray_cast(Vector(ank + way * 0.15 + Y * 0.010), Vector(-way), 0.3)[0])

    def laid(rows_, wide, turn):
        line = []
        for x, y, z in drawn(np.array(rows_, float) / 1000 * k, 0.004):
            o_ = knot + side * x + Y * y
            h = bvh.ray_cast(Vector(o_ + way * 0.14), Vector(-way), 0.24)[0]
            line.append((np.array(h) if h is not None else o_) + way * (0.0045 + z))
        line = np.array(line)
        for _ in range(3):
            line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
        to = unit(np.gradient(line, axis=0))
        parts.append(swept(line, way + np.cross(to, way) * np.linspace(0, turn, len(line))[:, None], wide * k, 0.0017, (STRAPS[0] + 0.3, STRAPS[1]), (0.12, 0.028)))
    laid([(1, 0, 3), (9, -8, 4), (15, -22, 2), (17, -38, 2)], 0.0085, 0.6)      # two ends, no bow
    laid([(-1, 0, 3), (-10, -5, 5), (-19, -15, 3), (-24, -27, 2)], 0.0085, -0.5)
    k0 = knot + way * 0.0060
    parts.append(swept([k0 + side * 0.009 - way * 0.004, k0 + side * 0.004, k0 - side * 0.004, k0 - side * 0.009 - way * 0.004], np.tile(way, (4, 1)), [0.010, 0.0125, 0.0125, 0.010], 0.0040, (STRAPS[0] + 0.4, STRAPS[1] + 0.035), (0.03, 0.028)))
    for p in parts:
        p.W = np.tile(W, (len(p.V), 1))
    whole = joined(parts)
    whole.kind[:] = HIDE
    print('SHOE', round(0.262 * k * 1000), 'mm', len(whole.T), 'triangles')
    return whole