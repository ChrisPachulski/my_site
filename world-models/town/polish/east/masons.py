# The masons at one arch of the aqueduct: their scaffold, ladder and hoist, and the stone that waits.
import math

import numpy as np

import tkit
from districts.east_parts import lanterns
from tkit import TAU, block, cylinder, geo, join, lathe, move, place, scatter, shift, tube, turn


def masons():
    """At one arch of the aqueduct: a scaffold of poles and boards, a ladder, cut blocks waiting, a hoist with one in its sling."""
    m = tkit.Model('east-masons')
    x0, x1, z0, z1 = 54.85, 55.95, 78.3, 83.1
    zs = (z0, (z0 + z1) / 2, z1)
    m.add('stone-timber', scatter(geo(tube([(0, -0.1, 0), (0.01, 4.0, 0.02), (-0.01, 8.6, 0)], [0.058, 0.052, 0.044], 6, caps=False)), [place(x, 0, z, 71 * k) for k, (x, z) in enumerate([(x, z) for x in (x0, x1) for z in zs])]))
    long = geo(tube([(0, 0, -2.75), (0, 0.03, 2.75)], 0.040, 6))
    m.add('stone-timber', scatter(long, [shift(x, y, zs[1]) for x in (x0, x1) for y in (2.45, 4.75, 7.05)] + [shift((x0 + x1) / 2 - 0.09, y, z) @ tkit.rot('y', 90) @ np.diag([1, 1, 0.76 / 2.75, 1]) for y in (2.45, 4.75, 7.05) for z in zs]))
    braces = [tube([(x0, 0.15, z0), (x0, 4.7, zs[1])], 0.032, 5), tube([(x0, 4.75, zs[1]), (x0, 0.4, z1)], 0.032, 5), tube([(x0, 4.8, z0), (x0, 8.2, zs[1])], 0.030, 5)]
    m.add('stone-timber', join(*braces))
    m.add('stone-timber', scatter(geo(block(-0.135, 0.135, 0.045, 0.085, -2.76, 2.76, bevel=0)), [shift(x0 - 0.015 + 0.29 * k, y, (z0 + z1) / 2 + 0.05 * (k % 3) - 0.05) for y in (2.45, 4.75, 7.05) for k in range(4)]))
    knot = geo(join(*[move(lathe([(0.050, 0), (0.076, 0), (0.076, 0.03), (0.050, 0.03)], 7), 0, 0.050 * k, 0) for k in range(2)]))
    m.add('stone-rope', scatter(knot, [shift(x, y - 0.06, z) for x in (x0, x1) for y in (2.45, 4.75, 7.05) for z in zs]))
    ladder = join(*[tube([(0, 0, s * 0.22), (0, 5.4, s * 0.19)], 0.030, 6) for s in (-1, 1)], *[tube([(0, 0.3 + 0.31 * k, -0.21), (0, 0.3 + 0.31 * k, 0.21)], 0.017, 4, caps=False) for k in range(16)])
    m.add('stone-timber', geo(turn(ladder, 'z', -11.5)).at(x0 - 1.12, 0, 79.3))
    cut = geo(block(-0.5, 0.5, 0, 0.5, -0.32, 0.32, bevel=0.022))
    m.add('stone-travertine', scatter(cut, [*[place(*at) for at in ((36.4, 0, 86.6, 6), (36.5, 0, 87.5, -3), (36.45, 0.5, 87.0, 14), (37.9, 0, 86.3, 48), (34.4, 0, 90.6, 25, 0.8))],
                                            place(53.2, 0, 84.6, 8), place(53.25, 0, 85.5, -4), place(53.2, 0.5, 85.0, 12), place(52.0, 0, 85.2, 50), place(55.35, 2.54, 82.5, 88, 0.62), place(55.45, 4.84, 79.2, 84, 0.62), place(55.4, 4.84, 80.2, 96, 0.58)]))
    m.add('stone-timber', scatter(geo(cylinder(0.075, 1.5, (0, 0.75, 0), 8)), [place(x, y, z, yaw) @ tkit.rot('z', 90) for x, y, z, yaw in ((52.7, 0.07, 83.5, 0), (52.7, 0.07, 83.1, 0), (39.6, 0.07, 88.2, 12), (39.6, 0.07, 88.5, 9), (39.55, 0.20, 88.35, 14))]))
    lanterns(m, [shift(x0 - 0.02, 2.36, z1 - 0.9)], 260.0)
    tip = (x0 - 0.95, 8.35, zs[1])                                      # the hoist: a spar over the edge, a wheel, a rope, a block in the air
    m.add('stone-timber', join(tube([(x1, 7.95, zs[1]), tip], [0.070, 0.055], 7), tube([(x0, 7.1, zs[1]), (x0 - 0.62, 8.2, zs[1])], 0.036, 6), move(turn(lathe([(0, -0.04), (0.13, -0.04), (0.10, 0), (0.13, 0.04), (0, 0.04)], 14), 'x', 90), tip[0], tip[1] - 0.22, tip[2])))
    m.add('stone-rope', join(tube([(tip[0] - 0.11, tip[1] - 0.22, tip[2]), (tip[0] - 0.11, 5.75, tip[2])], 0.014, 5), tube([(tip[0] + 0.11, tip[1] - 0.22, tip[2]), (x0, 5.0, tip[2]), (x0 + 0.02, 2.6, tip[2])], 0.014, 5),
                             *[tube([(tip[0] - 0.11, 5.75, tip[2]), (tip[0] - 0.11 + a, 5.30, tip[2] + b), (tip[0] - 0.11 + a, 4.80, tip[2] + b)], 0.012, 4) for a, b in ((-0.23, 0.0), (0.23, 0.0), (0, 0.34), (0, -0.34))]))
    m.add('stone-travertine', geo(cut).at(tip[0] - 0.11, 4.80, tip[2], 90, (0.86, 1.0, 0.70)))
    return m
