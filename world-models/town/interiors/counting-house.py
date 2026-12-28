# The counting house's inside (rooms.py 'counting-house'): the office of an engine that owns every number, and of whoever may only ask it and explain. By
# Office hours the sun comes down a well in the ceiling on to its wheels; after hours one lamp hangs there and its beads are lit from behind.
#
#   blender --background --python counting-house.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the ground; src/world/village/interiors/plan.js has the same stands as solids. The engine's
# beads, its number wheels and what is written are the site's (counting-house.js).
import math
import os
import sys

import bmesh
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import parts                                                  # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors import faces                                    # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import bowl, coiled, gear, head, jug, lamp, ring, sheet, strip      # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['counting-house']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID = DOOR['mid']
CEIL = 4.12                                                    # the boards' under side
WELL = (31.75, X1, 56.95, 59.85, 6.5)                          # the light well over the engine: x, x, z, z, its top
SUN = (0.167, 0.872, 0.460)                                    # toward it, src/world/sky.js sunDir(11)
MOON = (-0.62, 0.64, 0.45)                                     # toward it, src/world/village/index.js MOON
room = Room('counting-house', MODE)
LAMP, HIGH, SKY = 0, 1, 2                                      # the light map's three: the lamps; what comes down the well; what comes by the door
FLAMES = []                                                    # [spot, watts] of each lamp
LIT = []                                                       # where their flames stand: the site draws them


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('counting', name))


def oil(M, k=0, watts=1.0, size=1.0):
    S = M @ np.diag([size, size, size, 1.0])
    bronze, nose = lamp()
    room.add('bronze', bronze, S)
    LIT.extend((S @ np.array([nose[0], nose[1] - 0.050, nose[2], 1.0]))[:3])
    FLAMES.append(((S @ np.array([*nose, 1.0]))[:3], watts))


# -- the fabric

def fabric():
    room.add('cubes', block(X0 - 0.02, X1, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    F = at(X0, 0, Z1, 90)                                           # the front, seen from inside: u runs from the south end to the north one
    room.add('plaster', parts.wall(Z1 - Z0, 0.0, CEIL, 0.06, [{'u': Z1 - MID, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring'], 'arch': True}]), F, mapped=True, only=[(1, 0, 0)])
    room.add('plaster', block(X0, X1, 0, CEIL, Z0 - 0.1, Z0, bevel=0), mapped=True, only=[(0, 0, 1)])
    room.add('plaster', block(X0, X1, 0, CEIL, Z1, Z1 + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    a, b, c, d, top = WELL
    room.add('plaster', block(X1, X1 + 0.1, 0, CEIL, Z0, Z1, bevel=0), mapped=True, only=[(-1, 0, 0)])
    # The well: four limewashed sides up to the sky.
    room.add('limewash', block(X1, X1 + 0.1, CEIL, top, c, d, bevel=0), mapped=True, only=[(-1, 0, 0)])
    room.add('limewash', block(a - 0.1, a, CEIL, top, c, d, bevel=0), mapped=True, only=[(1, 0, 0)])
    room.add('limewash', block(a, b, CEIL, top, c - 0.1, c, bevel=0), mapped=True, only=[(0, 0, 1)])
    room.add('limewash', block(a, b, CEIL, top, d, d + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    for k in range(5):                                              # iron bars across its mouth
        room.add('iron', tube([(a, top - 0.25, c + (d - c) * (k + 0.5) / 5), (b, top - 0.25, c + (d - c) * (k + 0.5) / 5)], 0.013, 7))
    # Boards on joists on two beams, round the well.
    for x0, x1, z0, z1 in ((X0, a, Z0, Z1), (a, b, Z0, c), (a, b, d, Z1)):
        room.add('boards', block(x0, x1, CEIL, CEIL + 0.03, z0, z1, bevel=0), grain='z', mapped=True, only=[(0, -1, 0)])
    for k in range(13):
        z = Z0 + 0.27 + 0.54 * k
        x1 = a - 0.10 if c - 0.1 < z < d + 0.1 else X1
        room.add('oakdark', block(X0, x1, CEIL - 0.15, CEIL, z - 0.055, z + 0.055, bevel=0), grain='x', dice=0.8, only=[(0, -1, 0), (0, 0, 1), (0, 0, -1)])
    for x in (29.35, a - 0.10):
        room.add('oak', block(x - 0.13, x + 0.13, CEIL - 0.42, CEIL - 0.15, Z0, Z1, bevel=0.018), grain='z', dice=0.8)
        for s, z in ((-1, Z0), (1, Z1)):                            # a carved bracket under each end
            room.add('oak', prism([(0, 0), (0.62, 0), (0.60, -0.06), (0.42, -0.10), (0.34, -0.20), (0.18, -0.26), (0.13, -0.42), (0.0, -0.46)] if s < 0 else [(0, 0), (-0.62, 0), (-0.60, -0.06), (-0.42, -0.10), (-0.34, -0.20), (-0.18, -0.26), (-0.13, -0.42), (0.0, -0.46)], -0.10, 0.10, 'x', bevel=0.010), shift(x, CEIL - 0.42, z))
            room.add('gilt', [geo(turn(cylinder(0.050, 0.225, (0, 0, 0), 16, 0.006), 'z', 90)).xf(shift(x, CEIL - 0.42 - 0.155, z - s * 0.27))])
    room.add('oak', block(a - 0.07, a + 0.02, CEIL - 0.30, CEIL + 0.02, c - 0.07, d + 0.07, bevel=0.010), grain='z', dice=0.5)
    for s in (-1, 1):                                               # the kerb round the well's mouth
        z = c if s < 0 else d
        room.add('oak', block(a, b, CEIL - 0.30, CEIL + 0.02, z - 0.07, z + 0.07, bevel=0.014), grain='x', dice=0.7)
    # A stone skirting, and a painted moulding under the joists.
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X1, Z0), (X1, Z1), -1)):
        room.add('verde', geo(run_moulding([(0, 0), (0.05, 0), (0.05, 0.11), (0.03, 0.14), (0, 0.15)], p, q, s)), dice=1.0)
        room.add('marble', geo(run_moulding([(0, 0), (0.02, 0), (0.05, 0.04), (0.09, 0.06), (0.09, 0.09), (0, 0.09)], p, q, s)).xf(shift(0, 3.10, 0)), dice=0.4)
        room.add('gilt', geo(run_moulding([(0, 0), (0.014, 0), (0.014, 0.018), (0, 0.018)], p, q, s)).xf(shift(0, 3.02, 0)), dice=2.0)


# -- the engine

def plate_(poly, z0, z1):
    return prism(poly, z0, z1, 'z', 0.005)


E = at(34.30, 0, MID, -90)                                     # its own frame: x to the visitor's right, y up, z out of it toward them
FRONT = 2.02                                                   # how far its face is from its back
GLOWS = []                                                     # the lamps hidden in it: [spot, watts]
YEARS, HALF, BEADS = 30, 1.12, (1.50, 2.86)                    # its wires: one a year; half the row's width; from and to


def engine():
    # A step of dark stone, and a cabinet in walnut whose front is open on its wheelwork.
    room.add('verde', block(-1.50, 1.50, 0, 0.12, 0.0, FRONT + 0.26, bevel=0.016), E, dice=0.35)
    room.add('marble', block(-1.42, 1.42, 0.12, 0.20, 0.0, FRONT + 0.14, bevel=0.014), E, dice=0.35)
    y0, y1, d = 0.20, 1.22, FRONT
    room.add('verde', block(-1.32, 1.32, y0, y1, 0.1, d - 0.30, bevel=0), E, dice=0.2, only=[(-1, 0, 0), (0, 0, -1), (0, 0, 1)], tone=0.7)
    for x0, x1 in ((-1.36, -1.22), (1.22, 1.36)):
        room.add('walnut', block(x0, x1, y0, y1, 0.1, d, bevel=0.010), E, dice=0.4)
    room.add('walnut', [block(-1.38, 1.38, y0, y0 + 0.11, 0.1, d + 0.02, bevel=0.010), block(-1.40, 1.40, y1 - 0.02, y1 + 0.06, 0.05, d + 0.05, bevel=0.012)], E, grain='x', dice=0.4)
    room.add('gilt', [block(-1.385, 1.385, y0 + 0.122, y0 + 0.142, d - 0.02, d + 0.012, bevel=0), block(-1.41, 1.41, y1 + 0.015, y1 + 0.028, d - 0.02, d + 0.062, bevel=0.003)], E)
    for s in (-1, 1):                                               # its sides: a panel in each
        room.add('walnut', [block(*sorted((s * 1.32, s * 1.375)), a, b, u, v, bevel=0.008) for a, b, u, v in ((0.34, 0.44, 0.2, d - 0.14), (1.06, 1.16, 0.2, d - 0.14), (0.44, 1.06, 0.2, 0.32), (0.44, 1.06, d - 0.28, d - 0.14), (0.44, 1.06, 0.95, 1.07))], E, grain='z', dice=0.6)
    # The wheels: a great one, its pinion, two between, each on an arbor in a bronze cock.
    for name, x, y, r, teeth, spokes, mat, z in (('wheel-a', -0.66, 0.735, 0.440, 44, 6, 'bronze', d - 0.13), ('wheel-b', 0.005, 0.735, 0.220, 22, 5, 'gilt', d - 0.13), ('wheel-c', 0.42, 0.93, 0.240, 24, 5, 'bronze', d - 0.13), ('wheel-d', 0.82, 0.66, 0.240, 24, 6, 'copper', d - 0.13)):
        M = E @ shift(x, y, z)
        room.pivot(name, M[:3, 3])
        room.add(mat, gear(r, teeth, 0.045, spokes), M, to=name)
        room.add('ironworn', geo(turn(cylinder(0.018, 0.10, (0, 0, 0), 12, 0.004), 'x', 90)), M @ shift(0, 0, 0.05))
        room.add('bronze', join(block(-0.022, 0.022, -r * 0.55, 0.03, 0.048, 0.060, bevel=0.004), ball(0.030, (0, 0, 0.056), 1, (1, 1, 0.5)), *[ball(0.010, (0, -r * 0.48, 0.062), 1)]), M)
    for x, y, r in ((-0.98, 0.42, 0.085), (-0.30, 0.40, 0.070), (0.40, 0.45, 0.075), (1.08, 0.98, 0.080), (1.06, 0.42, 0.090)):      # small ones behind, which stand
        room.add('bronze', gear(r, 14, 0.028, 4), E @ shift(x, y, d - 0.22), tone=0.2)
    # Over it the board of wires, between two columns: the years of a loan.
    lo, hi = BEADS
    zb = 1.30
    room.add('porphyry', block(-HALF - 0.08, HALF + 0.08, lo - 0.05, hi + 0.05, zb - 0.10, zb - 0.06, bevel=0), E, dice=0.2, only=[tuple(E[:3, 2])], tone=0.4)      # red stone, ruled in gilt every six beads and every five years
    room.add('gilt', [block(-HALF - 0.06, HALF + 0.06, y - 0.0028, y + 0.0028, zb - 0.061, zb - 0.0575, bevel=0) for y in (lo + 0.0405 * 6 * k - 0.004 for k in range(1, 6))], E, only=[tuple(E[:3, 2])], dice=0.5)
    room.add('gilt', [block(x - 0.0035, x + 0.0035, lo - 0.02, hi + 0.03, zb - 0.061, zb - 0.0565, bevel=0) for x in (-HALF + 2 * HALF * k / 6 for k in range(7))], E, only=[tuple(E[:3, 2])], dice=0.5)
    for x in (-0.80, 0.0, 0.80):                                    # three lamps behind its cornice light it, and three under the counter the wheels
        GLOWS.append(((E @ np.array([x, hi + 0.015, zb + 0.13, 1.0]))[:3], 1.0))
        GLOWS.append(((E @ np.array([x, y1 - 0.07, d - 0.035, 1.0]))[:3], 1.5))
    room.add('walnut', [block(-1.40, 1.40, 1.28, lo - 0.04, 0.55, zb + 0.18, bevel=0.012), block(-1.40, 1.40, hi + 0.05, hi + 0.17, 0.55, zb + 0.16, bevel=0.012)], E, grain='x', dice=0.4)
    room.add('walnut', block(-1.34, 1.34, 1.28, hi + 0.1, 0.55, zb - 0.09, bevel=0), E, dice=0.5, only=[tuple(E[:3, 0]), tuple(-E[:3, 0])])
    room.add('gilt', [block(-1.41, 1.41, hi + 0.075, hi + 0.092, zb + 0.10, zb + 0.172, bevel=0.003), block(-HALF - 0.09, HALF + 0.09, lo - 0.045, lo - 0.030, zb - 0.06, zb + 0.10, bevel=0.003)], E)
    for k in range(YEARS):
        x = -HALF + 2 * HALF * (k + 0.5) / YEARS
        room.add('bronze', geo(tube([(x, lo - 0.04, zb), (x, hi + 0.06, zb)], 0.0032, 5, caps=False)), E)
    for s in (-1, 1):
        C = E @ shift(s * (HALF + 0.17), lo - 0.04, zb + 0.04)
        h = hi - lo + 0.09
        room.add('verde', lathe([(0.052, 0.07), (0.055, 0.3), (0.053, 0.7), (0.046, h - 0.13)], 18), C, dice=0.4)
        room.add('gilt', join(lathe([(0.075, 0), (0.078, 0.02), (0.066, 0.035), (0.070, 0.055), (0.052, 0.072)], 18), lathe([(0.046, h - 0.13), (0.056, h - 0.120), (0.047, h - 0.108), (0.052, h - 0.06), (0.080, h - 0.020), (0.080, h)], 18)), C)
    # The number wheels' window, a plate of bronze under the board; the wheels are the site's.
    y, z = 1.385, zb + 0.215
    room.add('gilt', [block(-0.56, 0.56, y - 0.105, y - 0.066, z - 0.03, z + 0.012, bevel=0.006), block(-0.56, 0.56, y + 0.066, y + 0.105, z - 0.03, z + 0.012, bevel=0.006), block(-0.56, -0.50, y - 0.066, y + 0.066, z - 0.03, z + 0.012, bevel=0.006), block(0.50, 0.56, y - 0.066, y + 0.066, z - 0.03, z + 0.012, bevel=0.006)], E)
    room.add('soot', block(-0.50, 0.50, y - 0.07, y + 0.07, z - 0.034, z - 0.030, bevel=0), E)
    room.spot('digits', (E @ np.array([0, y, z - 0.018, 1.0]))[:3])
    # The runner that goes along the top, year by year, and drops each wire's beads.
    room.add('bronze', geo(tube([(-HALF - 0.14, hi + 0.035, zb + 0.105), (HALF + 0.14, hi + 0.035, zb + 0.105)], 0.010, 9)), E)
    M = E @ shift(-HALF - 0.05, hi + 0.035, zb + 0.105)
    room.pivot('runner', M[:3, 3])
    room.add('gilt', join(block(-0.034, 0.034, -0.026, 0.026, -0.020, 0.024, bevel=0.006), tube([(0, -0.02, 0.012), (0, -0.09, 0.010), (0, -0.115, -0.04)], [0.007, 0.006, 0.004], 7), ball(0.014, (0, 0.040, 0.0), 1)), M, to='runner')
    # Its crest, up into the well's light: a pediment, and a dial of twelve in it that turns with the years.
    y = hi + 0.17
    room.add('walnut', prism([(-1.40, y), (1.40, y), (1.40, y + 0.06), (0.62, y + 0.22), (0.50, y + 0.62), (-0.50, y + 0.62), (-0.62, y + 0.22), (-1.40, y + 0.06)], 0.72, zb + 0.08, 'z', 0.012), E, grain='x', dice=0.35)
    zf_ = zb + 0.08
    for s in (-1, 1):                                               # inlaid: a red panel in gilt either side of the dial, a gilt line along its slopes
        inner = [(s * 0.72, y + 0.075), (s * 1.22, y + 0.075), (s * 1.22, y + 0.088), (s * 0.72, y + 0.180)]
        room.add('porphyry', prism(inner if s > 0 else inner[::-1], zf_ - 0.004, zf_ + 0.004, 'z'), E, only=[tuple(E[:3, 2])], tone=0.4)
        room.add('gilt', tube([(*p, zf_ + 0.004) for p in inner + inner[:1]], 0.0065, 6), E)
        room.add('gilt', tube([(s * u, y + v, zf_ + 0.006) for u, v in ((1.385, 0.045), (0.605, 0.205), (0.488, 0.600))], 0.010, 7), E)
    M = E @ shift(0, y + 0.42, zb + 0.13)
    room.pivot('dial', M[:3, 3])
    room.add('gilt', gear(0.40, 48, 0.035, 12, 0.22), M, to='dial')
    room.add('verde', geo(turn(lathe([(0, 0.018), (0.062, 0.018), (0.070, 0.030), (0.040, 0.046), (0, 0.050)], 20), 'x', 90)), M, to='dial')
    room.add('bronze', geo(loft([[((0.445 + o) * math.cos(a), (0.445 + o) * math.sin(a), z) for o, z in ((0, -0.03), (0.0, 0.022), (0.012, 0.030), (0.036, 0.014), (0.036, -0.03))] for a in (TAU * k / 48 for k in range(48))], loop=True)), M)
    room.add('gilt', prism([(-0.020, 0.47), (0.020, 0.47), (0.0, 0.395)], 0.028, 0.040, 'z', 0.002), M)
    for s in (-1, 1):                                               # an urn on each shoulder
        room.add('gilt', lathe([(0, 0), (0.045, 0), (0.047, 0.012), (0.020, 0.028), (0.016, 0.045), (0.055, 0.10), (0.064, 0.14), (0.040, 0.18), (0.022, 0.20), (0.030, 0.215), (0.012, 0.24), (0.006, 0.27), (0, 0.275)], 14), E @ shift(s * 1.20, y + 0.055, zb - 0.10))
    # The lever, on a bronze plate over the right-hand post, its quadrant behind it with a stop at either end.
    px_, py_ = 1.29, 0.46
    room.add('bronze', plate_([(-0.13, -0.17), (0.13, -0.17), (0.13, 0.30), (0.17, 0.36), (0.17, 0.52), (0.10, 0.60), (-0.10, 0.60), (-0.17, 0.52), (-0.17, 0.36), (-0.13, 0.30)], 0.002, 0.020), E @ shift(px_, py_, d), tone=0.5)
    room.add('gilt', [ball(0.013, (x, y, 0.021), 1, (1, 1, 0.6)) for x, y in ((-0.105, -0.145), (0.105, -0.145), (-0.105, 0.28), (0.105, 0.28), (0, 0.575))], E @ shift(px_, py_, d))
    M = E @ shift(px_, py_, d + 0.075)
    room.pivot('lever', M[:3, 3])
    room.add('gilt', geo(loft([[((0.42 + o) * math.sin(a), (0.42 + o) * math.cos(a), z) for o, z in ((-0.024, 0.018), (-0.024, 0.034), (0.024, 0.034), (0.024, 0.018))] for a in np.linspace(-0.40, 0.40, 13)])), E @ shift(px_, py_, d))
    room.add('bronze', lathe([(0, 0), (0.062, 0), (0.064, 0.010), (0.044, 0.022), (0.040, 0.050), (0, 0.050)], 24), E @ shift(px_, py_, d + 0.018) @ rot('x', 90))
    room.add('bronze', tube([(0, -0.10, 0), (0, 0.0, 0), (0, 0.40, 0.004), (0, 0.74, 0.030)], [0.022, 0.032, 0.026, 0.021], 14), M, to='lever', tone=0.2)
    room.add('gilt', [geo(turn(lathe([(0, 0.044), (0.040, 0.042), (0.058, 0.026), (0.060, -0.018), (0, -0.018)], 26), 'x', 90)), ball(0.046, (0, 0.985, 0.046), 2), ball(0.034, (0, -0.115, 0), 2)], M, to='lever')
    room.add('walnut', geo(lathe([(0, 0.735), (0.030, 0.735), (0.026, 0.755), (0.036, 0.80), (0.040, 0.85), (0.034, 0.905), (0.026, 0.935), (0.030, 0.948), (0, 0.948)], 22)).xf(rot('x', 4.0)), M @ shift(0, 0, -0.020), to='lever', tone=0.9)
    # A pipe from the mouth on the south wall runs to it along the floor's edge.
    line = [(1.36, 0.46, 0.75), (1.75, 0.46, 0.75), (2.0, 0.40, 0.75), (2.04, 0.24, 0.80), (2.72, 0.20, 0.86), (3.30, 0.20, 0.86)]
    room.add('copper', tube(line, 0.030, 10), E, tone=0.3)
    for x in (1.75, 2.72):
        room.add('bronze', geo(turn(lathe([(0.030, -0.03), (0.042, -0.026), (0.042, 0.026), (0.030, 0.03)], 14), 'z', 90)), E @ shift(x, 0.46 if x < 2 else 0.20, 0.75 if x < 2 else 0.86))
    room.spot('plate', (E @ np.array([0, 1.385, zb + 0.182, 1.0]))[:3])
    for s in (-1, 1):                                               # plates either side of the window, which say what is being paid
        a, b = sorted((s * 0.64, s * 1.30))
        room.add('marble', block(a, b, 1.385 - 0.075, 1.385 + 0.075, zb + 0.178, zb + 0.190, bevel=0.004), E, tone=0.8)
        room.add('bronze', [ball(0.007, (x, yy, zb + 0.190), 0) for x in (a + 0.02, b - 0.02) for yy in (1.33, 1.44)], E)
    room.spot('board', (E @ np.array([0, 0, zb, 1.0]))[:3])


# -- the scales

def table(M, w, d, h, drawers=0):
    """A heavy table: a top of boards, turned legs, a stretcher; its back at z = 0."""
    q = rng(('table', w))
    n = max(2, round(d / 0.2))
    for k in range(n):
        room.add('deal', block(-w / 2, w / 2, h - 0.055, h + 0.003 * (q.random() - 0.5), d * k / n, d * (k + 1) / n - 0.003, bevel=0.006), M, grain='x', dice=0.4)
    room.add('deal', [block(-w / 2 + 0.05, w / 2 - 0.05, h - 0.16, h - 0.055, d - 0.075, d - 0.045, bevel=0.005), block(-w / 2 + 0.05, w / 2 - 0.05, h - 0.16, h - 0.055, 0.04, 0.07, bevel=0)], M, grain='x', dice=0.5)
    for x in (-w / 2 + 0.09, w / 2 - 0.09):
        for z in (0.09, d - 0.09):
            room.add('deal', lathe([(0.030, 0), (0.042, 0.03), (0.034, 0.075), (0.046, 0.12), (0.040, 0.20), (0.030, 0.36), (0.044, 0.50), (0.032, 0.53), (0.046, 0.56), (0.046, h - 0.055)], 14), M @ shift(x, 0, z), dice=0.4)
        room.add('deal', block(x - 0.022, x + 0.022, 0.135, 0.185, 0.09, d - 0.09, bevel=0), M, grain='z')
    room.add('deal', block(-w / 2 + 0.09, w / 2 - 0.09, 0.14, 0.18, d / 2 - 0.022, d / 2 + 0.022, bevel=0), M, grain='x', dice=0.6)


def scales():
    T = at(30.2, 0, Z0, 0)
    h = 0.80
    table(T, 2.06, 0.80, h)
    M = T @ shift(0, h, 0.40)
    room.add('marble', block(-0.30, 0.30, 0, 0.045, -0.17, 0.17, bevel=0.010), M)
    room.add('bronze', lathe([(0.110, 0.045), (0.114, 0.060), (0.075, 0.080), (0.030, 0.105), (0.020, 0.14), (0.034, 0.17), (0.021, 0.20), (0.017, 0.55), (0.019, 0.86), (0.032, 0.885), (0.018, 0.91), (0.015, 1.04), (0.028, 1.06), (0.010, 1.10), (0, 1.105)], 22), M)
    room.add('gilt', join(ball(0.030, (0, 1.125, 0), 2), *[tube([(0, 1.11, 0), (s * 0.05, 1.17, 0), (s * 0.10, 1.155, 0)], [0.010, 0.010, 0.003], 6) for s in (-1, 1)]), M)
    B = M @ shift(0, 1.04, 0)
    room.pivot('beam', B[:3, 3])
    bar = loft([[(x, y + yy * hy, zz * hz) for zz, yy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, hz, hy, y in ((-0.60, 0.006, 0.008, 0.014), (-0.50, 0.007, 0.011, 0.0), (-0.16, 0.009, 0.020, 0.012), (0, 0.012, 0.030, 0.022), (0.16, 0.009, 0.020, 0.012), (0.50, 0.007, 0.011, 0.0), (0.60, 0.006, 0.008, 0.014))])
    room.add('bronze', geo(bar), B, to='beam')
    room.add('gilt', prism([(-0.006, 0.04), (0.006, 0.04), (0, 0.26)], 0.010, 0.015, 'z'), B, to='beam')
    room.add('gilt', geo(tube([(0.25 * math.sin(a), 0.03 + 0.25 * math.cos(a), -0.02) for a in np.linspace(-0.55, 0.55, 11)], 0.005, 6)), B)
    q = rng('coins')
    coin = geo(lathe([(0.038, 0), (0.041, 0.004), (0.038, 0.010), (0, 0.010)], 12))
    for name, s in (('pan-a', -1), ('pan-b', 1)):
        top = B @ shift(s * 0.585, 0.010, 0)
        room.pivot(name, top[:3, 3])
        for k in range(3):
            a = TAU * k / 3 + 0.5
            room.add('bronze', tube([(0, 0, 0), (0.175 * math.cos(a), -0.60, 0.175 * math.sin(a))], 0.0028, 4), top, to=name)
        room.add('gilt' if s < 0 else 'copper', geo(bowl(0.185, 0.045, 26)).xf(shift(0, -0.64, 0)), top, to=name)
        if s < 0:                                                   # one lender's price, paid on the day: a fixed weight of coin
            for k in range(26):
                a, d = 2.4 * k, 0.095 * math.sqrt((k % 9) / 9)
                room.add('gilt', coin, top @ shift(d * math.cos(a), -0.626 + 0.0145 * (k // 9), d * math.sin(a)) @ rot('x', 5 * (q.random() - 0.5)), to=name)
    # The other's: what is saved, a coin of glass a year; the site heaps it.
    top = B @ shift(0.585, 0.010, 0)
    room.spot('saved', (top @ np.array([0, -0.625, 0, 1.0]))[:3])
    # The rail of years along the table's front edge, and the slide on it.
    R_ = T @ shift(0, h, 0.70)
    room.add('bronze', [block(-0.80, 0.80, 0, 0.016, -0.028, 0.028, bevel=0.004), geo(tube([(-0.78, 0.034, 0), (0.78, 0.034, 0)], 0.007, 8))], R_)
    for k in range(11):
        x = -0.75 + 0.15 * k
        room.add('gilt', block(x - 0.0025, x + 0.0025, 0.0155, 0.0175, 0.006, 0.027 if k % 5 else 0.027, bevel=0), R_)
        if k % 5 == 0:
            room.add('gilt', ball(0.008, (x, 0.018, 0.018), 1), R_)
    S_ = R_ @ shift(-0.75, 0.034, 0)
    room.pivot('slide', S_[:3, 3])
    room.add('gilt', join(block(-0.022, 0.022, -0.016, 0.018, -0.020, 0.020, bevel=0.005), lathe([(0, 0.018), (0.010, 0.018), (0.008, 0.030), (0.017, 0.045), (0.012, 0.062), (0, 0.066)], 14)), S_, to='slide')
    # Weights in their block, tablets, a lamp.
    room.add('oakdark', block(-0.90, -0.62, 0, 0.035, -0.12, 0.02, bevel=0.005), T @ shift(0, h, 0.40), grain='x')
    for k, (r, hh) in enumerate(((0.034, 0.062), (0.028, 0.050), (0.023, 0.040), (0.018, 0.032))):
        room.add('bronze', lathe([(0, 0), (r * 0.92, 0), (r, 0.004), (r, hh * 0.72), (r * 0.5, hh * 0.80), (r * 0.30, hh * 0.90), (r * 0.42, hh), (0, hh * 1.06)], 16), T @ shift(-0.86 + 0.068 * k, h + 0.036, 0.35))
    for k in range(3):
        room.add(('oak', 'leather', 'oak')[k], block(-0.11, 0.11, 0.022 * k, 0.022 * k + 0.020, -0.08, 0.08, bevel=0.003), T @ shift(0.80, h, 0.22) @ rot('y', 8 - 9 * k), grain='x')
    oil(T @ shift(0.74, h + 0.07, 0.24) @ rot('y', -60), watts=1.0)


# -- the desk, and the mouth that takes no bare number

def desk():
    T = at(30.0, 0, Z1, 180)
    h = 0.80
    table(T, 1.96, 0.86, h)
    # The mouth: a disc of marble in the wall, an old god's face by day, after hours the folk's; its mouth is a slot into the pipe.
    M = T @ shift(0, 1.52, 0.0)
    r = 0.44
    room.add('statuary', geo(turn(lathe([(r - 0.096, 0.0), (r - 0.096, 0.034), (r - 0.085, 0.045), (r - 0.07, 0.07), (r - 0.02, 0.085), (r, 0.06), (r, 0.0)], 46), 'x', 90)), M, tone=0.5)
    room.add('gilt', loft([[((r + o) * math.cos(a), (r + o) * math.sin(a), z) for o, z in ((0.0, 0.0), (0.0, 0.05), (0.022, 0.045), (0.034, 0.0))] for a in (TAU * k / 46 for k in range(46))], loop=True), M)
    size = 2.30
    room.add('statuary', faces.river() if DAY else faces.maned('bear'), M @ shift(0, 0, 0.050) @ np.diag([size, size, size * 0.92, 1.0]), tone=0.5)
    # The slot under the chin, a bronze lip round it, and a tray for what comes back.
    room.add('bronze', [block(-0.24, 0.24, 1.01, 1.032, 0.0, 0.13, bevel=0.005), block(-0.24, 0.24, 1.062, 1.085, 0.0, 0.13, bevel=0.005), block(-0.24, -0.21, 1.032, 1.062, 0.0, 0.13, bevel=0.004), block(0.21, 0.24, 1.032, 1.062, 0.0, 0.13, bevel=0.004)], T)
    room.add('soot', block(-0.21, 0.21, 1.032, 1.062, 0.0, 0.02, bevel=0), T)
    room.spot('slot', (T @ np.array([0, 1.047, 0.13, 1.0]))[:3])
    room.add('copper', [block(-0.27, 0.27, h, h + 0.012, 0.16, 0.56, bevel=0.003), block(-0.27, -0.255, h, h + 0.035, 0.16, 0.56, bevel=0.003), block(0.255, 0.27, h, h + 0.035, 0.16, 0.56, bevel=0.003), block(-0.27, 0.27, h, h + 0.022, 0.545, 0.56, bevel=0.003)], T)
    room.spot('tray', (T @ np.array([0, h + 0.020, 0.355, 1.0]))[:3])
    room.add('bronze', [tube([(s * 0.17, h + 0.01, 0.30), (s * 0.17, h + 0.20, 0.235)], 0.006, 6) for s in (-1, 1)] + [tube([(-0.20, h + 0.17, 0.247), (0.20, h + 0.17, 0.247)], 0.006, 6), block(-0.24, 0.24, h + 0.012, h + 0.030, 0.335, 0.352, bevel=0.003)], T)
    for s in (-1, 1):                                               # tall lamps either side of the face
        oil(T @ shift(s * 0.78, h + 0.20, 0.26) @ rot('y', 90 + 40 * s), watts=1.25)
        room.add('bronze', lathe([(0.055, 0), (0.058, 0.010), (0.022, 0.028), (0.011, 0.05), (0.012, 0.16), (0.045, 0.190), (0.047, 0.20), (0, 0.20)], 16), T @ shift(s * 0.78, h, 0.26))
    # An abacus, pens in a pot, blank slips under a stone.
    A = T @ shift(0.62, h, 0.60) @ rot('y', -14)
    room.add('oakdark', [block(-0.17, 0.17, 0, 0.022, z0, z1, bevel=0.003) for z0, z1 in ((-0.12, -0.105), (0.105, 0.12), (-0.045, -0.035))] + [block(x0, x1, 0, 0.022, -0.12, 0.12, bevel=0.003) for x0, x1 in ((-0.17, -0.155), (0.155, 0.17))], A, grain='x')
    room.add('bronze', block(-0.16, 0.16, 0.002, 0.006, -0.11, 0.11, bevel=0), A, tone=0.2)
    q = rng('abacus')
    for k in range(8):
        for j in range(5):
            z = (0.090 - 0.021 * j - 0.028 * (q.random() < 0.4) * (j > 1)) if j else -0.075
            room.add('gilt' if j else 'rubro', ball(0.0095, (-0.135 + 0.0385 * k, 0.013, z), 0, (1, 0.8, 1)), A)
    room.add('clay', jug(0.13, 0.045, 0.034, 0.042, 16), T @ shift(-0.58, h, 0.50))
    for k in range(4):
        room.add('straw', tube([(0, 0.05, 0), (0.05 * math.cos(1.7 * k), 0.27, 0.05 * math.sin(1.7 * k))], [0.0025, 0.0045], 5), T @ shift(-0.58, h, 0.50))
    room.add('parch', [block(-0.09, 0.09, 0.0025 * k, 0.0025 * k + 0.0015, -0.055, 0.055, bevel=0) for k in range(4)], T @ shift(-0.62, h, 0.70) @ rot('y', 9), only=None, tone=0.7)
    room.add('porphyry', ball(0.024, (0, 0.020, 0), 1, (1.2, 0.7, 1)), T @ shift(-0.65, h + 0.008, 0.71))
    # The clerk's stool.
    S_ = at(30.0, 0, 60.35)
    room.add('oak', lathe([(0, 0.46), (0.165, 0.46), (0.172, 0.472), (0.168, 0.495), (0.10, 0.492), (0, 0.486)], 22), S_, grain='x')
    room.add('leather', lathe([(0.150, 0.495), (0.146, 0.518), (0.09, 0.530), (0, 0.532)], 20), S_)
    for j in range(3):
        a = TAU * j / 3 + 0.4
        room.add('oak', tube([(0.10 * math.cos(a), 0.47, 0.10 * math.sin(a)), (0.185 * math.cos(a), 0, 0.185 * math.sin(a))], [0.018, 0.014], 8), S_)


# -- against the walls

def ledgers():
    """In the corner past the scales, the years' books: rolls in a rack and tablets in rows, and a ladder that is too short."""
    M = at(33.40, 0, Z0, 0)
    w, d, h = 0.94, 0.42, 2.50
    q = rng('ledgers')
    room.add('walnut', [block(-w, w, 0, h, 0.0, 0.055, bevel=0)], M, dice=0.3, only=[tuple(M[:3, 2])])
    for x in (-0.46, 0.46):                                          # a lamp on an arm before each half
        room.add('bronze', [tube([(x, h + 0.02, d - 0.02), (x, h + 0.13, d + 0.10), (x, h + 0.10, d + 0.24)], 0.008, 7), geo(lathe([(0, -0.012), (0.030, -0.006), (0.046, 0.014), (0.038, 0.024), (0, 0.020)], 16)).xf(shift(x, h + 0.105, d + 0.24))], M)
        LIT.extend((M @ np.array([x, h + 0.125, d + 0.24, 1.0]))[:3])
        FLAMES.append(((M @ np.array([x, h + 0.17, d + 0.26, 1.0]))[:3], 1.7))
    room.add('walnut', [block(x - 0.02, x + 0.02, 0, h, 0, d, bevel=0) for x in (-w + 0.02, 0.0, w - 0.02)], M, dice=0.6)
    shelves = [0.06, 0.52, 0.94, 1.32, 1.70, 2.08, 2.46]
    room.add('walnut', [block(-w, w, y - 0.018, y + 0.018, 0, d + 0.012, bevel=0.004) for y in shelves], M, grain='x', dice=0.6)
    room.add('walnut', geo(run_moulding([(0, 0), (0.02, 0), (0.05, 0.05), (0.07, 0.06), (0.07, 0.09), (0, 0.09)], (33.40 - w, Z0 + d), (33.40 + w, Z0 + d), -1)).xf(shift(0, h - 0.02, 0)))
    for i, y in enumerate(shelves[:-1]):
        for s in (-1, 1):
            x = (-w + 0.05) if s < 0 else 0.03
            end = -0.03 if s < 0 else w - 0.05
            rolls = (i + (s > 0)) % 2 == 0
            while x < end - 0.05:
                if rolls:
                    r = 0.027 + 0.006 * q.random()
                    for a, b in ((0, 0), (0.5, 1)) if q.random() < 0.75 else ((0, 0),):
                        end_ = lathe([(0, -0.006), (r * 0.30, -0.010), (r * 0.62, 0.001), (r, -0.003), (r, -0.12)], 8)
                        room.add('parch', geo(turn(end_, 'x', 90)), M @ shift(x + r + 2 * r * a, y + 0.018 + r + 1.74 * r * b, d - 0.03 - 0.05 * q.random()), tone=0.2 + 0.7 * q.random())
                    x += 2.05 * r
                else:
                    t, hh = 0.030 + 0.030 * q.random(), 0.22 + 0.10 * q.random()
                    lean = 7 * q.random() if q.random() < 0.2 else 0
                    zf = d - 0.045 - 0.030 * q.random()              # a round back with bands across it, and on some a gilt title
                    K = M @ shift(x, y + 0.018, 0) @ rot('z', -lean)
                    skin = ('leather', 'rubro', 'cloth', 'leather')[int(4 * q.random())]
                    back = [(0.0, zf), (t * 0.16, zf + 0.007), (t * 0.5, zf + 0.011), (t * 0.84, zf + 0.007), (t, zf)]
                    room.add(skin, prism([(0.0, 0.06), *back, (t, 0.06)], 0, hh, 'y'), K, grain='y', only=[tuple(M[:3, 2]), tuple(M[:3, 1]), tuple(M[:3, 0]), tuple(-M[:3, 0])])
                    title = q.random()
                    for v in (0.045, hh - 0.05) if title < 0.45 else ():
                        room.add('gilt', strip([(u, v, z + 0.0012) for u, z in back], [(u, v + 0.007, z + 0.0012) for u, z in back], lambda m: (0, 0, 1)), K)
                    if title < 0.28:
                        room.add('gilt', strip([(u, hh * 0.62, z + 0.0012) for u, z in back[1:-1]], [(u, hh * 0.62 + 0.032, z + 0.0012) for u, z in back[1:-1]], lambda m: (0, 0, 1)), K)
                    x += t + 0.004 + (0.02 if lean else 0)
                if q.random() < 0.05:
                    x += 0.10


def chest():
    """The strongbox: oak in iron, its lid down; a sack on it, and coin that somebody has counted into tens."""
    M = at(33.62, 0, Z1, 180)
    w, d, h = 0.62, 0.72, 0.50
    room.add('oak', block(-w, w, 0.07, h, 0.06, d, bevel=0.008), M, grain='x', dice=0.4)
    lid = [(0.03, h + 0.004), (d + 0.03, h + 0.004), (d + 0.03, h + 0.06), *[(0.03 + (d) * (0.5 + 0.5 * math.cos(a)), h + 0.06 + 0.13 * math.sin(a)) for a in np.linspace(0.25, math.pi - 0.25, 7)], (0.03, h + 0.06)]
    room.add('oak', prism(lid, -w - 0.015, w + 0.015, 'x', 0.006), M, grain='x', dice=0.4)
    for x in (-0.48, -0.16, 0.16, 0.48):
        room.add('ironworn', [block(x - 0.028, x + 0.028, 0.07, h, d - 0.002, d + 0.008, bevel=0.002)] + [prism([(z, y) for z, y in lid[1:-1]] + [(z * 0.985 + 0.004, y + 0.010) for z, y in lid[1:-1]][::-1], x - 0.028, x + 0.028, 'x')], M)
        room.add('iron', [ball(0.012, (x, y, d + 0.009), 0) for y in (0.12, 0.27, 0.42)], M)
    room.add('ironworn', [block(-0.075, 0.075, h - 0.17, h + 0.045, d + 0.004, d + 0.030, bevel=0.006), block(-w - 0.01, w + 0.01, 0.055, 0.10, 0.05, d + 0.012, bevel=0.005)], M)
    room.add('soot', block(-0.008, 0.008, h - 0.12, h - 0.075, d + 0.029, d + 0.0315, bevel=0), M)
    room.add('oakdark', [ball(0.045, (sx * (w - 0.08), 0.035, z), 1, (1, 0.8, 1)) for sx in (-1, 1) for z in (0.14, d - 0.08)], M)
    if not DAY:                                                     # after hours somebody sleeps on it
        hide, horns, eyes = coiled(2750)
        L = M @ shift(-0.02, h + 0.155, 0.37) @ np.diag([1.75, 1.75, 1.45, 1.0])
        room.add('scale', hide, L)
        room.add('horn', horns, L)
        room.add('eye', eyes, L)
        return
    room.add('cloth', lathe([(0, 0), (0.10, 0.0), (0.135, 0.05), (0.125, 0.12), (0.060, 0.19), (0.035, 0.205), (0.060, 0.245), (0.050, 0.25), (0, 0.215)], 16), M @ shift(-0.34, h + 0.165, 0.36))
    room.add('rope', geo(ring(0.040, 0.007, 14, 5)).xf(shift(0, 0.205, 0)), M @ shift(-0.34, h + 0.165, 0.36))
    coin = geo(lathe([(0, 0), (0.017, 0), (0.017, 0.040), (0, 0.040)], 10))
    for k in range(7):
        room.add('gilt' if k % 3 else 'copper', coin, M @ shift(-0.02 + 0.048 * (k % 4), h + 0.176, 0.32 + 0.055 * (k // 4)) @ np.diag([1, 0.5 + 0.35 * ((k * 5) % 4) / 2, 1, 1]))


def walls():
    """What hangs on them: tallies of knotted cord, a slate, a rule, a cloak and a satchel by the door; a money god in his niche."""
    q = rng('walls')
    # Tallies along a rail over the scales: a cord a month, a knot a payment.
    y, z = 2.62, Z0 + 0.045
    room.add('oak', block(29.15, 31.25, y, y + 0.07, Z0, Z0 + 0.035, bevel=0.007), grain='x', dice=0.6)
    for k in range(18):
        x = 29.27 + 0.112 * k + 0.02 * (q.random() - 0.5)
        long = 0.34 + 0.34 * q.random()
        room.add(('rubro', 'rope', 'cloth', 'rope')[int(4 * q.random())], tube([(x, y + 0.02, z), (x + 0.012 * (q.random() - 0.5), y - long * 0.5, z + 0.008), (x + 0.03 * (q.random() - 0.5), y - long, z + 0.004)], 0.0048, 5))
        for j in range(int(2 + 4 * q.random())):
            room.add('rope', ball(0.0105, (x + 0.004 * (q.random() - 0.5), y - 0.08 - (long - 0.10) * (j + q.random() * 0.6) / 5, z + 0.006), 0))
    # East wall, beside the engine: a slate in a frame, which the site writes on.
    M = at(X1, 1.92, SLATE, -90)
    room.add('soot', block(-0.44, 0.44, -0.32, 0.32, 0.012, 0.018, bevel=0), M, dice=0.3)
    for a, b, c, d_ in ((-0.49, 0.49, 0.32, 0.37), (-0.49, 0.49, -0.37, -0.32), (-0.49, -0.44, -0.32, 0.32), (0.44, 0.49, -0.32, 0.32)):
        room.add('oak', block(a, b, c, d_, 0.0, 0.035, bevel=0.007), M, grain='x' if b - a > 0.5 else 'y')
    room.spot('slate', (M @ np.array([0, 0, 0.021, 1.0]))[:3])
    room.add('limewash', block(-0.05, 0.05, 0, 0.018, 0, 0.018, bevel=0.004), M @ shift(0.25, -0.318, 0.018))
    # A niche with the god of trade, a lamp before him.
    N = at(X1, 1.45, 60.75, -90)
    room.add('stone', [block(-0.27, 0.27, -0.07, 0.0, 0, 0.24, bevel=0.012), block(-0.27, 0.27, 0.56, 0.62, 0, 0.24, bevel=0.010), prism([(-0.29, 0.62), (0.29, 0.62), (0, 0.80)], 0, 0.22, 'z', 0.010)], N)
    room.add('rubro', block(-0.24, 0.24, 0, 0.56, 0.0, 0.010, bevel=0), N)
    room.add('marble', [geo(lathe([(0.034, 0), (0.034, 0.015), (0.023, 0.028), (0.020, 0.50), (0.032, 0.53), (0.032, 0.56)], 12)).xf(shift(s * 0.215, 0, 0.18)) for s in (-1, 1)], N)
    g = head(dict(hair='black', cut='curls', years=24), 900, 3) if DAY else head('raccoon', 900, 3)
    room.add('bronze', g, N @ shift(0, 0.22, 0.12) @ np.diag([1.0, 1.0, 1.0, 1.0]), tone=0.6)
    room.add('bronze', lathe([(0.075, 0), (0.080, 0.02), (0.050, 0.04), (0.045, 0.10), (0.085, 0.16), (0.060, 0.19), (0.042, 0.21), (0.040, 0.24)], 18), N @ shift(0, 0, 0.11), tone=0.6)
    oil(N @ shift(0.13, 0, 0.19) @ rot('y', -70), watts=0.35, size=0.7)


SLATE = 55.90                                                  # its middle: the middle of a painted panel
COUPLE = (31.86, 1.500)                                        # the old painting's middle on the north wall, and its foot: the site paints it (counting-house.js COUPLE)
HEAD = (31.92, 1.29, 61.69, 214.0)                             # the portrait: its axis, how high its pillar is, and which way he looks, degrees: past the engine, to whoever comes in (counting-house.js BUST)
# His foot was turned: turned again here to the circles that fit the scan best, about a middle that is a little off the axis of the head. Radius, height
FOOT, MIDDLE, SEAT = [(0.1070, 0.0), (0.1100, 0.004), (0.1100, 0.015), (0.1072, 0.0205), (0.0850, 0.0250), (0.0755, 0.034), (0.0675, 0.052), (0.0637, 0.082), (0.0650, 0.104), (0.0690, 0.116), (0.0783, 0.121), (0.0915, 0.127), (0.0943, 0.134), (0.0922, 0.157), (0.0895, 0.1602), (0.0300, 0.1605)], (0.0079, 0.0054), 0.1530


def portrait():
    """Between the desk and the strongbox, on a pillar of red stone: Julius Caesar, a museum's scan of a cast of his portrait (scan.py, ../SOURCES.md)."""
    x, top, z, gaze = HEAD
    M = at(x, 0, z, 180)
    square = lambda rows: loft([[(sx * w, y, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in rows])      # noqa: E731
    room.add('marble', tkit.bev(square([(0.0, 0.168), (0.085, 0.168)]), 0.005), M, grain='x', dice=0.17)
    room.add('marble', square([(0.085, 0.160), (0.098, 0.161), (0.110, 0.154), (0.122, 0.143), (0.136, 0.139)]), M, grain='x')
    room.add('porphyry', square([(0.132, 0.133), (top - 0.112, 0.133)]), M, dice=0.17, tone=0.45)
    room.add('marble', square([(top - 0.116, 0.139), (top - 0.106, 0.141), (top - 0.092, 0.146), (top - 0.078, 0.158), (top - 0.066, 0.165), (top - 0.050, 0.166)]), M, grain='x')
    room.add('marble', tkit.bev(square([(top - 0.050, 0.174), (top, 0.174)]), 0.005), M, grain='x', dice=0.075)
    G = at(x, top, z, gaze)
    room.pivot('bust', (x, top, z))
    skin = cast('julius-caesar')
    T = skin.L.reshape(-1, 3)
    up = np.all(skin.V[T][:, :, 1] > SEAT, axis=1)
    room.add('statuary', type(skin)(skin.V, T[up], skin.N.reshape(-1, 3, 3)[up].reshape(-1, 3), skin.K.reshape(-1, 3)[up].ravel(), skin.ramp, skin.finish), G, to='bust')
    room.add('statuary', lathe(FOOT, 32), G @ shift(MIDDLE[0], 0, MIDDLE[1]), to='bust', tone=0.62)
    room.close = ['bust']
    room.spot('couple', (COUPLE[0], COUPLE[1] - 0.053, Z0 + 0.004))
    room.spot('name', (M @ np.array([0, top - 0.33, 0.1345, 1.0]))[:3])
    # The light he has already, from the well by day and from the wheel of lamps after hours, as if there were more of it: on one side of his face.
    room.area(*((HIGH, (33.35, 3.30, 60.15)) if DAY else (LAMP, (30.75, 2.95, 60.10))), (x, top + 0.38, z), 0.14, 0.14, 1.5 if DAY else 0.8, spread=26)


def measures():
    """On the south wall by the door a shelf of measures and money jars, and under it steelyards and a purse on hooks."""
    y = 2.02
    M = at(28.32, 0, Z1, 180)
    room.add('walnut', block(-0.80, 0.80, y, y + 0.04, 0, 0.26, bevel=0.006), M, grain='x', dice=0.4)
    for x in (-0.62, 0.62):
        room.add('walnut', prism([(0, y), (0.22, y), (0.20, y - 0.05), (0.08, y - 0.10), (0.04, y - 0.24), (0, y - 0.26)], x - 0.022, x + 0.022, 'x', 0.004), M)
    for k, (x, hh, r) in enumerate(((-0.66, 0.27, 0.095), (-0.44, 0.22, 0.080), (-0.22, 0.30, 0.100))):
        room.add('clay', jug(hh, r, 0.036, 0.046, 18), M @ shift(x, y + 0.04, 0.13), tone=0.2 + 0.3 * k)
        room.add('rubro', lathe([(0.048, hh - 0.01), (0.044, hh + 0.012), (0.018, hh + 0.024), (0, hh + 0.024)], 14), M @ shift(x, y + 0.04, 0.13))
    for k in range(5):
        r = 0.066 - 0.010 * k
        room.add('bronze', lathe([(0, 0), (r, 0), (r * 1.04, 0.006), (r, r * 0.5), (r * 1.06, r * 1.5), (r * 0.94, r * 1.5), (r * 0.9, 0.012), (0, 0.010)], 18), M @ shift(0.03 + 0.155 * k - 0.006 * k * k, y + 0.04, 0.13), tone=0.2 + 0.12 * k)
    for x, long in ((-0.36, 0.46), (0.24, 0.36)):                    # a steelyard: a beam by its hook, a pan at the short end, a weight along the long one
        H = M @ shift(x, y - 0.02, 0.13)
        room.add('iron', tube([(0, 0.02, 0), (0, -0.10, 0), (0.012, -0.125, 0), (0, -0.14, 0)], 0.005, 6), H)
        room.add('bronze', tube([(-0.10, -0.15, 0), (long, -0.135, 0)], [0.010, 0.005], 8), H)
        for j in range(3):
            a = TAU * j / 3
            room.add('bronze', tube([(-0.09, -0.155, 0), (-0.09 + 0.085 * math.cos(a), -0.44, 0.085 * math.sin(a))], 0.002, 4), H)
        room.add('copper', bowl(0.092, 0.026, 20), H @ shift(-0.09, -0.462, 0))
        room.add('bronze', tube([(long * 0.62, -0.14, 0), (long * 0.62, -0.20, 0)], 0.003, 5), H)
        room.add('bronze', lathe([(0, -0.31), (0.024, -0.30), (0.038, -0.26), (0.028, -0.215), (0.010, -0.20), (0, -0.20)], 14), H @ shift(long * 0.62, 0, 0))
    room.add('iron', tube([(0.66, y - 0.0, 0.10), (0.66, y - 0.10, 0.10), (0.66, y - 0.12, 0.13)], 0.006, 6), M)
    room.add('leather', lathe([(0, -0.44), (0.060, -0.43), (0.092, -0.36), (0.080, -0.27), (0.036, -0.20), (0.050, -0.165), (0.030, -0.165), (0, -0.19)], 16), M @ shift(0.66, y + 0.02, 0.12))


def hanging():
    """The one lamp: a wheel of eight flames on chains, before the engine's face."""
    x, y, z = 30.10, 3.22, MID
    M = at(x, y, z, 12)
    room.add('bronze', lathe([(0, -0.10), (0.020, -0.095), (0.024, -0.075), (0.060, -0.055), (0.12, -0.010), (0.13, 0.015), (0.11, 0.030), (0.05, 0.045), (0.02, 0.09), (0.012, 0.30), (0, 0.30)], 22), M)
    room.add('bronze', geo(ring(0.40, 0.013, 40, 6)), M)
    for j in range(8):
        S_ = M @ rot('y', 45 * j)
        if j % 2 == 0:
            room.add('bronze', tube([(0.11, 0.0, 0), (0.25, -0.03, 0), (0.39, 0.0, 0)], [0.010, 0.008, 0.010], 6), S_)
        room.add('bronze', geo(lathe([(0.012, -0.014), (0.042, 0.0), (0.050, 0.024), (0.040, 0.032), (0, 0.028)], 14)).xf(shift(0.40, 0.008, 0)), S_)
        LIT.extend((S_ @ np.array([0.40, 0.034, 0, 1.0]))[:3])
        FLAMES.append(((S_ @ np.array([0.40, 0.085, 0, 1.0]))[:3], 1.15))
    for j in range(3):
        S_ = M @ rot('y', 120 * j + 30)
        room.add('bronze', tube([(0.39, 0.0, 0), (0.012, 0.62, 0)], 0.0042, 5), S_)
    room.add('bronze', [tube([(x, y + 0.30, z), (x, CEIL - 0.1, z)], 0.0055, 6), ball(0.022, (x, y + 0.62, z), 1)])


def litter():
    """On the floor: slips the mouth has sent back, a basket for them, a coin or two."""
    q = rng('litter')
    B = at(28.62, 0, 61.35, 20)
    for k in range(9):
        y = 0.036 * k
        r = 0.135 + 0.030 * math.sin(math.pi * min(1, (y + 0.05) / 0.36))
        room.add('straw', geo(ring(r, 0.019, 16, 5)).xf(shift(0, y + 0.018, 0) @ rot('y', 9 * k)), B, tone=0.3 + 0.5 * (k % 2))
    for k in range(6):
        bm = ball(0.050, (0, 0, 0), 2)
        for v in bm.verts:                                          # paper crushed in a fist: ridges and hollows
            n = v.co.normalized()
            v.co *= 0.86 + 0.30 * abs(math.sin(5.1 * n.x + 2.0 * k) * math.cos(4.3 * n.y - k) + 0.6 * math.sin(6.7 * n.z + 3.0 * n.x))
        room.add('parch', bm, B @ shift(0.075 * math.cos(1.1 * k), 0.30 + 0.03 * (k % 2), 0.075 * math.sin(1.1 * k)), tone=0.5 + 0.4 * q.random())
    for k, (x, z) in enumerate(((29.15, 60.55), (30.85, 60.25), (29.5, 59.9), (28.95, 61.1))):
        room.add('parch', strip([(-0.09, 0.012, -0.05), (0.0, 0.003, -0.055), (0.09, 0.018, -0.05)], [(-0.09, 0.004, 0.05), (0.0, 0.006, 0.055), (0.09, 0.004, 0.05)], lambda m: (0, 1, 0)), at(x, 0.0, z, 360 * q.random()), tone=0.8)
    coin = geo(lathe([(0, 0), (0.017, 0), (0.017, 0.003), (0, 0.004)], 10))
    for x, z in ((31.3, 56.35), (32.7, 60.75), (31.5, 56.5)):
        room.add('gilt', coin, at(x, 0.0, z))


def lights():
    k = 9.0 if DAY else 26.0
    for p, w in FLAMES:
        room.point(LAMP, p, k * w, 0.018)
    for p, w in GLOWS:
        room.point(LAMP, p, (4.2 if DAY else 6.0) * w, 0.03)
    a, b, c, d, top = WELL
    if DAY:
        room.sun(HIGH, SUN, 7.5, 0.7)
        room.area(HIGH, ((a + b) / 2, top - 0.05, (c + d) / 2), ((a + b) / 2, 0, (c + d) / 2), b - a - 0.1, d - c - 0.1, 190)
        room.area(HIGH, ((a + b) / 2 - 0.5, top - 0.2, MID), (33.0, 1.6, MID), 1.2, 1.8, 150)      # what comes down it lies on the engine
        room.area(SKY, (26.35, 1.9, MID), (30, 0.9, MID), 3.2, 3.7, 170)
    else:
        room.sun(HIGH, MOON, 2.6, 0.9)
        room.area(HIGH, ((a + b) / 2, top - 0.05, (c + d) / 2), ((a + b) / 2, 0, (c + d) / 2), b - a - 0.1, d - c - 0.1, 46)
        room.area(SKY, (26.35, 1.9, MID), (30, 0.9, MID), 3.2, 3.7, 74)
    # Nothing comes in but by the well and the door.
    room.shade([block(X0 - 0.1, a - 0.0, CEIL + 0.04, top + 0.3, Z0 - 0.4, Z1 + 0.4, bevel=0)][0])
    room.shade(block(a - 0.05, X1 + 0.5, CEIL + 0.04, top + 0.3, Z0 - 0.4, c - 0.02, bevel=0))
    room.shade(block(a - 0.05, X1 + 0.5, CEIL + 0.04, top + 0.3, d + 0.02, Z1 + 0.4, bevel=0))
    room.shade(block(X1 + 0.11, X1 + 0.3, 0, top + 0.3, Z0 - 0.4, Z1 + 0.4, bevel=0))
    room.shade(block(X0 - 0.7, X1 + 0.3, -0.1, top, Z0 - 0.4, Z0 - 0.11, bevel=0))
    room.shade(block(X0 - 0.7, X1 + 0.3, -0.1, top, Z1 + 0.11, Z1 + 0.4, bevel=0))


fabric()
engine()
scales()
desk()
ledgers()
chest()
walls()
portrait()
measures()
hanging()
litter()
lights()
room.spot('flames', LIT)
room.outside = [(x, y, z) for x in (24.6, 20.0) for z in (57.4, 58.4, 59.4) for y in (1.6,)]
room.write(FOLDER)
