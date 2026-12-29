# What grows on the open ground of the odeon's side, by the bush: a myrtle, a rosemary and a broom, each grown once and set down turned and sized. By day they
# are in flower; after hours the flowers are shut and small mushrooms light the earth under some.
import math
from functools import cache

import numpy as np

import flora
import sculpt
import tkit
from polish import square
from polish.east import kit
from tkit import TAU, ball, geo, join, lathe, place, rot, shift, tube

lay, size, made = kit.lay, kit.size, kit.made
UP = np.array([0, 1.0, 0])


@cache
def crown(kind):
    """A bush's leaves, about a metre across, its foot at 0: 0 a myrtle, close and round; 1 a rosemary, in upright wands; 2 a broom, taller and open, arching out."""
    if kind == 0:
        lumps = [((0.0, 0.40, 0.0), 0.36), ((0.27, 0.30, 0.10), 0.27), ((-0.24, 0.33, 0.14), 0.28), ((0.04, 0.28, -0.27), 0.27), ((-0.12, 0.58, -0.06), 0.24), ((0.18, 0.54, -0.04), 0.21)]
        solid, count, long, way, wide, sink = 0.10, 250, 0.225, lambda P, N: N * [1, 0.8, 1] + 0.30 * UP, 1.0, 0.07
    elif kind == 1:
        lumps = [((0.17 * math.sin(2.4 * k) * math.sqrt(k / 7), 0.30 + 0.06 * (k % 3), 0.17 * math.cos(2.4 * k) * math.sqrt(k / 7)), 0.23) for k in range(8)]
        solid, count, long, way, wide, sink = 0.06, 210, 0.30, lambda P, N: N * [0.45, 0.1, 0.45] + UP, 0.62, 0.10
    else:
        lumps = [((0.24 * math.sin(2.1 * k), 0.52 + 0.10 * (k % 2), 0.24 * math.cos(2.1 * k)), 0.25) for k in range(4)] + [((0, 0.36, 0), 0.22)]
        solid, count, long, way, wide, sink = 0.12, 190, 0.36, lambda P, N: N * [0.9, 0.2, 0.9] + 0.75 * UP, 0.72, 0.12
    f = flora.ruffled(sculpt.blend(solid, *[sculpt.ell(c, (q, q * 0.92, q)) for c, q in lumps]), 0.06, 0.24, 11 + kind)
    return flora.sow(f, count, lambda p: long * (0.82 + 0.36 * abs(math.sin(17 * p[0] + 9 * p[2]))), way, wide=wide, seed='east-bush-%d' % kind, step=0.085, reach=0.25, sink=sink, swing=46)


@cache
def wood(kind):
    """Its stems, and a dark middle that no light comes through."""
    r = tkit.rng(('bush-wood', kind))
    stems = [tube([(0.04 * math.sin(k), -0.06, 0.04 * math.cos(k)), (0.10 * math.sin(k + 0.4), 0.18, 0.10 * math.cos(k + 0.4)), ((0.20 + 0.08 * r.random()) * math.sin(k), 0.46, (0.20 + 0.08 * r.random()) * math.cos(k))], [0.019, 0.013, 0.005], 5, caps=False) for k in range(6)]
    mid = flora.rough(ball(1.0, (0, 0, 0), 2), 0.22, 3.0, kind) or ball(1.0, (0, 0, 0), 2)
    return geo(join(*stems)), geo(mid)


@cache
def heads(kind):
    """The places of its flowers over the crown: [4x4]."""
    r, out = tkit.rng(('bush-heads', kind)), []
    for _ in range((26, 34, 40)[kind]):
        a, u = TAU * r.random(), 0.15 + 0.85 * r.random() ** 0.7
        c = math.sqrt(1 - u * u)
        q, h, mid = ((0.44, 0.40, 0.36), (0.36, 0.44, 0.40), (0.50, 0.42, 0.50))[kind]
        out.append(shift(q * c * math.sin(a), mid + h * u, q * c * math.cos(a)) @ rot('y', math.degrees(a)) @ rot('x', math.degrees(math.acos(u)) * 0.8))
    return out


def bushes(m, at):
    """Bushes at each (x, y, z, size): their kind, turn and height told by which one it is."""
    sets = {}
    for k, (x, y, z, s) in enumerate(at):
        kind = 0 if k % 7 < 5 else 1
        M = place(x, y - 0.03, z, 137 * k) @ size(s * 0.94, s * (0.80 + 0.10 * (k % 3)), s * 0.94)
        sets.setdefault(kind, []).append(M)
    bloom = made('bush-bloom', lambda: square.soft(square.whirl([(0, 0.0), (1.0, 0.55), (0, 0.22)], 6, lambda k, a, r, y: (r, y + 0.12 * math.cos(3 * a) * (k == 1)))))
    bud = made('bush-bud', lathe, [(0, 0), (0.32, 0.45), (0, 1.1)], 5)
    cap = made('bush-cap', lambda: square.soft(geo(lathe([(0.10, 0.62), (0.52, 0.58), (0.56, 0.66), (0.42, 0.90), (0.20, 1.03), (0, 1.07)], 16))))
    stalk = made('bush-stalk', lathe, [(0.13, -0.1), (0.09, 0.3), (0.11, 0.66)], 9)
    r = tkit.rng('bush-caps')
    for kind, Ms in sets.items():
        stems, mid = wood(kind)
        lay(m, 'stone-bark', stems, Ms)
        lay(m, 'stone-leaf-box', mid, [M @ shift(0, (0.34, 0.34, 0.46)[kind], 0) @ size(*((0.30, 0.25, 0.30), (0.20, 0.22, 0.20), (0.24, 0.20, 0.24))[kind]) for M in Ms])
        m.add(('stone-sprig-box', 'stone-needle-rosemary', 'stone-sprig-box')[kind], tkit.scatter(crown(0), Ms if len(Ms) > 1 else Ms * 2))
        petal, q = (('stone-petal-white', 0.026), ('stone-petal-violet', 0.019), ('stone-petal-gold', 0.025))[kind]
        spots = [M @ H @ size(q) for M in Ms for H in heads(kind)]
        lay(m, petal, bloom, spots[::4], 'day')
        lay(m, petal, bud, spots[::9], 'night')
    for k, (x, y, z, s) in enumerate(at):                               # after hours, a few under every other one
        if k % 2:
            continue
        for i in range(5):
            a, h = TAU * r.random(), 0.05 + 0.08 * r.random()
            M = shift(x + s * (0.42 + 0.14 * r.random()) * math.sin(a), y + 0.02, z + s * (0.42 + 0.14 * r.random()) * math.cos(a)) @ rot('x', 14 * (r.random() - 0.5)) @ rot('y', 360 * r.random()) @ size(h * 0.9, h, h * 0.9)
            lay(m, 'stone-petal-white', stalk, [M], 'night')
            lay(m, ('lit-cyan', 'lit-magenta', 'lit-violet')[k // 2 % 3], cap, [M], 'night')
    kit.footed(m, [(x, z, 0.30 * s, 0.28 * s, 137 * k) for k, (x, y, z, s) in enumerate(at)], y=-0.027)
