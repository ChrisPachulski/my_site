# The ground (SPEC.md: world frame): the piazza's paving in six metre fields of nine slabs, each field sunk round by a
# stone strip, the town's dirt beyond, the plain beyond that, and the inlaid line (plan.js TRACE) with its three nodes.
# The buildings that will stand on it shade the bake, so the paving darkens at their feet.
import math
import os
import sys

import bpy                                                  # noqa: F401
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import GROUND, Model, spans                        # noqa: E402

X, Z0, Z1 = 27.0, 32.3, 80.0
DIRT = GROUND - 0.05
INLAY, NODE = 'paint-inlay', 'glow-node'
m = Model('piazza')


def solid(x0, x1, z0, z1, h=4.0):
    """A building for the bake's rays only."""
    a, b, c, d = (x0, z0), (x1, z0), (x1, z1), (x0, z1)
    for p, q in ((a, b), (b, c), (c, d), (d, a)):
        m.occluders.append([Vector((p[0], GROUND - 0.1, p[1])), Vector((q[0], GROUND - 0.1, q[1])), Vector((q[0], GROUND + h, q[1])), Vector((p[0], GROUND + h, p[1]))])


for z0, z1 in ((37.5, 50.5), (52.5, 64.5), (65.5, 78.5)):
    solid(27.0, 38.0, z0, z1)
solid(-38.0, -27.0, 38.0, 74.0)
solid(-26.0, -6.0, 80.2, 94.0)
solid(10.5, 21.5, 81.0, 97.0)
solid(-3.4, 3.4, 51.7, 58.3, 0.62)
solid(-12.4, 12.4, 13.0, 32.4, 0.15)

# The paving: strips every six metres (x -24..24, z 38..74), slabs between them.
edge_x = [-X] + [-24 + 6 * i for i in range(9)] + [X]
edge_z = [Z0] + [38 + 6 * i for i in range(7)] + [Z1]
S = 0.1                                                     # half a strip


def field(a0, a1, first, last):
    lo, hi = a0 + (0 if first else S), a1 - (0 if last else S)
    n = max(1, round((hi - lo) / 1.95))
    return [lo + (hi - lo) * i / n for i in range(n + 1)]


for i, (xa, xb) in enumerate(zip(edge_x, edge_x[1:])):
    for j, (za, zb) in enumerate(zip(edge_z, edge_z[1:])):
        xs, zs = field(xa, xb, i == 0, i == len(edge_x) - 2), field(za, zb, j == 0, j == len(edge_z) - 2)
        whole = m.jitter(0.045)
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(zs, zs[1:]):
                m.face('stone-floor', [(a, GROUND, c), (b, GROUND, c), (b, GROUND, d), (a, GROUND, d)], (0, 1, 0), whole * m.jitter(0.1))
D = GROUND - 0.018                                          # the strips lie sunk, with a lip of slab over them
for x in edge_x[1:-1]:
    for a, b in zip(edge_z, edge_z[1:]):
        m.face('stone-inset', [(x - S, D, a), (x + S, D, a), (x + S, D, b), (x - S, D, b)], (0, 1, 0), 0.9 * m.jitter(0.05))
        for sx in (-1, 1):
            m.face('stone-floor', [(x + sx * S, D, a), (x + sx * S, D, b), (x + sx * S, GROUND, b), (x + sx * S, GROUND, a)], (-sx, 0, 0), 0.7)
for z in edge_z[1:-1]:
    for a, b in zip(edge_x, edge_x[1:]):
        lo, hi = a + (0 if a == -X else S), b - (0 if b == X else S)
        m.face('stone-inset', [(lo, D, z - S), (hi, D, z - S), (hi, D, z + S), (lo, D, z + S)], (0, 1, 0), 0.9 * m.jitter(0.05))
        for sz in (-1, 1):
            m.face('stone-floor', [(lo, D, z + sz * S), (hi, D, z + sz * S), (hi, GROUND, z + sz * S), (lo, GROUND, z + sz * S)], (0, 0, -sz), 0.7)
# A kerb closes the paving where no building does.
for (x0, x1, z0, z1) in ((-X - 0.3, -X, Z0, 38.0), (X, X + 0.3, Z0, 37.5), (-X - 0.3, -X, 74.0, Z1), (-X, -4.35, Z1, Z1 + 0.3), (4.35, X, Z1, Z1 + 0.3), (-X - 0.3, -12.4, Z0 - 0.3, Z0), (12.4, X + 0.3, Z0 - 0.3, Z0)):
    m.box('stone-trim', x0, x1, DIRT - 0.1, GROUND + 0.05, z0, z1, skip='b', ch=0.02, step=4)

# The dirt and the plain. The dirt is cut round the paving so nothing lies on anything.
OX0, OX1, OZ0, OZ1 = -64.0, 58.0, -34.0, 152.0
def ground(x0, x1, z0, z1, step):
    for a, b in zip(spans(x0, x1, step), spans(x0, x1, step)[1:]):
        for c, d in zip(spans(z0, z1, step), spans(z0, z1, step)[1:]):
            m.face('paint-dirt', [(a, DIRT, c), (b, DIRT, c), (b, DIRT, d), (a, DIRT, d)], (0, 1, 0), m.jitter(0.05))
ground(OX0, -X, 26.0, 92.0, 13)
ground(X, OX1, 26.0, 92.0, 13)
ground(OX0, OX1, OZ0, 26.0, 31)
ground(-X, X, 26.0, Z0, 14)
ground(-X, X, Z1, 92.0, 13.5)
ground(OX0, OX1, 92.0, OZ1, 31)
n = 32
for k in range(n):
    a, b = math.tau * k / n, math.tau * (k + 1) / n
    at = lambda r, t: (r * math.sin(t), GROUND - 0.22, 50 + r * math.cos(t))
    m.face('paint-grass', [at(60, a), at(60, b), at(520, b), at(520, a)], (0, 1, 0))
m.face('paint-grass', [(60 * math.sin(math.tau * k / n), GROUND - 0.22, 50 + 60 * math.cos(math.tau * k / n)) for k in range(n)], (0, 1, 0))

# The line: 0.24 wide, 12 mm proud, its edges taken off.
P, HW = 0.012, 0.12


def strip(x0, z0, x1, z1, y=GROUND):
    """A run along x or z, cut at three metres so the bake can shade it."""
    along_x = abs(x1 - x0) > abs(z1 - z0)
    lo, hi = (min(x0, x1), max(x0, x1)) if along_x else (min(z0, z1), max(z0, z1))
    for a, b in zip(spans(lo, hi, 4), spans(lo, hi, 4)[1:]):
        at = (lambda t, s, h: (t, y + h, z0 + s)) if along_x else (lambda t, s, h: (x0 + s, y + h, t))
        m.face(INLAY, [at(a, -HW + 0.01, P), at(b, -HW + 0.01, P), at(b, HW - 0.01, P), at(a, HW - 0.01, P)], (0, 1, 0))
        for s in (-1, 1):
            out = (0, 0.5, s) if along_x else (s, 0.5, 0)
            m.face(INLAY, [at(a, s * HW, -0.002), at(b, s * HW, -0.002), at(b, s * (HW - 0.01), P), at(a, s * (HW - 0.01), P)], out)


R = 4.42
strip(0, 15.78, 0, 31.49, y=0.004)
for i, (a, b) in enumerate(((31.5, 31.95), (31.95, 32.4))):    # down the three risers
    top, low = 0.004 - 0.15 * i, 0.004 - 0.15 * (i + 1)
    m.face(INLAY, [(-HW, low, a + P), (HW, low, a + P), (HW, top + P, a + P), (-HW, top + P, a + P)], (0, 0, 1))
    m.face(INLAY, [(-HW, top + P, a - 0.02), (HW, top + P, a - 0.02), (HW, top + P, a + P), (-HW, top + P, a + P)], (0, 1, 0))
    strip(0, a + P, 0, b, y=low)
m.face(INLAY, [(-HW, GROUND, 32.4 + P), (HW, GROUND, 32.4 + P), (HW, -0.296 + P, 32.4 + P), (-HW, -0.296 + P, 32.4 + P)], (0, 0, 1))
m.face(INLAY, [(-HW, -0.296 + P, 32.38), (HW, -0.296 + P, 32.38), (HW, -0.296 + P, 32.4 + P), (-HW, -0.296 + P, 32.4 + P)], (0, 1, 0))
strip(0, 32.4 + P, 0, 55 - R + 0.1)
strip(0, 55 + R - 0.1, 0, 80.0)
RING = 56
for k in range(RING):
    a, b = math.tau * k / RING, math.tau * (k + 1) / RING
    at = lambda r, t, h: (r * math.sin(t), GROUND + h, 55 + r * math.cos(t))
    lift = P + 0.0015                                       # over the run where the two meet
    m.face(INLAY, [at(R - HW + 0.01, a, lift), at(R - HW + 0.01, b, lift), at(R + HW - 0.01, b, lift), at(R + HW - 0.01, a, lift)], (0, 1, 0))
    mid = (a + b) / 2
    for s in (-1, 1):
        m.face(INLAY, [at(R + s * HW, a, -0.002), at(R + s * HW, b, -0.002), at(R + s * (HW - 0.01), b, lift), at(R + s * (HW - 0.01), a, lift)], (s * math.sin(mid), 0.5, s * math.cos(mid)))
for z, x in ((44.0, 26.2), (47.5, -26.2), (62.0, 26.2)):
    way = 1 if x > 0 else -1
    strip(way * (HW - 0.01), z, x, z)
    for r0, r1, y0, y1, mat in ((0.6, 0.55, -0.002, 0.03, INLAY), (0.55, 0.42, 0.03, 0.03, INLAY), (0.42, 0.42, 0.03, 0.04, NODE), (0.42, 0.0, 0.04, 0.045, NODE)):
        m.lathe(mat, [(r0, GROUND + y0), (r1, GROUND + y1)], 16, x, z)

m.finish({'steps': ((0, 1.6, 30), (0, 0, 56), 60), 'eye': ((-9, 1.15, 66), (6, -0.4, 50), 55), 'above': ((40, 60, 120), (0, 0, 50), 50)}, reach=2.0, ground=None, rays=32)
