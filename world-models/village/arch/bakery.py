# The bakery (plan.js: bakery, 13 x 11, front toward +z): the oven built into its arch, its fire in the shell so it
# burns in both registers, a counter of loaves, a door. Red awning by day.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import TRIM, VOID, Model                           # noqa: E402
from _parts import WOOD, arch, awning, door, ground_floor, knee, lantern, leaf, roman_storey, timber_storey  # noqa: E402

W, D, H = 13.0, 11.0, 4.0
m = Model('bakery')
ground_floor(m, W, D, H, [arch(-2, 3.8, 3.45, rise=1.5, n=9, depth=1.2), door(3.7, 1.3, 2.5)])
with m.at(0, 0, D / 2):
    # The oven's front: a clay breast across the arch, a domed mouth in it with the fire behind, a ledge.
    x, z, r = -2.55, -0.62, 0.52
    ring = [(x - r * math.cos(math.pi * i / 7), 1.14 + r * math.sin(math.pi * i / 7)) for i in range(8)]
    left, right, top = -3.9, -1.25, 2.3
    m.face('paint-clay', [(left, 0.02, z), (right, 0.02, z), (right, 1.0, z), (left, 1.0, z)], (0, 0, 1))
    m.face('paint-clay', [(left, 1.0, z), (ring[0][0], 1.0, z), *[(*p, z) for p in ring[:4]], (ring[3][0], top, z), (left, top, z)], (0, 0, 1))
    m.face('paint-clay', [(right, 1.0, z), (ring[-1][0], 1.0, z), *[(*p, z) for p in reversed(ring[3:])], (ring[3][0], top, z), (right, top, z)], (0, 0, 1))
    m.face('paint-clay', [(right, 0.02, z), (right, top, z), (right, top, z - 0.55), (right, 0.02, z - 0.55)], (1, 0, 0))
    m.face('paint-clay', [(left, top, z), (right, top, z), (right - 0.3, 2.95, z - 0.3), (left, 2.95, z - 0.3)], (0, 0.4, 1))
    m.face('paint-clay', [(right, top, z), (right, top, z - 0.55), (right - 0.3, 2.95, z - 0.55), (right - 0.3, 2.95, z - 0.3)], (1, 0.4, 0))
    m.box(TRIM, left, right + 0.08, 0.88, 1.0, z, z + 0.24, skip='kl')
    mouth = [(x - r, 1.0), *ring, (x + r, 1.0)]
    for (a, b), (c, d) in zip(mouth, mouth[1:]):
        m.face('paint-dark', [(a, b, z), (c, d, z), (c, d, z - 0.3), (a, b, z - 0.3)], (x - (a + c) / 2, 1.2 - (b + d) / 2, 0))
    m.face('paint-dark', [(a, b, z - 0.3) for a, b in mouth], (0, 0, 1))
    with m.light('ember'):
        m.face('glow-ember', [(x - 0.4, 1.02, z - 0.28), (x + 0.4, 1.02, z - 0.28), (x + 0.3, 1.24, z - 0.28), (x + 0.12, 1.17, z - 0.28), (x + 0.02, 1.4, z - 0.28), (x - 0.14, 1.2, z - 0.28), (x - 0.27, 1.32, z - 0.28)], (0, 0, 1))
        m.face('glow-ember', [(x - 0.4, 1.02, z - 0.28), (x + 0.4, 1.02, z - 0.28), (x + 0.36, 1.02, z - 0.06), (x - 0.36, 1.02, z - 0.06)], (0, 1, 0))
    # The counter on the other side, loaves on it and on the shelf behind.
    m.box(WOOD, -1.1, -0.1, 0.02, 0.95, -0.7, -0.22, skip='bkr')
    m.box(WOOD, -1.18, -0.1, 0.95, 1.02, -0.76, -0.14, skip='kr')
    for y, zz, xs in ((1.02, -0.42, (-0.95, -0.62, -0.3)), (1.86, -1.0, (-0.9, -0.5, -0.2))):
        for u in xs:
            m.lathe('paint-bread', [(0.15, y), (0.155, y + 0.06), (0.09, y + 0.13), (0.0, y + 0.145)], 7, u, zz, tone=m.jitter(0.2))
    m.box(WOOD, -1.2, -0.1, 1.8, 1.86, -1.18, -0.84, skip='klr')
    leaf(m, 3.06, 0.04, 2.45, 1.26, -0.4, turn=20, hinge=-1, battens=3)
with m.into('day'):
    roman_storey(m, -W / 2, W / 2, D, H, stucco='paint-stucco', rise=1.75, windows=4)
    with m.at(0, 0, D / 2):
        awning(m, -2, 4.6, 2.85, mats=('paint-awningRed', 'paint-awningCream'))
with m.into('night'):
    timber_storey(m, -W / 2, W / 2, D, H, jetty=0.85, height=3.0, rise=4.5, plaster='paint-plaster', roof='paint-slateCool', bays=6, dark=(1,), dormers=(-2.9, 1.3), stack=(4.3, 0.5))
    for x in (-6.2, 1.25, 6.2):
        knee(m, x, H - 0.02, D / 2, D / 2 + 0.8)
    lantern(m, 0.62, 2.95, D / 2 + 0.95, arm=0.95)
    lantern(m, 5.0, 2.95, D / 2 + 0.95, arm=0.95)
m.finish({'eye': ((-5, 1.6, 15), (0, 2.8, 5), 52), 'far': ((-3, 1.6, 26), (0, 4.6, 0), 42), 'oven': ((-1.6, 1.5, 9), (-2.2, 1.6, 5), 45)}, reach=1.7)
