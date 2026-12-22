# An olive tree at the storyboard's size for a scale of 1, three metres to its top (plan.js TREES h multiplies it): a
# split, leaning trunk under loose rounds of grey leaves.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import Model                                       # noqa: E402

m = Model('olive')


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
m.lathe(T, [(0.42, -0.05), (0.27, 0.22), (0.22, 0.55)], 7)
m.bar(T, (0.0, 0.4, 0.0), (0.16, 1.25, 0.04), 0.3, 0.26)
m.bar(T, (0.14, 1.15, 0.04), (0.62, 1.95, 0.25), 0.17)
m.bar(T, (0.05, 0.8, 0.0), (-0.55, 1.85, -0.25), 0.18)
m.bar(T, (0.15, 1.15, 0.03), (0.12, 2.1, -0.35), 0.15)
clump('paint-olive', 0.15, 2.32, 0.0, 1.1, 0.78, 8)
clump('paint-olive', -0.82, 2.0, -0.42, 0.78, 0.6, 7)
clump('paint-olive', 0.92, 1.95, 0.45, 0.8, 0.6, 7)
clump('paint-olive', 0.1, 2.35, -0.85, 0.66, 0.52, 6)
m.finish({'eye': ((1.5, 1.6, 6.5), (0, 1.6, 0), 40)}, reach=0.8)
