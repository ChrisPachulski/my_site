# What the wheelwright has that nobody else has (shape.py's first lines say how such a file is read): the shapes are gear.py's, over the apron that apron.py let fall; here is what they look like.
# Everything of leather lies where the old man's mantle does on the sheet. a, b below are metres on the thing itself, not on the sheet.
import math
import os
import sys

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gear                                                  # noqa: E402
from gear import APRON, BAND, BELT, LARGE, POCKET, PURSE, RIVET, STAFF, STRAP, THONG      # noqa: E402
from paint import grain, laid, rgb                           # noqa: E402
from shape import TUNIC_AT                                   # noqa: E402
from wear import smooth, unit                                # noqa: E402

TAN, BROWN, BLACK, PALE, ASH, THREAD = (rgb(c) for c in ('#7d5f45', '#43342a', '#1b1512', '#a58b6b', '#7f766b', '#ae9d7e'))
BIB = 0.310                                                  # metres of apron above the belt, as apron.py cuts it


def pieces(b, J, share, X, Q, folder, size):
    return gear.pieces(b, J, share, X, Q, dict(np.load(folder + '/apron.npz')), size)


def skin(P, N, W, names, J, on):
    """What the forge leaves on him: soot in the creases of his hands, thickest about the knuckles, thinner up the forearm, where he has wiped it off again."""
    n = len(P)
    up, tint, laid_, much, dull = np.zeros(n), np.ones((n, 3)), np.tile(rgb('#33271f'), (n, 1)), np.zeros(n), np.zeros(n)
    cloud, fine, streak = [grain(on.shape, size, seed=240 + i)[on] for i, size in enumerate((22, 5, (3, 18)))]
    line = np.exp(-(np.minimum(np.abs(grain(on.shape, (2.0, 9), seed=245)[on]), np.abs(grain(on.shape, (9, 2.0), seed=246)[on])) / 0.16) ** 2)
    share = lambda b: W[:, names.index(b)]                    # noqa: E731
    for g in 'LR':
        E, H = J['lowerarm01.' + g], J['wrist.' + g]
        hand, t = share('hand.' + g), ((P - E) @ (H - E)) / ((H - E) @ (H - E))
        arm = share('forearm.' + g) * smooth(t, 0.35, 1.0)
        joints = np.zeros(n)
        for f in range(1, 6):
            for j in (1, 2, 3):
                joints = np.maximum(joints, np.exp(-(np.linalg.norm(P - J[f'finger{f}-{j}.{g}'], axis=1) / 0.0125) ** 4))
        dirty = hand * (0.09 + 0.12 * smooth(cloud, -0.6, 1.4) + 0.10 * joints + line * (0.05 + 0.22 * joints)) + arm * (0.16 * smooth(cloud + 0.6 * streak, 0.2, 1.9) + 0.12 * line * smooth(cloud, -0.5, 1.0))
        much = np.maximum(much, dirty * (0.80 + 0.20 * smooth(fine, -1, 1)))
        dull = np.maximum(dull, 0.14 * hand + 0.10 * arm)
        up -= 0.00008 * hand * line
    return up, tint, laid_, much.clip(0, 0.6), dull


def over(c, much, on):
    """Colour c, and this much of another over it."""
    return c * (1 - much[..., None]) + on * much[..., None]


def sewn(c, up, d, along, at, seed=0, long=0.0050, gap=0.0032, much=1.0):
    """A row of single stitches in a sunk line. d: metres from the edge; at: how far in it runs; along: metres along it."""
    line = np.exp(-(((d - at) / 0.0016) ** 2)) * much
    t = (along + 0.0006 * np.sin(along * 210 + seed)) % (long + gap)
    on = smooth(np.abs(t - (long + gap) / 2), long / 2 + 0.0004, long / 2 - 0.0006)
    hole = smooth(np.abs(np.abs(t - (long + gap) / 2) - long / 2 - 0.0003), 0.0009, 0.0003) * smooth(np.abs(d - at), 0.0012, 0.0004) * much
    c = c * (1 - 0.42 * line * (1 - on))[..., None]
    c = over(c, 0.88 * smooth(np.abs(d - at), 0.0016, 0.0009) * on * much, THREAD * 0.86)
    return c * (1 - 0.65 * hole)[..., None], up + (0.0007 * on - 0.0008 * (1 - on)) * line - 0.0006 * hole


def ground(shape, px, seed, used=0.0, tan=TAN):
    """Hide that has been worked in: tan where it is clean, brown where it is handled, never one tone. px: texels to a metre of it; used: how far gone it is, a number or for every texel."""
    mm = px / 1000
    broad, cloud, hair = grain(shape, (74 * mm, 46 * mm), seed=seed) + 0.35 * grain(shape, 24 * mm, seed=seed + 5), grain(shape, 11 * mm, seed=seed + 1), grain(shape, 3.5 * mm, seed=seed + 2)
    pore = grain(shape, max(0.7, 0.8 * mm), seed=seed + 3)
    dark = np.clip(0.34 + used + 0.17 * broad + 0.07 * cloud + 0.05 * hair, 0, 0.95)
    c = over(np.broadcast_to(tan, (*shape, 3)), dark, BROWN)
    c = c * (1 + 0.050 * pore + 0.045 * hair + 0.030 * broad)[..., None]
    return c, 0.00013 * pore + 0.00009 * hair, cloud


def burnt(c, up, a, b, spots, rough):
    """Where sparks and hot scale fell on it: nearly black, a raised rim, scorched brown round it. spots: (across, down, how large, how long it is, which way)."""
    for x, y, r, long, way in spots:
        near = (np.abs(a - x) < r * long * 2.4) & (np.abs(b - y) < r * long * 2.4)
        i, j = np.flatnonzero(near.any(1)), np.flatnonzero(near.any(0))
        if not len(i) or not len(j):
            continue
        q = (slice(i[0], i[-1] + 1), slice(j[0], j[-1] + 1))
        u, v = a[q] - x, b[q] - y
        d = np.hypot((u * math.cos(way) + v * math.sin(way)) / long, v * math.cos(way) - u * math.sin(way)) / r + 0.20 * rough[q] + 0.16 * np.sin(3 * np.arctan2(v, u) + 40 * way)
        through = (way * 7.3) % 1 < 0.45                      # the others only marked it
        c[q] = over(c[q], 0.45 * smooth(d, 2.0, 0.9), BROWN * 0.72)
        c[q] = over(c[q], (0.88 if through else 0.58) * smooth(d, 1.10, 0.62), BLACK if through else BROWN * 0.38)
        c[q] = over(c[q], 0.20 * smooth(d, 0.45, 0.1) * through, ASH)
        deep = min(1.0, r / 0.004) * (0.75 if through else 0.18)
        up[q] += deep * (0.0007 * np.exp(-(((d - 1.0) / 0.20) ** 2)) - 0.0010 * smooth(d, 0.85, 0.4))
    return c, up


def apron(s, col, high, k):
    """The hide itself: used darkest over the belly, scuffed on whatever stands forward, burnt in groups, sewn along the bib, pale at its cut edge."""
    h, w = int(1.345 * k), int(1.262 * k)
    r = (slice(0, h), slice(0, w))
    y, x = (np.mgrid[0:h, 0:w] + 0.5) / k
    a, b = (x - APRON[0]) / LARGE, (y - APRON[1]) / LARGE
    V, T, uv, N = (s['apron.' + q] for q in ('V', 'T', 'uv', 'N'))
    e, f = uv[T[:, 1]] - uv[T[:, 0]], uv[T[:, 2]] - uv[T[:, 0]]
    T = T[np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) > 1e-9]      # its rim has one place on the sheet for all its thickness
    G, B = laid(uv / [w / k, h / k], T, w, h, 0.0)
    on = nd.binary_closing(G >= 0, iterations=2)
    d = nd.distance_transform_edt(on) / k / LARGE             # metres in from its edge
    at = nd.distance_transform_edt(G < 0, return_distances=False, return_indices=True)
    G, B = G[at[0], at[1]], B[at[0], at[1]]
    P, n = [(A[T[G]] * B[..., None]).sum(2) for A in (V, N)]
    px = k * LARGE
    blur = [nd.gaussian_filter(P[..., q], 0.030 * px, mode='nearest') for q in range(3)]
    crest = ((P - np.stack(blur, -1)) * unit(n)).sum(-1)      # above nought where it stands forward of what is round it
    rough, soft = grain((h, w), 1.6, seed=81), grain((h, w), 0.007 * px, seed=82)
    ragged = d + 0.0006 * rough + 0.0008 * soft
    belly = np.exp(-(((b - BIB - 0.04) / 0.17) ** 2 + (a / 0.25) ** 2))
    wiped = np.exp(-(((b - BIB - 0.17) / 0.10) ** 2 + ((np.abs(a) - 0.17) / 0.07) ** 2))      # where he wipes his hands, on both thighs
    c, up, cloud = ground((h, w), px, 90, 0.34 * belly + 0.30 * wiped - 0.16 * smooth(b, 0.22, 0.02) - 0.10 * smooth(b, 0.62, 0.78))
    grime = np.clip(0.42 * wiped + 0.22 * belly, 0, 1) * smooth(cloud + 0.6 * soft, -1.0, 1.4)
    c = over(c, 0.60 * grime, BROWN * 0.62 + ASH * 0.10)
    c = over(c, 0.26 * smooth(crest, -0.001, -0.006), BROWN * 0.7)
    scuff = smooth(crest, 0.0008, 0.0060) * smooth(rough + 0.9 * soft + 0.5 * cloud, -0.5, 1.5)
    c = over(c, 0.50 * scuff, PALE * 0.92)
    ash = smooth(b, 0.52, 0.80) * smooth(soft + cloud, -0.4, 1.8)
    c = over(c, 0.34 * ash, ASH)
    q = np.random.default_rng(83)
    for _ in range(9):                                        # long smears, of a hand or of an iron carried against it
        x0, y0, way, long = q.uniform(-0.20, 0.20), q.uniform(0.16, 0.66), q.normal(1.4, 0.5), q.uniform(0.03, 0.09)
        u, v = (a - x0) * math.cos(way) + (b - y0) * math.sin(way), (b - y0) * math.cos(way) - (a - x0) * math.sin(way)
        c = over(c, 0.42 * smooth(np.abs(u) + 0.004 * soft, long, long * 0.4) * smooth(np.abs(v) + 0.0016 * rough, 0.0085, 0.002) * smooth(rough + soft, -1.3, 0.8), BROWN * 0.42)
    for _ in range(70):                                       # scratches, hardly one of them straight
        x0, y0, way, long, bow = q.uniform(-0.33, 0.33), q.uniform(0.05, 0.78), q.normal(1.3, 0.8), q.uniform(0.006, 0.040), q.normal(0, 6)
        u, v = (a - x0) * math.cos(way) + (b - y0) * math.sin(way), (b - y0) * math.cos(way) - (a - x0) * math.sin(way)
        cut = smooth(np.abs(v - bow * u * u), 0.0011, 0.0003) * smooth(np.abs(u), long, long * 0.3) * smooth(rough, -1.4, 0.2)
        c, up = over(c, 0.45 * cut, PALE), up - 0.00025 * cut
    spots = []
    for x0, y0, wide, many in ((-0.03, 0.13, 0.034, 9), (0.075, 0.235, 0.040, 11), (-0.10, 0.30, 0.030, 6), (0.03, 0.47, 0.055, 9), (0.16, 0.60, 0.050, 9), (-0.13, 0.67, 0.060, 8), (0.0, 0.42, 0.20, 12)):
        for _ in range(many):
            spots.append((x0 + q.normal(0, wide), y0 + q.normal(0, wide), 0.0011 + 0.0058 * q.random() ** 3.2, 1 + 0.8 * q.random() ** 2, q.uniform(0, math.pi)))
    c, up = burnt(c, up, a, b, spots, rough)
    # the bib is two halves sewn together, and turned over once and sewn along its top and sides
    bib = smooth(b, BIB + 0.13, BIB + 0.09)
    seam = smooth(b, BIB + 0.030, BIB + 0.015)
    c = c * (1 - 0.55 * np.exp(-((a / 0.0011) ** 2)) * seam)[..., None]
    up = up - 0.0011 * np.exp(-((a / 0.0013) ** 2)) * seam + 0.0004 * np.exp(-(((np.abs(a) - 0.005) / 0.003) ** 2)) * seam
    c, up = sewn(c, up, np.abs(a), b, 0.0048, 3, much=seam)
    side = nd.gaussian_filter(np.abs(np.gradient(d, axis=1)), 2) > nd.gaussian_filter(np.abs(np.gradient(d, axis=0)), 2)
    c, up = sewn(c, up, d, np.where(side, b, a), 0.0090, 1, much=bib)
    # cut and rubbed: pale at the very edge, darker where fingers have greased it just inside
    c = over(c, 0.24 * smooth(ragged, 0.020, 0.006) * smooth(cloud, -0.8, 0.8), BROWN)
    c = over(c, 0.80 * smooth(ragged, 0.0052, 0.0014), PALE)
    up = up - 0.0007 * smooth(d, 0.0030, 0.0)
    col[r], high[r] = c, up * LARGE
    return col, high


def strip(col, high, k, at, wide, real, seed, used=0.1, stitch=None, press=True):
    """A strap's place on the sheet, at with its size wide, which is real metres long and broad."""
    r = (slice(int((at[1] - 0.004) * k), math.ceil((at[1] + wide[1] + 0.004) * k)), slice(int((at[0] - 0.004) * k), math.ceil((at[0] + wide[0] + 0.004) * k)))
    y, x = np.mgrid[r]
    a, t = ((x + 0.5) / k - at[0]) / wide[0] * real[0], ((y + 0.5) / k - at[1]) / wide[1]
    d = np.minimum(t, 1 - t).clip(0) * real[1]
    c, up, cloud = ground(a.shape, k * wide[1] / real[1], seed, used)
    rough = grain(a.shape, (1.2, 5), seed=seed + 7)
    c = over(c, 0.30 * smooth(d, real[1] * 0.16, real[1] * 0.05), BROWN * 0.7)
    c = over(c, 0.55 * smooth(d + 0.0006 * rough, 0.0022, 0.0006), PALE)
    if press:                                                 # a line pressed along both edges
        line = np.exp(-(((d - 0.0050) / 0.0008) ** 2))
        c, up = c * (1 - 0.32 * line)[..., None], up - 0.0006 * line
    if stitch:
        for at_ in stitch:                                    # a square of stitches at an end: from here to there, metres along it
            box = np.minimum(np.minimum(a - at_[0], at_[1] - a), d - 0.004)
            c, up = sewn(c, up, box, np.where(d - 0.004 < np.minimum(a - at_[0], at_[1] - a), a, t * real[1]), 0.0014, seed, 0.0042, 0.0026)
    rub = smooth(rough + 0.6 * cloud, 0.7, 2.2) * smooth(d, 0.003, real[1] * 0.3)
    col[r], high[r] = over(c, 0.34 * rub, PALE), up * wide[1] / real[1]
    return r, a, t


def pocket(col, high, k):
    """The patch on his thigh: its mouth turned over, black with his fingers; sewn round the other three sides."""
    wide, tall = 0.290, 0.316
    r = (slice(int(POCKET[1] * k), int((POCKET[1] + tall) * k)), slice(int(POCKET[0] * k), int((POCKET[0] + wide) * k)))
    y, x = np.mgrid[r]
    a, b = ((x + 0.5) / k - POCKET[0] - 0.145) / 0.140 * 0.085, ((y + 0.5) / k - POCKET[1] - 0.006) / 0.304 * 0.190
    px = k * 1.62
    side, foot = 0.085 - np.abs(a), 0.190 - b
    d = np.minimum(side, foot).clip(0)
    hand = np.exp(-((b / 0.060) ** 2)) * smooth(np.abs(a), 0.085, 0.030)
    c, up, cloud = ground(a.shape, px, 120, 0.05 + 0.45 * hand)
    rough = grain(a.shape, 1.6, seed=127)
    c = over(c, 0.45 * hand * smooth(cloud, -1.2, 0.8), BROWN * 0.55)
    q = np.random.default_rng(128)
    c, up = burnt(c, up, a, b, [(q.uniform(-0.07, 0.07), q.uniform(0.05, 0.18), 0.0011 + 0.0045 * q.random() ** 3, 1.2, q.uniform(0, 3)) for _ in range(13)], rough)
    fold = np.exp(-(((b - 0.021) / 0.0011) ** 2))             # the turned hem of its mouth
    c, up = c * (1 - 0.45 * fold)[..., None], up + 0.0010 * smooth(b, 0.021, 0.019) - 0.0004 * fold
    c, up = sewn(c, up, b, a, 0.0170, 5)
    c, up = sewn(c, up, d, np.where(side < foot, b, a), 0.0065, 6, much=smooth(b, 0.012, 0.020))
    c = over(c, 0.60 * smooth(np.minimum(d, b.clip(0)) + 0.0006 * rough, 0.0026, 0.0006), PALE)
    col[r], high[r] = c, up * 1.62
    return col, high


def staff(col, high, k):
    """A cut branch, its bark long gone: grey and dirty at the foot, dark and smooth where two hands have held it for years."""
    wide = (1.520, 0.130)
    r = (slice(int((STAFF[1] - 0.004) * k), math.ceil((STAFF[1] + wide[1] + 0.004) * k)), slice(int((STAFF[0] - 0.004) * k), math.ceil((STAFF[0] + wide[0] + 0.004) * k)))
    y, x = np.mgrid[r]
    t, turn = ((x + 0.5) / k - STAFF[0]) / wide[0], ((y + 0.5) / k - STAFF[1]) / wide[1] * 2 * math.pi
    line, long, cloud = grain(t.shape, (0.9, 34), seed=141), grain(t.shape, (2.6, 90), seed=142), grain(t.shape, (9, 22), seed=143)
    c = rgb('#7f6446') * (1 + 0.10 * line + 0.09 * long + 0.06 * cloud)[..., None]
    c = over(c, 0.45 * smooth(t, 0.42, 0.02) * smooth(cloud + line, -1.6, 1.2), rgb('#7d7365'))
    crack = smooth(line + 0.5 * long, -1.7, -2.6) * smooth(t, 0.80, 0.55)
    held = smooth(t + 0.012 * cloud, 0.66, 0.76) * smooth(t + 0.010 * cloud, 0.985, 0.93)
    c = over(c, 0.70 * held, rgb('#3f2919') * (1 + 0.06 * long + 0.05 * line)[..., None])
    c = over(c, 0.60 * smooth(t, 0.030, 0.004), rgb('#4b4137'))
    up = 0.00022 * line * (1 - 0.8 * held) - 0.0007 * crack
    c = c * (1 - 0.45 * crack)[..., None]
    for at, way in ((0.17, 1.0), (0.36, 3.6), (0.555, 5.2), (0.83, 2.3)):      # the twigs' knots, where gear.py has them swell
        d = np.hypot((t - at) * 1.30 / 0.0085, (turn - way + math.pi) % (2 * math.pi) * 1.0 - math.pi)
        c = c * (1 - 0.50 * smooth(d, 0.62, 0.30) - 0.16 * (0.5 + 0.5 * np.cos(d * 9)) * smooth(d, 1.7, 0.5))[..., None]
        up -= 0.0008 * smooth(d, 0.5, 0.2)
    col[r], high[r] = c, up
    return col, high


def singed(s, col, high, x, y, k):
    """His tunic: a few sparks went past the apron, and soot where his arms rub."""
    q, room = np.random.default_rng(151), float(s['room'])
    cx, top = TUNIC_AT[0]
    r = (slice(int((top - 0.005) * k), col.shape[0]), slice(int((cx - 0.52) * k), int((cx + 0.52) * k)))
    a, b = (x[r] - cx) * room, (y[r] - top) * room
    cloud, rough = grain(a.shape, 11, seed=152), grain(a.shape, 1.4, seed=153)
    arm = smooth(np.abs(a), 0.24, 0.39) * smooth(b, 0.30, 0.10)
    soot = arm * 0.30 * smooth(cloud, -0.8, 1.5) + 0.20 * smooth(np.abs(a), 0.31, 0.37) * smooth(b, 0.45, 0.9) * smooth(cloud, 0.0, 1.8)
    c = over(col[r], soot, rgb('#4f463c'))
    for _ in range(34):
        wide = q.random() < 0.6
        x0, y0 = (-q.uniform(0.22, 0.41), q.uniform(0.02, 0.22)) if wide else (q.uniform(-0.36, 0.36), q.uniform(0.02, 1.02))
        d = np.hypot(a - x0, b - y0) / (0.0012 + 0.0036 * q.random() ** 2.5) + 0.16 * rough
        c = over(c, 0.50 * smooth(d, 2.1, 0.9), rgb('#7a5a38'))
        c = over(c, 0.85 * smooth(d, 1.0, 0.6), rgb('#2a1f18'))
    col[r] = c
    return col, high


def paint(s, col, high, x, y, k):
    room = (slice(0, int(1.35 * k)), slice(0, col.shape[1]))
    c, up, _ = ground(col[room].shape[:2], k * 1.6, 100, 0.15)
    col[room], high[room] = c, up
    col, high = apron(s, col, high, k)
    for n in (0, 1):
        strip(col, high, k, (STRAP[0] + 0.76 * n, STRAP[1]), (0.74, 0.050), (0.95, 0.032), 160 + 10 * n, 0.12, stitch=[(0.004, 0.034)])
    strip(col, high, k, BELT, (1.52, 0.060), (1.12, 0.040), 180, 0.30)
    strip(col, high, k, THONG, (0.60, 0.018), (0.60, 0.012), 190, 0.45, press=False)
    for n in (0, 1):
        r, a, t = strip(col, high, k, (BAND[0] + 0.52 * n, BAND[1]), (0.44, 0.092), (0.200, 0.055), 200 + 10 * n, 0.34)
        for at in (0.24, 0.50, 0.76):                         # the holes its thong goes through
            hole = smooth(np.hypot(np.minimum(a, 0.200 - a) - 0.0065, (t - at) * 0.055), 0.0026, 0.0014)
            col[r] = col[r] * (1 - 0.8 * hole)[..., None]
            high[r] -= 0.0014 * hole
    r = (slice(int(PURSE[1] * k), int((PURSE[1] + 0.31) * k)), slice(int((PURSE[0] - 0.004) * k), int((PURSE[0] + 0.364) * k)))
    c, up, _ = ground(col[r].shape[:2], k * 1.7, 220, 0.02, rgb('#96704a'))      # softer, of a goat
    down = np.linspace(0, 1, c.shape[0])[:, None]
    col[r], high[r] = over(c, (0.45 * np.exp(-(((down - 0.20) / 0.10) ** 2)) + 0.25 * smooth(down, 0.75, 1.0)) * np.ones(c.shape[:2]), BROWN * 0.7), up * 1.7
    col, high = pocket(col, high, k)
    col, high = staff(col, high, k)
    r = (slice(int((RIVET[1] - 0.004) * k), int((RIVET[1] + 0.036) * k)), slice(int((RIVET[0] - 0.004) * k), int((RIVET[0] + 0.036) * k)))
    col[r], high[r] = rgb('#8f6b38') * (1 + 0.10 * grain(col[r].shape[:2], 1.2, seed=231))[..., None], 0
    return singed(s, col, high, x, y, k)