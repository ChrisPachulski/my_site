# A cypress, one metre from the ground to its tip (plan.js TREES h scales it): a flame of faceted rings that
# twist a little as they climb, on a short trunk.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import Model                                       # noqa: E402

m = Model('cypress')
m.lathe('paint-trunk', [(0.018, -0.01), (0.013, 0.1)], 5)
rings = [(0.012, 0.055), (0.07, 0.075), (0.098, 0.17), (0.106, 0.3), (0.094, 0.46), (0.074, 0.62), (0.047, 0.79), (0.02, 0.92), (0.0, 1.0)]
N = 8
points = []
for j, (r, y) in enumerate(rings):
    points.append([])
    for i in range(N):
        a = math.tau * i / N + j * 0.2
        k = r * (1 + 0.16 * (m.rng.random() - 0.5) * 2)
        points[-1].append((k * math.sin(a), y + (0.02 * (m.rng.random() - 0.5) if 0 < j < 8 else 0), k * math.cos(a)))
for low, high in zip(points, points[1:]):
    for i in range(N):
        a, b, c, d = low[i], low[(i + 1) % N], high[(i + 1) % N], high[i]
        out = ((a[0] + b[0] + c[0]), 0.02, (a[2] + b[2] + c[2]))
        tone = m.jitter(0.28)
        m.face('paint-cypress', [a, b, d], out, tone)
        m.face('paint-cypress', [b, c, d], out, tone * m.jitter(0.12))
m.finish({'eye': ((0.6, 0.15, 1.5), (0, 0.5, 0), 40)}, reach=0.12)
