# The shrine (plan.js: shrine, 11 x 16, front toward +z): a podium with a flight of steps set into its front, four
# columns, a pediment and a plain chamber with its door open. Tiles by day; slate, a lit seal and lanterns after hours.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import TRIM, VOID, WALL, Model, spans              # noqa: E402
from _parts import column, lantern                          # noqa: E402

m = Model('shrine')
P = 1.3                                                     # the podium's floor
S = 2.9                                                     # half the flight
# The podium, stepped at foot and head, and the flight between its two cheeks.
m.around(TRIM, -5.4, 5.4, -8, 8, [(0.16, -0.12), (0.16, 0.2), (0.0, 0.3)], sides='rl', step=6)
m.around(WALL, -5.4, 5.4, -8, 8, [(0.0, 0.3), (0.0, P - 0.26)], sides='rl', step=3)
m.around(TRIM, -5.4, 5.4, -8, 8, [(0.0, P - 0.26), (0.1, P - 0.2), (0.1, P)], sides='rl', step=6)
for sx in (-1, 1):
    a, b = sorted((sx * S, sx * 5.4))
    m.box(TRIM, a - (0.17 if sx < 0 else 0), b + (0.17 if sx > 0 else 0), -0.12, 0.3, 7.9, 8.16, skip='kb', ch=0.08)
    m.box(WALL, a, b, 0.3, P - 0.26, 7.6, 8.0, skip='ktblr')
    m.box(TRIM, a - (0.11 if sx < 0 else 0), b + (0.11 if sx > 0 else 0), P - 0.24, P, 5.4, 8.1, skip='kb', ch=0.02)
    m.box(TRIM, *sorted((sx * (S + 0.5), sx * (S + 1.7))), P, P + 0.5, 6.95, 7.95, skip='b', ch=0.04)     # a plinth on each cheek
    m.box(TRIM, *sorted((sx * (S + 0.4), sx * (S + 1.8))), P + 0.5, P + 0.62, 6.85, 8.05, ch=0.03)
    m.grid(WALL, (sx * S, 0, 0), (0, 0, 1), (0, 1, 0), [5.6, 8.1], [0, P], (-sx, 0, 0))
for i in range(5):
    y, z = P * (i + 1) / 6, 8.55 - 0.42 * i
    m.box('stone-floor', -S - (0.0 if i else 0.25), S + (0.0 if i else 0.25), y - P / 6 - (0.12 if i == 0 else 0), y, z - 0.44, z, skip='bk' + ('lr' if i else ''), ch=0.025, step=3)
m.grid('stone-floor', (0, P, 0), (1, 0, 0), (0, 0, 1), spans(-5.5, 5.5, 2.2), [-8, 3.2, 5.4], (0, 1, 0))
m.grid('stone-floor', (0, P, 0), (1, 0, 0), (0, 0, 1), [-S, 0, S], [5.4, 6.45], (0, 1, 0))
m.face(TRIM, [(-S, P * 5 / 6, 6.45), (S, P * 5 / 6, 6.45), (S, P, 6.45), (-S, P, 6.45)], (0, 0, 1))
# The chamber.
with m.at(0, P, 3.2):
    rows = [(0, 0.1, TRIM), (0.4, 0.1, TRIM), (0.46, 0.0, WALL), (2.4, 0.0, WALL), (4.5, 0.0, WALL), (5.52, 0.0, WALL)]
    m.wall(-4.2, 4.2, rows, [dict(x=0, w=2.2, y0=0.02, y1=3.7, depth=0.7, jamb=WALL, floor='stone-floor')], step=2)
    for sx in (-1, 1):
        m.box(TRIM, *sorted((sx * 1.1, sx * 1.36)), 0, 3.7, 0, 0.14, skip='kbt')
        m.box(WALL, *sorted((sx * 3.6, sx * 4.28)), 0.46, 4.9, 0, 0.12, skip='kbt')
        m.box(TRIM, *sorted((sx * 3.52, sx * 4.36)), 4.9, 5.2, 0, 0.2, skip='k')
        m.face('paint-bronze', [(sx * 1.1, 0.05, -0.45), (sx * 0.42, 0.05, -0.66), (sx * 0.42, 3.68, -0.66), (sx * 1.1, 3.68, -0.45)], (0, 0, 1))
    m.box(TRIM, -1.5, 1.5, 3.7, 3.98, 0, 0.16, skip='k')
    m.box(TRIM, -1.62, 1.62, 3.98, 4.12, 0, 0.3, skip='k')
for yaw, x in ((90, 4.2), (-90, -4.2)):
    with m.at(x, P, 0, yaw):
        lo, hi = (-3.2, 8.0) if yaw == 90 else (-8.0, 3.2)
        m.wall(lo, hi, rows, step=3.8)
for x in (-4.6, -1.55, 1.55, 4.6):
    column(m, x, 6.0, 5.2, 0.36, y=P)
# The beam, its sunk frieze, the cornice, the pediment.
E, Z0, Z1, T = 5.1, -8.0, 6.5, P + 5.2
m.box(TRIM, -E, E, T, T + 0.3, 5.5, Z1, skip='tk', step=2.6)
m.grid(TRIM, (0, T + 0.3, 0), (1, 0, 0), (0, 0, 1), [-E, -1.5, 1.5, E], [3.2, 5.5], (0, -1, 0))
m.face(TRIM, [(-E, T, 5.5), (E, T, 5.5), (E, T + 0.3, 5.5), (-E, T + 0.3, 5.5)], (0, 0, -1))
for sx in (-1, 1):
    m.box(TRIM, *sorted((sx * (E - 0.95), sx * E)), T, T + 0.3, Z0, 5.5, skip='tkf', step=5)
m.around(TRIM, -E, E, Z0, Z1, [(0.0, T + 0.3), (0.05, T + 0.3), (0.05, T + 0.66), (0.3, T + 0.72), (0.3, T + 0.84), (0.42, T + 0.9), (0.42, T + 1.0), (0, T + 1.02)], sides='frl', step=5)
OUT, Y, RISE = E + 0.42, T + 1.0, 2.3
ZF = Z1 + 0.42
m.face('stone-inset', [(-OUT + 1.2, Y + 0.06, Z1 - 0.1), (OUT - 1.2, Y + 0.06, Z1 - 0.1), (0, Y + RISE - 0.34, Z1 - 0.1)], (0, 0, 1))
pitch = RISE / OUT
for sx in (-1, 1):
    for d0, d1, z, back in ((-0.02, 0.2, ZF, Z1 + 0.18), (0.2, 0.42, Z1 + 0.18, Z1 - 0.1)):
        at = lambda d: sx * max(0.0, min(OUT, (RISE - d) / pitch))
        m.face(TRIM, [(at(d0), Y, z), (0, Y + RISE - d0, z), (0, Y + RISE - d1, z), (at(d1), Y, z)], (0, 0, 1))
        m.face(TRIM, [(at(d1), Y, z), (0, Y + RISE - d1, z), (0, Y + RISE - d1, back), (at(d1), Y, back)], (-sx * pitch, -1, 0))
m.grid(TRIM, (0, Y + 0.01, 0), (1, 0, 0), (0, 0, 1), [-OUT, 0, OUT], [Z1 - 0.1, ZF], (0, 1, 0))
ring = lambda r, z: [(r * math.sin(math.tau * i / 14), Y + 0.92 + r * math.cos(math.tau * i / 14), z) for i in range(15)]
for (r0, z0), (r1, z1) in (((0.42, Z1 - 0.1), (0.42, Z1)), ((0.42, Z1), (0.56, Z1)), ((0.56, Z1), (0.56, Z1 - 0.1))):
    for a, b, c, d in zip(ring(r0, z0), ring(r0, z0)[1:], ring(r1, z1)[1:], ring(r1, z1)):
        u, v = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - Y - 0.92
        m.face(TRIM, [a, b, c, d], (0, 0, 1) if r0 != r1 else ((u, v, 0) if r0 > 0.5 else (-u, -v, 0)))
for register, mat, n in (('day', 'paint-tile', 5), ('night', 'paint-slate', 6)):
    with m.into(register):
        for sx in (-1, 1):
            at = lambda i: (sx * (OUT + 0.12) * (1 - i / n), Y + 0.04 + (RISE + 0.02) * i / n)
            for i in range(n):
                (xa, ya), (xb, yb) = at(i), at(i + 1)
                for a, b in zip(spans(Z0, ZF + 0.05, 5), spans(Z0, ZF + 0.05, 5)[1:]):
                    tone = m.jitter(0.18)
                    m.face(mat, [(xa, ya + 0.07, a), (xa, ya + 0.07, b), (xb, yb + 0.02, b), (xb, yb + 0.02, a)], (sx * 0.4, 1, 0), tone)
                    m.face(mat, [(xa, ya, a), (xa, ya, b), (xa, ya + 0.07, b), (xa, ya + 0.07, a)], (sx, 0, 0), tone * 0.85)
            m.face('paint-tileDark', [(sx * (OUT + 0.12), Y - 0.02, ZF + 0.05), (sx * (OUT + 0.12), Y + 0.12, ZF + 0.05), (0, Y + RISE + 0.16, ZF + 0.05), (0, Y + RISE + 0.0, ZF + 0.05)], (0, 0, 1))
            m.face('paint-tileDark', [(sx * (OUT + 0.12), Y - 0.0, ZF + 0.05), (0, Y + RISE + 0.0, ZF + 0.05), (0, Y + RISE + 0.0, ZF - 0.05), (sx * (OUT + 0.12), Y - 0.0, ZF - 0.05)], (0, -1, 0))
            m.grid('paint-tileDark', (0, Y + 0.04, 0), (1, 0, 0), (0, 0, 1), sorted((sx * (OUT - 0.2), sx * (OUT + 0.16))), [Z0, ZF + 0.05], (0, -1, 0), 0.8)
            if register == 'day':
                for z in spans(Z0 + 0.2, ZF - 0.12, 0.75):
                    a, b = (sx * (OUT + 0.16), Y + 0.08), (0.0, Y + 0.08 + RISE)
                    for dz in (-1, 1):
                        m.face(mat, [(*a, z + dz * 0.08), (a[0], a[1] + 0.13, z), (b[0], b[1] + 0.13, z), (*b, z + dz * 0.08)], (0, 0.6, dz), 0.96)
                    m.face(mat, [(*a, z - 0.08), (*a, z + 0.08), (a[0], a[1] + 0.13, z)], (sx, 0, 0), 0.8)
        m.prism('paint-tileDark', [(-0.2, Y + RISE), (0.2, Y + RISE), (0.13, Y + RISE + 0.26), (-0.13, Y + RISE + 0.26)], 'xy', Z0, ZF + 0.08, caps='b', skip=(0,))
with m.into('day'):
    for sx in (-1, 1):                                      # a bronze bowl on each plinth
        m.lathe('paint-bronze', [(0.26, P + 0.62), (0.1, P + 0.72), (0.1, P + 0.82), (0.46, P + 1.06), (0.46, P + 1.12), (0.36, P + 1.12), (0.0, P + 1.0)], 8, sx * (S + 1.1), 7.45)
with m.into('night'):
    m.face('glow-lime', [(x, y, Z1 - 0.06) for x, y, _ in ring(0.42, 0)[:-1]], (0, 0, 1))
    for sx in (-1, 1):
        m.lathe('paint-iron', [(0.26, P + 0.62), (0.1, P + 0.72), (0.1, P + 0.82), (0.46, P + 1.06), (0.46, P + 1.12), (0.36, P + 1.12)], 8, sx * (S + 1.1), 7.45)
        with m.light('ember'):
            m.lathe('glow-ember', [(0.38, P + 1.08), (0.3, P + 1.26), (0.16, P + 1.4), (0.0, P + 1.72)], 7, sx * (S + 1.1), 7.45)
m.finish({'eye': ((-7, 1.6, 21), (0, 3.6, 4), 50), 'side': ((-15, 1.6, 12), (0, 3.6, 0), 52)}, reach=1.7)
