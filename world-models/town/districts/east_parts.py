# What the east's files share: a piece made once and laid many times, so a visitor fetches it once.
import math

import numpy as np

import flora
import parts
import sculpt
import tkit
from tkit import scatter

_made = {}


def once(key, fn):
    if key not in _made:
        _made[key] = fn()
    return _made[key]


def coarse(level, fn):
    """fn() with every sculpted part at so much of the triangles it asks for (sculpt.LEVEL): for what nobody sees close to."""
    was, sculpt.LEVEL = sculpt.LEVEL, level
    try:
        return fn()
    finally:
        sculpt.LEVEL = was


def lanterns(m, at, watts=130.0, pool=0.0):
    """parts.lantern() hung at each matrix: iron and glass in both registers, its light after hours. pool: the light it lays on the ground
    under it, from nearer the ground than it hangs."""
    one = once('lantern', lambda: tkit.Model('lantern'))
    if not one.parts:
        parts.lantern(one, tkit.shift(0, 0, 0), 'shell', 0)
    for (_, mat), geos in one.parts.items():
        m.add(mat, scatter(tkit.merge(geos), at))
    for M in at:
        m.light((M @ [0, -0.33, 0, 1.0])[:3], 'lit-lamp', watts, 0.1, 'night')
        if pool:
            m.light((M @ [0, -1.35, 0, 1.0])[:3], 'lit-window', pool, 0.1, 'night')


def leaves():
    """A bush's crown, a metre across, its foot at 0: grown as the trees' are (flora.sow) and stored once. Bushes, laurels, ivy and what
    hangs from wet stone here are this one, set down at every size."""
    def grow():
        lumps = [sculpt.ell((0.22 * math.sin(2.1 * k), 0.30 + 0.09 * k, 0.22 * math.cos(2.1 * k)), (0.27, 0.25, 0.27)) for k in range(4)]
        solid = flora.ruffled(sculpt.blend(0.10, *lumps), 0.08, 0.30, 7)
        return flora.sow(solid, 92, lambda p: 0.31, lambda P, N: N * [0.8, 0.6, 0.8] + np.array([0, 0.35, 0]), wide=0.9, seed='east-bush', step=0.09, reach=0.25, sink=0.09, swing=70)
    return once('leaves', grow)


def bushes(m, at, mat='stone-sprig-box'):
    """Bushes at each (x, y, z, size)."""
    def grow():
        r = tkit.rng('stems')
        return tkit.geo(tkit.join(*[tkit.tube([(0.05 * math.sin(k), -0.05, 0.05 * math.cos(k)), (0.13 * math.sin(k + 0.4), 0.24, 0.13 * math.cos(k + 0.4)), ((0.26 + 0.08 * r.random()) * math.sin(k), 0.60, (0.26 + 0.08 * r.random()) * math.cos(k))], [0.020, 0.013, 0.005], 3, caps=False) for k in range(6)]))
    m.add('stone-bark', scatter(once('stems', grow), [tkit.place(x, y, z, 137 * k, s) for k, (x, y, z, s) in enumerate(at)]))
    m.add(mat, scatter(leaves(), [tkit.place(x, y - 0.05 * s, z, 137 * k) @ np.diag([s, s * (0.86 + 0.09 * (k % 3)), s, 1.0]) for k, (x, y, z, s) in enumerate(at)]))


def grass():
    """A drift of grass, a metre and a half across, stored once."""
    return once('grass', lambda: flora.sow(sculpt.ell((0, -0.04, 0), (0.60, 0.05, 0.60)), 20, lambda p: 0.62 - 0.40 * math.hypot(p[0], p[2]), lambda P, N: N * [0.25, 0, 0.25] + np.array([0, 1.0, 0]), wide=1.1, seed='east-grass', step=0.06, reach=0.2, sink=0.02, swing=90, keep=lambda P, N: (P[:, 1] > -0.04) * 1.0))


def cover():
    """Low growth, a metre and a half across: what holds the ground between the tufts."""
    return once('cover', lambda: flora.sow(sculpt.ell((0, -0.03, 0), (0.72, 0.045, 0.72)), 26, lambda p: 0.20 + 0.05 * math.sin(9 * p[0]), lambda P, N: N * [0.35, 0, 0.35] + np.array([0, 1.0, 0]), wide=1.3, seed='east-cover', step=0.06, reach=0.12, sink=0.02, swing=90, keep=lambda P, N: (P[:, 1] > -0.03) * np.clip(1.25 - np.hypot(P[:, 0], P[:, 2]) / 0.72, 0, 1)))


def gravel():
    """A scatter of small stones, a metre and a half across."""
    def grow():
        r = tkit.rng('gravel')
        bits = []
        for k in range(8):
            a, d, q = r.random() * tkit.TAU, 0.8 * math.sqrt(r.random()), 0.016 + 0.050 * r.random() ** 3
            bits.append(tkit.move(tkit.cone(q * 1.1, q * 0.55, (0, -0.012, 0), 5), d * math.sin(a), 0, d * math.cos(a)))
        return tkit.geo(tkit.join(*bits))
    return once('gravel', grow)


def kerb():
    """A kerb stone one long by one wide, its top at 0."""
    return once('kerb', lambda: tkit.geo(tkit.block(-0.5, 0.5, -0.16, 0.0, -0.5, 0.5, bevel=0.03)))
