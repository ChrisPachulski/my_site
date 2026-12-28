# The gate house's inside (rooms.py 'gatehouse'), at the south gate: the room of the post "The Gate Wins". Facing the door stands a small gate between two towers,
# and behind it the road called main; beside it the engine that wants it open, a star of eight arms that winds and winds until its catch drops. On the north wall a
# hundred and ninety-four lamps that burn green while the tests pass, and before them a commit in two halves, one of which lifts out; on the south wall six knobs whose
# rods all stop at one bar, and a blind with a glass behind it; in the middle the toll keeper's desk with the contract. By Office hours the sun comes down through a
# grating; after hours a boar has fallen asleep on the bench and a clockwork beetle works the engine.
#
# Beside the gate hangs a gate that was painted two thousand years ago, a town behind it, and to the left of the fire stands a watchman, bearded, a general's cloak over his left shoulder, from a museum's scan.
#
#   blender --background --python gatehouse.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the room's own floor (rooms.py floor); src/world/village/interiors/plan.js has the same stands as
# solids. The door is to the west: X0 is the front, X1 the back wall. What is written, the lamps on the north wall and the flames are the site's (gatehouse.js).
import math
import os
import sys

import bmesh  # noqa: F401
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import parts                                                  # noqa: E402
import sculpt as S                                            # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors import gatehousefolk as folk                   # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import bowl, jug, lamp, ring, sheet      # noqa: E402
from interiors.things import band, fitted, turned              # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['gatehouse']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID, HALF, HEAD = DOOR['mid'], DOOR['w'] / 2, DOOR['spring']
MIDZ, WIDE = (Z0 + Z1) / 2, (Z1 - Z0) / 2                      # the vault's middle line, and half its span
SPRING, RISE = 2.35, 1.5                                       # where it springs, and how far it rises
WELL = (6.80, 8.20, 142.05, 143.70, 4.75)                      # the grating's shaft: x, x, z, z, its top
GATE, ENGINE = 142.5, 144.62                                   # their middles along the back wall
SUN = (0.167, 0.872, 0.460)                                    # toward it, src/world/sky.js sunDir(11)
room = Room('gatehouse', MODE)
FIRE, LAMP, SKY = 0, 1, 2                                      # the light map's three: the brazier; the sun down the shaft, or after hours the lamps; the door and the sky
FLAMES, LIT = [], []                                           # of the small lamps: [spot, watts], and where the site draws each flame
CLOTH = 'cloth' if DAY else 'felt'
have = fitted(room, DAY, LAMP)


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('gatehouse', name))


def spot(M, x=0.0, y=0.0, z=0.0):
    return tuple(float(v) for v in (M @ np.array([x, y, z, 1.0]))[:3])


def ways(M):
    """A frame's middle, its right and its up, as the site's code asks for them to lay writing on."""
    return [*spot(M), *(float(v) for v in M[:3, 0]), *(float(v) for v in M[:3, 1])]


def upright(bm):
    """Turned about y, now about z: what is set on a wall."""
    return geo(turn(bm, 'x', 90))


def oil_lamp():
    """shapes.lamp(), turned rounder: it is looked at from arm's length here, and lies under a flame."""
    belly = tkit.kit.spline([(0.030, 0.0, 0), (0.026, 0.010, 0), (0.046, 0.022, 0), (0.0625, 0.042, 0), (0.054, 0.060, 0), (0.030, 0.071, 0), (0.0, 0.069, 0)], 2)
    spout = tkit.kit.spline([(0.040, 0.042, 0), (0.080, 0.046, 0), (0.118, 0.060, 0)], 3)
    wide = [float(v) for v in np.interp(np.linspace(0, 1, len(spout)), [0, 0.55, 0.85, 1], [0.027, 0.016, 0.0155, 0.0185])]
    grip = tkit.kit.spline([(-0.050, 0.030, 0), (-0.078, 0.032, 0), (-0.094, 0.056, 0), (-0.080, 0.080, 0), (-0.056, 0.072, 0), (-0.046, 0.058, 0)], 2)
    return [lathe([(max(0.0, float(p[0])), float(p[1])) for p in belly], 18), tube(spout, wide, 9), tube(grip, 0.0062, 5)]


def oil(M, watts=1.0, size=1.0, lift=0.0):
    A = M @ np.diag([size, size, size, 1.0])
    bronze, nose = oil_lamp(), lamp()[1]
    room.add('bronze', bronze, A)
    LIT.extend(spot(A, nose[0], nose[1] - 0.050, nose[2]))
    FLAMES.append((spot(A, nose[0], nose[1] + lift, nose[2]), watts))


def framed(M, w, h, mat='gatehouse-walnut', t=0.055, d=0.045, to='still', **k):
    """Four mitred bars round an opening w by h, its middle at M's origin, standing d out of the wall."""
    out = []
    for s in (-1, 1):
        out.append(prism([(s * w / 2, -h / 2), (s * (w / 2 + t), -h / 2 - t), (s * (w / 2 + t), h / 2 + t), (s * w / 2, h / 2)][::s], 0, d, 'z', bevel=0.007))
        out.append(prism([(-w / 2, s * h / 2), (w / 2, s * h / 2), (w / 2 + t, s * (h / 2 + t)), (-w / 2 - t, s * (h / 2 + t))][::s], 0, d, 'z', bevel=0.007))
    room.add(mat, out[0::2], M, grain='y', to=to, **k)
    room.add(mat, out[1::2], M, grain='x', to=to, **k)


def tabula(M, w, h, mat='porphyry'):
    """A plate for an inscription, with the two handles such a plate has, in a gilt edge."""
    room.add(mat, block(-w / 2, w / 2, -h / 2, h / 2, 0, 0.030, bevel=0), M, dice=0.3, only=None)
    framed(M, w, h, 'gilt', 0.030, 0.048)
    for s in (-1, 1):
        room.add(mat, prism([(s * (w / 2 + 0.018), -0.05), (s * (w / 2 + 0.15), -h * 0.36), (s * (w / 2 + 0.15), h * 0.36), (s * (w / 2 + 0.018), 0.05)][::s], 0, 0.030, 'z', bevel=0.006), M)
        room.add('bronze', geo(ball(0.018, (s * (w / 2 + 0.100), 0, 0.032), 1, (1, 1, 0.6))), M)


# -- the fabric

def curve(a, less=0.0):
    """A spot of the vault, less so far in from it: (y, z). a from 0 at the north wall to pi at the south one."""
    ny, nz = math.sin(a) / RISE, -math.cos(a) / WIDE
    n = math.hypot(ny, nz)
    return SPRING + RISE * math.sin(a) - less * ny / n, MIDZ - WIDE * math.cos(a) - less * nz / n


def fabric():
    room.add('gatehouse-floor', block(X0 - 0.02, X1, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    a, b, c, d, top = WELL
    edge = lambda z: math.acos((MIDZ - z) / WIDE)
    arcs = sorted({*np.linspace(0, math.pi, 29), edge(c), edge(d)})
    V, L = [], []
    for x0, x1 in ((X0, a), (a, b), (b, X1)):
        for p, q in zip(arcs, arcs[1:]):
            if x0 == a and edge(c) - 1e-6 <= p and q <= edge(d) + 1e-6:
                continue
            (y0, z0), (y1, z1), n = curve(p), curve(q), len(V)
            V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]
            L += [n, n + 1, n + 2, n + 3]
    g = tkit.Geo(np.array(V), np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64))
    P = g.V[g.L[:4]]
    if np.cross(P[1] - P[0], P[2] - P[0]) @ (np.array([P[0][0], 1.0, MIDZ]) - P[0]) < 0:
        g = tkit.Geo(g.V, g.L.reshape(-1, 4)[:, ::-1].ravel(), g.C)
    room.add('gatehouse-vault', g, mapped=True)
    for z, way, box in ((Z0, (0, 0, 1), (Z0 - 0.1, Z0)), (Z1, (0, 0, -1), (Z1, Z1 + 0.1))):
        room.add('gatehouse-wall', block(X0, X1, 0, SPRING + 0.02, *box, bevel=0), mapped=True, only=[way])
    arch = [curve(t)[::-1] for t in np.linspace(math.pi, 0, 33)]
    room.add('gatehouse-wall', sheet([(Z0, 0), (Z1, 0), *arch], [], lambda u, v: (X1, v, u), (-1, 0, 0)), mapped=True)
    room.add('gatehouse-wall', sheet([(Z0, 0), (MID - HALF, 0), (MID - HALF, HEAD), (MID + HALF, HEAD), (MID + HALF, 0), (Z1, 0), *arch], [], lambda u, v: (X0, v, u), (1, 0, 0)), mapped=True)
    # The shaft: four sides up to the sky, a frame of cut stone round its mouth, and the grating let into it.
    low = LOW = min(curve(edge(c))[0], curve(edge(d))[0]) - 0.06
    for way, box in (((-1, 0, 0), (b, b + 0.1, c, d)), ((1, 0, 0), (a - 0.1, a, c, d)), ((0, 0, 1), (a, b, c - 0.1, c)), ((0, 0, -1), (a, b, d, d + 0.1))):
        room.add('brick', block(box[0], box[1], LOW + 0.12, top, box[2], box[3], bevel=0), mapped=True, only=[way])
    room.add('sky', block(a - 0.2, b + 0.2, top + 0.02, top + 0.03, c - 0.2, d + 0.2, bevel=0), only=[(0, -1, 0)], ghost=True)
    for x in (a, b):
        room.add('stone', block(x - 0.10, x + 0.10, low, low + 0.30, c - 0.10, d + 0.10, bevel=0.012), grain='z', dice=0.5)
    for z in (c, d):
        room.add('stone', block(a + 0.10, b - 0.10, low, low + 0.30, z - 0.10, z + 0.10, bevel=0.012), grain='x', dice=0.5)
    y = low + 0.20
    for k in range(1, 6):
        x = a + (b - a) * k / 6
        room.add('iron', tube([(x, y, c), (x, y, d)], 0.014, 6, caps=False))
        room.add('lead', [block(x - 0.030, x + 0.030, y - 0.030, y + 0.030, *z, bevel=0) for z in ((c + 0.09, c + 0.108), (d - 0.108, d - 0.09))])
    for k in range(1, 7):
        z = c + (d - c) * k / 7
        room.add('iron', tube([(a, y + 0.020, z), (b, y + 0.020, z)], 0.014, 6, caps=False))
        room.add('lead', [block(*x, y - 0.010, y + 0.050, z - 0.030, z + 0.030, bevel=0) for x in ((a + 0.09, a + 0.108), (b - 0.108, b - 0.09))])
    # Ribs, each of its own stones, two of them beside the shaft; the cornice they spring from.
    for x, wide in ((X0 + 0.10, 0.20), (a - 0.24, 0.28), (b + 0.24, 0.28), (X1 - 0.10, 0.20)):
        n = 17
        for k in range(n):
            t0, t1 = math.pi * (k + 0.012) / n, math.pi * (k + 0.988) / n
            rings = [[(x + s * wide / 2, *curve(t, less)) for s, less in ((-1, -0.02), (-1, 0.075), (1, 0.075), (1, -0.02))] for t in (t0, (t0 + t1) / 2, t1)]
            room.add('stone', tkit.bev(loft(rings), 0.009) if 1 < k < 15 else loft(rings), grain='z')
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1)):
        room.add('stone', geo(run_moulding([(0, 0), (0.02, 0), (0.045, 0.030), (0.085, 0.055), (0.105, 0.085), (0.105, 0.125), (0.078, 0.140), (0.064, 0.165), (0.060, 0.205), (0, 0.225)], p, q, s)).xf(shift(0, SPRING - 0.10, 0)), dice=0.8, grain='x')
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X1, Z0), (X1, Z1), -1), ((X0, Z0), (X0, MID - HALF - 0.17), 1), ((X0, MID + HALF + 0.17), (X0, Z1), 1)):
        room.add('stone', geo(run_moulding([(0, 0), (0.040, 0), (0.040, 0.10), (0.026, 0.125), (0, 0.13)], p, q, s)), dice=1.2, grain='x')
    # The door's own stone, from inside.
    F = at(X0, 0, MID, 90)
    for s in (-1, 1):
        room.add('stone', block(*sorted((s * (HALF - 0.005), s * (HALF + 0.17))), 0, HEAD, -0.02, 0.030, bevel=0.008), F, dice=0.6)
    room.add('stone', block(-HALF - 0.24, HALF + 0.24, HEAD, HEAD + 0.22, -0.02, 0.055, bevel=0.012), F, grain='x', dice=0.5)
    room.area(SKY, (X0 + 0.07, 1.25, MID), (X0 + 3.0, 0.8, MID), 1.4, 2.1, 230 if DAY else 48)
    mid = ((a + b) / 2, top - 0.04, (c + d) / 2)
    if DAY:
        room.sun(LAMP, SUN, 10.0, 0.8)
        room.area(LAMP, mid, (mid[0], 0, mid[2]), 1.3, 1.5, 230)
        for box in ((a - 3, a, c - 3, d + 4), (b, b + 3, c - 3, d + 4), (a, b, c - 3, c), (a, b, d, d + 4)):
            room.shade(block(box[0], box[1], top - 0.02, top + 0.02, box[2], box[3], bevel=0))
        for box in ((X0 - 0.3, X0 - 0.2, Z0, Z1 + 0.4), (X1 + 0.2, X1 + 0.3, Z0, Z1 + 0.4)):
            room.shade(block(box[0], box[1], 0, top, box[2], box[3], bevel=0))
        room.shade(block(X0 - 0.3, X1 + 0.3, 0, top, Z1 + 0.2, Z1 + 0.3, bevel=0))
    else:
        room.area(SKY, mid, (mid[0], 0, mid[2]), 1.3, 1.5, 60)
    room.outside = [(X0 - 0.5, 1.6, MID), (X0 - 1.4, 1.6, MID + 0.4), (X0 - 2.4, 1.6, MID - 0.5)]
    # What is cut over the gate, and over the way out.
    T = at(X1 - 0.02, 3.42, GATE, 270)
    tabula(T, 1.72, 0.46)
    room.spot('over-gate', ways(T @ shift(0, 0, 0.034)))
    W = at(X0 + 0.02, 2.96, MIDZ, 90)
    tabula(W, 1.90, 0.42, 'porphyry' if DAY else 'verde')
    room.spot('over-door', ways(W @ shift(0, 0, 0.034)))


# -- the gate

ARCH = 0.55                                                    # half its opening
OFF = (-0.30, 0, 0)
SILL, UP = 0.30, 1.25                                          # the opening's foot, and where its arch springs


def gate():
    G = at(X1, 0, GATE, 270)                                    # x to the south, z out of the wall
    r = rng('gate')
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, G @ M, **k)
    put('stone', block(-1.27, 1.27, 0, 0.16, 0.0, 0.90, bevel=0.016), grain='x', dice=0.4)
    put('stone', block(-1.23, 1.23, 0.16, SILL, 0.0, 0.86, bevel=0.012), grain='x', dice=0.4)
    for s in (-1, 1):                                            # the towers, course by course
        y = SILL
        for k in range(8):
            h = 0.265 + 0.03 * r.random()
            lean = 0.004 * (8 - k)
            x0, x1, cut = 0.60 - 0.0, 1.17 + lean, 0.60 + 0.57 * (0.36 + 0.28 * r.random())
            for a, b in (((x0, cut - 0.004), (cut + 0.004, x1)) if k % 2 else ((x0, x1),)):
                out = 0.80 + lean + 0.008 * r.random()
                put('stone', block(*sorted((s * a, s * b)), y, y + h - 0.007, 0.0, out, bevel=0.011), grain='x', dice=0.32)
            y += h
        put('stone', geo(loft([[(s * 0.885 + sx * (0.33 + o), yy, 0.40 + sz * (0.44 + o)) for sx, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for yy, o in ((y, 0.0), (y + 0.05, 0.035), (y + 0.10, 0.05), (y + 0.14, 0.05))])), grain='x')
        for k, dx in enumerate((-0.27, 0.0, 0.27)):              # its battlements
            put('stone', block(s * 0.885 + dx - 0.085, s * 0.885 + dx + 0.085, y + 0.14, y + 0.33, 0.70, 0.88, bevel=0.010))
        put('stone', block(*sorted((s * 1.09, s * 1.26)), y + 0.14, y + 0.33, 0.30, 0.52, bevel=0.010))
        for dx in (-0.20, 0.0, 0.20):                            # and the corbels under them
            put('stone', prism([(0.80, y - 0.10), (0.84, y - 0.06), (0.875, y), (0.80, y)][::-1], s * 0.885 + dx - 0.035, s * 0.885 + dx + 0.035, 'x', bevel=0))
        put('soot', block(s * 0.885 - 0.020, s * 0.885 + 0.020, 1.98, 2.26, 0.805, 0.822, bevel=0), lit_at=OFF)      # a loophole; baked off the wall, or the big faces it stands on are black round it
        for q in (block(s * 0.885 - 0.060, s * 0.885 - 0.020, 1.95, 2.29, 0.80, 0.835, bevel=0.008), block(s * 0.885 + 0.020, s * 0.885 + 0.060, 1.95, 2.29, 0.80, 0.835, bevel=0.008)):
            put('stone', q, lit_at=OFF)
    ops = [{'u': 0.0, 'w': 2 * ARCH, 'y0': SILL, 'y1': UP, 'arch': True}]
    for z, thick in ((0.66, 0.16), (0.30, 0.14)):                # two skins of wall, and between them the slot the grille goes up in
        put('stone', parts.wall(1.24, SILL, 2.38, thick, ops, u0=-0.62), shift(0, 0, z), dice=0.25, grain='x')
    n = 13                                                       # the arch's stones, each a wedge cut to its neighbours
    for k in range(n):
        t0, t1, key = math.pi * (k + 0.007) / n, math.pi * (k + 0.993) / n, k == n // 2
        r0, r1, z1 = ARCH - 0.004, ARCH + (0.185 if key else 0.140), 0.700 if key else 0.684
        rings = [[(r * math.cos(t), UP + r * math.sin(t), z) for r, z in ((r0, 0.52), (r0, z1), (r1, z1), (r1, 0.52))] for t in (t0, (t0 + t1) / 2, t1)]
        put('stone', tkit.bev(loft(rings), 0.007), dice=0.5)
    put('stone', block(-0.62, 0.62, 2.38, 2.45, 0.46, 0.70, bevel=0.010), grain='x')
    for dx in (-0.42, 0.0, 0.42):
        put('stone', block(dx - 0.10, dx + 0.10, 2.45, 2.60, 0.52, 0.68, bevel=0.010))
    put('verde' if DAY else 'porphyry', block(-0.27, 0.27, 2.10, 2.30, 0.655, 0.678, bevel=0), lit_at=OFF)
    framed(G @ shift(0, 2.20, 0.655), 0.54, 0.20, 'gilt', 0.022, 0.038, lit_at=OFF)
    room.spot('main', ways(G @ shift(0, 2.20, 0.682)))
    # What it keeps: the road, and a tree of gold at its end whose stem is the one the road is called after.
    put('gatehouse-vista', block(-0.62, 0.62, SILL, 1.95, 0.010, 0.020, bevel=0), only=[(-1, 0, 0)], ghost=True)
    put('stone', block(-0.60, 0.60, SILL - 0.01, SILL + 0.006, 0.02, 0.62, bevel=0), only=[(0, 1, 0)], dice=0.2)
    trunk = [(0.0, SILL, 0.10), (0.012, 0.55, 0.105), (-0.010, 0.85, 0.10), (0.006, 1.15, 0.095), (0.0, 1.55, 0.09)]
    put('gilt', geo(tube(tkit.kit.spline(trunk, 4), [0.046 * (1 - 0.045 * k) for k in range(17)], 9)))
    leaf = lambda M: put('gilt', tkit.Geo(np.array([(0, 0, 0), (0.016, 0.032, 0.007), (0, 0.082, 0), (-0.016, 0.032, 0.007)], dtype=float), np.array([0, 1, 2, 3]), np.array([4])), M)
    for k in range(11):
        s, y = (-1) ** k, 0.72 + 0.075 * k
        long = 0.40 * (1 - 0.045 * k)
        end = (s * long, y + 0.24, 0.10 + 0.03 * math.sin(k))
        path = tkit.kit.spline([(0, y, 0.10), (s * long * 0.45, y + 0.07, 0.115), end], 4)
        put('gilt', geo(tube(path, [0.015 * (1 - 0.09 * j) for j in range(len(path))], 5)))
        for j in np.arange(1.5, len(path) - 0.9, 0.5):
            p = [float(np.interp(j, range(len(path)), [q[i] for q in path])) for i in range(3)]
            for w in (-1, 1):
                leaf(shift(*p) @ rot('z', -s * 40 + w * 48 + 20 * (r.random() - 0.5)) @ rot('x', 12))
    # The grille, a mesh of its own: flat bars riveted where they cross, spiked at the foot.
    room.pivot('grille', spot(G, 0, SILL, 0.38))
    iron = lambda mat, g: room.add(mat, g, G @ shift(0, 0, 0.38), to='grille')
    top = 1.76
    for k in range(7):
        x = -0.51 + 0.17 * k
        iron('iron', block(x - 0.016, x + 0.016, SILL + 0.09, top, -0.012, 0.012, bevel=0.004))
        iron('ironworn', loft([[(x + sx * w, y, sz * w * 0.7) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((SILL + 0.10, 0.017), (SILL + 0.065, 0.024), (SILL + 0.004, 0.002))]))
    for j in range(8):
        y = SILL + 0.15 + 0.182 * j
        iron('iron', block(-0.585, 0.585, y - 0.015, y + 0.015, 0.010, 0.028, bevel=0.004))
        for k in range(7):
            iron('ironworn', geo(turn(lathe([(0.012, 0), (0.009, 0.007), (0, 0.010)], 5), 'x', 90)).xf(shift(-0.51 + 0.17 * k, y, 0.028)))
    iron('iron', [ring_at(0, top + 0.03, 0.045)])
    # The bolt across it, which answers to a hand: a hand of bronze to take it by.
    room.pivot('bolt', spot(G, 0, 0.95, 0.885))
    B = G @ shift(0, 0.95, 0.885)
    room.add('ironworn', geo(turn(lathe([(0, -0.76), (0.020, -0.76), (0.027, -0.745), (0.027, 0.745), (0.020, 0.76), (0, 0.76)], 18), 'z', 90)), B, to='bolt', grain='x')
    for x in (-0.52, 0.52):
        room.add('gilt', geo(turn(lathe([(0.026, -0.022), (0.036, -0.016), (0.036, 0.016), (0.026, 0.022)], 18), 'z', 90)).xf(shift(x, 0, 0)), B, to='bolt')
    room.add('bronze', geo(turn(lathe([(0.026, -0.07), (0.044, -0.055), (0.044, 0.055), (0.026, 0.07)], 20), 'z', 90)), B, to='bolt')
    room.add('bronze', geo(turn(lathe([(0, 0.034), (0.086, 0.034), (0.092, 0.028), (0.092, 0.020), (0, 0.020)], 32), 'x', 90)), B @ shift(0, 0.010, 0), to='bolt')
    room.add('gilt', hand(), B @ shift(0, -0.012, 0.036), to='bolt')
    for s in (-1, 1):                                            # what it runs in: two staples each side, and the keep it ends in
        for x in (0.66, 1.02):
            C = G @ shift(s * x, 0.95, 0.885)
            room.add('bronze', geo(loft([[(dx, 0.046 * math.sin(a) * q, max(-0.0, 0.046 * math.cos(a) * q)) for q in (0.80, 1.12)] + [(dx + 0.036, 0.046 * math.sin(a) * q, max(-0.0, 0.046 * math.cos(a) * q)) for q in (1.12, 0.80)] for dx in (-0.018,) for a in np.linspace(-math.pi / 2, math.pi / 2, 13)])), C)
            room.add('bronze', block(-0.030, 0.030, -0.088, 0.088, -0.070, 0.004, bevel=0.005), C)
            room.add('bronze', [geo(ball(0.010, (0, q * 0.072, 0.006), 1, (1, 1, 0.6))) for q in (-1, 1)], C)
        oil(G @ place(s * 0.885, 1.46, 0.90, 270), 1.6, 1.0, lift=0.05)
        room.add('iron', [prism([(0.79, 1.44), (0.99, 1.44), (0.99, 1.455), (0.79, 1.455)][::-1], s * 0.885 - 0.045, s * 0.885 + 0.045, 'x', bevel=0.003), block(s * 0.885 - 0.024, s * 0.885 + 0.024, 1.262, 1.338, 0.79, 0.838, bevel=0.004), tube([(s * 0.885, 1.30, 0.80), (s * 0.885, 1.33, 0.88), (s * 0.885, 1.44, 0.95)], 0.007, 6)], G)
    room.spot('road', spot(G, 0, 1.0, 0.28))
    room.point(LAMP, spot(G, 0, 1.55, 0.18), 3 if DAY else 5, 0.05)


def ring_at(x, y, r, bar=0.009):
    return geo(turn(ring(r, bar, 18, 6), 'x', 90)).xf(shift(x, y, 0))


def hand():
    """An open right hand, its palm to the visitor and its fingers up, 0.19 m high."""
    palm = S.blend(0.012, S.ell((0, 0.0, 0.010), (0.040, 0.046, 0.017)), S.ell((0.026, -0.012, 0.018), (0.018, 0.030, 0.014)))
    fingers = [S.path([(x0, 0.032, 0.010), (x1, 0.032 + 0.5 * long, 0.016), (x2, 0.032 + long, 0.012)], [0.0115, 0.0105, 0.0080]) for x0, x1, x2, long in ((-0.030, -0.040, -0.047, 0.066), (-0.011, -0.014, -0.016, 0.084), (0.009, 0.011, 0.013, 0.088), (0.029, 0.036, 0.041, 0.074))]
    thumb = S.path([(0.032, -0.015, 0.014), (0.056, 0.012, 0.022), (0.074, 0.038, 0.024)], [0.0140, 0.0120, 0.0090])
    return S.mould(S.blend(0.009, palm, *fingers, thumb, S.path([(0, -0.040, 0.006), (0, -0.080, 0.0)], [0.030, 0.027])), 0.0042, 900)


# -- the engine that wants it open

HUB, REACH = 1.28, 0.56                                        # its shaft's height, and its rim


def engine():
    E = at(X1, 0, ENGINE, 270)                                  # x to the south, z out of the wall
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, E @ M, **k)
    put('oakdark', [block(s * 0.72 - 0.065, s * 0.72 + 0.065, 0, 0.13, 0.03, 1.14, bevel=0.014) for s in (-1, 1)], grain='z', dice=0.6)
    put('oak', [block(-0.655, 0.655, 0.02, 0.11, z - 0.05, z + 0.05, bevel=0.012) for z in (0.16, 1.02)], grain='x', dice=0.6)
    for s in (-1, 1):
        put('gatehouse-walnut', block(s * 0.72 - 0.055, s * 0.72 + 0.055, 0.13, 2.16, 0.78, 0.90, bevel=0.013), dice=0.4)
        put('oak', block(s * 0.72 - 0.050, s * 0.72 + 0.050, 0.13, 1.60, 0.08, 0.18, bevel=0.010), dice=0.6)
        put('gatehouse-walnut', block(-0.040, 0.040, 0, 0.62, -0.035, 0.035, bevel=0.009), shift(s * 0.72, 0.13, 1.08) @ rot('x', -20))
        put('iron', [block(s * 0.72 - 0.062, s * 0.72 + 0.062, y, y + 0.05, 0.773, 0.907, bevel=0.004) for y in (0.20, 1.96)])
        put('ironworn', [geo(ball(0.011, (s * 0.72 + q * 0.035, y + 0.025, 0.909), 1, (1, 1, 0.6))) for y in (0.20, 1.96) for q in (-1, 1)])
    put('gatehouse-walnut', block(-0.80, 0.80, 2.16, 2.27, 0.77, 0.91, bevel=0.014), grain='x', dice=0.4)
    # The board over it: its name, and what it was told last.
    N = E @ shift(0, 2.44, 0.85)
    room.add('lacquer', block(-0.62, 0.62, -0.13, 0.13, -0.012, 0.012, bevel=0), N, grain='x', dice=0.4)
    framed(N @ shift(0, 0, -0.012), 1.24, 0.26, 'gilt', 0.028, 0.042)
    room.spot('loop', ways(N @ shift(0, 0, 0.0135)))
    # Its star: eight arms through a rim, a grip on each; before it the wheel of teeth, behind it the drum.
    room.pivot('star', spot(E, 0, HUB, 0.62))
    W = E @ shift(0, HUB, 0.62)
    star = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, W @ M, to='star', **k)      # noqa: E731
    star('oakdark', upright(lathe([(REACH - 0.055, -0.030), (REACH - 0.060, 0.0), (REACH - 0.055, 0.030), (REACH, 0.034), (REACH + 0.012, 0.0), (REACH, -0.034), (REACH - 0.055, -0.030)], 48)))
    for z in (-0.036, 0.030):
        star('bronze', upright(lathe([(REACH - 0.040, z), (REACH - 0.036, z + 0.006), (REACH - 0.016, z + 0.006), (REACH - 0.012, z)], 48)))
    grip = lathe([(0.017, 0.10), (0.022, 0.52), (0.024, 0.575), (0.015, 0.585), (0.021, 0.605), (0.024, 0.635), (0.019, 0.665), (0.012, 0.676), (0, 0.680)], 12)
    grip = geo(grip)
    for k in range(8):
        T = rot('z', 45 * k)
        star('oak', grip, T)
        star('bronze', geo(turn(lathe([(0.026, -0.006), (0.031, 0.0), (0.026, 0.006)], 12), 'x', 0)).xf(shift(0, 0.50, 0)), T)
        long = 0.455 if k % 2 == 0 else 0.345
        star('gilt', loft([[(-w, y, 0.034), (0, y, 0.034 + 0.75 * w), (w, y, 0.034)] for y, w in ((0.075, 0.050), (0.20, 0.052), (long, 0.0015))]), T)
    star('bronze', upright(lathe([(0, -0.05), (0.095, -0.05), (0.095, 0.020), (0.080, 0.045), (0, 0.045)], 28)))
    m, teeth = 14, []
    for k in range(m):                                           # saw teeth: they let it wind one way until something drops between them
        a0, a1 = TAU * k / m, TAU * (k + 1) / m
        teeth += [(0.222 * math.sin(a0), 0.222 * math.cos(a0)), (0.166 * math.sin(a0 + 0.02), 0.166 * math.cos(a0 + 0.02)), *[((0.166 + 0.056 * q) * math.sin(a0 + (a1 - a0) * q), (0.166 + 0.056 * q) * math.cos(a0 + (a1 - a0) * q)) for q in (0.35, 0.7)]]
    star('ironworn', prism(teeth[::-1], 0.150, 0.192, 'z', bevel=0.004))
    star('bronze', upright(lathe([(0, 0.226), (0.030, 0.224), (0.046, 0.210), (0.050, 0.192), (0.110, 0.196), (0.122, 0.190)], 28)))
    star('iron', upright(lathe([(0.030, -0.50), (0.030, 0.20)], 14)))
    star('oak', upright(lathe([(0, -0.32), (0.19, -0.32), (0.19, -0.295), (0.135, -0.285), (0.135, -0.115), (0.19, -0.105), (0.19, -0.08), (0, -0.08)], 24)))
    star('rope', [geo(turn(ring(0.150, 0.0135, 20, 4), 'x', 90)).xf(shift(0, 0, -0.268 + 0.026 * k)) for k in range(6)])
    for z in (0.14, 0.86):                                        # what it turns in
        put('bronze', upright(lathe([(0.032, -0.045), (0.062, -0.040), (0.062, 0.040), (0.032, 0.045)], 20)), shift(0, HUB, z - 0.02) if z < 0.5 else shift(0, HUB, 0.30))
    put('oak', block(-0.67, 0.67, HUB - 0.12, HUB - 0.03, 0.08, 0.18, bevel=0.010), grain='x', dice=0.5)
    # The catch: it hangs from the beam and drops between two teeth.
    P = E @ shift(-0.24, 1.90, 0.791)
    room.pivot('catch', spot(P))
    room.add('ironworn', geo(loft([[(x + sx * w, y, sz * 0.017) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y, w in ((0.0, 0.035, 0.016), (0.0, -0.05, 0.030), (0.045, -0.20, 0.024), (0.108, -0.33, 0.017), (0.160, -0.415, 0.006))])), P, to='catch')
    room.add('gilt', upright(lathe([(0, -0.030), (0.046, -0.026), (0.046, 0.020), (0.030, 0.032), (0, 0.036)], 22)), P, to='catch')
    room.add('bronze', geo(ball(0.040, (-0.115, -0.075, 0), 2)), P, to='catch')
    room.add('iron', tube([(0, -0.015, 0), (-0.06, -0.05, 0), (-0.115, -0.075, 0)], 0.009, 7), P, to='catch')
    put('iron', [block(-0.275, -0.205, 1.86, 2.18, 0.745, 0.768, bevel=0.004)])
    room.spot('drops', spot(E, -0.07, 1.485, 0.80))
    oil(E @ place(-0.30, 0.465, 1.04, -60), 1.9, 0.9, lift=0.10)
    # The rope: off the drum, over two wheels, and down to the grille.
    G = at(X1, 0, GATE, 270)
    one, two = spot(E, -0.40, 2.90, 0.38), spot(G, 0.045, 2.90, 0.38)
    room.add('rope', [tube([spot(E, -0.149, HUB + 0.03, 0.44), (one[0], one[1] - 0.02, one[2] + 0.06)], 0.011, 7, caps=False), tube([(one[0], one[1] + 0.055, one[2]), (two[0], two[1] + 0.055, two[2])], 0.011, 7, caps=False)])
    for p in (one, two):
        Q = at(*p, 270)
        room.add('bronze', upright(lathe([(0, -0.020), (0.058, -0.020), (0.046, 0.0), (0.058, 0.020), (0, 0.020)], 24)), Q)
        room.add('iron', [block(-0.016, 0.016, -0.03, 0.10, z - 0.004, z + 0.004, bevel=0.002) for z in (-0.028, 0.028)], Q)
        room.add('iron', [tube([(0, 0.10, 0.03), (0, 0.10, -0.37)], 0.013, 8), tube([(0, 0.10, -0.05), (0, -0.16, -0.37)], 0.010, 7)], Q)
        room.add('iron', geo(ball(0.018, (0, 0, 0.034), 1)), Q)
    room.pivot('hoist', (two[0], 2.88, GATE))                    # as long as from the wheel to the ring it holds: the site draws it shorter as the grille goes up
    room.add('rope', tube([(two[0], 2.88, GATE), (two[0], 1.80, GATE)], 0.011, 7, caps=False), to='hoist')
    # What drives it: a case of wheels at its foot, and by day a weight on a chain, after hours the beetle that has been wound up.
    put('gatehouse-walnut', block(-0.40, 0.40, 0.13, 0.44, 0.66, 1.12, bevel=0.012), grain='x', dice=0.3)
    put('oakdark', block(-0.42, 0.42, 0.44, 0.463, 0.64, 1.14, bevel=0.006), grain='x', dice=0.10)
    put('bronze', [block(-0.424, 0.424, 0.444, 0.459, 1.136, 1.145, bevel=0.002), *[block(*sorted((s * 0.415, s * 0.424)), 0.444, 0.459, 0.64, 1.14, bevel=0.002) for s in (-1, 1)]])
    framed(E @ shift(0, 0.285, 1.12), 0.60, 0.17, 'bronze', 0.020, 0.012)
    put('soot', block(-0.30, 0.30, 0.20, 0.37, 1.119, 1.122, bevel=0))
    from interiors.shapes import gear
    room.pivot('works', spot(E, -0.14, 0.285, 1.128))
    room.add('bronze', gear(0.078, 16, 0.010, 5), E @ shift(-0.14, 0.285, 1.128), to='works')
    put('copper', gear(0.058, 12, 0.010, 5), shift(0.005, 0.300, 1.130) @ rot('z', 9))
    put('gilt', gear(0.074, 16, 0.010, 6), shift(0.145, 0.280, 1.126))
    if DAY:
        room.pivot('weight', spot(E, 0.50, 2.16, 0.98))
        Q = E @ shift(0.50, 2.16, 0.98)
        room.add('iron', tube([(0, 0, 0), (0, -0.92, 0)], 0.006, 6), Q, to='weight')
        room.add('lead', lathe([(0, -1.30), (0.050, -1.29), (0.066, -1.26), (0.066, -1.02), (0.050, -0.985), (0.018, -0.965), (0.012, -0.92), (0, -0.915)], 22), Q, to='weight')
        put('iron', tube([(0.50, 2.215, 0.90), (0.50, 2.215, 0.985), (0.50, 2.15, 0.985)], 0.010, 7))
    else:
        B = E @ place(0.02, 0.597, 0.90, 180)
        made = folk.beetle()
        room.pivot('beetle', spot(B))
        for mat, g in made['body']:
            room.add(mat, g, B, to='beetle', tone=0.35 if mat == 'gem' else None)
        K = B @ shift(*folk.key_at())
        room.pivot('key', spot(K))
        for mat, g in made['key']:
            room.add(mat, g, K, to='key')


# -- the tests

def tests():
    N = at(7.5, 0, Z0)                                           # x to the visitor's right, z into the room
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, N @ M, **k)
    H, D, W = 0.86, 0.56, 1.14
    put('gatehouse-walnut', block(-W - 0.04, W + 0.04, H - 0.045, H, 0, D + 0.045, bevel=0.012), grain='x', dice=0.35)
    put('gatehouse-walnut', geo(run_moulding([(0, 0), (0.012, 0), (0.030, 0.025), (0.030, 0.040), (0, 0.040)], (-W, D), (W, D), -1)).xf(shift(0, H - 0.086, 0)), grain='x')
    put('walnutdark', block(-W, W, 0.0, 0.11, 0, D - 0.03, bevel=0.006), grain='x', dice=0.6)
    put('gatehouse-walnut', block(-W, W, 0.11, H - 0.045, 0, D - 0.022, bevel=0), dice=0.5)
    for k in range(4):                                           # doors, a panel of green stone in each
        x = -W + 2 * W * (k + 0.5) / 4
        framed(N @ shift(x, 0.45, D - 0.022), 0.36, 0.44, 'gatehouse-walnut', 0.075, 0.024)
        put('gatehouse-walnut', block(x - 0.182, x + 0.182, 0.228, 0.672, D - 0.024, D - 0.012, bevel=0), dice=0.25)
        put('gatehouse-walnut', block(x - 0.130, x + 0.130, 0.280, 0.620, D - 0.013, D + 0.003, bevel=0.012))
        s = 1 if k % 2 == 0 else -1
        put('bronze', geo(turn(lathe([(0, 0), (0.016, 0), (0.008, 0.010), (0.013, 0.022), (0.009, 0.032), (0, 0.035)], 14), 'x', 90)).xf(shift(x + s * 0.217, 0.47, D + 0.002)))
    # The board of lamps: an arch of them, a hundred and ninety-four, in a frame.
    base, wide, straight, rise = 1.02, 0.875, 0.71, 0.44
    halfway = lambda y: wide if y < straight else wide * math.sqrt(max(0.0, 1 - ((y - straight) / rise) ** 2))
    outline = lambda o: [(-wide - o, -o), (wide + o, -o), *[((wide + o) * math.cos(t), straight + (rise + o) * math.sin(t)) for t in np.linspace(0, math.pi, 25)]]
    put('walnutdark', prism(outline(0.03), 0.0, 0.060, 'z', 0), shift(0, base, 0), dice=0.3, tone=0.2, grain='x')
    inner, outer = outline(0.012), outline(0.085)
    rim = []
    for (a, b), (c, d) in zip(zip(inner, outer), zip(inner[1:] + inner[:1], outer[1:] + outer[:1])):
        rim.append([(a, b), (c, d)])
    rings = [[(*i, 0.0), (*i, 0.082), ((0.45 * i[0] + 0.55 * o[0]), (0.45 * i[1] + 0.55 * o[1]), 0.108), (*o, 0.090), (*o, 0.0)] for i, o in zip(inner, outer)]
    put('gatehouse-walnut', loft(rings, loop=True), shift(0, base, 0), grain='x')
    put('gilt', loft([[(i[0] * q, (i[1] - 0.4) * q + 0.4, z) for q, z in ((1.0, 0.080), (0.985, 0.084), (0.975, 0.066))] for i in inner], loop=True), shift(0, base, 0))
    crest = shift(0, base + straight + rise + 0.062, 0.112)
    put('gilt', loft([[(-w, y, -0.01), (0, y, 0.012 + 0.4 * w), (w, y, -0.01)] for y, w in ((0.0, 0.070), (0.05, 0.080), (0.11, 0.050), (0.19, 0.003))]), crest)
    for s in (-1, 1):
        put('gilt', tube(S.curve([(0, 0.02, 0.01), (s * 0.12, 0.075, 0.015), (s * 0.24, 0.035, 0.012), (s * 0.30, -0.03, 0.008), (s * 0.25, -0.045, 0.01)], 4), 0.013, 7), crest)
    def rows(step):
        some = [((k + 0.5 * (j % 2)) * step, 0.050 + step * 0.866 * j) for j in range(20) for k in range(-12, 13)]
        return [(halfway(y + 0.030) - abs(x), x, y) for x, y in some if y + 0.045 < straight + rise and halfway(y + 0.030) - 0.040 > abs(x)]
    spots = next(rows(q) for q in np.linspace(0.112, 0.080, 330) if len(rows(q)) >= 194)      # as wide apart as so many can stand
    spots = sorted(sorted(spots, reverse=True)[:194], key=lambda p: (p[2], p[1]))
    room.spot('lamps', [round(v, 4) for _, x, y in spots for v in spot(N, x, base + y, 0.062)])
    # The commit: a tablet of clay in a rest of bronze, broken down its middle. The half that is the source lifts out.
    R = N @ shift(0, H, 0.33) @ rot('x', -28)
    crack = [(0.004, 0.0), (0.020, 0.05), (-0.010, 0.10), (0.014, 0.155), (-0.006, 0.21), (0.010, 0.27)]
    for s, name in ((-1, 'still'), (1, 'source')):
        edge = [(x + s * 0.0035, y) for x, y in crack]
        o = [*edge, (s * 0.30, 0.27), (s * 0.31, 0.26), (s * 0.31, 0.01), (s * 0.30, 0.0)]
        if s > 0:
            room.pivot('source', spot(R, 0.155, 0.035, 0.0))
        room.add('clay', prism(o[::-s] if s < 0 else o[::-1], 0.0, 0.034, 'z', bevel=0.005), R @ shift(0, 0.035, 0), to=name, tone=0.25 if s < 0 else 0.6, dice=0.12, lit_at=(0, 0.01, 0.03) if s > 0 else None)
    room.spot('halves', ways(R @ shift(0, 0.17, 0.0355)))
    room.add('bronze', [block(-0.335, 0.335, 0.0, 0.030, -0.012, 0.060, bevel=0.005), block(-0.335, 0.335, 0.030, 0.052, 0.046, 0.060, bevel=0.004)], R, grain='x')
    room.add('bronze', [tube([(s * 0.24, 0.02, -0.01), (s * 0.24, 0.24, -0.012)], 0.010, 8) for s in (-1, 1)] + [tube([(-0.24, 0.23, -0.012), (0.24, 0.23, -0.012)], 0.010, 8)], R)
    put('bronze', [tube([(s * 0.24, H + 0.20, 0.225), (s * 0.24, H + 0.006, 0.09)], 0.009, 8) for s in (-1, 1)])
    # What it found, on a sheet that leans beside it; past commits in their rack on the other side.
    L = N @ place(0.76, H, 0.36, -10) @ rot('x', -34)
    room.add('bronze', [block(-0.25, 0.25, 0.0, 0.018, -0.008, 0.032, bevel=0.004), tube([(0, 0.01, -0.006), (0, 0.26, -0.008)], 0.008, 7)], L, grain='x')
    room.add('parch', block(-0.215, 0.215, 0.018, 0.290, 0.0, 0.006, bevel=0), L, tone=0.75, dice=0.12)
    room.spot('found', ways(L @ shift(0, 0.154, 0.0075)))
    q = rng('rack')
    put('oak', [block(-1.02, -0.50, H, H + 0.022, 0.22, 0.44, bevel=0.006)], grain='x')
    put('oak', [block(x - 0.008, x + 0.008, H + 0.022, H + 0.16, 0.23, 0.43, bevel=0.004) for x in (-1.01, -0.51)])
    for k in range(9):
        x = -0.965 + 0.050 * k
        put('clay', block(-0.011, 0.011, 0, 0.19 + 0.02 * q.random(), -0.085, 0.085, bevel=0.004), shift(x, H + 0.022, 0.33) @ rot('z', -5 - 5 * q.random()), tone=q.random())
    have.candle(N @ shift(-0.40, H, 0.46), LAMP, True, 0.09)
    room.spot('board', spot(N, 0, base + 0.5, 0.55))


# -- six knobs and one bar

def knobs():
    K = at(8.2, 0, Z1, 180)                                      # x to the visitor's right, which is west
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, K @ M, **k)
    w, y0, y1 = 0.60, 0.94, 1.98
    put('walnutdark', block(-w, w, y0, y1, 0.0, 0.035, bevel=0), grain='x', dice=0.25)
    framed(K @ shift(0, (y0 + y1) / 2, 0.0), 2 * w, y1 - y0, 'gatehouse-walnut', 0.060, 0.070)
    put('gatehouse-walnut', geo(run_moulding([(0, 0), (0.02, 0), (0.055, 0.035), (0.075, 0.050), (0.075, 0.075), (0, 0.075)], (-w - 0.06, 0.06), (w + 0.06, 0.06), -1)).xf(shift(0, y1 + 0.06, 0)), grain='x')
    put('gatehouse-walnut', [prism([(0, 0), (0.12, 0), (0.105, -0.03), (0.03, -0.12), (0, -0.17)], s * 0.5 - 0.022, s * 0.5 + 0.022, 'x', bevel=0.005) for s in (-1, 1)], shift(0, y0 - 0.055, 0))
    # The rule: one bar from top to bottom that no rod goes past, and beyond it the plate that says why.
    put('gilt', [block(0.205, 0.240, y0 + 0.03, y1 - 0.17, 0.035, 0.105, bevel=0.007)], dice=0.2)
    put('bronze', [geo(ball(0.024, (0.2225, y, 0.075), 2)) for y in (y0 + 0.028, y1 - 0.168)])
    for k in range(6):
        y = y1 - 0.265 - 0.132 * k
        room.pivot('knob%d' % k, spot(K, -0.12, y, 0.062))
        T = K @ shift(-0.12, y, 0.062)
        room.add('ironworn', geo(turn(lathe([(0, -0.10), (0.0105, -0.10), (0.0105, 0.145), (0, 0.150)], 12), 'z', -90)), T, to='knob%d' % k, grain='x')
        room.add('bronze', geo(turn(lathe([(0.0105, -0.045), (0.022, -0.050), (0.034, -0.070), (0.036, -0.090), (0.026, -0.112), (0, -0.118)], 18), 'z', -90)), T, to='knob%d' % k)
        room.add('gilt', geo(turn(lathe([(0.0105, 0.122), (0.017, 0.127), (0.017, 0.144), (0, 0.150)], 14), 'z', -90)), T, to='knob%d' % k)
        room.add('ironworn', [tube([(-0.080, 0.050, 0), (-0.080, -0.050, 0)], 0.0075, 7), *[geo(ball(0.0115, (-0.080, s * 0.052, 0), 1)) for s in (-1, 1)]], T, to='knob%d' % k)
        for x in (0.015, 0.135):
            put('bronze', block(x - 0.012, x + 0.012, y - 0.022, y + 0.022, 0.035, 0.092, bevel=0.004))
    room.spot('knobs', ways(K @ shift(0, (y0 + y1) / 2, 0.0365)))


# -- what it needs from its keeper

def asks():
    A = at(6.3, 0, Z1, 180)
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, A @ M, **k)
    w, y0, y1 = 0.46, 1.10, 2.10
    put('gatehouse-pane', block(-w, w, y0, y1, 0.012, 0.018, bevel=0), only=[(0, 0, -1)], ghost=True)
    framed(A @ shift(0, (y0 + y1) / 2, 0.0), 2 * w, y1 - y0, 'lacquer', 0.075, 0.085)
    put('lacquer', block(-w - 0.10, w + 0.10, y1 + 0.075, y1 + 0.215, 0.0, 0.165, bevel=0.012), grain='x', dice=0.4)      # the case its roller is in
    put('gilt', [block(-w - 0.08, w + 0.08, y, y + 0.010, 0.164, 0.168, bevel=0) for y in (y1 + 0.095, y1 + 0.185)], grain='x')
    room.pivot('blind', spot(A, 0, y1 + 0.075, 0.098))
    n = 12
    room.add('parch', geo(loft([[(x, y1 + 0.075 - (y1 - y0 + 0.055) * k / n, 0.098 + 0.004 * math.sin(2.1 * k) + dz) for x in np.linspace(-w - 0.015, w + 0.015, 7) for dz in (0.0,)] for k in range(n + 1)], caps=False, ring_closed=False)), A, to='blind', tone=0.15)
    room.add('parch', geo(loft([[(x, y1 + 0.075 - (y1 - y0 + 0.055) * k / n, 0.094) for x in np.linspace(w + 0.015, -w - 0.015, 7)] for k in range(n + 1)], caps=False, ring_closed=False)), A, to='blind', tone=0.15)
    room.spot('stale', ways(A @ shift(0, (y0 + y1) / 2 + 0.01, 0.104)))
    room.spot('live', ways(A @ shift(0, (y0 + y1) / 2, 0.021)))
    room.pivot('batten', spot(A, 0, y0 + 0.02, 0.098))
    room.add('gatehouse-walnut', block(-w - 0.030, w + 0.030, y0 - 0.002, y0 + 0.030, 0.086, 0.112, bevel=0.006), A, to='batten', grain='x')
    room.add('bronze', [geo(ball(0.016, (s * (w + 0.035), y0 + 0.014, 0.099), 1)) for s in (-1, 1)] + [ring_at(0, y0 - 0.035, 0.026, 0.005).xf(shift(0, 0, 0.112))], A, to='batten')
    # Under it a ledge: a bell to call with, a stamp, wax, a pen.
    put('oak', block(-w - 0.10, w + 0.10, 0.90, 0.935, 0.0, 0.30, bevel=0.010), grain='x', dice=0.3)
    put('oak', [prism([(0, 0), (0.25, 0), (0.22, -0.035), (0.05, -0.20), (0, -0.26)], s * 0.40 - 0.022, s * 0.40 + 0.022, 'x', bevel=0.006) for s in (-1, 1)], shift(0, 0.90, 0))
    B = A @ shift(0.40, 0.935, 0.17)
    room.add('bronze', [lathe([(0, 0), (0.055, 0), (0.058, 0.006), (0.030, 0.014), (0, 0.014)], 22), tube(S.curve([(0.048, 0.01, 0), (0.055, 0.13, 0), (0.030, 0.205, 0), (0.0, 0.215, 0)], 5), 0.006, 8)], B)
    room.pivot('bell', spot(B, 0, 0.208, 0))
    room.add('gilt', lathe([(0, -0.012), (0.014, -0.014), (0.026, -0.030), (0.032, -0.065), (0.044, -0.095), (0.050, -0.104), (0.046, -0.107), (0.034, -0.090), (0, -0.075)], 22), B @ shift(0, 0.208, 0), to='bell')
    room.add('iron', [tube([(0, -0.03, 0), (0, -0.10, 0)], 0.003, 5), geo(ball(0.0095, (0, -0.108, 0), 1))], B @ shift(0, 0.208, 0), to='bell')
    room.add('gatehouse-walnut', lathe([(0, 0.035), (0.012, 0.035), (0.010, 0.06), (0.018, 0.085), (0.016, 0.105), (0, 0.112)], 14), A @ shift(0.20, 0.935, 0.18))
    room.add('bronze', lathe([(0, 0), (0.022, 0), (0.022, 0.030), (0.012, 0.038), (0, 0.038)], 18), A @ shift(0.20, 0.935, 0.18))
    room.add('domus-red', block(-0.045, 0.045, 0, 0.012, -0.007, 0.007, bevel=0.003), A @ place(0.09, 0.935, 0.15, 24), grain='x')
    room.add('paper', [block(-0.10, 0.10, 0.0015 * k, 0.0015 * k + 0.0012, -0.07, 0.07, bevel=0) for k in range(4)], A @ place(-0.16, 0.935, 0.16, 7), tone=0.6)
    room.add('feather', geo(loft([[(x, 0.016 + 0.30 * x * x, -0.010 * q), (x, 0.018 + 0.30 * x * x, 0.0), (x, 0.016 + 0.30 * x * x, 0.012 * q)] for x, q in ((-0.10, 0.05), (-0.03, 0.10), (0.0, 0.9), (0.06, 1.2), (0.11, 0.8), (0.14, 0.05))])), A @ place(-0.15, 0.935, 0.17, 30), tone=0.7)
    oil(A @ place(-0.42, 0.935, 0.15, 60), 1.4, 0.95, lift=0.09)
    room.spot('pane', spot(A, 0, 1.6, 0.6))


# -- the desk

def desk():
    D = at(7.5, 0, 142.95, 270)                                  # x to the south, z toward whoever comes in
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, D @ M, **k)
    H, w, d = 0.80, 0.70, 0.38
    put('gatehouse-walnut', block(-w, w, H - 0.035, H, -d, d, bevel=0.012), grain='x', dice=0.25)
    put('leather', block(-w + 0.065, w - 0.065, H, H + 0.0022, -d + 0.060, d - 0.060, bevel=0), dice=0.12, tone=0.25)
    put('gilt', [block(-w + 0.075, w - 0.075, H + 0.0022, H + 0.0046, z - 0.003, z + 0.003, bevel=0) for z in (-d + 0.075, d - 0.075)] + [block(x - 0.003, x + 0.003, H + 0.0022, H + 0.0046, -d + 0.075, d - 0.075, bevel=0) for x in (-w + 0.08, w - 0.08)])
    put('gatehouse-walnut', [block(-w + 0.05, w - 0.05, H - 0.155, H - 0.035, s * (d - 0.06) - 0.011, s * (d - 0.06) + 0.011, bevel=0.004) for s in (-1, 1)], grain='x', dice=0.3)
    put('gatehouse-walnut', [block(s * (w - 0.06) - 0.011, s * (w - 0.06) + 0.011, H - 0.155, H - 0.035, -d + 0.06, d - 0.06, bevel=0.004) for s in (-1, 1)], grain='z', dice=0.3)
    for x in (-0.31, 0.31):                                      # two drawers toward the door
        framed(D @ shift(x, H - 0.095, d - 0.050), 0.44, 0.062, 'walnutdark', 0.014, 0.010)
        put('bronze', geo(turn(lathe([(0, 0), (0.015, 0), (0.008, 0.010), (0.014, 0.022), (0.009, 0.032), (0, 0.035)], 14), 'x', 90)).xf(shift(x, H - 0.095, d - 0.050)))
    for sx in (-1, 1):
        for sz in (-1, 1):
            put('gatehouse-walnut', turned(H - 0.035, 0.042, 18), shift(sx * (w - 0.07), 0, sz * (d - 0.07)))
    put('gatehouse-walnut', [block(-w + 0.07, w - 0.07, 0.15, 0.185, -0.022, 0.022, bevel=0.008)], grain='x', dice=0.5)
    put('gatehouse-walnut', [block(s * (w - 0.07) - 0.020, s * (w - 0.07) + 0.020, 0.15, 0.185, -d + 0.07, d - 0.07, bevel=0.008) for s in (-1, 1)], grain='z')
    # The contract, on a rest: two fat halves of leaves, one leaf that turns.
    B = D @ shift(0, H, 0.06) @ rot('x', 13)
    room.add('gatehouse-walnut', [block(-0.33, 0.33, 0.0, 0.016, -0.215, 0.215, bevel=0.005), block(-0.33, 0.33, 0.014, 0.034, 0.200, 0.215, bevel=0.004)], B, grain='x', dice=0.2)
    room.add('gatehouse-walnut', prism([(-0.215, 0.002), (0.215, 0.002), (-0.215, -0.095)][::-1], -0.30, 0.30, 'x', bevel=0), B, grain='x')
    room.add('domus-red', block(-0.285, 0.285, 0.016, 0.022, -0.195, 0.197, bevel=0.002), B)
    rows = [(0.0, 0.041), (0.012, 0.0475), (0.060, 0.056), (0.130, 0.053), (0.210, 0.045), (0.262, 0.038)]
    for s in (-1, 1):
        room.add('paper', loft([[(s * x, y, z) for x, y in rows] + [(s * 0.262, 0.023, z), (0.0, 0.023, z)] for z in np.linspace(-0.180, 0.180, 7)]), B, tone=0.55)
    room.spot('book', [*spot(B, 0, 0.0515, 0), *(float(v) for v in B[:3, 0]), *(float(v) for v in B[:3, 1]), *(float(v) for v in B[:3, 2])])
    room.pivot('page', spot(B, 0, 0.050, 0))
    room.add('paper', [geo(loft([[(x, y, z) for x, y in ((0.004, 0.0465), (0.018, 0.0520), (0.060, 0.0600), (0.130, 0.0570), (0.210, 0.0490), (0.258, 0.0425))][::q] for z in np.linspace(-0.178, 0.178, 5)], caps=False, ring_closed=False)) for q in (1, -1)], B, to='page', tone=0.6, lit_at=(0, 0.5, 0))
    room.add('cloth', [tube([(0.004, 0.048, -0.18), (0.008, 0.052, 0.05), (0.014, 0.046, 0.19), (0.020, 0.022, 0.225), (0.022, -0.015, 0.236)], 0.0032, 5)], B)
    # Round it: coins told into piles, a seal and its wax, ink and a pen, a lamp, half a loaf, the keys.
    q = rng('coins')
    coin = geo(lathe([(0, 0), (0.0145, 0), (0.0155, 0.0015), (0.0145, 0.0032), (0, 0.0030)], 12))
    for k, (x, z, n) in enumerate(((0.42, 0.20, 9), (0.465, 0.165, 6), (0.425, 0.120, 12), (0.475, 0.10, 4), (0.51, 0.205, 3), (0.545, 0.14, 7))):
        for j in range(n):
            put('gilt' if k % 3 else 'ironworn', coin, place(x + 0.0016 * (q.random() - 0.5), H + 0.0022 + 0.0033 * j, z + 0.0016 * (q.random() - 0.5), 360 * q.random()), tone=q.random())
    for k in range(7):
        put('gilt' if k % 2 else 'copper', coin, place(0.36 + 0.24 * q.random(), H + 0.0022, 0.245 + 0.05 * q.random(), 0))
    put('bronze', bowl(0.075, 0.040, 26), shift(0.50, H + 0.002, -0.08))
    for k in range(9):
        a = 2.4 * k
        put('gilt', coin, shift(0.50 + 0.030 * math.cos(a), H + 0.016 + 0.004 * k, -0.08 + 0.030 * math.sin(a)) @ rot('x', 24 * math.sin(a * 2)) @ rot('z', 20 * math.cos(a)))
    I = D @ shift(-0.45, H + 0.002, -0.02)
    room.add('glaze', lathe([(0, 0), (0.036, 0), (0.042, 0.010), (0.040, 0.040), (0.026, 0.052), (0.024, 0.060), (0.018, 0.060), (0.017, 0.046), (0, 0.044)], 22), I, tone=0.55)
    room.add('soot', cylinder(0.018, 0.002, (0, 0.052, 0), 16, 0), I)
    room.add('feather', geo(loft([[(0.02 + 0.10 * t, 0.05 + 0.26 * t, -0.014 * w), (0.023 + 0.10 * t, 0.05 + 0.26 * t, 0), (0.02 + 0.10 * t, 0.05 + 0.26 * t, 0.016 * w)] for t, w in ((0, 0.06), (0.25, 0.10), (0.33, 0.8), (0.6, 1.3), (0.85, 1.0), (1.0, 0.05))])), I, tone=0.75)
    room.add('domus-red', [block(-0.055, 0.055, 0, 0.013, -0.008, 0.008, bevel=0.003), lathe([(0, 0), (0.020, 0), (0.023, 0.003), (0.014, 0.006), (0, 0.005)], 16)][:1], D @ place(-0.50, H + 0.002, 0.14, 30), grain='x')
    room.add('bronze', [lathe([(0, 0), (0.019, 0), (0.019, 0.022), (0.010, 0.030), (0.011, 0.055), (0.017, 0.068), (0.012, 0.082), (0, 0.085)], 18)], D @ shift(-0.41, H + 0.002, 0.13))
    lamp_on(D @ shift(-0.47, H + 0.002, -0.21))
    put('domus-crust', S.mould(S.blend(0.02, S.ell((0, 0.030, 0), (0.085, 0.034, 0.058)), S.ell((0.03, 0.036, 0.01), (0.055, 0.032, 0.045))), 0.0085, 420), place(0.33, H + 0.002, -0.235, 24), tone=None)
    put('domus-blue', [lathe([(0, 0), (0.030, 0), (0.034, 0.006), (0.034, 0.082), (0.030, 0.085), (0.028, 0.080), (0.027, 0.012), (0, 0.010)], 22), tube(S.curve([(0.033, 0.070, 0), (0.060, 0.066, 0), (0.060, 0.026, 0), (0.033, 0.020, 0)], 4), 0.0058, 7)], place(0.17, H + 0.002, -0.27, 200))
    stool(at(8.28, 0, 143.0, 90))


def lamp_on(M):
    """The desk's lamp: by day a bronze one with a flame, after hours a stem with a green glass shade."""
    if DAY:
        room.add('bronze', lathe([(0, 0), (0.052, 0), (0.055, 0.006), (0.022, 0.018), (0.012, 0.045), (0.017, 0.060), (0.011, 0.085), (0.012, 0.150), (0.030, 0.165), (0.044, 0.170), (0, 0.172)], 22), M)
        oil(M @ place(0, 0.170, 0, -30), 1.5, 0.85, lift=0.06)
        return
    room.add('bronze', lathe([(0, 0), (0.070, 0), (0.074, 0.008), (0.050, 0.020), (0.016, 0.030), (0.010, 0.060), (0.016, 0.075), (0.009, 0.095), (0.009, 0.300), (0.016, 0.310), (0, 0.316)], 24), M)
    room.add('gatehouse-shade', lathe([(0.028, 0.318), (0.060, 0.306), (0.088, 0.284), (0.108, 0.256), (0.118, 0.228), (0.113, 0.228), (0.102, 0.254), (0.056, 0.298), (0.026, 0.310)], 30), M, ghost=True, soft=True)
    room.add('gem', geo(ball(0.022, (0, 0.250, 0), 2)), M, tone=0.9, ghost=True)
    room.point(LAMP, spot(M, 0, 0.225, 0), 26, 0.03)


def stool(M):
    room.add('oak', lathe([(0, 0.44), (0.165, 0.44), (0.178, 0.450), (0.176, 0.474), (0.150, 0.470), (0, 0.462)], 28), M, grain='x', dice=0.2)
    for k in range(3):
        a = TAU * (k + 0.2) / 3
        room.add('oak', tube([(0.10 * math.cos(a), 0.445, 0.10 * math.sin(a)), (0.165 * math.cos(a), 0, 0.165 * math.sin(a))], [0.020, 0.014], 10), M)
    room.add(CLOTH, geo(loft([[(q * math.cos(t), 0.468 + y, q * math.sin(t)) for t in (TAU * i / 22 for i in range(22))] for y, q in ((0.0, 0.140), (0.012, 0.156), (0.030, 0.150), (0.040, 0.110), (0.042, 0.02))])), M, tone=0.4)


# -- the watch's corner

def watch():
    B = at(X0, 0, 144.12, 90)                                    # x to the north, z into the room
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, B @ M, **k)
    from interiors.things import boards
    put('deal', boards(-0.64, 0.64, 0.415, 0.46, 0.03, 0.47, 3, 'x', 0.009), grain='x', dice=0.3)
    for x in (-0.50, 0.50):
        put('deal', prism([(0.05, 0), (0.45, 0), (0.43, 0.07), (0.37, 0.20), (0.42, 0.415), (0.08, 0.415), (0.13, 0.20), (0.07, 0.07)], x - 0.022, x + 0.022, 'x', bevel=0.007))
    put('deal', block(-0.48, 0.48, 0.15, 0.20, 0.235, 0.262, bevel=0.006), grain='x')
    if DAY:
        for mat, g in folk.watch()[:-1]:                          # his gloves stay on him: at this size they read as a lump
            room.add(mat, g, B @ shift(0, 0.462, 0.25), soft=hasattr(g, 'N'))
    else:
        for mat, g in folk.boar():
            mat = {'domus-coat': 'gatehouse-coat', 'felt': 'gatehouse-wool', 'rope': 'gatehouse-linen'}.get(mat, mat)      # its cloth is too fine a weave for a figure's seams
            room.add(mat, g, B @ shift(0.02, 0, 0.26), soft=hasattr(g, 'N'))
    room.point(LAMP, (5.95, 1.75, 143.55), 16 if DAY else 26, 0.25)      # the wheel of candles stands over it, and its own rim keeps their light off this corner
    # The keys of the gate, each on its hook, one hook empty.
    K = B @ shift(0.02, 1.74, 0.0)
    room.add('verde' if DAY else 'porphyry', block(-0.49, 0.49, -0.20, 0.20, 0.0, 0.020, bevel=0), K, grain='x', dice=0.12)
    framed(K @ shift(0, 0, 0.0), 0.98, 0.40, 'oak', 0.040, 0.036)
    q = rng('keys')
    for j in range(2):
        for k in range(6):
            x, y = -0.40 + 0.16 * k, 0.145 - 0.19 * j
            room.add('iron', tube([(x, y, 0.02), (x, y, 0.046), (x, y + 0.010, 0.050)], 0.0036, 6), K)
            if (j, k) == (1, 4):
                continue
            size, mat = 1.02 + 0.30 * q.random(), ('bronze', 'ironworn', 'iron')[(j + k) % 3]
            T = K @ shift(x, y + 0.004, 0.036) @ rot('z', 5 * (q.random() - 0.5)) @ np.diag([size, size, size, 1.0])
            room.add(mat, geo(turn(ring(0.020, 0.0042, 14, 6), 'x', 90)).xf(shift(0, -0.020, 0)), T)
            room.add(mat, [tube([(0, -0.038, 0), (0, -0.128, 0)], 0.0045, 7), block(0.0, 0.026, -0.127, -0.117, -0.003, 0.003, bevel=0.001), block(0.0, 0.021 if k % 2 else 0.028, -0.107, -0.098, -0.003, 0.003, bevel=0.001), lathe([(0.004, -0.046), (0.0075, -0.043), (0.004, -0.040)], 8)], T)
    if DAY:                                                       # the watch's dog, by the fire
        for mat, g in folk.hound():
            room.add('gatehouse-coat' if mat == 'domus-coat' else mat, g, at(9.92, 0, 140.77, 285), soft=hasattr(g, 'N'))


def stopped():
    """In the corner: a loop that has been dead for days, under glass, and a needle beside it that is still being kicked."""
    M = at(5.12, 0, 145.10, 135)
    room.add('stone', lathe([(0, 0), (0.215, 0), (0.215, 0.05), (0.185, 0.075), (0.165, 0.10), (0.160, 0.80), (0.180, 0.84), (0.215, 0.865), (0.215, 0.92), (0.176, 0.92), (0.10, 0.92), (0, 0.92)], 32), M, dice=0.4, soft=True)
    P = M @ shift(0, 0.92, 0)
    room.add('gatehouse-walnut', lathe([(0, 0), (0.165, 0), (0.170, 0.008), (0.160, 0.024), (0, 0.026)], 32), P)
    room.spot('jar', spot(P))                                     # its glass is the site's: one sees through that
    room.add('bronze', lathe([(0.004, 0.345), (0.014, 0.350), (0.016, 0.364), (0.008, 0.374), (0, 0.376)], 14), P)
    W = P @ shift(0, 0.155, 0) @ rot('z', 13)
    room.add('ironworn', upright(lathe([(0.082, -0.006), (0.095, -0.006), (0.095, 0.006), (0.082, 0.006), (0.082, -0.006)], 32)), W)
    for k in range(8):
        room.add('copper', loft([[(-w, y, 0.0), (0, y, 0.009), (w, y, 0.0), (0, y, -0.009)] for y, w in ((0.0, 0.012), (0.03, 0.011), (0.088, 0.003))]), W @ rot('z', 45 * k))
    room.add('ironworn', tube([(0, 0.03, -0.022), (0, 0.15, -0.022)], 0.006, 8), P)
    room.pivot('beat', spot(P, 0.0, 0.060, 0.090))
    room.add('gilt', [tube([(0, 0, 0), (0, 0.062, 0)], [0.0030, 0.0010], 6), geo(ball(0.0055, (0, 0, 0), 1))], P @ shift(0, 0.060, 0.090), to='beat')
    room.add('paper', geo(prism([(0.075 * math.cos(t), 0.075 * math.sin(t)) for t in np.linspace(0.45, math.pi - 0.45, 26)] + [(-0.05, 0.004), (0.05, 0.004)], 0, 0.002, 'z', 0)), P @ shift(0, 0.052, 0.080), tone=0.6)
    C = P @ shift(0, -0.075, 0.219)
    room.add('paper', block(-0.105, 0.105, -0.058, 0.058, 0, 0.003, bevel=0), C, tone=0.7)
    room.add('bronze', [geo(ball(0.005, (s * 0.095, 0.048, 0.003), 1)) for s in (-1, 1)], C)
    room.spot('dead', ways(C @ shift(0, 0, 0.0045)))


def spears():
    N = at(5.32, 0, Z0)
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, N @ M, **k)
    put('oak', [block(-0.40, 0.40, y, y + 0.06, 0.05, 0.13, bevel=0.010) for y in (0.42, 1.30)] + [block(-0.40, 0.40, 0.42, 0.45, 0.13, 0.22, bevel=0.006)] + [block(-0.40, 0.40, 0, 0.08, 0.04, 0.34, bevel=0.012)], grain='x', dice=0.4)
    put('oak', [block(s * 0.36 - 0.035, s * 0.36 + 0.035, 0.08, 1.50, 0.02, 0.09, bevel=0.010) for s in (-1, 1)], dice=0.5)
    for k, x in enumerate((-0.24, -0.08, 0.10, 0.25)):
        T = shift(x, 0.08, 0.212) @ rot('x', -2.7) @ rot('z', 2.0 * (k - 1.5))
        put('deal', tube([(0, (2.02 - 0.07 * (k % 2)) * j / 8, 0) for j in range(9)], 0.0140, 8), T, tone=0.2 + 0.2 * k)
        y = 2.0 - 0.07 * (k % 2)
        put('ironworn', loft([[(-w, yy, 0), (0, yy, 0.30 * w + 0.002), (w, yy, 0), (0, yy, -0.30 * w - 0.002)] for yy, w in ((y + 0.06, 0.008), (y + 0.10, 0.030), (y + 0.16, 0.026), (y + 0.27, 0.001))]), T)
        put('iron', lathe([(0.013, y - 0.05), (0.017, y - 0.04), (0.013, y + 0.07), (0, y + 0.07)], 10), T)
    for x, z, yaw, tilt, paint in ((-0.10, 0.30, 4, -13, 'domus-red' if DAY else 'domus-blue'), (0.33, 0.40, -14, -16, 'domus-blue' if DAY else 'domus-green')):      # two shields that lean on it
        T = place(x, 0.345, z, yaw) @ rot('x', tilt)
        dome = [(0.0, 0.085), (0.075, 0.078), (0.17, 0.060), (0.255, 0.030)]
        put(paint, upright(lathe(dome, 36)), T, tone=0.5, dice=0.12)
        put('bronze', upright(lathe([(0.250, 0.024), (0.258, 0.040), (0.280, 0.030), (0.286, 0.010), (0.272, 0.0), (0.250, 0.010)], 40)), T)
        put('gilt', upright(lathe([(0, 0.140), (0.022, 0.134), (0.045, 0.112), (0.056, 0.088), (0.074, 0.082), (0.078, 0.074)], 28)), T)
        for k in range(8):
            put('gilt', loft([[(-w, y, z0), (0, y, z0 + 0.007), (w, y, z0)] for y, w, z0 in ((0.082, 0.013, 0.079), (0.14, 0.016, 0.069), (0.225, 0.002, 0.043))]), T @ rot('z', 45 * k + 22))


# -- the watchman, and the painted gate's name

STAND, GAZE = 1.10, -54                                        # how high he stands, and which way he looks: to whoever comes in, his shoulders a little more to the room
FOOT = [(0, 0), (0.0815, 0), (0.0825, 0.010), (0.0785, 0.017), (0.0660, 0.022), (0.0520, 0.031), (0.0478, 0.042), (0.0500, 0.051), (0.0600, 0.058), (0.0668, 0.062), (0.0668, 0.073), (0.0600, 0.0765), (0, 0.0765)]
MIDDLE = (0.0247, 0.0215)                                      # of his foot, from the axis through his head


def watchman():
    M = at(8.92, 0, Z0 + 0.25)
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **k)
    put('stone', block(-0.215, 0.215, 0, 0.10, -0.215, 0.215, bevel=0.012), grain='x', dice=0.3)
    put('stone', block(-0.180, 0.180, 0.10, STAND - 0.095, -0.180, 0.180, bevel=0.009), dice=0.22)
    put('stone', loft([[(sx * q, y, sz * q) for sx, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for y, q in ((STAND - 0.095, 0.182), (STAND - 0.070, 0.200), (STAND - 0.050, 0.212))]))
    put('stone', block(-0.220, 0.220, STAND - 0.050, STAND, -0.220, 0.220, bevel=0.010), grain='x', dice=0.062)      # finely, or the shade under him runs out over it in wedges
    G = M @ place(0, STAND, 0, GAZE)
    G = G @ shift(-MIDDLE[0], 0, -MIDDLE[1])
    room.pivot('bust', spot(G))
    # A turned foot stands in the place of the scan's own, on the same line; and what of his back nobody can see from the floor is left out, but for the row next to what is seen.
    skin = cast('bearded-man')
    T, V, N = skin.L.reshape(-1, 3), skin.V.copy(), skin.N.reshape(-1, 3, 3).copy()
    out = np.hypot(V[:, 0], V[:, 2])
    fringe = np.flatnonzero((np.abs(V[:, 1] - 0.535) < 0.030) & (V[:, 2] > 0.03))
    for k, usual in [(k, np.median(out[np.linalg.norm(V - V[k], axis=1) < 0.014])) for k in fringe]:      # where the drill went in, in so few triangles, is a torn hole: a shallow one in its place
        if out[k] < usual - 0.006:
            V[k, [0, 2]] *= (usual - 0.003) / out[k]
            N[T == k] = [V[k, 0] / usual, 0, V[k, 2] / usual]
    C = V[T]
    F = np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0])
    eyes = np.array([(a, y, b, 1.0) for a in np.linspace(X0 + 0.3, X1 - 0.3, 11) for y in (1.25, 1.6) for b in np.linspace(Z0 + 0.6, Z1 - 0.3, 11)]) @ np.linalg.inv(G).T
    seen = (np.einsum('ijk,ik->ij', eyes[None, :, :3] - C.mean(axis=1)[:, None], F) > 0).any(axis=1)
    rim = np.zeros(len(V), dtype=bool)
    rim[T[seen]] = True
    seen = rim[T].any(axis=1) & np.all(C[:, :, 1] > 0.0700, axis=1) & np.any(C[:, :, 1] > 0.0775, axis=1)
    stump = np.all((C[:, :, 1] < 0.110) & (np.hypot(C[:, :, 0] - MIDDLE[0], C[:, :, 2] - MIDDLE[1]) < 0.078), axis=1)      # what joins him to his foot is ragged in the scan: a plain block
    seen &= ~stump
    room.add('statuary', type(skin)(V, T[seen], N[seen].reshape(-1, 3), skin.K.reshape(-1, 3)[seen].ravel(), skin.ramp, skin.finish), G, to='bust')
    room.add('statuary', block(-0.050, 0.050, 0.0755, 0.122, -0.060, 0.046, bevel=0.003), G @ shift(MIDDLE[0], 0, MIDDLE[1]) @ rot('y', 24), to='bust', tone=0.62)
    room.add('statuary', lathe(FOOT, 28), G @ shift(MIDDLE[0], 0, MIDDLE[1]), to='bust', tone=0.62)
    room.close = ['bust']
    room.spot('name', spot(M, 0, STAND - 0.200, 0.1815))
    room.spot('town', (X1 - 0.004, 1.031, 140.54))


# -- the fire, and the lamps

def brazier():
    c = (9.88, 140.04)
    M = at(c[0], 0, c[1], 20)
    for k in range(3):
        a = TAU * k / 3
        leg = [(0.30 * math.cos(a), 0.0, 0.30 * math.sin(a)), (0.255 * math.cos(a), 0.03, 0.255 * math.sin(a)), (0.17 * math.cos(a), 0.34, 0.17 * math.sin(a)), (0.236 * math.cos(a), 0.676, 0.236 * math.sin(a))]
        room.add('iron', tube(S.curve(leg, 4), 0.014, 8), M)
        room.add('bronze', geo(ball(0.026, (0.30 * math.cos(a), 0.018, 0.30 * math.sin(a)), 2, (1.2, 0.7, 1.2))), M)
    room.add('iron', [geo(ring(0.182, 0.010, 30, 6)).xf(shift(0, 0.32, 0))], M)
    room.add('bronze', lathe([(0, 0.60), (0.10, 0.605), (0.21, 0.645), (0.275, 0.705), (0.300, 0.755), (0.315, 0.760), (0.315, 0.775), (0.290, 0.775), (0.262, 0.715), (0.20, 0.665), (0, 0.635)], 36), M)
    for k in range(12):
        a = TAU * k / 12
        room.add('iron', tube([(0.303 * math.cos(a), 0.765, 0.303 * math.sin(a)), (0.318 * math.cos(a), 0.86, 0.318 * math.sin(a))], 0.0075, 6), M)
    room.add('iron', geo(ring(0.319, 0.0085, 36, 6)).xf(shift(0, 0.862, 0)), M)
    room.add('coal', lathe([(0, 0.742), (0.12, 0.740), (0.22, 0.728), (0.274, 0.735)], 26), M)
    q = rng('coals')
    for k in range(DAY and 58 or 46):
        a, d = q.random() * TAU, math.sqrt(q.random())
        bm = ball(0.021 + 0.017 * q.random(), (0, 0, 0), 1)
        for v in bm.verts:
            v.co *= 1 + 0.22 * (q.random() * 2 - 1)
        hot = d < 0.80
        room.add('ember' if hot else 'coal', bm, M @ place(0.245 * d * math.cos(a), 0.745 + 0.085 * (1 - d * d) * q.random(), 0.245 * d * math.sin(a), 360 * q.random()), ghost=hot)
    room.spot('fire', (c[0], 0.80, c[1]))
    room.point(FIRE, (c[0] - 0.02, 1.06, c[1] + 0.02), 95 if DAY else 150, 0.13)
    room.point(FIRE, (c[0] - 0.08, 0.90, c[1] + 0.10), 26, 0.08)


def crown():
    """Inside the door, over one's head, a wheel of candles on three rods."""
    C = at(5.72, 3.06, MIDZ)
    room.add('bronze', geo(loft([[((0.40 + dr) * math.cos(t), dy, (0.40 + dr) * math.sin(t)) for dr, dy in ((-0.010, -0.020), (0.010, -0.024), (0.016, 0.0), (0.010, 0.024), (-0.010, 0.020))] for t in (TAU * j / 40 for j in range(40))], loop=True)), C)
    room.add('bronze', [tube([(0, 0, 0), (0.39 * math.cos(a), 0, 0.39 * math.sin(a))], 0.007, 6, caps=False) for a in (TAU * k / 4 + 0.4 for k in range(4))], C)
    room.add('gilt', lathe([(0, -0.075), (0.012, -0.066), (0.020, -0.045), (0.046, -0.020), (0.046, 0.012), (0.014, 0.030), (0.010, 0.12), (0, 0.12)], 20), C)
    top = curve(math.pi / 2)[0] - 3.06
    for k in range(3):
        a = TAU * k / 3 + 0.2
        room.add('iron', tube([(0.40 * math.cos(a), 0.02, 0.40 * math.sin(a)), (0.02 * math.cos(a), 0.36, 0.02 * math.sin(a))], 0.0050, 5, caps=False), C)
    room.add('iron', [tube([(0, 0.34, 0), (0, top, 0)], 0.0065, 6, caps=False), lathe([(0, top - 0.03), (0.05, top - 0.02), (0.055, top), (0, top)], 14)], C)
    for k in range(8):
        a = TAU * k / 8 + 0.1
        T = C @ shift(0.40 * math.cos(a), 0.022, 0.40 * math.sin(a))
        room.add('bronze', lathe([(0, 0), (0.014, 0.0), (0.030, 0.014), (0.036, 0.028), (0.030, 0.028), (0, 0.016)], 14), T)
        room.add('wax', lathe([(0, 0.014), (0.0105, 0.014), (0.0100, 0.070), (0, 0.073)], 9), T)
        LIT.extend(spot(T, 0, 0.066, 0))
    room.point(LAMP, spot(C, 0, 0.02, 0), 26 if DAY else 95, 0.32)


def lamps():
    for p, watts in FLAMES:
        room.point(LAMP, p, watts * (9 if DAY else 20), 0.02)
    room.spot('flames', LIT)


fabric()
gate()
engine()
tests()
knobs()
asks()
desk()
watch()
stopped()
spears()
watchman()
brazier()
crown()
lamps()
room.write(FOLDER)
