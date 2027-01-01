# What stands beyond the piazza (SPEC.md: world frame): the cardo's paving and the masses of its house fronts, the gate
# and the town wall at z = 152, walls west and north, the aqueduct along x = 58, a ring of hills. Nobody walks
# here in this step, so it is massing: only the faces that look toward the town are made.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import GROUND, TRIM, VOID, Model, spans            # noqa: E402

G = GROUND
MASS = 'stone-massing'
m = Model('backdrop')

# The cardo: paving between two kerbs, and the line going on down it, from where the forecourt's own street ends (town/civic.py PARTS).
for a, b in zip(spans(91.0, 150, 6), spans(91.0, 150, 6)[1:]):
    for x0, x1 in ((-4.0, 0.0), (0.0, 4.0)):
        m.face('stone-floor', [(x0, G, a), (x1, G, a), (x1, G, b - 0.12), (x0, G, b - 0.12)], (0, 1, 0), m.jitter(0.09))
    m.face('stone-inset', [(-4, G - 0.015, b - 0.12), (4, G - 0.015, b - 0.12), (4, G - 0.015, b), (-4, G - 0.015, b)], (0, 1, 0))
for sx in (-1, 1):
    m.box(TRIM, *sorted((sx * 4.0, sx * 4.35)), G - 0.1, G + 0.12, 91.0, 148.4, skip='b')
for a, b in zip(spans(91.0, 150, 12), spans(91.0, 150, 12)[1:]):
    m.face('paint-inlay', [(-0.12, G + 0.016, a), (0.12, G + 0.016, a), (0.12, G + 0.016, b), (-0.12, G + 0.016, b)], (0, 1, 0))


def front(side, z0, z1, depth, h, low, steep, openings, lit):
    """One house on the cardo: side -1 west, 1 east; its front stands at x = 4.6 and faces the street; its north
    end shows from the piazza. low, steep: the rise of its roof by day and after hours."""
    x0, x1 = side * 4.7, side * (4.7 + depth)
    mid = (x0 + x1) / 2
    face = (-side, 0, 0)
    m.face(MASS, [(x0, G - 0.1, z0), (x0, G - 0.1, z1), (x0, G + h, z1), (x0, G + h, z0)], face)
    m.face(MASS, [(x0, G - 0.1, z0), (x1, G - 0.1, z0), (x1, G + h, z0), (x0, G + h, z0)], (0, 0, -1))
    m.face(MASS, [(x1, G - 0.1, z0), (x1, G - 0.1, z1), (x1, G + h, z1), (x1, G + h, z0)], (side, 0, 0))
    a, b = sorted((x0 - side * 0.14, x1))
    m.box(TRIM, a, b, G + 3.8, G + 4.05, z0 - 0.14, z1, skip='f' + ('r' if side < 0 else 'l'))
    m.box(TRIM, a, b, G - 0.1, G + 0.4, z0 - 0.14, z1, skip='fb' + ('r' if side < 0 else 'l'))
    for u, w, y0, y1 in openings:                          # along the street, from the north end
        p, q = z0 + u - w / 2, z0 + u + w / 2
        x = x0 - side * 0.02
        crown = [(x, G + y1 - w / 2 + w / 2 * math.sin(math.pi * i / 6), (p + q) / 2 + w / 2 * math.cos(math.pi * i / 6)) for i in range(7)] if y0 < 0.5 else [(x, G + y1, q), (x, G + y1, p)]
        m.face(VOID, [(x, G + y0, p), (x, G + y0, q)] + crown, face)
    ups = [(z0 + 1.6 + 2.7 * i, 5.2 + 2.9 * f) for f in range(int((h - 4.6) // 2.9)) for i in range(int((z1 - z0 - 1.2) // 2.7))]
    ends = [(side * (4.7 + 2.2 + 3.4 * i), 5.2 + 2.9 * f) for f in range(int((h - 4.6) // 2.9)) for i in range(int((depth - 1.5) // 3.4))]
    for register, rise, tile, over in (('day', low, 'paint-tile', 0.6), ('night', steep, 'paint-slate', 0.8)):
        with m.into(register):
            ea, eb = x0 - side * over, x1 + side * over
            y = G + h - (0.0 if register == 'day' else 0.5)
            top = G + h + rise
            z = z0 - 0.5
            k = (top - y) / abs(mid - ea)
            for e in (ea, eb):
                m.face(tile, [(e, y, z), (e, y, z1), (mid, top, z1), (mid, top, z)], (e - mid, abs(e - mid), 0), m.jitter(0.12))
                m.face(tile, [(e, y, z), (mid, top, z), (mid, top - 0.3, z), (e, y - 0.22, z)], (0, 0, -1), 0.7)
                m.face(tile, [(e, y, z), (e, y, z1), (e, y - 0.22, z1), (e, y - 0.22, z)], (e - mid, 0, 0), 0.8)
                m.face(tile, [(e, y - 0.22, z), (e, y - 0.22, z1), (mid, top - 0.3, z1), (mid, top - 0.3, z)], (0, -1, 0), 0.6)
            wall = G + h
            m.face(MASS, [(x0, wall, z0), (x1, wall, z0), (x1, y + k * over - 0.1, z0), (mid, top - 0.1, z0), (x0, y + k * over - 0.1, z0)], (0, 0, -1))
            for i, (zz, yy) in enumerate(ups):
                glow = register == 'night' and (i * 7 + lit) % 5 < 3
                m.face('glow-window' if glow else VOID, [(x0 - side * 0.03, G + yy, zz - 0.42), (x0 - side * 0.03, G + yy, zz + 0.42), (x0 - side * 0.03, G + yy + 1.15, zz + 0.42), (x0 - side * 0.03, G + yy + 1.15, zz - 0.42)], face)
            for i, (xx, yy) in enumerate(ends):
                glow = register == 'night' and (i * 3 + lit) % 4 < 2
                m.face('glow-window' if glow else VOID, [(xx - 0.42, G + yy, z0 - 0.03), (xx + 0.42, G + yy, z0 - 0.03), (xx + 0.42, G + yy + 1.15, z0 - 0.03), (xx - 0.42, G + yy + 1.15, z0 - 0.03)], (0, 0, -1))
            if register == 'night':
                c = mid + side * 0.8
                m.box('paint-chimney', c - 0.45, c + 0.45, top - 2.2, top + 1.2, z0 + 3.0, z0 + 3.8, skip='bf')


ARCH = lambda us: [(u, 2.4, 0.0, 3.0) for u in us]
front(-1, 102, 117.5, 14, 7.0, 1.9, 6.6, [(7.7, 1.6, 0.0, 2.7)], 1)
front(-1, 121, 134.5, 12, 10.2, 1.7, 5.2, ARCH((2.7, 6.7, 10.7)), 2)
front(-1, 137.5, 147, 8, 9.6, 2.0, 5.0, [(4.6, 1.4, 0.0, 2.6)], 3)
front(1, 101, 114.5, 13, 10.4, 1.7, 5.6, ARCH((2.7, 6.7, 10.7)), 4)
front(1, 117.5, 136, 11, 5.0, 1.5, 4.6, ARCH((9.0,)), 0)
front(1, 138.5, 147.5, 10, 7.4, 1.8, 5.4, [(4.5, 3.4, 0.0, 3.3)], 2)

# The gate: two towers with a stepped head, an arch between them, the wall with its merlons.
Z = 152.0
for sx in (-1, 1):
    a, b = sorted((sx * 4.0, sx * 11.0))
    m.box(MASS, a, b, G - 0.1, G + 11.5, Z - 3.5, Z + 3.5, skip='bf', step=6)
    m.box(TRIM, a - 0.25, b + 0.25, G + 11.5, G + 11.9, Z - 3.75, Z + 3.75, skip='f')
    m.box(TRIM, a - 0.12, b + 0.12, G + 7.0, G + 7.3, Z - 3.62, Z, skip='f')
    for i in range(3):
        x = a + 0.75 + 2.75 * i
        m.box(MASS, x - 0.75, x + 0.75, G + 11.9, G + 13.0, Z - 3.6, Z - 2.6, skip='b')
    m.face(VOID, [(sx * 7.5 - 0.35, G + 8.3, Z - 3.53), (sx * 7.5 + 0.35, G + 8.3, Z - 3.53), (sx * 7.5 + 0.35, G + 10.2, Z - 3.53), (sx * 7.5 - 0.35, G + 10.2, Z - 3.53)], (0, 0, -1))
    with m.into('night'), m.light('ember'):
        m.lathe('glow-ember', [(0.7, G + 11.9), (0.55, G + 12.7), (0.0, G + 13.6)], 6, sx * 7.5, Z - 1.5)
    lo, hi = sorted((sx * 11.0, sx * 62.0))
    m.box(MASS, lo, hi, G - 0.1, G + 6.5, Z - 0.9, Z + 0.9, skip='bflr', step=17)
    for i in range(20):
        x = sx * (12.2 + 2.5 * i)
        m.box(MASS, x - 0.65, x + 0.65, G + 6.5, G + 7.4, Z - 0.9, Z - 0.4, skip='bf')
n = 10
curve = [(-4.0 * math.cos(math.pi * i / n), G + 4.4 + 4.0 * math.sin(math.pi * i / n)) for i in range(n + 1)]
for (p, q), (r, s) in zip(curve, curve[1:]):
    m.face(MASS, [(p, q, Z - 1.6), (r, s, Z - 1.6), (r, G + 10.0, Z - 1.6), (p, G + 10.0, Z - 1.6)], (0, 0, -1))
    m.face(MASS, [(p, q, Z - 1.6), (r, s, Z - 1.6), (r, s, Z + 1.6), (p, q, Z + 1.6)], (-(p + r), G * 2 + 8.8 - q - s, 0), 0.7)
m.box(TRIM, -4.0, 4.0, G + 10.0, G + 10.35, Z - 1.85, Z + 1.6, skip='flr')

# The walls west and north.
# Each goes up behind its top course, which stands 0.1 m out from it: stopped under it, the sky showed between the two.
m.grid(MASS, (-63, 0, 0), (0, 0, 1), (0, 1, 0), spans(-34, 152, 31), [G - 0.1, G + 6.5, G + 6.9], (1, 0, 0), spread=0.04)
m.grid(TRIM, (-62.9, 0, 0), (0, 0, 1), (0, 1, 0), [-34, 152], [G + 6.5, G + 6.9], (1, 0, 0))
m.grid(MASS, (0, 0, -34), (1, 0, 0), (0, 1, 0), spans(-63, 58, 31), [G - 0.1, G + 6.5, G + 6.9], (0, 0, 1), spread=0.04)
m.grid(TRIM, (0, 0, -33.9), (1, 0, 0), (0, 1, 0), [-63, 58], [G + 6.5, G + 6.9], (0, 0, 1))

# The aqueduct: a west face of piers and arches, the soffits that show, a channel on top.
X0, X1, BAY = 56.9, 59.1, 7.6
zs = [-34 + BAY * i for i in range(25)]
for z in zs:
    m.box(MASS, X0, X1, G - 0.1, G + 6.0, z - 0.8, z + 0.8, skip='tbr')
    m.box(TRIM, X0 - 0.14, X0, G + 5.75, G + 6.05, z - 0.94, z + 0.94, skip='r')
for z in zs[:-1]:
    c, n = z + BAY / 2, 14
    curve = [(c - 3.0 * math.cos(math.pi * i / n), G + 6.0 + 3.0 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    m.face(MASS, [(X0, G + 6, z - 0.8 if z == zs[0] else z), (X0, *reversed(curve[0])), (X0, G + 10.2, curve[0][0]), (X0, G + 10.2, z)], (-1, 0, 0))
    m.face(MASS, [(X0, *reversed(curve[-1])), (X0, G + 6, z + BAY), (X0, G + 10.2, z + BAY), (X0, G + 10.2, curve[-1][0])], (-1, 0, 0))
    for (p, q), (r, s) in zip(curve, curve[1:]):
        m.face(MASS, [(X0, q, p), (X0, s, r), (X0, G + 10.2, r), (X0, G + 10.2, p)], (-1, 0, 0))
        m.face(MASS, [(X0, q, p), (X0, s, r), (X1, s, r), (X1, q, p)], (0, G + 6 - (q + s) / 2 - 0.1, c - (p + r) / 2), 0.75)
end = zs[-1]
m.box(TRIM, X0 - 0.3, X1, G + 10.2, G + 10.75, -35, end + 1, skip='r', step=60)
with m.into('night'):                                       # the water's light, over the channel's lip
    m.box('glow-cryo', X0 - 0.02, X0 + 0.3, G + 10.75, G + 10.95, -35, end + 1, skip='br')

# The country between the walls and the first hills: without it the sky showed under them. Flat to well past the walls, then in low swells, so that one field
# stands behind another, and on under the foot of the slope. world-models/town/detail.py country() has the same numbers, and stands trees on them.
def swell(d, k):
    ease = lambda a, b: min(1.0, max(0.0, (d - a) / (b - a))) ** 2 * (3 - 2 * min(1.0, max(0.0, (d - a) / (b - a))))      # noqa: E731
    x, z = d * math.sin(math.tau * k), 50 + d * math.cos(math.tau * k)
    return x, G - 0.62 + ease(124, 150) * (1 - ease(176, 200)) * (1.3 + 1.3 * math.sin(0.050 * x + 1.4 * math.sin(0.022 * z)) * math.sin(0.043 * z + 0.7)), z


for i in range(54):
    for d0, d1 in ((60, 124), (124, 141), (141, 156), (156, 171), (171, 189), (189, 236)):
        a, b, c, d = swell(d0, i / 54), swell(d0, (i + 1) / 54), swell(d1, (i + 1) / 54), swell(d1, i / 54)
        for tri in ((a, b, d), (b, c, d)):
            m.face('paint-hill', tri, (0, 1, 0))

# The near hills: one slope round the whole country, folded into spurs, its crest uneven. The mountains behind it are the
# engine's (src/world/village/distance.js). world-models/town/detail.py stands trees and farms on this slope and has the same numbers.
def slope(a, t):
    """(metres out from the piazza, metres up) at bearing a, in turns, and t of the way up."""
    w = math.tau * a
    crest = 12.5 + 22 * (0.5 + 0.3 * math.sin(3 * w + 2.1) + 0.2 * math.sin(7 * w + 4.2)) + 1.9 * math.sin(17 * w + 1.0) + 1.1 * math.sin(31 * w + 4.0 * t)
    fold = 0.62 * math.sin(19 * w + 1.3 + 2.2 * t + math.sin(6 * w)) + 0.38 * math.sin(43 * w + 3.1 * t + 2.0 * math.sin(5 * w))
    foot = 205 * (1 + 0.05 * math.sin(5 * w + 2.1))
    return foot + (285 - foot) * t, -0.5 + crest * t * (1.42 - 0.42 * t) * (1 + 0.30 * fold * (1 - 0.72 * t))


N, ROWS = 126, (0.0, 0.12, 0.27, 0.44, 0.62, 0.81, 1.0)
for i in range(N):
    for t0, t1 in zip(ROWS, ROWS[1:]):
        a, b, c, d = [(r * math.sin(math.tau * k), G + y, 50 + r * math.cos(math.tau * k)) for k, (r, y) in ((k, slope(k, t)) for k, t in ((i / N, t0), ((i + 1) / N, t0), ((i + 1) / N, t1), (i / N, t1)))]
        for tri in ((a, b, d), (b, c, d)):
            m.face('paint-hill', tri, (-a[0], 60, 50 - a[2]))

m.finish({'steps': ((0, 1.6, 31), (0, 5, 120), 55), 'east': ((10, 1.15, 45), (58, 6, 20), 60), 'above': ((-60, 90, 10), (0, 0, 110), 55)}, smooth=('paint-hill',), reach=1.6, ground=GROUND - 0.05, rays=24, size=80.0, fine=(128, 64))
