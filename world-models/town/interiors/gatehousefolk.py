# Who keeps the gate house, and what they leave lying about: four shapes, each a list of (paint, shape) in metres, y up, looking along +z, about its own
# middle. Importing this makes nothing.
#
#   boar()      after hours: the night watchman, asleep on his bench (its seat 0.46 up, the wall at z = -0.24)
#   beetle()    after hours: a clockwork scarab, its head toward +x -> {'body': [...], 'key': [...]}; key_at(): where the key's own origin is
#   hound()     office hours: the watch's dog, asleep on the floor
#   watch()     office hours: a helmet, a cloak, a sword on its belt and a pair of gloves, on a seat whose top is y = 0 and whose front edge is z = 0.2
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import sculpt as S                                            # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, geo, lathe, loft, prism, rot, shift, tube, turn      # noqa: E402

F32 = np.float32


# -- what all four are made with

def skin(field, step, tris, tint=None, dear=None, eps=None, hold=0.001):
    """A solid as one skin of as many triangles as are asked for. dear(points), 0 to 1: where they are spent."""
    level, S.LEVEL = S.LEVEL, 1.0
    try:
        return S.mould(field, step, tris, None, 'skin', tint, dear=dear, eps=eps, hold=hold)
    finally:
        S.LEVEL = level


def off_floor(g, sunk=None):
    """A skin without the faces that lie on what it stands on, or that sunk(middles) says are out of sight."""
    T = g.L.reshape(-1, 3)
    keep = g.V[T][:, :, 1].max(axis=1) > 0.0045 if sunk is None else ~sunk(g.V[T].mean(axis=1))
    return S.Skin(g.V, T[keep], g.N.reshape(-1, 3, 3)[keep].reshape(-1, 3), g.K.reshape(-1, 3)[keep].ravel(), g.ramp, g.finish)


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def onto(field, points, out=0.0):
    """Spots brought to a solid's surface, and out metres off it. -> (spots, the way out at each)"""
    P = np.array(points, dtype=float).reshape(-1, 3)
    for _ in range(9):
        g = S.slope(field, P, 0.0015)
        d = field.d(P.astype(F32)).astype(float)
        P = P - g * (d / np.maximum((g ** 2).sum(axis=1), 0.05))[:, None]
    g = S.slope(field, P, 0.0015)
    g = g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
    return P + g * out, g


def outward(field, start, way, far=0.6):
    """The last spot along a line from inside a solid that is still in it."""
    t = np.linspace(0, far, 400)
    P = np.array(start, dtype=float) + t[:, None] * np.array(way, dtype=float)
    inside = np.flatnonzero(field.d(P.astype(F32)) < 0)
    return P[inside[-1]] if len(inside) else P[0]


def facing(at, way, roll=0.0):
    """Where a piece made along +y stands at a spot with its +y along a way."""
    y = np.array(way, dtype=float) / np.linalg.norm(way)
    x = np.cross(y, [0.0, 0.0, 1.0] if abs(y[2]) < 0.9 else [1.0, 0.0, 0.0])
    x /= np.linalg.norm(x)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, np.cross(x, y), at
    return M @ rot('y', roll)


def dome(r, h=0.6, seg=6, rows=2):
    """A rivet's head, open below."""
    return geo(lathe([(r * math.cos(a), r * h * math.sin(a)) for a in np.linspace(0, math.pi / 2, rows + 1)[:-1]] + [(0, r * h)], seg))


def pod(rings, seg=14):
    """A shell along x: (x, its middle's height, half its height, half its width) at each ring."""
    return geo(loft([[(x, y + ry * math.sin(a), rz * math.cos(a)) for a in (TAU * i / seg for i in range(seg))] for x, y, ry, rz in rings]))


def hoop(r, bar, n=12, seg=4, squash=1.0):
    """A ring that stands in the xy plane."""
    return geo(loft([[((r + bar * math.cos(a)) * math.cos(t), (r + bar * math.cos(a)) * math.sin(t) * squash, bar * math.sin(a)) for a in (TAU * (k + 0.5) / seg for k in range(seg))] for t in (TAU * j / n for j in range(n))], loop=True))


def ribbon(spots, ways, wide, thick):
    """A strap laid along spots, its flat side the ways': wide across, thick through."""
    P, N = np.array(spots, dtype=float), np.array(ways, dtype=float)
    along = np.gradient(P, axis=0)
    along /= np.maximum(np.linalg.norm(along, axis=1), 1e-9)[:, None]
    across = np.cross(along, N)
    across /= np.maximum(np.linalg.norm(across, axis=1), 1e-9)[:, None]
    return grid([[p + a * wide / 2, p + a * wide * 0.42 + n * thick, p - a * wide * 0.42 + n * thick, p - a * wide / 2] for p, a, n in zip(P, across, N)])


def grid(P, tint=None, close=False, away=None, field=None, eps=0.004):
    """Rows of spots as one smooth skin, the same count in each row. close: a row's last spot joins its first. It looks away from its rows' middles, or from the
    spot away. field: the solid it lies on, when its normals are to be that one's."""
    P = np.asarray(P, dtype=float)
    rows, n = P.shape[:2]
    V = P.reshape(-1, 3)
    i, j = [k.ravel() for k in np.meshgrid(np.arange(rows - 1), np.arange(n if close else n - 1), indexing='ij')]
    a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j
    short = np.linalg.norm(V[a] - V[c], axis=1) <= np.linalg.norm(V[b] - V[d], axis=1)
    T = np.concatenate([np.stack([a, b, np.where(short, c, d)], axis=1), np.stack([np.where(short, a, b), c, d], axis=1)])
    row = np.concatenate([i, i])
    A = V[T]
    F = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    keep = np.linalg.norm(F, axis=1) > 1e-9
    T, F, A, row = T[keep], F[keep], A[keep], row[keep]
    mid = P.mean(axis=1)
    core = (mid[row] + mid[row + 1]) / 2 if away is None else np.array(away, dtype=float)
    if ((A.mean(axis=1) - core) * F).sum() < 0:
        T, F = T[:, ::-1], -F
    if field is None:
        _, same = np.unique(np.round(V, 6), axis=0, return_inverse=True)
        N = np.zeros((same.max() + 1, 3))
        for k in range(3):
            np.add.at(N, same.ravel()[T[:, k]], F)
        N = N[same.ravel()]
    else:
        N = S.slope(field, V, eps)
    N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    K = np.zeros(T.size) if tint is None else np.asarray(tint(V.astype(F32)), dtype=float)[T].ravel()
    return S.Skin(V, T, N[T].reshape(-1, 3), K, None, 'skin')


def frames(spine, first=(0, 0, 1)):
    """Two ways across a line at each of its spots, carried along it without a twist."""
    P = np.array(spine, dtype=float)
    along = np.gradient(P, axis=0)
    along /= np.maximum(np.linalg.norm(along, axis=1), 1e-9)[:, None]
    u, U = np.array(first, dtype=float), []
    for t in along:
        u = u - t * (u @ t)
        u = u / np.linalg.norm(u)
        U.append(u)
    return P, np.array(U), np.cross(along, np.array(U))


def spokes(spine, seg, first=(0, 0, 1), arc=(0.0, TAU)):
    """The ways out of a line at each of its spots. A whole turn does not say its first way twice."""
    P, U, W = frames(spine, first)
    a = arc[0] + (arc[1] - arc[0]) * np.arange(seg) / (seg if arc[1] - arc[0] > TAU - 1e-6 else seg - 1)
    return P, U[:, None] * np.cos(a)[None, :, None] + W[:, None] * np.sin(a)[None, :, None]


def stud(r, h=0.5, seg=7):
    """A rivet's head in as few triangles as shade round."""
    return grid([[(r * k * math.cos(t), h * r * (1 - k), r * k * math.sin(t)) for t in TAU * np.arange(seg) / seg] for k in (1.0, 0.0)], None, True, (0, -r, 0))


def bar(spine, radii, seg=8, first=(0, 0, 1), tint=None, loop=False):
    """A round bar along a line, smooth all round, thinner or thicker at each spot."""
    P, D = spokes(spine, seg, first)
    R = P[:, None] + D * np.array(radii, dtype=float)[:, None, None]
    return grid(np.concatenate([R, R[:1]]) if loop else R, tint, True)


def ring(r, thick, n=18, seg=4, squash=1.0):
    """A ring that stands in the xy plane."""
    t = TAU * np.arange(n + 1) / n
    a = TAU * (np.arange(seg) + 0.5) / seg
    R = r + thick * np.cos(a)[None, :]
    return grid(np.stack([R * np.cos(t)[:, None], squash * R * np.sin(t)[:, None], np.tile(thick * np.sin(a), (n + 1, 1))], axis=2), None, True)


def reach(field, P, D, far):
    """The last spot of a solid along each of many ways from the spots of a line. P: (rows, 3), D: (rows, seg, 3)."""
    O, W = np.repeat(P[:, None], D.shape[1], axis=1).reshape(-1, 3), D.reshape(-1, 3)
    t = np.linspace(0, far, 90)
    inside = field.d((O[:, None] + W[:, None] * t[None, :, None]).reshape(-1, 3).astype(F32)).reshape(len(O), -1) < 0
    last = np.where(inside.any(axis=1), inside.shape[1] - 1 - inside[:, ::-1].argmax(axis=1), 0)
    lo, hi = t[last], t[np.minimum(last + 1, len(t) - 1)]
    for _ in range(8):
        mid = (lo + hi) / 2
        is_in = field.d((O + W * mid[:, None]).astype(F32)) < 0
        lo, hi = np.where(is_in, mid, lo), np.where(is_in, hi, mid)
    return (O + W * lo[:, None]).reshape(D.shape)


# -- the night watchman


HEAD = shift(0, 0.950, -0.035) @ rot('x', 40) @ np.diag([1.30, 1.30, 1.30, 1.0])      # its joint on his neck, sunk forward


def boar_face():
    """His head about its own neck joint, looking along +z: the solid."""
    f = S.blend(0.05, S.ell((0, 0.105, -0.018), (0.098, 0.090, 0.092)), S.both(S.ell((0.060, 0.052, 0.012), (0.050, 0.050, 0.056))), S.path([(0, 0.106, 0.020), (0, 0.084, 0.080), (0, 0.068, 0.150)], [0.068, 0.053, 0.042]))
    f = S.blend(0.020, f, S.path([(0, 0.012, 0.030), (0, 0.022, 0.120)], [0.036, 0.024]), S.both(S.ell((0.034, 0.046, 0.116), (0.022, 0.024, 0.036))))
    f = S.blend(0.012, f, S.both(S.path(S.curve([(0.012, 0.138, 0.066), (0.042, 0.140, 0.064), (0.078, 0.114, 0.034)], 4), S.along([0.014, 0.0175, 0.011], 9))))
    f = S.blend(0.005, f, S.both(S.ell((0.049, 0.110, 0.066), (0.0225, 0.0190, 0.0165))))      # the lids, down
    wrinkles = lambda P: 0.0032 * np.sin(P[:, 2] * 310) * ease(0.092, 0.108, P[:, 2]) * ease(0.150, 0.142, P[:, 2]) * ease(0.066, 0.084, P[:, 1])      # noqa: E731
    f = f.shifted(wrinkles)
    disc = S.within(S.ell((0, 0.066, 0.164), (0.056, 0.048, 0.034)), S.slab((-1, -1, 0.138), (1, 1, 0.184)), 0.010)
    f = S.blend(0.004, f, S.carve(disc, S.both(S.ell((0.0205, 0.068, 0.186), (0.0100, 0.0145, 0.014), (0, 0, -16))), 0.005))
    f = S.carve(f, S.both(S.path(S.curve([(0, 0.022, 0.160), (0.026, 0.026, 0.146), (0.050, 0.034, 0.108), (0.064, 0.052, 0.074)], 4), 0.0030)), 0.006)
    ruff = [S.path([(0.078 - 0.012 * k, 0.050 - 0.020 * k, 0.020 - 0.022 * k * (k < 2)), (0.122 - 0.022 * k, 0.018 - 0.026 * k, 0.006 - 0.016 * k)], [0.024, 0.0025]) for k in range(3)]
    return S.blend(0.010, f, S.both(S.blend(0.010, *ruff)))


def boar_tint(P):
    """Brown bristle: near black on the crown and round the eyes, pale on the snout, the ruff and the lids."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    k = 0.36 + 0.13 * S.noise(P, 0.014, 2) - 0.36 * ease(0.140, 0.185, y) * ease(0.075, 0.040, x)
    k += 0.30 * ease(0.080, 0.135, z) + 0.22 * ease(0.162, 0.172, z)
    k += 0.38 * ease(0.080, 0.112, x) * ease(0.075, 0.040, y)
    eye = np.sqrt((x - 0.049) ** 2 + (y - 0.110) ** 2)
    k += (0.30 * ease(0.019, 0.013, eye) - 0.22 * ease(0.034, 0.020, eye) * ease(0.014, 0.019, eye)) * ease(0.040, 0.055, z)
    hole = S.both(S.ell((0.0205, 0.068, 0.186), (0.0100, 0.0145, 0.014), (0, 0, -16))).d(P)
    return np.clip(k, 0, 1) * ease(-0.001, 0.004, hole)


def boar_ear(s):
    """One ear: up and out of his skull, folded over, hanging to a point. A thin cup, its hollow turned to his face."""
    c = np.array(S.curve([(0.040, 0.138, -0.022), (0.078, 0.172, -0.016), (0.118, 0.172, -0.004), (0.146, 0.130, 0.012), (0.158, 0.058, 0.030)], 2)) * [s, 1, 1]
    wide = [0.020, 0.030, 0.038, 0.043, 0.045, 0.043, 0.036, 0.022, 0.001]
    P, across, off = frames(c, (0, -0.15, 1))
    out = off * np.sign((off * [s, 0.6, 0]).sum(axis=1))[:, None]
    a = TAU * np.arange(8) / 8
    R = [[p + u * w * math.cos(t) + n * (0.0065 * min(1, w / 0.02) * math.sin(t) - 0.30 * w * math.cos(t) ** 2) for t in a] for p, u, n, w in zip(P, across, out, wide)]
    return grid(R, lambda q: np.clip(0.40 - 0.26 * ease(0.100, 0.060, q[:, 1]) + 0.10 * ease(0.15, 0.18, q[:, 1]), 0, 1), True)


def bristles():
    """His crest: hair in soft locks from his brow to his nape, each laid back over the next."""
    r = np.random.default_rng(4)
    ridge = np.array(S.curve([(0, 0.160, 0.076), (0, 0.184, 0.040), (0, 0.190, -0.010), (0, 0.170, -0.064), (0, 0.118, -0.104)], 4))
    way = np.gradient(ridge, axis=0)
    out = []
    for k, (p, back) in enumerate(zip(ridge, way)):
        back = back / np.linalg.norm(back)
        up = np.cross(back, [1.0, 0, 0])
        up = up * np.sign(up @ (p - [0, 0.10, -0.02]))
        side = (0, 1, -1)[k % 3]
        long = (0.036 + 0.026 * math.sin(math.pi * min(1.0, 0.10 + k / 14))) * r.uniform(0.85, 1.15) * (1.12 if side == 0 else 0.95)
        lean = side * r.uniform(0.6, 1.3)
        line = [p + [side * 0.007 + lean * 0.012 * t * t, 0, 0] + long * ((0.80 * t - 0.42 * t * t) * up + (0.25 * t + 0.85 * t * t) * back) - 0.010 * up * (t == 0) for t in (0.0, 0.38, 0.74, 1.05)]
        P, D = spokes(line, 4, back + up * 0.01)
        out.append(grid(P[:, None] + D * np.array([[1.35, 0.85]] * 4)[:, [0, 1, 0, 1], None] * np.array([0.0135, 0.0142, 0.0095, 0.0005])[:, None, None], None, True))
    return out


def boar_head():
    f = boar_face()
    near_eye = lambda P: ease(0.045, 0.020, np.linalg.norm(np.stack([np.abs(P[:, 0]) - 0.049, P[:, 1] - 0.108, P[:, 2] - 0.072], axis=1), axis=1))      # noqa: E731
    out = [('domus-coat', skin(f, 0.0046, 810, boar_tint, lambda P: np.maximum(near_eye(P), 0.8 * ease(0.110, 0.150, P[:, 2]))))]
    out += [('domus-coat', boar_ear(s)) for s in (-1, 1)] + [('soot', b) for b in bristles()]
    for s in (-1, 1):
        lid, _ = onto(f, S.curve([(s * 0.026, 0.106, 0.090), (s * 0.037, 0.097, 0.090), (s * 0.050, 0.094, 0.086), (s * 0.063, 0.097, 0.076), (s * 0.074, 0.106, 0.060)], 2), 0.0002)
        out.append(('soot', bar(lid, [0.0006, 0.0018, 0.0025, 0.0029, 0.0030, 0.0029, 0.0025, 0.0018, 0.0006], 3)))
        out.append(('horn', bar(S.curve([(s * 0.036, 0.026, 0.110), (s * 0.056, 0.032, 0.124), (s * 0.068, 0.062, 0.128), (s * 0.062, 0.100, 0.116)], 2), [0.0130, 0.0132, 0.0125, 0.0108, 0.0085, 0.0055, 0.0008], 7)))
    return [(m, g.xf(HEAD)) for m, g in out]


def boar_trunk():
    return S.blend(0.06, S.ell((0, 0.715, 0.025), (0.238, 0.205, 0.235)), S.ell((0, 0.880, -0.060), (0.215, 0.160, 0.140)), S.ell((0, 0.560, -0.050), (0.230, 0.110, 0.170)))


def boar():
    """The night watchman, fat, asleep sitting up."""
    out = boar_head()
    trunk = boar_trunk()
    creased = trunk.shifted(lambda P: -0.0045 * np.sin(P[:, 1] * 150 + 16 * np.abs(P[:, 0])) * ease(0.80, 0.90, P[:, 1]) * ease(0.02, 0.10, P[:, 2]) - 0.004 * np.sin(P[:, 0] * 48) * ease(0.72, 0.64, P[:, 1]) * ease(0.05, 0.15, P[:, 2]))
    heights = [(0, y, 0.0) for y in (0.900, 0.850, 0.800, 0.750, 0.700, 0.650, 0.600)]
    P, D = spokes(heights, 15, (0, 0, 1), (-1.75, 1.75))
    out.append(('felt', grid(reach(creased, P, D, 0.45), None, False, (0, 0.7, -0.1), creased)))

    # his tunic's skirt, over both thighs and sagging between them, and its hem
    thighs = S.blend(0.075, S.both(S.path([(0.095, 0.552, -0.02), (0.150, 0.550, 0.15), (0.185, 0.545, 0.34)], [0.104, 0.102, 0.099])), S.path([(0, 0.540, -0.02), (0, 0.530, 0.34)], 0.056))
    hung = thighs.shifted(lambda P: -(0.0075 * np.sin(P[:, 0] * 78 + 3 * np.sin(P[:, 1] * 11 + 8 * P[:, 2])) - 0.003) * ease(0.10, 0.26, P[:, 2]))
    P, D = spokes([(0, 0.515, z) for z in (0.060, 0.130, 0.195, 0.255, 0.300, 0.308)], 25, (1, 0, 0), (math.radians(-28), math.radians(208)))
    R = reach(hung, P, D, 0.45)
    R[:, :, 2] += np.linspace(0, 1, 6)[:, None] * (0.009 * np.sin(R[:, :, 0] * 31) + 0.012 * ease(0.09, 0.0, np.abs(R[:, :, 0])))
    R[-1] = R[-2] + (P[-1] - R[-2]) * 0.075 + [0, 0, -0.004]
    R[:, :, 1] = np.maximum(R[:, :, 1], 0.4605 - 0.055 * ease(0.215, 0.290, R[:, :, 2]))
    tunic = S.blend(0.030, trunk, thighs)
    out.append(('felt', grid(R)))

    for s in (-1, 1):                                           # his breeches, a leg each
        line = S.curve([(s * 0.150, 0.545, 0.170), (s * 0.183, 0.540, 0.285), (s * 0.194, 0.470, 0.342), (s * 0.194, 0.370, 0.338), (s * 0.191, 0.290, 0.327)], 2)
        leg = S.path(line, S.along([0.082, 0.083, 0.079, 0.070, 0.050], len(line)))
        leg = leg.shifted(lambda P: -0.004 * np.sin(P[:, 1] * 90 + 24 * P[:, 0]) * ease(0.50, 0.42, P[:, 1]) * ease(0.32, 0.36, P[:, 1]))
        P, D = spokes(line[1:], 10, (0, 0, 1))
        out.append(('rope', grid(reach(leg, P, D, 0.14), None, True, None, leg)))
    boot = S.blend(0.020, S.path([(0.190, 0.310, 0.326), (0.194, 0.200, 0.312), (0.194, 0.075, 0.305)], [0.066, 0.060, 0.055]), S.ell((0.205, 0.048, 0.375), (0.057, 0.055, 0.100), (0, 10, 0)), S.ell((0.195, 0.040, 0.305), (0.054, 0.045, 0.062)))
    boot = S.blend(0.006, boot, S.ell((0.190, 0.312, 0.327), (0.079, 0.028, 0.077)), S.within(S.ell((0.203, 0.0, 0.345), (0.068, 0.030, 0.146), (0, 8, 0)), S.slab((-1, 0, -1), (1, 0.018, 1)), 0.004))
    boot = S.within(S.both(boot), S.slab((-1, 0, -1), (1, 1, 1)))
    out.append(('leather', off_floor(skin(boot, 0.0070, 300, lambda P: np.clip(0.30 + 0.45 * ease(0.278, 0.296, P[:, 1]) + 0.30 * ease(0.05, 0.10, P[:, 1]) * ease(0.32, 0.40, P[:, 2]) - 0.25 * ease(0.026, 0.018, P[:, 1]), 0, 1), lambda P: 0.5 * ease(0.15, 0.10, P[:, 1])))))

    for s, y in ((-1, 0.0), (1, 0.040)):                        # his arms, folded on his belly: the left on the right
        z = 0.012 if s > 0 else 0.0
        line = S.curve([(s * 0.205, 0.850, -0.020), (s * 0.248, 0.765, -0.010), (s * 0.257, 0.698 + y * 0.4, 0.075), (s * 0.208, 0.698 + y * 0.8, 0.205 + z), (s * 0.145, 0.706 + y, 0.262 + z), (s * 0.088, 0.711 + y, 0.287 + z)], 2)
        sleeve = S.path(line, S.along([0.075, 0.072, 0.070, 0.066, 0.056, 0.052], len(line)))
        sleeve = sleeve.shifted(lambda P: -0.0050 * np.sin((np.abs(P[:, 0]) - 0.7 * P[:, 2]) * 88 + 14 * P[:, 1]) * ease(0.12, 0.18, np.abs(P[:, 0])))
        P, D = spokes(line[2:], 10, (0, 1, 0))
        R = reach(sleeve, P, D, 0.13)
        cuff = [P[-1] + (R[-1] - P[-1]) * k + v * np.array([-s, 0, 0.35]) for k, v in ((1.10, 0.001), (1.10, 0.012), (0.74, 0.013))]
        out.append(('felt', grid(np.concatenate([R[:-1], cuff]), None, True)))
        hand = [S.path([(s * 0.100, 0.712 + y, 0.284 + z), (s * 0.030, 0.712 + y, 0.300 + z)], [0.034, 0.041])]
        hand += [S.path([(s * 0.016, 0.714 + y + v, 0.306 + z - 0.3 * abs(v)), (-s * 0.026, 0.712 + y + 1.1 * v, 0.304 + z), (-s * 0.046, 0.710 + y + v, 0.290 + z)], [0.022, 0.020, 0.013]) for v in (0.019, -0.019)]
        out.append(('domus-coat', skin(S.blend(0.007, *hand), 0.0050, 110, lambda P, s=s: np.clip(0.46 - 0.46 * ease(-0.012, -0.020, s * P[:, 0]), 0, 1))))
    return out + boar_cloak() + boar_belt(tunic)


def boar_cloak():
    """A heavy one, pinned at his right shoulder: over his arms and down on the bench each side of him, in folds that open as they fall."""
    turns = 31
    Y = [0.955, 0.915, 0.870, 0.810, 0.740, 0.665, 0.590, 0.520, 0.462]
    wide = [0.150, 0.225, 0.290, 0.345, 0.376, 0.382, 0.370, 0.362, 0.368]
    front = [0.130, 0.185, 0.245, 0.275, 0.282, 0.270, 0.240, 0.218, 0.215]
    back = [0.130, 0.165, 0.182, 0.188, 0.188, 0.188, 0.188, 0.188, 0.188]
    left = [8, 10, 18, 36, 54, 61, 60, 56, 50]                  # how far round from his front each edge hangs, in degrees
    right = [24, 24, 30, 43, 54, 61, 64, 62, 58]

    def spot(a, y, w, f, b, fall, r=1.0):
        s, c = math.sin(a), math.cos(a)
        wave = math.sin(a * 9.5 + 1.2 * math.sin(2 * a + 1.0) + 1.6 * fall) + 0.35 * math.sin(a * 19 + 2.0 - 2.2 * fall)
        k = r + (0.006 + 0.052 * fall) * (wave - 0.1) * r
        return (w * k * math.copysign(abs(s) ** 0.86, s), y, max(-0.2365, -0.040 + (f if c > 0 else b) * k * math.copysign(abs(c) ** 0.86, c)))
    rows = []
    for y, w, f, b, l, r in zip(Y, wide, front, back, left, right):
        fall, a0, a1 = float(ease(0.93, 0.50, y)), math.radians(l), math.radians(360 - r)
        inner = [spot(a0 + 0.04, y, w, f, b, fall, 0.82), spot(a0, y, w, f, b, fall, 0.955)]
        outer = [spot(a1, y, w, f, b, fall, 0.955), spot(a1 - 0.04, y, w, f, b, fall, 0.82)]
        rows.append(inner + [spot(a, y, w, f, b, fall, 1.0 + 0.030 * math.exp(-(min(a - a0, a1 - a) / 0.09) ** 2)) for a in (a0 + (a1 - a0) * (t + 0.095 * math.sin(TAU * t)) for t in np.linspace(0.004, 0.996, turns))] + outer)
    out = [('cloth', grid(rows, None, False, (0, 0.7, -0.04)))]
    line = S.curve([(-0.158, 0.888, 0.138), (-0.205, 0.940, -0.020), (-0.115, 0.985, -0.130), (0.060, 0.990, -0.145), (0.195, 0.950, -0.050), (0.180, 0.900, 0.075), (0.050, 0.868, 0.150), (-0.165, 0.888, 0.140)], 3)
    collar = S.path(line, S.along([0.034, 0.050, 0.055, 0.055, 0.053, 0.046, 0.038, 0.030], len(line)))
    collar = collar.shifted(lambda P: -0.0065 * np.sin(np.arctan2(P[:, 0] + 0.16, P[:, 2] - 0.14) * 5 + P[:, 1] * 80))
    P, D = spokes(line, 9, (0, 1, 0))
    ends = [np.repeat(P[k][None, None] + way, 9, axis=1) for k, way in ((0, [0.0, -0.012, 0.026]), (-1, [-0.024, 0.003, 0.0]))]
    out.append(('cloth', grid(np.concatenate([ends[0], reach(collar, P, D, 0.10), ends[1]]), None, True)))
    at, way = onto(collar, [(-0.160, 0.888, 0.185)], 0.007)
    M = facing(at[0], way[0] * [1, 0.6, 1] + [-0.15, 0, 0.35])
    out.append(('gilt', geo(lathe([(0.036, 0), (0.035, 0.007), (0.029, 0.011), (0.023, 0.006)], 14)).xf(M)))
    out.append(('gem', geo(lathe([(0.0235, 0.004), (0.016, 0.014), (0, 0.018)], 10)).xf(M)))
    return out


def boar_belt(tunic):
    """A strap under his folded arms, and the keys of the town's gates, fallen in his lap."""
    turns = np.linspace(-1.1, 1.1, 11)
    spots = [outward(tunic, (0, 0.652 + 0.02 * abs(math.sin(a)), 0.02), (math.sin(a), 0, math.cos(a))) for a in turns]
    ways = [(math.sin(a), -0.15, math.cos(a)) for a in turns]
    out = [('leather', ribbon(np.array(spots) - 0.004 * np.array(ways), ways, 0.042, 0.012))]

    def laid(x, z, spin, lift):
        """On his lap: y up its slope, z off it."""
        at, n = onto(tunic, [(x, 0.60, z)], lift)
        n = n[0] * [0.3, 1, 1]
        n /= np.linalg.norm(n)
        y = np.array([0, 1.0, 0]) - n * n[1]
        y /= np.linalg.norm(y)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, n), y, n, at[0]
        return M @ rot('z', spin)
    out.append(('bronze', ring(0.042, 0.0056, 15, 3).xf(laid(-0.012, 0.262, 0, 0.010))))
    for k, (x, spin, long) in enumerate(((-0.040, -26, 0.100), (-0.006, 4, 0.125), (0.026, 30, 0.095))):
        M, metal = laid(x, 0.296, spin, 0.010 + 0.003 * k), 'ironworn' if k == 1 else 'bronze'
        out.append((metal, ring(0.018, 0.0050, 8, 3, 0.9).xf(M @ shift(0, 0.006, 0))))
        out.append((metal, bar([(0, -0.010, 0), (0, -long, 0)], [0.0054, 0.0054], 5, (1, 0, 0)).xf(M)))
        bit = [(0.002, 0.036), (0.031, 0.036), (0.031, 0.023), (0.017, 0.020), (0.031, 0.017), (0.031, 0.004), (0.002, 0.004)]
        out.append((metal, geo(prism([(u, v - long) for u, v in bit], -0.0035, 0.0035, 'z', 0)).xf(M)))
    return out


# -- the scarab

def key_at():
    """Where the key's own origin is in the beetle's frame: on top of the arbor between its wing cases."""
    return (-0.030, 0.082, 0.0)


def cog(r, teeth, thick):
    """A brass wheel about y, seen from above: teeth, a hub."""
    a = TAU / teeth
    edge = [(rr * math.cos(a * (k + t)), rr * math.sin(a * (k + t))) for k in range(teeth) for t, rr in ((-0.32, 0.82 * r), (-0.15, r), (0.15, r), (0.32, 0.82 * r))]
    n = len(edge)
    V = np.array([(x, y, z) for y in (0.0, thick) for x, z in edge])
    L = [i for k in range(n) for i in (k, k + n, (k + 1) % n + n, (k + 1) % n)] + [n + k for k in range(n)][::-1]
    return [tkit.Geo(V, np.array(L, dtype=np.int64), np.array([4] * n + [n], dtype=np.int64)), geo(lathe([(0.36 * r, thick), (0.28 * r, thick * 1.9), (0, thick * 1.9)], 8))]


def wing(s):
    """One wing case: fluted, a rim round it, swung out on its hinge by the shoulder and lifted. Its hollow side has a face of its own."""
    def row(u, m, r=1.0):
        k = 1 - 0.10 * ((0.40 - u) / 0.40) ** 2 if u < 0.40 else max(0.0, 1 - ((u - 0.40) / 0.60) ** 2.3) ** 0.5
        flute = 0.0038 * min(1.0, 2 * k) * (u < 0.99) * (r == 1.0)
        return [(0.054 - 0.264 * u, r * 0.094 * k * math.sin(p) - 0.004 + flute * math.sin(p) * math.cos(TAU * j / 4), s * (r * 0.120 * k * math.cos(p) + flute * math.cos(p) * math.cos(TAU * j / 4))) for j, p in ((12 * i / m, math.radians(90 - 98 * i / m)) for i in range(m + 1))]
    M = shift(0.050, 0.03, s * 0.004) @ rot('y', s * 21) @ rot('x', s * 5) @ rot('z', -9) @ shift(-0.050, -0.03, 0)
    U = (0.0, 0.24, 0.46, 0.64, 0.78, 0.89, 0.965, 1.0)
    rows = [row(u, 12) for u in U]
    core = (-0.08, -0.02, s * 0.02)
    lining = grid([row(u, 4, 0.90) for u in (0.0, 0.40, 0.72, 0.94)], None, False, core)
    lining = S.Skin(lining.V, lining.L.reshape(-1, 3)[:, ::-1], -lining.N.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), lining.K, None, 'skin')
    rim = [r[0] for r in rows] + [r[-1] for r in rows[-2::-1]]
    out = [('copper', grid(rows, None, False, core).xf(M)), ('leather', lining.xf(M)), ('bronze', bar(rim, [0.0052] * len(rim), 3, (0, 1, 0)).xf(M))]
    return out + [('gilt', stud(0.0066).xf(M @ facing(np.array(rows[i][1]) - [0, 0.0002, 0], (0, 1, s * 0.25)))) for i in (1, 2, 3, 4)]


def limb(s, points):
    """A leg of three pieces, and the ball its knee turns on."""
    hip, knee, ankle, toe = [np.array([x, y, s * z]) for x, y, z in points]
    r = 0.0140
    return [('bronze', bar([hip, (hip + knee) / 2 + [0, 0.006, 0], knee], [0.0105, 0.0150, 0.0090], 6)),
            ('copper', bar([knee, 0.70 * knee + 0.30 * ankle, 0.08 * knee + 0.92 * ankle], [0.0080, 0.0112, 0.0062], 6)),
            ('bronze', bar([0.12 * knee + 0.88 * ankle, 0.05 * knee + 0.95 * ankle, toe], [0.0058, 0.0098, 0.0008], 6)),
            ('gilt', grid([[knee + np.array([q * math.cos(t), h, q * math.sin(t)]) for t in TAU * np.arange(9) / 9] for q, h in ((0, r), (0.86 * r, 0.50 * r), (0.86 * r, -0.50 * r), (0, -r))], None, True))]


def ellipse(x, y, ry, rz, n, low=1.0):
    """A ring of a body about x, flatter below by low."""
    return [(x, y + ry * math.sin(a) * (low if math.sin(a) < 0 else 1.0), rz * math.cos(a)) for a in (TAU * i / n for i in range(n))]


def beetle():
    """A clockwork scarab, 0.46 from horn to tail, its wing cases ajar over its wheels."""
    deck = ((0.060, 0.070), (0.010, 0.106), (-0.045, 0.113), (-0.100, 0.107), (-0.150, 0.084), (-0.182, 0.053), (-0.200, 0.018))
    out = [('bronze', grid([[(x, 0.014 + (0.60 * w + 0.004) * math.sin(a), w * math.cos(a)) for a in np.linspace(math.pi, TAU, 6)] for x, w in deck[::2]], None, False, (-0.06, 0.02, 0)))]
    out.append(('ironworn', grid([[(x, 0.0145, z) for z in (-w, w)] for x, w in deck], None, False, (-0.06, -0.1, 0))))
    out.append(('gilt', bar([(x, 0.014, -w) for x, w in deck[1:]] + [(x, 0.014, w) for x, w in deck[:0:-1]], [0.0042] * 12, 3, (0, 1, 0))))
    for x, y, z, r, teeth, spin in ((-0.088, 0.0155, 0.012, 0.050, 10, 0), (-0.134, 0.028, -0.030, 0.031, 8, 9), (-0.156, 0.0155, 0.032, 0.026, 6, 4)):
        out += [('gilt', g.xf(shift(x, y, z) @ rot('y', spin))) for g in cog(r, teeth, 0.008)]
    x, y, _ = key_at()
    out.append(('bronze', grid([[(q * math.cos(t), h, q * math.sin(t)) for t in TAU * np.arange(9) / 9] for q, h in ((0.013, 0.014), (0.013, y - 0.014), (0.0195, y - 0.007), (0.014, y - 0.001), (0, y))], None, True).xf(shift(x, 0, 0))))
    for s in (-1, 1):
        out += wing(s)
        out += limb(s, ((0.090, -0.025, 0.058), (0.122, 0.018, 0.122), (0.172, -0.086, 0.160), (0.206, -0.128, 0.176)))
        out += limb(s, ((0.020, -0.030, 0.085), (0.022, 0.016, 0.168), (0.004, -0.088, 0.214), (-0.014, -0.128, 0.244)))
        out += limb(s, ((-0.070, -0.030, 0.090), (-0.112, 0.012, 0.166), (-0.166, -0.088, 0.196), (-0.204, -0.128, 0.216)))
    hood = [(0.042, 0.000, 0.086, 0.120), (0.050, 0.001, 0.098, 0.133), (0.061, 0.001, 0.0885, 0.1235), (0.092, 0.003, 0.081, 0.114), (0.118, 0.002, 0.063, 0.092), (0.138, 0.000, 0.040, 0.059), (0.134, 0.000, 0.022, 0.034)]
    out.append(('bronze', grid([ellipse(x, y, ry, rz, 20, 0.62) for x, y, ry, rz in hood], None, True)))
    out.append(('copper', grid([ellipse(x, y, ry, rz, 12) for x, y, ry, rz in ((0.126, 0.000, 0.036, 0.050), (0.146, -0.001, 0.038, 0.051), (0.170, -0.007, 0.031, 0.045), (0.187, -0.014, 0.016, 0.031), (0.194, -0.017, 0.0, 0.0))], None, True)))
    out.append(('bronze', bar(S.curve([(0.146, 0.012, 0), (0.190, 0.044, 0), (0.219, 0.090, 0), (0.222, 0.142, 0)], 2), [0.024, 0.021, 0.0175, 0.0145, 0.0115, 0.008, 0.0006], 7)))
    for s in (-1, 1):
        out.append(('gem', grid([[(0.0155 * c * math.cos(t), 0.0150 * h, 0.0155 * c * math.sin(t)) for t in TAU * np.arange(10) / 10] for c, h in ((1.0, 0.0), (0.74, 0.67), (0.0, 1.0))], None, True, (0, -0.01, 0)).xf(facing((0.156, 0.010, s * 0.042), (0.45, 0.35, s)))))
        out.append(('gilt', bar(S.curve([(0.176, -0.016, s * 0.018), (0.206, -0.018, s * 0.030), (0.222, -0.020, s * 0.008)], 2), [0.0080, 0.0080, 0.0066, 0.0044, 0.0005], 3)))
        for a in (18, 62):
            t = math.radians(a)
            out.append(('gilt', stud(0.0074).xf(facing((0.076, 0.0025 + 0.0842 * math.sin(t), s * 0.1175 * math.cos(t)), (0.25, math.sin(t), s * math.cos(t))))))
    key = [('gilt', grid([[(q * math.cos(t), y, q * math.sin(t)) for t in TAU * np.arange(8) / 8] for q, y in ((0.0085, -0.004), (0.0085, 0.028), (0.0155, 0.037), (0.0085, 0.047), (0.0120, 0.068), (0.0080, 0.092), (0, 0.096))], None, True))]
    key += [('gilt', ring(0.026, 0.0072, 17, 3, 1.05).xf(shift(s * 0.030, 0.072, 0))) for s in (-1, 1)]
    return {'body': out, 'key': key}


# -- the watch's dog


# -- the watch's dog

def hound():
    """A big one, black and tan, curled, his chin on his paws."""
    back = S.curve([(0.215, 0.105, 0.020), (0.180, 0.118, -0.110), (0.060, 0.122, -0.190), (-0.090, 0.128, -0.175), (-0.190, 0.128, -0.060), (-0.185, 0.136, 0.060), (-0.110, 0.140, 0.135)], 8)
    body = S.path(back, S.along([0.090, 0.096, 0.080, 0.106, 0.112, 0.092, 0.062], len(back)))
    f = S.blend(0.030, body, S.ell((0.020, 0.050, -0.040), (0.170, 0.060, 0.110)))
    f = S.blend(0.011, f, S.ell((-0.232, 0.118, 0.030), (0.068, 0.094, 0.092), (0, 20, 0)), S.ell((0.212, 0.118, 0.030), (0.108, 0.120, 0.118), (0, 10, 0)))      # shoulder and haunch stand out from him
    H = shift(-0.055, 0.128, 0.152) @ rot('y', 52) @ rot('x', 4)
    skull = S.blend(0.022, S.ell((0, 0.020, 0), (0.060, 0.052, 0.068)), S.path([(0, 0.004, 0.045), (0, -0.010, 0.100), (0, -0.014, 0.146)], [0.044, 0.034, 0.030]))
    skull = S.blend(0.010, skull, S.both(S.ell((0.027, 0.052, 0.046), (0.020, 0.012, 0.018))), S.both(S.ell((0.019, -0.030, 0.116), (0.017, 0.024, 0.046))), S.both(S.ell((0.031, 0.034, 0.055), (0.014, 0.013, 0.012))))
    ear = S.path([(0.050, 0.052, -0.012), (0.082, 0.026, 0.004), (0.088, -0.038, 0.022)], [0.020, 0.036, 0.024], ((1, 0.30, 0), 0.30))
    skull = S.blend(0.006, skull, S.both(ear))
    f = S.blend(0.022, f, skull.through(H))

    def paw(at, yaw, k=1.0):
        toes = [S.path([(0.004, 0.022, v), (0.034 - 0.25 * abs(v), 0.017, 1.15 * v)], [0.016, 0.0145]) for v in (-0.027, -0.009, 0.009, 0.027)]
        return S.blend(0.005, S.ell((-0.012, 0.024, 0), (0.036, 0.024, 0.034)), *toes).through(shift(*at) @ rot('y', yaw) @ np.diag([k, k, k, 1.0]))
    limbs = [S.path([(-0.225, 0.080, 0.080), (-0.180, 0.048, 0.205), (-0.040, 0.034, 0.274), (0.080, 0.030, 0.290)], [0.066, 0.040, 0.027, 0.028]), S.path([(-0.110, 0.060, 0.140), (-0.010, 0.034, 0.208), (0.110, 0.028, 0.212)], [0.045, 0.027, 0.026]),
             S.path([(0.200, 0.080, 0.110), (0.292, 0.050, 0.115), (0.262, 0.032, 0.175), (0.205, 0.028, 0.210)], [0.070, 0.036, 0.024, 0.024])]
    tail = S.path(S.curve([(0.285, 0.080, -0.050), (0.336, 0.044, 0.030), (0.330, 0.031, 0.150), (0.258, 0.024, 0.264)], 5), S.along([0.050, 0.036, 0.029, 0.023, 0.010], 16))
    f = S.blend(0.012, f, *limbs, tail)
    f = S.blend(0.008, f, paw((0.100, 0, 0.290), 4), paw((0.128, 0, 0.206), 12), paw((0.186, 0, 0.226), 152))
    f = S.within(f, S.slab((-1, 0, -1), (1, 1, 1)), 0.004)
    socks = np.array([[0.105, 0.030, 0.290], [0.130, 0.030, 0.206], [0.180, 0.030, 0.226]])
    into = np.linalg.inv(H)

    def tint(P):
        q = P @ into[:3, :3].T + into[:3, 3]
        x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
        head = ease(0.012, -0.004, skull.d(q.astype(F32)))
        k = 0.42 + 0.06 * S.noise(P, 0.04, 3) - 0.42 * ease(0.120, 0.165, P[:, 1] + 0.012 * S.noise(P, 0.05, 8)) + 0.45 * np.max([np.exp(-((P - c) ** 2).sum(axis=1) / 0.0018) for c in socks], axis=0)
        face = 0.34 + 0.40 * ease(0.050, 0.100, z) - 0.30 * ease(0.040, 0.062, y) * ease(0.030, 0.010, z) - 0.20 * ease(0.058, 0.076, x) + 0.45 * np.exp(-((x - 0.024) ** 2 + (y - 0.062) ** 2 + (z - 0.050) ** 2) / 0.00012)
        return np.clip(k * (1 - head) + face * head, 0, 1)
    face = H[:3, :3] @ [0, 0, 0.06] + H[:3, 3]
    spend = lambda P: np.max([ease(0.17, 0.08, np.linalg.norm(P - face, axis=1)), 0.35 * ease(0.09, 0.15, P[:, 1]), *[0.6 * np.exp(-((P - c) ** 2).sum(axis=1) / 0.0016) for c in socks]], axis=0) * ease(0.002, 0.012, P[:, 1])      # noqa: E731
    out = [('domus-coat', off_floor(skin(f, 0.0070, 2180, tint, spend)))]
    for M in (shift(0.100, 0, 0.290) @ rot('y', 4), shift(0.186, 0, 0.226) @ rot('y', 152)):
        for v in (-0.018, 0.0, 0.018):                          # between his toes
            seam, _ = onto(f, [(M @ [x, y, v * k, 1])[:3] for x, y, k in ((0.050, 0.010, 1.15), (0.042, 0.030, 1.10), (0.022, 0.042, 1.00))], -0.0002)
            out.append(('soot', bar(seam, [0.0018, 0.0018, 0.0004], 3)))
    for s in (-1, 1):
        lid, _ = onto(skull, S.curve([(s * 0.018, 0.032, 0.070), (s * 0.028, 0.024, 0.070), (s * 0.039, 0.025, 0.064), (s * 0.048, 0.034, 0.052)], 2), 0.0004)
        out.append(('soot', bar(lid, [0.0006, 0.0018, 0.0025, 0.0028, 0.0025, 0.0018, 0.0006], 3).xf(H)))
    out.append(('soot', grid([ellipse(x, y, ry, rz, 9) for x, y, ry, rz in ((0.0, 0.0, 0.010, 0.013), (0.006, 0.0, 0.0130, 0.0170), (0.016, 0.001, 0.0115, 0.0145), (0.022, 0.002, 0.0, 0.0))], None, True).xf(H @ shift(0, 0.002, 0.160) @ rot('y', -90))))
    mid, way = np.array(back[43]), np.array(back[45]) - np.array(back[41])
    M = facing(mid, way)
    way = way / np.linalg.norm(way)
    ring = [M[:3, :3] @ [math.cos(t), 0, math.sin(t)] for t in np.linspace(0, TAU, 29)[:-1]]
    r = [np.linalg.norm(outward(body, mid, w, 0.2) - mid) for w in ring]
    r = np.convolve(np.concatenate([r[-2:], r, r[:2]]), [0.1, 0.2, 0.4, 0.2, 0.1], 'valid')
    around = [[mid + w * (q + a) + way * b for a, b in ((-0.006, -0.019), (0.0060, -0.015), (0.0085, 0.0), (0.0060, 0.015), (-0.006, 0.019))] for q, w in zip(r, ring)]
    out.append(('leather', grid(around + around[:1], None, False, mid)))
    return out + [('bronze', stud(0.0110, 0.95, 8).xf(facing(mid + w * (q + 0.0048), w))) for q, w in list(zip(r, ring))[::3] if w[1] > -0.35]


# -- what the watch left on the bench

def fold_line(x, s, points, wide):
    """How near a spot of the cloth, (x, s), is to a fold laid along points: 1 on its crest, 0 past its foot."""
    f = S.path([(a, 0, b) for a, b in points], 0.0)
    d = f.d(np.stack([x, 0 * x, s], axis=1).astype(F32))
    return np.exp(-(d / wide) ** 2)


def dropped():
    """The red cloak: a sheet laid over the seat and its edge, in heaps where it fell."""
    C = np.array([(-0.430, -0.120), (-0.330, -0.180), (-0.120, -0.165), (0.080, -0.185), (0.210, -0.090), (0.165, 0.040), (0.215, 0.150), (0.150, 0.250), (0.060, 0.415), (-0.040, 0.330), (-0.120, 0.235), (-0.230, 0.170), (-0.330, 0.185), (-0.415, 0.080)])
    C = np.array(S.curve([(x, 0, s) for x, s in [*C, C[0]]], 3))[:-1, [0, 2]]
    lines = [([(-0.41, -0.08), (-0.22, -0.03), (-0.04, -0.09), (0.18, -0.10)], 0.040, 0.026), ([(-0.36, 0.13), (-0.16, 0.10), (0.00, -0.01), (0.15, 0.00)], 0.036, 0.028), ([(-0.09, -0.15), (-0.045, 0.00), (-0.05, 0.17), (0.02, 0.40)], 0.034, 0.020),
             ([(0.10, -0.06), (0.070, 0.10), (0.065, 0.24), (0.06, 0.40)], 0.036, 0.021), ([(-0.15, 0.05), (-0.13, 0.16), (-0.060, 0.29)], 0.030, 0.018), ([(0.14, 0.03), (0.155, 0.15), (0.115, 0.30)], 0.030, 0.018), ([(-0.30, -0.16), (-0.10, -0.13), (0.06, -0.16)], 0.030, 0.022)]

    def d(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2] - 0.200
        over = np.where((z > 0) & (y > 0), np.hypot(z, y), np.where(z > y, z, y))       # how far off the seat, or off its front
        s = np.where(z > y, 0.200 - np.minimum(y, 0), 0.200 + np.minimum(z, 0))         # how far along the sheet, over the edge and down
        h = 0.010 + 0.005 * S.noise(np.stack([x, 0 * x, s], axis=1), 0.07, 4)
        for points, high, wide in lines:
            h = np.maximum(h, 0.007 + high * fold_line(x, s, points, wide))
        e, inside = np.full(len(x), 1e3), np.zeros(len(x), dtype=bool)
        for (ax, as_), (bx, bs) in zip(C, np.roll(C, -1, axis=0)):
            t = np.clip(((x - ax) * (bx - ax) + (s - as_) * (bs - as_)) / ((bx - ax) ** 2 + (bs - as_) ** 2), 0, 1)
            e = np.minimum(e, np.hypot(x - ax - t * (bx - ax), s - as_ - t * (bs - as_)))
            inside ^= ((as_ > s) != (bs > s)) & (x < (bx - ax) * (s - as_) / (bs - as_ if bs != as_ else 1e-9) + ax)
        e = np.where(inside, -e, e) + 0.003 * np.sin(x * 40 + s * 31)
        return (np.maximum(np.maximum(over - h * (0.45 + 0.55 * ease(0.0, -0.016, e)), -over - 0.001), e) * 0.6).astype(F32)
    return S.Field(d, [-0.45, -0.235, -0.20], [0.24, 0.075, 0.26])


def helmet():
    """Of bronze, about the middle of its rim, looking along +z: a bowl, a ledge at the brow, a guard for the neck, two cheek pieces, a lining."""
    turn_ = TAU * np.arange(22) / 22
    oval = lambda r, y, dy=0.0: [(0.103 * r * math.sin(a), y + dy * math.cos(a), -0.005 + 0.126 * r * math.cos(a)) for a in turn_]      # noqa: E731
    bowl = [oval(1.055, 0.098), oval(1.030, 0.107)] + [oval(math.cos(math.radians(a)), 0.108 + 0.130 * math.sin(math.radians(a))) for a in (16, 34, 52, 70, 90)]
    out = [('bronze', grid(bowl, None, True)), ('leather', S.Skin(*lining([oval(1.05, 0.098)[::2], oval(0.93, 0.13)[::2], oval(0.60, 0.20)[::2], oval(0.0, 0.226)[::2]])))]
    brow = [[(q * 0.103 * math.sin(a), 0.112 + h + 0.020 * math.cos(a) ** 4, -0.005 + q * 0.126 * math.cos(a)) for q, h in ((0.99, 0.005), (1.0 + 0.24 * k, 0.004 * k), (0.99, -0.008))] for a, k in ((a, max(0.02, math.cos(a * 0.98)) ** 0.7) for a in np.radians(np.linspace(-88, 88, 15)))]
    out.append(('bronze', grid(brow, None, True)))
    guard = []
    for a in np.radians(np.linspace(100, 260, 12)):
        k = max(0.0, -math.cos(a)) ** 0.8
        guard.append([(q * 0.103 * math.sin(a), y, -0.005 + q * 0.126 * math.cos(a)) for q, y in ((1.02, 0.103), (1.03, 0.068), (1.09 + 0.05 * k, 0.048 - 0.004 * k), (1.12 + 0.30 * k, 0.038 - 0.010 * k), (1.03 + 0.05 * k, 0.043 - 0.004 * k), (0.98, 0.103))])
    out.append(('bronze', grid(guard, None, True)))
    for s in (-1, 1):
        rows = []
        for y, z, w, x in ((0.104, 0.012, 0.034, 0.104), (0.078, 0.016, 0.037, 0.106), (0.057, 0.025, 0.033, 0.104), (0.034, 0.035, 0.037, 0.098), (0.012, 0.048, 0.025, 0.089), (0.000, 0.056, 0.004, 0.085)):
            face = [(s * (x - 0.16 * abs(v) ** 1.5 * w - 0.10 * max(v, 0) * w), y, z + v * w) for v in (-1, -0.35, 0.35, 1)]
            rows.append(face + [(p[0] - s * 0.005, p[1], p[2]) for p in (face[2], face[1])])
        out.append(('bronze', grid(rows, None, True)))
        out.append(('gilt', stud(0.0095, 0.55, 8).xf(facing((s * 0.1055, 0.093, 0.014), (s, 0, 0)))))
    return out


def lining(rows):
    """The inside of a bowl, as what a Skin is made from."""
    g = grid(rows, None, True)
    return g.V, g.L.reshape(-1, 3)[:, ::-1], -g.N.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), g.K, None, 'skin'


def plume():
    """Its crest: red horsehair in locks, in a bronze holder along the bowl's middle."""
    hair, holder, n = [], [], 25
    for k, t in enumerate(np.linspace(math.radians(26), math.radians(202), n)):
        c, s, lock = math.cos(t), math.sin(t), k % 2
        end = min(1.0, 0.50 + 0.50 * math.sin(min(1.0, min(k, n - 1 - k) / 5) * math.pi / 2)) * (0.0 if k in (0, n - 1) else 1.0)
        high, w = 0.074 * end * (1.0 if lock else 0.965), 0.0200 * end * (1.0 if lock else 0.80)
        spot = lambda r: (0.108 + (0.130 + r) * max(s, -1), -0.005 + (0.126 + r) * c)      # noqa: E731
        hair.append([(x, *spot(r)) for x, r in ((-0.55 * w, 0.010), (-w, 0.62 * high), (-0.55 * w, 0.97 * high), (0.55 * w, 0.97 * high), (w, 0.62 * high), (0.55 * w, 0.010))])
        if k % 3 == 0:
            holder.append([(x, *spot(r)) for x, r in ((-0.015, -0.004), (-0.012, 0.016), (0.012, 0.016), (0.015, -0.004))])
    return [('cloth', grid(hair)), ('bronze', geo(loft(holder, caps=False, ring_closed=False)))]


def sword():
    """A short one in its sheath, along x from its pommel at 0 to the sheath's point at 0.44, lying flat."""
    top = lambda x, h, w, n=8: [(x, h * math.sin(a), w * math.cos(a)) for a in np.linspace(-0.6, math.pi + 0.6, n)]      # noqa: E731  what lies underneath is left out
    out = [('leather', grid([top(x, 0.013, w) for x, w in ((0.130, 0.030), (0.200, 0.0285), (0.340, 0.0295), (0.385, 0.024))]))]
    out.append(('bronze', grid([top(x, h, w) for x, h, w in ((0.350, 0.0120, 0.0285), (0.351, 0.0155, 0.0315), (0.388, 0.0150, 0.0255), (0.424, 0.0110, 0.0085), (0.436, 0.0100, 0.0095), (0.446, 0.0, 0.0))])))
    for x0, x1, w in ((0.126, 0.160, 0.0325), (0.246, 0.262, 0.0312)):
        out.append(('bronze', geo(loft([top(x, h, w - 0.0155 + h) for x, h in ((x0, 0.0125), (x0, 0.0155), (x1, 0.0155), (x1, 0.0125))], caps=False, ring_closed=False))))
    out.append(('walnut', grid([top(x, h, w) for x, h, w in ((0.127, 0.013, 0.031), (0.124, 0.021, 0.037), (0.109, 0.021, 0.037), (0.105, 0.012, 0.018))])))
    out.append(('horn', grid([top(x, q, q) for x, q in ((0.030, 0.0150), (0.042, 0.0122), (0.055, 0.0160), (0.067, 0.0125), (0.079, 0.0160), (0.092, 0.0125), (0.106, 0.0155))])))
    return out + [('walnut', grid([top(x, q, q, 9) for x, q in ((-0.005, 0.0), (0.000, 0.0165), (0.014, 0.0250), (0.026, 0.0200), (0.034, 0.0120))]))]


def gloves():
    """A pair, one on the other, about the middle, their fingers toward +x."""
    def one(M):
        f = S.blend(0.012, S.path([(-0.075, 0.014, 0), (-0.020, 0.015, 0), (0.020, 0.015, 0)], [0.036, 0.034, 0.038], ((0, 1, 0), 0.42)), *[S.path([(0.020, 0.013, z), (0.055, 0.015, 1.15 * z), (0.055 + long, 0.009, 1.25 * z)], [0.0115, 0.0110, 0.0085]) for z, long in ((-0.028, 0.026), (-0.010, 0.040), (0.009, 0.036), (0.027, 0.018))], S.path([(-0.020, 0.014, 0.028), (0.010, 0.013, 0.056), (0.030, 0.010, 0.064)], [0.014, 0.0115, 0.009]))
        return S.blend(0.005, f, S.ell((-0.092, 0.016, 0), (0.016, 0.020, 0.046))).through(M)
    f = S.blend(0.002, one(np.eye(4)), one(shift(0.012, 0.022, 0.016) @ rot('y', -34) @ rot('z', 3)))
    return [('leather', skin(f, 0.0045, 300, lambda P: np.clip(0.62 + 6 * (P[:, 1] - 0.02), 0, 1)))]


def watch():
    """What a watchman took off when he sat down."""
    out = [('cloth', off_floor(skin(dropped(), 0.0065, 950, eps=0.006), lambda m: ((m[:, 1] < 0.0015) & (m[:, 2] < 0.199)) | ((m[:, 1] < -0.004) & (m[:, 2] < 0.2015))))]
    H = shift(-0.250, 0.030, -0.005) @ rot('y', 26) @ rot('x', -5)
    out += [(m, g.xf(H)) for m, g in helmet() + plume()]
    W = shift(0.030, 0.058, 0.030) @ rot('y', 14) @ rot('z', -5)
    out += [(m, g.xf(W)) for m, g in sword()]
    line = S.curve([(0.185, 0.030, 0.000), (0.225, 0.004, 0.070), (0.330, 0.003, 0.055), (0.420, 0.003, 0.020), (0.435, 0.003, -0.085), (0.340, 0.003, -0.150), (0.230, 0.003, -0.145)], 3)
    out.append(('leather', ribbon(line, [(0, 1, 0)] * len(line), 0.034, 0.006)))
    out += [('bronze', stud(0.0115, 0.45, 8).xf(shift(line[k][0], line[k][1] + 0.0055, line[k][2]))) for k in (4, 6, 10, 12, 14)]
    out.append(('bronze', ring(0.0215, 0.0045, 10, 3, 0.75).xf(shift(0.222, 0.0075, -0.144) @ rot('y', 8) @ rot('x', 90))))
    return out + [(m, g.xf(shift(0.345, 0.002, 0.125) @ rot('y', 192))) for m, g in gloves()]
