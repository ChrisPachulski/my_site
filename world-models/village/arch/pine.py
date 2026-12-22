# An umbrella pine, one metre to the top of its crown (plan.js TREES h scales it): a leaning trunk that forks under
# flat plates of needles.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import Model                                       # noqa: E402

m = Model('pine')


def clump(mat, cx, cy, cz, rx, ry, n, rough=0.2, flat=0.55):
    """A faceted mass of leaves: a rough ball, flatter below."""
    rings = [(-1.0, 0.0), (-0.72, 0.72), (0.0, 1.0), (0.62, 0.76), (1.0, 0.0)]
    rows = []
    for v, w in rings:
        k = 1 if w == 0 else n
        turn = m.rng.random()
        rows.append([])
        for i in range(k):
            a = math.tau * (i + turn * 0.5) / n
            s = w * (1 + rough * (m.rng.random() - 0.5) * 2)
            rows[-1].append((cx + rx * s * math.sin(a), cy + ry * v * (flat if v < 0 else 1) * (1 + rough * 0.5 * (m.rng.random() - 0.5)), cz + rx * s * math.cos(a)))
    for low, high in zip(rows, rows[1:]):
        for i in range(n):
            a, b = low[i % len(low)], low[(i + 1) % len(low)]
            c, d = high[(i + 1) % len(high)], high[i % len(high)]
            for t in ((a, b, d), (b, c, d)):
                mid = [sum(p[k] for p in t) / 3 for k in range(3)]
                m.face(mat, t, (mid[0] - cx, (mid[1] - cy) * 1.5, mid[2] - cz), m.jitter(0.22))


T = 'paint-trunk'
m.lathe(T, [(0.04, -0.01), (0.026, 0.05)], 6)
m.bar(T, (0, 0.03, 0), (0.02, 0.38, 0.01), 0.042)
m.bar(T, (0.02, 0.37, 0.01), (0.05, 0.64, 0.0), 0.034)
m.bar(T, (0.05, 0.62, 0.0), (0.17, 0.82, 0.05), 0.022)
m.bar(T, (0.045, 0.6, 0.0), (-0.12, 0.8, -0.06), 0.022)
m.bar(T, (0.05, 0.62, 0.0), (0.04, 0.85, -0.05), 0.022)
clump('paint-pine', 0.04, 0.85, 0.0, 0.36, 0.15, 9)
clump('paint-pine', -0.2, 0.79, -0.08, 0.2, 0.1, 7)
clump('paint-pine', 0.24, 0.8, 0.1, 0.21, 0.1, 7)
clump('paint-pine', 0.02, 0.8, 0.22, 0.17, 0.08, 6)
m.finish({'eye': ((0.6, 0.15, 1.7), (0, 0.55, 0), 40)}, reach=0.2)
