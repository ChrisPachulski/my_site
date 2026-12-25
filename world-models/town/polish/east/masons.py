# The masons at one arch of the aqueduct: their scaffold, ladder and hoist, the stone that waits and the tools they put down.
import math

import numpy as np

import tkit
from polish import square
from polish.east import kit, water, yards
from tkit import TAU, block, geo, join, lathe, merge, place, prism, rot, shift, tube, turn

lay, size, made = kit.lay, kit.size, kit.made
X0, X1, Z0, Z1 = 54.85, 55.95, 78.3, 83.1
ZS = (Z0, (Z0 + Z1) / 2, Z1)
FLOORS = (2.45, 4.75, 7.05)


def lashing():
    """Rope round an upright and the pole tied to it: two wraps, a cross over them, a tail hanging."""
    loop = lambda y, tip: tube([(0.066 * math.sin(TAU * k / 14), y + tip * math.cos(TAU * k / 14), 0.066 * math.cos(TAU * k / 14)) for k in range(15)][::2] , 0.010, 4)      # noqa: E731
    return geo(join(loop(-0.05, 0.006), loop(-0.03, 0.006), loop(0.05, 0.05), loop(0.05, -0.05), tube([(0.05, -0.04, 0.05), (0.075, -0.10, 0.06), (0.068, -0.20, 0.064), (0.080, -0.27, 0.060)], [0.010, 0.009, 0.009, 0.013], 6)))


def face(w, h, seed):
    """A dressed face w by h on z = 0: a smooth margin, the middle left proud and pecked."""
    r = tkit.rng(('dressed', seed))
    xs = [-w / 2, -w / 2 + 0.045, -w / 2 + 0.055, *np.linspace(-w / 2 + 0.12, w / 2 - 0.12, 7), w / 2 - 0.055, w / 2 - 0.045, w / 2]
    ys = [-h / 2, -h / 2 + 0.045, -h / 2 + 0.055, *np.linspace(-h / 2 + 0.11, h / 2 - 0.11, 4), h / 2 - 0.055, h / 2 - 0.045, h / 2]
    return yards.quads(np.array([[(x, y, 0.0 if i < 2 or j < 2 or i > len(ys) - 3 or j > len(xs) - 3 else 0.009 + 0.008 * r.random()) for j, x in enumerate(xs)] for i, y in enumerate(ys)]), out=(0, 0, 1))


def cut_stone(k):
    """A block 1 by 0.5 by 0.64 with drafted margins, on y = 0."""
    return merge([geo(block(-0.5, 0.5, 0, 0.5, -0.32, 0.32, bevel=0.012))] + [face(0.96, 0.46, (k, s)).xf(rot('y', 90 - 90 * s) @ shift(0, 0.25, 0.3205)) for s in (-1, 1)] + [face(0.60, 0.46, (k, s, 'end')).xf(rot('y', 90 * s) @ shift(0, 0.25, 0.5005)) for s in (-1, 1)])


def marks(k):
    """The lewis hole in a block's top, and its cutter's mark."""
    bar = lambda x, y, long, a: geo(block(-long / 2, long / 2, -0.005, 0.005, 0.318, 0.340, bevel=0)).xf(shift(x, y, 0) @ rot('z', a))      # noqa: E731
    sign = ([(0, 0.25, 0.12, 90), (0.03, 0.27, 0.08, 40), (0.03, 0.23, 0.08, -40)], [(0, 0.25, 0.11, 60), (0.028, 0.25, 0.11, -60), (0.014, 0.23, 0.07, 0)])[k]
    return merge([geo(block(-0.055, 0.055, 0.49, 0.502, -0.014, 0.014, bevel=0))] + [bar(*s) for s in sign])


def stones(m, mats):
    for k in range(2):
        lay(m, 'stone-travertine', made('mason-cut-%d' % k, cut_stone, k), mats[k::2])
        lay(m, 'stone-granite', made('mason-mark-%d' % k, marks, k), mats[k::2])


def masons():
    """At one arch of the aqueduct: a scaffold of poles and boards, a ladder, cut blocks waiting, a hoist with one in its grip."""
    m = tkit.Model('east-masons')
    r = tkit.rng('masons')
    ups = [place(x, 0, z, 71 * k) for k, (x, z) in enumerate([(x, z) for x in (X0, X1) for z in ZS])]
    lay(m, 'stone-timber', made('mason-pole', lambda: geo(tube([(0, -0.1, 0), (0.012, 2.4, 0.01), (0.006, 4.6, 0.022), (-0.012, 6.8, 0.008), (0, 8.6, 0)], [0.058, 0.055, 0.052, 0.048, 0.043], 10))), ups)
    lay(m, 'stone-bark', made('mason-bark', lambda: geo(tube([(0.010, -0.3, 0), (0.014, -0.1, 0.002), (0.013, 0.2, 0), (0.008, 0.34, 0)], [0.046, 0.053, 0.052, 0.042], 10))), [M @ shift(0.01, y, 0.01) @ rot('y', 130 * i) for M in ups for i, y in enumerate((0.7 + 0.8 * r.random(), 3.3 + r.random(), 5.6 + r.random()))])
    rail = made('mason-rail', lambda: geo(tube([(0, 0, -0.5), (0, 0.004, 0), (0, 0, 0.5)], [0.040, 0.038, 0.035], 10)))
    lay(m, 'stone-timber', rail, [shift(x, y - 0.07, ZS[1] + 0.05 * r.random()) @ size(1, 1, 5.35 + 0.3 * r.random()) for x in (X0 + 0.085, X1 - 0.085) for y in FLOORS] + [shift((X0 + X1) / 2 - 0.05, y + 0.005, z + 0.075) @ rot('y', 90) @ size(1, 1, 1.45) for y in FLOORS for z in ZS])
    m.add('stone-timber', [geo(tube([a, b], [0.036, 0.030], 10)) for a, b in (((X0 - 0.07, 0.15, Z0), (X0 - 0.07, 4.7, ZS[1])), ((X0 - 0.07, 4.75, ZS[1]), (X0 - 0.07, 0.4, Z1)), ((X0 - 0.07, 4.8, Z0), (X0 - 0.07, 8.2, ZS[1])))])
    lay(m, 'stone-rope', made('mason-lash', lashing), [shift(x, y - 0.04, z) @ rot('y', 90 * int(4 * r.random())) for x in (X0, X1) for y in FLOORS for z in ZS])
    lime = []
    for k in range(2):
        lay(m, ('stone-wood-worn', 'stone-wood-grey')[k], made('mason-plank-%d' % k, yards.plank, k), [shift(X0 + 0.02 + 0.285 * i + 0.13, y + 0.045, Z0 - 0.12 - 0.30 * r.random()) @ rot('y', -90) @ size(5.2 + 0.35 * r.random(), 0.04, 0.27) for y in FLOORS for i in range(4) if i % 2 == k])
    for y in FLOORS:
        lime += [(shift(X0 + 0.2 + 0.7 * r.random(), y + 0.087, Z0 + 0.3 + 4.2 * r.random()), 0.10 + 0.16 * r.random(), 0.08 + 0.10 * r.random()) for _ in range(4)]
    water.patches(m, 'stone-plaster', lime + [(shift(54.2 + 0.5 * r.random(), -0.016, 80.6 + 2 * r.random()), 0.22, 0.16) for _ in range(4)])
    A = shift(X0 - 1.12, 0, 79.3) @ rot('z', -11.5)
    yards.rods(m, 'stone-timber', [((A @ [0, 0, s * 0.22, 1])[:3], (A @ [0, 5.4, s * 0.19, 1])[:3], 0.031) for s in (-1, 1)])
    for mat, some in (('stone-wood-worn', [k for k in range(16) if k != 5]), ('stone-bread', [5])):
        yards.rods(m, mat, [((A @ [0, 0.3 + 0.31 * k, -0.25, 1])[:3], (A @ [0, 0.3 + 0.31 * k, 0.25, 1])[:3], 0.017) for k in some])
    stones(m, [place(*at) for at in ((36.4, 0, 86.6, 6), (36.5, 0, 87.5, -3), (36.45, 0.5, 87.0, 14), (37.9, 0, 86.3, 48), (34.4, 0, 90.6, 25, 0.8), (53.2, 0, 84.6, 8), (53.25, 0, 85.5, -4), (53.2, 0.5, 85.0, 12), (55.35, 2.54, 82.5, 88, 0.62), (55.45, 4.84, 79.2, 84, 0.62), (55.4, 4.84, 80.2, 96, 0.58))])
    lay(m, 'stone-timber', rail, [place(x, y, z, yaw + 90) @ size(1.8, 1.8, 1.5) for x, y, z, yaw in ((52.7, 0.04, 83.5, 0), (52.7, 0.04, 83.1, 0), (39.6, 0.04, 88.2, 12), (39.6, 0.04, 88.5, 9), (39.55, 0.16, 88.35, 14))])
    B = place(55.4, 0, 82.2, 90)                                         # under the scaffold: trough, hoe, sand, the drawn board
    m.add('stone-wood-grey', [geo(block(*b, bevel=0.006)).xf(B) for b in ((-0.42, 0.42, 0, 0.04, -0.24, 0.24), (-0.42, 0.42, 0.04, 0.22, -0.24, -0.205), (-0.42, 0.42, 0.04, 0.22, 0.205, 0.24), (-0.42, -0.385, 0.04, 0.22, -0.205, 0.205), (0.385, 0.42, 0.04, 0.22, -0.205, 0.205))])
    lay(m, 'stone-plaster', made('mason-heap', yards.heap_skin, 2), [B @ shift(0, 0.05, 0) @ size(0.37, 0.12, 0.195)])
    yards.rods(m, 'stone-wood-worn', [((B @ [0.1, 0.16, 0.0, 1])[:3], (B @ [0.62, 1.25, 0.12, 1])[:3], 0.015)])
    m.add('stone-iron', geo(block(-0.07, 0.07, 0.10, 0.22, -0.006, 0.006, bevel=0.002)).xf(B @ shift(0.08, 0, 0) @ rot('y', 90)))
    lay(m, 'stone-plaster-ochre', made('mason-heap', yards.heap_skin, 2), [place(55.4, -0.03, 80.9, 40) @ size(0.46, 0.34, 0.50)])
    D = place(55.72, 0.0, 79.4, -90) @ rot('x', -11)
    m.add('stone-timber', geo(block(-0.60, 0.60, 0, 1.0, -0.03, 0.0, bevel=0.006)).xf(D))
    m.add('stone-plaster', geo(block(-0.56, 0.56, 0.04, 0.96, 0.0, 0.010, bevel=0.003)).xf(D))
    arc = lambda q: tube([(q * math.cos(a), 0.22 + q * math.sin(a), 0.011) for a in np.linspace(0, math.pi, 25)], 0.0035, 4)      # noqa: E731
    m.add('stone-paint-red', geo(join(arc(0.34), arc(0.48), *[tube([(0.34 * math.cos(a), 0.22 + 0.34 * math.sin(a), 0.011), (0.48 * math.cos(a), 0.22 + 0.48 * math.sin(a), 0.011)], 0.003, 4) for a in np.linspace(0, math.pi, 6)], tube([(-0.52, 0.22, 0.011), (0.52, 0.22, 0.011)], 0.003, 4), tube([(0, 0.10, 0.011), (0, 0.80, 0.011)], 0.0025, 4))).xf(D))
    water.patches(m, 'stone-plaster', [(place(52.4, -0.018, 85.2, 30), 0.8, 0.6), (place(36.9, -0.018, 87.0, 80), 0.8, 0.6)])
    kit.lantern(m, shift(X0 - 0.02, 2.30, Z1 - 0.9), 260.0, 1)
    tx, ty, tz = X0 - 0.95, 8.35, ZS[1]                                  # the hoist
    px, py = tx - 0.11, ty - 0.30
    m.add('stone-timber', [geo(tube([(X1, 7.95, tz), (tx - 0.1, ty + 0.03, tz)], [0.070, 0.055], 12)), geo(tube([(X0, 7.1, tz), (X0 - 0.62, 8.2, tz)], 0.036, 10))])
    m.add('stone-wood-red', [geo(block(tx - 0.10, tx + 0.10, py - 0.17, py + 0.17, tz + s * 0.045 - 0.014, tz + s * 0.045 + 0.014, bevel=0.012)) for s in (-1, 1)])
    m.add('stone-bronze', geo(turn(lathe([(0, -0.028), (0.115, -0.028), (0.096, 0), (0.115, 0.028), (0, 0.028)], 28), 'x', 90)).at(tx, py, tz))
    m.add('stone-rope', [geo(tube(p, 0.013, 8)) for p in ([(px, py, tz), (px, 5.62, tz)], [(tx + 0.10, py, tz), (tx + 0.35, 6.4, tz + 0.03), (X0 - 0.10, 4.6, tz + 0.05), (X0 - 0.07, 2.6, tz)], [(tx - 0.06, ty + 0.09, tz), (tx, ty + 0.10, tz + 0.06), (tx, py + 0.15, tz + 0.05)])])
    H = shift(px, 5.30, tz)                                              # hook, ring and the lewis let into the stone
    m.add('stone-iron', geo(join(tube([(0, 0.34, 0), (0, 0.24, 0), (0.05, 0.19, 0), (0.045, 0.13, 0), (0, 0.11, 0), (-0.04, 0.14, 0)], [0.014, 0.014, 0.014, 0.013, 0.011, 0.006], 8), tube([(0, 0.075 + 0.05 * math.cos(TAU * k / 16), 0.05 * math.sin(TAU * k / 16)) for k in range(17)], 0.009, 8), *[block(x - 0.016, x + 0.016, -0.04, 0.06, -0.016, 0.016, bevel=0.003) for x in (-0.036, 0, 0.036)], tube([(-0.065, 0.035, 0), (0.065, 0.035, 0)], 0.008, 8))).xf(H))
    stones(m, [place(px, 4.80, tz, 90, (0.86, 1.0, 0.70))])
    kit.footed(m, [(53.2, 85.05, 0.5, 0.8, 0), (52.0, 85.2, 0.5, 0.32, 50), (36.45, 87.05, 0.5, 0.8, 0), (37.9, 86.3, 0.5, 0.32, 48), (34.4, 90.6, 0.4, 0.26, 25), (55.4, 80.7, 0.7, 2.5, 0)])
    return m
