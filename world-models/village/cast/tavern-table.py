# The table outside the tavern: a plank top on a trestle, a stool at each end (local x -1 and +1, the
# players' places), a third of it spare. By day a board of latrunculi with dice; after hours a hand
# of cards, two cups and the lamp.
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

TOP, SEAT = 0.72, 0.40


def stool(f, x):
    f.add('shell', 'paint-wood', k.kit.cylinder(0.185, 0.045, (x, SEAT - 0.0225, 0), 10, 0.008))
    for a in (0.5, 2.594, 4.689):
        s, c = k.math.sin(a), k.math.cos(a)
        f.add('shell', 'paint-wood', k.tube([(x + 0.115 * s, SEAT - 0.03, 0.115 * c), (x + 0.165 * s, -0.005, 0.165 * c)], [0.022, 0.017], 6))


def cup(f, node, x, z, wine='paint-dark'):
    f.add(node, 'paint-clay', k.kit.move(k.kit.lathe([(0, 0), (0.026, 0), (0.030, 0.012), (0.040, 0.078), (0.034, 0.078), (0.032, 0.060), (0, 0.060)], 9), x, TOP, z), 50)
    f.add(node, wine, k.kit.move(k.kit.lathe([(0, 0.058), (0.031, 0.058), (0.031, 0.063), (0, 0.063)], 9), x, TOP, z))


def card(f, x, z, yaw, back, rise=0.0):
    c = k.kit.box(0.063, 0.0035, 0.088, (0, 0, 0), 0)
    f.add('night', 'paint-white', k.pose(c, (x, TOP + 0.0025 + rise, z), 0, yaw, 0))
    if back:
        f.add('night', back, k.pose(k.kit.box(0.051, 0.002, 0.076, (0, 0, 0), 0), (x, TOP + 0.0045 + rise, z), 0, yaw, 0))


def build(f):
    b = k.kit.block
    f.node('shell')
    f.node('day')
    f.node('night')
    f.node('lantern-0', 'night', (0.10, TOP + 0.13, -0.30))
    # The top: four planks, not quite even, on two battens.
    for i, (z0, z1, over) in enumerate(((-0.46, -0.232, 0.0), (-0.228, 0.004, 0.012), (0.008, 0.236, -0.008), (0.240, 0.46, 0.006))):
        f.add('shell', 'paint-wood', k.kit.dice(b(-0.62 - over, 0.62 + over, TOP - 0.045, TOP - (0.0015 if i % 2 else 0), z0, z1, 0.006), 0.32))
    for x in (-0.38, 0.38):
        f.add('shell', 'paint-wood', b(x - 0.045, x + 0.045, TOP - 0.095, TOP - 0.043, -0.42, 0.42, 0.008))
        f.add('shell', 'paint-wood', b(x - 0.035, x + 0.035, 0.06, TOP - 0.090, -0.13, 0.13, 0.008))
        f.add('shell', 'paint-wood', b(x - 0.045, x + 0.045, -0.01, 0.075, -0.34, 0.34, 0.010))
    f.add('shell', 'paint-wood', b(-0.47, 0.47, 0.27, 0.35, -0.028, 0.028, 0.006))
    for x in (-1.0, 1.0):
        stool(f, x)
    # Day: the board, its counters, two dice, cups.
    s, n = 0.046, 8
    f.add('day', 'paint-wood', b(-0.205, 0.205, TOP - 0.004, TOP + 0.022, -0.205, 0.205, 0.006))
    f.add('day', 'paint-horn', b(-0.187, 0.187, TOP + 0.010, TOP + 0.0245, -0.187, 0.187, 0))
    for i in range(n):
        for j in range(n):
            if (i + j) % 2:
                x, z = (i - 3.5) * s, (j - 3.5) * s
                y = TOP + 0.0258
                bm = k.bmesh.new()
                bm.faces.new([bm.verts.new(p) for p in ((x - s / 2, y, z + s / 2), (x + s / 2, y, z + s / 2), (x + s / 2, y, z - s / 2), (x - s / 2, y, z - s / 2))])
                f.add('day', 'paint-dado', bm)
    for i, j, key in ((0, 1, 'dark'), (0, 4, 'dark'), (1, 2, 'dark'), (1, 6, 'dark'), (2, 3, 'dark'), (3, 5, 'dark'), (7, 2, 'white'), (7, 5, 'white'), (6, 1, 'white'), (6, 4, 'white'), (5, 6, 'white'), (4, 3, 'white')):
        f.add('day', 'paint-' + key, k.kit.move(k.kit.lathe([(0.0175, 0), (0.0175, 0.010), (0.011, 0.016), (0, 0.016)], 8), (i - 3.5) * s, TOP + 0.0255, (j - 3.5) * s), 50)
    for x, z, yaw in ((0.03, 0.300, 20), (0.095, 0.335, 52)):
        f.add('day', 'paint-horn', k.pose(k.kit.box(0.030, 0.030, 0.030, (0, 0, 0), 0.004), (x, TOP + 0.015, z), 0, yaw, 0))
        f.add('day', 'paint-dark', k.pose(k.kit.box(0.007, 0.002, 0.007, (0, 0.0148, 0), 0), (x, TOP + 0.015, z), 0, yaw, 0))
        f.add('day', 'paint-dark', k.pose(k.kit.box(0.006, 0.006, 0.002, (0.006, 0.006, 0.0148), 0), (x, TOP + 0.015, z), 0, yaw, 0))
        f.add('day', 'paint-dark', k.pose(k.kit.box(0.006, 0.006, 0.002, (-0.006, -0.006, 0.0148), 0), (x, TOP + 0.015, z), 0, yaw, 0))
    cup(f, 'day', -0.42, 0.30, 'paint-awningViolet')
    cup(f, 'day', 0.40, -0.29, 'paint-awningViolet')
    # Night: a hand laid down either side, the deck, the pile, cups.
    for side, back in ((-1, 'glow-violet'), (1, 'glow-cryo')):
        for i in range(4):
            card(f, side * (0.42 - 0.012 * abs(i - 1.5)), (i - 1.5) * 0.074, 90 + side * (i - 1.5) * 9, back if i != 1 else None, 0.0012 * i)
    for i, (x, z, yaw) in enumerate(((-0.10, 0.02, 8), (0.02, 0.04, -14), (0.13, 0.0, 22))):
        card(f, x, z, yaw, ('paint-awningRed', 'glow-lime', 'paint-gold')[i], 0.001 * i)
    f.add('night', 'paint-white', b(-0.145, -0.082, TOP - 0.002, TOP + 0.030, 0.20, 0.288, 0.002))
    f.add('night', 'glow-violet', b(-0.139, -0.088, TOP + 0.029, TOP + 0.0315, 0.206, 0.282, 0))
    cup(f, 'night', -0.46, 0.33, 'glow-magenta')
    cup(f, 'night', 0.45, -0.33, 'glow-lime')
    lamp(f, 'lantern-0', 0.10, TOP, -0.30)


def lamp(f, node, x, y, z):
    """A table lantern: four posts, a stepped roof with a ring, the light a block between them."""
    b = k.kit.block
    f.add(node, 'paint-iron', b(x - 0.070, x + 0.070, y - 0.002, y + 0.022, z - 0.070, z + 0.070, 0.006))
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.add(node, 'paint-iron', b(x + sx * 0.054 - 0.007, x + sx * 0.054 + 0.007, y + 0.018, y + 0.196, z + sz * 0.054 - 0.007, z + sz * 0.054 + 0.007, 0))
    f.add(node, 'glow-lantern', k.kit.move(k.kit.lathe([(0, 0.020), (0.036, 0.020), (0.046, 0.05), (0.046, 0.150), (0.030, 0.185), (0, 0.185)], 8), x, y, z))
    f.add(node, 'paint-iron', k.hull([(x + sx * r, y + h, z + sz * r) for sx in (-1, 1) for sz in (-1, 1) for r, h in ((0.078, 0.192), (0.078, 0.200), (0.024, 0.244))]))
    f.add(node, 'paint-iron', b(x - 0.012, x + 0.012, y + 0.240, y + 0.262, z - 0.012, z + 0.012, 0))


if __name__ == '__main__':
    k.run('tavern-table', build, 3200, {'quarter': ((1.6, 1.6, 2.2), (0, 0.5, 0), 40)}, reach=0.18, ground=True, near={'day': ['shell'], 'night': ['shell'], 'lantern-0': ['shell']})
