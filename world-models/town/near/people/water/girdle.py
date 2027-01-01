# Her girdle: a length of red wool wound twice round her and tied before her, a little to her left, its two ends hanging over the skirt with a tassel of undyed threads at each.
#   girdle(X, quads, lines, mid) -> Piece      X: the corners of the tunic it is tied over; lines: what windings() says of that tunic before it was drawn in; mid: her middle there
#   drawn(X, mid, lines, blouse) -> the tunic's corners as it holds them, which come first
import math

import numpy as np
from scipy.spatial import cKDTree

import wear
from shape import TWILL
from wear import joined, rod, swept, unit

# On the sheet, metres: the winding and the knot, the two ends, the tassels. x, y, wide, tall
BAND, ENDS, TUFT = (0.860, 1.245, 1.160, 0.085), ((0.040, 0.800, 0.300, 0.050), (0.040, 0.880, 0.300, 0.050)), (0.400, 0.800, 0.100, 0.050)
TIED = 11.0                                                  # degrees to her left of her middle
CLOTH = 0.024                                                # metres of gathered wool between her and the girdle, at most


DEG = np.linspace(-180, 180, 97)[:-1]
K = np.exp(-0.5 * (np.arange(-7, 8) / 2.4) ** 2)
K /= K.sum()


def about(X, mid):
    return np.degrees(np.arctan2(X[:, 0] - mid[0], X[:, 2] - mid[1])), np.hypot(X[:, 0] - mid[0], X[:, 2] - mid[1])


def windings(X, mid, at, trunk):
    """How high each of the two turns lies at each of DEG, and how far out: where the tunic is drawn in, its folds bridged, but never further than CLOTH from herself (trunk: her corners). Without that it lay
    5 cm off her where the tunic is bunched, and the hand on it stood in a pit."""
    (a, r), rad, out = about(X, mid), np.radians(DEG), []
    for go, (up, tilt, off) in enumerate(((-0.011, 0.007, 0.0030), (0.012, -0.009, 0.0105))):
        y = at - 0.012 * np.cos(rad) + up + tilt * np.sin(rad + 0.8 * go) + 0.002 * np.sin(3 * rad + go)
        near = np.abs(X[:, 1] - np.interp(a, DEG, y, period=360)) < 0.014
        d = np.abs((a[None, near] - DEG[:, None] + 180) % 360 - 180)
        q = np.array([np.percentile(r[near][w < 6], 60) if (w < 6).sum() > 2 else np.nan for w in d])
        q = np.interp(DEG, DEG[np.isfinite(q)], q[np.isfinite(q)], period=360)
        for _ in range(2):
            q = np.maximum(q, np.convolve(np.pad(q, 7, 'wrap'), K, 'valid'))
        b, s = about(trunk, mid)
        near = np.abs(trunk[:, 1] - np.interp(b, DEG, y, period=360)) < 0.020
        d = np.abs((b[None, near] - DEG[:, None] + 180) % 360 - 180)
        her = np.array([s[near][w < 8].max() if (w < 8).any() else np.nan for w in d])
        her = np.interp(DEG, DEG[np.isfinite(her)], her[np.isfinite(her)], period=360)
        q = np.minimum(q, her + CLOTH)
        out.append((y, np.convolve(np.pad(q, 7, 'wrap'), K, 'valid') + off + 0.0012 * np.sin(5 * rad + 2 * go)))
    return out


def under(P, mid, most):
    """P, none of it further out than most from her middle. What lies over what stays so: all of it at one depth, the folds came through each other."""
    a, r = about(P, mid)
    flat = np.stack([np.radians(a) * 0.15, P[:, 1]], 1)      # laid flat about her: round her, up
    go = np.flatnonzero(most < 1.0)
    near = cKDTree(flat[go]).query_ball_point(flat[go], 0.012)
    r_, top, even = r[go], np.array([r[go][q].max() for q in near]), most[go]
    for _ in range(3):                                        # both go evenly from spot to spot: where they jumped the cloth looked torn
        top, even = [np.array([v[q].mean() for q in near]) for v in (top, even)]
    top = np.maximum(top, r_)
    out = r.copy()
    out[go] = np.minimum(r_, even - 0.60 * np.minimum(top - r_, 0.060))
    Q = P.copy()
    Q[:, [0, 2]] = np.array(mid) + (P[:, [0, 2]] - mid) * (out / np.maximum(r, 1e-6))[:, None]
    return Q


def drawn(X, mid, lines, blouse):
    """The tunic as it is held by the girdle: nothing of it stands out through the turns, and above and below them it swells out again. blouse: how far up from the girdle's line each corner was cut; what
    of it hangs out below is tucked in behind the skirt."""
    a, _ = about(X, mid)
    most = np.full(len(X), 9.0)
    for y, q in lines:
        d = X[:, 1] - np.interp(a, DEG, y, period=360)
        over = (0.009 + 0.006 * np.sin(np.radians(3 * a) + 1.0)) * (1 - 1.6 * np.exp(-((a - TIED) / 20) ** 2))      # here and there the blouse hangs a little way over its upper edge, but not on the knot
        d = np.maximum(np.where(d > 0, 2.2 * (d - 0.021 + over), -d - 0.021), 0)
        low = X[:, 1] < np.interp(a, DEG, y, period=360)     # what is caught under it does not hang out in a roll below
        most = np.minimum(most, np.interp(a, DEG, q, period=360) - 0.0070 + np.where(low, 0.5 * d + 40 * np.maximum(d - 0.06, 0), 1.1 * d + 40 * np.maximum(d - 0.03, 0)))
    Q = under(X, mid, most)
    low = X[:, 1] - np.interp(a, DEG, (lines[0][0] + lines[1][0]) / 2, period=360)
    tuck = 0.035 * wear.smooth(low, -0.008, -0.028) * wear.smooth(blouse, 0.0, 0.020)
    _, r = about(Q, mid)
    Q[:, [0, 2]] = np.array(mid) + (Q[:, [0, 2]] - mid) * ((r - tuck) / np.maximum(r, 1e-6))[:, None]
    return Q


def beneath(P, hand, mid, gap):
    """P, drawn in to lie gap under the hand that rests on it; hand: its corners."""
    (a, _), (b, s) = about(P, mid), about(hand, mid)
    wide = float(np.median(s))
    flat = lambda q, y: np.stack([np.radians(q) * wide, y], 1)      # noqa: E731    laid flat about her: round her, up
    at, down = flat(a, P[:, 1]), flat(b, hand[:, 1])
    near, most = cKDTree(down).query_ball_point(at, 0.070), np.full(len(P), 9.0)
    for i, q in enumerate(near):
        if q:                                                 # and it comes up again slowly round the hand
            most[i] = (s[q] - gap + 1.3 * np.maximum(np.linalg.norm(down[q] - at[i], axis=1) - 0.014, 0)).min()
    return under(P, mid, most)


def girdle(X, quads, lines, mid):
    skirt, rad = wear.tree((X, quads)), np.radians(DEG)
    parts, deg = [], DEG
    for go, (y, q) in enumerate(lines):
        P = np.stack([mid[0] + np.sin(rad) * q, y, mid[1] + np.cos(rad) * q], 1)
        out = np.stack([np.sin(rad), 0.10 * np.sin(4 * rad + go), np.cos(rad)], 1)
        parts.append(swept(P, out, 0.040 + 0.004 * np.sin(2 * rad + go), 0.0050, BAND[:2], BAND[2:], True, bow=0.30))

    def on(d, off=0.0, dy=0.0):
        y, q = [np.interp(d, deg, (lines[0][j] + lines[1][j]) / 2) for j in (0, 1)]
        return np.array([mid[0] + math.sin(math.radians(d)) * (q + off), y + dy, mid[1] + math.cos(math.radians(d)) * (q + off)])
    out = np.array([math.sin(math.radians(TIED)), 0, math.cos(math.radians(TIED))])
    side = np.array([out[2], 0, -out[0]])                     # her left
    Y = np.array([0, 1.0, 0])

    def soft(P, n):
        P = np.asarray(P, float)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        g = np.linspace(0, s[-1], n)
        P = np.stack([np.interp(g, s, P[:, j]) for j in range(3)], 1)
        for _ in range(10):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        return P
    c = on(TIED)
    # the knot: one end up behind both windings, over them and through, and the other across it
    P = soft([c + Y * 0.028 - out * 0.026, c + Y * 0.035 + out * 0.003, c + Y * 0.018 + out * 0.017 + side * 0.002, c - Y * 0.004 + out * 0.021 + side * 0.004, c - Y * 0.026 + out * 0.014 + side * 0.004, c - Y * 0.037 + out * 0.001, c - Y * 0.030 - out * 0.026], 18)
    parts.append(swept(P, unit(P - (c - out * 0.02)), 0.031 + 0.005 * np.cos(np.linspace(-2, 2, 18)), 0.0075, BAND[:2], (0.10, BAND[3]), bow=0.45))
    P = soft([c - side * 0.036 - Y * 0.004 - out * 0.004, c - side * 0.024 + Y * 0.002 + out * 0.009, c + out * 0.0155 - Y * 0.012, c + side * 0.022 - Y * 0.016 + out * 0.009, c + side * 0.034 - Y * 0.012 - out * 0.004], 14)
    parts.append(swept(P, unit(P - (c - out * 0.02)), 0.022, 0.0070, (BAND[0] + 0.2, BAND[1]), (0.09, BAND[3]), bow=0.40))
    rng = np.random.default_rng(8)
    for g, long, uv in ((-1, 0.215, ENDS[0]), (1, 0.180, ENDS[1])):
        t = np.linspace(0, 1, 30)
        across = g * (0.007 + 0.030 * t ** 0.7) + 0.005 * np.sin(5 * t + g)
        P = []
        for x, y in zip(across, -0.022 - long * t):
            o = c + side * x + Y * y
            hit = skirt.ray_cast(wear.Vector(o + out * 0.14), wear.Vector(-out), 0.24)[0]
            P.append(np.array(hit) if hit is not None else o)
        P = np.array(P)
        for _ in range(24):                                   # it hangs over the folds and not into them
            m = P.copy()
            m[1:-1] = (P[:-2] + P[2:]) / 2
            P += out * np.maximum((m - P) @ out, 0)[:, None]
        P += out * (0.0115 + 0.006 * np.exp(-t / 0.10))[:, None]
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        way = unit(np.gradient(P, axis=0))
        lean = unit(out + side * g * (0.55 * np.sin(4.2 * t + 0.6 * g) * t)[:, None] - way * ((out + 0 * way) * way).sum(1, keepdims=True))
        wide = 0.020 + 0.019 * t ** 0.6
        parts.append(swept(P, lean, wide, 0.0032, uv[:2], uv[2:], bow=0.15))
        foot, cross = P[-1], unit(np.cross(way[-1], lean[-1]))
        for u in np.linspace(-0.46, 0.46, 13):                # its warp, undyed, twisted two and two
            e = foot + cross * u * wide[-1] + rng.normal(0, 0.0006, 3)
            tall = rng.uniform(0.022, 0.032)
            s_ = np.array([0, 0.3, 0.7, 1.0])
            Q = e + np.outer(-s_ * tall, Y) + np.outer(s_ ** 1.5, cross * u * 0.010 + out * rng.normal(0.001, 0.002)) + out * 0.0012
            parts.append(rod(Q, [0.0015, 0.0014, 0.0013, 0.0008], TUFT[:2], TUFT[2:], 5, False))
    p = joined(parts)
    p.kind[:] = TWILL
    print('GIRDLE', len(p.T), 'triangles')
    return p
