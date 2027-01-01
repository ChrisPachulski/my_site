# The loaf in her basket, the baker's wife's (people/knot-c/loaf.py), on this sheet; basket.py makes it smaller. Round, cut into eight before it was baked, with a string's furrow round its side, as the loaves of Pompeii are. 236 mm across, about a kilo.
#   loaf(rows, sides) -> V, T, uv (metres on its own two rounds of the sheet), N; y up, its foot at nought          painted(x, y) -> colour, relief in metres of the sheet, gloss and where it is
import math

import numpy as np

from paint import grain, rgb
from wear import TAU, normals, smooth

R = 0.118
TOP, FOOT = (1.310, 0.650, 0.148), (1.560, 0.600, 0.086)     # each half of the crust laid out round its pole: the middle on the sheet, and how far out
LINE = np.array([(0, 0.0780), (0.28, 0.0768), (0.52, 0.0715), (0.72, 0.0625), (0.87, 0.0510), (0.965, 0.0400), (1.0, 0.0318), (0.982, 0.0262), (0.968, 0.0238), (0.990, 0.0205), (1.0, 0.0150), (0.980, 0.0075), (0.925, 0.0022), (0.80, 0.0), (0.45, 0.0012), (0, 0.0020)])
RIM = 0.0238                                                 # the furrow: above it the one round, below it the other
CUTS = np.radians([4, 47, 95, 137, 184, 229, 272, 318])


def line(n=400):
    """Its outline from pole to pole, evenly: how far out, how high, how far along it, and where the furrow is."""
    t = np.linspace(0, len(LINE) - 1, 4000)
    P = np.stack([np.interp(t, np.arange(len(LINE)), LINE[:, 0] * R), np.interp(t, np.arange(len(LINE)), LINE[:, 1])], 1)
    k = np.exp(-0.5 * (np.arange(-150, 151) / 60) ** 2)
    P = np.stack([np.convolve(np.r_[np.full(150, 0) - P[150:0:-1, 0] if c == 0 else P[150:0:-1, 1], P[:, c], -P[-2:-152:-1, 0] if c == 0 else P[-2:-152:-1, 1]], k / k.sum(), 'valid') for c in (0, 1)], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    g = np.linspace(0, s[-1], n)
    P = np.stack([np.interp(g, s, P[:, c]) for c in (0, 1)], 1)
    low = np.flatnonzero((P[:, 1] < 0.034) & (P[:, 1] > 0.016))
    return P[:, 0], P[:, 1], g, g[low[P[low, 0].argmin()]]


OUT, HIGH, ALONG, WAIST = line()


def cut(out, th):
    """How far a spot is from the nearest cut, metres, and how much of a cut there is there."""
    wander = 0.05 * np.sin(out * 60 + 3 * th)
    d = np.min([np.abs(np.angle(np.exp(1j * (th - c + wander)))) for c in CUTS], axis=0)
    return out * np.sin(np.minimum(d, 1.5)), smooth(out, 0.004, 0.022) * smooth(out, 0.985 * R, 0.80 * R)


def risen(out, th):
    """What oven and knife did to the round: each piece swollen its own way, the cuts opened, their lips turned up."""
    d, much = cut(out, th)
    own = np.interp(th % TAU, np.r_[CUTS, CUTS[0] + TAU], [0.4, 1.0, 0.1, 0.7, 0.3, 0.9, 0.5, 0.2, 0.4])
    up = 0.0030 * own * np.sin(np.clip(out / R, 0, 1) * math.pi) + 0.0050 * smooth(d, 0.004, 0.024) * np.sin(np.clip(out / R, 0, 1) * math.pi) ** 0.7
    return up - much * (0.0125 * np.exp(-(d / 0.0052) ** 2) - 0.0022 * np.exp(-((d - 0.0105) / 0.0036) ** 2)) - 0.0030 * np.exp(-(out / 0.012) ** 2)


def loaf(rows=24, sides=80):
    s = np.linspace(0, ALONG[-1], 3 * rows)
    s = np.unique(np.r_[s[np.linspace(0, len(s) - 1, rows).round().astype(int)], WAIST])
    th = np.linspace(0, TAU, sides + 1)
    V, uv, T, n = [], [], [], 0
    for up in (True, False):
        g = s[s <= WAIST + 1e-9] if up else s[s >= WAIST - 1e-9]
        out, high = np.interp(g, ALONG, OUT)[:, None], np.interp(g, ALONG, HIGH)[:, None]
        wide = 1 + 0.022 * np.sin(2 * th + 0.7) + 0.012 * np.sin(3 * th + 2) + 0.006 * np.sin(7 * th)
        y = high + (risen(out, th) * smooth(high, 0.028, 0.045) if up else 0)
        side = out + 0.0016 * np.sin(5 * th + 1) * smooth(out, 0.6 * R, R)
        V.append(np.stack(np.broadcast_arrays(np.sin(th) * side * wide, y, np.cos(th) * side * wide), -1).reshape(-1, 3))
        cx, cy, far = TOP if up else FOOT
        r = (g / WAIST if up else (ALONG[-1] - g) / (ALONG[-1] - WAIST))[:, None] * (far - 0.012)
        uv.append(np.stack([cx + np.sin(th) * r, cy + np.cos(th) * r], -1).reshape(-1, 2))
        I = np.arange(len(g) * (sides + 1)).reshape(len(g), -1) + n      # noqa: E741
        a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
        T += [np.stack([a, b, c], 1), np.stack([a, c, d], 1)]
        n += I.size
    V, uv, T = np.concatenate(V), np.concatenate(uv), np.concatenate(T)
    area = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
    T = T[area > 1e-10]
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (f * (V[T].mean(1) - [0, 0.035, 0])).sum() < 0:
        T = T[:, ::-1]
    _, spot = np.unique(np.round(V / 1e-6).astype(np.int64), axis=0, return_inverse=True)
    spot = spot.ravel()
    N = normals(np.stack([np.bincount(spot, V[:, c]) / np.bincount(spot) for c in range(3)], 1), spot[T])[spot]
    return V, T, uv, N


def painted(x, y):
    """Its two rounds: x, y in metres of the sheet."""
    out = []
    for up, (cx, cy, far) in ((True, TOP), (False, FOOT)):
        u, v = x - cx, y - cy
        r, th = np.hypot(u, v), np.arctan2(u, v)
        on = r < far
        s = r / (far - 0.012) * (WAIST if up else ALONG[-1] - WAIST)
        big = (far - 0.012) / (WAIST if up else ALONG[-1] - WAIST)      # metres of the sheet to one of the loaf
        s = s if up else ALONG[-1] - s
        rr, high = np.interp(s, ALONG, OUT), np.interp(s, ALONG, HIGH)
        k = 1 / (x[0, 1] - x[0, 0])
        q = lambda *mm, seed: grain(x.shape, *[m / 1000 * big * k for m in mm], seed=seed)      # noqa: E731    sizes in millimetres of the loaf
        slow, mid, fine, dot = q(14, seed=201 + up), q(4.0, seed=203 + up), q(1.3, seed=205 + up), q(0.55, seed=207 + up)
        crust = rgb('#6d4a2d') * (1 + 0.10 * slow + 0.07 * mid + 0.05 * fine)[..., None]
        relief = 0.00030 * mid + 0.00016 * fine + 0.00007 * dot
        net = np.exp(-(q(2.4, seed=209 + up) / 0.10) ** 2) * smooth(slow, -0.4, 1.0)      # where it cooled the crust has crazed
        blister = smooth(q(1.1, seed=211 + up), 1.7, 2.6)
        if up:
            d, much = cut(rr, th)
            d = d + 0.0008 * mid + 0.0004 * fine
            dark = smooth(d, 0.006, 0.020) * smooth(rr, 0.02, 0.05) * smooth(high, 0.036, 0.055) * smooth(slow + 0.5 * mid, -1.2, 1.2)
            crust = crust * (1 - 0.62 * dark[..., None]) + rgb('#482a18') * 0.62 * dark[..., None]
            lip = much * np.exp(-((d - 0.0085) / 0.0022) ** 2) * smooth(mid, -1.0, 0.8)
            crust = crust * (1 - 0.60 * lip[..., None]) + rgb('#3d1c0b') * 0.60 * lip[..., None]
            torn = much * smooth(d, 0.0066, 0.0044)
            crumb = rgb('#b98f58') * (1 + 0.10 * fine + 0.09 * mid - 0.14 * smooth(q(0.9, seed=215), 0.9, 2.0))[..., None]
            crust = crust * (1 - 0.86 * torn[..., None]) + crumb * 0.86 * torn[..., None]
            relief += torn * (0.00050 * fine + 0.00055 * mid - 0.0006 * smooth(q(0.9, seed=215), 0.9, 2.0))
            flour = np.clip(smooth(slow + 0.7 * mid + 0.35 * fine, -1.4, 1.9) * smooth(d, 0.003, 0.012) * 0.74 + 0.30 * smooth(high, 0.044, 0.030), 0, 1) * (0.55 + 0.45 * smooth(dot + 0.6 * fine, -1.8, 1.6))
            pale = smooth(high, 0.046, 0.030)                 # its side, that the next loaf kept from browning
            crust = crust * (1 - 0.45 * pale[..., None]) + rgb('#a67a45') * 0.45 * pale[..., None]
        else:
            flat = smooth(high, 0.006, 0.001)
            crust = crust * (1 - 0.45 * flat[..., None]) + rgb('#5f3a1d') * 0.45 * flat[..., None]
            scorch = flat * smooth(slow, 0.3, 1.6)
            crust = crust * (1 - 0.55 * scorch[..., None]) + rgb('#2d170b') * 0.55 * scorch[..., None]
            flour = 0.55 * smooth(mid + 0.8 * slow, 0.0, 1.8) * smooth(dot + 0.6 * fine, -1.0, 0.9)
        crust = crust * (1 - 0.30 * net[..., None]) * (1 + 0.16 * blister[..., None])
        relief = relief - 0.00028 * net + 0.00045 * blister
        crust = crust * (1 - 0.78 * flour[..., None]) + rgb('#c3b69c') * 0.78 * flour[..., None]
        shine = np.clip(0.30 + 0.10 * fine - 0.24 * flour, 0.03, 0.5)
        out.append((on, crust, relief * big, shine))
    return out
