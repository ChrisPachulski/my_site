# The library (plan.js: library, 20 x 12, front toward +z): a six-column colonnade on a step before a tall door, a
# pale storey over it by day under a lean-to of tiles; after hours a framed storey, dormers and a round tower
# with a hat. It closes the view south, so its front does the work and its back is plain.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import TRIM, WALL, Model, spans                    # noqa: E402
from _parts import TIMBER, WOOD, arch, column, ground_floor, lantern, leaf, lit_window, roman_storey, timber_storey, window  # noqa: E402

W, D, H = 20.0, 12.0, 5.0
F = D / 2
m = Model('library')
ground_floor(m, W, D, H, [window(-6.4, 1.3, 1.7, y=1.6), window(-3.4, 1.3, 1.7, y=1.6), arch(0, 2.6, 3.7, n=9), window(3.4, 1.3, 1.7, y=1.6), window(6.4, 1.3, 1.7, y=1.6)])
# The colonnade: two steps, six columns, a beam with a stepped face, a boarded ceiling behind it.
m.box('stone-floor', -10.3, 10.3, -0.12, 0.32, F, F + 1.72, skip='bk', ch=0.03, step=2.2)
m.box(TRIM, -10.6, 10.6, -0.12, 0.16, F, F + 1.98, skip='bk', ch=0.03, step=4)
XS = [-8.8 + 3.52 * i for i in range(6)]
for x in XS:
    column(m, x, F + 1.2, 4.1, 0.29, y=0.32)
B0, B1 = 4.42, 5.02
m.box(TRIM, -10.1, 10.1, B0, B0 + 0.28, F + 0.86, F + 1.54, skip='t', step=3.4)
m.box(TRIM, -10.16, 10.16, B0 + 0.28, B1, F, F + 1.6, skip='k', step=3.4)
m.around(TRIM, -10.16, 10.16, F, F + 1.6, [(0, B1 - 0.12), (0.12, B1 - 0.04), (0.12, B1 + 0.08), (0.2, B1 + 0.12), (0.2, B1 + 0.22), (0, B1 + 0.24)], sides='frl', step=7)
for x in XS[1:-1]:
    m.box(TRIM, x - 0.2, x + 0.2, B0 + 0.06, B0 + 0.28, F, F + 0.86, skip='tkf')
with m.at(0, 0, F):
    for hinge in (-1, 1):
        leaf(m, hinge * 1.28, 0.04, 2.34, 1.18, -0.42, turn=(58, 22)[hinge > 0], hinge=hinge, battens=3)
    m.box(WOOD, -1.3, 1.3, 2.34, 2.46, -0.5, -0.32, skip='klr')
    for s in (-6.4, -3.4, 3.4, 6.4):                        # shelves of rolls behind the glass
        for y in (2.1, 2.66):
            m.box(WOOD, s - 0.65, s + 0.65, y, y + 0.05, -0.31, -0.18, skip='klrb')
with m.into('day'):
    roman_storey(m, -W / 2, W / 2, D, H, height=3.1, stucco='paint-stuccoPale', rise=2.1, windows=6, ribs=0.75)
    path = [(F + 1.95, B1 + 0.24), (F + 1.3, B1 + 0.5), (F + 0.65, B1 + 0.76), (F - 0.12, B1 + 1.07)]
    m.slope('paint-tile', -10.35, 10.35, path, ribs=0.75, step=4)
    for sx in (-1, 1):
        m.face(TRIM, [(sx * 10.3, B1 + 0.2, F - 0.1), (sx * 10.3, B1 + 0.2, F + 1.9), (sx * 10.3, B1 + 1.05, F - 0.1)], (sx, 0, 0))
with m.into('night'):
    timber_storey(m, -W / 2, W / 2, D, H, jetty=0.7, height=3.0, rise=5.2, plaster='paint-plasterCool', roof='paint-slate', bays=9, dark=(3,), dormers=(-5.6, 0.0, 5.0), stack=(-7.6, -0.8), joists=False)
    m.box(TRIM, -10.1, 10.1, B1 + 0.2, B1 + 0.26, F, F + 1.6, skip='bk')
    lantern(m, -1.76, 2.9, F + 0.95, arm=0.95)
    lantern(m, 1.76, 2.9, F + 0.95, arm=0.95)
    with m.at(0, 0, F):
        for s in (-6.4, 3.4, 6.4):
            m.face('glow-window', [(s - 0.65, 1.6, -0.315), (s + 0.65, 1.6, -0.315), (s + 0.65, 3.3, -0.315), (s - 0.65, 3.3, -0.315)], (0, 0, 1))
    # The tower at the west corner: corbelled out of the wall, a ring of timbers, a hat that kicks out.
    cx, cz, r, n = 11.0, 3.6, 2.2, 10
    m.lathe('paint-chimney', [(0.3, 1.5), (1.0, 2.3), (1.0, 2.5), (1.6, 3.1), (1.6, 3.3), (r, 3.9), (r + 0.1, 3.95), (r + 0.1, 4.25), (r, 4.3)], n, cx, cz)
    m.lathe('paint-plasterCool', [(r, 4.3), (r, 8.0), (r, 12.3)], n, cx, cz)
    for y in (7.9, 11.9):
        m.lathe(TIMBER, [(r, y), (r + 0.08, y), (r + 0.08, y + 0.3), (r, y + 0.3)], n, cx, cz)
    for i in range(n):
        a = math.tau * i / n
        with m.at(cx + r * math.sin(a), 0, cz + r * math.cos(a), math.degrees(a)):
            m.box(TIMBER, -0.1, 0.1, 4.3, 12.2, -0.05, 0.07, skip='ktb')
        if i in (0, 1, 8, 9):
            b = math.tau * (i + 0.5) / n
            q = r * math.cos(math.pi / n)
            with m.at(cx + q * math.sin(b), 0, cz + q * math.cos(b), math.degrees(b)):
                lit_window(m, 0, 9.3, 0.74, 1.7, True)
                if i in (0, 9):
                    lit_window(m, 0, 5.6, 0.62, 1.2, i == 0)
    m.lathe('paint-slate', [(r + 0.1, 12.1), (3.05, 11.85), (3.05, 12.0), (2.3, 12.85), (2.25, 12.95), (1.72, 14.3), (1.66, 14.4), (1.1, 16.1), (1.04, 16.2), (0.12, 19.0)], n, cx, cz, spread=0.16)
    m.lathe('glow-cryo', [(0.1, 18.95), (0.3, 19.25), (0.26, 19.5), (0.0, 19.8)], 6, cx, cz)
m.finish({'eye': ((-9, 1.6, 20), (1, 3.4, 5), 52), 'far': ((8, 1.6, 34), (0, 5, 0), 42)}, reach=1.8)
