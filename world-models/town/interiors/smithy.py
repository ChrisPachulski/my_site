# The smithy's inside (rooms.py 'smithy'): a workshop open to its roof. By Office hours a Roman bronze-founder's and smith's shop, its sun let in by a
# louvre in the roof; after hours the same shop kept by a forge drake, lit by its fire and by lamps.
#
#   blender --background --python smithy.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the ground; src/world/village/interiors/plan.js has the same stands as solids.
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import parts                                                  # noqa: E402
import tkit                                                   # noqa: E402
from tkit import block, cylinder, join, lathe, move, place, prism, rot, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['smithy']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID = DOOR['mid']
EAVE, RIDGE = 4.3, 7.2                                         # the roof's inner face at the side walls, and at the middle
SLOPE = (RIDGE - EAVE) / ((Z1 - Z0) / 2)
LOUVRE = (31.9, 33.3, 45.65, 46.95)                            # x and z of the opening in the south slope: the sun through it falls on the anvil
SUN = (0.167, 0.872, 0.460)                                    # toward it, src/world/sky.js sunDir(11)
MOON = (-0.62, 0.64, 0.45)                                     # toward it, src/world/village/index.js MOON
room = Room('smithy', MODE)
FIRE, SUNNY, SKY = 0, 1, 2                                     # the light map's three: by night the second is the lamps


def under(z):
    """The roof's inner face over a spot."""
    return EAVE + (min(z - Z0, Z1 - z)) * SLOPE


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


# -- the fabric

def fabric():
    room.add('flag', block(X0 - 0.02, X1, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    # The front, seen from inside: u runs from the south end to the north one.
    F = at(X0, 0, Z1, 90)
    ops = [{'u': Z1 - MID, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring'], 'arch': True}] + [{'u': Z1 - (a + b) / 2, 'w': b - a, 'y0': y0, 'y1': y1} for a, b, y0, y1 in PLAN['windows'][:1]]
    room.add('plaster', parts.wall(Z1 - Z0, 0.0, EAVE, 0.06, ops), F, mapped=True, only=[(1, 0, 0)])
    a, b, y0, y1 = PLAN['windows'][1]
    for outline in ([(Z0, EAVE), (a, EAVE), (a, under(a))], [(b, EAVE), (Z1, EAVE), (b, under(b))], [(a, EAVE), (b, EAVE), (b, y0), (a, y0)], [(a, y1), (b, y1), (b, under(b)), (MID, RIDGE), (a, under(a))]):
        room.add('plaster', prism(outline, X0 - 0.06, X0, 'x'), mapped=True, only=[(1, 0, 0)])
    room.add('plaster', prism([(Z0, 0), (Z1, 0), (Z1, EAVE), (MID, RIDGE), (Z0, EAVE)], X1, X1 + 0.1, 'x'), mapped=True, only=[(-1, 0, 0)])
    room.add('plaster', block(X0, X1, 0, EAVE + 0.1, Z0 - 0.1, Z0, bevel=0), mapped=True, only=[(0, 0, 1)])
    room.add('plaster', block(X0, X1, 0, EAVE + 0.1, Z1, Z1 + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    # The windows' splays, through the wall to where the front's own frame stands.
    for a, b, y0, y1 in PLAN['windows']:
        for q in (block(X0 - 0.45, X0, y0 - 0.05, y0, a, b, bevel=0), block(X0 - 0.45, X0, y1, y1 + 0.05, a, b, bevel=0), block(X0 - 0.45, X0, y0, y1, a - 0.05, a, bevel=0), block(X0 - 0.45, X0, y0, y1, b, b + 0.05, bevel=0)):
            room.add('plaster', q, dice=0.4, only=[(0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])
    roof()


def roof():
    """Boards on rafters on purlins, on three trusses, and the louvre with its kerb."""
    run = math.hypot(1, SLOPE)
    pitch = math.degrees(math.atan(SLOPE))
    half = (Z1 - Z0) / 2
    lx0, lx1, lz0, lz1 = LOUVRE
    r = tkit.rng('boards')
    n = 22
    for s in (-1, 1):                                              # -1 the north slope
        M = lambda x, d: shift(x, EAVE, MID + s * half) @ rot('y', 0 if s < 0 else 180) @ rot('x', -pitch) @ shift(0, 0, d)
        for k in range(n):                                          # boards run along the ridge
            d0, d1 = half * run * k / n, half * run * (k + 1) / n - 0.008
            z = MID + s * (half - (d0 + d1) / 2 / run)
            spans = [(X0, X1)]
            if s > 0 and lz0 - 0.04 < z < lz1 + 0.04:
                spans = [(X0, lx0), (lx1, X1)]
            for a, b in spans:
                w = b - a
                room.add('oakdark', block(-w / 2, w / 2, 0.0, 0.03 + 0.006 * r.random(), 0, d1 - d0, bevel=0), M((a + b) / 2, d0), grain='x', dice=0.8, only=[(0, -1, 0), (0, -0.5, 1), (0, -0.5, -1)])
        for x in np.arange(X0 + 0.42, X1, 0.62):                    # rafters
            pieces = [(0.0, half * run)]
            if s > 0 and lx0 - 0.05 < x < lx1 + 0.05:
                pieces = [(0.0, (Z1 - lz1) * run), ((Z1 - lz0) * run, half * run)]
            for a, b in pieces:
                room.add('oak', block(-0.045, 0.045, -0.13, 0.0, a, b, bevel=0.008), M(x, 0), grain='z', dice=0.9)
        for d in (0.36, 0.70):                                      # purlins
            y = under(MID + s * half * (1 - d))
            room.add('oak', block(X0, X1, y - 0.33, y - 0.15, MID + s * half * (1 - d) - 0.08, MID + s * half * (1 - d) + 0.08, bevel=0.014), grain='x', dice=0.6)
    room.add('oak', block(X0, X1, RIDGE - 0.36, RIDGE - 0.12, MID - 0.07, MID + 0.07, bevel=0.012), grain='x', dice=0.6)
    for x in (29.55, 31.35, 33.75):
        truss(x)
    # The louvre's kerb.
    for a, b, c, d in ((lx0 - 0.07, lx0, lz0, lz1), (lx1, lx1 + 0.07, lz0, lz1)):
        room.add('oak', prism([(c, under(c) - 0.16), (d, under(d) - 0.16), (d, under(d) + 0.5), (c, under(c) + 0.5)], a, b, 'x', bevel=0.006), grain='z', dice=0.5)
    for z in (lz0 - 0.035, lz1 + 0.035):
        room.add('oak', block(lx0 - 0.07, lx1 + 0.07, under(z) - 0.16, under(z) + 0.5, z - 0.035, z + 0.035, bevel=0.006), grain='x', dice=0.5)


def truss(x):
    """A tie beam on stone corbels, two principals, a king post, two struts; iron straps where they meet."""
    y, half = EAVE + 0.02, (Z1 - Z0) / 2
    room.add('oak', block(x - 0.13, x + 0.13, y - 0.28, y, Z0, Z1, bevel=0.022), grain='z', dice=0.45)
    long = math.hypot(half, half * SLOPE)
    for s in (-1, 1):
        a = math.degrees(math.atan2(half * SLOPE, half))
        room.add('oak', block(-0.11, 0.11, -0.36, -0.15, 0.1, long, bevel=0.018), shift(x, EAVE, MID + s * half) @ rot('y', 0 if s < 0 else 180) @ rot('x', -a), grain='z', dice=0.6)
        room.add('oak', block(-0.08, 0.08, -0.08, 0.08, 0, 1.9, bevel=0.014), shift(x, y + 0.12, MID + s * 0.12) @ rot('y', 0 if s > 0 else 180) @ rot('x', -38), grain='z', dice=0.6)
        room.add('stone', prism([(0, 0), (0.42, 0), (0.42, -0.10), (0.30, -0.14), (0.16, -0.36), (0, -0.44)] if s < 0 else [(0, 0), (-0.42, 0), (-0.42, -0.10), (-0.30, -0.14), (-0.16, -0.36), (0, -0.44)], -0.16, 0.16, 'x', bevel=0.012), shift(x, y - 0.28, MID + s * half), dice=0.2)
    room.add('oak', block(x - 0.10, x + 0.10, y - 0.05, RIDGE - 0.3, MID - 0.10, MID + 0.10, bevel=0.018), grain='y', dice=0.6)
    room.add('iron', join(block(x - 0.137, x + 0.137, y - 0.30, y + 0.55, MID - 0.035, MID + 0.035, bevel=0.004), *[tkit.ball(0.018, (x + s * 0.14, yy, MID), 1) for s in (-1, 1) for yy in (y - 0.18, y + 0.2, y + 0.42)]))


# -- the hearth

HX0, HX1, HZ0, HZ1 = 34.3, X1, 42.4, 45.6


def hearth():
    room.add('brick', block(HX0, HX1, 0, 0.82, HZ0, HZ1, bevel=0.01), dice=0.16)
    room.add('stone', block(HX0 - 0.07, HX1, 0.82, 0.93, HZ0 - 0.07, HZ1 + 0.07, bevel=0.018), dice=0.16)
    # The hood on two short columns and two corbels, drawn in to a flue.
    y0 = 2.28
    rings = [(HX0 - 0.05, HZ0 - 0.05, HZ1 + 0.05, y0), (HX0 - 0.05, HZ0 - 0.05, HZ1 + 0.05, y0 + 0.30), (HX0 + 0.45, HZ0 + 0.45, HZ1 - 0.45, y0 + 1.5), (X1 - 0.9, MID - 0.62, MID + 0.62, y0 + 2.75), (X1 - 0.9, MID - 0.62, MID + 0.62, RIDGE + 0.1)]
    for mat, (a, b) in (('oak', (0, 2)), ('brick', (1, 5))):
        some = rings[a:b]
        if mat == 'oak':                                            # the bressumer: a beam round three sides
            for q in (block(HX0 - 0.09, HX0 + 0.15, y0, y0 + 0.30, HZ0 - 0.09, HZ1 + 0.09, bevel=0.02), block(HX0 + 0.15, HX1, y0, y0 + 0.30, HZ0 - 0.09, HZ0 + 0.15, bevel=0.02), block(HX0 + 0.15, HX1, y0, y0 + 0.30, HZ1 - 0.15, HZ1 + 0.09, bevel=0.02)):
                room.add('oak', q, grain='z', dice=0.3)
            continue
        outer = tkit.loft([[(x, y, za), (x, y, zb), (X1 + 0.02, y, zb), (X1 + 0.02, y, za)] for x, za, zb, y in some], caps=False)
        room.add('plaster', outer, dice=0.35, only=[(-1, 0, 0), (0, 0, 1), (0, 0, -1), (-1, 1, 0), (0, 1, 1), (0, 1, -1)])
    room.shade(block(HX0, X1, y0 + 0.3, y0 + 0.34, HZ0, HZ1, bevel=0))


def stand_ins():
    """Rough: what the plan says stands there."""
    room.add('oak', cylinder(0.33, 0.55, (32.0, 0.275, 43.55), 24))
    room.add('iron', block(31.7, 32.3, 0.55, 0.85, 43.45, 43.65))


def lights():
    room.point(FIRE, (HX0 + 0.75, 1.35, MID), 260, 0.22)
    if DAY:
        room.sun(SUNNY, SUN, 6.0, 0.8)
        c = ((LOUVRE[0] + LOUVRE[1]) / 2, under((LOUVRE[2] + LOUVRE[3]) / 2) + 0.45, (LOUVRE[2] + LOUVRE[3]) / 2)
        room.area(SUNNY, c, (c[0], 0, c[2] - 0.6), 1.3, 1.2, 60)
        room.area(SKY, (26.3, 2.0, MID), (30, 0.9, MID), 3.4, 3.9, 240)
    else:
        for p in ((31.3, 3.0, 47.6), (30.4, 2.6, 39.4)):
            room.point(SUNNY, p, 60, 0.06)
        room.sun(SKY, MOON, 1.2, 1.2)
        room.area(SKY, (26.3, 2.0, MID), (30, 0.9, MID), 3.4, 3.9, 80)
    for a, b, y0, y1 in PLAN['windows']:
        room.area(SKY, (X0 - 0.4, (y0 + y1) / 2, (a + b) / 2), (X0 + 3, (y0 + y1) / 2 - 1.0, (a + b) / 2), b - a, y1 - y0, 26 if DAY else 9)
    # Nothing comes in but by the openings.
    room.shade(parts.wall(16, 0.0, 9.0, 0.3, [{'u': 16 - (51.6 - MID) + 0.4, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring'], 'arch': True}]) and block(X1 + 0.12, X1 + 0.3, 0, 8, Z0 - 0.5, Z1 + 0.5, bevel=0))


fabric()
hearth()
stand_ins()
lights()
room.write(FOLDER)
