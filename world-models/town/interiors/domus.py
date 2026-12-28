# The domus's inside (rooms.py 'domus'), behind the first door on the street: the kitchen of the house the handbook was written for. Facing the door hangs
# the day, a wheel of eight parts with what happens now at its top; under a well in the ceiling the kitchen table, and on it the handbook; along the north wall
# the dresser with thirty-three jars, a word of the small one's in each; along the south wall the hearth, and beside it three dog beds; by the door the red box.
# By Office hours the walls are a painted garden and the sun comes down the well; after hours it is a burrow, its garden dark and in flower, roots along the beams,
# a lantern over the table.
#
#   blender --background --python domus.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the room's own floor (rooms.py floor); src/world/village/interiors/plan.js has the same stands as
# solids. The door is to the east: X1 is the front, X0 the back wall. What is written, and the flames, are the site's (domus.js).
import math
import os
import sys

import bmesh  # noqa: F401
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import parts                                                  # noqa: E402
import sculpt as S                                            # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import bowl, jug, lamp, ring, sheet      # noqa: E402
from interiors.things import boards, turned                   # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['domus']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID = DOOR['mid']
CEIL = 3.72                                                    # the boards over the beams
BEAM = 0.24
WELL = (-9.55, -7.45, 109.35, 111.65, 5.9)                     # the light well over the table: x, x, z, z, its top
TX = -8.5                                                      # the table's middle, on the door's own line
WHEEL = 2.0                                                    # how high the wheel's middle is
SUN = (0.167, 0.872, 0.460)                                    # toward it, src/world/sky.js sunDir(11)
room = Room('domus', MODE)
FIRE, LAMP, SKY = 0, 1, 2                                      # the light map's three: the hearth; the sun down the well, or after hours the lamps; the door and the windows
FLAMES, LIT = [], []                                           # of the small lamps: [spot, watts], and where the site draws each flame
SOFT, HARD = ('domus-cream', 'cloth') if DAY else ('cloth', 'domus-blue')
STAYS = 'oak' if DAY else 'oakdark'
GAZE = 74.0                                                    # which way the portrait looks, degrees: to the door (domus.js FACING)


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def stud(r, at_, high):
    """A nail's round head, looking along +z: what a ball half sunk in the wood would show, in a fifth of its triangles."""
    return geo(turn(lathe([(r, 0.0), (0.74 * r, 0.62 * high), (0, high)], 7), 'x', 90)).xf(shift(*at_))


def post(h, r):
    """A thin turned leg: things.py turned() with the rings nobody makes out on one no thicker than a thumb left off it."""
    return lathe([(r * 0.62, 0), (r * 0.48, h * 0.06), (r * 0.92, h * 0.52), (r * 0.60, h * 0.60), (r * 0.95, h * 0.65), (r * 0.62, h * 0.69), (r, h * 0.76), (r, h)], 7)


def framed(mid, half, low, high):
    """The grain of a frame that is one piece (room.add lay): up its uprights, along its rails. half: from its middle to an upright; low, high: where its rails end."""
    def lay(P):
        c = np.repeat(P.reshape(-1, 3, 3).mean(axis=1), 3, axis=0)
        up = (np.abs(c[:, 0] - mid) > half) & (c[:, 1] > low) & (c[:, 1] < high)
        return np.where(up[:, None], P[:, [1, 0]], P[:, [0, 1]] + [0, 1.7]) + P[:, [2]] * [0, 0.8]
    return lay


def rng(name):
    return tkit.rng(('domus', name))


def spot(M, x=0.0, y=0.0, z=0.0):
    return tuple(float(v) for v in (M @ np.array([x, y, z, 1.0]))[:3])


def oil(M, watts=1.0, size=1.0, far=False, lift=0.0):
    A = M @ np.diag([size, size, size, 1.0])
    bronze, nose = lamp()
    if far:                                                     # over one's head: the same lamp, with less turning in it
        bronze = [lathe([(0.040, 0), (0.030, 0.014), (0.062, 0.044), (0.040, 0.073), (0.028, 0.067), (0, 0.066)], 13), tube([(0.045, 0.046, 0), (0.090, 0.050, 0), (0.118, 0.060, 0)], [0.024, 0.016, 0.017], 7), geo(turn(ring(0.026, 0.006, 8, 3), 'x', 90)).xf(shift(-0.080, 0.060, 0))]
    room.add('bronze', bronze, A)
    LIT.extend(spot(A, nose[0], nose[1] - 0.050, nose[2]))
    FLAMES.append((spot(A, nose[0], nose[1] + lift, nose[2]), watts))      # lift: how far over its flame its light is worked out from, where it stands close by something


# -- the fabric

def fabric():
    room.add('domus-floor', block(X0, X1 + 0.02, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    panes = [(a, b, y0, y1) for a, b, y0, y1 in PLAN['windows']]
    F = at(X1, 0, Z0, 270)
    if DAY:
        ops = [{'u': MID - Z0, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring'], 'arch': True}] + [{'u': (a + b) / 2 - Z0, 'w': b - a, 'y0': y0, 'y1': y1} for a, b, y0, y1 in panes]
        room.add('domus-garden', parts.wall(Z1 - Z0, 0.0, CEIL, 0.06, ops), F, mapped=True, only=[(-1, 0, 0)])
    else:                                                       # a round way in, cut off by the floor
        r, y, a = 1.0, DOOR['spring'], math.acos(DOOR['spring'] / 1.0)
        hole = [(MID + r * math.sin(t), y - r * math.cos(t)) for t in np.linspace(a, TAU - a, 41)]
        out = [(Z1, 0.0), (Z1, CEIL), (Z0, CEIL), (Z0, 0.0)]
        room.add('domus-garden', sheet([*hole[::-1], *out], [[(a, y0), (b, y0), (b, y1), (a, y1)] for a, b, y0, y1 in panes], lambda u, v: (X1, v, u), (-1, 0, 0)), mapped=True)
        room.add('oak', loft([[(X1 + dx, y - (r + dr) * math.cos(t), MID + (r + dr) * math.sin(t)) for dr, dx in ((-0.01, 0.02), (-0.01, -0.03), (0.03, -0.055), (0.10, -0.050), (0.135, -0.02), (0.135, 0.02))] for t in np.linspace(a, TAU - a, 35)], loop=False), grain='x')      # its casing
    room.add('domus-garden', block(X0 - 0.1, X0, 0, CEIL, Z0, Z1, bevel=0), mapped=True, only=[(1, 0, 0)])
    room.add('domus-garden', block(X0, X1, 0, CEIL, Z0 - 0.1, Z0, bevel=0), mapped=True, only=[(0, 0, 1)])
    room.add('domus-garden', block(X0, X1, 0, CEIL, Z1, Z1 + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    a, b, c, d, top = WELL
    for x0, x1, z0, z1 in ((X0, a, Z0, Z1), (b, X1, Z0, Z1), (a, b, Z0, c), (a, b, d, Z1)):
        room.add('boards', block(x0, x1, CEIL, CEIL + 0.03, z0, z1, bevel=0), grain='z', mapped=True, only=[(0, -1, 0)])
    # The well: four bare sides up to the sky, a kerb round its mouth.
    for way, box in (((-1, 0, 0), (b, b + 0.1, c, d)), ((1, 0, 0), (a - 0.1, a, c, d)), ((0, 0, 1), (a, b, c - 0.1, c)), ((0, 0, -1), (a, b, d, d + 0.1))):
        room.add('brick' if DAY else 'plaster', block(box[0], box[1], CEIL, top, box[2], box[3], bevel=0), mapped=True, only=[way])
    room.add('domus-sky', block(a - 0.2, b + 0.2, top + 0.02, top + 0.03, c - 0.2, d + 0.2, bevel=0), only=[(0, -1, 0)], ghost=True)
    for x in (a, b):
        room.add('oak', block(x - 0.07, x + 0.07, CEIL - 0.30, CEIL + 0.03, c - 0.07, d + 0.07, bevel=0.014), grain='z', dice=0.6)
    for z in (c, d):
        room.add('oak', block(a, b, CEIL - 0.30, CEIL + 0.03, z - 0.07, z + 0.07, bevel=0.014), grain='x', dice=0.6)
    if DAY:                                                     # the roof's eaves over it, their tiles ending in a row of masks' round heads
        for k in range(8):
            for s, z in ((1, c), (-1, d)):
                x = a + (b - a) * (k + 0.5) / 8
                half = np.linspace(0, math.pi, 6)
                room.add('clay', prism([(0.118 * math.cos(t), 0.118 * math.sin(t)) for t in half] + [(0.090 * math.cos(t), 0.090 * math.sin(t)) for t in half[::-1]], -0.035, 0.035, 'z', 0.0), at(x, CEIL + 0.035, z + s * 0.05), tone=0.3 + 0.08 * (k * 3 % 5))
        r = rng('ivy')                                          # ivy that has come over the edge from the roof
        V, L = [], []
        for z, long in ((c + 0.10, 1.95), (c + 0.34, 1.15), (c + 0.66, 0.60), (d - 0.74, 0.50), (d - 0.42, 1.40), (d - 0.14, 2.05)):
            for k in range(int(long * 16)):
                y, q, turned_ = top - 0.04 - k / 16, (0.070 + 0.040 * r.random()) * (1 - 0.35 * k / (long * 16)), 1.1 * (r.random() - 0.5) + 0.7 * (-1) ** k
                p = np.array([a + 0.016 + 0.045 * r.random(), y, z + 0.07 * math.sin(4 * y + 9 * z) + 0.060 * (-1) ** k])
                u, v = np.array([0.25, math.sin(turned_), -math.cos(turned_)]), np.array([0.25, -math.cos(turned_), -math.sin(turned_)])
                n = len(V)
                V += [p - 0.2 * q * v, p + 0.66 * q * u + 0.25 * q * v, p + 1.45 * q * v, p - 0.66 * q * u + 0.25 * q * v]
                L += [n, n + 3, n + 2, n + 1]
        room.add('domus-moss', tkit.Geo(np.array(V), np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64)), tone=0.2)
    # Beams from side to side on the wall plate, with a knee under each end; the ones beside the well carry its kerb.
    for k, x in enumerate((-11.75, -10.65, -9.72, -7.28, -6.35, -5.40)):
        room.add(STAYS, block(x - 0.095, x + 0.095, CEIL - BEAM, CEIL, Z0, Z1, bevel=0.018), grain='z', dice=1.4)
        for s, z in ((1, Z0), (-1, Z1)):
            if s < 0 and x > -8:                                # over the old painting they rest on the plate alone: a knee would stand before it
                continue
            knee = [(0.0, 0.0), (0.52, 0.0), (0.50, -0.05)] + [(0.52 - 0.40 * math.sin(t) - 0.0, -0.60 + 0.50 * math.cos(t)) for t in np.linspace(0.12, 1.35, 7)] + [(0.10, -0.62), (0.0, -0.64)]
            room.add(STAYS, prism([(s * u, v) for u, v in knee], -0.055, 0.055, 'x', bevel=0), shift(x, CEIL - BEAM, z), grain='z')
            if not DAY and (x < -11 or (s > 0 and x > -7 or s < 0 and x < -10)):      # after hours posts under them, but where the dresser, the fire and the beds are
                room.add(STAYS, block(x - 0.075, x + 0.075, 0.0, CEIL - BEAM - 0.50, min(z, z + s * 0.075), max(z, z + s * 0.075), bevel=0), dice=1.3)
    foot = 'porphyry' if DAY else 'walnutdark'
    rail = 'lacquer' if DAY else 'walnut'
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X0, Z0), (X0, Z1), 1), ((X1, Z0), (X1, MID - 1.16), -1), ((X1, MID + 1.16), (X1, Z1), -1)):
        room.add(foot, geo(run_moulding([(0, 0), (0.035, 0), (0.035, 0.10), (0.022, 0.13), (0, 0.14)], p, q, s)), dice=1.3, grain='x' if p[1] == q[1] else 'z')
        room.add(rail, geo(run_moulding([(0, 0), (0.018, 0), (0.040, 0.025), (0.046, 0.050), (0.030, 0.065), (0.0, 0.070)], p, q, s)).xf(shift(0, 0.92, 0)), dice=0.9, grain='x' if p[1] == q[1] else 'z')
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X0, Z0), (X0, Z1), 1), ((X1, Z0), (X1, Z1), -1)):
        room.add(rail, geo(run_moulding([(0, 0), (0.02, 0), (0.05, 0.04), (0.09, 0.07), (0.09, 0.11), (0, 0.11)], p, q, s)).xf(shift(0, CEIL - BEAM - 0.11, 0)), dice=1.3, grain='x' if p[1] == q[1] else 'z')
    for s in (-1, 1):                                           # two round windows, in a ring of wood
        G = at(X0, 2.18, MID + s * 3.30, 90)
        room.add('domus-sky', geo(turn(cylinder(0.375, 0.004, (0, 0, 0), 40, 0), 'x', 90)), G @ shift(0, 0, 0.006), ghost=True, only=[(1, 0, 0)])
        room.add('oak', geo(turn(lathe([(0.360, 0.0), (0.360, 0.050), (0.385, 0.075), (0.446, 0.066), (0.480, 0.0)], 30), 'x', 90)), G)
        room.add('oak', [block(-0.37, 0.37, -0.012, 0.012, 0.012, 0.040, bevel=0.004), block(-0.012, 0.012, -0.37, 0.37, 0.012, 0.040, bevel=0.004)], G, grain='x')
        room.add('bronze', [stud(0.011, (0.418 * math.cos(t), 0.418 * math.sin(t), 0.071), 0.012) for t in (TAU * (k + 0.5) / 8 for k in range(8))], G)
        room.area(SKY, spot(G, 0, 0, 0.10), spot(G, 0, -0.55, 1.2), 0.6, 0.6, 90 if DAY else 26)
    for za, zb, y0, y1 in panes:                                # the front's own high windows: a sill, and what comes in by them
        z = (za + zb) / 2
        room.add('oak', block(X1 - 0.05, X1 + 0.01, y0 - 0.05, y0, za - 0.06, zb + 0.06, bevel=0.010), grain='z')
        room.area(SKY, (X1 - 0.03, (y0 + y1) / 2, z), (X1 - 2.0, 0.6, z), 0.7, 0.7, 42 if DAY else 10)
    room.area(SKY, (X1 + 0.35, 1.0, MID), (X1 - 3.0, 0.5, MID), 1.8, 1.8, 150 if DAY else 40)
    # What comes down the well.
    mid = ((a + b) / 2, top - 0.05, (c + d) / 2)
    if DAY:
        room.sun(LAMP, SUN, 6.0, 1.2)
        room.area(LAMP, mid, (mid[0], 0, mid[2]), 2.0, 2.2, 230)
        for box in ((a - 3, a, c - 3, d + 3), (b, b + 3, c - 3, d + 3), (a, b, c - 3, c), (a, b, d, d + 3)):      # the roof round it, which the sun does not come through
            room.shade(block(box[0], box[1], top - 0.02, top + 0.02, box[2], box[3], bevel=0))
        room.shade(block(X1 + 0.02, X1 + 0.06, CEIL, top, Z0, Z1, bevel=0))
        room.shade(block(X0, X1, CEIL, top, Z1 + 0.12, Z1 + 0.16, bevel=0))
        room.shade(block(X0, a - 0.12, CEIL + 0.05, CEIL + 0.08, Z0, Z1 + 0.1, bevel=0))
        room.shade(block(b + 0.12, X1 + 0.06, CEIL + 0.05, CEIL + 0.08, Z0, Z1 + 0.1, bevel=0))
        room.shade(block(a - 0.12, b + 0.12, CEIL + 0.05, CEIL + 0.08, d + 0.12, Z1 + 0.1, bevel=0))
    else:
        room.area(SKY, mid, (mid[0], 0, mid[2]), 2.0, 2.2, 64)
    room.outside = [(X1 + 1.2, 1.5, MID - 0.3), (X1 + 2.4, 1.6, MID + 0.6), (X1 + 0.4, 1.6, MID)]


def roots():
    """After hours: a tree stands over the house, and its roots have come in along the beams and down two corners, with small lights growing on them."""
    r = rng('roots')
    paths = [[(X0 + 0.10, CEIL - 0.10, Z0 + 0.10), (-11.2, CEIL - 0.28, Z0 + 0.34), (-10.4, CEIL - 0.24, Z0 + 0.80), (-9.80, CEIL - 0.34, 108.0), (-9.66, CEIL - 0.36, 109.0), (-9.60, CEIL - 0.38, 110.3), (-9.68, CEIL - 0.32, 111.4)],
             [(X0 + 0.08, CEIL - 0.05, Z0 + 0.12), (X0 + 0.12, 2.9, Z0 + 0.10), (X0 + 0.07, 2.2, Z0 + 0.16), (X0 + 0.12, 1.5, Z0 + 0.09), (X0 + 0.09, 0.8, Z0 + 0.15), (X0 + 0.20, 0.10, Z0 + 0.20), (X0 + 0.55, 0.0, Z0 + 0.34)],
             [(X0 + 0.08, CEIL - 0.05, Z1 - 0.12), (X0 + 0.13, 2.8, Z1 - 0.10), (X0 + 0.08, 2.0, Z1 - 0.15), (X0 + 0.12, 1.3, Z1 - 0.09), (X0 + 0.22, 0.12, Z1 - 0.18), (X0 + 0.50, 0.0, Z1 - 0.40)],
             [(X0 + 0.10, CEIL - 0.12, Z1 - 0.10), (-11.4, CEIL - 0.30, Z1 - 0.40), (-10.7, CEIL - 0.26, Z1 - 1.0), (-9.9, CEIL - 0.34, 112.6), (-9.0, CEIL - 0.36, 111.75), (-8.0, CEIL - 0.34, 111.70), (-7.2, CEIL - 0.30, 112.1), (-6.3, CEIL - 0.28, 113.0)],
             [(-9.62, CEIL - 0.30, 109.3), (-8.9, CEIL - 0.36, 109.26), (-8.0, CEIL - 0.33, 109.28), (-7.3, CEIL - 0.36, 108.9), (-6.5, CEIL - 0.28, 108.2), (-5.4, CEIL - 0.27, 107.3)]]
    for n, path in enumerate(paths):
        fine = tkit.kit.spline(path, 3)
        m = len(fine)
        fat = 0.070 if n in (1, 2) else 0.055
        room.add('domus-coat', geo(tube(fine, [fat * (0.35 + 0.65 * (1 - k / m)) * (1 + 0.16 * math.sin(1.9 * k + n)) for k in range(m)], 8)), tone=0.35)
        for k in range(3, m - 2, 5):                             # a thinner one that leaves it and hangs
            p = np.array(fine[k])
            long = 0.16 + 0.34 * r.random()
            dx, dz = 0.10 * (r.random() - 0.5), 0.10 * (r.random() - 0.5)
            room.add('domus-coat', geo(tube([tuple(p), tuple(p + [dx, -long * 0.4, dz]), tuple(p + [1.6 * dx, -long, 0.4 * dz])], [0.018, 0.011, 0.003], 4)), tone=0.45)
            if k % 2 and n not in (1, 2):
                M = shift(*(p + [0, 0.02, 0.0])) @ rot('z', 40 * (r.random() - 0.5)) @ rot('x', 60 * (r.random() - 0.5)) @ np.diag([1.5, 1.5, 1.5, 1.0])
                room.add('horn', lathe([(0.007, 0.02), (0.006, 0.075)], 6), M)
                room.add('gem', lathe([(0, 0.070), (0.026, 0.072), (0.030, 0.080), (0.024, 0.098), (0, 0.112)], 7), M, tone=(0.5, 0.3)[k % 4 // 2] if n % 2 else 0.7)


# -- the day

STEPS = 8
DISC = 0.98


def day():
    """A wheel on the back wall, as tall as a man can reach: eight pictures, a ring for their names, pegs to turn it by; and at its top a hand that points at now."""
    B = at(X0, WHEEL, MID, 90)                                  # x to the visitor's right as they look at it, y up, z out of the wall
    room.add('oakdark', geo(turn(lathe([(1.02, 0.0), (1.02, 0.045), (1.10, 0.055), (1.17, 0.040), (1.19, 0.0)], 44), 'x', 90)), B)
    room.pivot('wheel', spot(B, 0, 0, 0.12))
    W = B @ shift(0, 0, 0.12)
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, W @ M, to='wheel', **k)
    turns = [math.radians(45.0 * k + d) for k in range(STEPS) for d in (-21.3, -17.0, -8.5, 0.0, 8.5, 17.0, 21.3)]      # close by the bars, so that their shade stays there
    turns, rows = [*turns, turns[0] + TAU], (0.20, 0.27, 0.48, 0.70, 0.88, 0.935, DISC)
    n = len(turns)
    V = np.array([(r * math.sin(t), r * math.cos(t), 0.0) for r in rows for t in turns])
    L = [i for a in range(len(rows) - 1) for k in range(n - 1) for i in (a * n + k, (a + 1) * n + k, (a + 1) * n + k + 1, a * n + k + 1)]
    put('domus-day', tkit.Geo(V, np.array(L[::-1], dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64)))
    put('oakdark', geo(turn(lathe([(0, -0.05), (1.0, -0.05), (1.0, -0.02)], 30), 'x', 90)))
    put('walnut', geo(turn(lathe([(0.965, 0.0), (0.965, 0.014), (1.075, 0.014)], 56), 'x', 90)), tone=0.5)
    put('bronze', [geo(turn(lathe(p, 48), 'x', 90)) for p in ([(0.945, 0.0), (0.945, 0.022), (0.957, 0.030), (0.970, 0.022), (0.970, 0.0)], [(1.068, 0.0), (1.068, 0.026), (1.085, 0.038), (1.110, 0.030), (1.120, 0.0)])])
    for k in range(STEPS):
        T = rot('z', -360.0 / STEPS * (k + 0.5))
        put('bronze', block(-0.011, 0.011, 0.19, 1.07, -0.01, 0.026, bevel=0.006), T, lit_at=(0.22, 0, 0))      # lit before it: its shade is not to lie on what is written
        put('bronze', [stud(0.019, (0, 0.957, 0.027), 0.013)], T)
        P = rot('z', -360.0 / STEPS * k) @ shift(0, 1.10, -0.012) @ np.diag([1.0, 1.0, 1.0, 1.0])
        put('oak', lathe([(0.019, 0.02), (0.014, 0.035), (0.020, 0.085), (0.024, 0.125), (0.018, 0.155), (0, 0.162)], 7), P)
        put('bronze', lathe([(0.018, 0.0), (0.026, 0.004), (0.026, 0.018), (0.018, 0.022)], 7), P)
    # Its middle: a sun with a face, gilt.
    put('gilt', geo(turn(lathe([(0, 0.075), (0.05, 0.072), (0.10, 0.058), (0.135, 0.034), (0.145, 0.0)], 36), 'x', 90)))
    for k in range(16):
        long = 0.245 if k % 2 == 0 else 0.205
        put('gilt', loft([[(-w, y, 0.004), (0, y, 0.004 + 0.55 * w), (w, y, 0.004)] for y, w in ((0.135, 0.026), (0.17, 0.020), (long, 0.0015))]), rot('z', 22.5 * k))
    put('gilt', [geo(ball(0.020, (0, 0.000, 0.080), 1, (0.8, 1.3, 0.8))), tube([(-0.050, -0.040, 0.066), (-0.025, -0.056, 0.070), (0.0, -0.060, 0.072), (0.025, -0.056, 0.070), (0.050, -0.040, 0.066)], 0.0055, 7), *[tube([(s * 0.060, 0.040, 0.060), (s * 0.042, 0.050, 0.066), (s * 0.022, 0.044, 0.070)], 0.0050, 7) for s in (-1, 1)]])
    put('soot', [geo(ball(0.0085, (s * 0.040, 0.026, 0.0685), 1, (1.2, 0.8, 0.6))) for s in (-1, 1)])
    for k, make in enumerate((wake, breakfast, satchel, school, nap, playball, dinner, bedtime)):
        make(lambda mat, g, M=np.eye(4), T=rot('z', -360.0 / STEPS * k) @ shift(0, 0.66, 0.004), **o: put(mat, g, T @ M, **o))
    # Over it, still: a bronze hand that points down, on a bracket; and a small lamp either side.
    H = B @ shift(0, 1.44, 0)
    room.add('bronze', [tube([(0, 0.03, 0.0), (0, 0.035, 0.10), (0, 0.010, 0.165)], [0.020, 0.018, 0.022], 12), geo(turn(lathe([(0, 0), (0.060, 0), (0.056, 0.010), (0.024, 0.016), (0, 0.018)], 24), 'x', 90)).xf(shift(0, 0.03, 0.0))], H)
    hand = S.blend(0.010, S.ell((0, -0.030, 0.172), (0.034, 0.042, 0.018)), S.path([(0.0, -0.055, 0.176), (-0.004, -0.115, 0.182), (-0.004, -0.158, 0.180)], [0.0125, 0.0105, 0.0080]),
                   *[S.path([(0.014 * k + 0.004, -0.058, 0.176), (0.014 * k + 0.004, -0.084, 0.196), (0.013 * k + 0.004, -0.060, 0.206)], [0.0115, 0.0105, 0.009]) for k in (1, 2)], S.path([(-0.026, -0.030, 0.176), (-0.044, -0.064, 0.190), (-0.034, -0.090, 0.196)], [0.012, 0.0105, 0.008]))
    room.add('bronze', S.mould(hand, 0.0055, 360), H, tone=0.5)
    room.add('lacquer' if DAY else 'cloth', geo(turn(lathe([(0.030, -0.02), (0.044, -0.015), (0.050, 0.010), (0.046, 0.030), (0.030, 0.034)], 20), 'x', 0)).xf(shift(0, 0.0, 0.170)), H)
    for s in (-1, 1):                                           # a board either side: the site writes on them what is happening, and what to know
        G = at(X0, 1.32, MID + s * 1.86, 90)
        room.add('walnut', join(*[block(*v, bevel=0) for v in ((-0.40, 0.40, -0.035, 0.030, 0, 0.045), (-0.40, 0.40, 1.03, 1.10, 0, 0.045), (-0.40, -0.345, 0.03, 1.03, 0, 0.045), (0.345, 0.40, 0.03, 1.03, 0, 0.045))]), G, lay=framed(0.0, 0.345, 0.03, 1.03), dice=0.4)
        room.add('paper', block(-0.35, 0.35, 0.02, 1.04, 0.004, 0.012, bevel=0), G, dice=0.18, only=[(1, 0, 0)], tone=0.6)
        room.add('bronze', [stud(0.016, (x, y, 0.045), 0.011) for x in (-0.372, 0.372) for y in (0.0, 1.065)], G)
        room.add('rope', [tube([(q * 0.30, 1.10, 0.02), (0, 1.33, 0.015)], 0.006, 6) for q in (-1, 1)], G)
        room.add('ironworn', geo(ball(0.014, (0, 1.335, 0.02), 1)), G)
        room.spot('board-' + ('south' if s > 0 else 'north'), spot(G, 0, 0.53, 0.0135))
        A = at(X0, 2.62, MID + s * 1.42, 90)
        oil_bracket(A, 1.2)


def hung(A, watts):
    """A small lamp on three chains from the beam over it."""
    room.add('bronze', [tube([(0, 0.24, 0), (0, CEIL - BEAM - A[1, 3], 0)], 0.0036, 4, caps=False), *[tube([(0.052 * math.cos(a), 0.060, 0.052 * math.sin(a)), (0, 0.24, 0)], 0.0026, 4, caps=False) for a in (0.6, 2.7, 4.8)]], A)
    oil(A, watts, 1.0, True)


def oil_bracket(A, watts):
    room.add('bronze', [geo(turn(lathe([(0, 0), (0.045, 0), (0.042, 0.008), (0.016, 0.014), (0, 0.015)], 20), 'x', 90)), tube([(0, 0, 0.01), (0, -0.045, 0.06), (0, -0.035, 0.12), (0, 0.0, 0.135)], [0.009, 0.010, 0.009, 0.008], 9), lathe([(0, 0), (0.030, 0.0), (0.036, 0.008), (0, 0.008)], 18)], A @ shift(0, 0.0, 0.0))
    oil(A @ shift(0, 0.008, 0.135) @ rot('y', -90), watts, 0.85, True)


# What each part of the day has on it: a small relief, upright when it is at the top.

def wake(put):
    put('gilt', geo(turn(lathe([(0, 0.034), (0.05, 0.030), (0.082, 0.014), (0.090, 0.0)], 28), 'x', 90)), shift(0, -0.02, 0))
    for k in range(9):
        put('gilt', loft([[(-w, y, 0.002), (0, y, 0.002 + 0.8 * w), (w, y, 0.002)] for y, w in ((0.108, 0.011), (0.150 + 0.022 * (k % 2), 0.0015))]), shift(0, -0.02, 0) @ rot('z', -100 + 25 * k))
    hill = [(-0.22, -0.15), (0.22, -0.15), (0.22, -0.075), (0.13, -0.050), (0.03, -0.075), (-0.08, -0.040), (-0.22, -0.085)]
    put('domus-green', prism(hill, 0.0, 0.040, 'z', 0.008))
    put('domus-cream', [block(-0.052, 0.020, -0.075, -0.018, 0.030, 0.056, bevel=0.004)])
    put('clay', prism([(-0.066, -0.020), (0.034, -0.020), (-0.016, 0.026)], 0.026, 0.060, 'z', 0.003))


def breakfast(put):
    put('glaze', geo(loft([[(r * math.cos(t), y, 0.45 * r * abs(math.sin(t))) for t in np.linspace(0, math.pi, 15)] for y, r in ((-0.10, 0.045), (-0.095, 0.060), (-0.06, 0.100), (-0.01, 0.130), (0.012, 0.138))])), tone=0.1)
    put('domus-cream', geo(loft([[(r * math.cos(t), y, 0.45 * r * abs(math.sin(t))) for t in np.linspace(0, math.pi, 15)] for y, r in ((0.010, 0.128), (0.028, 0.090), (0.034, 0.010))])))
    put('domus-red', [geo(ball(0.022, (x, 0.040, z), 1)) for x, z in ((-0.050, 0.030), (0.0, 0.045), (0.052, 0.028), (0.022, 0.018))])
    put('bronze', [tube([(0.075, 0.02, 0.040), (0.115, 0.10, 0.045), (0.145, 0.155, 0.040)], [0.006, 0.0055, 0.008], 8)])


def satchel(put):
    put('leather', block(-0.115, 0.115, -0.115, 0.060, 0.0, 0.060, bevel=0.012))
    put('leather', prism([(-0.122, 0.072), (0.122, 0.072), (0.122, -0.005), (0.085, -0.045), (-0.085, -0.045), (-0.122, -0.005)], 0.050, 0.068, 'z', 0), tone=0.9)
    put('leather', tube([(-0.105, 0.060, 0.030), (-0.095, 0.140, 0.028), (0.0, 0.180, 0.026), (0.095, 0.140, 0.028), (0.105, 0.060, 0.030)], 0.010, 7), tone=0.7)
    for s in (-1, 1):
        put('domus-red', block(s * 0.060 - 0.011, s * 0.060 + 0.011, -0.075, 0.030, 0.064, 0.073, bevel=0.002))
        put('bronze', geo(turn(ring(0.013, 0.0035, 14, 5, 1.0), 'x', 90)), shift(s * 0.060, -0.048, 0.074))


def school(put):
    put('domus-cream', block(-0.115, 0.115, -0.120, 0.030, 0.0, 0.050, bevel=0.005))
    put('clay', prism([(-0.140, 0.026), (0.140, 0.026), (0.0, 0.135)], 0.0, 0.062, 'z', 0.005))
    put('domus-blue', prism([(-0.032, -0.120), (0.032, -0.120), (0.032, -0.055), *[(0.032 * math.cos(t), -0.055 + 0.032 * math.sin(t)) for t in np.linspace(0.2, 2.94, 7)], (-0.032, -0.055)], 0.048, 0.056, 'z', 0.002))
    put('shade', [block(s * 0.076 - 0.020, s * 0.076 + 0.020, -0.070, -0.020, 0.049, 0.054, bevel=0) for s in (-1, 1)])
    put('bronze', lathe([(0, 0.0), (0.022, 0.0), (0.017, 0.012), (0.012, 0.030), (0, 0.034)], 14), shift(0, 0.052, 0.066))


def nap(put):
    moon = [(0.085 * math.cos(t), 0.040 + 0.085 * math.sin(t)) for t in np.linspace(-1.05, 3.55, 19)] + [(0.034 + 0.066 * math.cos(t), 0.062 + 0.066 * math.sin(t)) for t in np.linspace(3.1, -0.75, 13)]
    put('gilt', prism(moon, 0.0, 0.026, 'z', 0))
    put('domus-cream', [geo(turn(lathe([(1.0, 0.0), (0.92, 0.45), (0.62, 0.82), (0, 1.0)], 14), 'x', 90)).xf(shift(x, y, 0.004) @ np.diag([a, b, 0.034, 1.0])) for x, y, a, b in ((-0.070, -0.075, 0.062, 0.034), (0.0, -0.065, 0.068, 0.044), (0.075, -0.080, 0.060, 0.030))])
    put('gilt', [geo(prism([((0.017 if j % 2 == 0 else 0.007) * math.sin(TAU * j / 10), (0.017 if j % 2 == 0 else 0.007) * math.cos(TAU * j / 10)) for j in range(10)], 0.0, 0.010, 'z', 0)).xf(shift(x, y, 0)) for x, y in ((0.125, 0.090), (-0.135, 0.050), (0.110, 0.005))])


def playball(put):
    B = shift(-0.030, -0.035, 0.0)
    for k, mat in enumerate(('domus-red', 'domus-cream', 'domus-blue') * 2):
        a0, a1 = TAU * k / 6, TAU * (k + 1) / 6
        put(mat, geo(loft([[(0.095 * math.sin(p) * math.cos(t), 0.095 * math.sin(p) * math.sin(t), 0.095 * math.cos(p) * 0.62) for t in np.linspace(a0, a1, 5)] for p in np.linspace(0.02, 1.57, 7)], caps=False, ring_closed=False)), B)
    put('oak', [geo(tkit.box(0.062, 0.062, 0.050, (x, y, 0.026), bevel=0)).xf(rot('z', a)) for x, y, a in ((0.120, -0.105, 0), (0.128, -0.038, 9))])
    put('gilt', geo(prism([(-0.014, -0.018), (0.014, -0.018), (0.0, 0.020)], 0.050, 0.055, 'z', 0)), shift(0.120, -0.105, 0))


def dinner(put):
    put('glaze', geo(turn(lathe([(0, 0.010), (0.070, 0.010), (0.092, 0.018), (0.118, 0.022), (0.120, 0.016), (0.070, 0.0)], 24), 'x', 90)), tone=0.4)
    for k in range(4):                                          # cut into fourths, never halves
        put('domus-crust', prism([(0.006, 0.006), (0.058, 0.006), (0.052, 0.034), (0.034, 0.052), (0.006, 0.058)], 0.010, 0.040, 'z', 0), rot('z', 90 * k + 45))
    for s, tines in ((-1, 3), (1, 0)):
        put('ironworn', tube([(s * 0.150, -0.100, 0.012), (s * 0.150, 0.020, 0.014)], [0.007, 0.005], 7))
        put('ironworn', [tube([(s * 0.150 + dx, 0.015, 0.014), (s * 0.150 + dx, 0.085, 0.014)], 0.0032, 5) for dx in (-0.012, 0.0, 0.012)] if tines else [block(0.140, 0.162, 0.015, 0.095, 0.009, 0.016, bevel=0.003)])


def bedtime(put):
    for s in (-1, 1):
        put('parch', loft([[(s * x, y, z) for x, z in ((0.0, 0.012), (0.02, 0.038), (0.07, 0.042), (0.135, 0.026), (0.135, 0.010), (0.0, 0.004))] for y in (-0.105, 0.075)]))
    put('domus-red', block(-0.146, 0.146, -0.115, 0.085, 0.0, 0.009, bevel=0.003))
    put('soot', [block(min(s * 0.032, s * w), max(s * 0.032, s * w), y - 0.0035, y + 0.0035, 0.036, 0.0435, bevel=0) for s in (-1, 1) for y, w in ((0.040, 0.085), (0.010, 0.085), (-0.020, 0.085), (-0.050, 0.070))])
    put('gilt', geo(prism([((0.036 if j % 2 == 0 else 0.015) * math.sin(TAU * j / 10), (0.036 if j % 2 == 0 else 0.015) * math.cos(TAU * j / 10)) for j in range(10)], 0.0, 0.016, 'z', 0.002)), shift(0.0, 0.135, 0))


def night_cap(M):
    """After hours: three lit mushrooms on the corner's root, by the blocks, so that whoever is still building can see."""
    for x, y, z, r in ((0.0, 0.0, 0.0, 0.050), (0.075, -0.045, 0.030, 0.036), (-0.045, -0.085, 0.045, 0.028)):
        G = M @ shift(x, y, z)
        room.add('horn', geo(tube([(-0.6 * x, -0.055, -0.06), (0, -0.030, -0.008), (0, 0.004, 0)], [0.012, 0.009, 0.010], 6)), G)
        room.add('gem', lathe([(0, -0.004), (r, 0.0), (1.06 * r, 0.014), (0.80 * r, 0.036), (0, 0.054)], 12), G, tone=0.7)
    room.point(LAMP, spot(M, 0.02, 0.02, 0.16), 13, 0.04)


def under_the_wheel():
    """A chest as a bench against the back wall: a pad on it, a blanket thrown over one end, and somebody's hare sat waiting."""
    B = at(X0, 0, MID, 90)
    room.add('walnut', block(-1.15, 1.15, 0.05, 0.40, 0.02, 0.42, bevel=0.010), B, grain='x', dice=0.35)
    room.add('walnut', [block(-1.18, 1.18, 0.40, 0.44, 0.0, 0.46, bevel=0.012), block(-1.17, 1.17, 0.0, 0.06, 0.0, 0.44, bevel=0)], B, grain='x', dice=0.4)
    for k in range(4):
        x = -0.86 + 0.573 * k
        room.add('walnut', join(block(x - 0.25, x + 0.25, 0.10, 0.36, 0.42, 0.432, bevel=0.004), block(x - 0.19, x + 0.19, 0.15, 0.31, 0.432, 0.440, bevel=0.005)), B, grain='x')
        room.add('bronze', geo(turn(ring(0.022, 0.0040, 9, 3), 'x', 80)), B @ shift(x, 0.225, 0.452))
    pad = loft([[(x, 0.445 + v * (0.046 - 0.004 * math.cos(x * 11)), 0.23 + u * 0.20) for u, v in ((-1, 0.1), (-0.95, 0.75), (-0.6, 1), (0, 1.05), (0.6, 1), (0.95, 0.75), (1, 0.1))] for x in np.linspace(-1.10, 1.10, 21)])
    room.add(SOFT, pad, B)
    folds = [[(-0.98 + 0.42 * i / 14 + 0.006 * math.sin(7 * i + j), y + 0.006 * math.sin(1.4 * i), z + 0.012 * math.sin(0.9 * i + 0.6 * j) * (j > 2)) for i in range(15)] for j, (y, z) in enumerate(((0.500, 0.06), (0.506, 0.24), (0.500, 0.42), (0.44, 0.476), (0.32, 0.482), (0.20, 0.478)))]
    room.add(HARD, loft([f + [(x, y - 0.007, z - 0.007) for x, y, z in f[::-1]] for f in folds]), B)
    hare = S.blend(0.016, S.ell((0, 0.075, 0), (0.052, 0.070, 0.046)), S.ell((0, 0.172, 0.010), (0.040, 0.040, 0.040)), S.both(S.path([(0.016, 0.20, 0), (0.028, 0.262, -0.010), (0.044, 0.296, 0.010)], [0.013, 0.015, 0.009])), S.both(S.path([(0.030, 0.034, 0.024), (0.040, 0.018, 0.090)], [0.023, 0.018])), S.both(S.path([(0.042, 0.116, 0.010), (0.064, 0.072, 0.036)], [0.015, 0.014])))
    room.add('domus-cream', S.mould(hare, 0.010, 390), B @ place(0.66, 0.485, 0.17, 12), tone=0.5)
    room.add('soot', [geo(ball(0.0055, (s * 0.017, 0.180, 0.046), 1)) for s in (-1, 1)] + [geo(ball(0.005, (0, 0.166, 0.050), 1, (1.3, 0.8, 0.8)))], B @ place(0.66, 0.485, 0.17, 12))
    room.add('domus-red', tube([(0.030 * math.cos(t), 0.138, 0.008 + 0.028 * math.sin(t)) for t in np.linspace(0, TAU, 13)], 0.007, 6), B @ place(0.66, 0.485, 0.17, 12))


# -- the words

ROWS = ((1.405, 9), (1.795, 9), (2.185, 8))                    # the upper shelves: how high, how many jars
BIG = 7                                                        # on the counter, the ones whose lids are lifted
LABELS = []
FILLED = [3, 3, 4, 1, 1, 4, 1, 3, 5, 0, 5, 2, 1, 5, 2, 2, 0, 5, 5, 1, 4, 1, 2, 1, 3, 4] + [0, 1, 5, 2, 1, 3, 5]      # by the word on it: shelves, then counter


def jar(M, kind, colour, tall, k, big=False):
    """A stoppered jar: glass over what shines in it, a label tied on, a turned lid."""
    r, n = tall * (0.31, 0.34, 0.29, 0.33)[kind], 20 if big else 11
    prof = ([(0, 0), (r * 0.90, 0), (r, 0.010), (r, tall * 0.62), (r * 0.94, tall * 0.70), (r * 0.72, tall * 0.76), (r * 0.72, tall * 0.80)],
            [(0, 0), (r * 0.66, 0), (r * 0.74, 0.012), (r, tall * 0.30), (r * 0.98, tall * 0.48), (r * 0.76, tall * 0.68), (r * 0.60, tall * 0.75), (r * 0.62, tall * 0.80)],
            [(0, 0), (r * 0.96, 0), (r, 0.010), (r * 0.98, tall * 0.70), (r * 0.80, tall * 0.76), (r * 0.80, tall * 0.80)],
            [(0, 0), (r * 0.70, 0), (r * 0.74, 0.010), (r * 0.70, 0.030), (r * 0.96, tall * 0.22), (r, tall * 0.44), (r * 0.86, tall * 0.66), (r * 0.64, tall * 0.74), (r * 0.66, tall * 0.80)])[kind]
    fill = tall * (0.44 + 0.13 * math.sin(2.3 * k))
    under = [p for p in prof if p[1] <= fill]
    p0, p1 = under[-1], prof[len(under)]
    foot = under[1:] if big else [(under[2][0], 0.0), *under[3:]]      # nobody sees how the ones on the shelves are rounded under
    edge = p0[0] + (p1[0] - p0[0]) * (fill - p0[1]) / (p1[1] - p0[1])
    # Which colour its glass is, and in the same number what is in it (domus.js, domusJar): 0 puffs, 1 sweets, 2 crackers, 3 rings, 4 sticks, 5 something to drink.
    tone = (colour + (FILLED[k if k < 26 else k - 4] + 0.5) / 6) / 5
    room.add('domus-jar', lathe([*foot, (edge, fill)], n), M, tone=tone)
    room.add('domus-glass', lathe([(edge, fill), *prof[len(under):]], n), M, tone=tone)
    neck = prof[-1][0]
    if big:                                                     # its lip, for when the lid is off
        room.add('domus-glass', lathe([(neck + 0.001, tall * 0.80), (neck - 0.007, tall * 0.803), (neck - 0.010, tall * 0.72)], 16), M, tone=tone)
    lid = [(0, tall * 0.785), (neck - 0.004, tall * 0.785), (neck + 0.010, tall * 0.805), (neck + 0.013, tall * 0.835), (neck - 0.002, tall * 0.862), (neck * 0.50, tall * 0.885), (0.012, tall * 0.905), (0.019, tall * 0.94), (0.020, tall * 0.965), (0.010, tall * 0.995), (0, tall)]
    y = tall * ((0.31, 0.36, 0.31, 0.40)[kind] if big else 0.47)      # its label: the site writes it, bent round the glass, turned to who stands in the room
    belly = max(float(np.interp(y + e * (0.036 if big else 0.026), [v for _, v in prof], [q for q, _ in prof])) for e in (-1, 0, 1))
    at_ = spot(M, 0, y, 0)
    LABELS.extend((*at_, belly + 0.0035, 1.0 if big else 0.0, math.atan2(-8.9 - at_[0], 2.0)))
    return lid


def dresser():
    """Thirty-three jars, a word in each: seven on the counter whose lids are lifted, twenty-six over them on three shelves; under it, doors."""
    q = rng('dresser')
    M = at(-8.9, 0, Z0)
    put = lambda mat, g, **k: room.add(mat, g, M, **k)
    W, D, TOP = 3.36, 0.50, 0.90
    put('walnut', block(-W / 2, W / 2, 0.07, TOP - 0.04, 0, D, bevel=0), grain='x', dice=0.56)
    put('walnutdark', block(-W / 2 + 0.03, W / 2 - 0.03, 0, 0.07, 0, D - 0.05, bevel=0), dice=0.6)
    put('walnut', block(-W / 2 - 0.04, W / 2 + 0.04, TOP - 0.04, TOP, 0, D + 0.055, bevel=0.012), grain='x', dice=0.17, only=[(0, 1, 0), (0, 0.5, 0.8), (0, 0, 1)])
    n = 6
    for k in range(n):
        x, w = -W / 2 + W * (k + 0.5) / n, W / n / 2 - 0.022
        put('walnut', join(*[block(*v, bevel=0) for v in ((x - w, x + w, 0.10, 0.17, D, D + 0.020), (x - w, x + w, 0.53, 0.60, D, D + 0.020), (x - w, x - w + 0.065, 0.17, 0.53, D, D + 0.020), (x + w - 0.065, x + w, 0.17, 0.53, D, D + 0.020))]), lay=framed(x, w - 0.065, 0.17, 0.53))
        put('walnut', loft([[(x + sx * (w - 0.065 - t), 0.35 + sy * (0.18 - t), D + z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t, z in ((0.0, 0.002), (0.028, 0.013), (0.030, 0.014))]))
        put('walnut', join(block(x - w, x + w, 0.635, 0.83, D, D + 0.018, bevel=0.006)), grain='x')
        put('bronze', geo(turn(lathe([(0.012, 0), (0.007, 0.010), (0.016, 0.022), (0, 0.035)], 7), 'x', 90)).xf(shift(x, 0.735, D + 0.018)))
        put('bronze', geo(turn(lathe([(0.012, 0), (0.007, 0.010), (0.016, 0.022), (0, 0.035)], 7), 'x', 90)).xf(shift(x + (w - 0.032) * (-1) ** k * -1, 0.36, D + 0.020)))
    y1 = 2.62
    put('walnutdark', block(-W / 2, W / 2, TOP, y1, 0, 0.02, bevel=0), dice=0.21, tone=0.3, only=[(0, 0, 1)])
    for k in range(1, 17):                                      # its back is matchboard
        put('walnutdark', block(-W / 2 + W * k / 17 - 0.004, -W / 2 + W * k / 17 + 0.004, TOP, y1, 0.018, 0.026, bevel=0), dice=0.45, only=[(0, 0, 1)])
    dw = 0.32
    for x in (-W / 2 + 0.03, W / 2 - 0.03):
        put('walnut', block(x - 0.03, x + 0.03, TOP, y1, 0, dw + 0.02, bevel=0.008), dice=0.45)
        put('gilt', block(x - 0.006, x + 0.006, TOP + 0.05, y1 - 0.10, dw + 0.018, dw + 0.025, bevel=0.002), dice=0.6)
    for y, _ in ROWS:
        put('walnut', block(-W / 2 + 0.06, W / 2 - 0.06, y - 0.030, y, 0.02, dw, bevel=0.006), grain='x', dice=0.42)
        put('bronze', tube([(-W / 2 + 0.06, y + 0.030, dw - 0.012), (W / 2 - 0.06, y + 0.030, dw - 0.012)], 0.0042, 5))
        put('bronze', [tube([(u, y, dw - 0.012), (u, y + 0.03, dw - 0.012)], 0.0036, 4, caps=False) for u in np.linspace(-W / 2 + 0.10, W / 2 - 0.10, 5)])
    put('walnutdark', block(-W / 2 + 0.075, W / 2 - 0.075, y1 - 0.004, y1 + 0.004, 0.032, dw - 0.030, bevel=0), dice=0.42, tone=0.3, only=[(0, -1, 0)])      # its own ceiling: one looks up into it from the counter. Clear of the boards round it, or its corners are baked inside them, in the dark
    # A head with three arches, gilt along their edges, and a cornice.
    for k in range(3):
        mid, half = (k - 1) * (W - 0.12) / 3, (W - 0.12) / 6
        arc = [(mid + (half - 0.02) * math.cos(t), y1 - 0.135 + 0.095 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]
        put('walnut', prism([*arc, (mid - half, y1 - 0.135), (mid - half, y1 + 0.01), (mid + half, y1 + 0.01), (mid + half, y1 - 0.135)], dw - 0.02, dw + 0.012, 'z'))
        put('gilt', loft([[(mid + (half - 0.02 + dr) * math.cos(t), y1 - 0.135 + (0.095 + dr) * math.sin(t), z) for dr, z in ((-0.004, dw), (-0.004, dw + 0.018), (0.008, dw + 0.022), (0.012, dw + 0.010))] for t in np.linspace(0, math.pi, 14)]))
    prof = [(dw, 0.0), (dw + 0.03, 0.0), (dw + 0.045, 0.03), (dw + 0.05, 0.06), (dw + 0.11, 0.10), (dw + 0.13, 0.13), (dw + 0.13, 0.155), (0.0, 0.155), (0.0, 0.0)]
    put('walnut', loft([[(x * (W / 2 + max(0, z - dw)), y1 + v, z) for z, v in prof] for x in np.linspace(-1, 1, 9)]), grain='x')
    put('gilt', tube([(-W / 2 - 0.04, y1 + 0.036, dw + 0.050), (W / 2 + 0.04, y1 + 0.036, dw + 0.050)], 0.0055, 8))
    # The jars.
    k = 0
    for y, many in ROWS:
        for j in range(many):
            x = -W / 2 + 0.06 + (W - 0.12) * (j + 0.5) / many + 0.012 * (q.random() - 0.5)
            J = M @ place(x, y, 0.165 + 0.012 * (q.random() - 0.5), 8 * (q.random() - 0.5))
            lid = jar(J, (k * 3 + k // 4) % 4, (k * 2 + k // 5) % 5, 0.255 + 0.030 * math.sin(1.7 * k), k)
            room.add('oak' if k % 3 else 'bronze', lathe([lid[1], lid[3], lid[5], lid[7], lid[10]], 9), J)      # these are not lifted, and stand higher than an arm
            k += 1
    for j in range(BIG):
        x = -1.38 + 0.46 * j
        J = M @ place(x, TOP, 0.245, 0)
        tall = 0.345 + 0.018 * math.sin(2.1 * j)
        taboo = j == BIG - 1
        lid = jar(J, (0, 1, 2, 3, 1, 0, 3)[j], (4, 3, 2, 1, 0, 3, 0)[j], tall, 30 + j, True)
        room.pivot('lid%d' % j, spot(J, 0, tall * 0.785, 0))
        room.add('domus-red' if taboo else 'walnut' if j % 2 else 'bronze', lathe(lid[:4] + lid[5:8] + lid[9:], 16), J, to='lid%d' % j, lit_at=(0, 0.02, 0.06))
        room.pivot('toy%d' % j, spot(J, 0, tall * 0.70, 0))
        toy(j, J @ shift(0, tall * 0.70, 0))
        if taboo:                                               # banded with iron: this one is not to be said
            room.add('iron', [geo(ring(0.114, 0.0060, 22, 4)).xf(shift(0, tall * v, 0)) for v in (0.13, 0.56)], J)
            room.add('iron', [tube([(0.113 * math.cos(a), tall * 0.13, 0.113 * math.sin(a)), (0.121 * math.cos(a), tall * 0.34, 0.121 * math.sin(a)), (0.114 * math.cos(a), tall * 0.56, 0.114 * math.sin(a))], 0.0055, 6) for a in (0.0, math.pi, -math.pi / 2)], J)
    # Lights under each shelf's lip, small flames in a trough: what is on the shelf stands in them.
    for y, _ in (*ROWS, (y1, 0)):
        for s in (-1, 0, 1):
            high = y == y1                                      # under its head they stand at the very top, and look at the back
            if high:
                room.area(LAMP, spot(M, s * 1.05, y - 0.115, dw - 0.05), spot(M, s * 1.05, y, 0.12), 0.95, 0.03, 2.2)      # and one up, or its ceiling is a black hole
            room.area(LAMP, spot(M, s * 1.05, y - (0.012 if high else 0.045), dw - 0.03), spot(M, s * 1.05, y - (0.16 if high else 0.40), 0.03 if high else 0.08), 0.95, 0.03, (5.0 if DAY else 5.5))


def toy(j, M):
    """What a word means, as large as the jar's mouth lets by: the site lifts it out."""
    put = lambda mat, g, T=np.eye(4), **o: room.add(mat, g, M @ T, to='toy%d' % j, lit_at=(0.0, 0.34, 0.10), **o)
    r = rng(('toy', j))
    puff = lambda n, high, wide: [(wide * (r.random() - 0.5) * (1.2 - i / n), high * i / n, wide * (r.random() - 0.5) * (1.2 - i / n)) for i in range(n)]      # noqa: E731
    if j == 0:                                                  # popcorn: cheese puffs
        for i, (x, y, z) in enumerate(puff(7, 0.105, 0.105)):
            put('domus-puff', geo(tube([(-0.029, -0.004, 0), (-0.024, 0, 0), (-0.008, 0.009, 0.003), (0.010, 0.009, -0.003), (0.025, 0, 0), (0.030, -0.004, 0)], [0.005, 0.011, 0.0140, 0.0135, 0.011, 0.005], 8)), place(x, 0.035 + y, z, 70 * i) @ rot('z', 40 * (r.random() - 0.5)), tone=0.3 + 0.5 * r.random())
    elif j == 1:                                                # butter popcorn: actual popcorn
        for i, (x, y, z) in enumerate(puff(5, 0.085, 0.095)):
            put('domus-cream', [geo(ball(0.0135 + 0.003 * r.random(), (0.0125 * math.cos(a), 0.006 * math.sin(3 * a), 0.0125 * math.sin(a)), 1)) for a in (0.3 + i, 3.2 + i)], shift(x, 0.035 + y, z), tone=0.5 + 0.4 * r.random())
    elif j == 2:                                                # blue juice: a pouch with a straw
        put('domus-foil', geo(loft([[(sx * w, y, sz * d) for sx, sz in ((-1, 0), (-0.8, 0.8), (0, 1), (0.8, 0.8), (1, 0), (0.8, -0.8), (0, -1), (-0.8, -0.8))] for y, w, d in ((0.0, 0.046, 0.026), (0.012, 0.050, 0.028), (0.075, 0.049, 0.024), (0.120, 0.049, 0.010), (0.132, 0.050, 0.003), (0.148, 0.050, 0.003))])), shift(0, 0.012, 0))
        put('domus-blue', geo(prism([(-0.034, 0.030), (0.034, 0.030), (0.034, 0.066), (0.0, 0.092), (-0.034, 0.066)], 0.0205, 0.0290, 'z', 0.002)), shift(0, 0.012, 0))
        put('domus-puff', geo(turn(cylinder(0.013, 0.004, (0, 0, 0), 18, 0), 'x', 90)), shift(0, 0.066, 0.0315))
        put('domus-cream', tube([(0.020, 0.135, 0.004), (0.026, 0.185, 0.004), (0.046, 0.200, 0.004)], 0.0038, 8))
    elif j == 3:                                                # daddy cut: in fourths
        put('glaze', lathe([(0, 0.0), (0.050, 0.0), (0.082, 0.010), (0.084, 0.013), (0.050, 0.006), (0, 0.006)], 28), shift(0, 0.022, 0), tone=0.1)
        for i in range(4):
            a = [math.pi / 2 * i + t for t in np.linspace(0.12, 1.45, 6)]
            put('domus-crust', geo(loft([[((0.044 + 0.021 * math.cos(b)) * math.cos(t), 0.021 * math.sin(b), (0.044 + 0.021 * math.cos(b)) * math.sin(t)) for b in (TAU * m / 8 for m in range(8))] for t in a])), shift(0.007 * math.cos(math.pi / 2 * i + 0.785), 0.050, 0.007 * math.sin(math.pi / 2 * i + 0.785)), tone=0.4 + 0.1 * i)
        put('domus-blue', [geo(ball(0.0052, (0.052 * math.cos(t), 0.0685, 0.052 * math.sin(t)), 1)) for t in (0.5, 1.1, 2.0, 2.7, 3.6, 4.3, 5.2, 5.9)])
    elif j == 4:                                                # ice cream: the little cones from the freezer
        for x, z, lean, mat in ((-0.034, 0.0, 14, 'domus-cream'), (0.034, 0.012, -12, 'domus-puff')):
            T = place(x, 0.018, z) @ rot('z', lean)
            put('domus-crust', lathe([(0, 0), (0.006, 0.002), (0.028, 0.082), (0.031, 0.086)], 13), T)
            put(mat, lathe([(0.029, 0.084), (0.034, 0.094), (0.031, 0.108), (0.034, 0.112), (0.026, 0.126), (0.012, 0.146), (0, 0.154)], 13), T)
            put('domus-red', geo(ball(0.008, (0.002, 0.158, 0), 1)), T)
    elif j == 5:                                                # too-too: a dress or a skirt
        rows = [[((q + (0.010 * (y0 < 0.1)) * math.cos(9 * t)) * math.cos(t), y0 + 0.008 * math.sin(9 * t) * (y0 < 0.09), (q + (0.010 * (y0 < 0.1)) * math.cos(9 * t)) * math.sin(t)) for t in (TAU * m / 27 for m in range(27))] for q, y0 in ((0.086, 0.062), (0.070, 0.076), (0.044, 0.090), (0.024, 0.098), (0.025, 0.104), (0.031, 0.130), (0.029, 0.148))]
        put('cloth', geo(loft(rows)))
        put('domus-cream', geo(loft([[(q * 0.94, y - 0.010, z * 0.94) for q, y, z in row] for row in rows[:4]])))
        put('gilt', geo(ring(0.0255, 0.0030, 20, 5)), shift(0, 0.101, 0))
        put('cloth', [tube([(s * 0.022, 0.146, 0.012), (s * 0.020, 0.170, 0.0), (s * 0.022, 0.146, -0.012)], 0.0030, 6) for s in (-1, 1)])
    else:                                                       # the one that is spelled: a duck in a ring
        put('domus-puff', S.mould(S.blend(0.010, S.ell((0, 0.075, -0.006), (0.034, 0.026, 0.046)), S.ell((0, 0.118, 0.024), (0.024, 0.024, 0.024)), S.path([(0, 0.084, -0.045), (0, 0.108, -0.064)], [0.014, 0.004]), S.both(S.ell((0.033, 0.080, -0.010), (0.010, 0.016, 0.028)))), 0.006, 420), tone=0.8)
        put('domus-red', geo(loft([[(-0.011, 0.114, 0.044), (0.011, 0.114, 0.044), (0.011, 0.120, 0.044), (-0.011, 0.120, 0.044)], [(-0.009, 0.112, 0.062), (0.009, 0.112, 0.062), (0.009, 0.116, 0.062), (-0.009, 0.116, 0.062)]])))
        put('soot', [geo(ball(0.0036, (s * 0.0175, 0.126, 0.039), 1)) for s in (-1, 1)])
        put('domus-red', geo(ring(0.060, 0.0165, 22, 7)), shift(0, 0.060, 0))
        put('domus-cream', [geo(loft([[((0.060 + 0.0172 * math.cos(b)) * math.cos(t), 0.0172 * math.sin(b), (0.060 + 0.0172 * math.cos(b)) * math.sin(t)) for b in (TAU * m / 9 for m in range(9))] for t in np.linspace(a, a + 0.5, 5)])).xf(shift(0, 0.060, 0)) for a in (0.3, 1.87, 3.44, 5.01)])


# -- the table

def table():
    M = at(TX, 0, MID, 90)                                      # x along it (to the north), z toward the door
    room.add('domus-rug', lathe([(0, 0.016), (0.5, 0.016), (1.0, 0.016), (1.5, 0.016), (1.94, 0.015), (1.96, 0.0)], 44), at(TX, 0, MID), mapped=True)
    L, D, H = 1.10, 0.48, 0.755
    room.add('deal', boards(-L, L, H - 0.045, H, -D, D, 4, 'x', 0.009), M, grain='x', dice=0.32)
    room.add('deal', [block(s * (L - 0.10) - 0.045, s * (L - 0.10) + 0.045, H - 0.047, H + 0.0015, -D - 0.006, D + 0.006, bevel=0.008) for s in (-1, 1)], M, grain='z', dice=0.25)
    room.add('walnut', [block(-L + 0.14, L - 0.14, H - 0.15, H - 0.045, s * (D - 0.09) - 0.014, s * (D - 0.09) + 0.014, bevel=0.005) for s in (-1, 1)], M, grain='x', dice=0.5)
    for x in (-L + 0.15, L - 0.15):
        room.add('walnut', block(x - 0.014, x + 0.014, H - 0.15, H - 0.045, -D + 0.09, D - 0.09, bevel=0.005), M, grain='z')
        for z in (-D + 0.09, D - 0.09):
            room.add('walnut', turned(H - 0.045, 0.047, 9), M @ shift(x, 0.0, z))
        room.add('walnut', block(x - 0.022, x + 0.022, 0.13, 0.175, -D + 0.09, D - 0.09, bevel=0.007), M, grain='z')
    room.add('walnut', block(-L + 0.15, L - 0.15, 0.13, 0.175, -0.022, 0.022, bevel=0.007), M, grain='x', dice=0.5)
    T = M @ shift(0, H, 0)
    # The handbook on its slope, open. Its text and its turning leaf are the site's to move.
    B = T @ shift(0.0, 0.004, 0.20) @ rot('x', 16)
    room.add('walnut', [block(-0.31, 0.31, 0.050, 0.066, -0.215, 0.215, bevel=0.006), block(-0.31, 0.31, 0.066, 0.086, 0.195, 0.215, bevel=0.005)], B, grain='x', dice=0.2)
    room.add('walnut', [prism([(0.20, -0.004), (-0.205, -0.122), (-0.205, 0.052), (0.20, 0.052)], x - 0.014, x + 0.014, 'x', bevel=0.003) for x in (-0.25, 0.25)], B @ shift(0, 0.0, 0), grain='z')
    K = B @ shift(0, 0.0665, -0.012)
    w, h = 0.272, 0.352
    room.add('domus-red', block(-w - 0.012, w + 0.012, 0, 0.007, -h / 2 - 0.009, h / 2 + 0.009, bevel=0.002), K)
    for s in (-1, 1):
        rows = [(0.0, 0.012), (0.022, 0.036), (0.07, 0.042), (0.15, 0.036), (w - 0.010, 0.022)]
        room.add('paper', loft([[(s * x, 0.007 + y, z) for x, y in rows] + [(s * (w - 0.005), 0.008, z), (0, 0.008, z)] for z in np.linspace(-h / 2, h / 2, 7)]), K, tone=0.65)
    room.pivot('page', spot(K, 0, 0.022, 0))
    lies = [(x, 0.0095 + float(np.interp(x, [q for q, _ in rows], [v for _, v in rows]))) for x in np.linspace(0.004, w - 0.014, 11)]      # on the pages under it, all the way
    room.add('paper', loft([[(x, y + 0.0015, z) for x, y in lies] + [(x, y, z) for x, y in lies[::-1]] for z in np.linspace(-h / 2 + 0.004, h / 2 - 0.004, 5)]), K, to='page', tone=0.7, lit_at=(0, 0.30, 0.0))
    room.add('cloth', geo(loft([[(0.006 + 0.012 * math.sin(6 * t) + dx, 0.046 * (1 - 0.7 * t) + 0.005, -0.05 + (h / 2 + 0.085) * t) for dx in (0, 0.014)] for t in np.linspace(0, 1, 10)], caps=False, ring_closed=False)), K)
    room.spot('book', (*spot(K, 0, 0.052, 0), *[float(v) for v in K[:3, 0]], *[float(v) for v in K[:3, 1]], *[float(v) for v in K[:3, 2]]))
    # Round it: what a meal is here. A fruit, a carb and a protein; everything cut in fourths.
    P = T @ place(0.62, 0.0, 0.16, 20)
    room.add('glaze', lathe([(0.085, 0.004), (0.134, 0.021), (0.136, 0.026), (0.126, 0.025), (0.094, 0.013), (0.050, 0.012), (0, 0.012)], 28), P, tone=0.1, lit_at=(0, 0.16, 0))
    for k in range(4):
        Q = P @ rot('y', 90 * k + 45) @ shift(0.004, 0.012, 0.004)
        for mat, y0, y1, o in (('domus-crust', 0.0, 0.036, 0.0), ('domus-puff', 0.014, 0.0215, 0.0025)):
            room.add(mat, prism([(-o, -o), (0.054 + o, -o), (0.054 + o, 0.040), (0.040, 0.054 + o), (-o, 0.054 + o)], y0, y1, 'y', 0.004 if o == 0 else 0), Q, tone=0.6, lit_at=(0, 0.21, 0))      # over where its plate is lit, or it lies in the plate's shade
    F = T @ shift(-0.68, 0.0, -0.10)
    room.add('glaze', bowl(0.165, 0.092, 28), F, tone=0.9 if DAY else 0.4)
    for k, (x, y, z, r, mat) in enumerate(((0.06, 0.082, 0.03, 0.043, 'domus-red'), (-0.055, 0.080, 0.045, 0.041, 'domus-puff'), (0.0, 0.084, -0.062, 0.044, 'domus-red'), (0.005, 0.128, 0.005, 0.042, 'domus-puff'), (0.085, 0.075, -0.055, 0.036, 'domus-green'), (-0.085, 0.074, -0.035, 0.038, 'domus-green'))):
        room.add(mat, lathe([(0.80 * r, -0.55 * r), (r, 0.04 * r), (0.90 * r, 0.52 * r), (0.52 * r, 0.86 * r), (0, 0.72 * r)], 11), F @ shift(x, y, z) @ rot('x', 24 * math.sin(k)) @ rot('z', 20 * math.cos(2 * k)), tone=0.3 + 0.1 * k)
        room.add('oakdark', tube([(0, 0.68 * r, 0), (0.004, 1.02 * r, 0.003), (0.010, 1.18 * r, 0.004)], [0.0022, 0.0018, 0.0026], 5), F @ shift(x, y, z) @ rot('x', 24 * math.sin(k)) @ rot('z', 20 * math.cos(2 * k)))
    G = T @ place(-0.34, 0.0, -0.24, 8)                          # a loaf on its board, a knife by it
    room.add('oak', join(block(-0.19, 0.19, 0, 0.020, -0.115, 0.115, bevel=0.006), block(0.18, 0.27, 0, 0.018, -0.028, 0.028, bevel=0.006)), G, grain='x')
    room.add('domus-crust', geo(loft([[(x + 0.018 * math.sin(t), 0.062 + 0.050 * w * math.sin(t), 0.074 * w * math.cos(t)) for t in (TAU * i / 14 for i in range(14))] for x, w in ((-0.150, 0.18), (-0.142, 0.52), (-0.118, 0.80), (-0.085, 0.95), (-0.070, 0.90), (-0.055, 0.98), (-0.028, 0.99), (-0.013, 0.93), (0.002, 0.99), (0.030, 0.96), (0.043, 0.88), (0.056, 0.90), (0.086, 0.74), (0.104, 0.46), (0.112, 0.15))])), G)
    room.add('ironworn', prism([(0.0, 0.0), (0.165, 0.0), (0.185, 0.012), (0.16, 0.022), (0.0, 0.020)], 0, 0.0022, 'y', 0), G @ place(0.02, 0.0205, 0.082, -6))
    room.add('oakdark', tube([(-0.085, 0.029, 0.092), (0.025, 0.029, 0.092)], [0.009, 0.0075], 8), G)
    room.add('domus-crust', [geo(ball(0.0035, (x, 0.0215, z), 0)) for x, z in ((0.10, 0.03), (0.13, -0.02), (0.12, 0.055), (0.15, 0.01), (0.09, -0.05), (0.16, 0.05))], G)
    for x, z, tone, yaw in ((0.36, -0.14, 0.4, 30), (0.88, -0.20, 0.1, 200)):      # cups with a bird on the lip: water all day
        C = T @ place(x, 0, z, yaw)
        room.add('glaze', lathe([(0, 0), (0.030, 0), (0.034, 0.004), (0.038, 0.060), (0.041, 0.086), (0.038, 0.086), (0.035, 0.062), (0.030, 0.012), (0, 0.010)], 14), C, tone=tone)
        room.add('water', lathe([(0, 0.070), (0.036, 0.070)], 20), C)
        room.add('glaze', tube([(0.038, 0.068, 0), (0.066, 0.062, 0), (0.066, 0.030, 0), (0.037, 0.022, 0)], 0.0062, 9), C, tone=tone)
        room.add('domus-puff', S.mould(S.blend(0.006, S.ell((-0.040, 0.100, 0), (0.017, 0.012, 0.011)), S.ell((-0.053, 0.114, 0), (0.0090, 0.0090, 0.0085)), S.path([(-0.028, 0.102, 0), (-0.008, 0.109, 0)], [0.007, 0.002])), 0.0042, 130), C, tone=0.8)
    room.add('glaze', jug(0.235, 0.076, 0.036, 0.046, 20), whole(T @ shift(0.44, 0, -0.30)), tone=0.4 if DAY else 0.1)
    room.add('glaze', tube([(0.034, 0.215, 0), (0.085, 0.212, 0), (0.098, 0.150, 0), (0.070, 0.095, 0)], [0.009, 0.010, 0.010, 0.008], 10), whole(T @ place(0.44, 0, -0.30, 200)), tone=0.4 if DAY else 0.1)
    oil(T @ place(-0.42, 0.0, 0.30, 150), 1.0 if DAY else 1.1, 1.0)
    # Two seats: a chair, and at the other end hers.
    seat(at(TX, 0, 109.02))
    high_chair(at(TX, 0, 112.02, 180))


def high_chair(M):
    """Hers, at the end that faces the window: long legs that spread, a tray, a step for the feet."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            room.add('oak', tube([(sx * 0.225, 0, sz * 0.225), (sx * 0.185, 0.36, sz * 0.180), (sx * 0.160, 0.60, sz * 0.150)], [0.020, 0.023, 0.018], 7), M)
        room.add('oak', tube([(sx * 0.206, 0.17, 0.205), (sx * 0.206, 0.17, -0.205)], 0.011, 7), M, grain='z')
        room.add('oak', tube([(sx * 0.150, 0.60, -0.150), (sx * 0.160, 0.80, -0.170), (sx * 0.150, 1.02, -0.205)], [0.017, 0.019, 0.013], 7), M)
        room.add('oak', tube([(sx * 0.158, 0.78, -0.165), (sx * 0.178, 0.80, 0.0), (sx * 0.160, 0.79, 0.17)], [0.013, 0.016, 0.013], 7), M, grain='z')
        room.add('oak', tube([(sx * 0.150, 0.60, 0.13), (sx * 0.160, 0.79, 0.165)], 0.012, 7), M)
        room.add('bronze', geo(ball(0.019, (sx * 0.150, 1.035, -0.207), 1)), M)
    room.add('oak', block(-0.18, 0.18, 0.595, 0.625, -0.175, 0.175, bevel=0.010), M, grain='x')
    room.add('oak', [tube([(-0.195, 0.30, 0.195), (0.195, 0.30, 0.195)], 0.011, 7), block(-0.185, 0.185, 0.255, 0.275, 0.17, 0.29, bevel=0.007)], M, grain='x')
    room.add(HARD, loft([[(sx * (0.155 - k), 0.625 + y, sz * (0.150 - k)) for sx, sz in [(math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a))) for a in (TAU * i / 18 for i in range(18))]] for y, k in ((0.0, 0.010), (0.010, 0.0), (0.028, 0.0), (0.042, 0.018), (0.048, 0.07))]), M)
    rail = [[(u * 0.155, 0.95 + v * 0.050 + 0.030 * (1 - u * u), -0.195 - 0.035 * (1 - u * u) + w * 0.010) for v, w in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for u in np.linspace(-1, 1, 11)]
    room.add('oak', tkit.bev(loft(rail), 0.004), M, grain='x')
    room.add('oak', [tube([(u, 0.63, -0.155), (u, 0.80, -0.185), (u, 0.92, -0.212)], [0.007, 0.010, 0.007], 8) for u in (-0.075, 0.0, 0.075)], M)
    tray = [[(q * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) * 0.215, y, 0.26 + q * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) * 0.125) for a in (TAU * i / 20 for i in range(20))] for q, y in ((0.93, 0.800), (1.0, 0.806), (1.0, 0.832), (0.95, 0.834), (0.92, 0.818), (0.02, 0.818))]
    room.add('oak', loft(tray), M, grain='x')
    room.add('domus-puff', [geo(tube([(-0.020, 0, 0), (0, 0.008, 0.002), (0.020, 0, 0)], [0.008, 0.0115, 0.008], 8)).xf(place(x, 0.829, z, a)) for x, z, a in ((-0.09, 0.25, 20), (-0.05, 0.29, 100), (0.02, 0.23, 60), (-0.12, 0.30, 140))], M)
    room.add('bronze', [tube([(0.07, 0.823, 0.29), (0.15, 0.824, 0.25)], 0.0038, 6), geo(ball(0.013, (0.162, 0.824, 0.244), 1, (1.3, 0.35, 0.9)))], M)


def seat(M):
    """A chair of hers, drawn up to the table: turned legs, a pad tied on, five sticks to its back."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            room.add('oak', tube([(sx * 0.205, 0, sz * 0.200), (sx * 0.200, 0.10, sz * 0.194), (sx * 0.192, 0.20, sz * 0.186), (sx * 0.186, 0.31, sz * 0.180), (sx * 0.178, 0.44, sz * 0.172)], [0.013, 0.021, 0.014, 0.023, 0.017], 8), M)
        room.add('oakdark', tube([(sx * 0.195, 0.17, -0.186), (sx * 0.195, 0.17, 0.186)], 0.0085, 6, caps=False), M)
        room.add('oak', tube([(sx * 0.175, 0.44, -0.180), (sx * 0.180, 0.62, -0.205), (sx * 0.186, 0.80, -0.232), (sx * 0.190, 0.93, -0.250)], [0.017, 0.021, 0.015, 0.012], 9), M)
        room.add('bronze', geo(ball(0.017, (sx * 0.190, 0.945, -0.252), 1)), M)
    room.add('oakdark', tube([(-0.195, 0.20, 0), (0.195, 0.20, 0)], 0.0085, 6, caps=False), M)
    room.add('oak', block(-0.225, 0.225, 0.435, 0.462, -0.215, 0.220, bevel=0.010), M, grain='x')
    pad = [(0.93, 0.462), (1.0, 0.476), (0.97, 0.492), (0.62, 0.503), (0.0, 0.498)]
    room.add(HARD, geo(loft([[(0.200 * k * math.copysign(abs(math.cos(t)) ** 0.45, math.cos(t)), y, 0.005 + 0.196 * k * math.copysign(abs(math.sin(t)) ** 0.45, math.sin(t))) for t in (TAU * (i + 0.5) / 16 for i in range(16))] for k, y in pad], caps=False)), M)
    crest = [(x, 0.850 + 0.030 * math.cos(1.45 * x / 0.2), -0.238 - 0.030 * math.cos(1.45 * x / 0.2)) for x in np.linspace(-0.2, 0.2, 9)]
    room.add('oak', geo(loft([[(x, y + v, z + d) for v, d in ((-0.042, 0.009), (0.036, 0.004), (0.046, -0.006), (0.036, -0.014), (-0.042, -0.010))] for x, y, z in crest])), M, grain='x')
    room.add('oak', [tube([(x * 0.80, 0.455, -0.186), (x * 0.95, 0.66, -0.226 - 0.012 * math.cos(6 * x)), (x, 0.845, -0.262 + 0.8 * abs(x) ** 2)], [0.0075, 0.0100, 0.0070], 6, caps=False) for x in (-0.125, -0.0625, 0.0, 0.0625, 0.125)], M)


def lantern():
    """Down the well on a chain. By day a mobile hung there turns its birds in the light; after hours it is a lantern of green glass with a flame in it."""
    x, z = TX + 0.05, MID
    top = WELL[4] - 0.35
    room.add('iron', [tube([(x, top, WELL[2]), (x, top, WELL[3])], 0.016, 8), *[block(x - 0.075, x + 0.075, top - 0.10, top + 0.075, z0, z0 + 0.022, bevel=0.006) for z0 in (WELL[2], WELL[3] - 0.022)], *[geo(turn(cylinder(0.034, 0.05, (0, 0, 0), 12, 0), 'x', 90)).xf(shift(x, top, z0)) for z0 in (WELL[2] + 0.045, WELL[3] - 0.045)]])
    y = 2.36
    room.add('iron', tube([(x, top, z), (x, y + 0.30, z)], 0.0045, 6))
    if DAY:
        room.pivot('mobile', (x, y + 0.30, z))
        put = lambda mat, g, M=np.eye(4), **o: room.add(mat, g, shift(x, y + 0.30, z) @ M, to='mobile', **o)      # noqa: E731
        put('bronze', [geo(ring(0.36, 0.006, 26, 3)), geo(ball(0.022, (0, 0, 0), 1)), *[tube([(0, 0, 0), (0.36 * math.cos(a), 0, 0.36 * math.sin(a))], 0.0045, 4, caps=False) for a in (TAU * k / 6 for k in range(6))]])
        for k in range(6):
            a, drop = TAU * k / 6, 0.16 + 0.10 * (k * 5 % 3)
            T = shift(0.36 * math.cos(a), -drop, 0.36 * math.sin(a)) @ rot('y', -math.degrees(a) + 90)
            put('rope', tube([(0.36 * math.cos(a), 0, 0.36 * math.sin(a)), (0.36 * math.cos(a), -drop + 0.02, 0.36 * math.sin(a))], 0.0020, 4))
            mat = ('domus-blue', 'domus-red', 'domus-cream')[k % 3]
            put(mat, geo(loft([[(u, v + 0.0, 0.008 * s) for u, v, s in ((-0.085, 0.022, 0), (-0.03, 0.026, 1), (0.03, 0.022, 1), (0.062, 0.034, 0), (0.03, -0.012, -1), (-0.03, -0.012, -1))], [(u * 0.98, v, 0.008 * s - 0.004) for u, v, s in ((-0.085, 0.022, 0), (-0.03, 0.026, 1), (0.03, 0.022, 1), (0.062, 0.034, 0), (0.03, -0.012, -1), (-0.03, -0.012, -1))]])), T, tone=0.5)
            for s in (-1, 1):
                put(mat, prism([(-0.030, 0.0), (0.026, 0.0), (0.004, 0.085), (-0.030, 0.092)], -0.002, 0.002, 'y', 0), T @ shift(0, 0.018, 0) @ rot('x', -24 * s) @ np.diag([1, 1, s, 1.0]), tone=0.7)
            put('gilt', geo(ball(0.007, (0.062, 0.034, 0), 1, (1.6, 0.7, 0.7))), T)
    else:
        M = at(x, y, z)
        room.add('bronze', [lathe([(0, 0.30), (0.016, 0.296), (0.020, 0.280), (0.012, 0.262), (0.050, 0.246), (0.092, 0.215), (0.098, 0.205), (0.0, 0.205)], 16), lathe([(0, -0.170), (0.014, -0.166), (0.022, -0.150), (0.012, -0.135), (0.060, -0.122), (0.094, -0.100), (0.098, -0.088), (0, -0.088)], 16)], M)
        room.add('domus-lantern', lathe([(0.090, -0.088), (0.128, -0.020), (0.140, 0.060), (0.124, 0.140), (0.092, 0.206)], 24), M, ghost=True, tone=0.3)
        room.add('bronze', [tube([(q * math.cos(a) * 1.015, v, q * math.sin(a) * 1.015) for q, v in ((0.092, -0.088), (0.129, -0.020), (0.141, 0.060), (0.125, 0.140), (0.094, 0.206))], 0.0042, 4) for a in (TAU * k / 6 for k in range(6))] + [geo(ring(0.1425, 0.0042, 28, 4)).xf(shift(0, 0.060, 0))], M)
        room.add('wax', lathe([(0, -0.088), (0.026, -0.088), (0.025, 0.000), (0.020, 0.006), (0, 0.002)], 16), M)
        LIT.extend((x, y + 0.000, z))
        room.spot('lantern', (x, y + 0.05, z))
        room.point(LAMP, (x, y + 0.05, z), 120, 0.09)
        room.point(LAMP, (x, y - 0.24, z), 34, 0.05)            # what gets by its foot, onto the table


def whole(M):
    """A pot's place, moved to the middle of its quarter metre: the glaze draws its bands by that (pictures.js), and across its edge they would stop."""
    M = np.array(M, dtype=float)
    M[[0, 2], 3] = np.floor(M[[0, 2], 3] * 4) / 4 + 0.125
    return M


# -- the hearth

def hearth():
    M = at(-8.9, 0, Z1, 180)                                     # x to the west, z out into the room
    q = rng('hearth')
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **k)
    W, D, H = 1.15, 0.92, 0.78
    # A bench of brick with an arch under it for the wood, a stone slab on top.
    arch = [(0.62 * math.cos(t), 0.12 + 0.44 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]
    put('brick', sheet([(-W, 0), (-0.62, 0), *arch[::-1], (0.62, 0), (W, 0), (W, H - 0.08), (-W, H - 0.08)], [], lambda u, v: (u, v, D), (0, 0, 1)), dice=0.30)
    put('brick', [block(-W, -W + 0.001, 0, H - 0.08, 0, D, bevel=0), block(W - 0.001, W, 0, H - 0.08, 0, D, bevel=0)], dice=0.25, only=[(1, 0, 0), (-1, 0, 0)])
    put('soot', loft([[(u, v, z) for u, v in [(0.62, 0.0), *arch, (-0.62, 0.0)]] for z in (D - 0.001, 0.30)], caps=False, ring_closed=False), dice=None)
    put('soot', block(-0.62, 0.62, 0, 0.6, 0.28, 0.30, bevel=0), dice=0.3, only=[(0, 0, -1)])
    put('stone', [prism([((0.62 + o) * math.cos(t + e), 0.12 + (0.44 + o) * math.sin(t + e)) for o, es in ((0.0, (-0.11, 0.0, 0.11)), (0.13, (0.11, 0.0, -0.11))) for e in es], D - 0.03, D + 0.018, 'z', 0) for t in (math.pi * (k + 0.5) / 13 for k in range(13))])
    put('stone', block(-W - 0.05, W + 0.05, H - 0.08, H, 0, D + 0.06, bevel=0.014), dice=0.26)
    for k in range(7):                                          # the wood under it
        x, y = (-0.42 + 0.21 * k, 0.062) if k < 4 else (-0.30 + 0.22 * (k - 4), 0.182)
        r = 0.060 + 0.012 * q.random()
        put('domus-coat', geo(turn(cylinder(r, 0.46, (0, 0, 0), 9, 0), 'x', 90)), shift(x, y, 0.62 + 0.06 * q.random()), tone=0.3 + 0.3 * q.random())
        put('deal', geo(turn(lathe([(0, 0.0), (r * 0.86, 0.0)], 14), 'x', 90)), shift(x, y, 0.862 + 0.0))
    # The fire on it, between two irons, and a pot hung over.
    fx = 0.30
    put('coal', lathe([(0, 0.036), (0.10, 0.034), (0.20, 0.028), (0.30, 0.020), (0.365, 0.014)], 24), shift(fx, H, 0.42))
    for k in range(20):                                         # a kerb of tiles on edge round it, to hold what is spent
        t = TAU * (k + 0.5) / 20
        put('clay', block(-0.052, 0.052, 0, 0.030 + 0.006 * math.sin(3.7 * k), -0.013, 0.013, bevel=0), place(fx + 0.372 * math.sin(t), H, 0.42 + 0.372 * math.cos(t), math.degrees(t) + 2.5 * math.sin(5 * k)), tone=0.2 + 0.03 * k)
    for k in range(15):
        a, r = 2.4 * k, 0.29 * math.sqrt(k / 15)
        put('ember' if k % 5 in (0, 2, 3) else 'coal', geo(ball(0.024 + 0.016 * q.random(), (0, 0, 0), 1, (1.3, 0.7, 1.0))), place(fx + r * math.cos(a), H + 0.030 + 0.015 * q.random(), 0.42 + 0.85 * r * math.sin(a), 77 * k))
    for a, y in ((18, 0.075), (-24, 0.105), (74, 0.135)):
        put('coal', geo(tube([(-0.26, 0, 0), (0.0, 0.012, 0.01), (0.26, 0, 0)], [0.036, 0.040, 0.033], 10)), place(fx, H + y, 0.42, a))
    for s in (-1, 1):
        put('iron', [tube([(fx + s * 0.40, H, 0.18), (fx + s * 0.40, H + 0.10, 0.20), (fx + s * 0.40, H + 0.10, 0.62), (fx + s * 0.40, H + 0.26, 0.66)], 0.013, 6), geo(ball(0.028, (fx + s * 0.40, H + 0.28, 0.664), 2)), tube([(fx + s * 0.40, H + 0.10, 0.62), (fx + s * 0.40, H, 0.68)], 0.012, 8)])
    pot(M @ shift(fx, H, 0.42))
    # What stands on the slab beside it.
    for x, z, h, r, tone in ((-0.55, 0.24, 0.30, 0.095, 0.9), (-0.86, 0.26, 0.38, 0.115, 0.1)):
        room.add('glaze', jug(h, r, 0.045, 0.056, 14), whole(M @ shift(x, H, z)), tone=tone)
    put('clay', bowl(0.135, 0.085, 18), shift(-0.60, H, 0.62))
    put('domus-puff', [geo(ball(0.033, (0.055 * math.cos(a), 0.070, 0.055 * math.sin(a)), 2, (1, 0.82, 1))) for a in (0.3, 2.4, 4.5)], shift(-0.60, H, 0.62), tone=0.4)
    put('oak', [lathe([(0, 0), (0.050, 0), (0.054, 0.010), (0.050, 0.135), (0.055, 0.145), (0.048, 0.146), (0.042, 0.02)], 18)], shift(-0.95, H, 0.60))
    for k in range(4):
        a = 1.5 * k + 0.4
        put('oak' if k % 2 else 'ironworn', [tube([(0.02 * math.cos(a), 0.03, 0.02 * math.sin(a)), (0.052 * math.cos(a), 0.265 + 0.02 * k, 0.052 * math.sin(a))], [0.0055, 0.0048], 7), geo(ball(0.022, (0.055 * math.cos(a), 0.285 + 0.02 * k, 0.055 * math.sin(a)), 1, (1.0, 1.45, 0.42)))], shift(-0.95, H, 0.60))
    # The hood: a beam on two stone brackets, plaster over it that narrows to the ceiling.
    y0, y1 = 1.86, 2.04
    put('walnut', block(-W - 0.10, W + 0.10, y0, y1, 0, D + 0.02, bevel=0.020), grain='level', dice=0.5)
    put('walnutdark', [block(-W - 0.09, W + 0.09, y0 - 0.0015, y0 + 0.004, z, z + 0.007, bevel=0) for z in (0.16, 0.31, 0.47, 0.62) if z < D - 0.03], only=[(0, -1, 0)])      # it is boarded under, as one sees from the fire
    for s in (-1, 1):
        put('stone', prism([(0, 0), (D - 0.10, 0), (D - 0.12, -0.10), (0.42, -0.20), (0.20, -0.42), (0.0, -0.50)], s * W - 0.07, s * W + 0.07, 'x', bevel=0), shift(0, y0, 0), dice=0.3, lay=lambda P: np.stack([P[:, 2] + 0.8 * P[:, 0], P[:, 1] - 0.6 * P[:, 0]], axis=1))      # one block: its grain runs on round the edges
    rows = [[(-w, y, 0.0), (-w, y, d), (-w * 0.5, y, d), (0, y, d), (w * 0.5, y, d), (w, y, d), (w, y, 0.0)] for y, w, d in ((y1, W + 0.02, D - 0.03), (2.25, W - 0.10, D - 0.13), (2.60, W - 0.28, D - 0.27), (2.95, W - 0.42, D - 0.36), (CEIL - 0.02, W - 0.52, D - 0.42))]
    put('limewash', loft(rows, caps=False, ring_closed=False), dice=0.30)
    put('soot', block(-W + 0.05, W - 0.05, y0 + 0.03, y0 + 0.05, 0.02, D - 0.05, bevel=0), dice=0.3, only=[(0, -1, 0)])
    put('walnut', block(-W - 0.14, W + 0.14, y1, y1 + 0.035, 0, D + 0.075, bevel=0.010), grain='level', dice=0.4)
    for k in (0, 1, 5, 6):                                      # plates along it either side of the slate, stood against the hood
        x = -1.02 + 0.34 * k
        put('glaze' if k % 3 != 1 else 'domus-copper', geo(turn(lathe([(0, 0.008), (0.066, 0.009), (0.082, 0.019), (0.114, 0.023)], 22), 'x', 78)), shift(x, y1 + 0.150, D - 0.020), tone=(0.1, 0.4, 0.9, 0.6)[k % 4], lit_at=(0, 0.06, -0.34))
    put('iron', tube([(-W - 0.02, y0 + 0.030, D + 0.036), (W + 0.02, y0 + 0.030, D + 0.036)], 0.0075, 6))      # a rail along the beam, and pans on hooks over it
    for k in range(5):
        x, r = -0.92 + 0.30 * k + (0.62 if k > 1 else 0), 0.070 + 0.014 * (k * 2 % 3)
        if abs(x - fx) < 0.30:
            continue
        put('iron', tube([(x, y0 + 0.03, D + 0.030), (x, y0 - 0.02, D + 0.045), (x, y0 - 0.045, D + 0.034)], 0.0045, 6))
        put('domus-copper', geo(turn(lathe([(r, 0.0), (r + 0.010, 0.044), (r + 0.016, 0.049), (r + 0.004, 0.045), (r - 0.006, 0.008), (0, 0.007)], 21), 'x', 90)), shift(x, y0 - 0.22 - r, D + 0.012))
        put('ironworn', tube([(x, y0 - 0.22, D + 0.030), (x, y0 - 0.12, D + 0.036), (x, y0 - 0.048, D + 0.034)], [0.0075, 0.0060, 0.0050], 5))
    # A slate on the hood: what is for dinner is the site's to write.
    room.spot('slate', spot(M, 0.0, 2.44, D - 0.185))
    N = M @ shift(0, 2.44, D - 0.205) @ rot('x', -21)
    room.add('walnut', join(*[block(*v, bevel=0.006) for v in ((-0.42, 0.42, -0.20, -0.165, 0, 0.03), (-0.42, 0.42, 0.165, 0.20, 0, 0.03), (-0.42, -0.385, -0.165, 0.165, 0, 0.03), (0.385, 0.42, -0.165, 0.165, 0, 0.03))]), N, lay=framed(0.0, 0.385, -0.165, 0.165), lit_at=(0, 0.06, -0.34))
    room.add('touch', block(-0.39, 0.39, -0.17, 0.17, 0.004, 0.014, bevel=0), N, dice=0.2, only=[tuple(N[:3, 2])], lit_at=(0, 0.06, -0.34))
    room.spot('slate', (*spot(N, 0, 0, 0.0155), *[float(v) for v in N[:3, 0]], *[float(v) for v in N[:3, 1]]))
    F = spot(M, fx, H + 0.22, 0.42)
    room.spot('fire', spot(M, fx, H, 0.42))
    room.point(FIRE, F, 120 if DAY else 210, 0.12)
    room.point(FIRE, spot(M, fx, H + 0.10, 0.84), 40 if DAY else 90, 0.10)


def pot(P):
    """Hung over the fire by its hoop, from a hook in the hood; the lid is the site's to lift."""
    y = 0.30
    room.add('iron', [tube([(0, 1.12, 0), (0, y + 0.36, 0)], 0.007, 7), tube([(0.030, y + 0.40, 0), (0.0, y + 0.352, 0), (-0.024, y + 0.375, 0)], 0.007, 7)], P)
    room.add('iron', tube([(0.176 * math.cos(t), y + 0.165 + 0.195 * math.sin(t), 0) for t in np.linspace(0.0, math.pi, 17)], 0.0068, 7), P)
    room.add('domus-copper', lathe([(0, y - 0.075), (0.09, y - 0.068), (0.150, y - 0.025), (0.178, y + 0.045), (0.176, y + 0.110), (0.158, y + 0.160), (0.168, y + 0.172), (0.150, y + 0.168), (0.164, y + 0.105), (0.166, y + 0.045)], 26), P)
    room.add('ironworn', [geo(turn(lathe([(0, 0), (0.017, 0), (0.014, 0.008), (0, 0.012)], 12), 'z', -90 * s)).xf(shift(s * 0.168, y + 0.150, 0)) for s in (-1, 1)], P)
    room.add('domus-puff', lathe([(0, y + 0.128), (0.155, y + 0.128)], 26), P, tone=0.3)
    room.pivot('potlid', spot(P, 0, y + 0.170, 0))
    room.add('domus-copper', lathe([(0.0, y + 0.222), (0.040, y + 0.220), (0.110, y + 0.204), (0.160, y + 0.180), (0.166, y + 0.170), (0.150, y + 0.172)], 26), P, to='potlid')
    room.add('ironworn', [lathe([(0, y + 0.220), (0.010, y + 0.222), (0.008, y + 0.236), (0.020, y + 0.246), (0.018, y + 0.260), (0, y + 0.266)], 16)], P, to='potlid')
    room.spot('steam', spot(P, 0, y + 0.19, 0))


def dogs():
    """Three beds by the fire, each with its name over it: two of them empty, for they are out with the visitor; one is slept in."""
    for k, x in enumerate((-7.14, -6.42, -5.70)):
        M = at(x, 0, 114.24, 180)
        n, r = 30, 0.255                                         # stuffed, and stitched down in six places
        fat = lambda t, k=k: 0.084 - 0.008 * max(0.0, math.cos(6 * t)) ** 2 + 0.004 * math.sin(5 * t + k) - 0.030 * max(0.0, math.sin(t)) ** 6      # low at the front, where they step over  # noqa: E731
        room.add(('domus-wool', HARD, 'domus-moss')[k], geo(loft([[((r + fat(t) * math.cos(a)) * math.cos(t) * 1.06, max(0.004, 0.072 + 0.95 * fat(t) * math.sin(a)), (r + fat(t) * math.cos(a)) * math.sin(t)) for a in (TAU * i / 8 for i in range(8))] for t in (TAU * j / n for j in range(n))], loop=True)), M, soft=True)
        room.add('domus-wool' if k else 'cloth', geo(lathe([(0, 0.086), (0.07, 0.093), (0.14, 0.089), (0.232, 0.070)], 20)), M @ np.diag([1.06, 1, 1, 1.0]), tone=0.4, soft=True)
        room.add('walnut', prism([(-0.145, 0.0), (0.145, 0.0), (0.160, 0.040), (0.145, 0.080), (-0.145, 0.080), (-0.160, 0.040)], 0, 0.016, 'z', 0.004), at(x, 1.010, Z1, 180), grain='x')
        room.spot('dog%d' % k, (x, 1.050, Z1 - 0.0175))
        low = -0.345                                             # the names under the old painting; the hooks in the rail, whose face is 0.045 off the wall
        room.add('bronze', [tube([(0, 1.30, 0.0), (0, 1.295, 0.067), (0, 1.325, 0.082)], 0.0060, 7), geo(turn(lathe([(0, 0), (0.021, 0), (0.018, 0.006), (0, 0.008)], 12), 'x', 90)).xf(shift(0, 1.30, 0.028))], at(x, low, Z1 - 0.018, 180))
        s = 0.05 * (k - 1)
        room.add(('domus-red', 'domus-blue', 'domus-puff')[k], [tube(S.curve([(-0.010, 1.312, 0.050), (-0.040 - s, 1.235, 0.040), (-0.034, 1.150, 0.034), (0.004, 1.122, 0.033), (0.040, 1.170, 0.036), (0.042, 1.245, 0.041), (0.010, 1.312, 0.050)], 2), 0.0060, 4)], at(x, low, Z1 - 0.040, 180))      # their leads
        room.add('bronze', geo(turn(ring(0.012, 0.0028, 12, 5, 1.7), 'x', 90)), at(x - 0.004, 1.112 + low, Z1 - 0.076, 180))
    for x in (-7.28, -5.40):                                     # two lamps on chains from the beams, before the old painting: for it, and for whoever is up at night
        hung(at(x, 3.02, Z1 - 1.10, 90), 2.2 if DAY else 1.9)
    B = at(-5.70, 0.054, 114.24, 200) @ np.diag([0.90, 0.95, 0.90, 1.0])
    if DAY:
        dachshund(B)
    else:
        whelp(B)
    room.add('horn', [geo(tube([(-0.050, 0, 0), (0.050, 0, 0)], 0.0085, 8)), *[geo(ball(0.0145, (sx * 0.054, 0, sz * 0.010), 1)) for sx in (-1, 1) for sz in (-1, 1)]], at(-7.10, 0.092, 114.20, 35), tone=0.7)
    room.add('glaze', lathe([(0, 0), (0.115, 0), (0.120, 0.008), (0.098, 0.050), (0.092, 0.052), (0.082, 0.018), (0, 0.016)], 28), at(-7.60, 0, 113.55), tone=0.1)


def dachshund(M):
    """Asleep in a ring, her nose under her tail: long back, short legs, long soft ears."""
    back = S.curve([(0.150, 0.075, -0.070), (0.060, 0.085, -0.150), (-0.070, 0.088, -0.140), (-0.155, 0.085, -0.040), (-0.140, 0.082, 0.075), (-0.040, 0.084, 0.140)], 8)
    body = S.path(back, S.along([0.052, 0.058, 0.054, 0.056, 0.060, 0.046], len(back)))
    head = S.blend(0.012, S.ell((0.030, 0.118, 0.128), (0.060, 0.052, 0.054)), S.path([(0.064, 0.112, 0.106), (0.108, 0.098, 0.072), (0.142, 0.090, 0.044)], [0.042, 0.032, 0.025]), S.ell((0.148, 0.095, 0.039), (0.016, 0.014, 0.016)))
    ears = [S.path([(0.010, 0.158, 0.128 + s * 0.030), (-0.008, 0.140, 0.134 + s * 0.064), (0.004, 0.104, 0.140 + s * 0.082), (0.026, 0.084, 0.138 + s * 0.084)], [0.013, 0.024, 0.030, 0.014]) for s in (-1, 1)]
    tail = S.path([(0.160, 0.078, -0.080), (0.212, 0.058, -0.020), (0.206, 0.048, 0.045), (0.176, 0.046, 0.090)], [0.030, 0.018, 0.012, 0.005])
    legs = [S.path([(-0.030, 0.050, 0.150), (0.030, 0.034, 0.194), (0.096, 0.030, 0.176), (0.112, 0.030, 0.168)], [0.032, 0.020, 0.017, 0.021]), S.ell((0.120, 0.082, -0.100), (0.062, 0.058, 0.050), (0, 25, 0)), S.path([(0.120, 0.050, -0.090), (0.176, 0.034, -0.080), (0.196, 0.030, -0.036), (0.196, 0.030, -0.020)], [0.040, 0.021, 0.017, 0.020])]
    f = S.blend(0.010, S.blend(0.016, body, head, *legs, tail), *ears)
    points = np.array([[0.140, 0.080, 0.045], [0.110, 0.030, 0.170], [0.196, 0.028, -0.025], [0.075, 0.150, 0.075], [0.055, 0.150, 0.125]])      # red, darker down her back; tan at her muzzle, her brows and her paws
    room.add('domus-coat', S.mould(f, 0.0078, 3600, None, 'skin', lambda P: np.clip(0.52 - 4.0 * np.clip(P[:, 1] - 0.05, 0, 0.09) + 0.75 * sum(np.exp(-((P - q) ** 2).sum(axis=1) * w) for q, w in zip(points, (420, 420, 420, 4500, 4500))) - 0.15 * np.exp(-((P[:, 0] - 0.0) / 0.03) ** 2) * (P[:, 2] > 0.17), 0, 1)), M, soft=True)
    room.add('soot', [geo(tube([(0.070 + 0.010 * s, 0.147, 0.112 + 0.034 * s), (0.084 + 0.010 * s, 0.139, 0.102 + 0.036 * s), (0.096 + 0.008 * s, 0.135, 0.090 + 0.031 * s)], 0.0038, 5)) for s in (-1, 1)], M)      # her eyes, shut
    room.add('soot', [geo(ball(0.0125, (0.161, 0.100, 0.031), 1, (0.9, 0.8, 1.1)))], M)
    room.add('domus-red', geo(tube([(0.004 + 0.050 * math.cos(t) * 0.6, 0.090 + 0.052 * math.sin(t), 0.142 - 0.030 * math.cos(t)) for t in np.linspace(0, TAU, 15)], 0.0075, 6)), M)


def whelp(M):
    """Who sleeps there after hours: a young dragon in the same ring, a wing folded over its back, the point of its tail by its nose."""
    back = S.curve([(0.150, 0.075, -0.060), (0.070, 0.085, -0.150), (-0.070, 0.090, -0.145), (-0.155, 0.088, -0.045), (-0.140, 0.086, 0.075), (-0.045, 0.092, 0.140)], 8)
    fat = S.along([0.050, 0.070, 0.078, 0.074, 0.060, 0.044], len(back))
    head = S.blend(0.014, S.ell((0.028, 0.112, 0.138), (0.050, 0.042, 0.044)), S.path([(0.055, 0.100, 0.124), (0.100, 0.088, 0.094), (0.134, 0.082, 0.068)], [0.034, 0.027, 0.023]),
                   *[S.ell((0.138 + 0.006 * s, 0.100, 0.066 + 0.012 * s), (0.010, 0.008, 0.010)) for s in (-1, 1)], *[S.path([(0.045 + 0.010 * s, 0.140, 0.130 + 0.030 * s), (0.078 + 0.010 * s, 0.128, 0.108 + 0.026 * s)], [0.013, 0.010]) for s in (-1, 1)])
    tail = S.path([(0.150, 0.070, -0.070), (0.212, 0.052, -0.015), (0.204, 0.046, 0.060), (0.160, 0.050, 0.128)], [0.036, 0.022, 0.014, 0.008])
    wing = S.blend(0.006, S.ell((-0.085, 0.158, -0.085), (0.105, 0.012, 0.060), (0, 38, 8)), *[S.path([(-0.150, 0.152, -0.010), (-0.080 + 0.045 * k, 0.176 - 0.010 * k, -0.085 - 0.022 * k), (0.030 + 0.012 * k, 0.158 - 0.012 * k, -0.150 + 0.030 * k)], [0.013, 0.010, 0.004]) for k in range(3)])
    leg = S.path([(-0.030, 0.050, 0.150), (0.030, 0.030, 0.190), (0.090, 0.026, 0.172)], [0.030, 0.020, 0.018])
    room.add('hide', S.mould(S.blend(0.008, S.blend(0.018, S.path(back, fat), head, tail, leg), wing), 0.0080, 2330, None, 'skin', lambda P: np.clip(0.2 + 5.0 * (P[:, 1] - 0.05), 0, 1)), M, soft=True)
    room.add('horn', [geo(tube([(0.018 + 0.008 * s, 0.146, 0.142 + 0.026 * s), (-0.012 + 0.010 * s, 0.176, 0.160 + 0.036 * s), (-0.050 + 0.010 * s, 0.186, 0.176 + 0.040 * s)], [0.0095, 0.0070, 0.0015], 7)) for s in (-1, 1)], M, tone=0.6)
    room.add('horn', [geo(lathe([(0.011, 0.0), (0.0, 0.026)], 5)).xf(shift(p[0], p[1] + 0.92 * r, p[2])) for p, r in list(zip(back, fat))[20:36:3]], M, tone=0.3)
    room.add('soot', [geo(tube([(0.072 + 0.010 * s, 0.121, 0.120 + 0.033 * s), (0.084 + 0.010 * s, 0.113, 0.111 + 0.033 * s), (0.096 + 0.008 * s, 0.112, 0.102 + 0.029 * s)], 0.0026, 5)) for s in (-1, 1)], M)      # its eyes, shut


# -- the red box

def red_box():
    M = at(-5.12, 0, 107.62, 270)                                # x along the wall to the south, z into the room
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **k)
    H = 0.84
    put('walnut', block(-0.32, 0.32, H - 0.035, H, -0.28, 0.24, bevel=0.010), grain='x', dice=0.2)
    put('walnut', [block(-0.29, 0.29, H - 0.13, H - 0.035, 0.19, 0.21, bevel=0.005), *[block(s * 0.28 - 0.010, s * 0.28 + 0.010, H - 0.13, H - 0.035, -0.25, 0.20, bevel=0.004) for s in (-1, 1)]], grain='x')
    for sx in (-1, 1):
        for sz in (-0.24, 0.19):
            put('walnut', post(H - 0.035, 0.032), shift(sx * 0.27, 0, sz))
    put('walnut', block(-0.28, 0.28, 0.17, 0.195, -0.25, 0.20, bevel=0.006), grain='x', dice=0.3)
    for k, (w, mat) in enumerate(((0.21, 'domus-wool'), (0.20, HARD), (0.205, 'domus-wool'))):      # clean cloths, folded
        put(mat, loft([[(x, 0.197 + 0.046 * k + y, z) for y, z in ((0, -0.15), (0.0, 0.14), (0.010, 0.158), (0.030, 0.158), (0.042, 0.14), (0.042, -0.15))] for x in np.linspace(-w, w, 9)]))
    # The box itself: red, its corners shod, a white mark on it one can find in the dark; a handle for one hand.
    w, d, h = 0.235, 0.165, 0.175
    B = shift(0, H, -0.02)
    walls_ = [block(-w, w, 0, h, d - 0.014, d, bevel=0.004), block(-w, w, 0, h, -d, -d + 0.014, bevel=0.004), block(-w, -w + 0.014, 0, h, -d + 0.014, d - 0.014, bevel=0), block(w - 0.014, w, 0, h, -d + 0.014, d - 0.014, bevel=0), block(-w + 0.014, w - 0.014, 0, 0.012, -d + 0.014, d - 0.014, bevel=0)]
    put('domus-red', walls_, B, grain='x', dice=0.12)
    put('bronze', [block(*sorted((sx * (w + 0.003), sx * (w - 0.034))), y0, y1, *sorted((d - 0.010, d + 0.003)), bevel=0) for sx in (-1, 1) for y0, y1 in ((-0.001, 0.034), (h - 0.034, h))] + [block(*sorted((sx * (w + 0.003), sx * (w - 0.010))), y0, y1, d - 0.036, d - 0.0095, bevel=0.0015) for sx in (-1, 1) for y0, y1 in ((-0.001, 0.034), (h - 0.034, h))], B, lit_at=(-0.30, 0.10, 0))
    put('domus-cream', [block(-0.018, 0.018, 0.045, 0.135, d, d + 0.004, bevel=0.0012), block(-0.045, 0.045, 0.072, 0.108, d, d + 0.0036, bevel=0.0012)], B, lit_at=(-0.30, 0.10, 0))      # lit a little before it, or their shade smears over the box
    room.pivot('boxlid', spot(M @ B, 0, h, -d))
    L = B @ shift(0, h, 0)
    lid = lambda mat, g, **k: room.add(mat, g, M @ L, to='boxlid', lit_at=(0, 0.004, 0) if mat == 'domus-red' else (-0.30, 0.25, 0), **k)      # noqa: E731
    lid('domus-red', [block(-w - 0.006, w + 0.006, 0.001, 0.036, -d - 0.004, d + 0.006, bevel=0.007)], grain='x', dice=0.12)
    lid('bronze', [block(*sorted((sx * (w + 0.009), sx * (w - 0.030))), 0.000, 0.039, *sorted((sz * (d + 0.009), sz * (d - 0.030))), bevel=0) for sx in (-1, 1) for sz in (-1, 1)])
    lid('bronze', [tube([(-0.074, 0.034, 0), (-0.072, 0.054, 0), (-0.056, 0.070, 0), (-0.020, 0.077, 0), (0.020, 0.077, 0), (0.056, 0.070, 0), (0.072, 0.054, 0), (0.074, 0.034, 0)], [0.0060, 0.0060, 0.0065, 0.0085, 0.0085, 0.0065, 0.0060, 0.0060], 7), geo(tkit.box(0.050, 0.030, 0.007, (0, 0.010, d + 0.0095), bevel=0.003))])
    room.add('paper', block(-w + 0.012, w - 0.012, -0.003, 0.001, -d + 0.012, d - 0.012, bevel=0), M @ L, to='boxlid', tone=0.8, lit_at=(0, 0.35, 0.10))      # its inside, where the first word is
    room.spot('word', spot(M @ L, 0, -0.0038, 0.0))
    for k in range(3):                                          # three steps, each on a tablet of its own: they stand up one after another
        G = B @ shift(-0.142 + 0.142 * k, 0.030, 0.082)
        room.pivot('step%d' % k, spot(M @ G))
        room.add('domus-cream', block(-0.064, 0.064, 0, 0.150, -0.006, 0.006, bevel=0.003), M @ G, to='step%d' % k, lit_at=(-0.34, 0.34, 0), tone=0.7)
        room.add('bronze', block(-0.064, 0.064, 0.146, 0.153, -0.007, 0.007, bevel=0.002), M @ G, to='step%d' % k, lit_at=(-0.34, 0.34, 0))
    put('walnut', [block(-w + 0.014, w - 0.014, h - 0.050, h - 0.026, z, z + 0.010, bevel=0) for z in (0.060, 0.094)], B, lit_at=(-0.34, 0.24, 0))      # the rack they stand up in
    room.spot('glow', spot(M @ B, 0, 0.12, 0.05))
    # On the wall over it, what the four questions are; and by it a bell-lamp that is never put out.
    oil(M @ place(0.262, H, 0.02, 90), 0.8 if DAY else 1.2, 0.85, lift=0.16)


def corners():
    # North-west: a low table where somebody has been building, and a stool.
    q = rng('blocks')
    if not DAY:
        night_cap(at(X0 + 0.22, 1.36, Z0 + 0.20, 45))
    M = at(-11.86, 0, 107.0)
    room.add('oak', lathe([(0, 0.385), (0.40, 0.385), (0.43, 0.392), (0.428, 0.418), (0, 0.418)], 28), M, grain='x', dice=0.3)
    for a in (0.8, 2.4, 3.9, 5.5):
        room.add('oak', tube([(0.27 * math.cos(a), 0.385, 0.27 * math.sin(a)), (0.36 * math.cos(a), 0, 0.36 * math.sin(a))], [0.026, 0.017], 11), M)
    paints = ('domus-red', 'domus-blue', 'domus-cream', 'domus-green', 'domus-puff')
    for k, (x, y, z, yaw) in enumerate(((-0.10, 0.418, -0.06, 8), (-0.04, 0.418, 0.02, -14), (-0.16, 0.418, 0.02, 25), (-0.09, 0.482, -0.02, 30), (-0.10, 0.546, -0.02, 4), (-0.095, 0.610, -0.025, 41), (0.20, 0.418, 0.18, 20), (0.05, 0.418, 0.26, 60))):
        room.add(paints[k % 5], geo(tkit.box(0.062, 0.062, 0.062, (0, 0.031, 0), bevel=0.007)), M @ place(x, y, z, yaw), tone=q.random())
        room.add('domus-cream' if k % 5 != 2 else 'domus-red', geo(turn(lathe([(0, 0.0008), (0.017, 0.0008)], 12), 'x', 90)), M @ place(x, y + 0.031, z, yaw) @ shift(0, 0, 0.0312))
    H = M @ place(0.18, 0.418, -0.10, 52)                        # a wooden dog on wheels, a string to pull it by
    room.add('deal', S.mould(S.blend(0.012, S.path([(-0.085, 0.095, 0), (0.0, 0.092, 0), (0.075, 0.098, 0)], [0.031, 0.029, 0.031]), S.ell((0.115, 0.140, 0), (0.030, 0.026, 0.024)), S.path([(0.130, 0.134, 0), (0.168, 0.124, 0)], [0.018, 0.012]), S.path([(0.085, 0.105, 0), (0.108, 0.130, 0)], [0.026, 0.022]), S.both(S.path([(0.102, 0.158, 0.018), (0.098, 0.118, 0.030)], [0.011, 0.014])), S.path([(-0.108, 0.105, 0), (-0.150, 0.150, 0)], [0.011, 0.006])), 0.0070, 340), H, tone=0.4)
    for x in (-0.070, 0.070):
        room.add('ironworn', tube([(x, 0.034, -0.050), (x, 0.034, 0.050)], 0.0042, 6), H)
        room.add('deal', block(x - 0.011, x + 0.011, 0.034, 0.080, -0.012, 0.012, bevel=0.003), H)
        room.add('domus-red', [geo(turn(cylinder(0.034, 0.013, (0, 0, 0), 16, 0), 'x', 90)).xf(shift(x, 0.034, s * 0.050)) for s in (-1, 1)], H)
    # A step by the dresser: she wants to help.
    G = at(-6.80, 0, 106.76)
    for y, z0, z1 in ((0.17, -0.02, 0.20), (0.34, -0.20, 0.03)):
        room.add('domus-green', block(-0.20, 0.20, y - 0.024, y, z0, z1, bevel=0.007), G, grain='x', dice=0.2)
    for s in (-1, 1):
        room.add('domus-green', prism([(-0.19, 0), (-0.10, 0), (0.0, 0.05), (0.09, 0.0), (0.185, 0), (0.185, 0.146), (0.0, 0.146), (0.0, 0.316), (-0.19, 0.316)], s * 0.165 - 0.011, s * 0.165 + 0.011, 'x', bevel=0.004), G)
    cradle(at(-11.80, 0, 114.05, 90))
    # Coats on the east wall over the leaves' heads, and a broom behind the box.
    B = at(-12.22, 0, 112.98, 106)
    room.add('oak', tube([(0, 0.24, 0), (0.0, 1.42, -0.02)], [0.013, 0.011], 9), B)
    room.add('straw', geo(loft([[(sx * w, y, sz * 0.030 * (0.6 + 4 * w)) for sx, sz in [(math.cos(a), math.sin(a)) for a in (TAU * i / 16 for i in range(16))]] for y, w in ((0.0, 0.110), (0.14, 0.085), (0.24, 0.036), (0.30, 0.022))])), B)
    room.add('domus-red', [geo(ring(0.040, 0.0045, 18, 5, 0.75)).xf(shift(0, 0.235, 0)), geo(ring(0.062, 0.0045, 20, 5, 0.70)).xf(shift(0, 0.185, 0))], B)


def cradle(M):
    """A white one: turned posts, spindles, a quilt turned back, a night light on its shelf that stays on."""
    L, W = 0.38, 0.25
    for sx in (-1, 1):
        for sz in (-1, 1):
            room.add('domus-cream', post(0.80, 0.026), M @ shift(sx * L, 0, sz * W))
            room.add('gilt', geo(ball(0.021, (0, 0.815, 0), 1)), M @ shift(sx * L, 0, sz * W))
        room.add('domus-cream', [block(sx * L - 0.011, sx * L + 0.011, y0, y1, -W + 0.02, W - 0.02, bevel=0.004) for y0, y1 in ((0.25, 0.31), (0.70, 0.74))], M, grain='z')
        room.add('domus-cream', [tube([(sx * L, 0.31, z), (sx * L, 0.70, z)], 0.0080, 6, caps=False) for z in np.linspace(-W + 0.07, W - 0.07, 4)], M)
    for sz in (-1, 1):
        room.add('domus-cream', [block(-L + 0.02, L - 0.02, y0, y1, sz * W - 0.011, sz * W + 0.011, bevel=0.004) for y0, y1 in ((0.25, 0.31), (0.70, 0.74))], M, grain='x')
        room.add('domus-cream', [tube([(x, 0.31, sz * W), (x, 0.70, sz * W)], 0.0080, 6, caps=False) for x in np.linspace(-L + 0.07, L - 0.07, 8)], M)
    room.add('domus-wool', block(-L + 0.012, L - 0.012, 0.33, 0.398, -W + 0.012, W - 0.012, bevel=0.016), M, dice=0.16)
    over = [(-0.045, 0.404, 0.0), (-0.050, 0.416, 0.0), (0.02, 0.418, 0.0), (0.12, 0.424, 0.0), (0.24, 0.420, 0.0), (L - 0.016, 0.410, 0.0)]      # its cover, tucked in all round, and its edge turned down
    room.add(HARD if DAY else 'cloth', geo(loft([[(x + 0.006 * math.sin(9 * z), y + 0.007 * math.sin(17 * z + 5 * x) * (abs(z) < W - 0.05) - 0.03 * (abs(z) > W - 0.02), z) for z in np.linspace(-W + 0.013, W - 0.013, 13)] for x, y, _ in over], caps=False, ring_closed=False)), M)
    room.add('domus-wool', geo(loft([[(x, y + 0.004 * math.sin(13 * z), z) for x, y in ((-0.062, 0.412), (-0.058, 0.426), (-0.010, 0.429), (0.012, 0.424))] for z in np.linspace(-W + 0.016, W - 0.016, 9)], caps=False, ring_closed=False)), M)
    soft = [(0.35, 0.0), (0.80, 0.004), (1.0, 0.026), (0.93, 0.046), (0.60, 0.060), (0.0, 0.064)]
    room.add('domus-wool', geo(loft([[(-0.235 + 0.092 * k * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)), 0.396 + y, 0.170 * k * math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t))) for t in (TAU * (i + 0.5) / 20 for i in range(20))] for k, y in soft], caps=False)), M, tone=0.8)
    A = shift(-L, 0.0, -W)
    room.add('bronze', tube([(0, 0.80, 0), (0.0, 1.20, 0.0), (0.09, 1.36, 0.07), (0.26, 1.40, 0.16)], 0.0060, 7), M @ A)
    P = M @ A @ shift(0.26, 1.395, 0.16)
    room.pivot('stars', spot(P))
    room.add('bronze', [tube([(-0.13, 0, 0), (0.13, 0, 0)], 0.0035, 6), tube([(0, 0, -0.13), (0, 0, 0.13)], 0.0035, 6)], P, to='stars')
    for k, (x, z) in enumerate(((-0.13, 0), (0.13, 0), (0, -0.13), (0, 0.13), (0, 0))):
        drop = 0.10 + 0.05 * (k % 3)
        room.add('rope', tube([(x, 0, z), (x, -drop, z)], 0.0016, 4), P, to='stars')
        shape = [((0.036 if j % 2 == 0 else 0.015) * math.sin(TAU * j / 10), (0.036 if j % 2 == 0 else 0.015) * math.cos(TAU * j / 10)) for j in range(10)]
        room.add('gilt' if k % 2 == 0 else 'domus-blue', geo(prism(shape, -0.004, 0.004, 'z', 0)), P @ place(x, -drop - 0.034, z, 40 * k), to='stars')
    # The night light: on a shelf over it.
    G = at(-11.80, 1.50, Z1, 180)
    room.add('walnut', [block(-0.22, 0.22, 0, 0.022, 0, 0.15, bevel=0.006), *[prism([(0, 0), (0.12, 0), (0.02, -0.11), (0, -0.12)], s * 0.15 - 0.010, s * 0.15 + 0.010, 'x', bevel=0.003) for s in (-1, 1)]], G, grain='x')
    moon = [(t, 0.002 + 0.019 * math.sin(math.pi * k / 14) ** 0.8) for k, t in enumerate(np.linspace(0.75, 5.35, 15))]
    room.add('gem', geo(loft([[((0.046 + u * w) * math.cos(t), (0.046 + u * w) * math.sin(t), v * 0.7 * w) for u, v in ((1, 0), (0.3, 1), (-0.8, 0), (0.3, -1))] for t, w in moon])), G @ shift(0.02, 0.086, 0.075), tone=0.9)
    room.add('glaze', jug(0.13, 0.042, 0.020, 0.026, 14), G @ shift(-0.13, 0.022, 0.07), tone=0.6)
    room.point(LAMP, spot(G, 0.02, 0.10, 0.16), 5 if DAY else 12, 0.03)


def portrait():
    """By the wheel, on a pillar: a daughter of another house, two thousand years ago. Her face is the museum's scan of a real one (scan.py, ../SOURCES.md)."""
    M = at(-12.24, 0, 107.96, 90)
    put = lambda mat, g, **k: room.add(mat, g, M, **k)      # noqa: E731
    square = lambda rows: loft([[(sx * w, y, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in rows])      # noqa: E731
    put('stone', tkit.bev(square([(0.0, 0.158), (0.085, 0.158)]), 0.005), grain='x', dice=0.2)
    put('stone', square([(0.085, 0.150), (0.105, 0.152), (0.120, 0.146), (0.132, 0.130), (0.140, 0.126)]), grain='x')
    put('stone', tkit.kit.dice(tkit.to_bm(geo(square([(0.140, 0.124), (0.985, 0.116)]))), 0.16), grain='x')
    put('stone', square([(0.985, 0.120), (0.996, 0.121), (1.008, 0.127), (1.022, 0.143), (1.030, 0.150), (1.058, 0.152)]), grain='x')
    put('stone', tkit.kit.dice(tkit.to_bm(geo(square([(1.058, 0.152), (1.0605, 0.150), (1.0615, 0.075), (1.0615, 0.002)]))), 0.06), grain='x')
    put('stone', tkit.bev(square([(1.060, 0.100), (1.088, 0.100)]), 0.004), grain='x', dice=0.06)
    G = at(-12.24, 1.088, 107.96, GAZE)
    room.pivot('bust', spot(G))
    room.add('statuary', cast('minatia-polla'), G, to='bust')
    room.close = ['bust']
    room.spot('name', spot(M, 0, 0.80, 0.1205))


def lamps():
    for p, watts in FLAMES:
        room.point(LAMP, p, watts * (6 if DAY else 20), 0.02)
    room.spot('flames', LIT)
    room.spot('labels', LABELS)


fabric()
if not DAY:
    roots()
day()
under_the_wheel()
dresser()
table()
lantern()
hearth()
dogs()
red_box()
corners()
portrait()
lamps()
room.write(FOLDER)
