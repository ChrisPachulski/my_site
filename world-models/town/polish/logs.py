# Firewood: a log split by the axe, and a pile of them in which every one rests on what lies under it. The smith's and the taverns' piles are made here.
import math
from functools import cache

import numpy as np

import tkit
from polish import square
from tkit import TAU, place, rot, shift

TOUCH = 0.02                                                            # metres: no log has more air than this under it


@cache
def split_log(k):
    """A round split by the axe, half a metre long along +x: (its bark, its pale cleft faces and cut ends). k 0 a half, 1 a quarter, 2 a thin whole one."""
    from polish.east.yards import quads
    r = tkit.rng(('split', k))
    span = ((-1.62, 1.55), (-0.86, 0.80), (0, TAU))[k]
    q = (0.098, 0.118, 0.066)[k]
    n, L = (9, 7, 13)[k], 0.25
    arc = [span[0] + (span[1] - span[0]) * i / (n - 1) for i in range(n)][:n - (k == 2)]
    bump = [1 + 0.10 * (r.random() - 0.5) for _ in arc]
    sag = 0.0 if k == 2 else q * (0.42 if k == 0 else 0.62)
    ring = lambda x, e: [(x + 0.012 * e * math.sin(3 * a + k), q * f * math.cos(a) - sag, q * f * math.sin(a)) for a, f in zip(arc, bump)]      # noqa: E731
    rows = [ring(-L, 1), ring(-0.04, 0), ring(L, 1)]
    bark = square.soft(quads(np.array(rows), closed=k == 2, out=None if k == 2 else (0, 1, 0)))
    heart = [(-L, -sag * 1.04 - 0.004, 0.0), (L, -sag * 1.04 + 0.004, 0.0)]
    P, F = [], []
    for s, row in ((0, rows[0]), (1, rows[-1])):                         # an end, a fan from its pith
        at = len(P)
        P += [heart[s]] + row
        m_ = len(row)
        for i in range(m_ if k == 2 else m_ - 1):
            t = (at, at + 1 + i, at + 1 + (i + 1) % m_)
            F += t if s else t[::-1]
    if k != 2:                                                           # the faces the wedge left, from the pith out to the bark
        for e in (0, -1):
            at = len(P)
            P += [heart[0], heart[1], rows[2][e], rows[1][e], rows[0][e]]
            t = [(at, at + 1, at + 2), (at, at + 2, at + 3), (at, at + 3, at + 4)]
            F += [i for f in t for i in (f if e == 0 else f[::-1])]
    g = tkit.Geo(np.array(P, dtype=np.float64), np.array(F, dtype=np.int64), np.full(len(F) // 3, 3, dtype=np.int64))
    c = np.array([0, -sag * 0.3, 0])
    A = g.V[g.L.reshape(-1, 3)]
    N = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    T = g.L.reshape(-1, 3).copy()
    wrong = (N * (A.mean(axis=1) - c)).sum(axis=1) < 0
    T[wrong] = T[wrong][:, ::-1]
    return bark, tkit.Geo(g.V, T.ravel(), g.C)


def size(x, y=None, z=None):
    return np.diag([x, x if y is None else y, x if z is None else z, 1.0])


def settled(r, rows, floor, out, long=1.0):
    """A pile in the frame where its logs lie along x and it runs along z. rows: [(from, to)] of each course. out: the middle of a log. {kind: [4x4]}.
    Each course is laid on the tops of the ones before it, every log by its own breadth and height."""
    at = {0: [], 1: [], 2: []}
    span = {k: np.concatenate([g.V for g in split_log(k)]) for k in at}
    first = min(a for a, _ in rows)
    tops = np.full(int((max(b for _, b in rows) - first) * 100) + 60, float(floor))      # how high it is so far, a centimetre of its length each
    for row, (z, end) in enumerate(rows):
        under = tops.copy()
        while z < end:
            k = r.choice((0, 0, 1, 1, 1, 2))
            last = row == len(rows) - 1                                  # the top course lies bark up
            up = r.choice((0, 0, 180, 90, -90)) if k == 1 else r.choice((0, 180)) if k == 0 else 360 * r.random()
            M = place(0, 0, 0, 5 * (r.random() - 0.5) + 180 * (r.random() < 0.5)) @ rot('x', (0 if last and k < 2 else up) + 14 * (r.random() - 0.5)) @ size(long * (1.0 + 0.10 * r.random()), 1, 1)
            W = span[k] @ np.array(M)[:3, :3].T
            lo, hi = W.min(axis=0), W.max(axis=0)
            cells = slice(int((z - first) * 100), int((z - first + hi[2] - lo[2]) * 100) + 1)
            y = under[cells.start + 3:cells.stop - 3].max() - lo[1] - 0.008
            at[k].append(shift(out + 0.05 * (r.random() - 0.5), y, z - lo[2]) @ M)
            tops[cells] = np.where(tops[cells] > under[cells], np.maximum(tops[cells], y + hi[1]), y + hi[1])
            z += (hi[2] - lo[2]) * 0.98
    return at


def refuse_hanging(what, at, floor, wall=None):
    """Stops the build when a log of {kind: [4x4]} hangs in the air, or goes into the wall at x = wall: ends stuck out of the smithy's wall with nothing behind them."""
    box = []
    for k, Ms in at.items():
        V = np.concatenate([g.V for g in split_log(k)])
        for M in Ms:
            W = V @ np.array(M)[:3, :3].T + np.array(M)[:3, 3]
            box.append((W.min(axis=0), W.max(axis=0)))
    lo, hi = np.array([a for a, _ in box]), np.array([b for _, b in box])
    for i in range(len(box)):
        where = tuple(np.round((lo[i] + hi[i]) / 2, 2))
        if wall is not None and lo[i, 0] < wall:
            raise ValueError('%s: the log at %s goes %.0f mm into the wall' % (what, where, 1000 * (wall - lo[i, 0])))
        over = (lo[:, 1] < lo[i, 1] - 0.03) & (lo[:, 0] < hi[i, 0] - 0.1) & (hi[:, 0] > lo[i, 0] + 0.1) & (lo[:, 2] < hi[i, 2] - 0.02) & (hi[:, 2] > lo[i, 2] + 0.02)
        air = lo[i, 1] - max([floor, *hi[over, 1]])
        if air > TOUCH:
            raise ValueError('%s: the log at %s hangs %.0f mm over what is under it' % (what, where, 1000 * air))
    return at
