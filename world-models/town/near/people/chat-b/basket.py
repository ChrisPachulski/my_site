# What she carries: a willow basket in the crook of her left arm, with a round loaf and two skeins of dyed wool in it, and the coin she holds out.
#   basket(arm, along, clear) -> {name: Piece}      arm: where its handle hangs on her forearm; along: which way the forearm goes; clear(points) -> how far into her skirt the worst of them is, metres
import math

import numpy as np

from wear import Piece, TAU, joined, normals, rod, smooth, unit

Y = np.array([0, 1.0, 0])
WALL, RIM, HOOP, BASE = (0.840, 0.030, 1.200, 0.300), (0.840, 0.350, 1.200, 0.060), (0.840, 0.430, 0.800, 0.050), (0.840, 0.500, 0.300, 0.300)      # on the sheet, metres: x, y, across, down
LOAF, SKEINS, COIN = (1.160, 0.500, 0.300, 0.300), ((1.660, 0.430, 0.400, 0.160), (1.660, 0.610, 0.400, 0.160)), (1.660, 0.790, 0.060, 0.060)
TALL, WIDE, DEEP, HIGH = 0.138, 0.138, 0.108, 0.300           # its wall, half its rim the long way and the short way, and its handle's top over its foot
STAVES = 26


def tub():
    """The wall, outside and in, thicker at each stave, out of round by hand; x the way its handle stands."""
    th, t = np.linspace(0, TAU, 105), np.linspace(0, 1, 13)
    parts = []
    for side, off in ((1, 0.0), (-1, -0.0065)):
        full = 0.70 + 0.30 * t ** 0.75 + 0.035 * np.sin(math.pi * t)
        stave = 0.0011 * np.cos(STAVES * th)[None]
        bent = 1 + 0.014 * np.sin(2 * th + 0.8) + 0.009 * np.sin(3 * th + 2)
        a, b = [(r * full[:, None] * bent[None] + off + stave) for r in (WIDE, DEEP)]
        P = np.stack([a * np.cos(th), (TALL * t)[:, None] + 0.004 * np.sin(2 * th + 1)[None] * t[:, None], b * np.sin(th)], -1)
        uv = np.stack(np.broadcast_arrays(WALL[0] + WALL[2] * th / TAU, WALL[1] + WALL[3] * (1 - t)[:, None]), -1)
        parts.append(sheet(P, uv, side * P * [1, 0, 1]))
    th = th[:-1:2]                                            # its foot, seen from below, and what lies within
    for y, s in ((0.002, -1), (0.006, 1)):
        ring = np.stack([0.70 * WIDE * np.cos(th), np.full(len(th), y), 0.70 * DEEP * np.sin(th)], 1)
        uv = np.array(BASE[:2]) + BASE[2] / 2 + 0.48 * BASE[2] * np.stack([np.cos(th), np.sin(th)], 1)
        n = len(th)
        T = np.array([(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
        parts.append(faced(Piece(np.r_[[[0, y, 0]], ring], T, np.r_[[np.array(BASE[:2]) + BASE[2] / 2], uv], np.tile(Y * s, (n + 1, 1)))))
    return parts


def faced(p):
    f = np.cross(p.V[p.T[:, 1]] - p.V[p.T[:, 0]], p.V[p.T[:, 2]] - p.V[p.T[:, 0]])
    over = (f * p.N[p.T].sum(1)).sum(1) < 0
    p.T = p.T.copy()
    p.T[over] = p.T[over][:, ::-1]
    return p


def sheet(P, uv, out):
    r, c = P.shape[:2]
    I = np.arange(r * c).reshape(r, c)                        # noqa: E741
    a, b, d, e = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    V, T = P.reshape(-1, 3), np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])
    N = normals(V, T)
    N = -N if (N * np.broadcast_to(out, P.shape).reshape(-1, 3)).sum() < 0 else N
    if np.allclose(P[:, 0], P[:, -1]):                        # round it there is no seam in the light
        whole = unit(N.reshape(r, c, 3)[:, 0] + N.reshape(r, c, 3)[:, -1])
        N = N.reshape(r, c, 3)
        N[:, 0] = N[:, -1] = whole
        N = N.reshape(-1, 3)
    return faced(Piece(V, T, uv.reshape(-1, 2), N))


def rim():
    """Three rods plaited round the edge, each over and under the others."""
    parts, th = [], np.linspace(0, TAU, 121)
    for i in range(3):
        q = 17 * th + TAU * i / 3
        out, up = 0.0052 * np.cos(q), 0.0052 * np.sin(2 * q) * 0.75
        P = np.stack([(WIDE + 0.001 + out) * np.cos(th), TALL + 0.003 + up + 0.004 * np.sin(2 * th + 1), (DEEP + 0.001 + out) * np.sin(th)], 1)
        parts.append(rod(P, 0.0040, (RIM[0], RIM[1] + RIM[3] * i / 3), (RIM[2], RIM[3] / 3.2), 6, False))
    th = np.linspace(0, TAU, 61)                              # and one round its foot
    P = np.stack([0.715 * WIDE * np.cos(th), 0.0045 + 0.001 * np.sin(9 * th), 0.715 * DEEP * np.sin(th)], 1)
    return parts + [rod(P, 0.0048, RIM[:2], (RIM[2], RIM[3] / 3.2), 6, False)]


def hoop():
    """The handle: a bundle of rods bound round with split willow, its ends thrust down inside the wall."""
    a = np.linspace(-0.02, math.pi + 0.02, 64)
    r = WIDE - 0.004
    P = np.stack([r * np.cos(a) * (1 - 0.04 * np.sin(a) ** 2), TALL - 0.004 + (HIGH - TALL) * np.sin(a), 0.003 * np.sin(2 * a)], 1)
    s = np.linspace(0, 1, 64)
    return [rod(P, 0.0072 + 0.0005 * np.sin(s * 210) + 0.0012 * np.sin(math.pi * s), HOOP[:2], HOOP[2:], 10, False)]


def loaf(at, r=0.078):
    """A round loaf cut into eight before it was baked, its parts risen apart."""
    th, t = np.linspace(0, TAU, 65), np.linspace(0, 1, 17)
    cut = np.exp(-((np.abs((th * 8 / TAU) % 1 - 0.5) - 0.5) / 0.085) ** 2)
    f = 0.5 * math.pi * t                                      # from the top down to where it is broadest
    flat = np.sin(f)[:, None] * (1 - 0.055 * cut * smooth(t, 0.2, 0.8)[:, None]) * (1 + 0.02 * np.sin(2 * th + 1))
    high = (np.cos(f) ** 0.8)[:, None] * (1 - 0.34 * cut * smooth(t, 0.08, 0.3)[:, None]) + 0.02 * np.sin(3 * th)
    P = np.stack([r * flat * np.cos(th), 0.055 * high, r * flat * np.sin(th)], -1)
    uv = np.array(LOAF[:2]) + LOAF[2] / 2 + 0.47 * LOAF[2] * np.stack([t[:, None] * np.cos(th), t[:, None] * np.sin(th)], -1)
    p = sheet(P, uv, np.broadcast_to(Y * 0.5, P.shape) + P)
    lean = np.array([[1, 0.16, 0], [-0.16, 1, 0.10], [0, -0.10, 1]])
    return Piece(at + p.V @ lean.T, p.T, p.uv, unit(p.N @ lean.T))


def skein(at, way, kind, long=0.150, seed=0):
    """A hank as a dyer sells it: a ring of yarn twisted hard and doubled, so that two cords lie round one another, an open loop at one end, and the other end tucked through and bound."""
    q = np.random.default_rng(seed)
    way, x0, y0, wide, tall = unit(np.asarray(way, float)), *SKEINS[kind]
    side = unit(np.cross(way, Y))
    up, s, parts = np.cross(side, way), np.linspace(0, 1, 46), []

    def cord(i):
        """One of the two, from the bound end to where the loop begins."""
        a = TAU * 2.3 * s + math.pi * i + seed
        r = 0.0098 * (0.45 + 0.55 * smooth(s, 0.0, 0.10)) * (1 + 0.45 * smooth(s, 0.86, 1.0))
        return at + np.outer((s - 0.5) * long, way) + r[:, None] * (np.outer(np.cos(a), side) + np.outer(np.sin(a), up)) - np.outer(0.9 * long * (s - 0.5) ** 2 * 0.55, Y)
    A, B = cord(0), cord(1)
    t = np.linspace(0, math.pi, 12)[1:-1]
    mid, half, on = (A[-1] + B[-1]) / 2, (A[-1] - B[-1]) / 2, unit(A[-1] - A[-3] + B[-1] - B[-3])
    loop = mid + np.outer(np.cos(t), half) + np.outer(np.sin(t) * 0.019, on)
    P = np.concatenate([A, loop, B[::-1]])
    u = np.linspace(0, 1, len(P))
    fat = 0.0108 * (1 - 0.30 * smooth(np.abs(u - 0.5), 0.10, 0.0)) * (1 - 0.30 * smooth(np.abs(2 * u - 1), 0.93, 1.0)) * (1 + 0.035 * np.sin(61 * u + seed))
    parts.append(rod(P, fat, (x0, y0), (wide, tall), 12, True))
    a = np.linspace(0, TAU * 3, 40)                            # a thread of the same round the bound end
    e = (A[3] + B[3]) / 2
    parts.append(rod(e + 0.0150 * (np.outer(np.cos(a), side) + np.outer(np.sin(a), up)) + np.outer((a / a[-1] - 0.5) * 0.006, way), 0.0011, (x0, y0), (0.3, 0.012), 5, False))
    for _ in range(5):                                         # and its cut ends
        u_ = np.linspace(0, 1, 8)[:, None]
        go = -way * 0.020 + side * q.uniform(-0.010, 0.010) + up * q.uniform(-0.002, 0.010)
        parts.append(rod(e - way * 0.004 + go * u_ - Y * 0.008 * u_ ** 2, 0.0009, (x0, y0), (0.04, 0.012), 4, False))
    return parts


def basket(arm, along, clear):
    """Hung on the arm by its own weight: where her hip is in its way it lies against it and hangs aslant."""
    along = unit(along * [1, 0, 1])
    turn = np.stack([np.cross(Y, along), Y, along], 1)      # its handle stands across the forearm, so that the arm goes through it
    wood = joined([joined(tub()), *rim(), *hoop()])
    bread = loaf(np.array([-0.044, 0.116, -0.004]))
    wool = [joined(skein(np.array([0.054, 0.150, 0.004]), (0.16, 0.05, 1), 0, 0.158, seed=1)), joined(skein(np.array([0.094, 0.151, -0.004]), (-0.12, -0.03, -1), 1, 0.136, seed=2))]
    top = np.array([0, HIGH, 0])
    out = turn[:, 0] * np.sign(turn[0, 0])
    for lean in np.radians(np.arange(0, 32, 1.0)):
        ax = np.cross(-Y, out)                                # its foot swings out from her
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        M = (np.eye(3) + math.sin(lean) * K + (1 - math.cos(lean)) * K @ K) @ turn
        if clear(arm + (wood.V - top) @ M.T) < 0.002:
            break
    print('BASKET leans', round(math.degrees(lean), 1), 'degrees,', sum(len(p.T) for p in (wood, bread, *wool)), 'triangles')
    return {n: Piece(arm + (p.V - top) @ M.T, p.T, p.uv, unit(p.N @ M.T)) for n, p in (('basket', wood), ('loaf', bread), ('red', wool[0]), ('gold', wool[1]))}


def coin(at, n):
    """A brass coin between finger and thumb: struck off its middle, its edge not round."""
    n = unit(n)
    a = unit(np.cross(n, [0.2, 1.0, 0.1]))
    b, th = np.cross(n, a), np.linspace(0, TAU, 33)[:-1]
    r = 0.0135 * (1 + 0.03 * np.sin(2 * th) + 0.02 * np.sin(5 * th + 1))
    ring, parts = np.outer(r * np.cos(th), a) + np.outer(r * np.sin(th), b), []
    spot = lambda q: np.array(COIN[:2]) + COIN[2] / 2 + 0.46 * COIN[2] * q      # noqa: E731
    disc = np.stack([np.cos(th), np.sin(th)], 1)
    T = np.array([(0, 1 + i, 1 + (i + 1) % 32) for i in range(32)])
    for s in (-1, 1):
        parts.append(faced(Piece(at + np.r_[[[0, 0, 0]], ring] + n * 0.0012 * s, T, np.r_[[spot(np.zeros(2))], spot(disc)], np.tile(n * s, (33, 1)))))
    P = np.stack([np.r_[ring, ring[:1]] + n * 0.0012 * s for s in (-1, 1)])
    parts.append(sheet(at + P, np.stack([spot(np.r_[disc, disc[:1]])] * 2), np.r_[ring, ring[:1]][None]))
    return joined(parts)
