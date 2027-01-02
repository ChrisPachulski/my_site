# Her hair: laid close to the head in small plaits that run from brow and temples straight back under her head cloth, as many women wore it; no parting.
#   rows(x, y, z, m) -> which plait each spot of the scalp is on and how far from its middle, metres; plaited(P, D, m, q) -> what hair.py's put() takes
import numpy as np
from scipy.spatial import cKDTree
from wear import smooth, unit

import hair as hairs

APART, WIDE, HIGH = 0.0125, 0.0046, 0.0046  # from plait to plait over the crown; half of one's breadth; how thick one is
STITCH, LONG, SIDES = 0.0046, 0.115, 9      # from one crossing of its strands to the next; how far back they are made; plaits to either side of the middle one
ROUND = 0.088                               # about how far the scalp is from the line they turn about


def middle(m):
    return m['ear'][1] + 0.022


def rows(x, y, z, m):
    turn = np.arctan2(x, y - middle(m)) * ROUND + 0.0016 * np.sin(z * 60 + 1)
    n = np.round(turn / APART).clip(-SIDES, SIDES)
    return n, turn - n * APART


def plaited(P, D, m, q):
    """Each plait as its crossings, one from either side in turn over the middle: lists of root, mid, tip, up, across, wide, sort."""
    ear = m['ear']
    pinna = (np.abs(P[:, 0]) > ear[0] - 0.024) & (((P[:, 1] - ear[1]) / 0.040) ** 2 + ((P[:, 2] - ear[2]) / 0.028) ** 2 < 1)
    bone, B = P[~pinna], D[~pinna]
    skull, up_to = cKDTree(bone), middle(m)

    def foot(p):
        far, i = skull.query(p, k=10)
        w = 1 / (far + 0.003) ** 2
        w = w / w.sum(1, keepdims=True)
        s, n = (bone[i] * w[..., None]).sum(1), unit((B[i] * w[..., None]).sum(1))
        return p - n * ((p - s) * n).sum(1, keepdims=True), n

    def on(t):
        return np.stack([np.interp(t, s, line[:, c]) for c in range(3)], 1)
    out = {k: [] for k in ('root', 'mid', 'tip', 'up', 'across', 'wide', 'sort')}
    for j in range(-SIDES, SIDES + 1):
        a = j * APART / ROUND
        aim = np.array([np.sin(a), np.cos(a), 0])
        f, n = foot(np.array([[0, up_to, ear[2] - 0.035]]) + aim * ROUND)
        line, ups = [], []
        for _ in range(170):                                  # forward over the skull to where the hair begins
            if line and hairs.scalp(*f.T, m)[0] < 0.45 and f[0, 2] > ear[2] + 0.005:
                break
            line.append(f[0])
            ups.append(n[0])
            at = np.arctan2(f[0, 0], f[0, 1] - up_to) + 0.0016 * np.sin(f[0, 2] * 60 + 1) / ROUND
            over = np.array([np.cos(at), -np.sin(at), 0]) * np.clip((a - at) * 12, -0.6, 0.6)
            way = np.array([0, 0, 1.0]) + over
            f, n = foot(f + unit((way - n[0] * (way @ n[0]))[None]) * 0.0015)
        line, ups = np.array(line)[::-1], np.array(ups)[::-1]      # from the brow back
        if len(line) < 12:
            continue
        s = np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]
        g = np.arange(0.002, min(LONG, s[-1] - 0.008), STITCH / 2)
        p, n = on(g), unit(np.stack([np.interp(g, s, ups[:, c]) for c in range(3)], 1))
        back = unit(on(g + 0.003) - on(g - 0.0015))
        side = np.cross(n, back) * np.where(np.arange(len(g)) % 2, 1, -1)[:, None]
        grown = (0.45 + 0.55 * smooth(g, 0.0, 0.022))[:, None] * q.uniform(0.92, 1.08, (len(g), 1))      # thin where it is begun, more hair taken in as it goes
        r = p + side * WIDE * grown - back * 0.0030 + n * 0.0004
        c = p + side * WIDE * 0.72 * grown + back * 0.0012 + n * HIGH * 0.92 * grown
        t = p - side * WIDE * 0.20 * grown + back * 0.0058 + n * HIGH * 0.86 * grown
        out['root'].append(r)
        out['mid'].append(c)
        out['tip'].append(t)
        u = unit(n + 0.55 * side)
        out['up'].append(u)
        out['across'].append(unit(np.cross(u, t - r)))
        out['wide'].append(0.0052 * grown[:, 0])
        out['sort'].append(2 + 8 * np.where(q.random(len(g)) < 0.35, 2, 3) + 32)
    return {k: np.concatenate(v) for k, v in out.items()}
