# The odeon's players' house, inside (rooms.py 'odeon'): one long room under a falling roof with a picture on its far wall. What it is about is an app for
# a television worked from a couch with a remote: so there is a couch ten feet from the picture, one large button on a stand beside it, masks to say who is
# watching, a board of plays with a white ring that goes from one to the next, a code to hold a glass to, and on the wall by the picture the five old ways to a
# movie that the one button came instead of. By Office hours a slot in the roof lets the sun on to a mirror, which throws it through painted glass; after hours
# the same glass turns in a magic lantern that a cat minds.
#
#   blender --background --python odeon.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the room's own floor (rooms.py floor); src/world/village/interiors/plan.js has the same stands as
# solids. The door is to the south: Z1 is the front, Z0 the wall the picture is on, X1 the odeon's, where the roof is high. What is written, the picture, its
# beam, the plays on their cards and the flames are the site's (odeon.js).
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import sculpt as S                                            # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, geo, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors import faces                                   # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import KEPT, cast                         # noqa: E402
from interiors.shapes import lamp, ring, sheet, strip         # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['odeon']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID, HALF, HEAD = DOOR['mid'], DOOR['w'] / 2, DOOR['spring']
LOW, FALL = 3.02, 0.268                                   # the ceiling at the west wall, and how much it rises a metre toward the odeon's
SCREEN, WIDE, HIGH = (35.0, 1.80, Z0 + 0.27), 2.84, 1.60  # the picture: its middle, its size
HOLE = (33.46, 34.10, 14.27, 15.27)                       # the slot in the roof: x, x, z, z
LANTERN = (33.42, 14.10)
AXIS = 1.66                  # the height its beam starts at
SUN = (0.167, 0.872, 0.460)  # toward it, src/world/sky.js sunDir(11)
SHOWN, LAMP, SKY = 0, 1, 2   # the light map's three: the picture's own light; the sun in the slot and the lamps; the door
HERM = 15.79                 # where along the west wall the two poets stand
WOOD, DARK = ('walnut', 'walnutdark') if DAY else ('walnutdark', 'oakdark')
CLOTH, SEAT = ('odeonvelvet', 'odeoncrimson') if DAY else ('odeonvelvet', 'odeoncrimson')
LIT = []
room = Room('odeon', MODE)


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('odeon', name))


def spot(M, x=0.0, y=0.0, z=0.0):
    return tuple(float(v) for v in (M @ np.array([x, y, z, 1.0]))[:3])


def ways(M):
    """A frame's middle, its right and its up, as the site's code asks for them to lay a picture or writing on."""
    return [*spot(M), *(float(v) for v in M[:3, 0]), *(float(v) for v in M[:3, 1])]


def put_in(M):
    return lambda mat, g, N=np.eye(4), **k: room.add(mat, g, M @ N, **k)


def upright(bm):
    """Turned about y, now about z: what is set on a wall."""
    return geo(turn(bm, 'x', 90))


def sleek(shape):
    """A small round thing in few faces, shaded as if it had many: one normal a corner, however sharply its faces meet."""
    g = geo(shape)
    T = g.L.reshape(-1, 3)
    F = np.cross(g.V[T[:, 1]] - g.V[T[:, 0]], g.V[T[:, 2]] - g.V[T[:, 0]])
    N = np.zeros_like(g.V)
    for k in range(3):
        np.add.at(N, T[:, k], F)
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    return S.Skin(g.V, T, N[T].reshape(-1, 3), np.full(T.size, 0.5), None, 'plain')


def lid(x):
    return LOW + FALL * (x - X0)


def framed(M, w, h, mat=None, t=0.050, d=0.040, **k):
    """Four mitred bars round an opening w by h, its middle at M's origin, standing d out of the wall."""
    out = []
    for s in (-1, 1):
        out.append(prism([(s * w / 2, -h / 2), (s * (w / 2 + t), -h / 2 - t), (s * (w / 2 + t), h / 2 + t), (s * w / 2, h / 2)][::s], 0, d, 'z', bevel=0.006))
        out.append(prism([(-w / 2, s * h / 2), (w / 2, s * h / 2), (w / 2 + t, s * (h / 2 + t)), (-w / 2 - t, s * (h / 2 + t))][::s], 0, d, 'z', bevel=0.006))
    room.add(mat or WOOD, out[0::2], M, grain='y', **k)
    room.add(mat or WOOD, out[1::2], M, grain='x', **k)


def bead(M, w, h, mat='gilt', r=0.0045, **k):
    """A thin line of gilt round a field."""
    room.add(mat, [block(-w / 2, w / 2, s * h / 2 - r, s * h / 2 + r, 0, r * 1.6, bevel=0) for s in (-1, 1)] + [block(s * w / 2 - r, s * w / 2 + r, -h / 2, h / 2, 0, r * 1.6, bevel=0) for s in (-1, 1)], M, **k)


def fields(M, x0, x1, y0, y1, z, n, mat, field):
    """A front of n framed fields between x0 and x1: stiles and rails, a sunk field in each with splayed edges, a gilt bead."""
    put = put_in(M)
    w, r = (x1 - x0) / n, 0.052
    put(mat, [block(x0, x1, y, y + r, z - 0.02, z, bevel=0.004) for y in (y0, y1 - r)], grain='x', dice=0.45)
    put(mat, [block(x0 + w * k - (r / 2 if 0 < k < n else 0) - (r if k == n else 0), x0 + w * k + (r / 2 if 0 < k < n else 0) + (r if k == 0 else 0), y0 + r, y1 - r, z - 0.02, z, bevel=0.004) for k in range(n + 1)], dice=0.45)
    for k in range(n):
        a, b = x0 + w * k + (r if k == 0 else r / 2), x0 + w * (k + 1) - (r if k == n - 1 else r / 2)
        c, d = y0 + r, y1 - r
        put(field, geo(loft([[(a + q, c + q, u), (b - q, c + q, u), (b - q, d - q, u), (a + q, d - q, u)] for q, u in ((0.0, z - 0.020), (0.012, z - 0.018), (0.045, z - 0.006), (0.050, z - 0.005))])), dice=0.3)
        bead(M @ shift((a + b) / 2, (c + d) / 2, z - 0.005), b - a - 0.13, d - c - 0.13, 'gilt', 0.0036)


def plate(M, w, h, mat='odeonblack', edge='odeonbrass', d=0.010):
    """A small plate for a word or two, screwed on at its ends."""
    room.add(mat, block(-w / 2, w / 2, -h / 2, h / 2, 0, d, bevel=0.002), M, dice=0.3)
    bead(M @ shift(0, 0, d), w - 0.012, h - 0.012, edge, 0.0022)


def over(M, w, y, out, watts, down=0.75):
    """A lamp made to light what hangs under it: a brass trough on two arms."""
    put = put_in(M @ shift(0, y, 0))
    put('odeonbrass', geo(loft([[(x, 0.030 * math.cos(a), out + 0.034 * math.sin(a)) for a in np.linspace(-1.75, 1.75, 9)] + [(x, 0.025 * math.cos(a), out + 0.029 * math.sin(a)) for a in np.linspace(1.75, -1.75, 9)] for x in (-w / 2, w / 2)])))
    put('odeonbrass', [tube([(s * w * 0.32, -0.02, 0.0), (s * w * 0.32, 0.055, out * 0.35), (s * w * 0.32, 0.050, out * 0.8), (s * w * 0.32, 0.024, out)], 0.0065, 7) for s in (-1, 1)])
    put('odeonbrass', [upright(lathe([(0.0, 0.0), (0.024, 0.0), (0.020, 0.008), (0.0, 0.010)], 14)).xf(shift(s * w * 0.32, -0.02, 0)) for s in (-1, 1)])
    room.area(LAMP, spot(M, 0, y - 0.02, out), spot(M, 0, y - down, 0.05), w * 0.92, 0.05, watts)


def oil(M, watts, size=1.0):
    """A bronze lamp with a flame at its spout toward +x."""
    A = M @ np.diag([size, size, size, 1.0])
    bronze, nose = lamp()
    room.add('odeonbrass', bronze, A)
    LIT.extend(spot(A, nose[0], nose[1] - 0.050, nose[2]))
    room.point(LAMP, spot(A, nose[0], nose[1] + 0.03, nose[2]), watts, 0.022)


# -- the room itself

def fabric():
    a, b, c, d = HOLE
    room.add('odeonfloor', block(X0, X1, -0.05, 0.0, Z0, Z1 + 0.02, bevel=0), mapped=True, only=[(0, 1, 0)])
    room.add('odeonrug', block(34.22, 36.12, 0.0, 0.016, 12.75, 17.05, bevel=0), mapped=True, only=[(0, 1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)])
    room.add('odeonwall', block(X0 - 0.1, X0, 0, LOW, Z0, Z1, bevel=0), mapped=True, only=[(1, 0, 0)])
    room.add('odeonwall', block(X1 - 0.0035, X1 + 0.1, 0, lid(X1), Z0, Z1, bevel=0), mapped=True, only=[(-1, 0, 0)])      # a hair before X1: the odeon's own stone foot and imposts end on that very plane, and showed through it
    head = [(X1, lid(X1)), (X0, LOW)]
    room.add('odeonwall', sheet([(X0, 0), (X1, 0), *head], [], lambda u, v: (u, v, Z0), (0, 0, 1)), mapped=True)
    room.add('odeonwall', sheet([(X0, 0), (MID - HALF, 0), (MID - HALF, HEAD), (MID + HALF, HEAD), (MID + HALF, 0), (X1, 0), *head], [], lambda u, v: (u, v, Z1), (0, 0, -1)), mapped=True)
    room.add('odeonceiling', sheet([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], [[(a, c), (b, c), (b, d), (a, d)]], lambda u, v: (u, lid(u), v), (0, -1, 0)), mapped=True)
    # The slot in the roof: four sides up to the glass, a green frame round its mouth.
    up = 0.36
    for z, way in ((c, 1), (d, -1)):
        room.add('odeonenamel', sheet([(a, lid(a)), (b, lid(b)), (b, lid(b) + up), (a, lid(a) + up)], [], lambda u, v, z=z: (u, v, z), (0, 0, way)), mapped=True)
    for x, way in ((a, 1), (b, -1)):
        room.add('odeonenamel', sheet([(c, lid(x)), (d, lid(x)), (d, lid(x) + up), (c, lid(x) + up)], [], lambda u, v, x=x: (x, v, u), (way, 0, 0)), mapped=True)
    room.add('sky', sheet([(a - 0.1, c - 0.1), (b + 0.1, c - 0.1), (b + 0.1, d + 0.1), (a - 0.1, d + 0.1)], [], lambda u, v: (u, lid(u) + up + 0.01, v), (0, -1, 0)), ghost=True)
    for x in (a, b):
        room.add('odeonenamel', block(x - 0.035, x + 0.035, lid(x) - 0.075, lid(x) + 0.03, c - 0.07, d + 0.07, bevel=0.010), grain='z', dice=0.5)
    for z in (c, d):
        room.add('odeonenamel', loft([[(x, lid(x) + e, z + s * 0.035) for s, e in ((-1, -0.075), (1, -0.075), (1, 0.03), (-1, 0.03))] for x in (a - 0.03, b + 0.03)]), grain='x')
    room.add('iron', [tube([(x, lid(x) + up - 0.05, c), (x, lid(x) + up - 0.05, d)], 0.010, 6, caps=False) for x in np.linspace(a, b, 5)[1:-1]] + [tube([(a, lid(a) + up - 0.05, z), (b, lid(b) + up - 0.05, z)], 0.010, 6, caps=False) for z in np.linspace(c, d, 5)[1:-1]], soft=True)
    # Rafters down the slope, a gilt line on each side, a carved foot against the high wall.
    for z in (9.35, 10.55, 11.75, 12.95, 14.12, 15.42, 16.60, 17.62):
        for mat, w, y0, y1 in ((WOOD, 0.062, -0.155, 0.0), ('gilt', 0.0635, -0.122, -0.108)):
            room.add(mat, tkit.bev(loft([[(x, lid(x) + e, z + s * w) for s, e in ((-1, y0), (1, y0), (1, y1), (-1, y1))] for x in np.linspace(X0, X1, 6 if mat == WOOD else 2)]), 0.010 if mat == WOOD else 0.0), grain='x')
        knee = [(0.0, 0.0), (-0.34, -0.092), (-0.33, -0.13), (-0.22, -0.165), (-0.165, -0.24), (-0.085, -0.285), (-0.065, -0.39), (0.0, -0.43)]
        room.add(WOOD, prism(knee, -0.045, 0.045, 'z', bevel=0.007), shift(X1, lid(X1) - 0.153, z), grain='y')
    crown = [(0, 0), (0.02, 0), (0.045, 0.035), (0.070, 0.050), (0.075, 0.085), (0, 0.085)]
    foot = [(0, 0), (0.030, 0), (0.030, 0.12), (0.018, 0.15), (0, 0.16)]
    for p, q, s, y in (((X0, Z0), (X0, Z1), 1, LOW - 0.10), ((X1, Z0), (X1, Z1), -1, lid(X1) - 0.12)):
        room.add('gilt' if DAY else 'odeonbrass', geo(run_moulding(crown, p, q, s)).xf(shift(0, y, 0)), dice=1.0, grain='x')
    for p, q, s in (((X0, Z0), (X0, Z1), 1), ((X1, Z0), (X1, Z1), -1), ((X0, Z1), (MID - HALF - 0.14, Z1), 1), ((MID + HALF + 0.14, Z1), (X1, Z1), 1)):
        room.add(DARK, geo(run_moulding(foot, p, q, s)), dice=1.2, grain='x')
    # The way out: its casing, and a board over it.
    F = at(MID, 0, Z1, 180)
    for s in (-1, 1):
        room.add(WOOD, block(*sorted((s * (HALF - 0.004), s * (HALF + 0.13))), 0, HEAD, -0.02, 0.035, bevel=0.008), F, dice=0.6)
    room.add(WOOD, block(-HALF - 0.17, HALF + 0.17, HEAD, HEAD + 0.13, -0.02, 0.050, bevel=0.010), F, grain='x', dice=0.5)
    B = F @ shift(0, HEAD + 0.36, 0)
    room.add('odeonblack', block(-0.99, 0.99, -0.155, 0.155, 0.0, 0.022, bevel=0), B, grain='x', dice=0.25)
    framed(B, 1.98, 0.31, 'gilt', 0.026, 0.040)
    room.spot('overdoor', ways(B @ shift(0, 0, 0.024)))
    # Light: the picture's own, out into the room; the door's; the slot's.
    x, y, z = SCREEN
    room.area(SHOWN, (x, y, z + 0.06), (x, 1.2, z + 4.5), WIDE * 0.95, HIGH * 0.9, 150)
    room.area(SKY, (MID, 1.25, Z1 + 0.40), (MID, 0.5, Z1 - 3.4), 1.5, 2.2, 230 if DAY else 60)
    mid = ((a + b) / 2, lid((a + b) / 2) + up - 0.03, (c + d) / 2)
    if DAY:
        room.sun(LAMP, SUN, 11.0, 0.7)
        room.area(LAMP, mid, (mid[0], 0, mid[2]), 0.6, 0.9, 95)
        room.shade(block(X0 - 1.0, X1 + 1.0, 2.62, 2.66, Z1 + 0.05, Z1 + 1.6, bevel=0))      # the hood over the door
        for box in ((a - 3, a, c - 4, d + 4), (b, b + 4, c - 4, d + 4), (a, b, c - 4, c), (a, b, d, d + 4)):
            room.shade(sheet([(box[0], box[2]), (box[1], box[2]), (box[1], box[3]), (box[0], box[3])], [], lambda u, v: (u, lid(u) + up + 0.02, v), (0, 1, 0)))
    else:
        room.area(SKY, mid, (mid[0], 0, mid[2]), 0.6, 0.9, 40)
    room.point(SKY, (mid[0], mid[1] - 0.16, mid[2]), 2.6 if DAY else 1.2, 0.08)        # what the sky gives the four sides of the slot
    room.outside = [(MID, 1.6, Z1 + 0.6), (MID + 0.4, 1.6, Z1 + 1.6), (MID - 0.3, 1.6, Z1 + 2.8), *[(mid[0] + e, 1.6, mid[2] + f) for e, f in ((0.45, -1.0), (0.45, 1.0), (1.0, 0.0), (0.5, 0.45), (0.1, -0.5))]]


# -- the end wall: the stage and its picture

def folds(x0, x1, y0, y1, n, tie=None, seed=0, deep=0.045, gather=0.45, side=1):
    """A hanging of cloth from y1 down to y0, in pleats. tie: the height it is drawn back at, toward side."""
    q = rng(('folds', seed))
    p, rows = [6 * q.random() for _ in range(3)], []
    for v in np.linspace(0, 1, 11):
        y = y1 + (y0 - y1) * v
        k = 0.0 if tie is None else math.exp(-((y - tie) / 0.42) ** 2) if y > tie else max(0.35, math.exp(-((y - tie) / 0.75) ** 2))
        row = []
        for j in range(n):
            u = j / (n - 1)
            x = x0 + (x1 - x0) * u
            edge = x1 if side > 0 else x0
            x = x + (edge - x) * gather * k * (1.0 if tie else 0.0)
            z = deep * (1 - 0.25 * k) * (0.72 * math.sin(TAU * u * (n - 1) / 6.0 + p[0] + 0.25 * math.sin(3 * v + p[1])) + 0.28 * math.sin(TAU * u * (n - 1) / 13.0 + p[2] + 1.4 * v)) * (0.55 + 0.45 * min(1.0, 3 * v))
            row.append((x, y, z))
        rows.append(row)
    V = np.array(rows).reshape(-1, 3)
    L = [i for r in range(10) for j in range(n - 1) for i in (r * n + j, (r + 1) * n + j, (r + 1) * n + j + 1, r * n + j + 1)]
    return tkit.Geo(V, np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64)), rows


def mask_of(kind, fewer=1.0):
    """The stage's own mask, cut as finely as it is on the stage, or in a share of its triangles."""
    from districts import east_stage
    whole = east_stage.mould
    east_stage.mould = lambda f, step, tris, *a, **k: whole(f, step, tris * fewer, *a, **{**k, 'eps': 0.012})      # its hair shades as locks, not as every curl
    try:
        return east_stage.mask(kind)
    finally:
        east_stage.mould = whole


def stage():
    M = at(35.0, 0, Z0)                                        # x to the east, as one faces it to the right; z out into the room
    put = put_in(M)
    w = X1 - X0
    top, front = 0.46, 0.62
    put(DARK, block(-w / 2, w / 2, 0, 0.07, 0, front - 0.03, bevel=0), only=[(0, 0, 1)])
    fields(M, -w / 2, w / 2, 0.07, top - 0.05, front, 7, WOOD, 'odeonenamel')
    put(WOOD, block(-w / 2, w / 2, top - 0.05, top, 0.0, front + 0.035, bevel=0.010), grain='x', dice=0.25)
    put('gilt', block(-w / 2, w / 2, top - 0.066, top - 0.052, front, front + 0.012, bevel=0), dice=0.6)
    # Two columns with a spiral of leaf round each, and what they carry.
    for s in (-1, 1):
        C = shift(s * 1.80, top, 0.40)
        put('gilt', lathe([(0, 0), (0.135, 0), (0.135, 0.035), (0.112, 0.045), (0.122, 0.070), (0.100, 0.085), (0.106, 0.105), (0.088, 0.120)], 30), C, soft=True)
        put('giallo' if DAY else 'verde', lathe([(0.084, 0.115), (0.087, 0.70), (0.083, 1.40), (0.074, 2.06)], 30), C, dice=0.4)
        put('gilt', tube([(0.089 * math.cos(s * 1.3 * TAU * t + 1), 0.095 + 1.955 * t, 0.089 * math.sin(s * 1.3 * TAU * t + 1)) for t in np.linspace(0, 1, 32)], 0.0085, 5), C)
        put('gilt', lathe([(0.078, 2.02), (0.090, 2.035), (0.078, 2.05), (0.085, 2.09), (0.118, 2.16), (0.112, 2.175), (0.135, 2.19), (0.135, 2.225), (0, 2.225)], 30), C, soft=True)
        put('gilt', [geo(loft([[(-ww, y, zz), (0, y, zz + 0.010), (ww, y, zz)] for y, ww, zz in ((2.05, 0.018, 0.080), (2.10, 0.024, 0.092), (2.15, 0.018, 0.118), (2.165, 0.004, 0.140))])).xf(rot('y', 45 * k)) for k in range(8)], C)
    E = shift(0, top + 2.225, 0)
    put('gilt', geo(loft([[(x, y, z) for z, y in ((0.0, 0.0), (0.52, 0.0), (0.52, 0.030), (0.50, 0.036), (0.50, 0.190), (0.525, 0.205), (0.545, 0.235), (0.575, 0.250), (0.575, 0.275), (0.0, 0.275))] for x in (-w / 2, w / 2)])), E, dice=0.5, only=[(0, 0, 1), (0, -1, 0)])
    put('odeonenamel' if DAY else 'odeonblack', block(-1.62, 1.62, 0.048, 0.178, 0.49, 0.506, bevel=0), E, dice=0.25)
    room.spot('motto', ways(M @ E @ shift(0, 0.113, 0.508)))
    put('gilt', [block(x - 0.018, x + 0.018, 0.196, 0.228, 0.505, 0.535, bevel=0) for x in np.linspace(-w / 2 + 0.05, w / 2 - 0.05, 29)], E, only=[(0, 0, 1), (0, -1, 0)])
    # The two masks over it, where the roof leaves them room, on a fan of leaf.
    for k, (x, y, kind, tilt) in enumerate(((0.92, 0.50, 'comic', 7), (1.36, 0.555, 'tragic', -7))):
        room.add('odeonmask', mask_of(kind, 0.95 if DAY else 0.62), M @ E @ shift(x, y, 0.42) @ rot('z', tilt) @ rot('x', 10) @ np.diag([1.02, 1.02, 1.02, 1.0]), lit_at=(0, 0, 0.05))
    put('gilt', [geo(loft([[(-ww, y, 0.004), (0, y, 0.014), (ww, y, 0.004)] for y, ww in ((0.10, 0.012), (0.30, 0.026), (0.42 + 0.03 * (k % 2), 0.002))])).xf(shift(1.14, 0.30, 0.34) @ rot('z', -78 + 19.5 * k)) for k in range(9)], E)
    # The picture's cloth in its gilt frame.
    P = M @ shift(0, SCREEN[1], SCREEN[2] - Z0)
    room.add('odeonivory', block(-WIDE / 2 - 0.02, WIDE / 2 + 0.02, -HIGH / 2 - 0.02, HIGH / 2 + 0.02, -0.06, -0.004, bevel=0), P, dice=0.4, only=[(0, 0, 1)])
    room.spot('screen', ways(P))
    prof = [(0.0, -0.03), (0.0, 0.018), (0.018, 0.030), (0.040, 0.028), (0.052, 0.050), (0.080, 0.056), (0.092, 0.036), (0.092, -0.03)]
    room.add('gilt', loft([[(sx * (WIDE / 2 + o), sy * (HIGH / 2 + o), z) for o, z in prof] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], loop=True), P, dice=0.6)
    room.add('gilt', [geo(ball(0.036, (sx * (WIDE / 2 + 0.045), sy * (HIGH / 2 + 0.045), 0.046), 1, (1, 1, 0.6))) for sx in (-1, 1) for sy in (-1, 1)], P, only=[(0, 0, 1)])
    # Curtains drawn back at either side, a fringed swag along the head.
    for s in (-1, 1):
        x0, x1 = sorted((s * 2.07, s * 1.42))
        cloth, rows = folds(x0, x1, top + 0.03, top + 2.23, 27, tie=1.45, seed=s, side=s)
        N = shift(0, 0, 0.245)
        put(CLOTH, cloth, N, tone=0.5, soft=True)
        hem = [(x, y - 0.004, z + 0.004) for x, y, z in rows[-1]]
        put('odeonbraid', geo(loft([[(x, y + 0.055, z + 0.004), (x, y, z + 0.009), (x, y - 0.018, z)] for x, y, z in hem])), N)
        cord = [(s * 2.05, 1.60, 0.0), (s * 1.93, 1.475, 0.075), (s * 1.83, 1.44, 0.070), (s * 1.76, 1.46, 0.0)]
        put('odeonbraid', tube(S.curve(cord, 5), 0.013, 8), N, soft=True)
        put('odeonbraid', lathe([(0, 0.0), (0.010, 0.0), (0.024, -0.030), (0.018, -0.055), (0.030, -0.065), (0.036, -0.20), (0, -0.20)], 16), N @ shift(s * 1.90, 1.455, 0.085))
    n, V = 61, []
    for v in np.linspace(0, 1, 6):
        for j in range(n):
            x = -1.94 + 3.88 * j / (n - 1)
            t = (x + 1.94) / 0.776 % 1.0
            drop = 0.055 + 0.110 * math.sin(math.pi * t) ** 0.8
            V.append((x, -drop * v, 0.505 + 0.030 * v * math.sin(math.pi * t) + 0.010 * math.sin(v * 9.0 + 1.5 * t) * math.sin(math.pi * t) + (0.010 * math.cos(40 * t) if t < 0.12 or t > 0.88 else 0.0) - 0.05 * v * v))
    L = [i for r in range(5) for j in range(n - 1) for i in (r * n + j, (r + 1) * n + j, (r + 1) * n + j + 1, r * n + j + 1)]
    put(CLOTH, tkit.Geo(np.array(V), np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64)), E, tone=0.7, soft=True)
    low = V[-n:]
    put('odeonbraid', geo(loft([[(x, y + 0.006, z + 0.005), (x, y - 0.012, z + 0.008), (x, y - 0.042, z + 0.002)] for x, y, z in low])), E)
    # Footlights along its lip, a scallop behind each.
    for k in range(7):
        x = -1.38 + 0.46 * k
        G = M @ shift(x + 0.010 * math.sin(7 * k), top, front - 0.075 + 0.006 * math.sin(4 * k + 1)) @ rot('y', 11 * math.sin(5 * k + 0.7))      # set down by hand
        room.add('odeonbrass', lathe([(0.036, 0), (0.030, 0.010), (0.034, 0.028), (0, 0.032)], 12), G, soft=True)
        fan = [(0.066 * math.sin(a), 0.010 + 0.082 * max(0.0, math.cos(a)) ** 0.5, -0.034 + 0.004 * math.cos(9 * a)) for a in np.linspace(-1.5, 1.5, 19)]
        room.add('odeonbrass', geo(loft([[(px, py, pz + e) for px, py, pz in fan] + [(0.0, 0.006, -0.026 + e)] for e in (0.0, 0.005)])), G)
        LIT.extend(spot(G, 0, 0.034, 0))
    room.area(LAMP, spot(M, 0, top + 0.07, front - 0.10), spot(M, 0, 1.6, 0.25), 2.8, 0.03, 9 if DAY else 16)


# -- the couch, and the button

def pillow(w, d, h, seed=0, n=28, tuft=True):
    """A stuffed cushion w by d, h thick, its foot at y = 0, its seams drawn in, buttoned in the middle."""
    rows = []
    for q, y in ((0.90, 0.0), (0.985, 0.10), (1.0, 0.38), (0.985, 0.50), (1.0, 0.62), (0.97, 0.86), (0.86, 0.97), (0.62, 1.03), (0.34, 1.04), (0.06, 1.02 if not tuft else 0.94)):
        rows.append([(q * w / 2 * math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a)), h * y + 0.006 * math.sin(3 * a + seed) * (y > 0.8), q * d / 2 * math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a))) for a in (TAU * j / n for j in range(n))])
    return geo(loft(rows))


def couch():
    M = at(34.66, 0, 11.75, 180)                                # its front looks to the picture: z to the north, x to the west
    put = put_in(M)
    leg = geo(lathe([(0, 0), (0.022, 0), (0.030, 0.012), (0.022, 0.030), (0.027, 0.050), (0.040, 0.105), (0.030, 0.130), (0.042, 0.142), (0.042, 0.175), (0, 0.175)], 12))
    for sx in (-1, 1):
        for sz in (-1, 1):
            put(WOOD, leg, shift(sx * 0.86, 0, sz * 0.36))
    put(WOOD, [block(-0.95, 0.95, 0.170, 0.262, z - 0.022, z + 0.022, bevel=0.008) for z in (0.41, -0.41)], grain='x', dice=0.3)
    put(WOOD, [block(s * 0.93 - 0.022, s * 0.93 + 0.022, 0.170, 0.262, -0.40, 0.40, bevel=0.008) for s in (-1, 1)], grain='z', dice=0.4)
    put('gilt', [block(-0.93, 0.93, 0.212, 0.220, s * 0.4325 - 0.0015, s * 0.4325 + 0.0015, bevel=0) for s in (-1, 1)], dice=0.5)
    put(SEAT, block(-0.92, 0.92, 0.255, 0.300, -0.40, 0.42, bevel=0.012), dice=0.3)
    for s in (-1, 1):                                             # two seat cushions
        put(SEAT, pillow(0.838, 0.68, 0.165, s, 28), shift(s * 0.4195, 0.292, 0.085), tone=0.55, soft=True)
        put('gilt', geo(ball(0.013, (s * 0.4195, 0.450, 0.085), 1, (1, 0.5, 1))))
    # The back: higher in its middle, buttoned before, a framed field behind, which is what one sees from the door.
    crest = lambda x: 0.86 + 0.085 * math.exp(-(x / 0.34) ** 2) - 0.05 * (abs(x) / 0.93) ** 6      # noqa: E731
    xs = np.linspace(-0.93, 0.93, 25)
    lean = lambda y: -0.335 - 0.13 * (y - 0.28)                   # noqa: E731
    front, back = [], []
    for v in np.linspace(0, 1, 9):
        fr, bk = [], []
        for x in xs:
            y = 0.28 + (crest(x) - 0.03 - 0.28) * v
            puff = 0.055 * (1 - (2 * v - 1) ** 4) * (1 - (abs(x) / 0.95) ** 8) - 0.022 * max(0.0, math.cos(x / 0.93 * math.pi * 3.5)) ** 3 * max(0.0, math.cos((v - 0.62) * math.pi * 1.9)) ** 3
            fr.append((x, y, lean(y) + 0.030 + puff))
            bk.append((x, y, lean(y) - 0.070))
        front.append(fr)
        back.append(bk)
    for grid, turned_, mat in ((front, False, SEAT), (back, True, SEAT)):
        n = len(xs)
        V = np.array(grid).reshape(-1, 3)
        L = [i for r in range(8) for j in range(n - 1) for i in ((r * n + j, r * n + j + 1, (r + 1) * n + j + 1, (r + 1) * n + j) if not turned_ else (r * n + j, (r + 1) * n + j, (r + 1) * n + j + 1, r * n + j + 1))]
        put(mat, tkit.Geo(V, np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64)), tone=0.45, soft=True)
    put('gilt', [geo(ball(0.011, (x, 0.28 + (crest(x) - 0.31) * 0.62, lean(0.62) + 0.048), 1, (1, 1, 0.6))) for x in (-0.531, 0.0, 0.531)])
    rail = [[(x, crest(x) + dy, lean(crest(x)) + dz) for dy, dz in ((-0.045, -0.082), (-0.012, -0.090), (0.018, -0.078), (0.030, -0.040), (0.030, 0.010), (0.014, 0.050), (-0.020, 0.058), (-0.045, 0.044))] for x in xs]
    put(WOOD, geo(loft(rail)), grain='x')
    put(WOOD, block(-0.93, 0.93, 0.262, 0.325, -0.425, -0.385, bevel=0.006), grain='x', dice=0.3)
    for s in (-1, 1):
        put(WOOD, geo(loft([[(s * (0.93 + dx), y, lean(y) + dz) for dx, dz in ((-0.050, -0.084), (0.010, -0.084), (0.010, 0.046), (-0.050, 0.046))] for y in (0.262, 0.50, 0.82)])))
    put('gilt', [sleek(ball(0.0062, (x, y, lean(y) - 0.0715), 0, (1, 1, 0.6))) for x, y in [(x, 0.345) for x in np.linspace(-0.85, 0.85, 17)] + [(x, crest(x) - 0.066) for x in np.linspace(-0.85, 0.85, 17)] + [(s * 0.862, y) for s in (-1, 1) for y in np.linspace(0.39, 0.76, 5)]], only=[(0, 0, 1)])
    put('gilt', geo(turn(lathe([(0.0, 0.020), (0.030, 0.018), (0.040, 0.006), (0.058, 0.012), (0.064, 0.0)], 26), 'x', -90)), shift(0, 0.905, lean(0.905) - 0.086))
    for s in (-1, 1):                                             # arms that roll outward, a rose on the end of each
        A = shift(s * 0.90, 0, 0)
        put(SEAT, geo(loft([[(s * (0.010 + 0.095 * math.cos(a)), 0.555 + 0.088 * math.sin(a), z) for a in (TAU * k / 28 for k in range(28))] for z in (-0.37, -0.28, -0.05, 0.18, 0.34, 0.405)])), A, soft=True)
        put(SEAT, block(-0.050, 0.055, 0.262, 0.52, -0.37, 0.395, bevel=0.012), A, dice=0.25)
        put(WOOD, geo(loft([[(s * 0.010 + r * math.cos(a), 0.555 + 0.93 * r * math.sin(a), z) for a in (TAU * k / 26 for k in range(26))] for r, z in ((0.0, 0.424), (0.060, 0.426), (0.090, 0.418), (0.099, 0.404))])), A)
        put(WOOD, block(-0.045, 0.058, 0.262, 0.50, 0.392, 0.415, bevel=0.007), A)
        put('gilt', [sleek(ball(0.017, (s * 0.010, 0.555, 0.430), 1, (1, 1, 0.55)))] + [sleek(ball(0.0135, (s * 0.010 + 0.036 * math.cos(a), 0.555 + 0.036 * math.sin(a), 0.427), 1, (1.25, 0.8, 0.5))) for a in (TAU * k / 6 for k in range(6))], A, only=[(0, 0, -1)])
    # Somebody has just been here: a pillow, a throw over the back, a dish of something.
    put('odeonvelvet' if DAY else 'odeonblue', pillow(0.40, 0.38, 0.15, 3, 20), shift(0.60, 0.50, -0.17) @ rot('x', 62) @ rot('y', 8), tone=0.6, soft=True)
    ridge = crest(-0.56) + 0.036                                  # a throw: from the seat up the front, over the rail, down behind, clear of the stuffing all the way
    line = [(0.471, -0.030), (0.471, -0.170), (0.512, lean(0.512) + 0.124), (0.62, lean(0.62) + 0.112), (0.74, lean(0.74) + 0.106), (0.84, lean(0.84) + 0.090), (ridge - 0.012, lean(0.88) + 0.066), (ridge + 0.004, lean(0.9) + 0.030), (ridge + 0.004, lean(0.9) - 0.030), (ridge - 0.014, lean(0.9) - 0.098), (0.83, lean(0.83) - 0.112), (0.72, lean(0.72) - 0.108), (0.60, lean(0.60) - 0.104), (0.46, lean(0.46) - 0.100)]
    fold = lambda u, k: (0.0075 * math.sin(19 * u + 0.35 * k) + 0.004 * math.sin(43 * u + k)) * (0.4 if 5 < k < 10 else 1.0)      # noqa: E731
    way = [(1.0, 0.0), (1.0, 0.1), (0.6, 0.8)] + [(0.0, 1.0)] * 3 + [(0.7, 0.7), (1.0, 0.2), (1.0, -0.2), (0.7, -0.7)] + [(0.0, -1.0)] * 4
    rise = lambda x, k: (crest(x) - crest(-0.56)) * (0, 0, 0, 0, 0.25, 0.7, 1, 1, 1, 1, 0.7, 0.25, 0, 0)[k]      # the rail climbs toward the middle, and the throw with it   # noqa: E731
    rows = [[(-0.56 + 0.42 * (u - 0.5) + 0.010 * math.sin(1.3 * k) + 0.0011 * max(0, 6 - k) ** 2 * (1 + 0.5 * u), y + rise(-0.56 + 0.42 * (u - 0.5), k) + n_[0] * (0.006 + fold(u, k)), z + n_[1] * (0.004 + fold(u, k))) for u in np.linspace(0, 1, 19)] for k, ((y, z), n_) in enumerate(zip(line, way))]
    put('domus-wool', geo(loft([r + [(x, y - 0.007 * n_[0], z - 0.007 * n_[1]) for x, y, z in r[::-1]] for r, n_ in zip(rows, way)])), tone=0.6, soft=True)
    for a, b, mat in ((0.20, 0.60, 'odeonvelvet' if DAY else 'odeonblue'), (0.74, 0.82, 'odeonbraid'), (12.12, 12.24, 'odeonbraid'), (12.40, 12.78, 'odeonvelvet' if DAY else 'odeonblue')):      # woven bands at its ends
        some = [[tuple((1 - t % 1) * np.array(p) + (t % 1) * np.array(q) + np.array([0, 0.0036 * way[int(t)][0], 0.0036 * way[int(t)][1]])) for p, q in zip(rows[int(t)], rows[int(t) + 1])] for t in (a, b)]
        put(mat, strip(*some, lambda mid, w_=way[int(a)]: (0, *w_)), tone=0.5)
    D = shift(-0.44, 0.466, 0.12)
    put('odeonivory', lathe([(0, 0.004), (0.045, 0.0), (0.050, 0.010), (0.088, 0.034), (0.105, 0.062), (0.099, 0.064), (0.080, 0.036), (0, 0.020)], 36), D, soft=True)
    q = rng('nuts')
    put('deal' if DAY else 'domus-puff', [sleek(ball(0.0125 + 0.003 * q.random(), (0.055 * math.sqrt(q.random()) * math.cos(a), 0.042 + 0.012 * q.random(), 0.055 * math.sqrt(q.random()) * math.sin(a)), 1, (1, 0.8, 1.25))) for a in (2.4 * k for k in range(18))], D, tone=0.6, only=[(0, 1, 0)])


def inlaid(corners, high, n=7, proud=0.0024):
    """A three-cornered piece let into a round top: it follows it, and stands a hair above it. high: how high the top is so far from its middle."""
    A, B, C = (np.array(c) for c in corners)
    at_, V = {}, []
    for i in range(n + 1):
        for j in range(n + 1 - i):
            x, z = A + (B - A) * i / n + (C - A) * j / n
            at_[i, j] = len(V)
            V.append((x, high(math.hypot(x, z)) + proud, z))
    T = [t for i in range(n) for j in range(n - i) for t in ([(at_[i, j], at_[i, j + 1], at_[i + 1, j])] + ([(at_[i + 1, j], at_[i, j + 1], at_[i + 1, j + 1])] if i + j < n - 1 else []))]
    V, T = np.array(V), np.array(T)
    N = V * [1, 0, 1] * 3.2 + [0, 0.35, 0]                        # as the dome under it looks
    N /= np.linalg.norm(N, axis=1)[:, None]
    if np.cross(V[T[0][1]] - V[T[0][0]], V[T[0][2]] - V[T[0][0]])[1] < 0:
        T = T[:, ::-1]
    top = S.Skin(V, T, N[T].reshape(-1, 3), np.full(T.size, 0.5), None, 'plain')
    rim = [at_[i, 0] for i in range(n)] + [at_[n - j, j] for j in range(n)] + [at_[0, n - j] for j in range(n)]
    return [top, geo(loft([V[rim].tolist(), (V[rim] * [1.02, 1, 1.02] - [0, 2 * proud, 0]).tolist()], caps=False))]


def button():
    """One large button on a stand, a white ring round it."""
    M = at(36.03, 0, 11.50, 8)
    put = put_in(M)
    put(WOOD, lathe([(0, 0), (0.150, 0), (0.170, 0.012), (0.168, 0.034), (0.140, 0.046), (0.120, 0.060), (0.060, 0.078), (0.038, 0.110), (0.030, 0.150), (0.046, 0.200), (0.052, 0.250), (0.036, 0.310), (0.026, 0.330), (0.026, 0.345), (0.034, 0.360), (0.0305, 0.495), (0.0270, 0.635), (0.024, 0.74), (0.036, 0.752), (0.036, 0.770), (0.028, 0.780), (0.050, 0.820), (0.075, 0.838), (0, 0.840)], 24), soft=True)
    put('odeonbrass', [lathe([(0.0262, 0.328), (0.037, 0.332), (0.037, 0.344), (0.0262, 0.348)], 26), lathe([(0.168, 0.014), (0.1725, 0.018), (0.1725, 0.026), (0.168, 0.030)], 36)])
    T = M @ shift(0, 0.865, 0) @ rot('x', 26)
    put = put_in(T)
    put(WOOD, lathe([(0, -0.030), (0.120, -0.030), (0.160, -0.016), (0.172, 0.004), (0.172, 0.030), (0.164, 0.042), (0, 0.042)], 36), soft=True)
    put('odeonbrass', lathe([(0.160, 0.040), (0.164, 0.050), (0.156, 0.056), (0.148, 0.050), (0.148, 0.040)], 36))
    put('odeonivory', lathe([(0.146, 0.040), (0.146, 0.052), (0.140, 0.058), (0.130, 0.058), (0.124, 0.052), (0.124, 0.040)], 36), tone=0.9)
    put('odeonblack', lathe([(0.124, 0.041), (0.100, 0.038), (0, 0.038)], 32))
    room.pivot('button', spot(T))
    own = dict(to='button', lit_at=(0, 0.03, 0))
    put('odeonenamel', lathe([(0.112, 0.036), (0.114, 0.066), (0.110, 0.078), (0.096, 0.090), (0.066, 0.100), (0.030, 0.105), (0, 0.106)], 36), tone=0.6, **own)
    put('odeonivory', inlaid([(-0.036, 0.058), (-0.036, -0.058), (0.064, 0.0)], lambda r: np.interp(r, (0, 0.030, 0.066, 0.096, 0.110), (0.106, 0.105, 0.100, 0.090, 0.078))), tone=0.9, soft=True, **own)
    room.spot('button', ways(T @ rot('x', -90)))
    P = M @ shift(0, 0.565, 0.036) @ rot('x', -4)
    plate(P, 0.118, 0.040)
    room.add('odeonbrass', [lathe([(0.0275, y - 0.007), (0.0345, y - 0.005), (0.0345, y + 0.005), (0.0275, y + 0.007)], 20) for y in (0.536, 0.594)] + [block(-0.006, 0.006, 0.536, 0.594, 0.026, 0.0365, bevel=0)], M)
    room.spot('press', ways(P @ shift(0, 0, 0.0108)))


# -- what throws the picture

def lantern():
    x, z = LANTERN
    yaw = math.degrees(math.atan2(SCREEN[0] - x, SCREEN[2] - z))
    M = at(x, 0, z, yaw)
    put = put_in(M)
    for k in range(3):                                            # three feet, a turned column, a table that turns on it
        a = TAU * k / 3 + 0.5
        put(WOOD, geo(loft([[(r * math.cos(a) - s * 0.017 * math.sin(a), y + e, r * math.sin(a) + s * 0.017 * math.cos(a)) for s, e in ((-1, -h), (1, -h), (1, h), (-1, h))] for r, y, h in ((0.335, 0.022, 0.022), (0.29, 0.040, 0.022), (0.21, 0.120, 0.024), (0.13, 0.235, 0.032), (0.04, 0.300, 0.050))])), grain='x')
        put('odeonbrass', geo(ball(0.026, (0.335 * math.cos(a), 0.018, 0.335 * math.sin(a)), 1, (1.2, 0.7, 1.2))))
    put(WOOD, lathe([(0, 0.19), (0.030, 0.19), (0.052, 0.215), (0.052, 0.36), (0.036, 0.385), (0.048, 0.405), (0.034, 0.43), (0.040, 0.62), (0.052, 0.80), (0.040, 0.93), (0.030, 0.955), (0.050, 0.975), (0.050, 1.00), (0.032, 1.02), (0.032, 1.20), (0, 1.20)], 22), soft=True)
    put('odeonbrass', [lathe([(0.0325, 1.02), (0.044, 1.026), (0.044, 1.10), (0.0325, 1.106)], 24), tube([(0.040, 1.065, 0), (0.092, 1.065, 0)], 0.007, 8), geo(ball(0.017, (0.10, 1.065, 0), 2))])
    put(WOOD, lathe([(0, 1.195), (0.17, 1.195), (0.215, 1.215), (0.222, 1.230), (0.215, 1.243), (0, 1.243)], 40), soft=True)
    T = 1.243
    # The lens in its barrel, on a cradle: two draws of brass, milled rings, a glass.
    L = shift(0, AXIS, 0) @ rot('x', 90)                         # y is now along the beam
    put('odeonbrass', [lathe([(0.052, 0.105), (0.066, 0.110), (0.066, 0.215), (0.054, 0.222), (0.054, 0.300), (0.062, 0.304), (0.062, 0.322), (0.056, 0.326), (0.056, 0.395), (0.070, 0.402), (0.074, 0.430), (0.066, 0.436), (0.050, 0.430), (0.046, 0.30)], 36)], L, soft=True)
    put('crystal', lathe([(0, 0.424), (0.028, 0.420), (0.049, 0.408)], 24), L, ghost=True, tone=0.6)
    put('odeonbrass', [geo(prism([(-0.030, T), (0.030, T), (0.020, T + 0.03), (0.016, AXIS - 0.075), (0.050, AXIS - 0.030), (0.058, AXIS), (-0.058, AXIS), (-0.050, AXIS - 0.030), (-0.016, AXIS - 0.075), (-0.020, T + 0.03)], q - 0.010, q + 0.010, 'z', 0.003)) for q in (0.118, 0.196)] + [block(-0.040, 0.040, T, T + 0.006, q - 0.017, q + 0.017, bevel=0.002) for q in (0.118, 0.190)])
    # The wheel of painted glasses that turns before it.
    r0, cx, cz = 0.128, -0.128, 0.075
    room.pivot('wheel', spot(M, cx, AXIS, cz))
    W = shift(cx, AXIS, cz)
    put('odeonbrass', [upright(lathe([(0.186, -0.007), (0.194, -0.009), (0.200, 0.0), (0.194, 0.009), (0.186, 0.007), (0.186, -0.007)], 40)), upright(lathe([(0, -0.014), (0.026, -0.014), (0.026, 0.014), (0.012, 0.024), (0, 0.024)], 20))], W, to='wheel', lit_at=(0.10, 0.04, 0.02))
    for k in range(6):
        a = TAU * k / 6
        G = W @ shift(r0 * math.cos(a), r0 * math.sin(a), 0)
        put('odeonbrass', upright(lathe([(0.049, -0.007), (0.057, -0.006), (0.057, 0.006), (0.049, 0.007), (0.049, -0.007)], 18)), G, to='wheel', lit_at=(0.10, 0.04, 0.02))
        room.spot('glass%d' % k, ways(M @ G))
        b = a + TAU / 12
        put('odeonbrass', tube([(r_ * math.cos(b), r_ * math.sin(b), 0) for r_ in (0.022, 0.034, 0.176, 0.188)], 0.0045, 5), W, to='wheel', lit_at=(0.10, 0.04, 0.02))
    put('odeonbrass', [tube([(cx, AXIS, cz - 0.012), (cx, AXIS, -0.03)], 0.008, 8), geo(prism([(cx - 0.018, T), (cx + 0.018, T), (cx + 0.012, AXIS + 0.018), (cx - 0.012, AXIS + 0.018)], -0.030, -0.018, 'z', 0.003)), block(cx - 0.030, cx + 0.030, T, T + 0.006, -0.040, -0.008, bevel=0.002)])
    room.spot('lens', [*spot(M, 0, AXIS, 0.43)])
    room.spot('gate', ways(M @ shift(0, AXIS, 0.10)))
    if DAY:                                                       # the sun comes down on a round mirror in a fork
        beam = np.array([math.sin(math.radians(yaw)), 0.0, math.cos(math.radians(yaw))])
        n = beam + np.array(SUN)
        n = (M[:3, :3].T @ (n / np.linalg.norm(n)))
        x_ = np.cross([0, 1, 0], n)
        x_ /= np.linalg.norm(x_)
        F = np.eye(4)
        F[:3, 0], F[:3, 1], F[:3, 2], F[:3, 3] = x_, np.cross(n, x_), n, (0, AXIS + 0.02, -0.12)
        put('odeonbrass', upright(lathe([(0.148, -0.012), (0.160, -0.014), (0.168, 0.0), (0.160, 0.014), (0.148, 0.010)], 44)), F)
        put('ironworn', upright(lathe([(0, 0.001), (0.07, 0.003), (0.149, 0.010)], 40)), F, tone=0.9)
        put(DARK, upright(lathe([(0.149, -0.010), (0.06, -0.022), (0, -0.024)], 24)), F)
        h = [F @ np.array([s * 0.172, 0, 0, 1.0]) for s in (-1, 1)]
        for s, p in zip((-1, 1), h):
            put('odeonbrass', [tube(S.curve([(0, T + 0.02, -0.13), (p[0] * 0.55, T + 0.05, -0.13 + 0.5 * (p[2] + 0.13)), (p[0] * 1.06, T + 0.17, p[2]), (p[0] * 1.02, p[1], p[2])], 5), 0.0095, 9), geo(ball(0.017, (p[0] * 1.03, p[1], p[2]), 2))])
        put('odeonbrass', lathe([(0, T), (0.045, T), (0.040, T + 0.014), (0.016, T + 0.026), (0, T + 0.028)], 24), shift(0, 0, -0.13))
        room.area(LAMP, spot(M @ F, 0, 0, 0.03), spot(M, 0, AXIS - 0.1, 1.2), 0.2, 0.2, 10)
        room.point(LAMP, spot(M, 0.10, AXIS + 0.16, -0.02), 3.0, 0.05)
    else:                                                         # a lamp in a tin house with a chimney, its light in every seam
        H = shift(0, 0, -0.115)
        put('copper', lathe([(0.140, T), (0.146, T + 0.012), (0.146, T + 0.030), (0.138, T + 0.036)], 36), H)
        put('odeonblack', lathe([(0.138, T + 0.034), (0.138, T + 0.40)], 36), H, dice=0.15)
        put('copper', lathe([(0.138, T + 0.392), (0.150, T + 0.398), (0.150, T + 0.420), (0.140, T + 0.428), (0.090, T + 0.485), (0.062, T + 0.505), (0.056, T + 0.520), (0.056, T + 0.700), (0.064, T + 0.706), (0.064, T + 0.718), (0.040, T + 0.722)], 30), H, soft=True)
        put('copper', lathe([(0.098, T + 0.745), (0.100, T + 0.752), (0.060, T + 0.790), (0.012, T + 0.806), (0.012, T + 0.826), (0, T + 0.834)], 30), H, soft=True)
        put('iron', [tube([(0.055 * math.cos(a), T + 0.70, 0.055 * math.sin(a)), (0.070 * math.cos(a), T + 0.76, 0.070 * math.sin(a))], 0.004, 5) for a in (TAU * k / 5 for k in range(5))], H)
        for a in (0.25, math.pi - 0.25, -math.pi / 2):            # a door in each side with slits, hinged and latched
            D = H @ shift(0, T + 0.205, 0) @ rot('y', math.degrees(math.pi / 2 - a)) @ shift(0, 0, 0.137)
            put('copper', [block(sx * 0.052 - 0.006, sx * 0.052 + 0.006, -0.105, 0.105, -0.012, 0.007, bevel=0) for sx in (-1, 1)] + [block(-0.058, 0.058, sy * 0.105 - 0.006, sy * 0.105 + 0.006, -0.008, 0.007, bevel=0) for sy in (-1, 1)], D)
            put('odeonember', [block(-0.032, 0.032, y - 0.0045, y + 0.0045, 0.0005, 0.003, bevel=0) for y in (-0.054, -0.030, -0.006, 0.018, 0.042)], D, ghost=True)
            put('odeonbrass', geo(ball(0.009, (0.043, 0, 0.012), 1)), D)
        put('copper', geo(turn(lathe([(0.092, 0.0), (0.092, 0.030), (0.060, 0.080), (0.052, 0.110)], 32), 'x', 90)).xf(shift(0, AXIS, 0.005)))
        LIT.extend(spot(M @ H, 0, T + 0.722, 0))
        room.point(LAMP, spot(M, 0, T + 0.88, -0.115), 9, 0.04)
        for s in (-1, 1):
            room.area(LAMP, spot(M, s * 0.17, T + 0.20, -0.09), spot(M, s * 1.2, T - 0.2, 0.0), 0.06, 0.12, 9)
    # A box of more glasses, on the floor by its foot.
    C = at(33.17, 0, 13.58, 96)
    put = put_in(C)
    put('deal', [block(-0.17, 0.17, 0.0, 0.014, -0.085, 0.085, bevel=0.002)] + [block(-0.17, 0.17, 0.014, 0.125, s * 0.079 - 0.006, s * 0.079 + 0.006, bevel=0.002) for s in (-1, 1)] + [block(s * 0.164 - 0.006, s * 0.164 + 0.006, 0.014, 0.125, -0.073, 0.073, bevel=0.002) for s in (-1, 1)], grain='x')
    for k in range(6):
        G = shift(-0.125 + 0.050 * k, 0.092, 0) @ rot('z', 5 * math.sin(3 * k)) @ rot('y', 90)
        put('odeonbrass', upright(lathe([(0.052, -0.004), (0.060, -0.003), (0.060, 0.003), (0.052, 0.004)], 12)), G)
        room.spot('spare%d' % k, ways(C @ G))


def cat():
    """After hours: who minds the lantern. She sits up, her tail round her feet, a small red cap on one ear."""
    E, P, B = S.ell, S.path, S.blend
    body = B(0.045, E((0, 0.105, -0.045), (0.092, 0.105, 0.105)), E((0, 0.215, -0.005), (0.066, 0.110, 0.070), (-12, 0, 0)), E((0, 0.275, 0.020), (0.052, 0.060, 0.052)))
    haunch = S.both(E((0.066, 0.075, -0.020), (0.042, 0.070, 0.078), (-8, 0, 0)))
    legs = S.both(B(0.014, P([(0.034, 0.235, 0.040), (0.034, 0.110, 0.068), (0.032, 0.022, 0.076)], [0.028, 0.0195, 0.0185]), E((0.032, 0.014, 0.090), (0.0205, 0.0145, 0.028))))
    hind = S.both(E((0.066, 0.014, 0.052), (0.023, 0.0145, 0.042)))
    skull = B(0.018, E((0, 0.372, 0.040), (0.056, 0.050, 0.054)), E((0, 0.352, 0.080), (0.030, 0.024, 0.026)), S.both(E((0.030, 0.350, 0.064), (0.026, 0.024, 0.026))))
    ears = S.both(B(0.006, P([(0.034, 0.402, 0.030), (0.045, 0.442, 0.026), (0.050, 0.464, 0.022)], [0.021, 0.013, 0.003], ((0.2, 0, 1), 0.42))))
    head_ = B(0.010, skull, ears)
    head_ = S.carve(head_, S.both(E((0.041, 0.432, 0.038), (0.0095, 0.020, 0.008), (0, 10, -12))), 0.005)
    head_ = S.carve(head_, S.both(E((0.0245, 0.378, 0.0935), (0.0125, 0.0095, 0.012))), 0.005)
    head_ = B(0.004, head_, E((0, 0.361, 0.1055), (0.0072, 0.0052, 0.0050)))
    head_ = S.carve(head_, S.both(P([(0.0, 0.352, 0.1080), (0.007, 0.3455, 0.1050), (0.016, 0.3480, 0.0980)], 0.0015)), 0.0015)
    tail = P(S.curve([(0.02, 0.040, -0.140), (0.120, 0.026, -0.110), (0.150, 0.022, 0.010), (0.110, 0.022, 0.105), (0.020, 0.024, 0.128), (-0.050, 0.030, 0.112)], 5), S.along([0.022, 0.023, 0.022, 0.021, 0.018, 0.010], 26))
    f = B(0.012, B(0.018, body, haunch, legs, head_), hind, tail)
    f = f.shifted(lambda Q: 0.0010 * np.sin(Q[:, 1] * 260 + 40 * Q[:, 0]) * np.sin(Q[:, 0] * 210))
    face = np.array([0, 0.372, 0.085])
    tint = lambda Q: np.clip(0.30 + 0.16 * np.sin(Q[:, 1] * 95 + 3.0 * np.sin(Q[:, 0] * 30)) * (Q[:, 1] < 0.33) + 0.60 * np.exp(-(((Q - [0, 0.250, 0.075]) / [0.030, 0.062, 0.035]) ** 2).sum(axis=1)) + 0.55 * np.exp(-(((Q - [0, 0.350, 0.098]) / [0.022, 0.016, 0.018]) ** 2).sum(axis=1)) + 0.55 * (Q[:, 1] < 0.022) * (Q[:, 2] > 0.04) * (Q[:, 2] < 0.112) * (np.abs(Q[:, 0]) < 0.058), 0, 1)      # noqa: E731
    return faces.cut(f, 0.0052, 2100, lambda Q: np.clip(1.2 - np.linalg.norm(Q - face, axis=1) / 0.085, 0, 1) * 0.85), tint


def minder():
    M = at(33.22, 0, 14.63)
    put = put_in(M)
    put(WOOD, [tube([(0.150 * math.cos(a), 0, 0.150 * math.sin(a)), (0.120 * math.cos(a), 0.30, 0.120 * math.sin(a)), (0.085 * math.cos(a), 0.64, 0.085 * math.sin(a))], [0.014, 0.020, 0.014], 10) for a in (TAU * k / 3 + 0.3 for k in range(3))])
    put('odeonbrass', geo(ring(0.131, 0.0062, 22, 5)), shift(0, 0.21, 0))
    put(WOOD, lathe([(0, 0.632), (0.150, 0.632), (0.162, 0.642), (0.158, 0.660), (0, 0.660)], 32), soft=True)
    put(SEAT, lathe([(0.152, 0.660), (0.158, 0.674), (0.146, 0.694), (0.090, 0.704), (0, 0.704)], 32), soft=True)
    if DAY:                                                       # a sun hat, left on the seat
        H = shift(0.0, 0.704, 0.0) @ rot('y', 20) @ rot('x', -4)
        rows = [(0.0, 0.110), (0.040, 0.112), (0.072, 0.100), (0.084, 0.070), (0.088, 0.020), (0.100, 0.012), (0.160, 0.006), (0.196, 0.014), (0.200, 0.010), (0.160, 0.000), (0.092, 0.004)]
        put('straw', geo(loft([[(r * math.sin(a), y + 0.012 * (r > 0.12) * math.sin(2 * a + 1), 0.94 * r * math.cos(a)) for a in (TAU * k / 36 for k in range(36))] for r, y in rows[1:]])), H, soft=True)
        put('odeonenamel', geo(loft([[(r * math.sin(a), y, 0.94 * r * math.cos(a)) for a in (TAU * k / 36 for k in range(36))] for r, y in ((0.0895, 0.020), (0.0915, 0.024), (0.0885, 0.048), (0.0865, 0.050))])), H)
        return
    C = shift(0.0, 0.703, 0.0) @ rot('y', 62) @ np.diag([1.16, 1.16, 1.16, 1.0])
    skin, tint = cat()
    skin.K = tint(np.asarray(skin.V)[np.asarray(skin.L).ravel()])
    put('odeonfur', skin, C, soft=True)
    put('eye', [geo(ball(0.0098, (s * 0.0235, 0.3775, 0.0850), 2, (1, 1, 0.8))) for s in (-1, 1)], C)
    put('soot', [geo(ball(0.0050, (s * 0.0245, 0.3775, 0.0915), 1, (0.42, 1.25, 0.5))) for s in (-1, 1)], C)
    put('domus-red', geo(ball(0.0052, (0, 0.3625, 0.1085), 1, (1.2, 0.8, 0.6))), C, tone=0.2)
    put('paper', [tube([(s * 0.016, 0.353 + 0.004 * k, 0.100), (s * 0.052, 0.356 + 0.011 * k, 0.108), (s * 0.090, 0.350 + 0.017 * k, 0.098)], [0.0010, 0.0008, 0.0003], 3) for s in (-1, 1) for k in (-1, 0, 1)], C)
    cap = C @ shift(-0.012, 0.415, 0.030) @ rot('z', 14) @ rot('x', -10)
    put('odeoncrimson', lathe([(0.034, 0.0), (0.035, 0.004), (0.026, 0.040), (0.022, 0.044), (0, 0.045)], 24), cap, soft=True)
    put('gilt', [lathe([(0.0342, 0.001), (0.0365, 0.003), (0.0352, 0.009), (0.0325, 0.009)], 24), tube([(0, 0.045, 0), (0.014, 0.050, 0.004), (0.028, 0.040, 0.006), (0.032, 0.022, 0.006)], 0.0014, 4), geo(ball(0.0048, (0.032, 0.018, 0.006), 1, (1, 1.5, 1)))], cap)
    put('odeoncrimson', geo(ring(0.0465, 0.0060, 26, 6, 0.95)), C @ shift(0, 0.322, 0.026) @ rot('x', 16))
    put('gilt', geo(ball(0.0095, (0, 0.312, 0.078), 2)), C)


# -- the east wall: who is watching, and what there is to watch

PLACES = tuple(-0.86 + 0.43 * k for k in range(5))


def masks():
    M = at(X1, 0, 15.35, 270)                                    # x to the south, as one faces it to the right; z out of the wall
    put = put_in(M)
    w, top, deep = 1.13, 0.94, 0.30
    put(DARK, block(-w, w, 0, 0.08, 0, deep - 0.03, bevel=0), only=[(-1, 0, 0), (0, 0, 1), (0, 0, -1)])
    fields(M, -w, w, 0.08, top - 0.04, deep, 5, WOOD, 'odeonenamel')
    put(WOOD, [block(*sorted((s * w, s * (w - 0.02))), 0.08, top - 0.04, 0, deep - 0.02, bevel=0) for s in (-1, 1)], dice=0.4)
    put('odeonbrass', [geo(ball(0.012, (-w + 0.452 * (k + 1) - 0.026 * (1 if k < 4 else -15.5), 0.52, deep + 0.010), 1)) for k in range(4)])
    put(WOOD, block(-w - 0.02, w + 0.02, top - 0.04, top, 0, deep + 0.035, bevel=0.009), grain='x', dice=0.2)
    head = 2.16
    put('odeonblack', block(-w + 0.03, w - 0.03, top, head, 0.004, 0.016, bevel=0), grain='x', mapped=True, only=[(-1, 0, 0)])
    framed(M @ shift(0, (top + head) / 2, 0), 2 * w - 0.09, head - top - 0.02, WOOD, 0.055, 0.050, dice=0.5)
    bead(M @ shift(0, (top + head) / 2, 0.016), 2 * w - 0.17, head - top - 0.10, 'gilt', 0.0035)
    for k, x in enumerate(PLACES):                                # a round-headed place each, edged in gilt
        N = shift(x, 1.44, 0.016)
        r = 0.178
        line = [(r, -0.26), (r, -0.10)] + [(r * math.cos(a), 0.06 + r * math.sin(a)) for a in np.linspace(0, math.pi, 19)] + [(-r, -0.10), (-r, -0.26)]
        put('gilt', loft([[(p + o * n_[0], q_ + o * n_[1], z) for o, z in ((-0.002, 0.0), (-0.002, 0.024), (0.006, 0.027), (0.013, 0.0))] for (p, q_), n_ in zip(line, outward(line))], loop=True), N)
        put('odeoncrimson', geo(prism([(p * 0.96, q * 0.98) for p, q in line], 0.0, 0.0035, 'z')), N, dice=0.12, only=[(-1, 0, 0)])
        plate(M @ shift(x, 1.098, 0.016), 0.290, 0.062)
        room.spot('name%d' % k, ways(M @ shift(x, 1.098, 0.0268)))
        if k == 4:                                                # nobody yet
            put('odeonbrass', [block(-0.055, 0.055, -0.010, 0.010, 0.006, 0.020, bevel=0.003), block(-0.010, 0.010, -0.055, 0.055, 0.006, 0.020, bevel=0.003), upright(lathe([(0.088, 0.004), (0.094, 0.014), (0.100, 0.004)], 36))], N @ shift(0, 0.0, 0))
            continue
        Q = M @ shift(x, 1.445, 0.052)
        room.pivot('mask%d' % k, spot(Q))
        kind = ('comic', 'tragic', 'comic', 'tragic')[k]
        size = (0.80, 0.80, 0.74, 0.80)[k]
        room.add('odeonmask', mask_of(kind, 1.4 if DAY else 1.18), Q @ np.diag([size * (1, 1, 1.05, 0.93)[k], size, size, 1.0]), to='mask%d' % k, lit_at=(-0.06, 0.0, 0))
        if k == 3:                                                # horns that curl back over his hair, ridged, and a goat's ears
            for s in (-1, 1):
                put('horn', geo(tube(S.curve([(s * 0.040, 0.118, 0.070), (s * 0.066, 0.172, 0.082), (s * 0.108, 0.196, 0.058), (s * 0.136, 0.168, 0.034)], 3), [0.0175 * (1 - 0.098 * j) * (1 + 0.10 * (j % 2)) for j in range(10)], 7)), shift(x, 1.445, 0.052), to='mask3', soft=True, tone=0.4, lit_at=(-0.06, 0, 0))
                put('odeonfur', sleek(ball(0.030, (0, 0, 0), 1, (1.35, 0.55, 0.32))), shift(x + s * 0.140, 1.478, 0.076) @ rot('z', -s * 24), to='mask3', tone=0.55, lit_at=(-0.06, 0, 0))
        if k == 2:
            put('gilt', geo(loft([[(rr * math.sin(a), y, 0.80 * rr * math.cos(a)) for a in np.linspace(-1.35, 1.35, 17)] for rr, y in ((0.098, 0.120), (0.102, 0.135), (0.104, 0.160))] )), shift(x, 1.445, 0.064), to='mask2', lit_at=(-0.06, 0, 0))
            put('gilt', [geo(loft([[(-ww, y, 0), (0, y, 0.004), (ww, y, 0)] for y, ww in ((0.150, 0.011), (0.180, 0.008), (0.204, 0.001))])).xf(rot('y', math.degrees(a)) @ shift(0, 0, 0.084)) for a in np.linspace(-1.1, 1.1, 7)], shift(x, 1.445, 0.064), to='mask2', lit_at=(-0.06, 0, 0))
    # Four little wheels under the one that keeps a number.
    for j in range(4):
        D = shift(PLACES[2] - 0.054 + 0.036 * j, 1.012, 0.020)
        put('odeonbrass', upright(lathe([(0, 0.024), (0.013, 0.023), (0.0155, 0.018), (0.0155, 0.0)], 16)), D)
        put('odeonblack', block(-0.0016, 0.0016, 0.001, 0.012, 0.0235, 0.0250, bevel=0), D @ rot('z', (40, 200, 110, 290)[j]))
    # The white ring, which goes to whoever is watching.
    R = M @ shift(PLACES[0], 1.44, 0.030)
    room.pivot('who', spot(R))
    r = 0.192
    line = [(r, -0.268), (r, -0.10)] + [(r * math.cos(a), 0.06 + r * math.sin(a)) for a in np.linspace(0, math.pi, 21)] + [(-r, -0.10), (-r, -0.268)]
    room.add('odeonivory', loft([[(p + 0.0088 * math.cos(b) * n_[0], q + 0.0088 * math.cos(b) * n_[1], 0.0088 * math.sin(b)) for b in (TAU * j / 7 for j in range(7))] for (p, q), n_ in zip(line, outward(line))], loop=True), R, to='who', tone=1.0, lit_at=(-0.08, 0, 0))
    T = M @ shift(0, 1.945, 0.018)
    room.spot('watching', ways(T))
    over(M, 1.7, 2.34, 0.36, 15 if DAY else 26, 1.0)


def outward(line):
    """The way out of a closed line at each of its spots."""
    P = np.array(line)
    d = np.roll(P, -1, axis=0) - np.roll(P, 1, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], axis=1)
    return n / np.linalg.norm(n, axis=1)[:, None]


CARD, ROWS, COLS = (0.500, 0.440), (1.885, 1.325), (-0.585, 0.0, 0.585)


def cards():
    M = at(X1, 0, 12.95, 270)
    put = put_in(M)
    y0, y1, w = 1.02, 2.19, 1.84
    put('odeonvelvet', block(-w / 2, w / 2, y0, y1, 0.004, 0.014, bevel=0), mapped=True, only=[(-1, 0, 0)])
    framed(M @ shift(0, (y0 + y1) / 2, 0), w, y1 - y0, WOOD, 0.060, 0.062, dice=0.5)
    bead(M @ shift(0, (y0 + y1) / 2, 0.062), w + 0.052, y1 - y0 + 0.052)
    put('odeonbrass', [tube([(COLS[0], y, 0.028), (COLS[2], y, 0.028)], 0.0065, 7) for y in ROWS] + [tube([(x, ROWS[1], 0.028), (x, ROWS[0], 0.028)], 0.0065, 7) for x in COLS])
    for k in range(6):
        C = M @ shift(COLS[k % 3], ROWS[k // 3], 0.052)
        room.pivot('card%d' % k, spot(C))
        a, b = CARD
        own = dict(to='card%d' % k, lit_at=(-0.05, 0, 0))
        room.add('odeonivory', block(-a / 2, a / 2, -b / 2, b / 2, 0.0, 0.006, bevel=0.002), C, dice=0.16, tone=0.7, **own)
        room.add('odeoncrimson', block(-a / 2, a / 2, -b / 2, b / 2, -0.006, 0.0, bevel=0.002), C, dice=0.25, tone=0.4, **own)
        room.spot('card%d' % k, ways(C @ shift(0, 0, 0.0072)))
    R = M @ shift(COLS[0], ROWS[0], 0.062)
    room.pivot('light', spot(R))
    a, b, c = CARD[0] / 2 + 0.014, CARD[1] / 2 + 0.014, 0.022
    line = [(sx * (a - c) + c * math.cos(t), sy * (b - c) + c * math.sin(t)) for (sx, sy), t0 in (((1, 1), 0.0), ((-1, 1), math.pi / 2), ((-1, -1), math.pi), ((1, -1), 1.5 * math.pi)) for t in np.linspace(t0, t0 + math.pi / 2, 5)]
    line = [q for p, r in zip(line, line[1:] + line[:1]) for q in ([p] if math.dist(p, r) < 0.1 else [p, tuple(np.add(p, r) / 2)])]
    room.add('odeonivory', loft([[(p + 0.0088 * math.cos(t) * n_[0], q + 0.0088 * math.cos(t) * n_[1], 0.0088 * math.sin(t)) for t in (TAU * j / 7 for j in range(7))] for (p, q), n_ in zip(line, outward(line))], loop=True), R, to='light', tone=1.0, lit_at=(-0.08, 0, 0))
    # The rule over it, and on a ledge under it what moves the ring.
    B = M @ shift(0, 2.375, 0)
    room.add('odeonblack', block(-0.97, 0.97, -0.075, 0.075, 0, 0.018, bevel=0), B, grain='x', dice=0.25)
    framed(B, 1.94, 0.15, 'gilt', 0.016, 0.028)
    room.spot('rule', ways(B @ shift(0, 0, 0.0195)))
    put(WOOD, block(-0.34, 0.34, 0.885, 0.915, 0, 0.17, bevel=0.007), grain='x', dice=0.2)
    put(WOOD, [prism([(0, 0.885), (0.14, 0.885), (0.12, 0.855), (0.05, 0.80), (0.03, 0.73), (0, 0.72)], s * 0.25 - 0.014, s * 0.25 + 0.014, 'x', bevel=0.003) for s in (-1, 1)])
    P = M @ shift(0, 0.979, 0.095) @ rot('x', 34)
    put(WOOD, prism([(0.032, 0.915), (0.150, 0.915), (0.150, 0.924), (0.032, 1.004)], -0.036, 0.036, 'x', bevel=0.003), dice=0.2)
    room.pivot('pad', spot(P))
    own = dict(to='pad', lit_at=(-0.05, 0.03, 0))
    room.add('odeonblack', lathe([(0, -0.012), (0.078, -0.012), (0.088, -0.004), (0.088, 0.010), (0.080, 0.018), (0.040, 0.014), (0, 0.014)], 40), P, soft=True, **own)
    room.add('odeonbrass', lathe([(0.086, -0.002), (0.0905, 0.004), (0.086, 0.011)], 40), P, **own)
    room.add('odeonivory', [geo(prism([(-0.010, 0.052), (0.010, 0.052), (0.0, 0.068)][::-1], 0.0155, 0.0195, 'y')).xf(rot('y', 90 * k)) for k in range(4)], P, **own)
    room.add('odeonenamel', lathe([(0.032, 0.013), (0.031, 0.022), (0.022, 0.026), (0, 0.027)], 28), P, tone=0.6, **own)
    over(M, 1.45, 2.66, 0.34, 13 if DAY else 23, 1.15)


# -- by the picture: a code, and the five old ways

def pair():
    M = at(33.30, 0, 9.75, 62)
    put = put_in(M)
    put(WOOD, lathe([(0, 0), (0.165, 0), (0.185, 0.014), (0.182, 0.040), (0.150, 0.056), (0.070, 0.080), (0.042, 0.120), (0.034, 0.30), (0.046, 0.52), (0.034, 0.72), (0.030, 0.90), (0.044, 0.92), (0.044, 0.94), (0, 0.95)], 24), soft=True)
    T = M @ shift(0, 1.20, -0.02) @ rot('x', -16)
    put = put_in(T)
    a = 0.215
    put(WOOD, block(-a - 0.03, a + 0.03, -a - 0.03, a + 0.03, -0.034, -0.010, bevel=0.006), grain='y', dice=0.2)
    room.add('card', flat(a), T, face=True, lit_at=(0.05, 0, 0.03))
    framed(T @ shift(0, 0, -0.012), 2 * a, 2 * a, 'odeonbrass', 0.030, 0.026)
    put(WOOD, block(-a - 0.01, a + 0.01, -a - 0.115, -a - 0.045, -0.024, -0.004, bevel=0.003), grain='x')
    room.spot('scan', ways(T @ shift(0, -a - 0.080, -0.0030)))
    room.spot('code', ways(T))
    # The glass: a hand mirror that hangs from its hook until it is wanted.
    H = T @ shift(a + 0.075, 0.10, 0.018)
    put('iron', tube([(0, 0.095, -0.03), (0, 0.092, 0.004), (0, 0.103, 0.010)], 0.0045, 6), shift(a + 0.075, 0.10, 0.018))
    put(WOOD, block(a + 0.03, a + 0.12, 0.165, 0.215, -0.032, -0.012, bevel=0.004))
    room.pivot('glass', spot(H))
    own = dict(to='glass', lit_at=(0.05, 0.02, 0.05))
    room.add('odeonbrass', [upright(lathe([(0.062, -0.007), (0.071, -0.006), (0.075, 0.0), (0.071, 0.006), (0.062, 0.006)], 36)), upright(lathe([(0.064, -0.006), (0.04, -0.009), (0, -0.010)], 28)), geo(turn(ring(0.011, 0.003, 14, 5), 'x', 90)).xf(shift(0, 0.086, 0)), geo(lathe([(0.0, -0.215), (0.011, -0.212), (0.014, -0.195), (0.009, -0.175), (0.012, -0.130), (0.009, -0.095), (0.016, -0.080), (0.012, -0.068), (0, -0.066)], 14))], H, soft=True, **own)
    room.add('odeonblack', upright(lathe([(0, 0.0045), (0.063, 0.0045)], 32)), H, tone=0.9, **own)
    room.spot('glass', ways(H @ shift(0, 0, 0.0052)))
    room.area(LAMP, spot(T, 0, 0.62, 0.42), spot(T, 0, -0.05, 0), 0.4, 0.1, 7 if DAY else 10)


def flat(a):
    """A square 2 a wide that looks along +z."""
    return tkit.Geo(np.array([(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0)], dtype=float), np.array([0, 1, 2, 3], dtype=np.int64), np.array([4], dtype=np.int64))


def five():
    """Five contraptions on a board, each worked its own way, and none of them does anything any more."""
    M = at(X1, 0, 9.85, 270)
    put = put_in(M)
    put('walnut' if DAY else 'oakdark', [block(-0.68 + 0.272 * k + 0.003, -0.68 + 0.272 * (k + 1) - 0.003, 1.017, 1.903, 0.0, 0.030, bevel=0.005) for k in range(5)], dice=0.2)
    put(DARK, [block(-0.72, 0.72, y - 0.030, y + 0.030, 0.0, 0.046, bevel=0.007) for y in (0.985, 1.935)], grain='x', dice=0.4)
    put('iron', [sleek(ball(0.009, (s * 0.69, y, 0.047), 1, (1, 1, 0.6))) for s in (-1, 1) for y in (0.985, 1.935)], only=[(-1, 0, 0)])
    q = rng('five')
    for k in range(5):
        x = -0.544 + 0.272 * k
        N = shift(x, 1.375, 0.030) @ np.diag([1.38, 1.38, 1.38, 1.0])
        put(('ironworn', 'copper', 'iron', 'bronze', 'lead')[k], block(-0.050, 0.050, -0.110, 0.110, 0, 0.014, bevel=0.003), N, dice=0.12)
        put('iron', [sleek(ball(0.0058, (sx * 0.038, sy * 0.096, 0.015), 0, (1, 1, 0.6))) for sx in (-1, 1) for sy in (-1, 1)], N, only=[(-1, 0, 0)])
        plate(M @ shift(x, 1.105, 0.030), 0.110, 0.050, 'odeonivory', 'iron', 0.005)
        room.spot('old%d' % k, ways(M @ shift(x, 1.105, 0.0360)))
        room.pivot('old%d' % k, spot(M @ N, 0, 0, 0.040))
        own = dict(to='old%d' % k, lit_at=(-0.05, 0.02, 0))
        cut = {0: [(-0.034, 0.034, -0.012, 0.012, 0.022)], 2: [(-0.0065, 0.0065, -0.030, 0.012, 0.0150), (-0.012, 0.012, -0.004, 0.018, 0.0150)], 4: [(-0.0080, 0.0080, -0.078, 0.078, 0.0150)]}.get(k, [])      # what each works in: a hinge's block, a keyhole, a slot
        put('odeonblack', [block(x0_, x1_, y0_, y1_, 0.010, z_, bevel=0) for x0_, x1_, y0_, y1_, z_ in cut], N, only=[(-1, 0, 0)] if k else None)
        if k == 0:                                                # a knife switch
            put('odeonbrass', [block(sx * 0.024 - 0.005, sx * 0.024 + 0.005, 0.0, 0.215, 0.030, 0.038, bevel=0.001) for sx in (-1, 1)] + [block(-0.034, 0.034, 0.205, 0.225, 0.028, 0.042, bevel=0.002)], N, **own)
            put('odeonblack', geo(turn(lathe([(0, 0.0), (0.010, 0.0), (0.015, 0.020), (0.012, 0.070), (0.015, 0.080), (0, 0.086)], 18), 'x', 38)), N @ shift(0, 0.215, 0.036), **own)
        elif k == 1:                                              # a wheel with a crank
            put('copper', [upright(lathe([(0.062, 0.028), (0.072, 0.030), (0.072, 0.044), (0.062, 0.046), (0.062, 0.028)], 36)), upright(lathe([(0, 0.020), (0.016, 0.020), (0.016, 0.052), (0, 0.056)], 18))] + [tube([(0.012 * math.cos(a), 0.012 * math.sin(a), 0.037), (0.066 * math.cos(a), 0.066 * math.sin(a), 0.037)], 0.0055, 6) for a in (TAU * j / 5 for j in range(5))], N, **own)
            put('deal', geo(turn(lathe([(0, 0.045), (0.008, 0.045), (0.012, 0.062), (0.010, 0.090), (0, 0.094)], 16), 'x', 90)).xf(shift(0.0, 0.067, 0)), N, **own)
        elif k == 2:                                              # a key in its lock
            put('ironworn', [geo(turn(ring(0.030, 0.0062, 22, 6), 'x', 90)).xf(shift(0, 0.128, 0.050)), tube([(0, 0.098, 0.050), (0, 0.0, 0.050)], 0.0075, 9), block(0.0, 0.030, 0.004, 0.020, 0.046, 0.054, bevel=0.001), geo(lathe([(0.0085, 0.084), (0.013, 0.088), (0.0085, 0.092)], 12)).xf(shift(0, 0, 0.050))], N, **own)
        elif k == 3:                                              # a bell pull
            put('odeoncrimson', [geo(tube([(0.0042 * math.cos(9 * t + a), 0.150 - 0.215 * t, 0.044 + 0.0042 * math.sin(9 * t + a)) for t in np.linspace(0, 1, 11)], 0.0050, 4)) for a in (0, math.pi)], N, soft=True, **own)
            put('bronze', [geo(lathe([(0, -0.142), (0.024, -0.142), (0.021, -0.112), (0.013, -0.094), (0.009, -0.090), (0.014, -0.080), (0.010, -0.066), (0, -0.064)], 22)).xf(shift(0, 0, 0.044)), upright(lathe([(0, 0.030), (0.016, 0.030), (0.016, 0.050), (0, 0.054)], 16)).xf(shift(0, 0.152, 0))], N, **own)
        else:                                                     # a tall lever in a slot
            put('ironworn', [tube([(0, 0, 0.026), (0, 0.030, 0.060), (0, 0.170, 0.120)], [0.010, 0.010, 0.0075], 10)], N, **own)
            put('domus-red', geo(ball(0.022, (0, 0.185, 0.127), 3)), N, tone=0.3, **own)
    # What nobody has touched for a while: a web across one corner.
    W = M @ shift(0.66, 1.90, 0.034)
    ways_ = [(-0.16 * math.cos(a), -0.16 * math.sin(a)) for a in np.linspace(0.02, math.pi / 2 - 0.02, 5)]
    room.add('paper', [tube([(0, 0, 0), (p, q, 0.004)], 0.0006, 3, caps=False) for p, q in ways_] + [tube([(p * t, q * t - 0.003 * math.sin(3 * i), 0.004 * t) for i, (p, q) in enumerate(ways_)], 0.0005, 3, caps=False) for t in (0.35, 0.55, 0.78, 0.96)], W, tone=0.5)
    B = M @ shift(0, 2.10, 0)
    room.add('odeonblack', block(-0.70, 0.70, -0.085, 0.085, 0, 0.018, bevel=0), B, grain='x', dice=0.25)
    framed(B, 1.40, 0.17, 'odeonbrass', 0.014, 0.026)
    room.spot('five', ways(B @ shift(0, 0, 0.0195)))
    over(M, 1.0, 2.28, 0.34, 15 if DAY else 24, 0.95)


# -- by the door: the tour, the wardrobe, the lamps

def bill():
    M = at(36.80, 0, 16.70, 270)                                 # x to the south; whoever reads it stands to the west and looks east
    put = put_in(M)
    put(WOOD, lathe([(0, 0), (0.17, 0), (0.19, 0.016), (0.184, 0.044), (0.150, 0.060), (0.070, 0.090), (0.040, 0.140), (0.036, 0.40), (0.052, 0.56), (0.036, 0.74), (0.034, 0.90), (0.060, 0.93), (0, 0.94)], 24), soft=True)
    T = M @ shift(0, 1.00, 0.02) @ rot('x', 32)                  # its top leans to the reader; y out of the page, z down it
    put = put_in(T)
    put(WOOD, block(-0.295, 0.295, -0.032, -0.008, -0.205, 0.205, bevel=0.007), grain='x', dice=0.15)
    put(WOOD, block(-0.295, 0.295, -0.008, 0.026, 0.186, 0.205, bevel=0.005), grain='x')
    put('odeonbrass', [geo(ball(0.012, (s * 0.285, -0.008, 0.195), 2)) for s in (-1, 1)])
    put('odeonenamel', block(-0.262, 0.262, -0.007, 0.001, -0.178, 0.178, bevel=0.003), dice=0.2)
    for s in (-1, 1):                                             # two halves of a thick book, its leaves curling into the spine
        prof = [(0.004, 0.006), (0.016, 0.026), (0.045, 0.034), (0.110, 0.031), (0.190, 0.022), (0.246, 0.014)]
        rows = [[(s * x, y, z) for x, y in prof] + [(s * 0.249, 0.002, z), (s * 0.004, 0.001, z)] for z in (-0.166, -0.05, 0.05, 0.166)]
        put('paper', geo(loft(rows)), tone=0.65, soft=True)
    room.pivot('leaf', spot(T, 0, 0.0215, 0))
    prof = [(0.002, 0.000), (0.016, 0.0085), (0.045, 0.0145), (0.110, 0.0115), (0.190, 0.0025), (0.243, -0.0055)]
    put('paper', geo(loft([[(x, 0.0215 + y, z) for x, y in prof] + [(x, 0.0205 + y, z) for x, y in prof[::-1]] for z in (-0.163, -0.05, 0.05, 0.163)])), to='leaf', tone=0.8, lit_at=(-0.03, 0.06, 0), soft=True)
    F = T @ rot('x', -90)
    room.spot('bookleft', ways(F @ shift(-0.135, 0, 0.0345)))
    room.spot('bookright', ways(F @ shift(0.135, 0, 0.0345)))
    room.spot('spine', [*spot(T, 0, 0.0215, 0), *[float(v) for v in T[:3, 2]], *[float(v) for v in T[:3, 1]]])
    put('odeoncrimson', geo(loft([[(x - 0.007, y, z), (x + 0.007, y, z), (x + 0.007, y - 0.001, z), (x - 0.007, y - 0.001, z)] for x, y, z in ((0.004, 0.012, -0.17), (0.006, 0.030, -0.05), (0.010, 0.033, 0.08), (0.016, 0.030, 0.170), (0.020, 0.012, 0.212), (0.022, -0.055, 0.216))])))
    room.area(LAMP, spot(T, 0, 0.62, -0.10), spot(T, 0, 0, 0), 0.42, 0.10, 6 if DAY else 10)
    put('odeonbrass', [tube(S.curve([(0.0, -0.02, -0.198), (0.0, 0.18, -0.235), (0.0, 0.36, -0.200), (0.0, 0.415, -0.110)], 5), 0.0070, 8), geo(loft([[(x, 0.415 + 0.024 * math.cos(a), -0.095 + 0.030 * math.sin(a)) for a in np.linspace(-1.7, 1.7, 9)] + [(x, 0.415 + 0.020 * math.cos(a), -0.095 + 0.026 * math.sin(a)) for a in np.linspace(1.7, -1.7, 9)] for x in (-0.15, 0.15)]))])


def draped(rows, label, n=0):
    """A sheet of cloth from rows of points, each row from its left to its right as one looks at it, the first the highest: {what label(row, column) says of a cell: its
    faces}. Its light runs over the folds unbroken, also from one stuff to the next."""
    V = np.array(rows, dtype=float)
    high, wide = V.shape[:2]
    down, over_ = np.gradient(V, axis=0), np.gradient(V, axis=1)
    N = np.cross(down, over_)
    N /= np.maximum(np.linalg.norm(N, axis=2), 1e-12)[:, :, None]
    cells = {}
    for i in range(high - 1):
        for j in range(wide - 1):
            a, b, c, d = i * wide + j, (i + 1) * wide + j, (i + 1) * wide + j + 1, i * wide + j + 1
            cells.setdefault(label(i, j), []).extend([(a, b, c), (a, c, d)])
    out = {}
    for key, T in cells.items():
        T = np.array(T)
        used, T = np.unique(T, return_inverse=True)
        T = T.reshape(-1, 3)
        out[key] = S.Skin(V.reshape(-1, 3)[used], T, N.reshape(-1, 3)[used][T].reshape(-1, 3), np.full(T.size, 0.5), None, 'plain')
    return out


# A robe's outline from its neck to its hem: how high it lies at its sides and at its middle, how wide it is and how deep, and how far its folds stand out.
YOKE = [(-0.036, -0.082, 0.070, 0.040, 0.0), (-0.052, -0.094, 0.120, 0.056, 0.0), (-0.074, -0.112, 0.178, 0.070, 0.002), (-0.120, -0.150, 0.206, 0.080, 0.006)]
CUTS = {
    'tunic': YOKE + [(-0.26, -0.27, 0.196, 0.082, 0.010), (-0.40, -0.41, 0.184, 0.086, 0.013), (-0.465, -0.480, 0.182, 0.088, 0.010), (-0.500, -0.512, 0.150, 0.064, 0.003), (-0.545, -0.556, 0.150, 0.064, 0.003), (-0.590, -0.598, 0.176, 0.082, 0.010), (-0.74, -0.74, 0.202, 0.100, 0.020), (-0.895, -0.895, 0.222, 0.114, 0.026), (-0.930, -0.930, 0.226, 0.117, 0.027), (-0.965, -0.965, 0.230, 0.120, 0.028)],
    'robe': YOKE + [(-0.27, -0.28, 0.194, 0.082, 0.010), (-0.42, -0.43, 0.180, 0.086, 0.013), (-0.500, -0.516, 0.180, 0.088, 0.010), (-0.535, -0.548, 0.146, 0.062, 0.003), (-0.590, -0.602, 0.146, 0.062, 0.003), (-0.640, -0.648, 0.176, 0.082, 0.011), (-0.90, -0.90, 0.214, 0.106, 0.023), (-1.225, -1.225, 0.254, 0.126, 0.032), (-1.262, -1.262, 0.258, 0.128, 0.033), (-1.300, -1.300, 0.262, 0.130, 0.034)],
    'cloak': YOKE + [(-0.26, -0.27, 0.222, 0.092, 0.016), (-0.50, -0.50, 0.236, 0.102, 0.023), (-0.80, -0.80, 0.250, 0.112, 0.029), (-1.110, -1.110, 0.266, 0.122, 0.034), (-1.146, -1.146, 0.268, 0.124, 0.035), (-1.200, -1.200, 0.270, 0.126, 0.036)],
}


def garment(cut):
    """A player's robe as it hangs from its hanger, y = 0 the rail and z to who looks at it: cloth, its trim, its sash. The wall's side of it is left out."""
    q = rng(('garment', cut))
    p = [TAU * q.random() for _ in range(5)]
    line, k, n = CUTS[cut], {'tunic': 8, 'robe': 7, 'cloak': 6}[cut], 33
    rows = []
    for i, (side, front, wide, deep, _) in enumerate(line):
        row = []
        for a in np.linspace(-1.85, 1.85, n):
            fold = 0.60 * math.sin(k * a + p[0] + 0.10 * i) + 0.40 * math.sin(1.41 * k * a + p[1] - 0.16 * i)
            out = 1.5 * line[i][4]
            r = 1 + out / deep * fold
            s, c = math.sin(a), math.cos(a)
            row.append((wide * math.copysign(abs(s) ** 0.86, s) * (1 + 0.25 * (r - 1)), side + (front - side) * max(0.0, c) ** 1.5 - 0.25 * out * fold + 0.008 * math.sin(2 * a + p[2]) * i / len(line), deep * c * r + 0.006 * math.sin(0.7 * i + p[3])))
        rows.append(row)
    last, open_ = len(line) - 1, cut == 'cloak'
    label = lambda i, j: 'sash' if not open_ and i == 7 else 'trim' if i == last - 2 or i == 0 or open_ and abs(j - (n - 2) / 2) < 2.1 else 'cloth'      # noqa: E731
    made = [draped(rows, label)]
    if not open_:
        long, cuff = (0.30, 0.074) if cut == 'tunic' else (0.60, 0.118)
        for s in (-1, 1):                                         # its sleeves: from the point of the shoulder, down and a little out, creased where an arm would bend
            rows = []
            for t in (0.0, 0.07, 0.20, 0.36, 0.52, 0.68, 0.84, 0.91, 1.0):
                r = np.interp(t, (0, 0.07, 0.25, 0.55, 1), (0.034, 0.056, 0.068, 0.070 + 0.35 * (cuff - 0.07), cuff))
                x, y = s * (0.172 + 0.075 * math.sin(1.45 * t)), -0.082 - long * t
                sag = 0.0075 * math.sin(math.pi * min(1.0, 1.3 * t))
                rows.append([(x + 0.62 * r * math.sin(a) + sag * math.sin(17 * t + 1.7 * a + p[4]), y - 0.10 * r * math.cos(a) * s * math.sin(a) - 0.04 * t * math.cos(a), 0.004 + r * math.cos(a) * (1 + 0.16 * t * math.sin(5 * a + p[2])) + sag * math.cos(17 * t + 1.7 * a + p[4])) for a in np.linspace(-1.9, 1.9, 10)])
            made.append(draped(rows, lambda i, j: 'trim' if i == 6 else 'cloth'))
    return made


def wardrobe():
    """What the players wear, on a rail inside the door, and a trunk under it."""
    from polish.east import store
    M = at(X0, 0, 16.87, 90)                                     # x to the north; z out of the wall
    put = put_in(M)
    # Light is kept a corner at a time: a bar whose only corners are in the knobs at its ends is black from end to end.
    put('odeonbrass', [tube([(x_, 2.02, 0.20) for x_ in (-0.72, -0.69, -0.60, -0.25, 0.25, 0.60, 0.69, 0.72)], 0.011, 8), *[geo(ball(0.019, (s * 0.725, 2.02, 0.20), 2)) for s in (-1, 1)], *[tube([(s * 0.58, 2.10, 0.0), (s * 0.58, 2.10, 0.12), (s * 0.58, 2.03, 0.20)], 0.0075, 8) for s in (-1, 1)]])
    gold = 'odeonbraid'
    stuffs = (('odeoncrimson', gold, gold), ('odeonblue', 'domus-wool', 'odeoncrimson'), ('odeonvelvet', gold, gold)) if DAY else (('odeonvelvet', gold, gold), ('odeoncrimson', gold, 'domus-wool'), ('odeonblue', 'domus-wool', gold))
    for k, (x, cut, mats) in enumerate(zip((-0.47, 0.02, 0.48), ('tunic', 'robe', 'cloak'), stuffs)):
        G = shift(x, 1.965, 0.20) @ rot('y', (24, -8, 14)[k]) @ np.diag([0.86, 1.0, 0.86, 1.0])
        for some in garment(cut):
            for key, g in some.items():
                put(mats[('cloth', 'trim', 'sash').index(key)], g, G, tone=0.45 + 0.1 * k, soft=True)
        put(WOOD, store.hanger(), G @ np.diag([0.55, 1.0, 1.0, 1.0]))
    T = shift(-0.24, 0, 0.215)
    put('leather', block(-0.40, 0.40, 0.03, 0.30, -0.165, 0.165, bevel=0.012), T, dice=0.2)
    put('leather', geo(loft([[(x, 0.305 + 0.105 * math.sin(a), 0.168 * math.cos(a)) for a in np.linspace(0, math.pi, 13)] for x in (-0.402, -0.27, -0.15, 0.15, 0.27, 0.402)])), T, soft=True)
    for x in (-0.30, 0.0, 0.30):
        put('odeonbrass', geo(loft([[(x + e, 0.305 + r * math.sin(a), (0.063 + r) * math.cos(a)) for e, r in ((-0.016, 0.100), (-0.016, 0.111), (0.016, 0.111), (0.016, 0.100))] for a in np.linspace(0, math.pi, 13)])), T)
        put('odeonbrass', block(x - 0.016, x + 0.016, 0.03, 0.300, 0.165, 0.171, bevel=0.001), T)
    put('odeonbrass', [block(-0.405, 0.405, y, y + 0.022, 0.164, 0.172, bevel=0.002) for y in (0.030, 0.276, 0.312)] + [block(0.105, 0.185, 0.225, 0.325, 0.168, 0.184, bevel=0.005)], T)
    put(WOOD, [block(s * 0.36 - 0.04, s * 0.36 + 0.04, 0.0, 0.03, -0.15, 0.15, bevel=0.004) for s in (-1, 1)], T)
    room.area(LAMP, spot(M, 0, 2.55, 0.85), spot(M, 0, 1.2, 0.1), 1.1, 0.14, 8 if DAY else 10)


def bills_():
    """Three plays in frames on the west wall; what is on them is the site's."""
    for k, z in enumerate((12.86, 12.11, 11.36)):
        M = at(X0, 1.62, z, 90)
        room.add('odeonblack', block(-0.27, 0.27, -0.38, 0.38, 0.0, 0.010, bevel=0), M, dice=0.3, only=[(1, 0, 0)])
        framed(M, 0.54, 0.76, 'gilt' if k != 1 else WOOD, 0.042, 0.034)
        room.spot('bill%d' % k, ways(M @ shift(0, 0, 0.012)))
    room.area(LAMP, (X0 + 0.55, 2.62, 12.11), (X0 + 0.02, 1.6, 12.11), 1.7, 0.10, 11 if DAY else 15)


def painting():
    """The lamp over the oldest picture in the house, a woman with a kithara, which is let into the wall behind the lantern: the wall's own paint lays it there (odeon.js, ../SOURCES.md)."""
    over(at(X0, 0, 14.615, 90), 1.05, 2.862, 0.34, 7 if DAY else 5.5, 1.0)


def portrait():
    """Between the painting and the robes, on a pillar: the two who wrote the comedies, back to back. Aristophanes looks to the door, Menander up the room to the picture.
    Their heads are the museum's scan of a real pair (scan.py, ../SOURCES.md)."""
    M = at(33.105, 0, HERM, 90)                                   # x to the north; z out of the wall
    put = put_in(M)
    square = lambda rows: loft([[(sx * w, y, sz * (w - 0.012)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in rows])      # noqa: E731
    put('statuary', tkit.bev(square([(0.0, 0.168), (0.085, 0.168)]), 0.005), grain='x', dice=0.2)
    put('statuary', square([(0.085, 0.158), (0.105, 0.160), (0.120, 0.154), (0.132, 0.140), (0.140, 0.136)]), grain='x')
    put('verde', tkit.kit.dice(tkit.to_bm(geo(square([(0.140, 0.133), (0.985, 0.126)]))), 0.16))
    put('statuary', square([(0.985, 0.130), (0.996, 0.131), (1.008, 0.137), (1.022, 0.153), (1.030, 0.160), (1.058, 0.162)]), grain='x')
    put('statuary', tkit.kit.dice(tkit.to_bm(geo(square([(1.058, 0.162), (1.0605, 0.160), (1.0613, 0.146), (1.0615, 0.120), (1.0615, 0.014)]))), 0.06), grain='x')
    G = at(33.105, 1.0610, HERM, 90)
    room.pivot('bust', spot(G))
    heads, own = cast('aristophanes-menander'), np.load(os.path.join(KEPT, 'aristophanes-menander.npz'))
    look = own['N'].astype(float)                                 # which way the scan itself looks at each corner: by the few triangles' own way an eye under its brow is lost
    heads.N = (look / np.linalg.norm(look, axis=1)[:, None])[own['T'].astype(np.int64)].reshape(-1, 3)
    room.add('statuary', heads, G, to='bust')
    room.close = ['bust']
    room.spot('poets', ways(M @ shift(0, 0.80, 0.1175)))
    room.area(LAMP, (X0 + 1.45, 2.66, HERM + 0.45), (33.105, 1.36, HERM), 0.25, 0.25, 7 if DAY else 12)      # from the room's side and high, so that it rakes both faces


def sconces():
    """Lamps on scrolled arms, a polished shell behind each."""
    for x, z, yaw in ((X0, 10.75, 90), (X0, 17.80, 90), (X1, 11.42, 270), (X1, 17.45, 270)):
        M = at(x, 1.92, z, yaw)
        put = put_in(M @ shift(0, 0.09, 0) @ rot('z', 17 * math.sin(3.1 * z)) @ shift(0, -0.09, 0))
        shell = lambda r, dz, dr=0.0: [((r * (1 + 0.055 * r / 0.128 * math.cos(9 * a)) + dr) * math.sin(a), 0.09 + (r * (1 + 0.055 * r / 0.128 * math.cos(9 * a)) + dr) * math.cos(a), 0.010 + dz + 0.004 * r / 0.128 * math.cos(9 * a)) for a in (TAU * j / 36 for j in range(36))]      # noqa: E731
        put('odeonbrass' if (x == X0) == DAY else 'odeonivory', geo(loft([shell(0.008, 0.0040), shell(0.050, 0.0065), shell(0.095, 0.0145), shell(0.1160, 0.0220), shell(0.1160, 0.0)])), soft=True, tone=0.35, only=[tuple(M[:3, 2])])      # its rim clear of the brass: a corner that is buried in it is black
        put('odeonbrass', geo(loft([shell(0.118, 0.0205), shell(0.126, 0.029, 0.004), shell(0.126, 0.012, 0.006)], loop=True)), soft=True)
        put('odeonbrass', sleek(ball(0.016, (0, 0.09, 0.012), 1, (1, 1, 0.6))))
        put = put_in(M)
        put('odeonbrass', [tube(S.curve([(0, -0.05, 0.012), (0, -0.085, 0.075), (0, -0.055, 0.135), (0, -0.012, 0.150)], 5), 0.0085, 9), upright(lathe([(0, 0), (0.030, 0.0), (0.026, 0.010), (0, 0.014)], 22)).xf(shift(0, -0.05, 0.0)), geo(lathe([(0, -0.012), (0.050, -0.012), (0.058, -0.004), (0.050, 0.002), (0, 0.002)], 22)).xf(shift(0, 0, 0.150))])
        oil(M @ shift(0, 0.002, 0.150) @ rot('y', -90), 13 if DAY else 30, 0.86)


def lights():
    room.spot('flames', LIT)
    if DAY:
        room.area(LAMP, (35.0, 2.9, 13.0), (35.0, 0, 13.0), 2.4, 5.0, 26)
    else:
        room.area(LAMP, (35.0, 2.9, 13.4), (35.0, 0, 13.4), 2.0, 4.0, 14)


fabric()
stage()
couch()
button()
lantern()
minder()
masks()
cards()
pair()
five()
bill()
wardrobe()
bills_()
painting()
portrait()
sconces()
lights()
room.write(FOLDER)
