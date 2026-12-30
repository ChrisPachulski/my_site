# The west tenement's inside (rooms.py 'bellhall'), behind the door in the third bay of its front: a stair hall with four doors that nobody can tell apart. Over them
# four bronze birds stand on perches hung from one beam, as Hero of Alexandria's did that water made sing: a cock, a heron, a wren, a hoopoe, a rope down from each. Over
# each door is a plate with what it is called, and on the door a slate that keeps the shape of its last ring.
# Along the south wall are the porter's desk and his rack of names; along the north the bench where a ring is cut out of a longer one, the five hooks, and the stair,
# shut off by its wicket. Over the middle the hall is open to a gallery and a skylight. By Office hours the walls are yellow over black; after hours aubergine.
#
#   blender --background --python bellhall.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the room's own floor (rooms.py floor); src/world/village/interiors/plan.js has the same stands as solids.
# The door is to the east: X1 is the front, X0 the wall of the four doors. What there is four of is made once, where the second door is, and bellhall.js sets out the
# rest: they are alike to the last nail. The site also writes what is written, and draws what is said by light.
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import parts                                                  # noqa: E402
import sculpt as S                                            # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import lamp, ring, sheet, strip      # noqa: E402
from interiors.things import turned                           # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['bellhall']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID = DOOR['mid']
CEIL = 3.66                                                    # the boards over the hall
WELL = (-9.55, -6.75, 1.12)                                    # the opening to the gallery: from, to, and half as wide
LOFT = 6.35                                                    # the gallery's own ceiling
U = (-1.545, -0.515, 0.515, 1.545)                             # the four doors, to the right of the middle as one faces them
STEP = 0.16
HATCH = (0.30, 1.47, 1.77)                                     # how wide, from, to
SUN = (0.36, 0.92, -0.06)
SKY, LAMP, STREET = 0, 1, 2                                    # the light map's three
LIT = []                                                       # where the site draws each small flame
ASH, NUT, BRASS = 'bellhallash', 'bellhallchestnut', 'bellhallbrass'
ROPE = (0.515, 2.665, 0.135)                                   # the eye a rope comes down through: right of its door's middle, how high, how far out
AXIS, OUT = 2.965, 0.38                                        # the axle of the crank a rope works a bird by: how high, and how far out from the wall of the doors
PERCH = 2.500                                                  # what the birds stand on: how high its middle is
LIT_GLASS = 49.6 / 56                                          # bellhall.js code(): amber, and burning
MAN = (-7.715, 1.12, 128.53, 126)                              # the man on the pillar: where, how high he stands, and which way he looks, at whoever comes in (bellhall.js BUST)
PIECE = (-6.62, 1.375)                                         # what is written under the old painting: its middle
room = Room('bellhall', MODE)


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


END = at(X0, 0, MID, 90)                                       # the wall of the doors: x to the right as one faces it, z out of it


def rng(name):
    return tkit.rng(('bellhall', name))


def spot(M, x=0.0, y=0.0, z=0.0):
    return tuple(float(v) for v in (M @ np.array([x, y, z, 1.0]))[:3])


def frame(M, x=0.0, y=0.0, z=0.0):
    """A flat piece's middle, and its ways right and up."""
    return (*spot(M, x, y, z), *[float(v) for v in M[:3, 0]], *[float(v) for v in M[:3, 1]])


def put_in(M, **own):
    return lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **{**own, **k})


def level(k):
    return 0.45 * ((k * 0.618) % 1)


def upright(k):
    """A tone for wood that stands."""
    return 0.55 + 0.45 * ((k * 0.618) % 1)


def facing(g):
    """Turned about y as made; about z, looking out of a wall."""
    return geo(turn(g, 'x', 90))


def bars(w, h, y0, thick, out, back=0.0, bevel=0.005):
    """A frame of four round w by h, its foot at y0: the two that lie, the two that stand."""
    return (join(block(-w / 2 - thick, w / 2 + thick, y0 - thick, y0, back, out, bevel=bevel), block(-w / 2 - thick, w / 2 + thick, y0 + h, y0 + h + thick, back, out, bevel=bevel)),
            join(block(-w / 2 - thick, -w / 2, y0, y0 + h, back, out, bevel=bevel), block(w / 2, w / 2 + thick, y0, y0 + h, back, out, bevel=bevel)))


def framed(put, mat, w, h, y0, thick, out, back=0.0, T=np.eye(4), k=0, **more):
    lie, stand = bars(w, h, y0, thick, out, back)
    put(mat, lie, T, grain='x', tone=level(k), dice=0.35, **more)
    put(mat, stand, T, grain='y', tone=upright(k + 1), dice=0.35, **more)


def raised(x0, x1, y0, y1, z, up=0.012, edge=0.030):
    """A door's panel: a field that stands up from a sloped edge."""
    mx, my, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    return loft([[(mx + sx * (hw - t), my + sy * (hh - t), z + d) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t, d in ((0.0, 0.0), (0.006, 0.004), (0.010, 0.001), (edge, up - 0.002), (edge + 0.002, up))])


def stud(r=0.0075, up=0.005, n=10):
    return facing(lathe([(r, 0), (r * 0.86, up * 0.55), (r * 0.45, up * 0.92), (0, up)], n))


def leg(put, x, z, h, r=0.036, mat=NUT):
    put(mat, turned(h, r, 18), shift(x, 0, z), grain='y', tone=upright(x * 7 + z * 3))


# -- the fabric

def fabric():
    x0, x1, half = WELL
    room.add('bellhallfloor', block(X0, X1 + 0.02, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    room.add('bellhallwall', parts.wall(Z1 - Z0, 0.0, CEIL + 0.02, 0.06, [{'u': MID - Z0, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring']}]), at(X1, 0, Z0, 270), mapped=True, only=[(-1, 0, 0)])
    room.add('bellhallwall', parts.wall(Z1 - Z0, 0.0, CEIL + 0.02, 0.06, [{'u': Z1 - MID + u, 'w': HATCH[0], 'y0': HATCH[1], 'y1': HATCH[2]} for u in U]), at(X0, 0, Z1, 90), mapped=True, only=[(1, 0, 0)])
    room.add('bellhallwall', parts.wall(X1 - X0, 0.0, CEIL + 0.02, 0.06, [{'u': STAIR - X0, 'w': 1.30, 'y0': 0.0, 'y1': 1.75, 'arch': True}]), at(X0, 0, Z0, 0), mapped=True, only=[(0, 0, 1)])
    room.add('bellhallwall', block(X0, X1, 0, CEIL + 0.02, Z1, Z1 + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    for a, b, c, d in ((X0, x0, Z0, Z1), (x1, X1, Z0, Z1), (x0, x1, Z0, MID - half), (x0, x1, MID + half, Z1)):
        room.add('soot', block(a, b, CEIL + 0.012, CEIL + 0.03, c, d, bevel=0), only=[(0, -1, 0)])
        n = max(1, round((d - c) / 0.235))
        for k in range(n):
            z = c + (d - c) * k / n
            room.add(ASH, block(a, b, CEIL, CEIL + 0.012, z + 0.0025, z + (d - c) / n - 0.0025, bevel=0), grain='x', dice=0.42, tone=level(k * 5 + round(a * 7) + 2), only=[(0, -1, 0)], lit_at=(0, -0.03, 0))
    for x, s in ((x0, -1), (x1, 1)):                                # a batten over the joint, where the boards beside the opening meet the others
        for c, d in ((Z0, MID - half - 0.11), (MID + half + 0.11, Z1)):
            room.add(NUT, block(x - 0.045, x + 0.045, CEIL - 0.022, CEIL, c, d, bevel=0), grain='z', dice=0.6, tone=0.2, only=[(0, -1, 0), (-1, 0, 0), (1, 0, 0)], lit_at=(0, -0.02, 0))
    # Beams from side to side where there is no opening, their ends on brackets; a deep rim round the opening.
    wood = NUT
    for x in (-5.72, -10.42, -11.32):
        room.add(wood, block(x - 0.085, x + 0.085, CEIL - 0.19, CEIL, Z0, Z1, bevel=0.013), grain='z', dice=0.6, lit_at=(0, -0.03, 0))
        for s, z in ((1, Z0), (-1, Z1)):
            knee = [(0.0, 0.0), (0.34, 0.0), (0.325, -0.045), (0.24, -0.08), (0.19, -0.145), (0.165, -0.21), (0.085, -0.25), (0.065, -0.34), (0.0, -0.37)]
            room.add(wood, prism([(s * u, v) for u, v in knee], -0.050, 0.050, 'x', bevel=0.007), shift(x, CEIL - 0.19, z), grain='z')
    for a, b, c, d, g in ((x0 - 0.11, x0, MID - half - 0.11, MID + half + 0.11, 'z'), (x1, x1 + 0.11, MID - half - 0.11, MID + half + 0.11, 'z'), (x0, x1, MID - half - 0.11, MID - half, 'x'), (x0, x1, MID + half, MID + half + 0.11, 'x')):
        room.add(wood, block(a, b, CEIL - 0.15, CEIL + 0.26, c, d, bevel=0.012), grain=g, dice=0.7)
    for y in (CEIL - 0.11, CEIL + 0.20):
        room.add('gilt', [block(x0 - 0.001, x0 + 0.005, y, y + 0.014, MID - half, MID + half, bevel=0), block(x1 - 0.005, x1 + 0.001, y, y + 0.014, MID - half, MID + half, bevel=0), block(x0, x1, y, y + 0.014, MID - half - 0.001, MID - half + 0.005, bevel=0), block(x0, x1, y, y + 0.014, MID + half - 0.005, MID + half + 0.001, bevel=0)])
    # The gallery: its balustrade, its walls with two doors more, its skylight.
    foot, rail = CEIL + 0.26, CEIL + 1.10
    post = [(0.022, 0.0), (0.012, 0.05), (0.027, 0.24), (0.011, 0.44), (0.021, 0.60), (0.018, 0.75)]
    line = [(x0 - 0.055, z) for z in np.linspace(MID - half, MID + half, 11)] + [(x1 + 0.055, z) for z in np.linspace(MID - half, MID + half, 11)] + [(x, z) for x in np.linspace(x0, x1, 13)[1:-1] for z in (MID - half - 0.055, MID + half + 0.055)]
    for x, z in line:
        room.add(NUT, lathe(post, 6), shift(x, foot, z), tone=0.8)
    for a, b, c, d, g in ((x0 - 0.10, x0 - 0.01, MID - half - 0.10, MID + half + 0.10, 'z'), (x1 + 0.01, x1 + 0.10, MID - half - 0.10, MID + half + 0.10, 'z'), (x0, x1, MID - half - 0.10, MID - half - 0.01, 'x'), (x0, x1, MID + half + 0.01, MID + half + 0.10, 'x')):
        room.add(NUT, block(a, b, rail - 0.075, rail - 0.02, c, d, bevel=0.012), grain=g, dice=0.8, tone=0.2)
    X2, X3, Z2, Z3 = x0 - 0.62, x1 + 0.55, MID - 1.78, MID + 1.78
    for box, way in (((X2 - 0.05, X2, CEIL + 0.2, LOFT, Z2, Z3), (1, 0, 0)), ((X3, X3 + 0.05, CEIL + 0.2, LOFT, Z2, Z3), (-1, 0, 0)), ((X2, X3, CEIL + 0.2, LOFT, Z2 - 0.05, Z2), (0, 0, 1)), ((X2, X3, CEIL + 0.2, LOFT, Z3, Z3 + 0.05), (0, 0, -1))):
        room.add('bellhallwall', block(*box, bevel=0), mapped=True, only=[way])
    upper = 'bellhalldoor' if DAY else NUT                          # the moon makes the hall's blue one shout
    if not DAY:
        room.point(LAMP, (X2 + 0.40, CEIL + 2.40, MID), 26, 0.08)
    for k, u in enumerate((-0.86, 0.86)):
        D = at(X2, CEIL + 0.26, MID, 90) @ shift(u, 0, 0)
        room.add('pavon', [block(-0.46, -0.36, 0, 2.02, 0, 0.05, bevel=0.008), block(0.36, 0.46, 0, 2.02, 0, 0.05, bevel=0.008), block(-0.50, 0.50, 2.02, 2.16, 0, 0.07, bevel=0.010)], D)
        room.add(upper, block(-0.36, 0.36, 0, 2.02, 0, 0.018, bevel=0), D, grain='y', dice=0.24, tone=0.6, lit_at=(0.06, 0, 0))
        room.add(upper, [raised(-0.27, 0.27, 1.40, 1.92, 0.019), raised(-0.27, 0.27, 0.80, 1.28, 0.019), raised(-0.27, 0.27, 0.16, 0.68, 0.019)], D, tone=0.7, lit_at=(0.06, 0, 0))
        room.add(BRASS, geo(ball(0.030, (0.29, 1.04, 0.055), 1)), D)
        room.add('giallo', block(-0.20, 0.20, 2.20, 2.32, 0, 0.012, bevel=0.003), D, tone=0.3)
    a, b, h = x0 + 0.20, x1 - 0.20, 0.86
    for box in ((X2, a, Z2, Z3), (b, X3, Z2, Z3), (a, b, Z2, MID - h), (a, b, MID + h, Z3)):
        room.add('limewash', block(box[0], box[1], LOFT, LOFT + 0.03, box[2], box[3], bevel=0), mapped=True, only=[(0, -1, 0)])
    room.add('limewash', [block(a - 0.02, a, LOFT, LOFT + 0.42, MID - h, MID + h, bevel=0), block(b, b + 0.02, LOFT, LOFT + 0.42, MID - h, MID + h, bevel=0), block(a, b, LOFT, LOFT + 0.42, MID - h - 0.02, MID - h, bevel=0), block(a, b, LOFT, LOFT + 0.42, MID + h, MID + h + 0.02, bevel=0)], dice=0.4)
    room.add('iron', [block(x - 0.012, x + 0.012, LOFT + 0.33, LOFT + 0.37, MID - h, MID + h, bevel=0.003) for x in np.linspace(a, b, 7)[1:-1]] + [block(a, b, LOFT + 0.335, LOFT + 0.365, z - 0.010, z + 0.010, bevel=0.003) for z in (MID - 0.29, MID + 0.29)])
    room.add('bellhallsky', block(a, b, LOFT + 0.41, LOFT + 0.42, MID - h, MID + h, bevel=0), ghost=True, only=[(0, -1, 0)])
    # Mouldings: skirting, cornice, the inner side of the way in.
    walls = (((X0, Z0), (STAIR - 0.750, Z0), -1), ((STAIR + 0.750, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X1, Z0), (X1, MID - 0.88), -1), ((X1, MID + 0.88), (X1, Z1), -1))
    for p, q, s in walls:
        room.add('verde' if DAY else 'porphyry', geo(run_moulding([(0, 0), (0.026, 0), (0.026, 0.13), (0.014, 0.16), (0, 0.165)], p, q, s)), dice=0.5, grain='x', lit_at=(0, 0.05, 0.05 * (1 if p[1] == q[1] == Z0 else -1 if p[1] == q[1] else 0)))
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X0, Z0), (X0, Z1), 1), ((X1, Z0), (X1, Z1), -1)):
        room.add(NUT, geo(run_moulding([(0, 0), (0.014, 0), (0.020, 0.020), (0.046, 0.045), (0.066, 0.060), (0.070, 0.090), (0, 0.090)], p, q, s)).xf(shift(0, CEIL - 0.28, 0)), dice=1.0, grain='x', tone=0.3)
    F = at(X1, 0, MID, 270)
    w, h = DOOR['w'] / 2, DOOR['spring']
    prof = [(0.0, 0.0), (0.0, 0.030), (0.028, 0.040), (0.070, 0.034), (0.092, 0.046), (0.108, 0.022), (0.108, 0.0)]
    room.add('giallo', loft([[(-w - q, 0.0, z) for q, z in prof], [(-w - q, h + q, z) for q, z in prof], [(w + q, h + q, z) for q, z in prof], [(w + q, 0.0, z) for q, z in prof]]), F, dice=0.4, tone=0.3, lit_at=(-0.03, 0, 0))
    room.outside = [(X1 + 1.2, 1.5, MID - 0.3), (X1 + 2.4, 1.6, MID + 0.4), (X1 + 0.4, 1.6, MID)]
    # Light: what falls in by the skylight; what comes in by the door.
    room.area(SKY, ((a + b) / 2, LOFT + 0.36, MID), ((a + b) / 2, 0, MID), b - a, 2 * h * 0.36, 520 if DAY else 66)
    if DAY:
        room.sun(SKY, SUN, 5.0, 0.35)
        for x in np.linspace(a, b, 7)[1:-1]:                         # the bars' shade, wider than they are: a corner of the map is as wide as two of them
            room.shade(block(x - 0.035, x + 0.035, LOFT + 0.36, LOFT + 0.39, MID - h, MID + h, bevel=0))
        for z in (MID - 0.29, MID + 0.29):
            room.shade(block(a, b, LOFT + 0.36, LOFT + 0.39, z - 0.035, z + 0.035, bevel=0))
        room.shade(block(X2 - 4, X2 - 0.1, LOFT + 0.5, LOFT + 0.6, Z2 - 4, Z3 + 4, bevel=0))
        room.shade(block(b, X3 + 6, LOFT + 0.44, LOFT + 0.5, Z2 - 4, Z3 + 4, bevel=0))
        room.shade(block(a - 6, b, LOFT + 0.44, LOFT + 0.5, MID + 0.86, Z3 + 4, bevel=0))
        room.shade(block(a - 6, b, LOFT + 0.44, LOFT + 0.5, Z2 - 4, MID - 0.86, bevel=0))
    room.area(STREET, (X1 + 0.45, 1.45, MID), (X1 - 3.4, 0.6, MID), 1.4, 2.1, 62 if DAY else 24)


# -- what stands before the end wall

STAIR = -10.15                                                 # the middle of the stair's arch


def rise():
    """The stair, away through its arch to the north, up to a light that is not seen. Its wicket is shut and latched: upstairs is for who lives there."""
    M = at(STAIR, 0, Z0, 0)
    put = put_in(M)
    w = 0.645                                                       # a little inside the wall's own arch, which is cut in fewer pieces
    line = [(-w, 0.0), (-w, 1.75), *[(w * math.cos(t), 1.75 + w * math.sin(t)) for t in np.linspace(math.pi, 0, 37)[1:-1]], (w, 1.75), (w, 0.0)]
    put('limewash', strip([(x, y, 0.0) for x, y in line], [(x, y, -0.32) for x, y in line], (0, 1.2, -0.16)), dice=0.22)
    prof = [(0.0, 0.001), (0.0, 0.028), (0.026, 0.040), (0.066, 0.034), (0.086, 0.046), (0.102, 0.020), (0.102, 0.0)]
    rings = [[(-w - q, 0.0, z) for q, z in prof]] + [[((w + q) * math.cos(t), 1.75 + (w + q) * math.sin(t), z) for q, z in prof] for t in np.linspace(math.pi, 0, 37)] + [[(w + q, 0.0, z) for q, z in prof]]
    put('pavon', loft(rings), dice=0.5)
    put('pavon', block(-w, w, -0.05, 0.004, -0.21, 0.02, bevel=0.004), dice=0.2, tone=0.2)      # its threshold
    put('pavon', prism([(-0.052, 0.0), (0.052, 0.0), (0.078, 0.175), (-0.078, 0.175)], 0.0, 0.072, 'z', 0.007), shift(0, 1.75 + w - 0.012, 0))
    up, run, n = 0.18, 0.255, 12
    put('limewash', sheet([(-0.32, 0.0), (-3.6, 0.0), (-3.6, 5.2), (-2.2, 5.2), (-0.9, 3.4), (-0.32, 2.62)], [], lambda u, v: [-w, v, u], (1, 0, 0)), dice=0.4)
    put('limewash', sheet([(-0.32, 0.0), (-3.6, 0.0), (-3.6, 5.2), (-2.2, 5.2), (-0.9, 3.4), (-0.32, 2.62)], [], lambda u, v: [w, v, u], (-1, 0, 0)), dice=0.4)
    put('limewash', strip([(-w, y, z) for z, y in ((-0.32, 2.40), (-0.33, 2.62), (-0.9, 3.4), (-2.2, 5.2), (-3.6, 5.2))], [(w, y, z) for z, y in ((-0.32, 2.40), (-0.33, 2.62), (-0.9, 3.4), (-2.2, 5.2), (-3.6, 5.2))], lambda m: (0, -1, 0.2)), dice=0.4)
    put('limewash', block(-w, w, 0, 5.2, -3.62, -3.6, bevel=0), dice=0.25, only=[(0, 0, 1)])
    for k in range(n):
        z = -0.20 - run * k
        X = np.linspace(-w, w, 9)
        dip = [0.014 * math.exp(-((x - 0.05) / 0.26) ** 2) for x in X]
        put('pavon', loft([[(x, up * (k + 1) - 0.034, z + 0.024), (x, up * (k + 1) - 0.008 - d, z + 0.026), (x, up * (k + 1) - d, z + 0.016), (x, up * (k + 1) - 0.4 * d, z - run + 0.01), (x, up * (k + 1) - 0.034, z - run + 0.01)] for x, d in zip(X, dip)]), tone=0.2 + 0.05 * (k % 4))
        put('verde' if DAY else 'porphyry', block(-w, w, up * k - 0.036, up * (k + 1) - 0.034, z - 0.02, z, bevel=0), dice=0.12, only=[(0, 0, 1)], grain='x', lit_at=(0, 0, 0.070))
    x = 0.585                                                       # its rail
    put(BRASS, tube([(x, 0.98 + q * up / run, -0.42 - q) for q in (0.0, 2.1, 2.9)], 0.014, 10))
    put(BRASS, [tube([(w, 0.90 + q * up / run, -0.42 - q), (x, 0.90 + q * up / run, -0.42 - q), (x, 0.97 + q * up / run, -0.42 - q)], 0.007, 7) for q in (0.22, 0.95, 1.68)])
    put(BRASS, geo(ball(0.020, (x, 0.98, -0.42), 1)))
    top = up * n                                                    # at its head a landing and a door, ajar: somebody has just gone in
    D = shift(0, top, -3.6)
    put('pavon', [block(s * 0.40 - 0.05, s * 0.40 + 0.05, 0, 2.06, 0, 0.055, bevel=0.008) for s in (-1, 1)] + [block(-0.50, 0.50, 2.06, 2.20, 0, 0.075, bevel=0.010)], D)
    put('bellhalldoor', block(-0.35, 0.35, 0.01, 2.06, 0, 0.018, bevel=0), D, grain='y', dice=0.25, tone=0.6, lit_at=(0, 0, 0.08))
    put('bellhalldoor', [raised(-0.27, 0.27, 0.14, 0.78, 0.019), raised(-0.27, 0.27, 0.94, 1.90, 0.019)], D, tone=0.7, lit_at=(0, 0, 0.08))
    put(BRASS, [geo(ball(0.028, (0.285, 0.86, 0.055), 1)), block(-0.33, 0.33, 0.02, 0.115, 0.018, 0.022, bevel=0.002)], D, lit_at=(0, 0, 0.05))
    room.point(LAMP, spot(M, 0, 3.75, -2.75), 95 if DAY else 52, 0.10)
    room.point(LAMP, spot(M, -0.30, 2.05, -0.62), 6 if DAY else 9, 0.05)
    # A lamp in the reveal of it, on the visitor's left.
    G = M @ shift(-w, 1.62, -0.16) @ rot('y', 90)
    room.add(BRASS, [facing(lathe([(0.042, 0), (0.044, 0.006), (0.030, 0.012), (0, 0.016)], 20)), tube(S.curve([(0, 0.0, 0.010), (0, -0.045, 0.055), (0, -0.030, 0.105), (0, 0.010, 0.110)], 4), 0.0065, 7)], G)
    room.add(BRASS, lathe([(0, 0.008), (0.012, 0.010), (0.034, 0.020), (0.040, 0.034), (0.035, 0.034), (0.028, 0.026), (0, 0.022)], 22), G @ shift(0, 0, 0.110))
    LIT.extend(spot(G, 0, 0.026, 0.110))
    # The wicket.
    W = shift(0, 0, -0.075)
    for s in (-1, 1):
        put(NUT, [block(s * (w - 0.036) - 0.034, s * (w - 0.036) + 0.034, 0, 0.93, -0.034, 0.034, bevel=0.007)], W, tone=0.8)
        put(BRASS, geo(ball(0.036, (s * (w - 0.036), 0.966, 0), 2)), W)
    put(NUT, [block(-w + 0.075, w - 0.075, y - 0.032, y + 0.032, -0.017, 0.017, bevel=0.006) for y in (0.16, 0.70)], W, grain='x', tone=0.2)
    for k in range(9):
        x = -0.48 + 0.12 * k
        put(NUT, [loft([[(x + a * r, y, b * 0.011) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, r in ((0.10, 0.022), (0.76, 0.022), (0.79, 0.029), (0.82, 0.024), (0.865, 0.002))])], W, tone=upright(k))
    put(BRASS, [block(0.40, 0.585, 0.672, 0.700, 0.017, 0.027, bevel=0.003), block(0.545, 0.560, 0.645, 0.730, 0.014, 0.034, bevel=0.003), geo(ball(0.011, (0.415, 0.688, 0.036), 2)), *[facing(cylinder(0.0055, 0.006, (0, 0, 0), 10, 0)).xf(shift(x, 0.686, 0.028)) for x in (0.47, 0.52)]], W)


def before():
    """The long step under the four doors, and the beam over them."""
    put = put_in(END)
    half = (Z1 - Z0) / 2
    X = np.linspace(-half, half, 41)
    dip = [0.012 * sum(math.exp(-((x - u) / 0.20) ** 2) for u in U) for x in X]
    put('pavon', loft([[(x, 0.0, 0.62), (x, STEP - 0.036, 0.62), (x, STEP - 0.030, 0.635), (x, STEP - 0.010 - d, 0.637), (x, STEP - d, 0.622), (x, STEP - 0.6 * d, 0.30), (x, STEP - 0.2 * d, 0.14), (x, STEP, 0.07), (x, STEP, 0.0)] for x, d in zip(X, dip)], caps=False), dice=0.4, tone=0.25)
    y = 3.20
    put(NUT, block(-half, half, y - 0.11, y + 0.11, OUT - 0.10, OUT + 0.10, bevel=0.018), grain='x', dice=0.22, lit_at=(0.045, -0.035, 0))
    put(BRASS, [block(x - 0.022, x + 0.022, y - 0.114, y + 0.114, OUT - 0.104, OUT + 0.104, bevel=0.003) for x in (-1.03, 0.0, 1.03)], lit_at=(0.062, -0.050, 0))
    for x in (-1.03, 0.0, 1.03):
        put(BRASS, [stud(0.011, 0.008, 12).xf(shift(x, y + s * 0.07, OUT + 0.104)) for s in (-1, 1)], lit_at=(0.062, -0.050, 0))
    for s in (-1, 1):                                               # what carries it: a scrolled bracket on either side wall
        side = [(0, 0), *[(0.30 - 0.012 * q * q / 9, -0.055 * q / 3) for q in range(4)], *[(0.288 - 0.20 * math.sin(a), -0.055 - 0.200 * (1 - math.cos(a))) for a in np.linspace(0.2, 1.45, 7)], (0.070, -0.262), (0.055, -0.300), (0.025, -0.325), (0, -0.33)]      # short: the last crank's arm goes by it
        put(NUT, prism([(s * -0.42 * u, v) for u, v in side], OUT - 0.08, OUT + 0.08, 'z', 0.008), shift(s * half, y - 0.11, 0), grain='x', tone=0.2, dice=0.12, lit_at=(0.14, -0.10, 0.12 * s))
    # The second door's perch, on two rods from the beam, and what its crank turns in: the site lays it over the others too.
    room.pivot('perch', spot(END, U[1], PERCH, OUT))
    hung = put_in(END @ shift(U[1], 0, 0), to='perch')
    hung(BRASS, [tube([(x, PERCH, OUT) for x in (-0.306, -0.288, -0.270, 0.270, 0.288, 0.306)], [0.012, 0.020, 0.0125, 0.0125, 0.020, 0.012], 7), *[tube([(s * 0.260, PERCH, OUT), (s * 0.260, y - 0.105, OUT)], 0.0062, 5, caps=False) for s in (-1, 1)]], lit_at=(0.06, 0, 0))
    hung('ironworn', [block(-0.013, 0.013, -0.150, 0.004, OUT + s * 0.050 - 0.005, OUT + s * 0.050 + 0.005, bevel=0) for s in (-1, 1)], shift(0, y - 0.108, 0), lit_at=(0.062, -0.050, 0))
    # Five lamps along its top, whose light goes up the wall and down over the doors.
    for k, x in enumerate((-2.0 + 0.10, -1.03, 0.0, 1.03, 1.90)):
        bronze, nose = lamp()
        L = END @ place(x, y + 0.11, OUT, 270 if k % 2 else 262, 0.92)
        room.add('bronze', bronze, L)
        LIT.extend(spot(L, nose[0], nose[1] - 0.050, nose[2]))
        room.point(LAMP, spot(L, nose[0], nose[1] + 0.03, nose[2] - 0.0), 4 if DAY else 8, 0.02)
    room.area(LAMP, spot(END, 0, y - 0.13, OUT + 0.25), spot(END, 0, 1.2, 0.0), 3.9, 0.10, 25 if DAY else 40)


# -- one of each: a door, a crank, a rope, a hatch, a name, a lens; and four birds

def door():
    """The second of the four doors, all of it in a mesh of its own: the site lays it four times."""
    M = END @ shift(U[1], 0, 0)
    room.pivot('door', spot(M))
    put = put_in(M, to='door')
    y0, y1, w = STEP + 0.012, 2.13, 0.37
    for u in (U[0], U[2], U[3]):
        room.shade(geo(block(-0.47, 0.47, STEP, 2.55, 0, 0.05, bevel=0)).xf(END @ shift(u, 0, 0)))
    # The marble round it: a moulding up, over and down, a frieze for the name, a small cornice.
    prof = [(0.0, 0.0), (0.0, 0.044), (0.010, 0.050), (0.050, 0.046), (0.056, 0.060), (0.078, 0.066), (0.090, 0.052), (0.090, 0.0)]
    put('pavon', loft([[(-w - 0.012 - q, STEP + 0.14, z) for q, z in prof], [(-w - 0.012 - q, y1 + q, z) for q, z in prof], [(w + 0.012 + q, y1 + q, z) for q, z in prof], [(w + 0.012 + q, STEP + 0.14, z) for q, z in prof]]), dice=0.3, tone=0.3)
    put('giallo', [block(s * (w + 0.057) - 0.053, s * (w + 0.057) + 0.053, STEP - 0.004, STEP + 0.142, 0, 0.074, bevel=0.007) for s in (-1, 1)], tone=0.4)
    put('giallo', block(-0.472, 0.472, y1 + 0.092, y1 + 0.372, 0, 0.040, bevel=0.004), dice=0.09, tone=0.35, lit_at=(0.012, 0, 0))
    corn = [(0.0, 0.0), (0.050, 0.0), (0.056, 0.014), (0.080, 0.030), (0.110, 0.040), (0.114, 0.066), (0.100, 0.072), (0.0, 0.078)]
    put('pavon', loft([[(x, y1 + 0.372 + v, z * k) for z, v in corn] for x, k in ((-0.500, 0.93), (-0.493, 1.0), (0.493, 1.0), (0.500, 0.93))]), dice=0.3, tone=0.3)
    # The leaf: stiles and rails, a raised panel below, a slate at the height of a hand, the hatch at the height of an eye.
    hw, h0, h1 = HATCH[0] / 2, HATCH[1], HATCH[2]
    paint = 'bellhalldoor'
    put(paint, join(*[block(*sorted((s * w, s * 0.268)), y0, y1, 0.002, 0.036, bevel=0.004) for s in (-1, 1)]), grain='y', dice=0.3, tone=0.55)
    put(paint, join(*[block(-0.268, 0.268, a, b, 0.002, 0.034, bevel=0.004) for a, b in ((y0, 0.335), (0.835, 0.925), (1.375, h0 - 0.012), (h1 + 0.012, 1.845), (2.03, y1))]), grain='x', dice=0.3, tone=0.25)
    put(paint, join(*[block(*sorted((s * 0.268, s * (hw + 0.012))), h0 - 0.012, h1 + 0.012, 0.002, 0.034, bevel=0.003) for s in (-1, 1)]), grain='y', tone=0.62)
    put(paint, [raised(-0.262, 0.262, 0.341, 0.829, 0.010, 0.016, 0.050), raised(-0.262, 0.262, 1.851, 2.024, 0.010, 0.014, 0.034)], grain='y', tone=0.7)
    put('bellhallblack', block(-0.262, 0.262, 0.931, 1.369, 0.004, 0.016, bevel=0), dice=0.11, only=[(1, 0, 0)], tone=0.3)
    lie, stand = bars(0.500, 0.414, 0.943, 0.014, 0.030, 0.012, 0.003)
    put(BRASS, [lie, stand])
    put(BRASS, [stud(0.0052, 0.0035, 8).xf(shift(sx * 0.257, y, 0.030)) for sx in (-1, 1) for y in (0.936, 1.150, 1.364)])
    room.spot('slate', frame(M, 0, 1.150, 0.0172))
    lie, stand = bars(HATCH[0] - 0.004, h1 - h0 - 0.004, h0 + 0.002, 0.016, 0.043, 0.030, 0.003)
    put(BRASS, [lie, stand])
    # What is behind the hatch: a deep box, lit from its own room.
    d = 0.25
    put('limewash', [strip([(-hw, y, 0.004) for y in (h0, h1)], [(-hw, y, -d) for y in (h0, h1)], lambda m: (1, 0, 0)), strip([(hw, y, 0.004) for y in (h0, h1)], [(hw, y, -d) for y in (h0, h1)], lambda m: (-1, 0, 0)), strip([(x, h0, 0.004) for x in (-hw, hw)], [(x, h0, -d) for x in (-hw, hw)], lambda m: (0, 1, 0)), strip([(x, h1, 0.004) for x in (-hw, hw)], [(x, h1, -d) for x in (-hw, hw)], lambda m: (0, -1, 0))], dice=0.08)
    put('soot', block(-hw, hw, h0, h1, -d - 0.01, -d, bevel=0), only=[(1, 0, 0)])
    room.point(LAMP, spot(M, 0.05, h1 - 0.05, -0.16), 1.6, 0.03)
    room.spot('tenant', frame(M, 0, (h0 + h1) / 2, -0.10))
    # Ironwork: three hinges, a drop handle, studs along the rails, the plate a boot has shone.
    for y in (0.27, 1.13, 1.94):
        put('iron', [geo(cylinder(0.0085, 0.105, (-w - 0.004, y, 0.042), 14)), *[geo(ball(0.0105, (-w - 0.004, y + s * 0.056, 0.042), 1)) for s in (-1, 1)]])
    H = shift(0.318, 0.880, 0.034)
    put(BRASS, [facing(lathe([(0.026, 0), (0.028, 0.004), (0.020, 0.008), (0.010, 0.010), (0.0085, 0.024), (0, 0.027)], 22)), tube([(0.026 * math.sin(a), -0.024 + 0.026 * math.cos(a), 0.018 + 0.006 * math.cos(a)) for a in np.linspace(0, TAU, 23)], 0.0042, 7)], H)
    put(BRASS, [prism([(-0.011, -0.030), (0.011, -0.030), (0.014, 0.0), (0.011, 0.030), (-0.011, 0.030), (-0.014, 0.0)], 0, 0.004, 'z', 0.001)], shift(0.318, 0.775, 0.036))
    put('soot', [prism([(-0.0022, -0.012), (0.0022, -0.012), (0.0018, 0.0), (-0.0018, 0.0)], 0.0036, 0.0046, 'z', 0), facing(cylinder(0.0042, 0.001, (0, 0, 0), 10, 0)).xf(shift(0, 0.002, 0.0044))], shift(0.318, 0.775, 0.036))
    put(BRASS, block(-0.262, 0.262, y0 + 0.014, 0.308, 0.034, 0.0365, bevel=0.0012), dice=0.12)
    put(BRASS, [stud().xf(shift(x, y, 0.034 if abs(x) < 0.26 else 0.036)) for x in (-0.318, 0.318) for y in (0.335, 0.60, 1.375, 1.62, 1.845, 2.08) if not (x > 0 and y in (0.60,))])
    # Where its name goes: a tray under, a clip at either end, and on the slate behind what it would be called without one.
    ty = y1 + 0.232
    put('bellhallblack', block(-0.318, 0.318, ty - 0.078, ty + 0.078, 0.040, 0.046, bevel=0), dice=0.12, only=[(1, 0, 0)], tone=0.3)
    lie, stand = bars(0.636, 0.156, ty - 0.078, 0.011, 0.066, 0.040, 0.003)
    put(BRASS, [lie, stand])
    room.spot('plate', frame(M, 0, ty, 0.0475))
    room.spot('name', frame(M, 0, ty, 0.0540))
    # The eye its rope comes down through, on the wall between two doors: so it hangs before neither.
    put(BRASS, [facing(lathe([(0.020, 0), (0.021, 0.004), (0.012, 0.008), (0, 0.010)], 16)), tube([(0, 0, 0.006), (0, 0.012, 0.060), (0, 0.002, ROPE[2] - 0.017)], 0.0055, 7), geo(ring(0.0165, 0.0045, 18, 6)).xf(shift(0, 0, ROPE[2]))], shift(ROPE[0], ROPE[1], 0))
    # A lamp that burns when it wants leave for something.
    room.pivot('lens', spot(M, 0.405, ty, 0.040))
    put(BRASS, facing(lathe([(0.038, 0), (0.041, 0.008), (0.036, 0.018), (0.030, 0.014)], 26)), shift(0.405, ty, 0.040))
    room.add('bellhallvoice', facing(lathe([(0.031, 0.008), (0.026, 0.020), (0.015, 0.028), (0, 0.031)], 22)), M @ shift(0.405, ty, 0.040), to='lens', tone=0.9)




def crank():
    """What the second rope pulls: an axle in its bearings under the beam, and the arm the rope hangs from. Then its rope and its hatch below."""
    M = END @ shift(U[1], AXIS, OUT)
    room.pivot('crank', spot(M))
    put = put_in(M, to='crank')
    put('ironworn', [facing(cylinder(0.0100, 0.128, (0, 0, 0), 10)), block(-0.020, 0.046, -0.014, 0.030, -0.032, 0.036, bevel=0)])
    put('iron', [tube(S.curve([(0.036, 0.016, 0.030), (0.120, 0.024, 0.110), (0.225, 0.020, 0.165), (0.300, 0.0, 0.180)], 3), S.along([0.011, 0.0100, 0.0080], 10), 8), geo(turn(ring(0.013, 0.0042, 10, 4), 'x', 90)).xf(shift(0.306, -0.004, 0.180))])      # it goes up in front of the beam
    room.spot('tied', spot(M, 0.306, -0.012, 0.180))
    room.spot('song', spot(END, U[1], AXIS - 0.22, OUT))
    # Its rope: two strands laid round each other, wool where hands take it, a tail tied off.
    # In three: from the arm to the eye and from the eye to the wool, which the site draws out and shortens as the arm goes up and down, and what hangs at its end.
    R = END @ shift(U[1] + ROPE[0], 0, ROPE[2])
    wool0, wool1, end = 1.52, 1.24, 1.05
    for name, top, foot, n in (('cordhigh', ROPE[1] + 0.42, ROPE[1], 20), ('cordlow', ROPE[1], wool0, 48)):
        room.pivot(name, spot(R, 0, top, 0))
        for s in (0, math.pi):
            put_in(R, to=name)('rope', tube([(0.0052 * math.cos(s + 64 * (top - y)), y, 0.0052 * math.sin(s + 64 * (top - y))) for y in np.linspace(top, foot, n)], 0.0066, 5), tone=0.45, lit_at=(0.10, 0 if name == 'cordlow' else -0.30, 0))
    room.spot('cords', (0.42, ROPE[1] - wool0))
    room.pivot('rope', spot(R, 0, wool0, 0))
    put = put_in(R, to='rope')
    wide = [(0.008, wool0 + 0.012), (0.0175, wool0), (0.0215, wool0 - 0.03), (0.0200, (wool0 + wool1) / 2), (0.0215, wool1 + 0.03), (0.0170, wool1), (0.008, wool1 - 0.012)]
    put('bellhallwool', lathe([(0, wool1 - 0.012), *wide[::-1], (0, wool0 + 0.012)], 20), tone=0.1, lit_at=(0.10, 0, 0))
    put('rope', [tube([(0, wool1 - 0.006, 0), (0.002, end + 0.05, 0.001)], 0.0088, 8), lathe([(0, end - 0.062), (0.017, end - 0.060), (0.012, end - 0.018), (0.010, end + 0.010), (0.0165, end + 0.026), (0.0165, end + 0.044), (0.0085, end + 0.058)], 14)], tone=0.4, lit_at=(0.10, 0, 0))
    # And its hatch.
    hw, h0, h1 = HATCH[0] / 2 - 0.004, HATCH[1] + 0.004, HATCH[2] - 0.004
    D = END @ shift(U[1], 0, 0.034)
    room.pivot('hatch', spot(D, -hw, (h0 + h1) / 2, 0))
    put = put_in(D, to='hatch', lit_at=(0.03, 0, 0))
    for k in range(3):
        a = -hw + 2 * hw * k / 3
        put('bellhalldoor', block(a + 0.001, a + 2 * hw / 3 - 0.001, h0, h1, -0.004, 0.012, bevel=0.003), tone=upright(k + 3))
    for y in (h0 + 0.052, h1 - 0.052):
        put('iron', [prism([(-hw, y - 0.013), (hw - 0.075, y - 0.008), (hw - 0.055, y - 0.016), (hw - 0.030, y), (hw - 0.055, y + 0.016), (hw - 0.075, y + 0.008), (-hw, y + 0.013)], 0.012, 0.0155, 'z', 0.0008), geo(cylinder(0.0062, 0.034, (-hw, y, 0.012), 10)), *[stud(0.0052, 0.004, 8).xf(shift(x, y, 0.0155)) for x in (-0.10, -0.02, 0.055)]])
    put(BRASS, [facing(lathe([(0.012, 0), (0.0125, 0.003), (0.0055, 0.006), (0.0050, 0.012), (0.0105, 0.019), (0.0100, 0.025), (0, 0.028)], 16)).xf(shift(hw - 0.026, (h0 + h1) / 2, 0.012))])


def birds():
    """Four of bronze with enamel in their doors' colours: what is told apart is the outline. Each is made looking along +z with its feet at the origin and set across its perch,
    toward the middle of the hall and a little out of it. Its body, its head and its lower beak are each a mesh of its own, and one wing is for all, which the site moves."""
    E, P, B = S.ell, S.path, S.blend
    level_, S.LEVEL = S.LEVEL, 1.0
    ways = []

    def blade(outline, thick=0.005):
        """A thin plate standing along the bird: its outline as [forward, up]."""
        return prism(outline, -thick / 2, thick / 2, 'x', bevel=0)
    plans = [
        # a cock: a deep breast, a comb, three sickles of a tail
        dict(size=1.26, neck=(0, 0.212, 0.074), jaw=(0, 0.232, 0.098), wing=(0.050, 0.172, 0.030),
             body=lambda: B(0.022, E((0, 0.128, 0.0), (0.050, 0.052, 0.082), (-18, 0, 0)), E((0, 0.148, 0.044), (0.046, 0.052, 0.044)), P([(0, 0.170, 0.050), (0, 0.222, 0.076)], [0.038, 0.026]), P([(0, 0.150, -0.050), (0, 0.185, -0.090)], [0.034, 0.016])),
             head=lambda: B(0.008, E((0, 0.236, 0.084), (0.022, 0.025, 0.026)), P([(0, 0.239, 0.100), (0, 0.236, 0.134)], [0.0100, 0.0020])),
             gem=lambda: [blade([(0.062, 0.252), (0.100, 0.252), (0.106, 0.272), (0.097, 0.266), (0.092, 0.286), (0.084, 0.268), (0.075, 0.288), (0.070, 0.268), (0.056, 0.276)], 0.007)],
             chin=lambda: [ball(0.0085, (0, 0.212, 0.106), 1, (0.55, 1.5, 0.9))],
             tail=lambda: [tube(S.curve(line, 2), S.along([0.011, 0.012, 0.009, 0.002], 2 * (len(line) - 1) + 1), 4) for line in ([(0, 0.176, -0.080), (0, 0.262, -0.118), (0, 0.268, -0.176), (0, 0.205, -0.212)], [(0.010, 0.170, -0.080), (0.014, 0.228, -0.120), (0.016, 0.218, -0.172), (0.016, 0.158, -0.194)], [(-0.010, 0.166, -0.078), (-0.014, 0.200, -0.116), (-0.016, 0.180, -0.152), (-0.016, 0.128, -0.166)])],
             feathers=[(0.028, 0.012), (0.004, 0.016), (-0.060, -0.006), (-0.118, -0.040), (-0.088, -0.052), (-0.030, -0.066), (0.018, -0.044)], legs=0.082, stance=0.020),
        # a heron: all neck, legs and beak
        dict(size=1.27, neck=(0, 0.168, 0.046), jaw=(0, 0.274, 0.074), wing=(0.034, 0.166, 0.020),
             body=lambda: B(0.014, E((0, 0.146, -0.008), (0.032, 0.034, 0.074), (-24, 0, 0)), P([(0, 0.128, -0.060), (0, 0.098, -0.108)], [0.020, 0.005])),
             head=lambda: B(0.006, P(S.curve([(0, 0.162, 0.040), (0, 0.186, 0.078), (0, 0.222, 0.066), (0, 0.252, 0.044), (0, 0.278, 0.054)], 4), S.along([0.022, 0.015, 0.0115, 0.0105, 0.012], 17)), E((0, 0.282, 0.062), (0.0135, 0.0140, 0.0230)), P([(0, 0.282, 0.080), (0, 0.277, 0.164)], [0.0070, 0.0012])),
             gem=lambda: [tube([(0, 0.290, 0.050), (0, 0.292, 0.012), (0, 0.270, -0.034)], [0.0062, 0.0055, 0.0010], 4), tube([(0, 0.284, 0.044), (0, 0.276, 0.010), (0, 0.250, -0.016)], [0.0050, 0.0042, 0.0010], 4)],
             chin=lambda: [], tail=lambda: [],
             feathers=[(0.026, 0.010), (-0.010, 0.014), (-0.070, -0.014), (-0.136, -0.064), (-0.100, -0.066), (-0.040, -0.056), (0.014, -0.030)], legs=0.118, stance=0.014),
        # a wren: a ball with its tail cocked up
        dict(size=1.62, neck=(0, 0.118, 0.026), jaw=(0, 0.134, 0.066), wing=(0.046, 0.108, 0.012),
             body=lambda: B(0.016, E((0, 0.082, 0.0), (0.050, 0.049, 0.058), (-20, 0, 0)), P([(0, 0.092, -0.036), (0, 0.112, -0.058)], [0.026, 0.014])),
             head=lambda: B(0.006, E((0, 0.134, 0.038), (0.031, 0.030, 0.033)), P([(0, 0.139, 0.062), (0, 0.139, 0.096)], [0.0080, 0.0016])),
             gem=lambda: [tube([(s * 0.020, 0.157, 0.050), (s * 0.028, 0.152, 0.030), (s * 0.025, 0.142, 0.010)], [0.0040, 0.0052, 0.0012], 4) for s in (-1, 1)],
             chin=lambda: [], tail=lambda: [blade([(-0.046, 0.100), (-0.058, 0.096), (-0.098, 0.180), (-0.090, 0.192), (-0.074, 0.194), (-0.062, 0.186)], 0.014)],
             feathers=[(0.026, 0.008), (-0.006, 0.012), (-0.048, -0.004), (-0.076, -0.028), (-0.048, -0.044), (-0.008, -0.050), (0.020, -0.030)], legs=0.042, stance=0.016),
        # a hoopoe: a fan on its head, a long beak that bends down
        dict(size=1.32, neck=(0, 0.158, 0.054), jaw=(0, 0.186, 0.084), wing=(0.040, 0.146, 0.020),
             body=lambda: B(0.018, E((0, 0.116, -0.002), (0.040, 0.041, 0.074), (-26, 0, 0)), P([(0, 0.134, 0.034), (0, 0.172, 0.056)], [0.034, 0.021])),
             head=lambda: B(0.006, E((0, 0.186, 0.064), (0.0195, 0.0205, 0.0250)), P(S.curve([(0, 0.190, 0.080), (0, 0.184, 0.118), (0, 0.164, 0.152)], 4), S.along([0.0080, 0.0048, 0.0014], 9))),
             gem=lambda: [blade([(0.062 + 0.018 * math.cos(a - 0.12), 0.196 + 0.018 * math.sin(a - 0.12)), (0.062 + 0.078 * math.cos(a - 0.13), 0.196 + 0.078 * math.sin(a - 0.13)), (0.062 + 0.088 * math.cos(a), 0.196 + 0.088 * math.sin(a)), (0.062 + 0.078 * math.cos(a + 0.13), 0.196 + 0.078 * math.sin(a + 0.13)), (0.062 + 0.018 * math.cos(a + 0.12), 0.196 + 0.018 * math.sin(a + 0.12))][::-1], 0.005) for a in np.linspace(1.05, 2.85, 5)],
             chin=lambda: [], tail=lambda: [blade([(-0.050, 0.098), (-0.060, 0.080), (-0.176, 0.026), (-0.184, 0.040), (-0.178, 0.054)], 0.016)],
             feathers=[(0.026, 0.010), (-0.006, 0.014), (-0.062, -0.012), (-0.116, -0.052), (-0.086, -0.058), (-0.030, -0.060), (0.016, -0.036)], legs=0.074, stance=0.016),
    ]
    for k, b in enumerate(plans):
        s_ = 1 if k < 2 else -1                                     # the two on the left look to the right, the two on the right to the left
        M = END @ shift(U[k], PERCH + 0.0095, OUT) @ rot('y', s_ * 76) @ np.diag([b['size'], b['size'], b['size'], 1.0])
        turned_ = END @ rot('y', s_ * 76)
        ways += [*turned_[:3, 0], *turned_[:3, 2], *spot(M, *b['wing']), 2 * b['wing'][0] * b['size'], b['size'] * (b['feathers'][3][0] / plans[0]['feathers'][3][0])]      # to its left, forward, where its left wing hangs, how far apart the two are, and how large
        out = dict(lit_at=(0.05, 0, 0))
        for name, at_ in (('bird', (0, 0, 0)), ('head', b['neck']), ('beak', b['jaw'])):
            room.pivot('%s%d' % (name, k), spot(M, *at_))
        to = lambda name: '%s%d' % (name, k)      # noqa: E731
        room.add('bellhallbell', S.mould(b['body'](), 0.0060, 160), M, to=to('bird'), tone=0.2, soft=True, **out)
        room.add('bellhallbell', S.mould(b['head'](), 0.0042, 190 if k == 1 else 130), M, to=to('head'), tone=0.2, soft=True, **out)
        if b['tail']():
            room.add('bellhallvoice', b['tail'](), M, to=to('bird'), tone=0.1, **out)
        room.add('bellhallvoice', b['gem'](), M, to=to('head'), tone=0.1, **out)
        x, y, z = b['jaw']
        tip = {0: (0, y - 0.004, z + 0.030), 1: (0, y - 0.001, z + 0.082), 2: (0, y + 0.001, z + 0.026), 3: (0, y - 0.024, z + 0.060)}[k]
        room.add('bellhallbell', tube([(0, y, z - 0.008), (0, (y + tip[1]) / 2 + (0.006 if k == 3 else 0), (z + tip[2]) / 2), tip], [0.0062, 0.0042, 0.0010], 4), M, to=to('beak'), tone=0.3, **out)
        room.add('bellhallvoice', tube([(0, y + 0.002, z - 0.010), (0, y + 0.0025, z + 0.4 * (tip[2] - z))], [0.0054, 0.0024], 3, caps=False), M, to=to('beak'), tone=0.1, **out)      # the colour in its mouth
        if b['chin']():
            room.add('bellhallvoice', b['chin'](), M, to=to('beak'), tone=0.1, **out)
        room.add('soot', [ball(0.0034 if k else 0.0040, (s * {0: 0.0205, 1: 0.0125, 2: 0.0275, 3: 0.0180}[k], b['jaw'][1] + {0: 0.009, 1: 0.012, 2: 0.010, 3: 0.007}[k], b['jaw'][2] - {0: 0.006, 1: 0.006, 2: 0.012, 3: 0.012}[k]), 1) for s in (-1, 1)], M, to=to('head'), **out)
        if not k:                                                   # one wing for them all, alike on both its sides: the site turns it, sizes it and lays it eight times
            W_, f = END @ shift(U[0], PERCH, OUT) @ rot('y', 76), b['feathers']
            room.pivot('wing', spot(W_))
            room.add('bellhallvoice', blade(f, 0.006), W_, to='wing', tone=0.1, **out)
            for s in (-1, 1):
                for i, j in ((2, 0), (3, 1), (4, 6)):               # its quills, of bronze
                    room.add('bellhallbell', tube([(s * 0.0035, f[j][1] * 0.6, f[j][0] * 0.6), (s * 0.0040, f[i][1] * 0.94, f[i][0] * 0.94)], [0.0036, 0.0012], 3, caps=False), W_, to='wing', tone=0.3, **out)
        q, leg_ = b['stance'], b['legs']
        room.add('bellhallbell', [tube([(s * q, leg_, -0.004), (s * q, leg_ * 0.45, -0.012), (s * q, 0.004, 0.0)], [0.0075, 0.0042, 0.0045], 4) for s in (-1, 1)] + [tube([(s * q, 0.004, -0.016), (s * q, 0.006, 0.0), (s * q, 0.004, 0.018)], [0.0030, 0.0055, 0.0030], 3) for s in (-1, 1)], M, to=to('bird'), tone=0.3, **out)
    S.LEVEL = level_
    room.spot('birdways', ways)


def nobody():
    """Between the desk and the rack of names, a man nobody has a name for: a museum's scan of a cast (scan.py, ../SOURCES.md), on a pillar of the doors' own stone."""
    x, top, z, gaze = MAN
    M = at(x, 0, z, 180)
    square = lambda rows: loft([[(sx * w, y, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in rows])      # noqa: E731
    room.add('pavon', tkit.bev(square([(0.0, 0.165), (0.085, 0.165)]), 0.005), M, dice=0.17, tone=0.3)
    room.add('pavon', square([(0.085, 0.157), (0.098, 0.158), (0.110, 0.151), (0.122, 0.141), (0.136, 0.137)]), M, tone=0.3)
    room.add('pavon', square([(0.132, 0.131), (top - 0.112, 0.131)]), M, dice=0.17, tone=0.3)
    room.add('pavon', square([(top - 0.116, 0.137), (top - 0.106, 0.139), (top - 0.092, 0.144), (top - 0.078, 0.155), (top - 0.066, 0.162), (top - 0.050, 0.163)]), M, tone=0.3)
    room.add('pavon', tkit.bev(square([(top - 0.050, 0.170), (top, 0.170)]), 0.005), M, dice=0.085, tone=0.3)
    G = at(x, top, z, gaze)
    room.pivot('bust', (x, top, z))
    # The scan's own foot is a fifth of its triangles: a turned one stands in its place, on the same line.
    skin = cast('unnamed-man')
    T = skin.L.reshape(-1, 3)
    high = skin.V[T][:, :, 1]
    up = np.all(high > 0.1085, axis=1) & np.any(high > 0.1140, axis=1)
    room.add('statuary', type(skin)(skin.V, T[up], skin.N.reshape(-1, 3, 3)[up].reshape(-1, 3), skin.K.reshape(-1, 3)[up].ravel(), skin.ramp, skin.finish), G, to='bust')
    foot = [(0.117, 0.0), (0.117, 0.0205), (0.106, 0.0245), (0.074, 0.052), (0.069, 0.065), (0.080, 0.083), (0.095, 0.0885), (0.0965, 0.105), (0.091, 0.1112), (0.0, 0.1112)]
    room.add('statuary', lathe(foot, 32), G @ shift(-0.0122, 0, -0.0243), to='bust', tone=0.62)
    room.close = ['bust']
    room.spot('nameless', frame(M, 0, top - 0.330, 0.1325))
    # The lantern's light, as if there were more of it, on one side of his face.
    room.area(LAMP, (-8.10, 2.70, 127.50), (x, top + 0.40, z), 0.16, 0.16, 1.5 if DAY else 1.1, spread=28)


def names():
    """A name's plate, made once; and the rack where those hang that nobody has."""
    M = at(-8.92, 0, Z1, 180)
    put = put_in(M)
    W, y0, y1 = 0.80, 0.90, 2.42
    put(NUT, block(-W, W, y0, y1, 0.004, 0.022, bevel=0), grain='x', dice=0.085, only=[(0, 0, -1)], tone=0.3, lit_at=(0, 0, -0.010))
    framed(put, NUT, 2 * W, y1 - y0, y0, 0.055, 0.044, k=2)
    put('gilt', [block(-W + 0.022, W - 0.022, y - 0.003, y + 0.003, 0.022, 0.0255, bevel=0) for y in (y0 + 0.022, y1 - 0.022)] + [block(s * (W - 0.022) - 0.003, s * (W - 0.022) + 0.003, y0 + 0.022, y1 - 0.022, 0.022, 0.0255, bevel=0) for s in (-1, 1)], lit_at=(0, 0, -0.02))
    crest = [(-0.62, 0.0), (0.62, 0.0), (0.62, 0.045), (0.44, 0.075), (0.30, 0.085), (0.20, 0.125), (0.0, 0.150), (-0.20, 0.125), (-0.30, 0.085), (-0.44, 0.075), (-0.62, 0.045)]
    put(NUT, prism(crest, 0.004, 0.036, 'z', 0.006), shift(0, y1 + 0.055, 0), grain='x', tone=0.2)
    B = shift(0, y1 + 0.115, 0.036)
    put(BRASS, [facing(lathe([(0.036, 0), (0.038, 0.004), (0.030, 0.010), (0.022, 0.012), (0.010, 0.020), (0, 0.022)], 24))], B)
    room.spot('rackhead', frame(M, 0, 2.245, 0.0232))
    room.spot('rackfoot', frame(M, 0, 1.115, 0.0232))
    for k in range(8):
        x, y = -0.375 + 0.75 * (k % 2), 2.005 - 0.225 * (k // 2)
        put('bellhallblack', block(x - 0.318, x + 0.318, y - 0.078, y + 0.078, 0.022, 0.026, bevel=0), dice=0.16, only=[(0, 0, -1)], lit_at=(0, 0, -0.02), tone=0.3)
        put(BRASS, [block(x - 0.322, x + 0.322, y - 0.088, y - 0.076, 0.022, 0.050, bevel=0.003), block(x - 0.322, x + 0.322, y - 0.088, y - 0.066, 0.046, 0.050, bevel=0.0015), *[block(x + s * 0.316 - 0.007, x + s * 0.316 + 0.007, y - 0.076, y + 0.030, 0.022, 0.048, bevel=0.003) for s in (-1, 1)]])
        room.spot('home%d' % k, frame(M, x, y, 0.0330))
        room.spot('used%d' % k, frame(M, x, y, 0.0268))
    x, y = -0.375, 2.005
    room.pivot('name', spot(M, x, y, 0.0330))
    N = put_in(M @ shift(x, y, 0.0330), to='name', lit_at=(0, 0, -0.03))
    hw, hh, c = 0.298, 0.064, 0.016
    shape = [(-hw, -hh + c), (-hw + c, -hh), (hw - c, -hh), (hw, -hh + c), (hw, hh - c), (hw - c, hh), (-hw + c, hh), (-hw, hh - c)]
    N('bellhallvoice', prism(shape, -0.0045, 0.0045, 'z', 0.0016), tone=0.1)
    N(BRASS, [stud(0.0065, 0.0045, 12).xf(shift(s * 0.281, 0, 0.0045)) for s in (-1, 1)])
    # Over it a shade on two arms, with three wicks under it.
    trough(M, 1.10, 2.80, 0.33, 12)


def trough(M, w, y, out, watts):
    put = put_in(M)
    arc = [(0.052 * math.cos(a), 0.052 * math.sin(a)) for a in np.linspace(math.radians(-8), math.radians(188), 13)]
    put(BRASS, loft([[(x, y + v, out + u) for u, v in arc] + [(x, y + 0.90 * v, out + 0.90 * u) for u, v in arc[::-1]] for x in (-w / 2, -w / 2 + 0.008, w / 2 - 0.008, w / 2)]), grain='x')
    for x in (-0.36 * w, 0.36 * w):
        put(BRASS, [tube(S.curve([(x, y - 0.10, 0.008), (x, y + 0.02, 0.06), (x, y + 0.085, out * 0.55), (x, y + 0.050, out)], 5), 0.0072, 8), facing(lathe([(0.030, 0), (0.031, 0.005), (0.022, 0.009), (0, 0.012)], 20)).xf(shift(x, y - 0.10, 0.0))])
    room.area(LAMP, spot(M, 0, y - 0.01, out), spot(M, 0, y - 0.95, 0.03), w * 0.94, 0.06, watts * (0.52 if DAY else 0.46))


def hooks():
    """Five hooks down a board, each with what it is for; one ring, that hangs on whichever was last."""
    M = at(-8.70, 0, Z0, 0)
    put = put_in(M)
    W, y0, y1 = 0.60, 0.90, 2.42
    put('bellhallblack', block(-W, W, y0, y1, 0.004, 0.020, bevel=0), grain='x', dice=0.13, only=[(0, 0, 1)], tone=0.3)
    framed(put, ASH, 2 * W, y1 - y0, y0, 0.050, 0.040, k=5)
    room.spot('hookhead', frame(M, 0, 2.275, 0.0212))
    for k in range(5):
        y = 2.030 - 0.235 * k
        put('gilt', block(-W + 0.03, W - 0.03, y - 0.118, y - 0.1155, 0.020, 0.0225, bevel=0), lit_at=(0, 0, 0.02))
        H = shift(-0.475, y, 0.020)
        put(BRASS, [prism([(-0.020, -0.052), (0.0, -0.062), (0.020, -0.052), (0.024, 0.0), (0.020, 0.052), (0.0, 0.062), (-0.020, 0.052), (-0.024, 0.0)], 0, 0.005, 'z', 0.0014), tube(S.curve([(0, 0.022, 0.004), (0, 0.020, 0.028), (0, -0.018, 0.040), (0, -0.030, 0.062), (0, -0.012, 0.080), (0, 0.010, 0.080)], 4), [0.0078] * 19 + [0.0072, 0.0068], 9), geo(ball(0.0112, (0, 0.016, 0.080), 2)), *[stud(0.0048, 0.003, 8).xf(shift(0, s * 0.044, 0.005)) for s in (-1, 1)]], H)
        room.spot('hook%d' % k, frame(M, 0.115, y, 0.0212))
        room.spot('hang%d' % k, spot(M @ H, 0, -0.012, 0.062))
    room.pivot('ring', spot(M, -0.475, 2.018, 0.082))
    R = put_in(M @ shift(-0.475, 2.018, 0.082), to='ring', lit_at=(0, 0, 0.04))
    R('bellhallvoice', geo(turn(ring(0.036, 0.0058, 40, 9), 'x', 90)).xf(shift(0, -0.024, 0)), tone=0.1)
    R('bellhallwool', [loft([[(sx * (0.004 + 0.016 * t) + a * 0.009, -0.060 - 0.105 * t + 0.004 * a * sx, 0.003 * math.sin(5 * t + sx) + b * 0.0014) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in np.linspace(0, 1, 7)]) for sx in (-1, 1)], tone=0.1)
    R('bellhallwool', geo(ball(0.0125, (0, -0.060, 0), 2, (1.0, 0.8, 0.8))), tone=0.1)
    trough(M, 0.86, 2.80, 0.33, 10)


BENCH = -6.90


def cutter():
    """The bench where a ring is cut out of something longer: a comb of brass pins, each as high as the sound was loud, a rule of thirty seconds before it, and over it
    two blades on a rail. The pins are the site's."""
    M = at(BENCH, 0, Z0, 0)
    put = put_in(M)
    W, D, T = 0.95, 0.47, 0.88
    put(ASH, block(-W, W, T - 0.040, T, 0.0, D, bevel=0.010), grain='x', dice=0.15, tone=0.2)
    put(ASH, block(-W + 0.05, W - 0.05, T - 0.165, T - 0.040, 0.0, D - 0.045, bevel=0.004), grain='x', dice=0.35, tone=0.35)
    for x in (-W + 0.09, W - 0.09):
        leg(put, x, D - 0.095, T - 0.165, 0.038, ASH)
        put(ASH, block(x - 0.030, x + 0.030, 0, T - 0.165, 0.004, 0.050, bevel=0.005), tone=0.8, dice=0.4)
        put(ASH, block(x - 0.020, x + 0.020, 0.14, 0.19, 0.05, D - 0.10, bevel=0.006), grain='z', tone=0.3)
    put(ASH, block(-W + 0.06, W - 0.06, 0.19, 0.215, 0.03, D - 0.05, bevel=0.005), grain='x', dice=0.3, tone=0.1)
    for k, x in enumerate((-0.44, 0.44)):
        put(NUT, block(x - 0.36, x + 0.36, T - 0.152, T - 0.055, D - 0.045, D - 0.030, bevel=0.005), grain='x', dice=0.3, tone=0.1 + 0.2 * k)
        put(BRASS, facing(lathe([(0.016, 0), (0.017, 0.004), (0.007, 0.008), (0.006, 0.016), (0.014, 0.026), (0.013, 0.034), (0, 0.038)], 20)).xf(shift(x, T - 0.103, D - 0.030)))
    # The box the comb stands in, its plate, the rule.
    by, bz0, bz1, bw = T + 0.085, 0.085, 0.315, 0.86
    put(NUT, block(-bw, bw, T + 0.004, by, bz0, bz1, bevel=0.008), grain='x', dice=0.14, tone=0.15)
    put(NUT, block(-bw - 0.014, bw + 0.014, T, T + 0.018, bz0 - 0.014, bz1 + 0.014, bevel=0.006), grain='x', dice=0.3, tone=0.2)
    put('bellhallblack', block(-bw + 0.018, bw - 0.018, by, by + 0.003, bz0 + 0.018, bz1 - 0.018, bevel=0), dice=0.10, only=[(0, 1, 0)])
    put(BRASS, [block(-bw + 0.012, bw - 0.012, by, by + 0.0045, z - 0.004, z + 0.004, bevel=0.001) for z in (bz0 + 0.016, bz1 - 0.016)] + [block(s * (bw - 0.016) - 0.004, s * (bw - 0.016) + 0.004, by, by + 0.0045, bz0 + 0.012, bz1 - 0.012, bevel=0.001) for s in (-1, 1)])
    room.spot('comb', (*spot(M, 0, by + 0.003, 0.200), 0.80))
    A = shift(0, T + 0.0460, bz1 + 0.017) @ rot('x', 38)
    put('bellhallenamel', block(-bw, bw, 0.0, 0.004, 0.0, 0.066, bevel=0.0012), A, dice=0.10, tone=0.4, only=None)
    room.spot('rule', frame(M @ A @ rot('x', -90), 0, -0.033, 0.0052))
    # One pin, as long as the highest stands out.
    room.pivot('pin', spot(M, 0, by, 0.200))
    put('bellhallbrass', lathe([(0.0062, -0.235), (0.0062, -0.012), (0.0056, -0.005), (0.0036, -0.0012), (0, 0.0)], 12), shift(0, by, 0.200), to='pin', lit_at=(0, 0.24, 0), tone=0.4)
    room.pivot('pinlit', spot(M, 0, by, 0.200))
    # The rail, and the two that ride it.
    ry, rz = T + 0.470, 0.200
    for s in (-1, 1):
        put(BRASS, [lathe([(0.030, T), (0.031, T + 0.008), (0.018, T + 0.018), (0.010, T + 0.030), (0.0092, ry - 0.030), (0.016, ry - 0.022), (0.016, ry + 0.022), (0.010, ry + 0.030), (0.013, ry + 0.044), (0, ry + 0.056)], 18)], shift(s * 0.905, 0, rz))
    put('iron', geo(turn(cylinder(0.0105, 1.80, (0, 0, 0), 16), 'z', 90)).xf(shift(0, ry, rz)), dice=0.45)
    for k in (0, 1):
        name = 'blade%d' % k
        room.pivot(name, spot(M, 0, ry, rz))
        b = put_in(M @ shift(0, ry, rz), to=name, lit_at=(0, 0.02, 0.05))
        b(BRASS, [block(-0.028, 0.028, -0.032, 0.030, -0.026, 0.026, bevel=0.005), geo(turn(lathe([(0.0125, -0.036), (0.0190, -0.036), (0.0190, -0.028), (0.0125, -0.028)], 20), 'z', 90)), geo(turn(lathe([(0.0125, 0.028), (0.0190, 0.028), (0.0190, 0.036), (0.0125, 0.036)], 20), 'z', 90)), facing(lathe([(0.010, 0.026), (0.010, 0.034), (0.0065, 0.036), (0.0065, 0.044), (0, 0.045)], 14))])
        b('bellhallblack', lathe([(0.007, 0.030), (0.007, 0.052), (0.0100, 0.057), (0.0150, 0.066), (0.0190, 0.077), (0.0208, 0.088), (0.0200, 0.098), (0.0165, 0.107), (0.0100, 0.1135), (0.0040, 0.1158), (0, 0.116)], 28), tone=0.3, soft=True)
        name = 'edge%d' % k
        room.pivot(name, spot(M, 0, ry, rz))
        e = put_in(M @ shift(0, ry, rz), to=name, lit_at=(0, 0.02, 0.05))
        b(BRASS, [block(-0.017, 0.017, -0.016, 0.014, -0.059, 0.059, bevel=0.003)])                                          # what its two uprights slide in
        e(BRASS, [*[block(-0.009, 0.009, -0.120, 0.176, *sorted((s * 0.038, s * 0.052)), bevel=0.002) for s in (-1, 1)], *[geo(lathe([(0.0060, 0.174), (0.0105, 0.180), (0.0098, 0.188), (0.0050, 0.193), (0, 0.194)], 14)).xf(shift(0, 0, s * 0.045)) for s in (-1, 1)], block(-0.011, 0.011, -0.150, -0.112, -0.084, 0.084, bevel=0.003)])
        e('ironworn', loft([[(-0.0032, -0.150, -0.080), (0.0032, -0.150, -0.080), (0.0032, -0.150, 0.080), (-0.0032, -0.150, 0.080)], [(-0.0032, -0.200, -0.080), (0.0032, -0.200, -0.080), (0.0032, -0.214, 0.080), (-0.0032, -0.214, 0.080)], [(-0.0003, -0.216, -0.080), (0.0003, -0.216, -0.080), (0.0003, -0.230, 0.080), (-0.0003, -0.230, 0.080)]]))
    # Its board: what is being cut, in words, and a lamp with a round reflector to work by.
    put('bellhallblack', block(-0.80, 0.80, 1.52, 2.36, 0.004, 0.018, bevel=0), grain='x', dice=0.15, only=[(0, 0, 1)], tone=0.4)
    framed(put, ASH, 1.60, 0.84, 1.52, 0.046, 0.036, k=8)
    room.spot('cuthead', frame(M, 0, 2.235, 0.0192))
    room.spot('cutsay', frame(M, 0, 1.840, 0.0192))
    trough(M, 1.20, 2.74, 0.33, 14 if DAY else 26)
    # What lies about on it: a clip on a stand, wads of felt, an oil can, shavings of brass; under it reels in a crate.
    J = shift(0.905 - 0.03, T, 0.405)
    put('copper', lathe([(0, 0), (0.030, 0), (0.032, 0.004), (0.031, 0.040), (0.020, 0.054), (0.007, 0.060), (0.0060, 0.066), (0.0040, 0.105), (0.0028, 0.106), (0, 0.106)], 24), J)
    put('copper', tube([(0.030, 0.036, 0), (0.052, 0.034, 0), (0.052, 0.012, 0), (0.031, 0.008, 0)], 0.0032, 7), J)
    for k, (x, z, r) in enumerate(((-0.86, 0.405, 0.028), (-0.80, 0.425, 0.022))):
        put('bellhallwool', lathe([(0, 0), (r, 0), (r + 0.002, 0.004), (r + 0.002, 0.010), (r, 0.014), (0, 0.014)], 22), shift(x, T, z), tone=0.86 - 0.04 * k)
    q = rng('reels')
    for k in range(4):
        x = -0.62 + 0.36 * k + 0.03 * q.random()
        r = 0.115 - 0.012 * (k % 2)
        R = shift(x, 0.215 + r, 0.24) @ rot('y', 10 * (q.random() - 0.5))
        put(NUT, [facing(lathe([(0.012, -0.056), (r, -0.056), (r, -0.046), (0.030, -0.046)], 30)), facing(lathe([(0.030, 0.046), (r, 0.046), (r, 0.056), (0.012, 0.056)], 30))], R, tone=0.2 + 0.15 * k)
        put('paper', facing(lathe([(r - 0.022 - 0.012 * (k % 3), -0.046), (r - 0.020 - 0.012 * (k % 3), 0.0), (r - 0.022 - 0.012 * (k % 3), 0.046)], 30)), R, tone=0.6)


def porter():
    """The porter's desk: his book open on the slope, a lamp of amber glass, four keys nobody can tell apart either; after hours an owl keeps it."""
    M = at(-6.70, 0, Z1, 180)
    put = put_in(M)
    W, D, T = 0.70, 0.50, 0.92
    for s in (-1, 1):
        put(NUT, prism([(0, 0), (D - 0.03, 0), (D - 0.03, T - 0.045), (D, T), (0.10, T + 0.115), (0, T + 0.115)], *sorted((s * W, s * (W - 0.032))), 'x', bevel=0.004), grain='y', tone=0.75, dice=0.4)
    put(NUT, block(-W + 0.032, W - 0.032, 0.07, T - 0.05, D - 0.066, D - 0.050, bevel=0), grain='x', dice=0.4, only=[(0, 0, -1)], tone=0.2)
    put('bellhallblack', block(-W + 0.032, W - 0.032, 0, 0.07, 0, D - 0.09, bevel=0))
    for k in range(3):
        a = -W + 0.055 + (2 * W - 0.11) * k / 3
        b = a + (2 * W - 0.11) / 3 - 0.024
        lie = join(block(a, b, 0.12, 0.185, D - 0.052, D - 0.034, bevel=0.003), block(a, b, 0.755, 0.82, D - 0.052, D - 0.034, bevel=0.003))
        stand = join(block(a, a + 0.065, 0.185, 0.755, D - 0.052, D - 0.034, bevel=0.003), block(b - 0.065, b, 0.185, 0.755, D - 0.052, D - 0.034, bevel=0.003))
        put(NUT, lie, grain='x', tone=level(k + 2))
        put(NUT, stand, grain='y', tone=upright(k + 2))
        put('bellhalldoor', raised(a + 0.066, b - 0.066, 0.186, 0.754, D - 0.050, 0.014, 0.034), tone=0.6)
        put(BRASS, facing(lathe([(0.015, 0), (0.007, 0.006), (0.0065, 0.014), (0.0135, 0.024), (0.0110, 0.033), (0, 0.036)], 12)).xf(shift(b - 0.032, 0.50, D - 0.034)))
        if k < 2:
            put(NUT, block(b - 0.002, b + 0.026, 0.10, 0.84, D - 0.050, D - 0.040, bevel=0), grain='y', tone=0.7, only=[(0, 0, -1)])
    put(NUT, block(-W - 0.012, W + 0.012, T + 0.100, T + 0.126, 0, 0.115, bevel=0.006), grain='x', dice=0.3, tone=0.2)
    tilt = math.degrees(math.atan2(0.118, D - 0.10))
    A = shift(0, T + 0.004, D + 0.014) @ rot('x', tilt)
    long = 0.425
    put(NUT, block(-W - 0.012, W + 0.012, -0.024, 0.0, -long, 0.0, bevel=0.007), A, grain='x', dice=0.15, tone=0.25)
    put('felt', block(-0.44, 0.44, 0.0, 0.002, -long + 0.030, -0.036, bevel=0), A, dice=0.10, only=[tuple((M @ A)[:3, 1])], tone=0.6, lit_at=(0, 0.030, 0))
    put(BRASS, [block(-0.46, 0.46, 0.0, 0.016, -0.028, -0.018, bevel=0.003)], A)
    # The book, its leaves fanned a little on either side; one that turns.
    B = A @ shift(0, 0.002, -0.215)
    put('cloth', block(-0.262, 0.262, 0.0, 0.007, -0.172, 0.172, bevel=0.003), B, tone=0.4)
    for s in (-1, 1):
        edge = [(s * u, v) for u, v in ((0.0, 0.010), (0.012, 0.024), (0.040, 0.031), (0.110, 0.029), (0.200, 0.022), (0.246, 0.017))]
        rows = []
        for z in (-0.160, 0.160):
            rows.append([(x, y, z) for x, y in edge] + [(edge[-1][0], 0.007, z), (0.0, 0.007, z)])
        put('paper', loft(rows if s > 0 else rows[::-1]), B, tone=0.7, dice=0.10, lit_at=(0, 0.05, 0))
    room.pivot('leaf', spot(M @ B, 0, 0.012, 0))
    lay_ = lambda x: float(np.interp(x, [0.0, 0.012, 0.040, 0.110, 0.200, 0.246], [0.010, 0.024, 0.031, 0.029, 0.022, 0.017]))      # bellhall.js lies()
    put('paper', loft([[(x, lay_(x) - 0.012 + e, z) for z, e in ((-0.158, 0.0032), (0.158, 0.0032), (0.158, 0.0022), (-0.158, 0.0022))] for x in np.linspace(0.004, 0.243, 11)]), B @ shift(0, 0.012, 0), to='leaf', tone=0.72, lit_at=(-0.55, 0.25, 0))
    room.spot('spine', spot(M @ B))
    room.spot('leafway', (*[float(v) for v in (M @ B)[:3, 2]], *[float(v) for v in (M @ B)[:3, 0]], *[float(v) for v in (M @ B)[:3, 1]]))
    put('cloth', tube(S.curve([(0.0, 0.026, -0.15), (0.004, 0.034, 0.0), (0.0, 0.026, 0.155), (0.012, 0.012, 0.185), (0.020, 0.010, 0.215)], 4), 0.0028, 5), B, tone=0.2)
    # The lamp.
    G = M @ shift(-0.545, T + 0.126, 0.062)
    room.add(BRASS, [lathe([(0, 0), (0.052, 0), (0.054, 0.008), (0.040, 0.016), (0.018, 0.024), (0.010, 0.044), (0.016, 0.060), (0.010, 0.074), (0.0085, 0.200), (0.024, 0.212), (0.044, 0.226), (0.046, 0.236), (0.040, 0.236)], 28)], G)
    room.add('bellhallvoice', lathe([(0, 0.235), *[(0.083 * math.sin(a), 0.312 - 0.083 * math.cos(a)) for a in np.linspace(0.42, 2.76, 13)], (0.027, 0.398), (0.026, 0.408), (0.030, 0.416), (0, 0.415)], 30), G, ghost=True, tone=LIT_GLASS, soft=True)
    room.add(BRASS, geo(ring(0.030, 0.0030, 26, 6)).xf(shift(0, 0.416, 0)), G)
    room.point(LAMP, spot(G, 0, 0.30, 0.10), 15 if DAY else 34, 0.06)
    # Inkwell, quill, a stick of wax, his spectacles.
    I = M @ shift(0.585, T + 0.126, 0.058)
    room.add('domus-blue', lathe([(0, 0), (0.034, 0), (0.037, 0.005), (0.036, 0.028), (0.022, 0.040), (0.015, 0.043), (0.015, 0.050), (0.0108, 0.050), (0.0108, 0.040), (0, 0.038)], 24), I)
    spine = S.curve([(0.0, 0.030, 0.0), (0.012, 0.12, 0.004), (0.036, 0.21, 0.008), (0.078, 0.30, 0.008)], 5)
    room.add('horn', tube(spine, [0.0027 * (1 - 0.7 * k / len(spine)) for k in range(len(spine))], 6), I)
    vane = []
    for k, p in enumerate(spine):
        t = k / (len(spine) - 1)
        w = 0.0008 if t < 0.28 else 0.023 * math.sin(math.pi * min(1.0, (t - 0.28) / 0.74)) ** 0.6 + 0.0008
        vane.append([(p[0] - w, p[1] + 0.35 * w, p[2] + 0.0030), (p[0], p[1], p[2] + 0.0042), (p[0] + 0.72 * w, p[1] + 0.5 * w, p[2] + 0.0030), (p[0], p[1], p[2] - 0.0030)])
    room.add('bellhallenamel', loft(vane), I, soft=True)
    P = M @ A @ place(0.50, 0.004, -0.13, -24)
    room.add(BRASS, [*[geo(ring(0.0235, 0.0020, 20, 4)).xf(shift(s * 0.032, 0.003, 0)) for s in (-1, 1)], tube([(-0.0085, 0.003, -0.004), (0, 0.010, -0.008), (0.0085, 0.003, -0.004)], 0.0018, 6), *[tube([(s * 0.0555, 0.003, 0), (s * 0.057, 0.006, -0.040), (s * 0.050, 0.002, -0.095)], 0.0016, 6) for s in (-1, 1)]], P)
    # Four keys on four hooks, east of the desk: over it is a piece of an old wall (bellhall.js OLD).
    beside = -1.12
    K = shift(beside, 1.86, 0)
    put(NUT, block(-0.41, 0.41, -0.075, 0.075, 0.0, 0.024, bevel=0.008), K, grain='x', dice=0.2, tone=0.3)
    for k in range(4):
        x = -0.30 + 0.20 * k
        put(BRASS, [tube([(x, 0.012, 0.022), (x, 0.004, 0.045), (x, 0.018, 0.056)], 0.0048, 7), facing(lathe([(0.013, 0), (0.0135, 0.003), (0, 0.006)], 14)).xf(shift(x, 0.012, 0.023))], K)
        key = shift(x, -0.030, 0.044) @ rot('z', 3 * math.sin(3 * k))
        put('ironworn', [geo(turn(ring(0.026, 0.0055, 16, 5), 'x', 90)), geo(cylinder(0.0055, 0.120, (0, -0.090, 0), 7)), geo(ring(0.0072, 0.0030, 10, 4)).xf(shift(0, -0.036, 0)), block(0.0, 0.032, -0.147, -0.134, -0.0035, 0.0035, bevel=0.0012), block(0.0, 0.026, -0.124, -0.112, -0.0035, 0.0035, bevel=0.0012), block(0.024, 0.032, -0.147, -0.128, -0.0035, 0.0035, bevel=0.0012)], K @ key, lit_at=(0, 0, -0.03))
    for k in range(4):
        room.spot('key%d' % k, frame(M, beside - 0.30 + 0.20 * k, 1.910, 0.0252))
    room.spot('piece', frame(at(PIECE[0], 0, Z1, 180), 0, PIECE[1], 0.004))
    if not DAY:
        owl(M @ shift(0.36, T + 0.126, 0.060) @ rot('y', -16))


def owl(M):
    """After hours the porter is an owl, who hears everything."""
    f = S.blend(0.030, S.ell((0, 0.120, 0), (0.078, 0.108, 0.070)), S.ell((0, 0.250, 0.006), (0.076, 0.062, 0.062)))
    f = S.blend(0.012, f, S.both(S.path([(0.040, 0.292, 0.004), (0.060, 0.326, -0.002), (0.066, 0.350, -0.006)], [0.018, 0.010, 0.002])))
    f = S.blend(0.010, f, S.both(S.ell((0.072, 0.125, -0.010), (0.022, 0.085, 0.056), (6, 0, 6))))
    f = S.carve(f, S.both(S.ell((0.031, 0.252, 0.070), (0.027, 0.027, 0.016))), 0.010)
    level_, S.LEVEL = S.LEVEL, 1.0
    room.add('bellhallfur', S.mould(f, 0.0060, 1520, None, 'skin', lambda P: np.clip(0.32 + 0.55 * np.clip(P[:, 2] / 0.06, 0, 1) - 0.3 * (np.abs(P[:, 0]) > 0.070), 0, 1)), M, soft=True)
    S.LEVEL = level_
    for s in (-1, 1):
        room.add('bellhallfur', geo(ball(0.0185, (s * 0.031, 0.252, 0.054), 2)), M, soft=True, tone=0.5)      # iris and pupil are its paint's
        room.add('leather', [tube([(s * 0.026 + 0.010 * j, 0.016, 0.030), (s * 0.026 + 0.013 * j, 0.011, 0.045), (s * 0.026 + 0.016 * j, 0.004, 0.056)], [0.0075, 0.0065, 0.0025], 7) for j in (-1, 0, 1)], M, tone=0.4)
    room.add('horn', loft([[(q * math.cos(a), 0.236 - 0.030 * t + 0.8 * q * math.sin(a), 0.064 + 0.020 * math.sin(2.2 * t)) for a in (TAU * k / 10 for k in range(10))] for t, q in ((0.0, 0.0105), (0.5, 0.0080), (1.0, 0.0010))]), M, tone=0.3)


def pegs():
    """Beside the doors: four hats, and four pairs of boots under the bench. The boots are one pair here: the site lays it four times, each in a height and a colour of its own."""
    M = at(-10.82, 0, Z1, 180)
    put = put_in(M)
    W, D = 0.62, 0.34
    put(NUT, block(-W, W, 0.400, 0.436, 0.012, D, bevel=0.009), grain='x', dice=0.16, tone=0.25)
    for s in (-1, 1):
        put(NUT, prism([(0.03, 0), (D - 0.03, 0), (D - 0.055, 0.10), (D - 0.080, 0.22), (D - 0.040, 0.400), (0.03, 0.400)], *sorted((s * (W - 0.045), s * (W - 0.080))), 'x', bevel=0.006), grain='y', tone=0.8)
    put(NUT, block(-W + 0.08, W - 0.08, 0.300, 0.400, D - 0.075, D - 0.055, bevel=0.004), grain='x', tone=0.15, dice=0.4)
    put(NUT, block(-0.28 - 0.56, -0.28 + 0.56, 1.66, 1.77, 0.0, 0.026, bevel=0.008), grain='x', dice=0.2, tone=0.3)      # in the middle of its bay, between two vines
    for x in (-0.680, -0.425, -0.165, 0.115):
        put(NUT, facing(lathe([(0.016, 0.0), (0.012, 0.010), (0.010, 0.040), (0.017, 0.052), (0.014, 0.060), (0, 0.063)], 14)), shift(x, 1.715, 0.024) @ rot('x', -12), tone=0.7)
    # The four who live here are not alike, whatever their doors are: a sun hat, a broad felt one, a tall cap, a round one with a turned-up edge.
    kinds = (('rope', [(0, 0.074), (0.040, 0.072), (0.070, 0.060), (0.083, 0.034), (0.086, 0.010), (0.100, 0.002), (0.128, -0.004), (0.150, -0.016), (0.153, -0.020), (0.149, -0.022), (0.126, -0.010), (0.090, -0.004), (0, -0.003)], 'domus-red', 0.0),
             ('cloth', [(0, 0.196), (0.006, 0.195), (0.012, 0.190), (0.022, 0.172), (0.044, 0.120), (0.068, 0.060), (0.082, 0.020), (0.090, 0.000), (0.092, -0.006), (0.086, -0.008), (0, -0.006)], None, 1.0),
             ('bellhallfelt', [(0, 0.062), (0.050, 0.060), (0.078, 0.048), (0.086, 0.026), (0.088, 0.006), (0.106, 0.000), (0.136, 0.006), (0.152, 0.016), (0.154, 0.011), (0.134, 0.000), (0.100, -0.006), (0, -0.005)], 'leather', 0.0),
             ('domus-moss', [(0, 0.084), (0.030, 0.082), (0.058, 0.072), (0.076, 0.052), (0.084, 0.026), (0.086, 0.006), (0.100, 0.001), (0.114, 0.008), (0.122, 0.020), (0.125, 0.017), (0.117, 0.002), (0.102, -0.006), (0, -0.005)], 'domus-cream', 0.0))
    for k, (mat, outline, band, tall) in enumerate(kinds):
        x = (-0.680, -0.425, -0.165, 0.115)[k]
        H = M @ shift(x, 1.700, 0.120 if tall else 0.092) @ rot('z', (4, 5, -7, -3)[k]) @ rot('x', 74 if not tall else 5) @ shift(0, -0.030 if not tall else -0.150, 0.030 if not tall else 0.0)
        room.add(mat, lathe(outline, 28), H, tone=0.4, lit_at=(0, 0, -0.04), soft=True)
        if band:
            room.add(band, lathe([(0.0872, 0.006), (0.0905, 0.008), (0.0890, 0.024), (0.0850, 0.027)], 34), H, lit_at=(0, 0, -0.03), tone=0.3, soft=True)
        else:
            room.add('leather', geo(ring(0.0895, 0.0062, 34, 6)).xf(shift(0, 0.003, 0)), H, lit_at=(0, -0.02, -0.05), tone=0.3)
    x = -0.15
    # A pair of boots.
    room.pivot('boots', spot(M, x, 0.0, 0.200))
    for s in (-1, 1):
        B = M @ shift(x + s * 0.052, 0, 0.170) @ rot('y', s * 5)
        up = [(0.0, 0.040, 0.118, 0.010), (0.022, 0.041, 0.120, 0.012), (0.045, 0.039, 0.112, 0.006), (0.075, 0.035, 0.082, -0.016), (0.105, 0.033, 0.055, -0.036), (0.150, 0.034, 0.046, -0.044), (0.205, 0.039, 0.050, -0.046), (0.232, 0.040, 0.051, -0.046)]
        room.add('domus-coat', loft([[(a * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)) * (1 - 0.16 * (math.sin(t) < 0)), y + 0.010, c + b * math.copysign(abs(math.sin(t)) ** 0.85, math.sin(t))) for t in (TAU * i / 18 for i in range(18))] for y, a, b, c in up]), B, to='boots', tone=0.35)
        room.add('soot', loft([[(a * math.cos(t), y, c + b * math.sin(t)) for t in (TAU * i / 18 for i in range(18))] for y, a, b, c in ((0.0, 0.042, 0.121, 0.010), (0.010, 0.044, 0.124, 0.010), (0.012, 0.040, 0.118, 0.010))]), B, to='boots')
        room.add('soot', lathe([(0, 0.2425), (0.036, 0.2425)], 16), B @ shift(0, 0, -0.046) @ np.diag([1, 1, 1.28, 1]), to='boots')
        room.add('horn', [tube([(-0.020 + 0.040 * (j % 2), 0.085 + 0.017 * j, 0.052 - 0.020 * j + 0.004), (0.020 - 0.040 * (j % 2), 0.093 + 0.017 * j, 0.044 - 0.018 * j + 0.004)], 0.0024, 5) for j in range(5)], B, to='boots', tone=0.2)
    # Who sleeps there.
    C = M @ place(0.27, 0.436, 0.175, 200)
    room.add('cloth' if DAY else 'rubro', loft([[(0.225 * k * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), y, 0.158 * k * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) for a in (TAU * i / 40 for i in range(40))] for y, k in ((0.0, 0.92), (0.010, 1.0), (0.030, 1.0), (0.043, 0.93), (0.047, 0.78), (0.040, 0.4), (0.038, 0.02))]), C, soft=True)
    if DAY:
        cat(C @ shift(0, 0.036, 0))
    else:
        dragonet(C @ shift(0, 0.036, 0))


def cat(M):
    """A ginger cat curled on its cushion, nose on tail."""
    line = [(0.118 * math.cos(a), 0.052 + 0.004 * math.sin(a), 0.080 * math.sin(a)) for a in np.linspace(-0.6, 3.9, 14)]
    body = S.path(line, S.along([0.040, 0.054, 0.060, 0.058, 0.050, 0.040], 14))
    tail = S.path(S.curve([(0.10, 0.030, -0.075), (0.150, 0.026, -0.020), (0.150, 0.026, 0.055), (0.085, 0.026, 0.112), (0.010, 0.028, 0.118)], 4), S.along([0.024, 0.020, 0.018, 0.015, 0.009], 17))
    head = S.blend(0.012, S.ell((-0.052, 0.082, -0.066), (0.044, 0.036, 0.040)), S.ell((-0.020, 0.070, -0.086), (0.022, 0.017, 0.019)))
    head = S.blend(0.006, head, S.path([(-0.080, 0.108, -0.052), (-0.092, 0.136, -0.048)], [0.017, 0.002]), S.path([(-0.044, 0.110, -0.092), (-0.040, 0.140, -0.102)], [0.017, 0.002]))
    f = S.blend(0.012, S.blend(0.022, body, S.ell((0.0, 0.040, 0.0), (0.070, 0.030, 0.050)), head), tail)
    level_, S.LEVEL = S.LEVEL, 1.0
    room.add('bellhallfur', S.mould(f, 0.0055, 3600, None, 'skin', lambda P: np.clip(0.66 + 0.34 * np.tanh(2.4 * np.sin(38 * np.arctan2(P[:, 2], P[:, 0]) / 2.0 + 30 * P[:, 1]) - 0.5) * np.clip((P[:, 1] - 0.040) / 0.025, 0, 1), 0, 1)), M, soft=True)
    S.LEVEL = level_
    room.add('soot', [tube([(-0.034, 0.090, -0.103), (-0.026, 0.0875, -0.1025), (-0.019, 0.090, -0.098)], 0.0014, 5), geo(ball(0.0042, (0.0005, 0.073, -0.092), 1))], M)


def dragonet(M):
    """After hours a small dragon has the cushion: curled as the cat was, a wing folded on its back, its chin on its own tail."""
    f_, v_ = np.array([0.890, -0.262, -0.374]), np.array([-0.387, 0.0, -0.922])      # which way its nose points, and its left side, which is the hall's
    skull = np.array([-0.054, 0.082, -0.082])
    head_ = lambda f=0.0, v=0.0, up=0.0: tuple(skull + f * f_ + v * v_ + np.array([0, up, 0]))
    body = S.path([(0.112 * math.cos(a), 0.050 + 0.004 * math.sin(a), 0.076 * math.sin(a)) for a in np.linspace(-0.5, 3.75, 14)], S.along([0.034, 0.050, 0.056, 0.053, 0.046, 0.036], 14))
    neck = S.path(S.curve([(-0.094, 0.056, -0.036), (-0.092, 0.080, -0.060), head_(-0.012)], 4), S.along([0.036, 0.029, 0.024], 9))
    tail_ = S.curve([(0.094, 0.034, -0.048), (0.130, 0.026, -0.074), (0.108, 0.022, -0.112), (0.040, 0.020, -0.130), (-0.040, 0.020, -0.134), (-0.104, 0.020, -0.116)], 4)
    tail = S.blend(0.005, S.path(tail_, S.along([0.028, 0.023, 0.019, 0.015, 0.011, 0.0065], len(tail_))), S.ell((-0.122, 0.021, -0.105), (0.024, 0.0055, 0.0125), (0, 32, 0)))
    head = S.blend(0.010, S.ell(tuple(skull), (0.033, 0.0265, 0.030)), S.path([head_(0.018, 0, -0.003), head_(0.046, 0, -0.004), head_(0.066, 0, -0.002)], [0.0195, 0.0145, 0.0115]), S.path([head_(0.0, 0, -0.012), head_(0.056, 0, -0.012)], [0.018, 0.0085]))
    head = S.blend(0.004, head, *[S.ell(head_(0.066, s * 0.0070, 0.0075), (0.0052, 0.0042, 0.0052)) for s in (-1, 1)], *[S.path([head_(-0.006, s * 0.022, 0.0185), head_(0.014, s * 0.0205, 0.0165), head_(0.028, s * 0.013, 0.0095)], [0.0052, 0.0062, 0.0030]) for s in (-1, 1)], *[S.ell(head_(0.013, s * 0.0235, 0.0055), (0.0095, 0.0080, 0.0080)) for s in (-1, 1)], *[S.path([head_(-0.014, s * 0.024, 0.000), head_(-0.034, s * 0.036, 0.006), head_(-0.054, s * 0.040, 0.014)], [0.0085, 0.0070, 0.0012]) for s in (-1, 1)])
    ribs = [S.curve([(-0.046, 0.116, 0.006), (0.006 + 0.020 * k, 0.133 - 0.004 * k, -0.026 + 0.034 * k), (0.108 - 0.006 * k * k, 0.098 - 0.010 * k, -0.046 + 0.048 * k)], 4) for k in range(3)]
    wing = S.blend(0.007, S.ell((0.030, 0.112, 0.012), (0.080, 0.0110, 0.054), (4, 6, -14)), *[S.path(r, S.along([0.0095, 0.0068, 0.0020], 9)) for r in ribs])
    ridge = [S.path([(0.112 * math.cos(a), 0.094, 0.076 * math.sin(a)), (0.120 * math.cos(a) - 0.006 * math.sin(a), 0.122 - 0.004 * abs(k - 3), 0.082 * math.sin(a) + 0.006 * math.cos(a))], [0.0095, 0.0010]) for k, a in enumerate(np.linspace(1.15, 3.45, 7))]
    f = S.blend(0.005, S.blend(0.010, S.blend(0.018, body, S.ell((0.0, 0.040, 0.0), (0.070, 0.030, 0.050)), neck), tail, wing), head, *ridge)
    level_, S.LEVEL = S.LEVEL, 1.0
    room.add('bellhallfur', S.mould(f, 0.0050, 2700, None, 'skin', lambda P: np.where((wing.d(P) < 0.0016) & (P[:, 1] > 0.078), 0.95, np.clip(0.02 + 6.0 * (P[:, 1] - 0.022), 0, 0.62)), dear=lambda P: np.clip(1.4 - np.linalg.norm(P - np.array(head_(0.02)), axis=1) / 0.05, 0, 1)), M, soft=True)
    S.LEVEL = level_
    for s in (-1, 1):
        room.add('horn', tube(S.curve([head_(-0.016, s * 0.014, 0.018), head_(-0.040, s * 0.020, 0.030), head_(-0.072, s * 0.021, 0.026)], 4), S.along([0.0072, 0.0052, 0.0010], 9), 9), M, tone=0.5)
        room.add('soot', tube([head_(0.0045, s * 0.0318, 0.0050), head_(0.0130, s * 0.0322, 0.0015), head_(0.0215, s * 0.0300, 0.0030)], 0.0012, 5), M)


def lantern():
    """Over the hall, on a chain down the well: six panes in brass."""
    x, y = -8.15, 3.02
    M = at(x, y, MID)
    put = put_in(M)
    six = [(math.cos(TAU * k / 6), math.sin(TAU * k / 6)) for k in range(6)]
    put(BRASS, [loft([[(r * c, h, r * s) for c, s in six] for r, h in ((0.02, 0.0), (0.110, 0.012), (0.128, 0.030), (0.120, 0.042))]), loft([[(r * c, h, r * s) for c, s in six] for r, h in ((0.150, 0.355), (0.172, 0.368), (0.168, 0.386), (0.100, 0.450), (0.045, 0.480), (0.030, 0.520))]), geo(ball(0.022, (0, -0.012, 0), 2))])
    put(BRASS, [tube([(0.120 * c, 0.036, 0.120 * s), (0.152 * c, 0.360, 0.152 * s)], 0.0065, 6) for c, s in six])
    put('bellhallvoice', loft([[(r * c, h, r * s) for c, s in six] for r, h in ((0.113, 0.042), (0.146, 0.354))]), ghost=True, tone=LIT_GLASS, soft=True)
    put(BRASS, [geo(turn(ring(0.018, 0.0045, 10, 4, 1.0), 'x', 90)).xf(shift(0, 0.545 + 0.044 * k, 0) @ rot('y', 90 * (k % 2)) @ np.diag([0.75, 1.5, 1, 1])) for k in range(14)])
    put('iron', [tube([(0, 1.13, 0), (0, LOFT + 0.335 - y, 0)], 0.0055, 6), geo(lathe([(0.012, -0.055), (0.026, -0.030), (0.030, -0.004), (0.030, 0.012), (0, 0.012)], 12)).xf(shift(0, LOFT + 0.330 - y, 0))])      # from the skylight's middle bar
    room.point(LAMP, spot(M, 0, -0.06, 0), 90 if DAY else 175, 0.12)


for make in (fabric, rise, before, door, crank, birds, names, hooks, cutter, porter, nobody, pegs, lantern):
    make()
room.spot('flames', LIT)
for p in room.pieces:                                               # a piece's place on its paint is kept in sixteen bits, which come round every 64: one that lies across that is speckled from end to end
    if not p['mapped']:
        for c in (0, 1):
            low, high = p['uv'][:, c].min(), p['uv'][:, c].max()
            if low // 64 != high // 64:
                p['uv'][:, c] += math.ceil(low / 64) * 64 - low + 0.5
room.write(FOLDER)
