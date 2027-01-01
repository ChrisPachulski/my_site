# Her girdle: a band woven on tablets, wound once round her, tied before her a little to her right, its two ends hanging with their warp left long.
# How the tunic is held by it, and how an end lies on the skirt, is from near-water's girdle (people/water/girdle.py).
#   drawn(X, mid, at) -> the tunic's corners as it holds them, which come first          band(X, quads, line, mid) -> Piece      line: what lies() says of the tunic before it was drawn in
import math

import numpy as np

import wear
from shape import TWILL
from wear import joined, rod, swept, unit

BAND, ENDS, TUFT = (0.040, 0.960, 1.050, 0.060), ((0.040, 1.040, 0.420, 0.050), (0.520, 1.040, 0.420, 0.050)), (1.000, 1.040, 0.100, 0.050)      # on the sheet, metres: x, y, wide, tall
TIED, WIDE = -13.0, 0.034                                    # degrees to her left of her middle; how broad it is woven
DEG = np.linspace(-180, 180, 97)[:-1]
K = np.exp(-0.5 * (np.arange(-7, 8) / 2.4) ** 2)
K /= K.sum()


def about(X, mid):
    return np.degrees(np.arctan2(X[:, 0] - mid[0], X[:, 2] - mid[1])), np.hypot(X[:, 0] - mid[0], X[:, 2] - mid[1])


def lies(X, mid, at):
    """How high the band is at each of DEG, and how far out: where the tunic is drawn in, its folds bridged."""
    (a, r), rad = about(X, mid), np.radians(DEG)
    y = at - 0.014 * np.cos(rad) + 0.005 * np.sin(rad + 0.6)
    near = np.abs(X[:, 1] - np.interp(a, DEG, y, period=360)) < 0.014
    d = np.abs((a[None, near] - DEG[:, None] + 180) % 360 - 180)
    q = np.array([np.percentile(r[near][w < 6], 60) if (w < 6).sum() > 2 else np.nan for w in d])
    q = np.interp(DEG, DEG[np.isfinite(q)], q[np.isfinite(q)], period=360)
    for _ in range(2):
        q = np.maximum(q, np.convolve(np.pad(q, 7, 'wrap'), K, 'valid'))
    return y, np.convolve(np.pad(q, 7, 'wrap'), K, 'valid') + 0.0030


def held_up(X, ids, h, at, rounds):
    """What of the tunic is above her waist when it lies flat stays above the band: drawn up through it, the cloth had sunk below it again in a pouch."""
    P = X.copy()
    for I in ids:                                            # noqa: E741
        for c in range(I.shape[1]):
            col = I[:, c][I[:, c] >= 0]
            if len(col) < 0.8 / h:
                continue                                     # a sleeve
            low = np.flatnonzero(X[col[::-1], 1] >= at - 0.030)[0]      # from the hem up, the first corner near the band
            up = col[::-1][low:]
            P[up, 1] = np.maximum(P[up, 1], at - 0.030 + np.minimum(np.arange(len(up)) * h * 0.9, 0.056))
    return X + wear.eased(P - X, rounds, 2)


def drawn(X, mid, at):
    """The tunic as the band holds it: nothing stands out through it, and above and below it the cloth swells out again, above it hanging over here and there."""
    a, r = about(X, mid)
    y, q = lies(X, mid, at)
    d = X[:, 1] - np.interp(a, DEG, y, period=360)
    over = 0.007 + 0.007 * np.sin(np.radians(3 * a) + 2.2)
    d = np.maximum(np.where(d > 0, 2.2 * (d - WIDE / 2 + over), -d - WIDE / 2 - 0.001), 0)
    most = np.interp(a, DEG, q, period=360) - 0.0060 + 1.1 * d + 40 * np.maximum(d - 0.03, 0)
    f = np.minimum(1, most / np.maximum(r, 1e-6))[:, None]
    P = X.copy()
    P[:, [0, 2]] = np.array(mid) + (X[:, [0, 2]] - mid) * f
    return P


def soft(P, n):
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    g = np.linspace(0, s[-1], n)
    P = np.stack([np.interp(g, s, P[:, j]) for j in range(3)], 1)
    for _ in range(8):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return P


def band(X, quads, line, mid):
    skirt, rad = wear.tree((X, quads)), np.radians(DEG)
    y, q = line
    P = np.stack([mid[0] + np.sin(rad) * q, y, mid[1] + np.cos(rad) * q], 1)
    parts = [swept(P, np.stack([np.sin(rad), 0.08 * np.sin(3 * rad), np.cos(rad)], 1), WIDE + 0.002 * np.sin(2 * rad), 0.0032, BAND[:2], BAND[2:], True, bow=0.15)]

    def on(d, off=0.0, dy=0.0):
        far = np.interp(d, DEG, q) + off
        return np.array([mid[0] + math.sin(math.radians(d)) * far, np.interp(d, DEG, y) + dy, mid[1] + math.cos(math.radians(d)) * far])
    out = np.array([math.sin(math.radians(TIED)), 0, math.cos(math.radians(TIED))])
    side, Y, c = np.array([out[2], 0, -out[0]]), np.array([0, 1.0, 0]), on(TIED)
    # a flat knot: one end up behind the band, over it and down; the other across under it
    P = soft([c + Y * 0.024 - out * 0.002, c + Y * 0.023 + out * 0.009, c + Y * 0.010 + out * 0.016 + side * 0.002, c - Y * 0.006 + out * 0.018 + side * 0.003, c - Y * 0.020 + out * 0.012 + side * 0.003, c - Y * 0.026 + out * 0.003], 16)
    parts.append(swept(P, unit(P - (c - out * 0.02)), 0.026 + 0.004 * np.cos(np.linspace(-2, 2, 16)), 0.0052, BAND[:2], (0.09, BAND[3]), bow=0.35))
    P = soft([c - side * 0.030 - Y * 0.002 + out * 0.003, c - side * 0.020 + out * 0.011, c + out * 0.0135 - Y * 0.010, c + side * 0.020 - Y * 0.013 + out * 0.010, c + side * 0.028 - Y * 0.010 + out * 0.002], 14)
    parts.append(swept(P, unit(P - (c - out * 0.02)), 0.020, 0.0050, (BAND[0] + 0.3, BAND[1]), (0.08, BAND[3]), bow=0.35))
    rng = np.random.default_rng(18)
    for g, long, uv in ((-1, 0.330, ENDS[0]), (1, 0.265, ENDS[1])):
        t = np.linspace(0, 1, 40)
        across = g * (0.006 + 0.021 * t ** 0.8) + 0.006 * np.sin(4 * t + g) * t
        P = []
        for x, dy in zip(across, -0.018 - long * t):
            o = c + side * x + Y * dy
            hit = skirt.ray_cast(wear.Vector(o + out * 0.14), wear.Vector(-out), 0.24)[0]
            P.append(np.array(hit) if hit is not None else o)
        P = np.array(P)
        for _ in range(10):                                   # it hangs over the folds and not into them
            m = P.copy()
            m[1:-1] = (P[:-2] + P[2:]) / 2
            P += out * np.maximum((m - P) @ out, 0)[:, None]
        P += out * (0.0042 + 0.010 * np.exp(-t / 0.08))[:, None]
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        way = unit(np.gradient(P, axis=0))
        lean = unit(out + side * g * (0.40 * np.sin(5.0 * t + 0.9 * g) * t)[:, None] - way * ((out + 0 * way) * way).sum(1, keepdims=True))
        wide = np.interp(t, [0, 0.12, 1], [0.020, 0.031, 0.033])
        parts.append(swept(P, lean, wide, 0.0026, uv[:2], uv[2:], bow=0.10))
        foot, cross = P[-1], unit(np.cross(way[-1], lean[-1]))
        for u in np.linspace(-0.44, 0.44, 8):                 # the warp, plaited in small bunches
            tall = rng.uniform(0.050, 0.068)
            s_ = np.array([0, 0.25, 0.55, 0.88, 0.93, 1.0])
            Q = foot + cross * u * wide[-1] + np.outer(-s_ * tall, Y) + np.outer(s_ ** 1.5, cross * (u * 0.012 + rng.normal(0, 0.003)) + out * rng.normal(0.001, 0.002)) + out * 0.0010
            parts.append(rod(Q, [0.0017, 0.0016, 0.0015, 0.0014, 0.0024, 0.0009], TUFT[:2], TUFT[2:], 5, False))
    p = joined(parts)
    p.kind[:] = TWILL
    print('GIRDLE', len(p.T), 'triangles')
    return p
