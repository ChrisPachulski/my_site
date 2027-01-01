# What the jar is painted with: fired clay with its grits and the potter's rings, rubbed where hands and wall touch it, wet where the water ran over the lip.
#   painted(w, h) -> (colour h x w x 3, as a picture has it; the height of each spot in metres; its gloss 0 to 1), laid out as jar.py lays its places: round it across, from the
#   water inside over the lip down to the foot, then the two handles, then two rounds for its underside and the water
import math

import numpy as np
from scipy import ndimage as nd

import jar
from paint import rgb
from wear import smooth

BODY = 0.84                                                  # how far down the sheet the jar itself goes
RUN = 0.70 * math.pi                                         # where round it the water came over: before her, to the side of her hand


def noise(shape, high, wide, seed):
    """Even noise, spots so many texels high and wide, that goes on over the seam."""
    n = nd.gaussian_filter(np.random.default_rng(seed).normal(size=shape), (high, wide), mode=('nearest', 'wrap'))
    return n / n.std()


def round_to(a, b):
    return (a - b + math.pi) % (2 * math.pi) - math.pi


def painted(w, h):
    m = round(BODY * h)
    L = jar.line(400, 60)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    down = (np.arange(h) + 0.5) / h / BODY
    r, y = [np.interp(1 - np.minimum(down, 1), s / s[-1], L[:, k])[:, None] for k in (0, 1)]
    inside = (1 - down[:, None]) * s[-1] > s[399] + 0.002
    a = ((np.arange(w) + 0.5) / w * 2 * math.pi)[None]
    k = w / 0.80                                             # texels a metre round its belly
    q = np.random.default_rng(12)
    mm = lambda up, along, seed: noise((h, w), max(0.4, up * 0.001 * h * BODY / s[-1]), max(0.4, along * 0.001 * k), seed)      # noqa: E731   spots of so many millimetres

    # -- the clay: clouds from the fire, bands from the wheel, grits
    cloud, slow = mm(26, 40, 1), mm(50, 110, 2)
    band, thread = mm(3.2, 120, 3), mm(0.9, 60, 4)
    fine = mm(0.7, 0.9, 5)
    t = smooth(0.55 * cloud + 0.55 * slow, -1.3, 1.5)[..., None]
    col = rgb('#b88460') * (1 - t) + rgb('#a25c3a') * t
    col = col * (1 + 0.055 * band + 0.05 * thread + 0.055 * fine)[..., None]
    smoke = 0.55 * np.exp(-((round_to(a, 1.52 * math.pi) / 0.42) ** 2 + ((y - 0.150) / 0.050) ** 2) * np.maximum(0.4, 1 + 0.25 * mm(12, 12, 6)))      # it lay against another in the kiln
    col = col * (1 - smoke[..., None] * [0.45, 0.38, 0.30])
    high = 0.00012 * band + 0.00010 * thread + 0.00004 * fine + 0.00035 * np.sin(2 * math.pi * y / 0.0165 + 1.2 * np.sin(y * 31)) * smooth(y, 0.03, 0.07) * smooth(y, 0.36, 0.33)
    for at, deep, much in ((0.3290, 0.0011, 0.0009), (0.3345, 0.0010, 0.0008), (0.2830, 0.0013, 0.0007)):      # lines cut while it turned
        g = np.exp(-((y - at - 0.0005 * np.sin(3 * a + at * 900)) / deep) ** 2) * ~inside
        high = high - much * g
        col = col * (1 - 0.34 * g[..., None])

    def spots(many, small, large, seed, stretch=1.0):
        """Round specks strewn over it, 0 to 1."""
        g = np.random.default_rng(seed)
        out = np.zeros((h, w))
        for i, j, z, e in zip(g.uniform(0, m, many), g.uniform(0, w, many), g.uniform(small, large, many) ** 1.0, g.uniform(0.6, 1.0, many)):
            wide = z * 0.001 * k * (0.224 / 1.75) / max(0.03, r[min(int(i), h - 1), 0])      # rounder where it is narrow, for the sheet is as wide there
            tall = z * 0.001 * h * BODY / s[-1]
            I = np.arange(int(i - 3 * tall - 1), int(i + 3 * tall + 2))      # noqa: E741
            J = np.arange(int(j - 3 * wide * stretch - 1), int(j + 3 * wide * stretch + 2))
            I = I[(I >= 0) & (I < m)]                       # noqa: E741
            d = ((I[:, None] - i) / tall) ** 2 + ((J[None] - j) / (wide * stretch)) ** 2
            np.maximum.at(out, np.ix_(I, J % w), e * smooth(d, 1.6, 0.5))
        return out
    dark, pale, hole = spots(900, 0.35, 1.0, 21), spots(520, 0.35, 0.9, 22), spots(230, 0.45, 1.2, 23)
    drag = spots(60, 0.35, 0.6, 24, 11)
    col = col * (1 - 0.50 * dark - 0.62 * hole - 0.30 * drag)[..., None]
    col = col * (1 - 0.55 * pale[..., None]) + rgb('#d9b48c') * 0.55 * pale[..., None]
    high = high + 0.00022 * dark + 0.00012 * pale - 0.00075 * hole - 0.00030 * drag

    # -- use: rubbed on the lip, where it is widest and at the foot; grime in the joins; lime where it dried wet a hundred times
    rub = (0.75 * smooth(y, 0.388, 0.396) + 0.50 * np.exp(-((y - 0.222) / 0.022) ** 2) + 0.55 * np.exp(-((y - 0.004) / 0.005) ** 2)) * smooth(mm(2.5, 14, 31) + 0.7 * fine, -0.6, 1.2) * ~inside
    col = col * (1 - 0.5 * rub[..., None]) + rgb('#cf9a72') * 0.5 * rub[..., None]
    grime = (0.5 * np.exp(-((y - 0.0175) / 0.006) ** 2) + 0.35 * np.exp(-((y - 0.377) / 0.004) ** 2)) * smooth(mm(3, 16, 32), -1.2, 1.0)
    col = col * (1 - grime[..., None] * [0.45, 0.50, 0.55])
    for at, wide, tall in ((1.92 * math.pi, 0.0042, 0.0032), (0.42 * math.pi, 0.0028, 0.0024), (1.18 * math.pi, 0.0022, 0.0020)):      # chips out of the lip
        d = np.sqrt((round_to(a, at) * 0.060 / wide) ** 2 + ((y - 0.3965) / tall) ** 2) + 0.18 * mm(1.2, 1.2, 33)
        c = smooth(d, 1.15, 0.85) * (y > 0.385)
        col = col * (1 - 0.8 * c[..., None]) + rgb('#c4774a') * (1 + 0.10 * fine[..., None]) * 0.8 * c[..., None]
        high = high - 0.0011 * c

    # -- the water: over the lip in one place, broad on the shoulder, in tongues below the belly, all round the foot
    wob = 0.10 * mm(9, 9, 41) + 0.035 * mm(3, 3, 42)
    half = np.interp(y, [0.0, 0.05, 0.12, 0.20, 0.27, 0.32, 0.36, 0.40], [0.40, 0.48, 0.66, 0.86, 0.92, 0.72, 0.62, 0.74])
    over = np.abs(round_to(a, RUN + 0.10 * np.sin(y * 13))) / half + wob * 1.3
    fall = np.zeros((h, w))                                   # each tongue has its own end
    for at, end, wide in zip(q.uniform(-1.05, 1.05, 15), q.uniform(0.0, 0.15, 15), q.uniform(0.0035, 0.0095, 15)):
        x = round_to(a, RUN + at + 0.05 * np.sin(y * 40 + at * 9)) * r
        fall = np.maximum(fall, smooth(np.abs(x) / wide + 0.5 * wob, 1.15, 0.80) * smooth(y, end - 0.004, end + 0.006) * smooth(y, 0.30, 0.22))
    sheet_ = smooth(over, 1.04, 0.96) * smooth(y + 0.018 * wob * 3, 0.115, 0.135)
    foot = smooth(y + 0.012 * mm(6, 12, 43), 0.030, 0.020)
    wet = np.maximum.reduce([sheet_, fall, 0.9 * foot, np.broadcast_to(inside * smooth(y, 0.385, 0.370), (h, w))])
    wet = np.where(down[:, None] > 1, 0, wet)
    isle = smooth(mm(4, 5, 44), 1.8, 2.2) * sheet_          # places it has dried again already
    wet = wet * (1 - 0.8 * isle)
    damp = np.clip(nd.gaussian_filter(wet, (0.004 * h * BODY / s[-1], 0.004 * k), mode=('nearest', 'wrap')) * 1.5, 0, 1)      # drawn on into the clay round it
    lime = smooth(np.abs(over - 1.17 - 0.06 * cloud), 0.055, 0.0) * smooth(y, 0.09, 0.15) * smooth(mm(2, 3, 45), -0.4, 1.4) * (1 - damp) * ~inside
    dry = 1 - np.clip(1.6 * damp, 0, 1)                       # bone dry it is paler than one thinks, and that is what shows the wet, in its own shade too
    col = col * (1 - 0.16 * dry[..., None]) + rgb('#dba67e') * 0.16 * dry[..., None]
    col = col * (1 - 0.62 * lime[..., None]) + rgb('#dcc9ae') * 0.62 * lime[..., None]
    dim = np.maximum(wet, 0.55 * damp)[..., None]
    col = col * (1 - dim * (1 - np.array([0.60, 0.51, 0.46])))
    film = wet * smooth(mm(7, 5, 46) + 0.8 * (fall > 0.5) + 0.3, -0.5, 0.7)      # where it stands on the clay and has not gone in
    gloss = 0.07 + 0.35 * damp + film * 0.27
    # drops that hang, and the two that are running
    g = np.random.default_rng(47)
    n = 0
    for _ in range(4000):
        i, j = g.integers(0, m), g.integers(0, w)
        if n >= 85 or inside[i, 0] or wet[i, j] < 0.7 or g.random() > (0.9 if y[i, 0] < 0.16 else 0.30):
            continue
        n += 1
        z = g.uniform(0.0011, 0.0026)
        tall, wide = z * 1.25 * h * BODY / s[-1], z * w / (2 * math.pi * r[i, 0])
        I, J = np.arange(int(i - 2 * tall - 1), int(i + 2 * tall + 2)), np.arange(int(j - 2 * wide - 1), int(j + 2 * wide + 2))      # noqa: E741
        I = I[(I >= 0) & (I < m)]                           # noqa: E741
        d = ((I[:, None] - i) / tall) ** 2 + ((J[None] - j) / wide) ** 2
        at = np.ix_(I, J % w)
        dome = np.sqrt(np.clip(1 - d, 0, 1))
        high[at] = np.maximum(high[at], high[i, j] + dome * z * 0.45)
        gloss[at] = np.maximum(gloss[at], 0.92 * (d < 1))
        col[at] = col[at] * (1 + 0.22 * dome * np.clip((I[:, None] - i) / tall, -1, 1))[..., None]      # light gathers at its lower edge
    high = nd.gaussian_filter(high, 0.6, mode=('nearest', 'wrap'))

    # -- the handles, and the two rounds
    x, v = np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)
    low = v > BODY + 0.008
    # a texel there is a third of a millimetre along the strap and more than one round it
    grit = noise((h, w), 0.4, 2.2, 53)
    clay = rgb('#b07452') * (1 + 0.05 * grit + 0.055 * noise((h, w), 0.7, 70, 51) + 0.06 * noise((h, w), 9, 40, 52))[..., None]
    clay = clay * (1 - 0.40 * smooth(grit, 2.0, 2.6))[..., None]
    b = ((v - 0.862) / 0.090) % 1
    back = np.exp(-(np.minimum(b, 1 - b) / 0.20) ** 2)       # the outside of the strap, where a palm goes
    r_ = (0.55 * back * smooth(noise((h, w), 3, 22, 54), -1.0, 1.0))[..., None]
    clay = clay * (1 - r_) + rgb('#cb946b') * r_
    clay = clay * (1 - 0.30 * smooth(np.abs(b - 0.5), 0.20, 0.05))[..., None]
    col = np.where(low[..., None], clay, col)
    print_ = np.exp(-1.5 * ((((x - 0.08) % 0.46 / 0.40 - 0.93) / 0.050) ** 2 + (np.minimum(b, 1 - b) / 0.13) ** 2))      # the thumb that pressed its lower end on
    clay = clay * (1 - 0.20 * print_)[..., None]
    col = np.where(low[..., None], clay, col)
    high = np.where(low, 0.00022 * noise((h, w), 0.8, 60, 55) + 0.00005 * grit - 0.0020 * print_, high)
    gloss = np.where(low, 0.12 + 0.10 * back, gloss)
    water = low & (v > 0.966) & (np.abs(x - 0.10) < 0.03)
    col = np.where(water[..., None], rgb('#2b1a12'), col)
    return col.clip(0.004, 0.95), np.where(water, 0, high), np.where(water, 0.92, gloss), (np.where(low[:, :1], 0.12 / 0.40, 2 * math.pi * np.maximum(r, 0.03)) / w, np.where(low[:, :1], 0.07 / 0.090, s[-1] / BODY) / h)
