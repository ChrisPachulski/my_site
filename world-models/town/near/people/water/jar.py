# Her water jar: thrown on a wheel of coarse red clay, two strap handles, full, and wet where the water ran over the lip.
#   jar(rings, sides) -> (V, T, uv, N) in metres, standing on its foot at 0, its handles along x; uv: (round, down) 0 to 1, the handles' own strip under it
#   line() -> the line it is turned from, foot to water: (half its width, its height) a row, evenly along it
#   stands(fig, V, J) -> 4x4: where the town's figure has it on her left shoulder (forecourt.py, jar_on_shoulder), let down onto this body's
import math

import numpy as np

import body
from body import unit

HIGH, SCALE = 0.400, 0.942                                    # metres; how large she is beside the figures' 1.72 m
# half its width at each height, from the foot up the outside, over the lip and down inside to the water
OUT = [(0.0465, 0.000), (0.0480, 0.004), (0.0470, 0.011), (0.0435, 0.016), (0.0520, 0.034), (0.0800, 0.078), (0.1060, 0.130), (0.1220, 0.180), (0.1275, 0.224), (0.1210, 0.264),
       (0.1020, 0.298), (0.0750, 0.324), (0.0540, 0.340), (0.0460, 0.354), (0.0445, 0.368), (0.0480, 0.378), (0.0585, 0.384), (0.0605, 0.391), (0.0580, 0.398), (0.0520, 0.400)]
IN = [(0.0450, 0.396), (0.0395, 0.384), (0.0375, 0.366), (0.0385, 0.350)]
WATER = 0.352


def curve(P, n):
    """n points along a soft line through P, as far apart as each other."""
    P = np.asarray(P, float)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    t = np.linspace(0, 1, 13)[:-1, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])]
    R = np.concatenate([*out, P[-1:]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]
    g = np.linspace(0, s[-1], n)
    return np.stack([np.interp(g, s, R[:, k]) for k in range(R.shape[1])], 1)


def facing(V, T):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, T[:, k], f)
    return N


def grid(P, uv, out):
    """A net of rows by columns as triangles that look the way out(V) says."""
    m, n = P.shape[:2]
    I = np.arange(m * n).reshape(m, n)                        # noqa: E741
    a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    V, T = P.reshape(-1, 3), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (f * out(V)[T].sum(1)).sum() < 0:
        T = T[:, ::-1]
    N = facing(V, T).reshape(m, n, 3)
    if np.allclose(P[:, 0], P[:, -1]):                        # it closes on itself: no seam in the light
        N[:, 0] = N[:, -1] = N[:, 0] + N[:, -1]
    return V, T, uv.reshape(-1, 2), unit(N.reshape(-1, 3))


def line(rings, inner=6):
    return np.concatenate([curve(OUT, rings), curve([OUT[-1], *IN], inner)[1:]])


def jar(rings=42, sides=84):
    q = np.random.default_rng(41)
    a = np.linspace(0, 2 * math.pi, sides + 1)
    p1, p2, p3 = q.random(3) * 2 * math.pi
    L = line(rings)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    s /= s[-1]
    # no hand's work is round: a slow lean of the neck, a belly a little fuller to one side, the ridges the fingers left
    y = L[:, 1]
    ridge = 0.00065 * np.sin(2 * math.pi * y / 0.0165 + 1.2 * np.sin(y * 31)) * np.clip((y - 0.03) / 0.04, 0, 1) * np.clip((0.37 - y) / 0.03, 0, 1) * (np.arange(len(L)) < rings)
    r = (L[:, 0] + ridge)[:, None] * (1 + 0.010 * np.cos(2 * a + p1) * np.sin(math.pi * y / HIGH)[:, None] + 0.006 * np.cos(3 * a + p2) + 0.014 * np.cos(2 * a + p3) * (y > 0.37)[:, None])
    P = np.stack([r * np.cos(a) + 0.0045 * (y / HIGH)[:, None] ** 2, y[:, None] + 0.0016 * np.sin(a + p2) * (y / HIGH)[:, None], r * np.sin(a)], -1)
    P[:, -1] = P[:, 0]
    uv = np.stack(np.broadcast_arrays(a / (2 * math.pi), 0.84 * (1 - s[:, None])), -1)
    axis = lambda V: V * [1, 0, 1] * np.where(np.arange(len(V)) < rings * (sides + 1), 1, -1)[:, None]      # noqa: E731
    parts = [grid(P, uv, axis)]
    for at, up, u0 in ((P[0], -1, 0.03), (None, 1, 0.10)):    # its underside, and the water in its neck
        ring = at if at is not None else np.stack([0.0390 * np.cos(a) + 0.004, np.full(sides + 1, WATER), 0.0390 * np.sin(a)], -1)
        mid = ring[:-1].mean(0) + [0, 0.004 if up < 0 else 0, 0]
        net = np.stack([ring, mid + (ring - mid) * 0.5, np.tile(mid, (sides + 1, 1)) + (ring - mid) * 0.02])
        parts.append(grid(net, np.stack([u0 + 0.015 * np.cos(np.tile(a, (3, 1))) * [[1], [0.5], [0.02]], 0.981 + 0.010 * np.sin(np.tile(a, (3, 1))) * [[1], [0.5], [0.02]]], -1), lambda V, u=up: np.tile([0.0, u, 0.0], (len(V), 1))))
    for k, g in enumerate((-1, 1)):                           # a strap pulled from the clay, pressed on with a thumb below
        path = curve(np.array([(0.033, 0.363, 0), (0.058, 0.3705, 0), (0.083, 0.366, 0), (0.099, 0.346, 0), (0.1045, 0.320, 0.001 * g), (0.105, 0.296, 0.002 * g), (0.1075, 0.274, 0.003 * g)]) * [g, 1, 1], 20)
        way = unit(np.gradient(path, axis=0))
        side = unit(np.cross(way, [0, 0, 1.0]))
        t = np.linspace(0, 1, len(path))
        wide = 0.0135 + 0.0065 * np.exp(-(t / 0.10) ** 2) + 0.0085 * np.exp(-((1 - t) / 0.09) ** 2)
        thick = 0.0068 + 0.0040 * np.exp(-(t / 0.08) ** 2) - 0.0016 * np.exp(-((1 - t) / 0.06) ** 2)
        b = np.linspace(0, 2 * math.pi, 15)
        groove = 1 - 0.20 * np.exp(-((np.cos(b) - 1) / 0.12) ** 2) - 0.10 * np.exp(-((np.cos(b) + 1) / 0.12) ** 2)      # a finger's furrow down its back
        H = path[:, None] + side[:, None] * (np.cos(b) * groove)[None, :, None] * thick[:, None, None] + np.array([0, 0, 1.0]) * np.sin(b)[None, :, None] * wide[:, None, None]
        H[:, -1] = H[:, 0]
        mid = np.repeat(path, len(b), 0)
        parts.append(grid(H, np.stack([0.08 + 0.46 * k + 0.40 * np.tile(t[:, None], (1, len(b))), 0.862 + 0.090 * np.tile(b / (2 * math.pi), (len(t), 1))], -1), lambda V, m=mid: V - m))
    n = np.cumsum([0] + [len(p[0]) for p in parts])
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] + o for p, o in zip(parts, n)]), np.concatenate([p[2] for p in parts]), np.concatenate([p[3] for p in parts])


def turned(axis, deg):
    return body.about({'x': (1, 0, 0), 'y': (0, 1, 0)}[axis], math.radians(deg))


def stands(fig, V, pad=0.0):
    """V: what it is let down onto, her body with the thickness of her clothes; pad: how far over that its foot stays."""
    G = body.town_bones(fig)['chest']
    chest = np.array(next(b[2] for b in fig['bones'] if b[0] == 'chest'), float)
    foot = (G @ [*(chest + np.array([0.205 * 0.90, 0.205, -0.030]) * SCALE), 1])[:3]
    R = turned('y', 90) @ turned('x', 16)
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, foot
    a = np.linspace(0, 2 * math.pi, 25)[:-1]
    ring = np.concatenate([np.stack([k * 0.047 * np.cos(a), 0 * a, k * 0.047 * np.sin(a)], 1) for k in (1, 0.66, 0.33)]) @ R.T + foot
    near = [V[np.hypot(V[:, 0] - p[0], V[:, 2] - p[2]) < 0.013] for p in ring]
    gap = min(p[1] - q[q[:, 1] < p[1] + 0.08][:, 1].max() for p, q in zip(ring, near) if len(q[q[:, 1] < p[1] + 0.08]))
    M[1, 3] += pad - gap
    print('JAR foot at', M[:3, 3].round(3), 'let down by', round(gap - pad, 3))
    return M
