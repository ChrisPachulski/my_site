# The bakery's inside (rooms.py 'bakery'), behind the south arch of the house on the piazza: the oven that improves what it is given while its baker sleeps.
# Straight in from the door the oven's mouth, a peel laid across its lip, over it four words cut in stone; left of the way in the mill, in the light of the hole in
# the vault; along the north wall the trough, over it a slate, the rack where the night's bread cools, and flour sacks; along the south wall the bench where a loaf
# is knocked on, and the pigs' bin; beside the oven the measure of the wood; by the door the hatch to the street, which is barred.
# Two things in it are real and old (../SOURCES.md): between the bench and the oven a Roman lady, a museum's scan of a cast, and on the back wall over the sacks a
# painting of wheat and fruit hung on a column, which is the site's to lay on (bakery.js WHEAT).
# By Office hours the baker lies asleep on the sacks; after hours the sacks are empty, mice knead, and a salamander lives in the fire.
#
#   blender --background --python bakery.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the floor; src/world/village/interiors/plan.js has the same stands as solids. The door is to the west:
# X0 is the front, X1 the back wall. What is written, the flames and every loaf are the site's (bakery.js): a loaf here is one lit triangle.
import math
import os
import sys

import bmesh  # noqa: F401
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import sculpt as S                                            # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import bowl, jug, lamp, ring, sheet, strip      # noqa: E402
from interiors.things import band, boards, staves, turned     # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['bakery']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID, HALF, SPRING = DOOR['mid'], DOOR['w'] / 2, DOOR['spring']
ZC, HW = (Z0 + Z1) / 2, (Z1 - Z0) / 2
FOOT, RISE = 2.70, 2.15                                        # where the vault springs, and how far it rises
HOLE = (30.35, 31.55, 75.2, 76.4, 5.35)                        # the hole in it over the mill: x, x, z, z, and its top
OVEN = 76.35                                                   # the oven's middle, along the back wall
MILL = (30.4, 74.1)
HATCH = 72.4
LADY = (32.28, 1.16, 78.21, 238)                               # the portrait: her axis, how high her pillar is, and which way she is turned: her face to whoever comes in (bakery.js LADY)
SEAT = 0.088                                                   # under this her scan is a turned foot, which is turned again here
WHEAT = (72.53, 1.173)                                         # the old painting on the back wall: its middle (bakery.js WHEAT), and how high the line under it stands
SUN = (0.167, 0.872, 0.460)                                    # toward it, src/world/sky.js sunDir(11)
room = Room('bakery', MODE)
FIRE, LAMP, SKY = 0, 1, 2                                      # the light map's three: the oven; the sun down the hole, or after hours the lamps; the door and the sky
FLAMES, LIT = [], []
S.LEVEL = 1.0                                                  # what is carved here asks for what it gets


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('bakery', name))


def spot(M, x=0.0, y=0.0, z=0.0):
    return tuple(float(v) for v in (M @ np.array([x, y, z, 1.0]))[:3])


def vault(z, less=0.0):
    return FOOT + (RISE - less) * math.sqrt(max(0.0, 1.0 - ((z - ZC) / (HW - less)) ** 2))


def oil(M, watts=1.0, size=1.0, far=False, lift=0.0):
    A = M @ np.diag([size, size, size, 1.0])
    bronze, nose = lamp()
    if far:
        bronze = [lathe([(0.040, 0), (0.030, 0.014), (0.062, 0.044), (0.040, 0.073), (0.028, 0.067), (0, 0.066)], 13), tube([(0.045, 0.046, 0), (0.090, 0.050, 0), (0.118, 0.060, 0)], [0.024, 0.016, 0.017], 7), geo(turn(ring(0.026, 0.006, 8, 3), 'x', 90)).xf(shift(-0.080, 0.060, 0))]
    room.add('bronze', bronze, A)
    LIT.extend(spot(A, nose[0], nose[1] - 0.050, nose[2]))
    FLAMES.append((spot(A, nose[0], nose[1] + lift, nose[2]), watts))


def loaf(M, r=0.105, tone=0.5, to='loaves', lit=(0, 0.10, 0)):
    """A round loaf, its foot at M's origin and its top along M's y: here one triangle over its top, whose size is the loaf's; the site bakes it (bakery.js)."""
    tri = tkit.Geo(np.array([(r * 0.5 * math.sin(a), 0.60 * r, r * 0.5 * math.cos(a)) for a in (0, TAU / 3, 2 * TAU / 3)]), np.array([0, 1, 2], dtype=np.int64), np.array([3], dtype=np.int64))
    room.add('bakery-crust', tri, M, to=to, tone=tone, lit_at=lit)
    if to == 'loaves':
        room.shade(geo(lathe([(0, 0.002), (0.94 * r, 0.004), (0.94 * r, 0.44 * r), (0.5 * r, 0.54 * r), (0, 0.55 * r)], 10)).xf(M))


# -- the fabric

def fabric():
    room.add('bakery-floor', block(X0 - 0.02, X1, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    bow = [(ZC + HW * math.cos(t), FOOT + RISE * math.sin(t)) for t in np.linspace(0, math.pi, 33)][1:-1]
    arch = [(MID - HALF * math.cos(t), SPRING + HALF * math.sin(t)) for t in np.linspace(0, math.pi, 25)]
    hatch = [(HATCH - 0.55, 1.02), (HATCH + 0.55, 1.02), (HATCH + 0.55, 1.82), (HATCH - 0.55, 1.82)]
    room.add('bakery-wall', sheet([(Z0, 0), (MID - HALF, 0), *arch, (MID + HALF, 0), (Z1, 0), (Z1, FOOT), *bow, (Z0, FOOT)], [hatch], lambda u, v: (X0, v, u), (1, 0, 0)), mapped=True)
    room.add('bakery-wall', sheet([(Z0, 0), (Z1, 0), (Z1, FOOT), *bow, (Z0, FOOT)], [], lambda u, v: (X1, v, u), (-1, 0, 0)), mapped=True)
    room.add('bakery-wall', block(X0, X1, 0, FOOT, Z0 - 0.1, Z0, bevel=0), mapped=True, only=[(0, 0, 1)])
    room.add('bakery-wall', block(X0, X1, 0, FOOT, Z1, Z1 + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    # The vault, but for the hole in it.
    a, b, c, d, top = HOLE
    zs = sorted({Z0, Z1, c, d, *[z for z, _ in bow if min(abs(z - c), abs(z - d)) > 0.06]})
    line = lambda x, some: [(x, vault(z), z) for z in some]      # noqa: E731
    for x0, x1, some in ((X0, a, zs), (b, X1, zs), (a, b, [z for z in zs if z <= c]), (a, b, [z for z in zs if z >= d])):
        room.add('bakery-vault', strip(line(x0, some), line(x1, some), ((x0 + x1) / 2, 1.0, ZC)), mapped=True)
    for z, way in ((c, 1), (d, -1)):
        room.add('limewash', sheet([(a, vault(z)), (b, vault(z)), (b, top), (a, top)], [], lambda u, v, z=z: (u, v, z), (0, 0, way)), mapped=True)
    under = [(z, vault(z)) for z in np.linspace(c, d, 7)]
    for x, way in ((a, 1), (b, -1)):
        room.add('limewash', sheet([*under, (d, top), (c, top)], [], lambda u, v, x=x: (x, v, u), (way, 0, 0)), mapped=True)
    room.add('sky', block(a - 0.2, b + 0.2, top + 0.02, top + 0.03, c - 0.2, d + 0.2, bevel=0), only=[(0, -1, 0)], ghost=True)
    for z in (c, d):                                            # its kerb, of tile, and a grating
        room.add('clay', block(a - 0.09, b + 0.09, vault(z) - 0.045, vault(z) + 0.05, z - 0.045, z + 0.045, bevel=0.010), dice=0.3)
    for x in (a, b):
        room.add('clay', loft([[(x + s * 0.045, vault(z) + e, z) for s, e in ((-1, -0.045), (1, -0.045), (1, 0.05), (-1, 0.05))] for z in np.linspace(c, d, 7)]))
    room.add('iron', [*[tube([(x, top - 0.12, c), (x, top - 0.12, d)], 0.011, 6, caps=False) for x in np.linspace(a, b, 5)[1:-1]], *[tube([(a, top - 0.12, z), (b, top - 0.12, z)], 0.011, 6, caps=False) for z in np.linspace(c, d, 4)[1:-1]]])
    # Two ribs across it, on corbels.
    for x in (29.25, 32.60):
        deep, wide = 0.13, 0.17
        rib = [[(x + s * wide, FOOT + (RISE - q) * math.sin(t), ZC + (HW - q) * math.cos(t)) for s, q in ((-1, -0.01), (-1, deep), (1, deep), (1, -0.01))] for t in np.linspace(0, math.pi, 33)]
        room.add('bakery-vault', loft(rib, caps=False), dice=0.34)
        for s, z in ((1, Z0), (-1, Z1)):
            side = [(0, 0), (0.30, 0), (0.30, -0.065), (0.275, -0.072), (0.275, -0.090), *[(0.262 - 0.070 * math.sin(t) , -0.092 - 0.105 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 6)], *[(0.180 - 0.110 * (1 - math.cos(t)), -0.215 - 0.130 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)], (0.055, -0.370), (0.0, -0.400)]
            room.add('stone', prism([(s * u, v) for u, v in side], -wide - 0.03, wide + 0.03, 'x', bevel=0.012), shift(x, FOOT + 0.01, z), dice=0.3)
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1)):
        room.add('stone', geo(run_moulding([(0, 0), (0.03, 0.0), (0.045, 0.03), (0.075, 0.05), (0.085, 0.085), (0.0, 0.10)], p, q, s)).xf(shift(0, FOOT - 0.07, 0)), dice=0.6)
    foot = [(0, 0), (0.03, 0), (0.03, 0.10), (0.012, 0.125), (0, 0.13)]
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X1, Z0), (X1, OVEN - 1.35), 1), ((X0, Z0), (X0, MID - HALF - 0.16), -1)):
        room.add('stone', geo(run_moulding(foot, p, q, -s if p[0] == q[0] else s)), dice=0.7)
    # The door's inner arch: a band of stone round it.
    way = [(MID - HALF, 0.0, -1, 0), (MID - HALF, SPRING * 0.5, -1, 0), *[(MID - HALF * math.cos(t), SPRING + HALF * math.sin(t), -math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi, 27)], (MID + HALF, SPRING * 0.5, 1, 0), (MID + HALF, 0.0, 1, 0)]
    room.add('stone', loft([[(X0 + dx, y + r * ny, z + r * nz) for r, dx in ((-0.012, -0.03), (-0.012, 0.012), (0.006, 0.024), (0.10, 0.024), (0.115, 0.034), (0.145, 0.034), (0.155, -0.01))] for z, y, nz, ny in way]))
    # Light: the door, the sky over the hole, the sun or the moon in it.
    room.area(SKY, (X0 - 0.35, 1.7, MID), (X0 + 3.0, 0.6, MID), 2.6, 2.8, 210 if DAY else 52)
    if DAY:
        room.sun(LAMP, SUN, 7.5, 1.0)
        room.area(LAMP, ((a + b) / 2, top - 0.04, (c + d) / 2), ((a + b) / 2, 0, (c + d) / 2), 1.1, 1.1, 150)
        room.shade(block(X0 - 0.6, X0 - 0.5, 0, 6.5, Z0 - 1, Z1 + 1, bevel=0))      # the street's own side of the house: no sun comes in by the door
        room.shade(block(X0 - 0.6, X0 - 0.03, 3.70, 3.75, Z0 - 1, Z1 + 1, bevel=0))
        room.shade(block(X0 - 0.6, X1 + 1, 0, 3.9, Z1 + 0.13, Z1 + 0.16, bevel=0))
    else:
        room.area(SKY, ((a + b) / 2, top - 0.04, (c + d) / 2), (MILL[0], 0, MILL[1]), 1.1, 1.1, 130)
    room.outside = [(X0 - 1.0, 1.6, MID), (X0 - 2.4, 1.6, MID - 1.2), (X0 - 2.2, 1.6, MID + 0.8)]


# -- the oven

def oven():
    M = at(X1, 0, OVEN, 270)                                     # x to the south, as one faces it to the right; z out into the room
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **k)      # noqa: E731
    q = rng('oven')
    W, D, SILL, TOP, R = 1.35, 1.65, 0.98, 2.24, 0.45
    low = [(0.46 * math.cos(t), 0.20 + 0.40 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]
    put('bakery-brick', sheet([(-W, 0), (-0.46, 0), *low[::-1], (0.46, 0), (W, 0), (W, SILL - 0.09), (-W, SILL - 0.09)], [], lambda u, v: (u, v, D), (0, 0, 1)), dice=0.28)
    up = SILL + 0.26                                            # where the mouth's arch springs
    mouth = [(R * math.cos(t), up + R * math.sin(t)) for t in np.linspace(0, math.pi, 19)]
    put('bakery-brick', sheet([(-W, SILL), (-R, SILL), *mouth[::-1], (R, SILL), (W, SILL), (W, TOP), (-W, TOP)], [], lambda u, v: (u, v, D), (0, 0, 1)), dice=0.20, soft=True)
    put('bakery-brick', [block(-W, -W + 0.001, 0, TOP, 0, D, bevel=0), block(W - 0.001, W, 0, TOP, 0, D, bevel=0)], dice=0.28, only=[(0, 0, 1), (0, 0, -1)])
    put('stone', block(-W - 0.05, W + 0.05, SILL - 0.09, SILL, 0, D + 0.13, bevel=0.016), dice=0.22)
    # Two arches of bricks on edge over the mouth, and one over the place for the wood.
    n = 19
    for k in range(n):
        t, e = math.pi * (k + 0.5) / n, math.pi / n / 2 - 0.012
        o = 0.004 * math.sin(5.3 * k)
        put('bakery-one', prism([(r * math.cos(t + s), up + r * math.sin(t + s)) for r, s in ((R - 0.004, -e), (R + 0.150, -e * 0.93), (R + 0.150, e * 0.93), (R - 0.004, e))], D - 0.14, D + 0.030 + o, 'z', 0.006), tone=q.random())
    put('clay', loft([[(r * math.cos(t), up + r * math.sin(t), z) for r, z in ((R + 0.156, D - 0.01), (R + 0.156, D + 0.046), (R + 0.186, D + 0.046), (R + 0.194, D + 0.030), (R + 0.194, D - 0.01))] for t in np.linspace(-0.0, math.pi, 31)]))
    for s in (-1, 1):                                           # and the jambs under them
        for k in range(3):
            put('bakery-one', block(*sorted((s * (R - 0.004), s * (R + 0.150))), SILL + 0.003 + 0.086 * k, SILL + 0.083 + 0.086 * k, D - 0.14, D + 0.030 + 0.004 * (-1) ** k, bevel=0.006), tone=q.random())
    for k in range(13):
        t, e = math.pi * (k + 0.5) / 13, math.pi / 26 - 0.014
        put('bakery-one', prism([(r * math.cos(t + s), 0.20 + (r - 0.06) * math.sin(t + s)) for r, s in ((0.46, -e), (0.60, -e), (0.60, e), (0.46, e))], D - 0.08, D + 0.018, 'z', 0), tone=q.random())
    # In the mouth: its reveal, and the round of the oven behind.
    inn = [(R, SILL), *mouth, (-R, SILL)]
    put('bakery-brick', strip([(u, v, D) for u, v in inn], [(u, v, D - 0.42) for u, v in inn], (0, up, D - 0.2)))
    cx, cz, rr = 0.0, 0.64, 0.86
    rows = [[(cx + rr * k * math.sin(t), SILL + 0.80 * h, cz + 0.60 * k * math.cos(t)) for t in np.linspace(0.62, TAU - 0.62, 25)] for h, k in ((0.0, 1.0), (0.35, 0.97), (0.62, 0.84), (0.84, 0.60), (0.97, 0.28), (1.0, 0.0001))]
    for lo, hi in zip(rows, rows[1:]):
        put('bakery-brick', strip(lo, hi, (cx, SILL + 0.3, cz)), tone=0.2, soft=True)
    put('bakery-brick', strip([(u, v, D - 0.42) for u, v in inn], [(u * 1.9, max(SILL, up + (v - up) * 1.75), D - 0.44) for u, v in inn], (0, up, 0)), tone=0.2, soft=True)
    put('limewash', loft([[(r * math.cos(t), up + r * math.sin(t), z) for r, z in ((R + 0.004, D - 0.10), (R + 0.004, D + 0.016), (R + 0.160, D + 0.016), (R + 0.160, D - 0.10))] for t in np.linspace(0, math.pi, 31)]), tone=0.3, soft=True)      # the mortar between them
    put('limewash', loft([[(r * math.cos(t), 0.20 + (r - 0.06) * math.sin(t), z) for r, z in ((0.464, D - 0.08), (0.464, D + 0.006), (0.604, D + 0.006), (0.604, D - 0.08))] for t in np.linspace(0, math.pi, 25)]), tone=0.3, soft=True)
    put('clay', block(-0.9, 0.9, SILL + 0.001, SILL + 0.004, 0.0, D - 0.02, bevel=0), dice=0.24, only=[(0, 1, 0)])
    # The fire, raked to the left and the back; at night somebody lives in it.
    for k in range(34):
        a, r = 2.4 * k, 0.33 * math.sqrt(k / 34)
        put('ember' if k % 5 in (0, 2, 3) else 'coal', geo(ball(0.024 + 0.020 * q.random(), (0, 0, 0), 1, (1.3, 0.8, 1.0))), place(-0.34 + 1.05 * r * math.cos(a), SILL + 0.030 + 0.05 * (1 - r / 0.33) + 0.015 * q.random(), 0.62 + 1.25 * r * math.sin(a), 77 * k))
    for a, x, z, y in ((22, -0.36, 0.55, 0.12), (-28, -0.30, 0.68, 0.17), (80, -0.40, 0.62, 0.21)):
        put('coal', geo(tube([(-0.25, 0, 0), (0.0, 0.012, 0.01), (0.25, 0, 0)], [0.040, 0.046, 0.036], 10)), place(x, SILL + y, z, a))
    room.spot('fire', spot(M, -0.34, SILL + 0.05, 0.66))
    room.spot('mouth', spot(M, 0.0, SILL + 0.30, D + 0.10))
    for x, z, t in ((0.30, 0.50, 0.75), (0.36, 0.78, 0.55), (0.12, 0.86, 0.85), (0.10, 0.40, 0.35)):
        loaf(M @ place(x, SILL + 0.004, z, 90 * t), 0.105, t, lit=(0, 0.10, 0))
    # Its head: a tablet, a cornice, the limewashed round over it, and the flue against the wall.
    put('statuary', block(-0.80, 0.80, up + R + 0.225, up + R + 0.445, D - 0.01, D + 0.034, bevel=0.012), dice=0.2)
    room.spot('tablet', spot(M, 0, up + R + 0.335, D + 0.0355))
    put('stone', join(block(-W - 0.03, W + 0.03, TOP, TOP + 0.045, 0, D + 0.03, bevel=0.008), block(-W - 0.075, W + 0.075, TOP + 0.045, TOP + 0.105, 0, D + 0.075, bevel=0.014)), dice=0.4)
    put('limewash', geo(lathe([(1.22, 0), (1.22, 0.10), (1.13, 0.32), (0.93, 0.52), (0.62, 0.67), (0.28, 0.74), (0, 0.75)], 36)), shift(0, TOP + 0.10, 0.62) @ np.diag([1.0, 1.0, 0.80, 1.0]), dice=0.4)
    y1 = vault(OVEN) - 0.02
    put('bakery-brick', [block(-0.30, 0.30, TOP + 0.5, y1, 0, 0.40, bevel=0)], dice=0.32, only=[(-1, 0, 0), (0, 0, 1), (0, 0, -1)])
    put('stone', block(-0.36, 0.36, 3.58, 3.66, 0, 0.46, bevel=0.012), dice=0.3)
    # Wood under it, its ends to the room.
    put('soot', strip([(u, v, D - 0.001) for u, v in [(0.46, 0.0), *low, (-0.46, 0.0)]], [(u, v, 0.9) for u, v in [(0.46, 0.0), *low, (-0.46, 0.0)]], (0, 0.2, D - 0.3)))
    put('soot', block(-0.46, 0.46, 0, 0.62, 0.88, 0.90, bevel=0), dice=0.3, only=[(-1, 0, 0)])
    for k in range(9):
        x, y = (-0.32 + 0.16 * k, 0.066) if k < 5 else (-0.24 + 0.16 * (k - 5), 0.200)
        log(M @ place(x, y, D - 0.30 + 0.05 * q.random(), 4 * (q.random() - 0.5)) @ rot('z', 360 * q.random()), 0.064 + 0.008 * q.random(), 0.44, q.random())
    # Its doors: two half leaves of iron, folded back on the wall. The site shuts them when the wood runs low.
    for s in (-1, 1):
        half = [(0.0, 0.0), (R - 0.003, 0.0)] + [((R - 0.003) - (R - 0.003) * math.sin(t), 0.26 + (R - 0.01) * math.cos(t)) for t in np.linspace(0, math.pi / 2, 9)]
        name = 'iron-' + ('south' if s > 0 else 'north')
        hinge = (s * (R + 0.012), SILL + 0.006, D + 0.050)
        room.pivot(name, spot(M, *hinge))
        T = shift(*hinge) @ rot('y', s * 163.86) @ np.diag([-s, 1.0, 1.0, 1.0])      # folded back, 2.86 rad from where it shuts the mouth: the site turns it there (bakery.js)
        light = None
        put('iron', prism(half, 0.0, 0.012, 'z', 0.003), T, to=name, lit_at=light, tone=0.5)
        put('ironworn', [geo(tube([(u * 0.985 + 0.004, v * 0.985 + 0.004, -0.002) for u, v in half], 0.0065, 6))], T, to=name, lit_at=light)
        for y in (0.10, 0.30):
            for z0, z1 in ((0.012, 0.020), (-0.008, 0.0)):      # a strap on either side of it, riveted through
                put('ironworn', prism([(0.0, y - 0.020), (0.30, y - 0.013), (0.335, y - 0.026), (0.385, y), (0.335, y + 0.026), (0.30, y + 0.013), (0.0, y + 0.020)], z0, z1, 'z', 0.002), T, to=name, lit_at=light)
                put('ironworn', [geo(ball(0.0095, (x, y, z1 if z0 > 0 else z0), 1, (1, 1, 0.7))) for x in (0.05, 0.17, 0.28)], T, to=name, lit_at=light)
            put('iron', cylinder(0.013, 0.07, (0, 0, 0), 10, 0.002), shift(hinge[0], SILL + 0.006 + y, D + 0.050))
        put('ironworn', tube([(0.36, 0.17, 0.012), (0.36, 0.175, 0.045), (0.36, 0.225, 0.050), (0.36, 0.23, 0.012)], 0.0065, 8), T, to=name, lit_at=light)
    # The peel, laid across the lip: its blade in the mouth with a loaf on it, its end on an iron rest.
    P = M @ shift(-0.15, SILL + 0.040, 0) @ rot('y', 3) @ rot('x', 1.6)
    blade = [(-0.135, 0.78), (0.135, 0.78), (0.150, 0.88), (0.150, 1.12), (0.105, 1.24), (0.026, 1.31), (-0.026, 1.31), (-0.105, 1.24), (-0.150, 1.12), (-0.150, 0.88)]
    room.add('deal', prism([(x, z) for x, z in blade], -0.007, 0.007, 'y', 0.003), P, grain='z')
    room.add('deal', tube([(0, 0.0, 1.22), (0, 0.006, 1.40), (0, 0.008, 2.0), (0, 0.004, 2.52)], [0.013, 0.0175, 0.019, 0.018], 12), P, grain='z')
    loaf(P @ place(0.0, 0.008, 1.02, 30), 0.112, 0.62, lit=(-0.05, 0.12, 0))
    z = 2.40
    room.add('iron', [tube([(-0.09, SILL + 0.09, z), (-0.05, SILL + 0.020, z), (0.0, SILL + 0.004, z), (0.05, SILL + 0.020, z), (0.09, SILL + 0.09, z)], 0.008, 8), tube([(0, SILL + 0.004, z), (0, 0.34, z)], 0.010, 8), *[tube([(0, 0.36, z), (0.17 * math.sin(a), 0.10, z + 0.17 * math.cos(a)), (0.21 * math.sin(a), 0.004, z + 0.21 * math.cos(a))], 0.009, 7) for a in (0.5, 2.6, 4.7)]], M @ shift(-0.02, 0, 0))
    note(M, D)
    F = spot(M, -0.10, SILL + 0.42, 0.78)
    room.point(FIRE, F, 150 if DAY else 135, 0.12)
    room.point(FIRE, spot(M, 0.0, SILL + 0.40, D + 0.22), 52 if DAY else 96, 0.16)
    if not DAY:
        salamander(M @ place(-0.40, SILL + 0.050, 0.88, 38))


def log(M, r, long, tone, to='still', lit=None):
    """A split log, its end toward +z: bark, and rings on the end."""
    bark = lathe([(r * 0.97, 0.0), (r * 0.985, long)], 12)
    end = lathe([(0, long + 0.0015), (r * 0.93, long + 0.0010), (r * 0.93, long - 0.004)], 12)
    for bm in (bark, end):                                      # no log is round
        for v in bm.verts:
            a = math.atan2(v.co.z, v.co.x)
            k = 1 + 0.045 * math.sin(2 * a + 9 * tone) + 0.030 * math.sin(3 * a + 20 * tone)
            v.co.x, v.co.z = v.co.x * k, v.co.z * k
    room.add('oakdark', geo(turn(bark, 'x', 90)), M, tone=tone, to=to, lit_at=lit, grain='z')
    room.add('deal', geo(turn(end, 'x', 90)), M, tone=tone, to=to, lit_at=lit)


def note(M, D):
    """The nail by the oven's mouth, and the note on it; under them a shelf where the next is written."""
    x, y = 1.13, 1.545
    N = M @ shift(x, y, D)
    room.add('walnut', join(block(-0.165, 0.165, -0.205, 0.215, 0, 0.022, bevel=0.006)), N)
    room.add('ironworn', [geo(ball(0.0075, (sx * 0.145, sy, 0.023), 1, (1, 1, 0.6))) for sx in (-1, 1) for sy in (-0.185, 0.195)], N)
    room.pivot('note', spot(N, 0, 0.150, 0.030))
    K = N @ shift(0, 0, 0.030)
    rows = [[(u * 0.112, v, 0.005 + 0.005 * ((0.150 - v) / 0.30) ** 2 + 0.003 * u * u) for u in np.linspace(-1, 1, 7)] for v in np.linspace(0.168, -0.150, 7)]
    room.add('paper', loft([a + [(p, q, r - 0.0014) for p, q, r in a[::-1]] for a in rows]), K, to='note', lit_at=(-0.12, 0.05, 0), tone=0.7)
    room.spot('note', (*spot(K, 0, 0.006, 0.0155), 0.0))
    room.add('ironworn', [tube([(0, 0.150, 0.0), (0, 0.146, 0.052)], [0.0048, 0.0040], 8), geo(ball(0.0105, (0, 0.146, 0.054), 1, (1, 1, 0.55)))], N)
    # The shelf: a slip being written on, an inkwell, a quill the site moves.
    Q = M @ shift(x, 1.13, D)
    room.add('walnut', block(-0.20, 0.20, 0, 0.022, 0, 0.20, bevel=0.006), Q, grain='x', dice=0.1)
    room.add('walnut', [prism([(0, 0), (0.15, 0), (0.03, -0.11), (0, -0.12)], s * 0.14 - 0.010, s * 0.14 + 0.010, 'x', bevel=0.003) for s in (-1, 1)], Q)
    room.add('paper', [block(-0.105 + 0.004 * k, 0.085 + 0.003 * k, 0.022 + 0.0022 * k, 0.0242 + 0.0022 * k, 0.040, 0.182, bevel=0) for k in range(4)], Q, tone=0.6)
    room.spot('slip', spot(Q, -0.008, 0.0322, 0.111))
    room.add('bronze', lathe([(0, 0), (0.028, 0), (0.031, 0.006), (0.027, 0.030), (0.018, 0.038), (0.021, 0.046), (0.014, 0.046), (0.013, 0.030), (0, 0.028)], 20), Q @ shift(0.145, 0.022, 0.060))
    room.pivot('quill', spot(Q, 0.035, 0.036, 0.110))
    feather = [[(0.0, 0.0, 0.0), (0.0015, 0.0, 0.0), (0.0015, 0.0, 0.0015), (0.0, 0.0, 0.0015)]] + [[(a - b, h, 0.0012), (a, h, 0.0034), (a + c, h, 0.0012), (a, h, -0.0012)] for h, a, b, c in ((0.045, 0.004, 0.0022, 0.0022), (0.062, 0.006, 0.010, 0.006), (0.105, 0.012, 0.020, 0.011), (0.160, 0.024, 0.022, 0.011), (0.205, 0.040, 0.014, 0.006), (0.225, 0.050, 0.002, 0.002))]
    room.add('domus-cream', loft(feather), Q @ shift(0.035, 0.036, 0.110) @ rot('z', -24) @ rot('x', 18), to='quill', lit_at=(-0.10, 0.06, 0), tone=0.8)
    oil(Q @ place(-0.150, 0.022, 0.075, 200), 0.7 if DAY else 1.0, 0.60)


def salamander(M):
    """Who keeps the fire after hours: a long low thing with a blunt head, looking out of the mouth."""
    back = S.curve([(-0.30, 0.030, -0.16), (-0.24, 0.034, -0.02), (-0.10, 0.045, -0.03), (0.0, 0.052, 0.06), (0.03, 0.062, 0.17), (0.0, 0.085, 0.27)], 7)
    f = S.path(back, S.along([0.006, 0.020, 0.044, 0.050, 0.040, 0.036], len(back)))
    f = S.blend(0.016, f, S.ell((-0.004, 0.092, 0.305), (0.044, 0.028, 0.050)))
    legs = [S.path([(0.02 + s * 0.03, 0.045, z), (0.02 + s * 0.085, 0.036, z + 0.03), (0.02 + s * 0.10, 0.008, z + 0.055)], [0.020, 0.014, 0.012]) for s in (-1, 1) for z in (0.13, -0.01)]
    f = S.blend(0.012, f, *legs, *[S.ell((-0.004 + s * 0.026, 0.114, 0.318), (0.011, 0.011, 0.012)) for s in (-1, 1)])
    room.pivot('salamander', spot(M))
    room.add('bakery-salamander', S.mould(f, 0.0085, 540, None, 'skin', lambda P: np.clip(0.30 + 5.0 * (P[:, 1] - 0.045) + 0.5 * (np.sin(P[:, 0] * 70) * np.sin(P[:, 2] * 62) > 0.45), 0, 1)), M, to='salamander')
    room.add('soot', [geo(ball(0.0072, (-0.004 + s * 0.031, 0.119, 0.324), 1)) for s in (-1, 1)], M, to='salamander')


# -- the measure of the wood

def measure():
    """A crib of split wood, and over it a dial with two hands: how much of the hours' measure is burnt, and of the week's."""
    M = at(X1, 0, 74.1, 270)
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **k)      # noqa: E731
    q = rng('wood')
    W, D, H = 0.55, 0.52, 1.02
    for sx in (-1, 1):
        for z in (0.05, D - 0.03):
            put('oak', block(sx * W - 0.032, sx * W + 0.032, 0, H, z - 0.032, z + 0.032, bevel=0.008))
        put('oak', [block(sx * W - 0.014, sx * W + 0.014, y, y + 0.09, 0.084, D - 0.064, bevel=0.005) for y in (0.10, 0.36, 0.62, 0.88)], grain='z', dice=0.2)
    put('oak', boards(-W - 0.02, W + 0.02, 0.060, 0.090, 0.02, D, 3, 'x', 0.006), grain='x')
    put('oak', block(-W + 0.034, W - 0.034, H - 0.075, H - 0.015, D - 0.045, D - 0.012, bevel=0.007), grain='x', dice=0.2)
    room.pivot('row0', (0, 0, 0))
    y, k = 0.090, 0
    for row in range(6):                                        # six rows: the site takes them off from the top
        n, r = 7 - row % 2, 0.069
        for j in range(n):
            x = (j - (n - 1) / 2) * 0.146
            rr = r * (0.88 + 0.16 * q.random())
            log(M @ place(x, y + r + 0.123 * row, D - 0.46 + 0.045 * q.random(), 3 * (q.random() - 0.5)) @ rot('z', 360 * q.random()), rr, 0.42, 0.25 + 0.5 * q.random(), 'row%d' % row, (-0.10, 0.02, 0))
            k += 1
    # The dial: a drum of bronze, its face the site's to write, two hands.
    C = M @ shift(0, 1.66, 0.0)
    R = 0.40
    put('walnutdark', block(-0.50, 0.50, 1.10, 2.16, 0, 0.030, bevel=0.010), dice=0.2)
    put('walnut', [block(-0.53, 0.53, y0, y0 + 0.05, 0, 0.055, bevel=0.010) for y0 in (1.075, 2.145)], grain='x', dice=0.3)
    room.add('bronze', geo(turn(lathe([(R - 0.012, 0.062), (R + 0.008, 0.074), (R + 0.030, 0.070), (R + 0.046, 0.050), (R + 0.052, 0.026), (R + 0.060, 0.022), (R + 0.060, 0.0)], 56), 'x', 90)), C)
    room.add('paper', geo(turn(lathe([(0, 0.050), (0.13, 0.050), (0.26, 0.050), (R, 0.050)], 40), 'x', 90)), C, tone=0.65, lit_at=(-0.10, 0, 0))
    room.spot('dial', spot(C, 0, 0, 0.0515))
    room.pivot('hours', spot(C, 0, 0, 0.060))
    room.pivot('week', spot(C, 0, 0, 0.055))
    room.add('rubro', prism([(-0.012, -0.075), (0.012, -0.075), (0.009, 0.20), (0.022, 0.225), (0.0, R - 0.060), (-0.022, 0.225), (-0.009, 0.20)], 0, 0.004, 'z', 0.0012), C @ shift(0, 0, 0.060), to='hours', lit_at=(-0.45, -0.25, 0))
    room.add('soot', prism([(-0.009, -0.055), (0.009, -0.055), (0.006, 0.13), (0.015, 0.145), (0.0, 0.215), (-0.015, 0.145), (-0.006, 0.13)], 0, 0.003, 'z', 0.001), C @ shift(0, 0, 0.055), to='week', lit_at=(-0.45, -0.25, 0))
    room.add('bronze', geo(turn(lathe([(0.022, 0.050), (0.024, 0.068), (0.015, 0.078), (0, 0.080)], 20), 'x', 90)), C)
    # Under it the three words, and a pointer that slides beneath them.
    room.add('paper', block(-0.40, 0.40, -0.545, -0.475, 0.030, 0.036, bevel=0), C, dice=0.1, tone=0.6, only=[(-1, 0, 0)])
    room.spot('words', spot(C, 0, -0.510, 0.0375))
    room.add('bronze', tube([(-0.42, -0.560, 0.052), (0.42, -0.560, 0.052)], 0.0055, 8), C)
    room.pivot('pointer', spot(C, 0, -0.560, 0.052))
    room.add('gilt', [prism([(-0.026, -0.022), (0.026, -0.022), (0.026, 0.004), (0.0, 0.034), (-0.026, 0.004)], 0.050, 0.062, 'z', 0.003)], C @ shift(0, -0.560, 0), to='pointer', lit_at=(-0.10, 0, 0))
    for s in (-1, 1):
        A = M @ shift(s * 0.50, 2.02, 0.050)
        room.add('bronze', [tube([(0, 0, 0), (0, -0.03, 0.05), (0, 0.0, 0.085)], 0.007, 8), lathe([(0, 0.0), (0.028, 0.002), (0.034, 0.010), (0, 0.010)], 16)], A)
        oil(A @ shift(0, 0.010, 0.085) @ rot('y', -90), 0.8 if DAY else 1.3, 0.75, True, lift=0.02)


# -- the mill

def mill():
    """Of black lava, waisted like an hourglass: the lower stone's cone stands in a drum with a gutter for the meal, the upper one turns on it in a frame of oak."""
    M = at(MILL[0], 0, MILL[1])
    q = rng('mill')
    room.add('stone', lathe([(0.70, 0), (0.71, 0.03), (0.685, 0.07), (0.675, 0.36), (0.69, 0.43), (0.68, 0.47), (0.655, 0.478)], 44), M, dice=0.3)
    room.add('lead', lathe([(0.655, 0.478), (0.645, 0.482), (0.615, 0.476), (0.600, 0.410), (0.44, 0.402)], 44), M)
    V = lathe([(0.612, 0.440), (0.585, 0.462), (0.545, 0.478), (0.495, 0.470), (0.43, 0.450)], 44)
    for v in V.verts:                                           # meal, as it fell
        a = math.atan2(v.co.z, v.co.x)
        v.co.y += 0.012 * math.sin(3 * a + 1.0) + 0.010 * math.sin(7 * a) + 0.005 * math.sin(13 * a)
    room.add('bakery-flour', V, M, tone=0.6)
    room.add('bakery-lava', lathe([(0.47, 0.42), (0.47, 0.50), (0.44, 0.56), (0.30, 0.76), (0.16, 0.97)], 40), M, tone=0.4)
    room.pivot('mill', (MILL[0], 0.0, MILL[1]))
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, to='mill', **k)      # noqa: E731
    put('bakery-lava', lathe([(0.40, 0.615), (0.478, 0.575), (0.492, 0.590), (0.485, 0.650), (0.420, 0.780), (0.318, 0.915), (0.285, 0.985), (0.285, 1.035), (0.315, 1.105), (0.405, 1.235), (0.478, 1.370), (0.492, 1.440), (0.480, 1.462), (0.452, 1.462), (0.435, 1.430), (0.360, 1.290), (0.200, 1.120)], 48), tone=0.6)
    corn = lathe([(0, 1.375), (0.12, 1.362), (0.26, 1.345), (0.425, 1.372)], 32)
    for v in corn.verts:
        v.co.y += 0.010 * math.sin(17 * v.co.x + 3) * math.sin(14 * v.co.z) - 0.05 * math.exp(-((v.co.x - 0.05) ** 2 + v.co.z ** 2) / 0.012)
    put('straw', corn, tone=0.5)
    for s in (-1, 1):                                           # an ear on either side, a beam through it, pinned
        put('bakery-lava', block(*sorted((s * 0.24, s * 0.375)), 0.930, 1.090, -0.085, 0.085, bevel=0.016), tone=0.6)
        put('oak', block(*sorted((s * 0.30, s * 0.775)), 0.975, 1.045, -0.040, 0.040, bevel=0.010), grain='x', dice=0.2)
        put('ironworn', [cylinder(0.011, 0.15, (s * 0.345, 1.02, 0), 10, 0.002), geo(ball(0.018, (s * 0.345, 1.10, 0), 1, (1, 0.6, 1)))])
        put('iron', [block(*sorted((s * 0.395, s * 0.420)), 0.968, 1.052, -0.047, 0.047, bevel=0.004), block(*sorted((s * 0.735, s * 0.755)), 0.968, 1.052, -0.047, 0.047, bevel=0.004)])
        put('oak', block(*sorted((s * 0.555, s * 0.620)), 1.045, 1.640, -0.034, 0.034, bevel=0.009), dice=0.3)
        put('oak', prism([(s * 0.555, 1.50), (s * 0.555, 1.60), (s * 0.40, 1.60)][::s], -0.018, 0.018, 'z', 0.004))
        put('rope', [geo(ring(0.052, 0.008, 14, 5)).xf(shift(s * 0.5875, y, 0) @ np.diag([1, 1, 1, 1.0])) for y in (1.075, 1.092, 1.109)])
    put('oak', block(-0.66, 0.66, 1.600, 1.675, -0.042, 0.042, bevel=0.012), grain='x', dice=0.25)
    put('iron', [cylinder(0.014, 0.34, (0, 1.47, 0), 10, 0.002), geo(ball(0.030, (0, 1.688, 0), 2, (1, 0.7, 1)))])
    # Round its foot: spilt meal, a scoop, a sack leaned on it, and the sieve that the husks stay in.
    room.add('oak', staves_ring(0.150, 0.155, 0.075), at(MILL[0] - 0.02, 0.476, MILL[1] + 0.560, 15) @ rot('x', 6))
    room.add('rope', lathe([(0, 0.014), (0.150, 0.012)], 26), at(MILL[0] - 0.02, 0.476, MILL[1] + 0.560, 15) @ rot('x', 6))
    room.spot('sieve', (MILL[0] - 0.02, 0.50, MILL[1] + 0.560))
    room.spot('meal', (MILL[0] + 0.30, 0.52, MILL[1] + 0.42))


def staves_ring(r0, r1, h):
    """A bent hoop of wood: a sieve's side."""
    return lathe([(r0 - 0.005, 0), (r0, 0), (r1, h), (r1 - 0.005, h), (r0 - 0.005, 0.004)], 30)


# -- along the north wall

def trough():
    """A long trough of scrubbed deal on trestles, dough rising in it, meal on its rim; over it a slate."""
    M = at(29.90, 0, Z0)
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **k)      # noqa: E731
    L, y0, y1 = 0.98, 0.44, 0.82
    zc = 0.42
    side = lambda s, e: [(zc + s * (0.21 + e), y0), (zc + s * (0.345 + e), y1)]      # noqa: E731
    for s in (-1, 1):
        put('deal', loft([[(x, y, z + s * t) for (z, y), t in ((side(s, 0)[0], 0), (side(s, 0)[1], 0), (side(s, 0)[1], 0.030), (side(s, 0)[0], 0.030))] for x in np.linspace(-L + 0.036, L - 0.036, 9)]), grain='x', tone=0.55)
        put('deal', block(*sorted((s * L, s * (L - 0.035))), y0 - 0.01, y1 + 0.055, zc - 0.40, zc + 0.40, bevel=0.010), grain='z', dice=0.2)
        put('oak', [prism([(zc - 0.30, 0), (zc - 0.24, 0), (zc - 0.10, y0), (zc - 0.18, y0)], s * 0.72 - 0.030, s * 0.72 + 0.030, 'x', 0.007), prism([(zc + 0.30, 0), (zc + 0.24, 0), (zc + 0.10, y0), (zc + 0.18, y0)], s * 0.72 - 0.030, s * 0.72 + 0.030, 'x', 0.007), block(s * 0.72 - 0.022, s * 0.72 + 0.022, 0.16, 0.22, zc - 0.22, zc + 0.22, bevel=0.006)])
    put('deal', block(-L, L, y0 - 0.03, y0, zc - 0.22, zc + 0.22, bevel=0.004), grain='x', dice=0.4)
    put('oak', block(-0.72, 0.72, 0.165, 0.215, zc - 0.02, zc + 0.02, bevel=0.006), grain='x')
    f = S.blend(0.05, S.ell((-0.42, 0.70, zc), (0.36, 0.150, 0.235)), S.ell((0.08, 0.68, zc + 0.02), (0.34, 0.145, 0.240)), S.ell((0.58, 0.69, zc - 0.01), (0.30, 0.150, 0.235)), S.ell((0.0, 0.58, zc), (0.92, 0.10, 0.25)))
    if DAY:                                                     # folded over on itself once, and left
        f = S.blend(0.012, f, S.ell((-0.38, 0.775, zc + 0.05), (0.25, 0.060, 0.150), (0, 8, 10)))
    else:                                                       # where they have been at it
        f = S.carve(f, S.blend(0.02, *[S.ell((x, 0.875, zc + z), (0.050, 0.060, 0.045)) for x, z in ((-0.52, 0.02), (-0.38, 0.04), (0.44, 0.02), (0.58, 0.04), (-0.05, 0.10), (0.12, -0.02))]), 0.030)
    put('bakery-dough', S.mould(f, 0.024, 1500), soft=True)
    put('oak', geo(block(-0.20, 0.20, 0, 0.020, -0.035, 0.035, bevel=0.006)), shift(0.62, y1 + 0.004, zc + 0.36) @ rot('y', 4), grain='x')      # the scraper, on the rim
    put('ironworn', geo(block(-0.075, 0.075, -0.004, 0.0, 0.03, 0.12, bevel=0)), shift(0.62, y1 + 0.014, zc + 0.36) @ rot('y', 4))
    for x, h, r, mat in ((-0.38, 0.33, 0.115, 'clay'), (-0.10, 0.27, 0.100, 'glaze'), (0.32, 0.36, 0.125, 'clay')):
        put(mat, jug(h, r, 0.045, 0.058, 20), shift(x, 0, zc + 0.02), tone=0.4)
    # The slate, on the wall over it: what the scanners say, and what is there.
    N = M @ shift(0, 1.64, 0)
    w, h = 0.80, 0.33
    room.add('walnut', join(*[block(*v, bevel=0.008) for v in ((-w - 0.05, w + 0.05, -h - 0.05, -h, 0, 0.040), (-w - 0.05, w + 0.05, h, h + 0.05, 0, 0.040), (-w - 0.05, -w, -h, h, 0, 0.040), (w, w + 0.05, -h, h, 0, 0.040))]), N, grain='x', dice=0.4)
    room.add('soot', block(-w, w, -h, h, 0.004, 0.012, bevel=0), N, dice=0.2, only=[(0, 0, 1)], tone=0.5)
    room.spot('slate', spot(N, 0, 0, 0.0135))
    room.add('oak', block(-0.40, 0.40, -h - 0.085, -h - 0.055, 0.0, 0.070, bevel=0.006), N, grain='x')
    room.add('domus-cream', [geo(tube([(x, -h - 0.047, 0.045), (x + 0.055, -h - 0.047, 0.040)], 0.0065, 7)) for x in (-0.22, 0.05)], N)
    for s in (-1, 1):
        A = N @ shift(s * 0.96, 0.16, 0)
        room.add('bronze', [geo(turn(lathe([(0, 0), (0.045, 0), (0.042, 0.008), (0.016, 0.014), (0, 0.015)], 20), 'x', 90)), tube([(0, 0, 0.01), (0, -0.045, 0.06), (0, -0.035, 0.12), (0, 0.0, 0.135)], [0.009, 0.010, 0.009, 0.008], 9), lathe([(0, 0), (0.030, 0.0), (0.036, 0.008), (0, 0.008)], 18)], A)
        oil(A @ shift(0, 0.008, 0.135) @ rot('y', -90), 1.0 if DAY else 1.7, 0.85, True)
    if not DAY:
        put('deal', block(-L + 0.03, L - 0.03, y1 - 0.022, y1 + 0.003, 0.035, 0.225, bevel=0.005), grain='x', dice=0.3)
        for k, (x, yaw) in enumerate(((-0.45, 14), (0.51, -10))):
            mouse(k, M @ place(x, y1 + 0.003, 0.155, yaw))


def mouse(k, M):
    """A mouse in an apron and a baker's cap, up on the plank and leaning in, its fists in the dough."""
    A = M @ np.diag([1.9, 1.9, 1.9, 1.0])
    name = 'mouse%d' % k
    room.pivot(name, spot(A))
    put = lambda mat, g, **o: room.add(mat, g, A, to=name, lit_at=(0, 0.06, 0.16), **o)      # noqa: E731
    f = S.blend(0.018, S.ell((0, 0.050, -0.006), (0.050, 0.052, 0.048)), S.ell((0, 0.098, 0.010), (0.038, 0.040, 0.034), (24, 0, 0)))
    head = S.blend(0.014, S.ell((0, 0.150, 0.034), (0.039, 0.036, 0.041)), S.ell((0, 0.140, 0.066), (0.021, 0.017, 0.024)), S.ell((0, 0.139, 0.087), (0.0085, 0.0080, 0.0085)), *[S.ell((s * 0.021, 0.137, 0.056), (0.017, 0.014, 0.018)) for s in (-1, 1)])
    ears = [S.carve(S.ell((s * 0.044, 0.190, 0.012), (0.031, 0.031, 0.008), (0, s * 16, -s * 20)), S.ell((s * 0.045, 0.190, 0.023), (0.023, 0.023, 0.009), (0, s * 16, -s * 20)), 0.004) for s in (-1, 1)]
    arms = [S.path([(s * 0.032, 0.110, 0.022), (s * 0.055, 0.080, 0.050), (s * 0.040, 0.046, 0.084)], [0.0165, 0.0150, 0.0115]) for s in (-1, 1)]
    fists = [S.blend(0.004, S.ell((s * 0.038, 0.036, 0.094), (0.0125, 0.0110, 0.0130)), *[S.ell((s * (0.030 + 0.0065 * j), 0.031, 0.104), (0.0036, 0.0060, 0.0050)) for j in range(3)]) for s in (-1, 1)]
    feet = [S.ell((s * 0.028, 0.008, 0.030), (0.016, 0.009, 0.030)) for s in (-1, 1)]
    pink = lambda P: np.clip(0.34 + 0.45 * np.exp(-((P - np.array([0, 0.128, 0.070])) ** 2).sum(axis=1) * 1100) + 0.14 * np.sin(P[:, 0] * 160) * np.sin(P[:, 1] * 130 + P[:, 2] * 90), 0, 1)      # noqa: E731
    put('bakery-fur', S.mould(S.blend(0.006, S.blend(0.013, f, head, *arms, *feet), *ears), 0.0054, 700, None, 'skin', pink))
    put('bakery-skin', S.mould(S.blend(0.002, *fists), 0.0040, 140), tone=0.9)
    put('bakery-skin', [geo(lathe([(0, 0.0), (0.019, 0.0005), (0.0215, 0.003)], 14)).xf(place(s * 0.0445, 0.190, 0.0145, s * 16) @ rot('z', -s * 20) @ rot('x', 90)) for s in (-1, 1)], tone=0.9)
    for s in (-1, 1):                                           # its eyes, and a light in each
        put('touch', geo(ball(0.0084, (s * 0.0245, 0.160, 0.0635), 1)))
        put('domus-cream', geo(ball(0.0022, (s * 0.0245 + 0.0030, 0.1642, 0.0708), 0)), tone=1.0)
    put('touch', geo(ball(0.0066, (0, 0.1415, 0.0955), 1, (1.15, 0.85, 0.9))))
    put('domus-cream', [geo(tube([(s * 0.014, 0.139 + 0.003 * j, 0.082), (s * 0.040, 0.139 + 0.009 * j, 0.082), (s * 0.062, 0.135 + 0.016 * j, 0.074)], 0.00055, 3)) for s in (-1, 1) for j in (-1, 0, 1)])
    put('domus-coat', geo(tube([(0.0, 0.018, -0.046), (0.034, 0.006, -0.050), (0.078, 0.005, -0.040), (0.112, 0.012, -0.012), (0.120, 0.030, 0.002)], [0.0060, 0.0052, 0.0040, 0.0028, 0.0014], 8)), tone=0.8)
    apron = [[(x * wide, y, z0 + deep * math.cos(1.15 * x) + 0.0020 * math.sin(9 * x + 40 * y)) for x in np.linspace(-1, 1, 15)] for y, wide, deep, z0 in ((0.112, 0.022, 0.040, 0.010), (0.092, 0.030, 0.044, 0.008), (0.074, 0.049, 0.047, 0.003), (0.048, 0.054, 0.050, 0.0), (0.016, 0.055, 0.053, 0.0))]
    put('bakery-linen', loft([a + [(x, y, z - 0.002) for x, y, z in a[::-1]] for a in apron]), tone=0.9)
    scarf = [[(rr * math.cos(t), y + 0.004 * math.sin(3 * t), 0.018 + 0.94 * rr * math.sin(t)) for t in (TAU * i / 22 for i in range(22))] for rr, y in ((0.029, 0.123), (0.037, 0.121), (0.0385, 0.114), (0.031, 0.111))]
    put('domus-red', loft(scarf), tone=0.6)
    put('domus-red', geo(prism([(-0.020, 0.0), (0.020, 0.0), (0.0025, -0.027), (-0.0025, -0.027)], 0.0, 0.0035, 'z', 0.001)).xf(shift(0, 0.118, 0.052)), tone=0.6)
    band_ = [(0.0295, 0.0), (0.0305, 0.002), (0.0305, 0.012), (0.0290, 0.013)]
    cap = lathe(band_ + [(0.040, 0.021), (0.0425, 0.029), (0.036, 0.037), (0.018, 0.041), (0, 0.0415)], 20)
    for v in cap.verts:                                         # gathered into its band
        a, r = math.atan2(v.co.z, v.co.x), math.hypot(v.co.x, v.co.z)
        if v.co.y > 0.015:
            v.co.y += 0.0018 * math.sin(9 * a) * (r / 0.04)
            v.co.x *= 1 + 0.030 * math.sin(9 * a)
            v.co.z *= 1 + 0.030 * math.sin(9 * a)
    room.add('bakery-linen', cap, A @ shift(0, 0.180, 0.022) @ rot('x', -8) @ rot('z', 6 if k else -7), to=name, lit_at=(0, 0.06, 0.16), tone=1.0)


def rack():
    """Shelves of slats where the night's bread cools: four rows deep of it."""
    M = at(32.0, 0, Z0)
    q = rng('rack')
    W, D = 0.86, 0.56
    for sx in (-1, 0, 1):
        room.add('oak', [block(sx * W - 0.026, sx * W + 0.026, 0, 2.28, z - 0.026, z + 0.026, bevel=0.007) for z in (0.05, D - 0.02)], M, dice=0.5)
    for k, y in enumerate((0.34, 0.80, 1.26, 1.72, 2.16)):
        room.add('oak', [block(-W - 0.02, W + 0.02, y - 0.030, y, z - 0.028, z + 0.028, bevel=0.006) for z in (0.09, 0.215, 0.34, 0.465, 0.545)], M, grain='x', dice=0.6)
        room.add('oakdark', [block(sx * W - 0.022, sx * W + 0.022, y - 0.066, y - 0.030, 0.078, D - 0.048, bevel=0.004) for sx in (-1, 0, 1)], M, grain='z', dice=0.2)
        if k == 4:
            continue
        for row, z in ((0, 0.165), (1, 0.425)):
            for j in range(6):
                x = (j - 2.5) * 0.283 + 0.018 * (q.random() - 0.5) + (0.014 if j > 2 else -0.014)
                if q.random() < 0.10 + 0.06 * row and k != 2:
                    continue
                loaf(M @ place(x, y, z + 0.014 * (q.random() - 0.5), 360 * q.random()), 0.107 + 0.010 * (q.random() - 0.5), 0.15 + 0.75 * q.random(), lit=(0, 0.05, 0.20))
    for x, y, z in ((-0.55, 2.16, 0.30), (0.30, 2.16, 0.30)):
        basket(M @ shift(x, y, z), 0.20, 0.17, 9)
    room.add('bakery-linen', cloth(0.42, 0.34, 3), M @ shift(-0.42, 1.26, D + 0.004))


def cloth(w, h, seed):
    """A cloth hung over a rail's edge, along x: down in front, and a hand's breadth behind."""
    q = tkit.rng(('cloth', seed))
    ph = 6 * q.random()
    rows = [(-0.055, 0.004), (-0.02, 0.008), (0.0, 0.006), (0.014, -0.010), (0.020, -0.4 * h), (0.022, -0.75 * h), (0.022, -h)]
    face = [[(-w / 2 + w * i / 18, y + 0.004 * math.sin(i * 0.35 + ph) * (y < -0.1), z + (0.014 * math.sin(i * 1.15 + ph + 3 * y) * min(1.0, -y * 9) if y < 0 else 0)) for i in range(19)] for z, y in rows]
    return loft([f + [(x, y, z - 0.004) for x, y, z in f[::-1]] for f in face])


def basket(M, r, h, n=13):
    for k in range(int(h / 0.032)):
        y, rr = 0.016 + 0.032 * k, r * (0.80 + 0.20 * k * 0.032 / h)
        off = lambda j, k=k, rr=rr: rr + (0.0050 if (j + k) % 2 else -0.0040)      # noqa: E731
        room.add('rope', loft([[((off(j) + 0.007 * math.cos(a)) * math.cos(t), y + 0.0165 * math.sin(a), (off(j) + 0.007 * math.cos(a)) * math.sin(t)) for a in (0.0, 2.09, 4.19)] for j, t in enumerate(TAU * j / (2 * n) for j in range(2 * n))], loop=True), M, soft=True)
    room.add('rope', ring(r + 0.004, 0.011, 24, 4), M @ shift(0, h, 0))


# -- the sacks, and who lies on them

def sack(M, long, wide, high, seed):
    """A full sack lying along x, its mouth tied at the far end."""
    q = tkit.rng(('sack', seed))
    a_, b_ = 6 * q.random(), 6 * q.random()
    rows = []
    for x, k in ((-0.5, 0.40), (-0.485, 0.72), (-0.44, 0.92), (-0.33, 1.0), (-0.18, 1.02), (0.0, 0.99), (0.17, 1.02), (0.30, 0.98), (0.385, 0.82), (0.43, 0.52), (0.448, 0.20), (0.47, 0.30), (0.50, 0.36)):
        ring_ = []
        for i in range(20):
            t = TAU * i / 20
            c, s = math.cos(t), math.sin(t)
            fold = 1 + (0.030 * math.sin(5 * t + a_ + 9 * x) + 0.022 * math.sin(9 * t + b_)) * (1.0 + 3.0 * (abs(x) > 0.36))
            ring_.append((x * long, max(0.0, high * 0.5 * (1 + 0.98 * k * fold * math.copysign(abs(s) ** 0.78, s))) - 0.012 * math.cos(7 * x + a_), wide * 0.5 * k * fold * math.copysign(abs(c) ** 0.70, c)))
        rows.append(ring_)
    room.add('bakery-sack', loft(rows), M, soft=True, tone=q.random())
    room.add('rope', geo(turn(ring(0.052 * wide / 0.42, 0.0075, 14, 5), 'z', 90)), M @ shift(0.448 * long, high * 0.5, 0))


def sacks():
    M = at(33.95, 0, 71.98)
    for x, y, z, yaw, k in ((-0.44, 0.0, 0.02, 0, 1), (0.44, 0.0, 0.0, 180, 2), (-0.43, 0.245, -0.01, 180, 3), (0.42, 0.245, 0.01, 2, 4)):
        sack(M @ place(x, y, z, yaw), 0.90, 0.80, 0.27, k)
    sack(M @ place(0.68, 0.485, 0.0, 88), 0.62, 0.36, 0.17, 5)
    if DAY:
        baker(M @ shift(0, 0.485, 0))
    else:                                                       # they are up: his blanket is thrown back, his hat left on it
        fold = [[(-0.72 + 0.62 * i / 16 + 0.010 * math.sin(5 * i + j), y + 0.012 * math.sin(1.2 * i + j), z + 0.014 * math.sin(0.8 * i + 0.7 * j)) for i in range(17)] for j, (y, z) in enumerate(((0.560, -0.22), (0.575, -0.06), (0.570, 0.12), (0.560, 0.30), (0.515, 0.425), (0.36, 0.450), (0.20, 0.450)))]
        room.add('cloth', loft([f + [(x, y - 0.008, z - 0.008) for x, y, z in f[::-1]] for f in fold]), M)
        hat(M @ place(0.22, 0.505, 0.06, 40) @ rot('z', 6))
    A = at(34.25, 1.62, Z0)                                      # a lamp on the wall at their foot
    room.add('bronze', [geo(turn(lathe([(0, 0), (0.045, 0), (0.042, 0.008), (0.016, 0.014), (0, 0.015)], 20), 'x', 90)), tube([(0, 0, 0.01), (0, -0.045, 0.06), (0, -0.035, 0.12), (0, 0.0, 0.135)], [0.009, 0.010, 0.009, 0.008], 9), lathe([(0, 0), (0.030, 0.0), (0.036, 0.008), (0, 0.008)], 18)], A)
    oil(A @ shift(0, 0.008, 0.135) @ rot('y', -90), 1.1 if DAY else 1.5, 0.85, True)
    # On the wall at his feet: two pegs, an apron, a coil of twine. The wall over his head has the old painting.
    P = at(33.52, 1.70, Z0)
    room.spot('wheat', (X1 - 0.004, WHEAT[1], WHEAT[0]))
    room.add('walnut', block(-0.42, 0.42, -0.045, 0.045, 0, 0.022, bevel=0.007), P, grain='x', dice=0.3)
    room.add('oak', [geo(turn(lathe([(0.013, 0), (0.011, 0.050), (0.019, 0.066), (0.015, 0.078), (0, 0.082)], 12), 'x', 80)).xf(shift(x, 0, 0.02)) for x in (-0.28, 0.0, 0.28)], P)
    hung = [[(x * (0.05 + 0.22 * min(1.0, 2.2 * v)) + 0.012 * math.sin(3 * x), -0.74 * v + 0.05 * (1 - abs(x)) * (v < 0.1), 0.050 + 0.024 * math.sin(6.5 * x + 1.0) * min(1.0, 2.5 * v) + 0.01 * v) for x in np.linspace(-1, 1, 19)] for v in (0.0, 0.07, 0.18, 0.34, 0.55, 0.78, 1.0)]
    room.add('bakery-linen', loft([a + [(x, y, z - 0.005) for x, y, z in a[::-1]] for a in hung]), P @ shift(-0.28, 0.0, 0.0), tone=0.8)
    room.add('rope', [geo(turn(ring(0.085 - 0.004 * k, 0.0085, 22, 5), 'x', 88)).xf(shift(0.28 + 0.004 * k, -0.085, 0.040 + 0.013 * k)) for k in range(3)], P)


def hat(M):
    """Of plaited straw, wide in the brim."""
    prof = [(0.198, 0.004), (0.206, 0.000), (0.204, 0.010), (0.160, 0.014), (0.112, 0.014), (0.104, 0.022), (0.099, 0.070), (0.086, 0.094), (0.050, 0.106), (0, 0.108)]
    bm = lathe(prof, 34)
    for v in bm.verts:
        a, r = math.atan2(v.co.z, v.co.x), math.hypot(v.co.x, v.co.z)
        v.co.y += 0.012 * max(0.0, r - 0.11) / 0.09 * math.sin(2 * a + 0.6)
    room.add('straw', bm, M, tone=0.6)
    room.add('cloth', lathe([(0.1045, 0.020), (0.1080, 0.022), (0.1045, 0.046), (0.1005, 0.047)], 30), M)


def baker(M):
    """On his back, his knees up under a blanket, his hands folded, his hat over his face: he sleeps while it bakes."""
    tunic = S.blend(0.05, S.ell((0.10, 0.125, 0), (0.24, 0.125, 0.175)), S.ell((0.34, 0.125, 0), (0.15, 0.115, 0.190)), S.ell((0.44, 0.115, 0), (0.07, 0.075, 0.195)), *[S.path([(0.42, 0.125, s * 0.185), (0.33, 0.115, s * 0.235)], [0.070, 0.066]) for s in (-1, 1)])
    folds = lambda P: 0.0045 * np.sin(38 * P[:, 0] + 14 * np.abs(P[:, 2]) + 3 * np.sin(20 * P[:, 2])) * (P[:, 1] > 0.05)      # noqa: E731
    room.add('bakery-linen', S.mould(tunic.shifted(folds), 0.013, 1500), M, soft=True, tone=0.8)
    arms = S.blend(0.010, *[S.path([(0.32, 0.120, s * 0.245), (0.16, 0.155, s * 0.262), (0.11, 0.170, s * 0.245), (0.075, 0.262, s * 0.085)], [0.046, 0.042, 0.041, 0.030]) for s in (-1, 1)],
                   S.ell((0.070, 0.272, 0.030), (0.036, 0.020, 0.058), (0, 0, 0)), S.ell((0.082, 0.292, -0.026), (0.034, 0.018, 0.056)), *[S.path([(0.066 + 0.017 * k, 0.303, -0.055), (0.062 + 0.017 * k, 0.304, 0.004), (0.058 + 0.017 * k, 0.292, 0.040)], [0.0095, 0.0090, 0.0075]) for k in range(-1, 3)])
    room.add('bakery-skin', S.mould(arms, 0.0085, 1500), M, soft=True, tone=0.5)
    neck = S.blend(0.02, S.path([(0.46, 0.115, 0), (0.56, 0.155, 0)], [0.055, 0.052]), S.ell((0.645, 0.185, 0), (0.108, 0.090, 0.080)), *[S.ell((0.635, 0.185, s * 0.080), (0.022, 0.026, 0.011)) for s in (-1, 1)])
    room.add('bakery-skin', S.mould(neck, 0.011, 420), M, soft=True, tone=0.55)
    room.add('bakery-fur', S.mould(S.blend(0.012, S.ell((0.700, 0.165, 0), (0.078, 0.088, 0.088)), S.ell((0.575, 0.215, 0), (0.040, 0.036, 0.058))), 0.012, 300), M, tone=0.15)      # his hair, and what shows of his beard
    hat(M @ shift(0.665, 0.235, 0.0) @ rot('z', 9))
    high = lambda x: 0.155 + 0.215 * math.exp(-((x + 0.36) / 0.17) ** 2) + 0.03 * math.exp(-((x + 0.80) / 0.10) ** 2)      # noqa: E731
    across = ((-0.40, 0.0, 0), (-0.30, 0.01, 0.10), (-0.21, 0.0, 0.45), (-0.13, 0.0, 0.92), (-0.05, 0.0, 0.93), (0.03, 0.0, 0.94), (0.11, 0.0, 0.95), (0.19, 0.0, 0.55), (0.28, 0.0, 0.16), (0.37, 0.0, 0.03), (0.420, -0.05, 0), (0.432, -0.16, 0), (0.436, -0.28, 0))
    rows = [[(x + 0.010 * math.sin(11 * z), 0.012 + y + high(x) * k + 0.007 * math.sin(26 * x + 9 * z) + 0.005 * math.sin(41 * x - 13 * z) * (k < 0.8), z + 0.010 * math.sin(17 * x) * (y < -0.02)) for z, y, k in across] for x in np.linspace(-0.80, 0.06, 23)]
    room.add('cloth', loft([a + [(x, y - 0.010, z - 0.004) for x, y, z in a[::-1]] for a in rows]), M, soft=True, tone=0.4)
    for s in (-1, 1):                                           # his feet stick out of it
        foot = S.blend(0.012, S.path([(-0.76, 0.055, s * 0.075), (-0.835, 0.060, s * 0.082)], [0.040, 0.040]), S.path([(-0.845, 0.060, s * 0.082), (-0.865, 0.150, s * 0.090), (-0.868, 0.205, s * 0.094)], [0.040, 0.036, 0.030]), *[S.ell((-0.872, 0.244 - 0.007 * k, s * (0.066 + 0.018 * k)), (0.0125, 0.019 - 0.0015 * k, 0.0100 - 0.0006 * k)) for k in range(5)])
        room.add('bakery-skin', S.mould(foot, 0.0075, 520), M, soft=True, tone=0.6)


# -- the bench

def bench():
    """Where a loaf is knocked on: four lamps over it, one a proof. What is good goes to the basket, what is dull to the pigs."""
    M = at(30.72, 0, Z1, 180)                                    # x to the west: to the right of whoever faces it
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **k)      # noqa: E731
    W, D, H = 1.33, 0.70, 0.92
    put('deal', boards(-W, W, H - 0.060, H, 0.02, D, 3, 'x', 0.010), grain='x', dice=0.17)
    put('walnut', [block(-W + 0.10, W - 0.10, H - 0.20, H - 0.060, D - 0.075, D - 0.050, bevel=0.005), *[block(s * (W - 0.10) - 0.012, s * (W - 0.10) + 0.012, H - 0.20, H - 0.060, 0.06, D - 0.05, bevel=0.004) for s in (-1, 1)]], grain='x', dice=0.4)
    for x in (-W + 0.12, 0.0, W - 0.12):
        put('walnut', turned(H - 0.060, 0.050, 18), shift(x, 0, D - 0.10), soft=True)
        put('walnut', block(x - 0.035, x + 0.035, 0, H - 0.060, 0.04, 0.11, bevel=0.007))
    put('deal', boards(-W + 0.08, W - 0.08, 0.20, 0.235, 0.06, D - 0.10, 3, 'x', 0.006), grain='x', dice=0.3)
    put('bronze', [geo(turn(lathe([(0.017, 0), (0.008, 0.010), (0.018, 0.022), (0.013, 0.032), (0, 0.036)], 14), 'x', 90)).xf(shift(x, H - 0.13, D - 0.050)) for x in (-0.72, 0.72)])
    # Its middle: a round of marble, and the knocker on its rest.
    put('pavon', lathe([(0, 0.034), (0.165, 0.034), (0.176, 0.026), (0.176, 0.0)], 40), shift(0, H, 0.36))
    room.spot('test', spot(M, 0, H + 0.034, 0.36))
    room.pivot('tested', (0, 0, 0))
    loaf(M @ place(0, H + 0.034, 0.36, 15), 0.112, 0.55, 'tested', (0, 0.12, 0))
    hinge = (0.47, H + 0.150, 0.36)
    put('walnut', [lathe([(0, 0), (0.060, 0), (0.062, 0.012), (0.026, 0.024), (0.018, 0.060), (0.024, 0.090), (0.016, 0.118), (0, 0.120)], 20)], shift(hinge[0], H, hinge[2]))
    put('bronze', [block(-0.010, 0.010, 0.105, 0.170, s * 0.022 - 0.004, s * 0.022 + 0.004, bevel=0.002) for s in (-1, 1)] + [geo(turn(cylinder(0.006, 0.060, (0, 0, 0), 10, 0.001), 'x', 90)).xf(shift(0, 0.150, 0))], shift(hinge[0], H, hinge[2]))
    room.pivot('mallet', spot(M, *hinge))
    K = shift(*hinge)
    put('deal', geo(turn(lathe([(0, -0.03), (0.011, -0.028), (0.0125, 0.05), (0.010, 0.22), (0.0135, 0.38), (0.015, 0.40), (0, 0.402)], 14), 'z', 90)), K, to='mallet', grain='x', lit_at=(0, 0.10, -0.05))
    put('oak', geo(lathe([(0, -0.070), (0.038, -0.066), (0.044, -0.052), (0.046, 0.030), (0.040, 0.044), (0, 0.048)], 22)), K @ shift(-0.445, 0.0, 0), to='mallet', lit_at=(0, 0.10, -0.05))
    put('bronze', [geo(band(0.0452, 0.0458, y, y + 0.010, 0.002, 26)) for y in (-0.048, 0.020)], K @ shift(-0.445, 0.0, 0), to='mallet', lit_at=(0, 0.10, -0.05))
    # The board with four lamps: a ring of bronze each, the glass in it the site's to light.
    B = M @ shift(0, 1.60, 0)
    room.add('walnut', block(-1.02, 1.02, -0.215, 0.215, 0, 0.030, bevel=0.010), B, grain='x', dice=0.3)
    room.add('gilt', join(*[block(*v, bevel=0.003) for v in ((-0.985, 0.985, -0.180, -0.168, 0.030, 0.037), (-0.985, 0.985, 0.168, 0.180, 0.030, 0.037), (-0.985, -0.973, -0.168, 0.168, 0.030, 0.037), (0.973, 0.985, -0.168, 0.168, 0.030, 0.037))]), B)
    for k in range(4):
        x = -0.705 + 0.47 * k
        room.add('bronze', geo(turn(lathe([(0.066, 0.030), (0.064, 0.050), (0.074, 0.060), (0.088, 0.052), (0.092, 0.030)], 32), 'x', 90)), B @ shift(x, 0.050, 0))
        room.add('soot', geo(turn(lathe([(0, 0.034), (0.066, 0.034)], 26), 'x', 90)), B @ shift(x, 0.050, 0))
        room.spot('proof%d' % k, spot(B, x, 0.050, 0.046))
        room.spot('name%d' % k, spot(B, x, -0.105, 0.0312))
    # To the left, what is still to be tested; to the right the basket.
    put('oak', boards(-1.26, -0.58, H, H + 0.022, 0.22, 0.52, 2, 'x', 0.005), grain='x', dice=0.2)
    for j, (x, z, t) in enumerate(((-1.12, 0.36, 0.45), (-0.86, 0.38, 0.8), (-0.99, 0.37, 0.3))):
        loaf(M @ place(x, H + 0.022 + (0.062 if j == 2 else 0), z, 50 * j), 0.108, t, lit=(0, 0.10, -0.08))
    basket(M @ shift(0.95, H, 0.36), 0.205, 0.15)
    for x, z, y, yaw in ((-0.075, 0.05, 0.075, 10), (0.090, 0.03, 0.080, 60), (0.0, -0.09, 0.078, 100), (0.02, 0.02, 0.140, 30)):
        loaf(M @ place(0.95 + x, H + y, 0.36 + z, yaw) @ rot('x', 8 * z * 10) @ rot('z', -60 * x), 0.100, 0.35 + 3 * abs(x), lit=(0, 0.10, -0.08))
    put('bakery-linen', cloth(0.30, 0.20, 8), shift(0.95, H + 0.158, 0.36 + 0.212))
    # What the bench is worked with: a hoop to try the size by, a stamp, a pair of scales no larger than a hand, crumbs.
    put('bronze', geo(turn(ring(0.112, 0.0065, 34, 7), 'x', 74)), shift(-0.30, H + 0.112, 0.115))
    put('bronze', [lathe([(0, 0), (0.030, 0), (0.030, 0.010), (0.012, 0.016), (0.009, 0.045), (0.017, 0.058), (0.012, 0.072), (0, 0.076)], 20)], shift(0.30, H, 0.55))
    G = shift(0.30, H, 0.150)
    put('bronze', [lathe([(0, 0), (0.050, 0), (0.052, 0.008), (0.016, 0.018), (0.008, 0.040), (0.007, 0.230), (0.012, 0.238), (0, 0.250)], 20), tube([(-0.135, 0.212, 0), (-0.06, 0.222, 0), (0, 0.228, 0), (0.06, 0.234, 0), (0.135, 0.244, 0)], [0.0035, 0.005, 0.007, 0.005, 0.0035], 7)], G)
    for s, y in ((-1, 0.212), (1, 0.244)):
        put('iron', [tube([(s * 0.135, y, 0), (s * 0.135 + 0.040 * math.cos(a), y - 0.120, 0.040 * math.sin(a))], 0.0012, 3) for a in (0.5, 2.6, 4.7)], G)
        put('bronze', lathe([(0, -0.012), (0.028, -0.009), (0.046, 0.0), (0.044, 0.001), (0.026, -0.007), (0, -0.010)], 22), G @ shift(s * 0.135, y - 0.120, 0))
    q = rng('crumbs')
    put('bakery-crust', [geo(ball(0.0030 + 0.0025 * q.random(), (0.62 * (q.random() - 0.5), 0.002, 0.40 + 0.34 * (q.random() - 0.5)), 0)) for _ in range(22)], shift(0, H, 0))
    oil(M @ place(0.60, H, 0.17, 60), 1.1 if DAY else 1.7, 0.95)
    oil(M @ place(-0.46, H, 0.14, 120), 0.9 if DAY else 1.5, 0.95)
    for x, r, h in ((-0.80, 0.19, 0.20), (-0.30, 0.17, 0.16)):   # on the shelf under it
        basket(M @ shift(x, 0.235, 0.34), r, h, 9)
    put('clay', bowl(0.19, 0.12, 28), shift(0.32, 0.235, 0.34))
    put('bakery-dough', lathe([(0.17, 0.092), (0.13, 0.128), (0.06, 0.146), (0, 0.150)], 22), shift(0.32, 0.235, 0.34))
    sack(M @ place(0.82, 0.235, 0.33, 10), 0.62, 0.34, 0.20, 9)
    # The pigs' bin, on the floor at its end.
    P = at(29.0, 0, 78.10)
    room.add('oak', staves(0.56, 0.235, 0.268, 15), P)
    room.add('iron', [band(0.238, 0.243, 0.06, 0.092, 0.005, 34), band(0.262, 0.266, 0.42, 0.452, 0.005, 34)], P)
    room.add('soot', lathe([(0, 0.30), (0.238, 0.30)], 22), P)
    for x, z, y, a, b in ((-0.09, 0.04, 0.31, 20, 14), (0.10, 0.02, 0.32, 80, -18), (0.0, -0.11, 0.33, 150, 24), (0.02, 0.05, 0.385, 200, 8)):
        loaf(P @ place(x, y, z, a) @ rot('x', b), 0.102, 0.95, lit=(0, 0.14, -0.05))
    room.spot('bin', (29.0, 0.44, 78.10))
    room.spot('pigs', (29.0, 1.12, Z1 - 0.012))
    room.add('walnut', block(29.0 - 0.21, 29.0 + 0.21, 1.02, 1.22, Z1 - 0.012, Z1, bevel=0.004), dice=0.2, only=[(0, 0, -1), (0, 1, 0)], grain='x')


# -- the lady of the house

def lady():
    """Between the bench and the oven, on a pillar of the mill's own lava: a Roman lady, a museum's scan of a cast of her portrait (scan.py, ../SOURCES.md)."""
    x, top, z, gaze = LADY
    M = at(x, 0, z, 180)
    square = lambda rows: loft([[(sx * w, y, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in rows])      # noqa: E731
    room.add('marble', tkit.bev(square([(0.0, 0.170), (0.080, 0.170)]), 0.005), M, grain='x', dice=0.18)
    room.add('marble', square([(0.080, 0.162), (0.094, 0.162), (0.106, 0.154), (0.118, 0.143), (0.130, 0.139)]), M, grain='x')
    room.add('bakery-lava', tkit.bev(square([(0.128, 0.132), (top - 0.110, 0.132)]), 0.004), M, dice=0.17, tone=0.35)
    room.add('marble', square([(top - 0.114, 0.139), (top - 0.104, 0.141), (top - 0.090, 0.146), (top - 0.076, 0.157), (top - 0.064, 0.164), (top - 0.048, 0.165)]), M, grain='x')
    room.add('marble', tkit.bev(square([(top - 0.048, 0.172), (top, 0.172)]), 0.005), M, grain='x', dice=0.09)
    G = at(x, top, z, gaze)
    room.pivot('bust', (x, top, z))
    skin = cast('roman-lady')
    T = skin.L.reshape(-1, 3)
    A = (skin.V[T] @ G[:3, :3].T) + G[:3, 3]
    F = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    eyes = np.array([(ex, ey, ez) for ex in np.arange(27.6, 34.0, 0.4) for ey in (0.9, 1.6, 2.5) for ez in np.arange(72.2, 78.0, 0.4) if ex < 32.0 or ez < 77.6])
    met = ((eyes[None] - A.mean(axis=1)[:, None]) * F[:, None]).sum(axis=2).max(axis=1) > 0      # what looks at the wall alone is not kept
    keep = met & np.all(skin.V[T][:, :, 1] > SEAT, axis=1)
    room.add('statuary', type(skin)(skin.V, T[keep], skin.N.reshape(-1, 3, 3)[keep].reshape(-1, 3), skin.K.reshape(-1, 3)[keep].ravel(), skin.ramp, skin.finish), G, to='bust')
    foot = [(0.095, 0.0), (0.0965, 0.006), (0.094, 0.012), (0.084, 0.0165), (0.070, 0.021), (0.058, 0.027), (0.050, 0.034), (0.047, 0.043), (0.052, 0.052), (0.064, 0.059), (0.069, 0.069), (0.066, 0.080), (0.056, 0.088), (0.0, 0.0885)]
    room.add('statuary', lathe(foot, 32), G @ shift(0.0094, 0, -0.0036), to='bust', tone=0.62, only=[(-1, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)])
    room.close = ['bust']
    room.spot('name', spot(M, 0, top - 0.194, 0.1335))      # above the bench's top, which hid the end of it
    # The lamps' light, as if there were more of it: over her, on the oven's side of her face. The door has the other.
    room.area(LAMP, (32.98, 2.30, 77.42), (x, top + 0.40, z), 0.16, 0.16, 2.2 if DAY else 2.6, spread=30)


# -- the hatch

def hatch():
    """To the street, and barred: a shelf, a shutter of planks that goes up in its grooves, an oak bar in two iron keeps. The visitor opens it, and nobody else."""
    M = at(X0, 0, HATCH, 90)                                     # x to the north: to the right of whoever faces it
    put = lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **k)      # noqa: E731
    w, y0, y1, deep = 0.55, 1.02, 1.82, 0.40
    box = [(-w, y0), (w, y0), (w, y1), (-w, y1), (-w, y0)]
    put('stone', strip([(u, v, 0.0) for u, v in box], [(u, v, -deep) for u, v in box], (0, (y0 + y1) / 2, -deep / 2)), dice=0.2)
    put('sky', block(-w - 0.02, w + 0.02, y0 - 0.02, y1 + 0.02, -deep - 0.02, -deep - 0.01, bevel=0), ghost=True, only=[(1, 0, 0)])
    room.spot('street', spot(M, 0, (y0 + y1) / 2, -deep + 0.004))
    put('walnut', join(*[block(*v, bevel=0.010) for v in ((-w - 0.11, -w + 0.005, y0 - 0.02, y1 + 0.02, 0, 0.050), (w - 0.005, w + 0.11, y0 - 0.02, y1 + 0.02, 0, 0.050), (-w - 0.14, w + 0.14, y1 - 0.005, y1 + 0.10, 0, 0.060))]), grain='y', dice=0.3)
    put('walnut', block(-w - 0.17, w + 0.17, y1 + 0.10, y1 + 0.135, 0, 0.095, bevel=0.010), grain='x', dice=0.3)
    put('libraryband', block(-w - 0.02, w + 0.02, y1 + 0.175, y1 + 0.385, 0, 0.022, bevel=0.005), dice=0.2)
    room.spot('main', spot(M, 0, y1 + 0.280, 0.0232))
    put('oak', block(-w - 0.14, w + 0.14, y0 - 0.060, y0, -0.02, 0.37, bevel=0.012), grain='x', dice=0.14)
    for s in (-1, 1):
        put('oak', prism([(0, 0), (0.30, 0), (0.29, -0.05), (0.16, -0.12), (0.07, -0.26), (0.05, -0.40), (0, -0.42)], s * 0.50 - 0.030, s * 0.50 + 0.030, 'x', bevel=0.007), shift(0, y0 - 0.060, 0))
    # The shutter, just within the wall's face.
    room.pivot('shutter', spot(M, 0, y0, -0.05))
    lit = (0.14, 0, 0)
    edge = [-w + 0.004 + (2 * w - 0.008) * k / 7 for k in range(8)]
    put('oak', [block(a + 0.002, b - 0.002, y0 + 0.004, y1 - 0.004, -0.070 + 0.002 * (k % 2), -0.036 + 0.003 * (k % 3), bevel=0.005) for k, (a, b) in enumerate(zip(edge, edge[1:]))], to='shutter', dice=0.3, lit_at=lit)
    put('oakdark', [block(-w + 0.03, w - 0.03, y, y + 0.075, -0.036, -0.012, bevel=0.005) for y in (y0 + 0.10, y1 - 0.18)], to='shutter', grain='x', lit_at=lit)
    put('ironworn', [geo(ball(0.0085, ((a + b) / 2, y + 0.037, -0.011), 1, (1, 1, 0.6))) for y in (y0 + 0.10, y1 - 0.18) for a, b in zip(edge, edge[1:])], to='shutter', lit_at=lit)
    put('iron', geo(turn(ring(0.034, 0.006, 20, 6), 'x', 78)), shift(0, y0 + 0.335, 0.006), to='shutter', lit_at=lit)
    for s in (-1, 1):                                           # the keeps, and the bar in them
        put('iron', prism([(0.050, 1.33), (0.050, 1.43), (0.062, 1.43), (0.062, 1.352), (0.112, 1.352), (0.112, 1.43), (0.124, 1.43), (0.124, 1.34), (0.112, 1.33)], s * 0.61 - 0.020, s * 0.61 + 0.020, 'x', 0.002))
    room.pivot('bar', spot(M, -0.61, 1.39, 0.087))
    put('oak', block(-0.72, 0.72, 1.354, 1.424, 0.064, 0.110, bevel=0.009), to='bar', grain='x', dice=0.3, lit_at=lit)
    # On the shelf the tray: what is ready, by the batch.
    room.pivot('tray', spot(M, 0, y0, 0.20))
    put('deal', join(block(-0.40, 0.40, y0 + 0.002, y0 + 0.016, 0.05, 0.345, bevel=0.003), *[block(s * 0.40 - 0.008, s * 0.40 + 0.008, y0 + 0.002, y0 + 0.050, 0.05, 0.345, bevel=0.003) for s in (-1, 1)], *[block(-0.40, 0.40, y0 + 0.002, y0 + 0.036, z - 0.006, z + 0.006, bevel=0.002) for z in (0.052, 0.343)]), to='tray', grain='x', lit_at=lit)
    room.pivot('batch', (0, 0, 0))
    for k in range(6):
        loaf(M @ place(-0.26 + 0.26 * (k % 3), y0 + 0.017, 0.130 + 0.132 * (k // 3), 40 * k), 0.066, 0.3 + 0.08 * k, 'batch', (0.10, 0.08, 0))
    A = M @ shift(-0.98, 1.92, 0)
    room.add('bronze', [geo(turn(lathe([(0, 0), (0.045, 0), (0.042, 0.008), (0.016, 0.014), (0, 0.015)], 20), 'x', 90)), tube([(0, 0, 0.01), (0, -0.045, 0.06), (0, -0.035, 0.12), (0, 0.0, 0.135)], [0.009, 0.010, 0.009, 0.008], 9), lathe([(0, 0), (0.030, 0.0), (0.036, 0.008), (0, 0.008)], 18)], A)
    oil(A @ shift(0, 0.008, 0.135) @ rot('y', -90), 1.0 if DAY else 1.8, 0.85, True)


# -- in the corners, and overhead

def corner():
    """South of the oven: peels stood against the wall, a rake for the ash, a bucket of it, a broom."""
    q = rng('corner')
    for k, (x, lean, side, size) in enumerate(((34.62, -7, 3, 1.0), (34.30, -8, -2, 0.92))):
        P = at(x, 0.0, Z1 - 0.34, 180) @ rot('x', lean) @ rot('z', side)
        room.add('deal', prism([(-0.018 * size, 0.0), (0.018 * size, 0.0), (0.020 * size, 1.36), (0.120 * size, 1.50), (0.140 * size, 1.64), (0.140 * size, 1.84), (0.100 * size, 1.95), (-0.100 * size, 1.95), (-0.140 * size, 1.84), (-0.140 * size, 1.64), (-0.120 * size, 1.50), (-0.020 * size, 1.36)], -0.010, 0.010, 'z', 0.005), P, dice=0.3)
    R = at(33.98, 0.0, Z1 - 0.30, 180) @ rot('x', -8) @ rot('z', -4)
    room.add('iron', [tube([(0, 0, 0), (0, 1.62, 0)], 0.011, 8), block(-0.13, 0.13, 1.60, 1.67, -0.006, 0.006, bevel=0.003)], R)
    B = at(34.10, 0, 78.02)
    room.add('iron', lathe([(0, 0), (0.115, 0), (0.120, 0.010), (0.150, 0.250), (0.156, 0.256), (0.150, 0.262), (0.144, 0.252), (0.118, 0.06)], 28), B)
    room.add('ash', lathe([(0, 0.215), (0.06, 0.205), (0.139, 0.180)], 18), B)
    room.add('ironworn', tube([(0.150 * math.cos(t), 0.250 + 0.150 * math.sin(t), 0.02) for t in np.linspace(0.05, math.pi - 0.05, 15)], 0.0048, 6), B @ rot('y', 25))


def overhead():
    """From each rib a bronze lamp with three spouts on its chains."""
    for k, (x, z) in enumerate(((29.25, 75.05), (32.60, 74.70))):
        y, top = 2.42, vault(z, 0.13)
        M = at(x, y, z, 30 * k)
        room.add('bronze', [lathe([(0, -0.050), (0.020, -0.046), (0.030, -0.028), (0.090, -0.010), (0.128, 0.020), (0.132, 0.030), (0.090, 0.046), (0.040, 0.054), (0.030, 0.074), (0.012, 0.086), (0, 0.090)], 30)], M)
        room.add('iron', tube([(0, top - y, 0), (0, 0.46, 0)], 0.0050, 6), M)
        room.add('iron', geo(ring(0.024, 0.005, 14, 5)).xf(shift(0, 0.44, 0) @ rot('x', 90)), M)
        for j in range(3):
            a = TAU * j / 3
            c, s = math.cos(a), math.sin(a)
            room.add('bronze', tube([(0.105 * c, 0.022, 0.105 * s), (0.155 * c, 0.024, 0.155 * s), (0.188 * c, 0.036, 0.188 * s)], [0.028, 0.019, 0.021], 9), M)
            room.add('iron', tube([(0.085 * c, 0.044, 0.085 * s), (0.012 * c, 0.43, 0.012 * s)], 0.0030, 4), M)
            LIT.extend(spot(M, 0.190 * c, 0.040, 0.190 * s))
        FLAMES.append((spot(M, 0, 0.16, 0), 1.6 if DAY else 5.0))
        FLAMES.append((spot(M, 0, -0.20, 0), 0.6 if DAY else 2.0))


def lamps():
    for p, watts in FLAMES:
        room.point(LAMP, p, watts * (6 if DAY else 20), 0.025)
    room.spot('flames', LIT)


fabric()
oven()
measure()
mill()
trough()
rack()
sacks()
bench()
lady()
hatch()
corner()
overhead()
lamps()
room.write(FOLDER)
