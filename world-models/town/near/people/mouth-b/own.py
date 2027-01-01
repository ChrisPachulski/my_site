# What the wheelwright has that nobody else has (shape.py's first lines say how such a file is read): the shapes are gear.py's, over the apron that apron.py let fall; here is what they look like.
# Everything of leather lies where the old man's mantle does on the sheet. a, b below are metres on the thing itself, not on the sheet.
import json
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

TAN, BROWN, PALE, DUST, GLUE, THREAD = (rgb(c) for c in ('#744029', '#40231a', '#9b6a47', '#bda37a', '#b07f3c', '#a99a7c'))
PATCH = (-0.285, 0.800, 0.075, 0.095)  # on the tunic's back, which comes round to the side of his thigh: metres to his left of the middle, down from the shoulder; half its size
BIB = 0.310                            # metres of apron above the belt, as apron.py cuts it


def pieces(b, J, share, X, Q, folder, size):
    fell = np.load(folder + '/tunic.npz')
    return gear.pieces(b, J, share, X, Q, {**np.load(folder + '/apron.npz'), 'girt': fell['girt'] if 'girt' in fell.files else X}, size)


def skin(P, N, W, names, J, on):
    """What wood leaves on him: pale dust in the creases of his hands and up his forearms, where the hair holds it, and dry glue on his finger ends."""
    n = len(P)
    up, tint, laid_, much, dull = np.zeros(n), np.ones((n, 3)), np.tile(rgb('#c0a680'), (n, 1)), np.zeros(n), np.zeros(n)
    cloud, fine, streak = [grain(on.shape, size, seed=240 + i)[on] for i, size in enumerate((22, 5, (3, 18)))]
    line = np.exp(-(np.minimum(np.abs(grain(on.shape, (2.0, 9), seed=245)[on]), np.abs(grain(on.shape, (9, 2.0), seed=246)[on])) / 0.16) ** 2)
    share = lambda b: W[:, names.index(b)]                    # noqa: E731
    for g in 'LR':
        E, H = J['lowerarm01.' + g], J['wrist.' + g]
        hand, t = share('hand.' + g), ((P - E) @ (H - E)) / ((H - E) @ (H - E))
        arm = share('forearm.' + g) * smooth(t, 0.15, 0.9)
        tips = np.max([np.exp(-(np.linalg.norm(P - J[f'finger{f}-3.{g}'], axis=1) / 0.016) ** 4) for f in (1, 2, 3)], axis=0) * hand
        dust = hand * (0.06 + 0.16 * line * smooth(cloud, -1.0, 0.8)) + arm * (0.22 * smooth(cloud + 0.8 * streak, 0.1, 1.7))
        glue = 0.45 * tips * smooth(cloud + 0.5 * fine, 0.3, 0.9)
        laid_ = laid_ * (1 - glue[:, None]) + GLUE * 0.75 * glue[:, None]
        much = np.maximum(much, np.maximum(dust, glue))
        tint *= 1 - 0.5 * tips[:, None] * [0.03, 0.14, 0.15]      # a hand that grips all day is red at the ends
        dull = np.maximum(dull, 0.16 * hand + 0.10 * arm)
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
    """Ox hide tanned red and worked in: red where it is clean, dark where it is handled, never one tone. px: texels to a metre of it; used: how far gone it is, a number or for every texel."""
    mm = px / 1000
    broad, cloud, hair = grain(shape, (74 * mm, 46 * mm), seed=seed) + 0.35 * grain(shape, 24 * mm, seed=seed + 5), grain(shape, 11 * mm, seed=seed + 1), grain(shape, 3.5 * mm, seed=seed + 2)
    pore = grain(shape, max(0.7, 0.8 * mm), seed=seed + 3)
    dark = np.clip(0.22 + used + 0.11 * broad + 0.05 * cloud + 0.04 * hair, 0, 0.95)
    c = over(np.broadcast_to(tan, (*shape, 3)), dark, BROWN)
    c = c * (1 + 0.050 * pore + 0.045 * hair + 0.030 * broad)[..., None]
    return c, 0.00013 * pore + 0.00009 * hair, cloud


def apron(s, col, high, k):
    """The hide itself: red, rubbed dark over the belly and where he wipes his hands, wood dust in its hollows, glue run down it, knife cuts across the lap, pale at its cut edge."""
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
    c = over(c, 0.45 * grime, BROWN * 0.80)
    c = over(c, 0.26 * smooth(crest, -0.001, -0.006), BROWN * 0.7)
    scuff = smooth(crest, 0.0008, 0.0060) * smooth(rough + 0.9 * soft + 0.5 * cloud, -0.5, 1.5)
    c = over(c, 0.50 * scuff, PALE * 0.92)
    q = np.random.default_rng(83)
    for _ in range(46):                                       # his knife slipped, mostly across his lap: thin, nearly straight, pale
        x0, y0, way, long, bow = q.uniform(-0.24, 0.24), q.normal(BIB + 0.20, 0.10), q.normal(0.25, 0.45), q.uniform(0.008, 0.050), q.normal(0, 3)
        u, v = (a - x0) * math.cos(way) + (b - y0) * math.sin(way), (b - y0) * math.cos(way) - (a - x0) * math.sin(way)
        cut = smooth(np.abs(v - bow * u * u), 0.0011, 0.0003) * smooth(np.abs(u), long, long * 0.3) * smooth(rough, -1.6, 0.0)
        c, up = over(c, 0.55 * cut, PALE), up - 0.00035 * cut
    low = smooth(crest, 0.0005, -0.0045)                      # what flies off the plane stays where the hide is hollow, and along the tie
    tie = np.exp(-(((b - BIB + 0.030) / 0.014) ** 2))
    dust = np.clip(0.55 * low + 0.45 * tie + 0.16 * smooth(b, 0.10, 0.0), 0, 1) * smooth(cloud + 0.8 * soft + 0.5 * rough, -0.7, 1.5)
    c, up = over(c, 0.50 * dust, DUST), up + 0.00006 * dust * rough
    for _ in range(220):                                      # shavings' crumbs
        x0, y0, big = q.normal(0, 0.16), q.uniform(0.03, 0.72), q.uniform(0.0004, 0.0011)
        i, j = int((y0 * LARGE + APRON[1]) * k), int((x0 * LARGE + APRON[0]) * k)
        m = (slice(max(i - 9, 0), i + 9), slice(max(j - 9, 0), j + 9))
        c[m] = over(c[m], 0.50 * smooth(np.hypot((a[m] - x0) * (0.3 + 0.6 * abs(math.sin(y0 * 700))), b[m] - y0) / big + 0.2 * rough[m], 1.1, 0.5), DUST * 1.08)
    for _ in range(10):                                       # glue: a drop, and how far it ran before it set; dark, with a hard bright rim
        x0, y0, big, ran = q.normal(0.02, 0.11), q.uniform(BIB - 0.12, BIB + 0.30), q.uniform(0.0028, 0.0058), q.uniform(0.0, 0.055) * (q.random() < 0.7)
        t = np.clip((b - y0) / max(ran, 1e-4), 0, 1)
        d_ = np.hypot(a - x0 - 0.002 * np.sin(t * 5 + x0 * 90), b - y0 - t * ran) / (big * (0.62 + 0.38 * t ** 3 + 0.30 * (1 - t) ** 4)) + 0.05 * soft
        on_ = smooth(d_, 1.08, 0.92)
        c = over(c, 0.50 * on_ * (0.75 + 0.25 * smooth(rough + soft, -1.5, 0.5)), GLUE * (0.84 + 0.12 * smooth(d_, 0.2, 0.9))[..., None])
        up = up + 0.0008 * on_ * (1 - 0.45 * smooth(d_, 0.8, 0.0))
    # one plain hide, turned over once and sewn along the bib's top and sides
    bib = smooth(b, BIB + 0.13, BIB + 0.09)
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
    fold = np.exp(-(((b - 0.021) / 0.0011) ** 2))             # the turned hem of its mouth
    c, up = c * (1 - 0.45 * fold)[..., None], up + 0.0010 * smooth(b, 0.021, 0.019) - 0.0004 * fold
    c, up = sewn(c, up, b, a, 0.0170, 5)
    c, up = sewn(c, up, d, np.where(side < foot, b, a), 0.0065, 6, much=smooth(b, 0.012, 0.020))
    c = over(c, 0.60 * smooth(np.minimum(d, b.clip(0)) + 0.0006 * rough, 0.0026, 0.0006), PALE)
    col[r], high[r] = c, up * 1.62
    return col, high


def staff(col, high, k):
    """A straight pole of ash, barked with the drawknife: pale, long rings of its grain on the flats, a little dark where he holds it, dirty at the foot."""
    wide = (1.520, 0.130)
    r = (slice(int((STAFF[1] - 0.004) * k), math.ceil((STAFF[1] + wide[1] + 0.004) * k)), slice(int((STAFF[0] - 0.004) * k), math.ceil((STAFF[0] + wide[0] + 0.004) * k)))
    y, x = np.mgrid[r]
    t, turn = ((x + 0.5) / k - STAFF[0]) / wide[0], ((y + 0.5) / k - STAFF[1]) / wide[1] * 2 * math.pi
    line, long, cloud = grain(t.shape, (0.9, 34), seed=141), grain(t.shape, (2.6, 90), seed=142), grain(t.shape, (9, 22), seed=143)
    ring = 0.5 + 0.5 * np.sin(turn * 7 + 2.2 * np.sin(t * 9 + 1) + 0.9 * long)
    c = rgb('#a88558') * (1 + 0.06 * line + 0.07 * long + 0.04 * cloud - 0.15 * ring ** 3)[..., None]
    bark = smooth(long + 0.6 * cloud, 1.5, 2.2) * smooth(t, 0.9, 0.7)      # what the knife left of the bark
    c = over(c, 0.70 * bark, rgb('#6b6250'))
    held = smooth(t + 0.012 * cloud, 0.60, 0.72) * smooth(t + 0.010 * cloud, 0.995, 0.95)
    c = over(c, 0.34 * held, rgb('#6a4728') * (1 + 0.06 * long)[..., None])
    c = over(c, 0.55 * smooth(t + 0.01 * cloud, 0.050, 0.006), rgb('#5b5143'))
    col[r], high[r] = c, 0.00016 * line * (1 - 0.6 * held) - 0.00018 * ring ** 3 + 0.0003 * bark
    return col, high


def tunic(s, col, high, x, y, k):
    """His olive wool: a patch of undyed cloth on the right thigh, wood dust on shoulders, sleeves and down the sides where the apron leaves it bare."""
    room, cut = float(s['room']), json.loads(str(s['cut']))
    for front, (cx, top) in zip((True, False), TUNIC_AT):
        r = (slice(int((top - 0.004) * k), int((top + cut['long'] / room + 0.008) * k)), slice(int((cx - cut['sleeve'] / room - 0.002) * k), int((cx + cut['sleeve'] / room + 0.002) * k)))
        a, b = (x[r] - cx) * (1 if front else -1) * room, (y[r] - top) * room
        cloud, fine, tiny = grain(a.shape, 40, seed=150 + front), grain(a.shape, 7, seed=152 + front), grain(a.shape, 1.2, seed=154 + front)
        base, up = col[r], high[r]
        there = base.sum(-1) > 0.01
        if not front:
            px, py, hx, hy = PATCH
            u, v = (a - px) + 0.05 * (b - py), (b - py) - 0.05 * (a - px)
            u, v = u + 0.0016 * np.sin(v * 70), v + 0.0014 * np.sin(u * 90 + 1)
            d = np.maximum(np.abs(u) - hx, np.abs(v) - hy)
            on = smooth(d, 0.0008, -0.0008)
            base = over(base, on, rgb('#b39d74') * (1 + 0.05 * cloud + 0.04 * fine + 0.03 * tiny)[..., None])
            step = np.where(np.abs(u) - hx > np.abs(v) - hy, v, u) / 0.0125 + 0.10 * fine
            row = np.exp(-(((d + 0.0055) / 0.0011) ** 2))
            stitch = row * smooth(np.abs(step % 1 - 0.5), 0.20, 0.30)
            base = over(base, 0.75 * stitch, rgb('#4f4029')) * (1 - 0.24 * np.exp(-(((d - 0.0012) / 0.0016) ** 2)))[..., None]
            up = up + 0.0011 * on + 0.0006 * stitch + 0.0004 * np.exp(-((d / 0.009) ** 2)) * np.cos(2 * math.pi * step)
        fold = smooth(up - nd.gaussian_filter(up, 4), 0.00005, -0.0003)
        where = 0.55 * smooth(b, 0.16, 0.0) + 0.45 * smooth(np.abs(a), 0.24, 0.38) * smooth(b, 0.42, 0.20) + 0.30 * smooth(np.abs(a), 0.20, 0.33) * smooth(b, 0.55, 0.70)
        dust = (where * (0.45 + 0.55 * fold) * smooth(cloud + 0.8 * fine, -0.9, 1.5)).clip(0, 1) * (1 if front else 0.55)
        base = over(base, 0.50 * dust, DUST * 0.92)
        col[r], high[r] = np.where(there[..., None], base, col[r]), np.where(there, up, high[r])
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
    c, up, _ = ground(col[r].shape[:2], k * 1.7, 220, 0.02, rgb('#8d6340'))      # softer, of a goat
    down = np.linspace(0, 1, c.shape[0])[:, None]
    col[r], high[r] = over(c, (0.45 * np.exp(-(((down - 0.20) / 0.10) ** 2)) + 0.25 * smooth(down, 0.75, 1.0)) * np.ones(c.shape[:2]), BROWN * 0.7), up * 1.7
    col, high = pocket(col, high, k)
    col, high = staff(col, high, k)
    r = (slice(int((RIVET[1] - 0.004) * k), int((RIVET[1] + 0.036) * k)), slice(int((RIVET[0] - 0.004) * k), int((RIVET[0] + 0.036) * k)))
    col[r], high[r] = rgb('#8f6b38') * (1 + 0.10 * grain(col[r].shape[:2], 1.2, seed=231))[..., None], 0
    return tunic(s, col, high, x, y, k)
