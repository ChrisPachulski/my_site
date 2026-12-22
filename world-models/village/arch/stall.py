# A market stall (plan.js PROPS, three of them): four posts, a striped cloth, a counter with a slatted front. By day
# three crates: fruit, bread and clay jars. After hours lit bottles in the same crates and a lantern on the post.
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import Model                                       # noqa: E402
from _parts import IRON, WOOD, jar, stripes                  # noqa: E402

m = Model('stall')
for sx in (-1, 1):
    m.box(WOOD, sx * 1.32 - 0.045, sx * 1.32 + 0.045, -0.05, 2.12, 0.86, 0.95, skip='b')
    m.box(WOOD, sx * 1.32 - 0.045, sx * 1.32 + 0.045, -0.05, 2.52, -0.95, -0.86, skip='b')
    m.bar(WOOD, (sx * 1.32, 2.44, -0.95), (sx * 1.32, 2.06, 0.98), 0.06, caps='ab')
    m.box(WOOD, sx * 1.32 - 0.03, sx * 1.32 + 0.03, 0.7, 0.78, -0.86, 0.86, skip='kf')
for y, z in ((2.08, 0.95), (2.46, -0.92)):
    m.box(WOOD, -1.45, 1.45, y - 0.03, y + 0.03, z - 0.03, z + 0.03)
stripes(m, -1.55, 1.55, (-1.05, 2.52), (1.12, 2.11), ('paint-awningCream', 'paint-awningViolet'), 9)
# The counter: a top that overhangs, planks across the front, a shelf under it.
m.box(WOOD, -1.42, 1.42, 0.84, 0.91, -0.02, 0.98, step=1.5)
for i in range(3):
    m.box(WOOD, -1.3, 1.3, 0.14 + 0.24 * i, 0.35 + 0.24 * i, 0.88, 0.92, skip='', tone=m.jitter(0.2))
m.box(WOOD, -1.28, 1.28, 0.3, 0.34, 0.05, 0.86, skip='lr')
CRATES = (-0.92, 0.0, 0.92)
for x in CRATES:                                            # shallow crates, propped toward the buyer
    for z0, z1, y1 in ((0.1, 0.13, 1.14), (0.84, 0.87, 1.0)):
        m.box(WOOD, x - 0.4, x + 0.4, 0.91, y1, z0, z1, skip='b')
    for sx in (-1, 1):
        a, b = sorted((x + sx * 0.4, x + sx * 0.37))
        m.prism(WOOD, [(0.13, 0.91), (0.84, 0.91), (0.84, 1.0), (0.13, 1.14)], 'zy', a, b, skip=(0,))
    m.face('paint-dark', [(x - 0.37, 0.95, 0.84), (x + 0.37, 0.95, 0.84), (x + 0.37, 1.04, 0.13), (x - 0.37, 1.04, 0.13)], (0, 1, 0.1))


def ball(mat, x, y, z, r, n=6, squash=1.0):
    m.lathe(mat, [(r * 0.8, y - r * 0.5 * squash), (r * 0.87, y + r * 0.45 * squash), (0.0, y + r * squash)], n, x, z, start=m.rng.random() * 60, tone=m.jitter(0.16))


bed = lambda z: 1.04 - (z - 0.13) * 0.127
with m.into('day'):
    for i in range(4):
        for j in range(3):
            z = 0.24 + 0.17 * i
            ball('paint-fruit' if (i + j) % 3 else 'paint-fruitGold', CRATES[0] - 0.24 + 0.24 * j + (0.05 if i % 2 else -0.03), bed(z) + 0.055, z, 0.095)
    for i in range(3):
        for j in range(2):
            z = 0.26 + 0.23 * i
            ball('paint-bread', CRATES[1] - 0.18 + 0.36 * j, bed(z) + 0.05, z, 0.165, 7, 0.55)
    for i, (dx, z, s) in enumerate(((-0.22, 0.3, 0.42), (0.02, 0.27, 0.48), (0.25, 0.33, 0.38), (-0.12, 0.62, 0.32), (0.16, 0.65, 0.34))):
        jar(m, CRATES[2] + dx, bed(z), z, s, 5, handles=False)
with m.into('night'):
    glows = ('glow-cryo', 'glow-magenta', 'glow-lime')
    for k, x in enumerate(CRATES):
        for i, (dx, z, s) in enumerate(((-0.24, 0.28, 1.0), (0.02, 0.24, 1.25), (0.26, 0.3, 0.9), (-0.12, 0.58, 0.8), (0.15, 0.62, 0.95))):
            y, u = bed(z), x + dx
            m.lathe(glows[(k + i) % 3], [(0.07 * s, y), (0.075 * s, y + 0.13 * s), (0.025 * s, y + 0.2 * s), (0.022 * s, y + 0.25 * s)], 6, u, z)
            m.lathe(WOOD, [(0.032 * s, y + 0.245 * s), (0.0, y + 0.31 * s)], 4, u, z)
    with m.at(0.0, 1.86, 0.3):
        m.bar(IRON, (0, 0.5, 0), (0, 0.14, 0), 0.02)
        m.lathe(IRON, [(0.16, 0.0), (0.16, 0.02), (0.05, 0.12), (0.0, 0.15)], 4, start=45)
        m.box(IRON, -0.1, 0.1, -0.3, -0.27, -0.1, 0.1)
        with m.light('lantern'):
            m.box('glow-lantern', -0.075, 0.075, -0.27, 0.0, -0.075, 0.075, skip='tb')
m.finish({'eye': ((-1.6, 1.6, 4.2), (0, 1.2, 0), 45)}, reach=0.7)
