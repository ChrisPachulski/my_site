# The long row on the piazza's west side (plan.js: row-west, 36 x 11, front toward +z): three houses under one
# line of six shop arches. By day stucco over stone, striped awnings and tiles; after hours jettied timber frames,
# a cross gable, dormers and a lantern beside each arch. The tavern table stands before the third arch from its left.
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import TRIM, VOID, Model, spans                    # noqa: E402
from _parts import IRON, WOOD, arch, awning, ground_floor, knee, lantern, leaf, roman_storey, timber_storey  # noqa: E402

W, D, H = 36.0, 11.0, 4.0
ARCHES = (-15, -9, -3, 3, 9, 15)
m = Model('row-west')
ground_floor(m, W, D, H, [arch(x, 3.2, 3.35, rise=1.45, n=8) for x in ARCHES])

# What stands in the arches: a counter with its shutters stacked, plank doors left ajar, a tavern's half door.
with m.at(0, 0, D / 2):
    for i, x in enumerate(ARCHES):
        kind = ('counter', 'doors', 'tavern', 'counter', 'doors', 'counter')[i]
        if kind == 'counter':
            m.box(TRIM, x - 1.6, x + 0.55, 0.02, 0.92, -0.75, -0.2, skip='bkl', step=1.2)
            m.box(WOOD, x - 1.6, x + 0.62, 0.92, 1.0, -0.8, -0.12, skip='kl')
            m.box(WOOD, x - 1.6, x + 1.6, 1.9, 1.97, -0.86, -0.6, skip='klr')      # a shelf with jars against the dark
            for u in (-1.1, -0.35, 0.8)[i % 2:]:
                m.lathe('paint-clay', [(0.08, 1.97), (0.14, 2.14), (0.07, 2.33)], 6, x + u, -0.73)
                m.face(VOID, [(x + u + 0.07 * a, 2.33, -0.73 + 0.07 * b) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], (0, 1, 0))
        elif kind == 'doors':
            for hinge in (-1, 1):
                leaf(m, x + hinge * 1.6, 0.04, 1.92, 1.5, -0.62, turn=(26, -34)[hinge > 0], hinge=hinge, battens=2)
            m.box(WOOD, x - 1.6, x + 1.6, 1.92, 2.04, -0.7, -0.52, skip='klr')
        else:
            m.box(WOOD, x - 1.6, x - 0.5, 0.02, 1.05, -0.6, -0.5, skip='kbl')
            m.box(WOOD, x + 0.5, x + 1.6, 0.02, 1.05, -0.6, -0.5, skip='kbr')
            m.box(WOOD, x - 1.6, x - 0.45, 1.05, 1.11, -0.68, -0.42, skip='kl')
            m.box(WOOD, x + 0.45, x + 1.6, 1.05, 1.11, -0.68, -0.42, skip='kr')

HOUSES = ((-18.0, -6.0), (-6.0, 6.0), (6.0, 18.0))
with m.into('day'):
    for (x0, x1), stucco, rise, height, ends in zip(HOUSES, ('paint-stucco', 'paint-stuccoRose', 'paint-stuccoPale'), (1.7, 1.8, 1.7), (3.0, 3.55, 2.85), ('l', 'lr', 'r')):
        roman_storey(m, x0, x1, D, H, stucco=stucco, rise=rise, height=height, ends=ends, windows=3, ribs=1.4, bare=ends if len(ends) == 2 else '')
    with m.at(0, 0, D / 2):
        for x in ARCHES:
            awning(m, x, 3.9, 2.78)
with m.into('night'):
    timber_storey(m, -18.0, -6.0, D, H, jetty=0.75, height=2.9, rise=4.3, plaster='paint-plaster', roof='paint-slate', ends='l', bays=5, dark=(3,), dormers=(-12.0,), stack=None)
    timber_storey(m, -6.0, 6.0, D, H, jetty=1.0, height=3.35, rise=5.0, plaster='paint-plasterCool', roof='paint-slateCool', ends='lr', bays=5, gable=(0.0, 4.6), bare='lr')
    timber_storey(m, 6.0, 18.0, D, H, jetty=0.75, height=2.8, rise=4.2, plaster='paint-plaster', roof='paint-slate', ends='r', bays=5, dark=(1,), dormers=(12.0,), stack=(16.0, -0.9))
    for x in (-17.6, -12, -5.8, 0, 5.8, 12, 17.6):
        knee(m, x, H - 0.02, D / 2, D / 2 + (0.95 if abs(x) < 6 else 0.7))
    for x in ARCHES:
        lantern(m, x + (2.12 if x < 12 else -2.12), 2.95, D / 2 + 0.95, arm=0.95)

m.finish({'eye': ((12.2, 1.6, 19.4), (-1, 2.6, 5), 50), 'far': ((4, 1.6, 34), (0, 4, 0), 46), 'end': ((26, 1.6, 14), (10, 4, 0), 50)}, reach=1.7)
