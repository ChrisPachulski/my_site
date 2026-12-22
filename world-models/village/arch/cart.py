# The cart parked across the cardo's mouth (plan.js PROPS): a flat bed with slatted sides, two spoked wheels, shafts
# resting on a trestle, eight amphorae packed in straw. Front (+z) is the shafts' end.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import Model                                       # noqa: E402
from _parts import IRON, WOOD, jar                           # noqa: E402

m = Model('cart')
m.box(WOOD, -0.68, 0.68, 0.7, 0.8, -1.25, 1.25, step=1.3)
for sx in (-1, 1):
    m.box(WOOD, *sorted((sx * 0.42, sx * 0.54)), 0.58, 0.7, -1.25, 1.25, skip='t')
    for i in range(4):
        z = -1.2 + 0.8 * i
        m.box(WOOD, *sorted((sx * 0.62, sx * 0.68)), 0.8, 1.32, z - 0.035, z + 0.035, skip='b')
    for y in (0.95, 1.2):
        m.box(WOOD, *sorted((sx * 0.68, sx * 0.715)), y, y + 0.11, -1.27, 1.27, tone=m.jitter(0.15))
    m.bar(WOOD, (sx * 0.48, 0.66, 1.2), (sx * 0.4, 0.86, 2.75), 0.075, caps='b')
    # The wheel: a rim of twelve felloes with an iron tyre, six spokes, a hub.
    with m.at(sx * 0.86, 0.6, -0.1, 90 * sx):
        R, r, t, n = 0.6, 0.5, 0.05, 14
        ring = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n + 1)]
        for (a, b), (c, d) in zip(ring, ring[1:]):
            for z, way in ((t, 1), (-t, -1)):
                m.face(WOOD, [(a * r, b * r, z), (c * r, d * r, z), (c * R, d * R, z), (a * R, b * R, z)], (0, 0, way))
            m.face(IRON, [(a * R, b * R, -t), (c * R, d * R, -t), (c * R, d * R, t), (a * R, b * R, t)], (a + c, b + d, 0))
            m.face(WOOD, [(a * r, b * r, -t), (c * r, d * r, -t), (c * r, d * r, t), (a * r, b * r, t)], (-a - c, -b - d, 0))
        for i in range(6):
            a = math.tau * i / 6 + 0.2
            m.bar(WOOD, (0.07 * math.cos(a), 0.07 * math.sin(a), 0), (0.52 * math.cos(a), 0.52 * math.sin(a), 0), 0.05)
        m.prism(WOOD, [(0.1 * math.cos(math.tau * i / 8), 0.1 * math.sin(math.tau * i / 8)) for i in range(8)], 'xy', -0.16, 0.13, caps='b')
m.box(WOOD, -0.8, 0.8, 0.56, 0.64, -0.14, -0.06, skip='lr')
m.box(WOOD, -0.62, 0.62, 0.8, 1.26, -1.25, -1.2, skip='b')
m.box(WOOD, -0.45, 0.45, 0.8, 0.86, 2.55, 2.63)
for sx in (-1, 1):
    m.bar(WOOD, (sx * 0.3, 0.82, 2.58), (sx * 0.42, -0.04, 2.42 + 0.3 * (sx > 0)), 0.06)
m.box('paint-bread', -0.62, 0.62, 0.8, 0.93, -1.2, 1.2, skip='b', ch=0.06)
for i in range(4):
    for j in range(2):
        jar(m, -0.3 + 0.6 * j, 0.88, -0.88 + 0.56 * i, 0.86 + 0.06 * ((i + j) % 2), 7, yaw=30 * i + 50 * j)
m.finish({'eye': ((3.4, 1.6, 3.4), (0, 0.8, 0.4), 40)}, reach=0.6)
