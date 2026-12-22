# The banker's table, across the counting house's door: a heavy top on two panelled ends, his stool
# behind it at local z -1. By day an abacus, stacked coin and a tablet; after hours a hoard that has
# outgrown the table, with a cup and a crown pushed into it.
import math
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

TOP, W, D, SEAT = 0.76, 1.90, 0.90, 0.40
COIN = 0.026


def coins(f, node, x, z, count, y=TOP, r=COIN, n=7):
    """A stack: one prism a run of coins, stepped so the edges show."""
    for i in range(count):
        dx, dz = 0.0025 * math.sin(i * 2.1), 0.0025 * math.cos(i * 1.3)
        f.add(node, 'paint-gold', k.kit.move(k.kit.lathe([(r, 0), (r, 0.0092), (0, 0.0092)], n), x + dx, y + i * 0.0105, z + dz), 60)


def build(f):
    b, dice = k.kit.block, k.kit.dice
    f.node('shell')
    f.node('day')
    f.node('night')
    f.add('shell', 'paint-wood', dice(b(-W / 2, W / 2, TOP - 0.055, TOP, -D / 2, D / 2, 0.010), 0.48))
    f.add('shell', 'paint-bronze', b(-W / 2 - 0.006, W / 2 + 0.006, TOP - 0.040, TOP - 0.018, -D / 2 - 0.006, D / 2 + 0.006, 0.004))
    f.add('shell', 'paint-wood', dice(b(-W / 2 + 0.07, W / 2 - 0.07, TOP - 0.125, TOP - 0.050, -D / 2 + 0.07, D / 2 - 0.07, 0.006), 0.6))
    for s in (-1, 1):
        x = s * 0.78
        f.add('shell', 'paint-wood', dice(b(x - 0.045, x + 0.045, 0.06, TOP - 0.10, -0.33, 0.33, 0.010), 0.3))
        f.add('shell', 'paint-wood', b(x - 0.065, x + 0.065, -0.01, 0.080, -0.39, 0.39, 0.012))
        f.add('shell', 'paint-dark', b(min(x, x + s * 0.049), max(x, x + s * 0.049), 0.16, 0.54, -0.23, 0.23, 0))
    f.add('shell', 'paint-wood', b(-0.86, 0.86, 0.20, 0.29, -0.035, 0.035, 0.008))
    # His stool.
    f.add('shell', 'paint-wood', k.kit.block(-0.215, 0.215, SEAT - 0.05, SEAT, -1.165, -0.835, 0.012))
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.add('shell', 'paint-wood', k.tube([(sx * 0.165, SEAT - 0.04, -1.0 + sz * 0.115), (sx * 0.190, -0.005, -1.0 + sz * 0.135)], [0.026, 0.020], 6))
    day(f)
    night(f)


def counter():
    """One bead of the abacus."""
    return k.hull([(0.020 * math.cos(a), 0.016 * math.sin(a), 0) for a in (0, 1.05, 2.09, 3.14, 4.19, 5.24)] + [(0.007 * math.cos(a), 0.007 * math.sin(a), s * 0.0135) for a in (0, 2.09, 4.19) for s in (-1, 1)])


def day(f):
    b = k.kit.block
    # The abacus: a frame that leans back on the table toward the banker's hands, seven wires, beads.
    x0, z0 = -0.18, -0.10
    f.add('day', 'paint-wood', b(x0 - 0.26, x0 + 0.26, TOP - 0.002, TOP + 0.030, z0 - 0.175, z0 - 0.150, 0.004))
    f.add('day', 'paint-wood', b(x0 - 0.26, x0 + 0.26, TOP - 0.002, TOP + 0.030, z0 + 0.150, z0 + 0.175, 0.004))
    f.add('day', 'paint-wood', b(x0 - 0.26, x0 + 0.26, TOP - 0.002, TOP + 0.026, z0 + 0.052, z0 + 0.066, 0))
    for s in (-1, 1):
        f.add('day', 'paint-wood', b(x0 + s * 0.2475 - 0.0125, x0 + s * 0.2475 + 0.0125, TOP - 0.002, TOP + 0.030, z0 - 0.152, z0 + 0.152, 0))
    f.add('day', 'paint-dark', b(x0 - 0.24, x0 + 0.24, TOP - 0.001, TOP + 0.004, z0 - 0.16, z0 + 0.16, 0))
    for i in range(7):
        x = x0 - 0.195 + 0.065 * i
        f.add('day', 'paint-bronze', b(x - 0.003, x + 0.003, TOP + 0.015, TOP + 0.021, z0 - 0.152, z0 + 0.152, 0))
        down = (3, 1, 4, 2, 0, 3, 1)[i]
        for j in range(4):
            z = z0 - 0.134 + 0.030 * j + (0.052 if j >= down else 0)
            f.add('day', 'paint-awningRed', k.kit.move(counter(), x, TOP + 0.019, z), 75)
        f.add('day', 'paint-horn', k.kit.move(counter(), x, TOP + 0.019, z0 + (0.084 if i % 3 else 0.132)), 75)
    # Stacks in a row toward the client, a few loose, a wax tablet and stylus.
    for i, n in enumerate((6, 5, 7, 4, 3)):
        coins(f, 'day', 0.24 + 0.075 * i, 0.16 + 0.012 * (i % 2), n)
    for x, z in ((0.28, 0.285), (0.36, 0.300), (0.33, 0.245), (0.60, 0.05)):
        coins(f, 'day', x, z, 1)
    f.add('day', 'paint-wood', k.pose(k.kit.box(0.17, 0.014, 0.23, (0, 0, 0), 0.003), (0.36, TOP + 0.007, -0.15), 0, 12, 0))
    f.add('day', 'paint-dark', k.pose(k.kit.box(0.140, 0.003, 0.200, (0, 0, 0), 0), (0.36, TOP + 0.0145, -0.15), 0, 12, 0))
    for i in range(5):
        f.add('day', 'paint-horn', k.pose(k.kit.box((0.105, 0.09, 0.11, 0.07, 0.10)[i], 0.0015, 0.005, (0, 0, -0.07 + 0.033 * i), 0), (0.36, TOP + 0.0163, -0.15), 0, 12, 0))
    f.add('day', 'paint-bronze', k.tube([(0.50, TOP + 0.006, -0.22), (0.53, TOP + 0.006, -0.07)], [0.005, 0.002], 5))


def night(f):
    # The hoard: a faceted heap that spills over the front edge, loose coin on its slopes.
    def heap(rows, at):
        rings = []
        for y, rx, rz in rows:
            rings.append([k.Vector((at[0] + rx * math.cos(k.kit.TAU * i / 14) * (1 + 0.10 * math.sin(i * 2.7 + y * 30)), TOP + y, at[1] + rz * math.sin(k.kit.TAU * i / 14) * (1 + 0.10 * math.cos(i * 1.9 + y * 22)))) for i in range(14)])
        return k.loft(rings, caps=(False, True))
    main = [(-0.004, 0.560, 0.335), (0.030, 0.500, 0.300), (0.095, 0.370, 0.225), (0.170, 0.235, 0.140), (0.225, 0.110, 0.065), (0.245, 0.030, 0.020)]
    f.add('night', 'paint-gold', heap(main, (0.12, 0.05)))
    f.add('night', 'paint-gold', heap([(-0.004, 0.22, 0.20), (0.03, 0.18, 0.16), (0.085, 0.09, 0.08), (0.105, 0.02, 0.02)], (-0.52, 0.10)))

    def lie(x, z, tilt, yaw, y, key='paint-gold'):
        f.add('night', key, k.pose(k.kit.lathe([(0.030, -0.006), (0.030, 0.005), (0, 0.005)], 7), (x, TOP + y, z), tilt, yaw, 0), 60)

    def slope(x, z):
        """The main heap's height under a point."""
        d = math.hypot((x - 0.12) / 0.560, (z - 0.05) / 0.335)
        for (y0, r0, _), (y1, r1, _) in zip(main, main[1:]):
            if r1 / 0.560 <= d <= r0 / 0.560:
                return y0 + (y1 - y0) * (r0 / 0.560 - d) / (r0 / 0.560 - r1 / 0.560)
        return 0.0 if d > 1 else 0.24
    for i in range(28):
        a, r = i * 2.39996, 0.16 + 0.84 * ((i + 0.5) / 28) ** 0.7
        x, z = 0.12 + 0.555 * r * math.cos(a), 0.05 + 0.33 * r * math.sin(a)
        lie(x, z, 26 + 10 * math.sin(i * 1.7), 90 - math.degrees(math.atan2(z - 0.05, (x - 0.12) * 0.6)), slope(x, z) + 0.008, 'paint-bronze' if i % 3 == 1 else 'paint-gold')
    for x, z, y in ((-0.30, 0.34, 0.005), (0.70, 0.30, 0.005), (0.78, 0.10, 0.005), (-0.70, -0.12, 0.005), (-0.36, -0.20, 0.005), (0.62, 0.38, 0.005)):
        lie(x, z, 0, x * 90, y)
    # A few that ran off the front.
    for x, z in ((0.05, 0.62), (0.28, 0.72), (-0.16, 0.58)):
        lie(x, z, 0, 40, 0.005 - TOP)
    # The cup, the crown, three stones.
    f.add('night', 'paint-gold', k.pose(k.kit.lathe([(0, 0), (0.045, 0.004), (0.012, 0.024), (0.012, 0.070), (0.040, 0.092), (0.058, 0.165), (0.050, 0.165), (0.034, 0.105), (0, 0.098)], 9), (-0.20, TOP + 0.070, 0.10), 12, 20, 24))
    points = [k.Vector((0.075 * math.cos(k.kit.TAU * i / 12), 0.030 + (0.050 if i % 2 else 0.0), 0.075 * math.sin(k.kit.TAU * i / 12))) for i in range(12)]
    base = [k.Vector((p.x * 0.94, 0, p.z * 0.94)) for p in points]
    thin = [k.Vector((p.x * 0.88, p.y - 0.004, p.z * 0.88)) for p in points]
    f.add('night', 'paint-gold', k.pose(k.loft([base, points, thin, [k.Vector((p.x * 0.86, 0.002, p.z * 0.86)) for p in points]]), (0.15, TOP + 0.222, 0.05), 14, 0, -12))
    for x, z, y, key in ((0.40, 0.185, 0.085, 'glow-magenta'), (-0.08, 0.215, 0.080, 'glow-cryo'), (0.16, 0.275, 0.060, 'glow-lime')):
        f.add('night', key, k.kit.move(k.kit.lathe([(0, -0.020), (0.036, 0.004), (0.023, 0.024), (0, 0.024)], 6), x, TOP + y, z))


if __name__ == '__main__':
    k.run('counting-table', build, 4000, {'quarter': ((1.6, 1.7, 2.4), (0, 0.6, 0), 40)}, reach=0.18, ground=True, near={'day': ['shell'], 'night': ['shell']})
