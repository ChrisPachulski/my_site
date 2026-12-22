# The counting-house (plan.js: counting-house, 12 x 11, front toward +z): the one front with dressed corners, a
# studded double door standing open and barred windows. Three storeys of pale stucco by day; after hours two
# jettied storeys, each further out than the one below.
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import TRIM, Model                                 # noqa: E402
from _parts import IRON, arch, ground_floor, knee, lantern, leaf, roman_storey, timber_storey, window  # noqa: E402

W, D, H = 12.0, 11.0, 4.0
m = Model('counting-house')
ground_floor(m, W, D, H, [window(-4, 1.15, 1.3, y=1.6), arch(0, 3.0, 3.3, rise=1.3, n=9), window(4, 1.15, 1.3, y=1.6)], quoins=True)
with m.at(0, 0, D / 2):
    for hinge in (-1, 1):                                   # the great door: two leaves, banded, thrown back
        leaf(m, hinge * 1.46, 0.04, 2.0, 1.38, -0.5, turn=(-38, 22)[hinge > 0], hinge=hinge, mat='paint-bronze', thick=0.09, battens=4)
    m.box(TRIM, -1.5, 1.5, 2.0, 2.16, -0.62, -0.42, skip='klr')
    for i in range(7):                                      # the fan over it, barred
        x = -1.2 + 0.4 * i
        m.box('paint-bronze', x - 0.025, x + 0.025, 2.16, 2.0 + 1.3 * (1 - (x / 1.5) ** 2) ** 0.5, -0.55, -0.5, skip='ktb')
    for s in (-4, 4):
        for i in range(4):
            x = s - 0.575 + 1.15 * (i + 1) / 5
            m.box(IRON, x - 0.02, x + 0.02, 1.6, 2.9, -0.1, -0.06, skip='ktb')
        for y in (2.0, 2.45):
            m.box(IRON, s - 0.575, s + 0.575, y, y + 0.05, -0.11, -0.05, skip='klr')
    m.box(TRIM, -2.3, 2.3, -0.1, 0.02, 0.0, 0.42, skip='bk', ch=0.02)   # a step before the door
with m.into('day'):
    roman_storey(m, -W / 2, W / 2, D, H, floors=2, stucco='paint-stuccoPale', rise=1.7, windows=4)
with m.into('night'):
    with m.at(0, 0, D / 2):
        for s in (-4, 4):
            m.face('glow-window', [(s - 0.575, 1.6, -0.3), (s + 0.575, 1.6, -0.3), (s + 0.575, 2.9, -0.3), (s - 0.575, 2.9, -0.3)], (0, 0, 1))
    timber_storey(m, -W / 2, W / 2, D, H, jetty=0.7, height=2.7, rise=4.7, plaster='paint-plaster', roof='paint-slate', bays=5, dark=(3,), gable=(-0.1, 5.4), stack=(4.0, -0.7))
    for x in (-5.7, -2.2, 2.2, 5.7):
        knee(m, x, H - 0.02, D / 2, D / 2 + 0.65)
    for x in (-2.75, 2.75):
        lantern(m, x, 2.95, D / 2 + 0.95, arm=0.95)
m.finish({'eye': ((-6, 1.6, 15), (0, 2.8, 5), 52), 'far': ((-3, 1.6, 26), (0, 4.6, 0), 42)}, reach=1.7)
