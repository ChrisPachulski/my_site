# The smithy on the piazza's east side (plan.js: smithy, 13 x 11, front toward +z): one broad forge arch, a barred
# window, tools hung in the dark. Rose stucco by day; after hours a jettied frame under a tall slate roof.
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import TRIM, Model                                 # noqa: E402
from _parts import IRON, TIMBER, WOOD, arch, ground_floor, knee, lantern, roman_storey, timber_storey, window  # noqa: E402

W, D, H = 13.0, 11.0, 4.0
m = Model('smithy')
ground_floor(m, W, D, H, [arch(-2.5, 5.0, 3.55, rise=1.5, n=11, depth=1.3), window(4.4, 1.3, 1.25, y=1.6)])
with m.at(0, 0, D / 2):
    # In the arch: a bench along the back with a vice, tools on a rail, a quench barrel.
    m.box(WOOD, -4.6, -0.6, 0.78, 0.9, -1.25, -0.72, skip='kr', step=2)
    for x in (-4.5, -2.6, -0.75):
        m.box(WOOD, x, x + 0.14, 0.02, 0.78, -0.88, -0.74, skip='ktb')
    m.box(WOOD, -4.9, -0.1, 2.3, 2.4, -1.28, -1.2, skip='klr')
    for i, (x, long) in enumerate(((-4.3, 0.7), (-3.85, 0.5), (-3.4, 0.82), (-2.9, 0.6), (-2.4, 0.75), (-1.9, 0.5), (-1.4, 0.66))):
        m.box(IRON if i % 2 else WOOD, x - 0.025, x + 0.025, 2.3 - long, 2.34, -1.19, -1.15, skip='kt')
        m.box(IRON, x - (0.13 if i % 2 == 0 else 0.05), x + (0.13 if i % 2 == 0 else 0.05), 2.3 - long - 0.1, 2.3 - long + 0.04, -1.21, -1.12, skip='k')
    m.box(IRON, -3.6, -3.36, 0.9, 1.14, -1.0, -0.76, skip='bk')
    m.lathe(WOOD, [(0.3, 0.02), (0.36, 0.4), (0.3, 0.82), (0.25, 0.82), (0.25, 0.72)], 9, -0.42, -0.5)
    m.lathe(IRON, [(0.365, 0.52), (0.375, 0.53), (0.36, 0.6)], 9, -0.42, -0.5)
    for i in range(4):                                      # the window's bars
        x = 4.4 - 0.65 + 1.3 * (i + 1) / 5
        m.box(IRON, x - 0.02, x + 0.02, 1.6, 2.85, -0.1, -0.06, skip='ktb')
    m.box(IRON, 3.75, 5.05, 2.2, 2.25, -0.11, -0.05, skip='klr')
    # Horseshoes on a board and a stack of bar stock against the wall.
    m.box(WOOD, 1.0, 2.9, 1.72, 1.98, 0, 0.05, skip='k')
    for x in (1.3, 1.95, 2.6):
        m.box(IRON, x - 0.11, x - 0.06, 1.66, 1.92, 0.05, 0.08, skip='k')
        m.box(IRON, x + 0.06, x + 0.11, 1.66, 1.92, 0.05, 0.08, skip='k')
        m.box(IRON, x - 0.11, x + 0.11, 1.88, 1.94, 0.05, 0.085, skip='k')
with m.into('day'):
    roman_storey(m, -W / 2, W / 2, D, H, stucco='paint-stuccoRose', rise=1.75, windows=4)
with m.into('night'):
    with m.at(0, 0, D / 2):
        m.face('glow-window', [(3.75, 1.6, -0.3), (5.05, 1.6, -0.3), (5.05, 2.85, -0.3), (3.75, 2.85, -0.3)], (0, 0, 1))
    timber_storey(m, -W / 2, W / 2, D, H, jetty=0.85, height=3.0, rise=4.9, plaster='paint-plasterCool', roof='paint-slateCool', bays=6, dark=(4,), dormers=(2.9,), stack=(-4.1, 0.6))
    for x in (-6.2, 0.75, 6.2):
        knee(m, x, H - 0.02, D / 2, D / 2 + 0.8)
    lantern(m, 1.35, 2.95, D / 2 + 0.95, arm=0.95)
    lantern(m, 5.75, 2.95, D / 2 + 0.95, arm=0.95)
m.finish({'eye': ((-5, 1.6, 15), (0, 2.8, 5), 52), 'far': ((-3, 1.6, 26), (0, 4.6, 0), 42), 'side': ((14, 1.6, 14), (3, 3.8, 0), 50)}, reach=1.7)
