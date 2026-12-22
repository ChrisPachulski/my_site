# The fountain in the piazza (plan.js PLACES): an octagonal basin on a step, a pier, a bowl that spills over its
# lip, a slim upper shaft and a finial. 3.5 m to the basin's corners.
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import TRIM, WALL, Model                           # noqa: E402

m = Model('fountain')
N, A = 8, 22.5
# The step, then the basin: a stepped foot, a sunk face, a broad coping one can sit on.
m.lathe(TRIM, [(3.5, -0.06), (3.5, 0.11), (3.47, 0.14), (3.3, 0.14)], N, start=A)
m.lathe(TRIM, [(3.32, 0.12), (3.32, 0.2), (3.26, 0.25), (3.2, 0.25)], N, start=A)
m.lathe(WALL, [(3.2, 0.25), (3.2, 0.36), (3.2, 0.47)], N, start=A)
m.lathe(TRIM, [(3.2, 0.47), (3.28, 0.5), (3.4, 0.5), (3.43, 0.53), (3.43, 0.63), (3.4, 0.66), (2.86, 0.66), (2.83, 0.63)], N, start=A)
m.lathe(WALL, [(2.83, 0.63), (2.83, 0.44)], N, start=A)
# Water in two rings, so the bake darkens it under the bowl and at the rim.
m.lathe('paint-water', [(2.84, 0.52), (1.9, 0.52), (0.7, 0.52)], N, start=A)
# The pier: a stepped foot in the water, a tapering shaft, a necking.
m.lathe(TRIM, [(0.86, 0.42), (0.86, 0.6), (0.82, 0.64), (0.7, 0.64), (0.7, 0.76), (0.66, 0.8), (0.52, 0.8)], N, start=A)
m.lathe(WALL, [(0.52, 0.8), (0.47, 1.35), (0.42, 1.82)], N, start=A)
m.lathe(TRIM, [(0.42, 1.82), (0.52, 1.84), (0.52, 1.94), (0.46, 1.96)], N, start=A)
# The bowl: stepped out from below, a thick lip, its water a finger under it.
m.lathe(TRIM, [(0.46, 1.96), (0.62, 2.02), (0.92, 2.1), (0.95, 2.14), (1.28, 2.24), (1.42, 2.27), (1.46, 2.3), (1.46, 2.41), (1.43, 2.44), (1.27, 2.44), (1.25, 2.42), (1.25, 2.34)], 16, start=A / 2)
m.lathe('paint-water', [(1.26, 2.39), (0.7, 2.39), (0.2, 2.39)], 16, start=A / 2)
# The upper shaft and the finial.
m.lathe(TRIM, [(0.32, 2.36), (0.32, 2.5), (0.26, 2.54), (0.2, 2.54)], N, start=A)
m.lathe(WALL, [(0.2, 2.54), (0.15, 3.1)], N, start=A)
m.lathe(TRIM, [(0.15, 3.1), (0.24, 3.13), (0.24, 3.2), (0.12, 3.22)], N, start=A)
ball = [(0.12, 3.2), (0.2, 3.28), (0.25, 3.4), (0.22, 3.53), (0.12, 3.63), (0.05, 3.7), (0.0, 3.86)]
with m.into('day'):
    m.lathe('paint-bronze', ball, N, start=A)
with m.into('night'):
    m.lathe('glow-cryo', ball, N, start=A)
m.finish({'eye': ((4.5, 1.6, 7.5), (0, 1.4, 0), 40), 'above': ((4, 5, 5), (0, 1, 0), 45)}, reach=1.2, rays=48)
