# The paint of what is her own, and what water, dust and work have done to her tunic, over the shared one's.
#   paint(s, col, high, x, y, k) -> col, high, blue      as paint.py asks it of own.py; x, y: metres on the sheet, k: spots to a metre; blue: how open the cloth lies, and for the jar its gloss
import json
import math

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import griddata

import clay
from girdle import BAND, ENDS, TUFT
from paint import grain, rgb
from shape import TUNIC_AT
from wear import smooth, unit

# On the sheet, metres: where the old man's mantle was. x, y, wide, tall
VEIL = (0.400, 0.020)                                        # the middle of the head cloth's front edge; it is as large as it is
JAR = (0.820, 0.020, 2.000, 1.194)


def near(p, a, b):
    """How far p is from the line from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = (((p - a) @ (b - a)) / ((b - a) @ (b - a))).clip(0, 1)
    return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1)


def patch(x, y, k, at, past=0.006):
    x0, y0, wide, tall = at
    r = (slice(max(0, int((y0 - past) * k)), math.ceil((y0 + tall + past) * k)), slice(max(0, int((x0 - past) * k)), min(x.shape[1], math.ceil((x0 + wide + past) * k))))
    return r, x[r] - x0, y[r] - y0


def paint(s, col, high, x, y, k):
    shape = col.shape[:2]
    cloud, fine = grain(shape, 90, 40, seed=101), grain(shape, 11, 5, seed=102)
    foot, room, blue = s['jar.V'][:84].mean(0), float(s['room']), np.ones(shape)      # the jar's first ring of corners is its foot's

    def wetted(p, r, tunic):
        """Where the jar has dripped, 0 to 1, and the pale line round it: under its foot, down her breast and her sleeve."""
        d = near(p, foot + [-0.01, -0.03, 0.02], foot + [0.01, -0.03, -0.03]) / 0.082
        if tunic:
            d = np.minimum(d, near(p, foot + [-0.02, -0.04, 0.05], foot + [-0.055, -0.30, 0.13]) / 0.043)
            d = np.minimum(d, near(p, foot + [0.05, -0.03, 0.01], foot + [0.15, -0.06, 0.01]) / 0.050)
        d = d + 0.11 * cloud[r] + 0.07 * fine[r]
        return smooth(d, 1.06, 0.94), np.exp(-((d - 1.10) / 0.05) ** 2)

    def over(A, u, v):
        return np.stack([nd.map_coordinates(A[..., c], [u, v], order=1, mode='nearest') for c in range(3)], -1)
    # -- the tunic: the water, the hem that has stood in it, her hands dried on the lap, and a growth tuck
    ids, H, cut, nx = s['ids'], float(s['h']), json.loads(str(s['cut'])), int(s['nx'])
    for side in (0, 1):
        I = ids[side]                                        # noqa: E741
        far = nd.distance_transform_edt(I < 0, return_distances=False, return_indices=True)
        c, t = TUNIC_AT[side]
        long, g = (len(I) - 1) * H, 1 if side == 0 else -1
        r, _, _ = patch(x, y, k, (c - cut['sleeve'] / room, t, 2 * cut['sleeve'] / room, long / room))
        a, b = (x[r] - c) * g * room, (y[r] - t) * room
        J = I[far[0], far[1]]                                # noqa: N806
        p = over(s['X'][J], b / H, a / H + nx)
        blue[r] = nd.map_coordinates(s['sx'][J], [b / H, a / H + nx], order=1, mode='nearest')
        base, low = col[r], long - b
        tuck = low - 0.115 - 0.0014 * np.sin(a * 19)
        high[r] += 0.0012 * smooth(tuck, 0.0, 0.0015) * smooth(tuck, 0.013, 0.0115)
        base = base * (1 - 0.13 * (np.exp(-((tuck - 0.0125) / 0.0013) ** 2) + 0.6 * np.exp(-(tuck / 0.0012) ** 2)))[..., None]
        lap = np.exp(-((a / 0.13) ** 2 + ((p[..., 1] - 0.66) / 0.16) ** 2)) * (side == 0) * smooth(cloud[r] + 0.5 * fine[r], -0.8, 1.4)
        base = base * (1 - 0.10 * lap[..., None] * [0.75, 1.0, 1.4])
        soaked = smooth(p[..., 1] + 0.016 * cloud[r] + 0.010 * fine[r], 0.105, 0.085)      # the step is wet, and wool draws it up
        wet, rim = wetted(p, r, True)
        wet = np.maximum(wet, 0.8 * soaked)
        col[r] = base * (1 - wet[..., None] * [0.27, 0.27, 0.25]) * (1 - 0.05 * rim[..., None] * [0.6, 1.0, 1.7])
    # -- the head cloth: weld over woad, bleached on the crown, a narrow hem, folds from the chest
    uv = s['veil.uv'] - VEIL
    wide, tall = np.ptp(uv, axis=0)
    r, a, b = patch(x, y, k, (VEIL[0] - wide / 2, VEIL[1], wide, tall))
    a = a - wide / 2
    uv, one = np.unique(np.round(uv, 5), axis=0, return_index=True)
    all_ = griddata(uv, np.column_stack([s['veil.V'], s['veil.N'], s['veil.open']])[one], (a.clip(-0.499 * wide, 0.499 * wide), b.clip(0.001 * tall, 0.999 * tall)))
    all_ = np.where(np.isfinite(all_), all_, np.nanmean(all_, axis=(0, 1)))
    p, n, blue[r] = all_[..., :3], all_[..., 3:6], all_[..., 6]
    base = np.broadcast_to(rgb('#716f55'), p.shape) * (1 + 0.040 * nd.gaussian_filter(cloud[r], 12) + 0.020 * fine[r] + 0.012 * grain(a.shape, (1.6, 60), seed=103) + 0.012 * grain(a.shape, (60, 1.6), seed=104))[..., None]
    sun = (smooth(unit(n)[..., 1], 0.05, 0.85) * (0.6 + 0.4 * smooth(fine[r] + cloud[r], -1, 1.2)))[..., None]
    base = base * (1 - 0.42 * sun) + rgb('#98947a') * 0.42 * sun
    ends = wide / 2 - np.abs(a)
    edge = np.minimum(ends, np.minimum(b, tall - b))
    along = np.where(ends < np.minimum(b, tall - b), b, a)
    stitch = np.exp(-((edge - 0.0090) / 0.0010) ** 2) * smooth(np.abs((along / 0.0085) % 1 - 0.5), 0.30, 0.18)
    base = base * (1 - 0.14 * np.exp(-((edge - 0.0112) / 0.0012) ** 2) - 0.10 * smooth(edge, 0.003, 0.0))[..., None] * (1 - 0.5 * stitch[..., None]) + rgb('#a7a382') * 0.5 * stitch[..., None]
    worn = smooth(edge, 0.014, 0.0) * smooth(fine[r] + 0.5 * cloud[r], 0.2, 1.6)
    base = base * (1 - 0.4 * worn[..., None]) + rgb('#a5a588') * 0.4 * worn[..., None]
    m = grain(a.shape, (6, 16), seed=106) * 0.5 + grain(a.shape, (16, 6), seed=107) * 0.5
    high[r] = 0.0010 * smooth(edge, 0.0105, 0.0090) - 0.0007 * stitch + 0.0007 * np.exp(-(m / 0.35) ** 2) * smooth(cloud[r], -0.2, 1.2) + 0.00016 * grain(a.shape, 4, seed=108)
    for at in (0.255, 0.500):
        high[r] += 0.0010 * np.exp(-np.abs(b - at + 0.001 * fine[r]) / 0.0036)
    # where the jar stands, day after day: clay rubbed into the wool
    d = near(p, foot + [0, -0.03, 0.01], foot + [0, -0.03, -0.01]) / 0.075 + 0.16 * fine[r] + 0.10 * cloud[r]
    clayey = (0.34 * smooth(d, 1.25, 0.55))[..., None]
    base = base * (1 - clayey) + rgb('#9a5f40') * clayey
    wet, _ = wetted(p, r, False)
    col[r] = base * (1 - wet[..., None] * [0.33, 0.30, 0.30])
    # -- the girdle: madder, crushed into long soft folds where it is wound, rubbed at its edges; the ends' tips and the tassels undyed
    for kind, at in enumerate((BAND, *ENDS)):
        r, a, b = patch(x, y, k, at)
        t = b / at[3]
        run = grain(a.shape, (2.6, 50), seed=120) if kind == 0 else 0.35 * grain(a.shape, (3, 30), seed=120 + kind)
        base = rgb('#7b3218') * (1 + 0.07 * run + 0.05 * fine[r] + 0.05 * cloud[r] + 0.04 * grain(a.shape, 1.0, seed=130 + kind))[..., None]
        rub = 0.30 * smooth(run, 0.5, 1.7) + 0.35 * smooth(np.minimum(t, 1 - t), 0.10, 0.0)
        base = base * (1 - rub[..., None]) + rgb('#a2552f') * rub[..., None]
        if kind:
            pale = np.maximum(smooth(a + 0.0015 * fine[r], at[2] - 0.040, at[2] - 0.037), smooth(np.abs(a - at[2] + 0.056), 0.0050, 0.0036))[..., None]
            base = base * (1 - pale) + rgb('#c0a878') * (1 + 0.05 * fine[r])[..., None] * pale
            base = base * (1 - 0.18 * np.exp(-((np.minimum(t, 1 - t) - 0.05) / 0.025) ** 2))[..., None]
        col[r], high[r] = base, 0.0011 * run
    r, a, b = patch(x, y, k, TUFT)
    t = 0.5 + 0.5 * np.cos(2 * math.pi * (a / 0.0090 + b / 0.025))
    col[r], high[r] = rgb('#c0a878') * (0.76 + 0.30 * np.sqrt(t))[..., None], 0.0006 * np.sqrt(t)
    # -- the jar, a little way on round its seam on both sides
    w, h, more = round(JAR[2] * k), round(JAR[3] * k), 8
    c, up, gloss, (_, down) = clay.painted(w, h)
    c = 0.40 * c + 0.60 * nd.gaussian_filter(c, (5, 5, 0), mode=('nearest', 'wrap', 'nearest'))      # sharp all the way round, the fingers' rings looked like the grain of wood
    wrap = lambda A: np.pad(np.pad(A, ((more, more), (0, 0), *[(0, 0)] * (A.ndim - 2)), 'edge'), ((0, 0), (more, more), *[(0, 0)] * (A.ndim - 2)), 'wrap')      # noqa: E731
    y0, x0 = round(JAR[1] * k) - more, round(JAR[0] * k) - more
    r = (slice(y0, y0 + h + 2 * more), slice(x0, x0 + w + 2 * more))
    col[r], high[r], blue[r] = wrap(c), wrap(up) / k / float(np.mean(down)), wrap(gloss)
    return col, high, blue


def skin(R, N, W, names, J, here):
    """What a walk to the fountain leaves on her: dust on her feet, washed off in runs, and a left hand that is wet from the jar. As shape.py's first lines have it."""
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    x, y, z = R.T
    low = 0.5 + 0.5 * np.sin(x * 210 + 2.0 * np.sin(z * 90)) * np.sin(z * 170 + 1.7 * np.sin(x * 120)) * np.sin(y * 130 + 1)
    foot = smooth(share('foot.L', 'foot.R'), 0.2, 0.7)
    dust = foot * smooth(y, 0.11, 0.02) * (0.25 + 0.45 * low) * (0.45 + 0.55 * smooth(N[:, 1], 0.9, 0.1))
    hand = smooth(share('hand.L'), 0.5, 0.95) * smooth(low, 0.30, 0.62)
    tint = 1 - 0.10 * hand[:, None] * [0.8, 1.0, 1.1]
    # knuckles and finger joints red and dry from cold water
    red = np.zeros(len(R))
    for q in [q for q in J if q.startswith(('finger2', 'finger3', 'finger4', 'finger5')) and q[7:9] in ('-1', '-2')]:
        red = np.maximum(red, np.exp(-(np.linalg.norm(R - J[q], axis=1) / 0.013) ** 2))
    red = red * smooth(N[:, 1], -0.1, 0.5) * (0.6 + 0.4 * low)      # at rest the backs of the hands look up
    tint = tint * (1 - 0.21 * red[:, None] * [0.10, 1.0, 0.95])
    return np.zeros(len(R)), tint, np.broadcast_to(rgb('#8d7657'), R.shape), dust, 0.30 * dust - 0.22 * hand + 0.10 * red
