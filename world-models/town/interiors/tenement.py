# The east tenement's inside (rooms.py 'tenement'), behind the third arch of its front: a copy house, where a page is held against the thing it describes.
# The shops either side keep their rooms, so this one is a long narrow room with a window on the light court at its end, and an evergreen before it. On the desk
# facing the door a small brass machine stands beside its own page; along the north wall a charge runs along a rail, over a trap, and a claim goes up a ladder of
# four rungs; along the south wall are the judge's tags under two lit scores, and the scanner that was deleted the day it was built. By Office hours the walls are
# white, with green garlands painted on them; after hours they are dark, a lamp with a green shade burns on the desk, and a heron reads the page.
# Between the boards on either side stands something real: on the north a museum's scan of Chrysippos, who held a claim against its proof, on the south a roll of
# papyrus open at the weighing of the heart (tenement.js lays the museum's photograph on it; ../SOURCES.md).
#
#   blender --background --python tenement.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the room's own floor (rooms.py floor); src/world/village/interiors/plan.js has the same stands as
# solids. The door is to the west: X0 is the front, X1 the wall of the light court. What is written, and the flames, are the site's (tenement.js).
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
from interiors.shapes import gear, jug, lamp, ring, strip      # noqa: E402
from interiors.things import drape, face, turned              # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['tenement']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID = DOOR['mid']
CEIL = 3.72                                                    # the boards over the beams
BEAM = 0.22
DESK = 8.75                                                    # the desk's middle, on the door's own line
WINDOW = (1.50, 0.92, 2.30)                                    # how wide, its sill, and where its arch springs
SUN = (0.880, 0.462, -0.110)                                   # toward what falls in by it: the sun as the light court's far wall sends it on
room = Room('tenement', MODE)
COURT, LAMP, STREET = 0, 1, 2                                  # the light map's three: the window on the court; the lamps; the door
LIT = []                                                       # where the site draws each small flame
WOOD, DARK = 'walnut', 'walnutdark'
PEAR, MAHOGANY, EBONY = 'tenementpear', 'tenementmahogany', 'tenementebony'      # their grain runs level, or, where the piece's tone is over a half, upright (tenement.js)


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('tenement', name))


def spot(M, x=0.0, y=0.0, z=0.0):
    return tuple(float(v) for v in (M @ np.array([x, y, z, 1.0]))[:3])


def frame(M, x=0.0, y=0.0, z=0.0):
    """A flat piece's middle, and its ways right and up, as the site's paper() takes them."""
    return (*spot(M, x, y, z), *[float(v) for v in M[:3, 0]], *[float(v) for v in M[:3, 1]])


def put_in(M, **own):
    return lambda mat, g, T=np.eye(4), **k: room.add(mat, g, M @ T, **{**own, **k})


def bars(w, h, y0, thick, out, back=0.0):
    """A frame of four, mitred by eye: w by h within it, its foot at y0."""
    return join(block(-w / 2 - thick, w / 2 + thick, y0 - thick, y0, back, out, bevel=0.005), block(-w / 2 - thick, w / 2 + thick, y0 + h, y0 + h + thick, back, out, bevel=0.005),
                block(-w / 2 - thick, -w / 2, y0, y0 + h, back, out, bevel=0.005), block(w / 2, w / 2 + thick, y0, y0 + h, back, out, bevel=0.005))


def knob(r=0.016):
    return geo(turn(lathe([(r, 0), (r * 0.45, r * 0.6), (r, r * 1.4), (r * 0.75, r * 2.0), (0, r * 2.2)], 9), 'x', 90))


def upright(k):
    """A tone for wood that stands."""
    return 0.55 + 0.45 * ((k * 0.618) % 1)


def level(k):
    return 0.45 * ((k * 0.618) % 1)


def panelled(put, x0, x1, y0, y1, z, n, mat=WOOD, field=None, knobs=False):
    """Cupboard doors along a front: a rail round each, a raised field in it."""
    w = (x1 - x0) / n
    for k in range(n):
        a, b = x0 + w * k + 0.012, x0 + w * (k + 1) - 0.012
        for some, tone in ((((a, b, y0, y0 + 0.06), (a, b, y1 - 0.06, y1)), level(k)), (((a, a + 0.06, y0 + 0.06, y1 - 0.06), (b - 0.06, b, y0 + 0.06, y1 - 0.06)), upright(k))):
            put(mat, join(*[block(*v, z, z + 0.018, bevel=0.003) for v in some]), grain='x' if tone < 0.5 else 'y', tone=tone)
        mx, my, hw, hh = (a + b) / 2, (y0 + y1) / 2, (b - a) / 2 - 0.06, (y1 - y0) / 2 - 0.06
        put(field or mat, loft([[(mx + sx * (hw - t), my + sy * (hh - t), z + d) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t, d in ((0.0, 0.001), (0.026, 0.012), (0.028, 0.013))]))
        if knobs:
            put('tenementbrass', knob(0.013), shift(b - 0.030 if k % 2 == 0 else a + 0.030, my + 0.05, z + 0.018))


# -- the fabric

def fabric():
    room.add('tenementfloor', block(X0 - 0.02, X1, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    room.add('tenementwall', parts.wall(Z1 - Z0, 0.0, CEIL, 0.06, [{'u': Z1 - MID, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring'], 'arch': True}]), at(X0, 0, Z1, 90), mapped=True, only=[(1, 0, 0)])
    w, sill, spring = WINDOW
    E = at(X1, 0, MID, 270)                                     # x to the visitor's right as they look at it, y up, z out of the wall
    room.add('tenementwall', parts.wall(Z1 - Z0, 0.0, CEIL, 0.06, [{'u': MID - Z0, 'w': w, 'y0': sill, 'y1': spring, 'arch': True}]), at(X1, 0, Z0, 270), mapped=True, only=[(-1, 0, 0)])
    room.add('tenementwall', block(X0, X1, 0, CEIL, Z0 - 0.1, Z0, bevel=0), mapped=True, only=[(0, 0, 1)])
    room.add('tenementwall', block(X0, X1, 0, CEIL, Z1, Z1 + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    room.add('boards', block(X0, X1, CEIL, CEIL + 0.03, Z0, Z1, bevel=0), grain='x', mapped=True, only=[(0, -1, 0)])
    # The window: a deep reveal, a marble sill, a green casing, a lattice; what is behind it is the site's to paint.
    r = w / 2
    line = [(-r, sill), *[(r * math.cos(t), spring + r * math.sin(t)) for t in np.linspace(math.pi, 0, 19)], (r, sill)]
    room.add('limewash', strip([(x, y, 0.0) for x, y in line], [(x, y, -0.34) for x, y in line], (0, 1.9, -0.17)), E, dice=0.25)
    room.add('tenementsky', prism([*line, (r, sill - 0.05), (-r, sill - 0.05)], -0.345, -0.340, 'z', 0), E, ghost=True, only=[(-1, 0, 0)])
    room.add('marble', block(-r - 0.10, r + 0.10, sill - 0.045, sill, -0.34, 0.10, bevel=0.010), E, grain='x', dice=0.2)
    prof = [(0.0, 0.0), (0.0, 0.040), (0.030, 0.052), (0.080, 0.044), (0.105, 0.058), (0.125, 0.030), (0.125, 0.0)]
    casing = [(-r - 0.0, sill, 1, 0)] + [(0, spring, math.cos(t), math.sin(t)) for t in np.linspace(math.pi, 0, 23)] + [(r, sill, 1, 0)]
    rings = []
    for k, (cx, cy, nx, ny) in enumerate(casing):
        if k in (0, len(casing) - 1):
            s = -1 if k == 0 else 1
            rings.append([(s * (r + q), sill, z) for q, z in prof])
        else:
            rings.append([((r + q) * nx, cy + (r + q) * ny, z) for q, z in prof])
    room.add('tenementgreen', loft(rings), E, grain='y')
    room.add('gilt', tube([((r + 0.055) * math.cos(t), spring + (r + 0.055) * math.sin(t), 0.050) for t in np.linspace(math.pi, 0, 23)], 0.006, 5), E)
    z = -0.20
    up = lambda x: spring + math.sqrt(max(0.0, r * r - x * x))
    room.add(DARK, [block(x - 0.013, x + 0.013, sill, up(x), z - 0.014, z + 0.014, bevel=0.004) for x in (-0.375, 0.0, 0.375)] + [block(-r, r, y - 0.012, y + 0.012, z - 0.012, z + 0.012, bevel=0.004) for y in (1.265, 1.61, 1.955, 2.30)], E, grain='y')
    room.add(DARK, [tube([(0.375 * math.cos(t), spring + 0.375 * math.sin(t), z) for t in np.linspace(0, math.pi, 13)], 0.011, 5), *[tube([(0.375 * math.cos(t), spring + 0.375 * math.sin(t), z), (r * math.cos(t), spring + r * math.sin(t), z)], 0.010, 5) for t in (math.pi / 4, 3 * math.pi / 4)]], E)
    room.add('tenementbrass', geo(ball(0.020, (0, spring, z + 0.018), 1)), E)
    # Beams from side to side, their lower arrises painted; a bracket under each end.
    for k, x in enumerate((5.75, 6.85, 7.95, 9.05, 10.15, 11.25)):
        room.add('oak' if DAY else 'oakdark', block(x - 0.095, x + 0.095, CEIL - BEAM, CEIL, Z0, Z1, bevel=0.014), grain='z', dice=1.0)
        room.add('tenementred' if DAY else 'gilt', [block(x + s * 0.0955 - 0.0015, x + s * 0.0955 + 0.0015, CEIL - BEAM + 0.035, CEIL - BEAM + 0.055, Z0, Z1, bevel=0) for s in (-1, 1)])
        for s, zz in ((1, Z0), (-1, Z1)):
            knee = [(0.0, 0.0), (0.42, 0.0), (0.40, -0.05), (0.30, -0.09), (0.24, -0.16), (0.21, -0.24), (0.11, -0.29), (0.085, -0.40), (0.0, -0.44)]
            room.add(WOOD, prism([(s * u, v) for u, v in knee], -0.060, 0.060, 'x', bevel=0.008), shift(x, CEIL - BEAM, zz), grain='z')
    foot, rail = ('verde', 'tenementred') if DAY else (DARK, WOOD)
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X1, Z0), (X1, Z1), -1), ((X0, Z0), (X0, MID - 1.33), 1), ((X0, MID + 1.33), (X0, Z1), 1)):
        room.add(foot, geo(run_moulding([(0, 0), (0.030, 0), (0.030, 0.11), (0.018, 0.14), (0, 0.15)], p, q, s)), dice=1.2, grain='x')
    for p, q, s in (((X0, Z0), (X1, Z0), -1), ((X0, Z1), (X1, Z1), 1), ((X0, Z0), (X0, Z1), 1), ((X1, Z0), (X1, Z1), -1)):
        room.add(rail, geo(run_moulding([(0, 0), (0.02, 0), (0.045, 0.035), (0.075, 0.055), (0.080, 0.090), (0, 0.090)], p, q, s)).xf(shift(0, CEIL - BEAM - 0.09, 0)), dice=1.0, grain='x')
    # Light: the court's, through the window; the street's, through the door.
    room.area(COURT, spot(E, 0, 1.80, -0.24), spot(E, 0, 0.9, 3.0), 1.35, 2.0, 210 if DAY else 48)
    if DAY:
        room.sun(COURT, SUN, 7.5, 1.2)
    room.area(STREET, (X0 - 0.45, 1.5, MID), (X0 + 3.4, 0.7, MID), 2.4, 2.4, 230 if DAY else 60)
    room.outside = [(X0 - 1.2, 1.5, MID - 0.3), (X0 - 2.4, 1.6, MID + 0.7), (X0 - 0.4, 1.6, MID)]


# -- lamps

def oil(M, watts=1.0, size=1.0):
    A = M @ np.diag([size, size, size, 1.0])
    bronze, nose = lamp()
    room.add('bronze', bronze, A)
    LIT.extend(spot(A, nose[0], nose[1] - 0.050, nose[2]))
    room.point(LAMP, spot(A, nose[0], nose[1] + 0.03, nose[2]), watts * (7 if DAY else 20), 0.02)


def over(M, w, y, out=0.30, watts=10.0, down=0.75):
    """A trough of small flames on two arms over a board: what hangs on the board is seen by it."""
    put = put_in(M)
    prof = [(0.030 * math.cos(a), 0.030 * math.sin(a)) for a in np.linspace(math.radians(-15), math.radians(195), 9)]
    put('tenementbrass', loft([[(x, y + v, out + u) for u, v in prof] + [(x, y + 0.86 * v, out + 0.86 * u) for u, v in prof[::-1]] for x in (-w / 2, w / 2)]), grain='x')
    for x in (-0.36 * w, 0.36 * w):
        put('tenementbrass', [tube([(x, y - 0.06, 0.01), (x, y + 0.05, out * 0.45), (x, y + 0.055, out * 0.8), (x, y + 0.028, out)], 0.0075, 7), geo(turn(lathe([(0, 0), (0.028, 0), (0.024, 0.008), (0, 0.011)], 14), 'x', 90)).xf(shift(x, y - 0.06, 0.0))])
    room.area(LAMP, spot(M, 0, y - 0.02, out), spot(M, 0, y - down, 0.04), w * 0.94, 0.05, watts * (0.50 if DAY else 0.68))


def hanging():
    """Over the reader's side of the desk: by day a bronze wheel of eight lamps on three chains, after hours a bar with two shades of green glass."""
    x, y = 7.75, 2.50
    M = at(x, y, MID)
    top = CEIL - y
    room.add('bronze', lathe([(0, top - 0.002), (0.06, top - 0.004), (0.05, top - 0.028), (0.014, top - 0.045), (0, top - 0.046)], 20), M)
    if DAY:
        put = put_in(M)
        put('bronze', [geo(ring(0.30, 0.011, 40, 6, 1.0)), geo(ring(0.13, 0.007, 24, 5, 1.0)), *[tube([(0.13 * math.cos(a), 0, 0.13 * math.sin(a)), (0.30 * math.cos(a), 0, 0.30 * math.sin(a))], 0.006, 6) for a in (TAU * k / 8 for k in range(8))]])
        put('bronze', [tube([(0.30 * math.cos(a), 0, 0.30 * math.sin(a)), (0.010 * math.cos(a), top - 0.05, 0.010 * math.sin(a))], 0.0042, 5) for a in (TAU * (k + 0.25) / 3 for k in range(3))])
        for k in range(8):
            a = TAU * k / 8
            P = shift(0.335 * math.cos(a), 0, 0.335 * math.sin(a))
            put('bronze', lathe([(0, -0.030), (0.022, -0.026), (0.034, -0.008), (0.036, 0.008), (0.030, 0.006), (0, -0.010)], 14), P)
            LIT.extend(spot(M @ P, 0, -0.030, 0))
        room.point(LAMP, spot(M, 0.0, -0.10, 0), 74, 0.22)
    else:
        put = put_in(M)
        put('tenementbrass', [tube([(0, 0.10, -0.52), (0, 0.13, 0), (0, 0.10, 0.52)], 0.012, 8), tube([(0, top - 0.04, 0), (0, 0.13, 0)], 0.009, 7), geo(ball(0.030, (0, 0.13, 0), 2))])
        for s in (-1, 1):
            P = shift(0, 0, s * 0.50)
            put('tenementbrass', [tube([(0, 0.10, 0), (0, 0.03, 0)], 0.009, 7), lathe([(0.030, 0.050), (0.052, 0.036), (0.050, 0.022), (0, 0.022)], 20)], P)
            put('shade', lathe([(0.050, 0.030), (0.105, 0.010), (0.160, -0.040), (0.185, -0.105), (0.180, -0.105), (0.155, -0.042), (0.100, 0.003), (0.050, 0.020)], 26), P, ghost=True, tone=0.5)
            put('tenementbrass', geo(ring(0.1845, 0.0045, 34, 5)), P @ shift(0, -0.105, 0))
            put('flame', lathe([(0, -0.085), (0.028, -0.072), (0.036, -0.045), (0.026, -0.015), (0, -0.002)], 14), P, ghost=True)
            room.point(LAMP, spot(M @ P, 0, -0.09, 0), 78, 0.06)


def sconces():
    for z, yaw in ((Z0, 0), (Z1, 180)):
        A = at(11.26, 1.92, z, yaw)
        room.add('tenementbrass' if DAY else 'domus-copper', [geo(turn(lathe([(0.109, 0.0), (0.109, 0.007), (0.096, 0.013), (0.082, 0.008), (0.030, 0.013), (0, 0.024)], 18), 'x', 90)).xf(shift(0, 0.02, 0)), tube(S.curve([(0, 0.0, 0.012), (0, -0.075, 0.055), (0, -0.085, 0.120), (0, -0.030, 0.150)], 3), 0.0085, 6)], A)
        C = A @ shift(0, -0.020, 0.150)
        room.add('tenementbrass', lathe([(0, -0.016), (0.012, -0.012), (0.016, -0.004), (0.034, 0.006), (0.050, 0.024), (0.053, 0.040), (0.048, 0.040), (0.044, 0.026), (0, 0.020)], 15), C)
        room.add('tenementenamel', lathe([(0.0125, 0.020), (0.0125, 0.082), (0.0095, 0.086), (0, 0.084)], 8), C, tone=0.8, lit_at=(0, 0.10, 0.16 if yaw == 0 else -0.16))
        LIT.extend(spot(C, 0, 0.086, 0))
        room.point(LAMP, spot(C, 0, 0.15, 0.06), 11 if DAY else 21, 0.02)


# -- the desk

H = 0.78



def desk():
    D = at(DESK, 0, MID, 270)                                    # x to the visitor's right, z toward them
    put = put_in(D)
    W, L = 0.78, 0.42
    put(WOOD, block(-W, W, H - 0.042, H, -L, L, bevel=0.011), grain='x', dice=0.16)
    put('felt', block(-W + 0.07, W - 0.07, H, H + 0.0016, -L + 0.07, L - 0.07, bevel=0), dice=0.13, only=[(0, 1, 0)])
    put('tenementbrass', [block(-W + 0.062, W - 0.062, H, H + 0.003, s * (L - 0.066) - 0.004, s * (L - 0.066) + 0.004, bevel=0) for s in (-1, 1)] + [block(s * (W - 0.066) - 0.004, s * (W - 0.066) + 0.004, H, H + 0.003, -L + 0.062, L - 0.062, bevel=0) for s in (-1, 1)])
    put(WOOD, block(-W + 0.05, W - 0.05, H - 0.165, H - 0.042, -L + 0.05, L - 0.05, bevel=0.004), grain='x', dice=0.4)
    for k in range(3):
        x = -0.46 + 0.46 * k
        put(WOOD, join(block(x - 0.205, x + 0.205, H - 0.152, H - 0.056, L - 0.05, L - 0.036, bevel=0.005)), grain='x')
        put('tenementbrass', geo(turn(ring(0.022, 0.0042, 14, 5), 'x', 78)), shift(x, H - 0.108, L - 0.020))
        put('tenementbrass', geo(turn(lathe([(0, 0), (0.013, 0), (0.010, 0.010), (0, 0.013)], 12), 'x', 90)), shift(x, H - 0.088, L - 0.036))
    for sx in (-1, 1):
        for sz in (-1, 1):
            put(WOOD, turned(H - 0.165, 0.044, 14), shift(sx * (W - 0.10), 0, sz * (L - 0.10)))
        put(WOOD, block(sx * (W - 0.10) - 0.020, sx * (W - 0.10) + 0.020, 0.13, 0.17, -L + 0.10, L - 0.10, bevel=0.006), grain='z')
    put(WOOD, block(-W + 0.10, W - 0.10, 0.13, 0.17, -0.020, 0.020, bevel=0.006), grain='x', dice=0.5)
    machine(D @ shift(-0.375, H, 0.0))
    page(D @ shift(0.375, H, -0.04))
    # Between and before them: the lamp of whoever writes, an inkwell with its quill, a reading glass, slips.
    G = D @ shift(0.0, H, -0.27)
    glass = lathe([(0.030, 0.545), (0.070, 0.530), (0.118, 0.490), (0.142, 0.435), (0.138, 0.435), (0.114, 0.486), (0.068, 0.524), (0.030, 0.538)], 34)
    room.add('tenementbrass', [lathe([(0, 0), (0.085, 0), (0.088, 0.010), (0.070, 0.022), (0.030, 0.030), (0.016, 0.050), (0.012, 0.120), (0.022, 0.140), (0.012, 0.160), (0.010, 0.400), (0.020, 0.415), (0.010, 0.430), (0.010, 0.530), (0.034, 0.548), (0.030, 0.556), (0.010, 0.562), (0.012, 0.580), (0, 0.588)], 22), geo(ring(0.1415, 0.0040, 34, 5)).xf(shift(0, 0.435, 0))], G)
    room.add('shade' if not DAY else 'tenementgreen', glass, G, ghost=not DAY, tone=0.5)
    room.point(LAMP, spot(G, 0, 0.40, 0.03), 11 if DAY else 40, 0.045)
    I = D @ shift(0.655, H, 0.255)
    room.add('tenementblue', lathe([(0, 0), (0.036, 0), (0.040, 0.006), (0.040, 0.034), (0.026, 0.044), (0.017, 0.048), (0.017, 0.056), (0.012, 0.056), (0.012, 0.046), (0, 0.044)], 20), I)
    room.add('soot', lathe([(0, 0.047), (0.012, 0.047)], 12), I)
    quill(I @ shift(0.004, 0.034, 0) @ rot('z', -20) @ rot('x', 10))
    # A slip half written, pinned under a weight; sealing wax and its seal; a penknife.
    for k, (x, z, a) in ((1, (0.375, 0.262, -5)),):
        room.add('paper', geo(tkit.box(0.200, 0.0016, 0.125, (0, 0.0008, 0), bevel=0)), D @ place(x, H + 0.0034 + 0.0020 * k, z, a), tone=0.55 + 0.25 * k, lit_at=(0, 0.35, 0))
    room.spot('draft', frame(D @ place(0.375, H + 0.0078, 0.262, -5) @ rot('x', -90)))
    room.add('tenementred', tube([(-0.055, 0.0085, 0), (0.050, 0.0085, 0)], [0.0085, 0.0080], 8), D @ place(-0.44, H, 0.300, 14))
    room.add('tenementbrass', lathe([(0, 0), (0.015, 0), (0.016, 0.006), (0.010, 0.014), (0.006, 0.020), (0.008, 0.026)], 14), D @ shift(-0.60, H, 0.285))
    room.add(DARK, lathe([(0.007, 0.024), (0.012, 0.034), (0.015, 0.052), (0.010, 0.066), (0, 0.070)], 14), D @ shift(-0.60, H, 0.285))
    room.add('ironworn', prism([(0.0, -0.005), (0.058, -0.0045), (0.072, 0.003), (0.0, 0.005)], 0.003, 0.0046, 'y', 0), D @ place(-0.255, H, 0.285, -18))
    room.add('horn', tube([(0.0, 0.0045, 0), (-0.045, 0.0055, 0), (-0.085, 0.0045, 0)], [0.0050, 0.0066, 0.0050], 8), D @ place(-0.255, H, 0.285, -18), tone=0.6)
    R = D @ place(-0.02, H + 0.004, 0.325, 24)
    room.add('tenementbrass', [geo(ring(0.044, 0.0052, 26, 6)), tube([(0.049, 0, 0), (0.075, 0, 0)], 0.0055, 7)], R)
    room.add(DARK, tube([(0.072, 0, 0), (0.10, 0.001, 0), (0.155, 0, 0)], [0.0065, 0.0095, 0.0070], 9), R)
    room.add('crystal', lathe([(0, 0.004), (0.030, 0.003), (0.042, 0.0)], 20), R)
    stool(at(9.50, 0, 110.72))


def quill(M):
    n = 13
    spine = [(0.0, 0.0, 0.0), (0.004, 0.10, 0.002), (0.014, 0.20, 0.004), (0.034, 0.30, 0.004)]
    pts = tkit.kit.spline(spine, 4) if hasattr(tkit.kit, 'spline') else spine
    room.add('horn', tube(pts, [0.0028 * (1 - 0.7 * k / len(pts)) for k in range(len(pts))], 6), M)
    vane = []
    for k, p in enumerate(pts):
        t = k / (len(pts) - 1)
        w = 0.0 if t < 0.28 else 0.024 * math.sin(math.pi * min(1.0, (t - 0.28) / 0.74)) ** 0.6 + 0.001
        vane.append([(p[0] - w, p[1] + 0.35 * w, p[2] + 0.004), (p[0], p[1], p[2] + 0.0012), (p[0] + 0.72 * w, p[1] + 0.5 * w, p[2] + 0.004), (p[0], p[1], p[2] - 0.0012)])
    room.add('tenementenamel', loft(vane), M)


def machine(M):
    """The thing itself, no higher than an arm: a flag that says a name, a rack of three holes with a file in one of them, a spout that gives something back.
    Each of the three can change, and the page beside it does not."""
    put = put_in(M)
    put(WOOD, block(-0.315, 0.315, 0.014, 0.090, -0.185, 0.185, bevel=0.009), grain='x', dice=0.12)
    put(WOOD, block(-0.330, 0.330, 0.012, 0.030, -0.200, 0.200, bevel=0.007), grain='x', dice=0.15)
    put('tenementbrass', block(-0.298, 0.298, 0.090, 0.0965, -0.168, 0.168, bevel=0.002), dice=0.10)
    put('tenementbrass', [geo(ball(0.018, (sx * 0.285, 0.010, sz * 0.160), 1, (1, 0.6, 1))) for sx in (-1, 1) for sz in (-1, 1)])
    put('tenementbrass', join(block(-0.110, 0.110, 0.036, 0.074, 0.184, 0.189, bevel=0.0015)), lit_at=(-0.06, 0.04, 0))
    room.spot('code', frame(M, 0, 0.055, 0.1898))
    put('iron', [geo(turn(lathe([(0, 0), (0.0055, 0), (0.0035, 0.0032), (0, 0.004)], 8), 'x', 90)).xf(shift(sx * 0.100, 0.055, 0.189)) for sx in (-1, 1)])
    put('iron', [geo(lathe([(0, 0.0965), (0.007, 0.0965), (0.005, 0.1015), (0, 0.102)], 8)).xf(shift(x, 0, z)) for x in (-0.283, 0.283) for z in (-0.152, 0.152)])
    # The rack.
    w, d0, d1 = 0.098, -0.120, 0.075
    holes = [0.392, 0.250, 0.108]
    put(WOOD, join(*[block(s * w - 0.006, s * w + 0.006, 0.0965, 0.536, d0, d1, bevel=0.002) for s in (-1, 1)], *[block(-w, w, y - 0.011, y, d0, d1 - 0.002, bevel=0.0015) for y in (0.108, 0.250, 0.392, 0.536)]), grain='y', lit_at=(-0.05, 0, 0))
    put(WOOD, join(block(-w - 0.018, w + 0.018, 0.0965, 0.1045, d0 - 0.010, d1 + 0.016, bevel=0.003), block(-w - 0.011, w + 0.011, 0.1045, 0.1105, d0 - 0.008, d1 + 0.008, bevel=0.002)), grain='x', lit_at=(-0.05, 0.05, 0))      # the foot it stands on
    put(DARK, block(-w, w, 0.0965, 0.536, d0 - 0.004, d0 + 0.004, bevel=0), only=[(-1, 0, 0)])
    put('tenementbrass', [block(-w - 0.010, w + 0.010, 0.536, 0.546, d0 - 0.008, d1 + 0.010, bevel=0.003), *[block(-0.020, 0.020, y - 0.0105, y - 0.0005, d1 - 0.002, d1 + 0.0010, bevel=0) for y in (0.536, 0.392, 0.250)]])
    for k, y in enumerate(holes):
        room.spot('hole%d' % k, frame(M, 0, y + 0.1370, d1 + 0.0014))
    F = shift(0, holes[0], 0)
    room.pivot('file', spot(M @ F))
    own = dict(to='file', lit_at=(-0.16, 0.05, 0))
    put('tenementred', [block(-0.074, 0.074, 0.001, 0.112, d0 + 0.016, d1 - 0.012, bevel=0.003)], F, **own)
    put('paper', block(-0.068, 0.068, 0.006, 0.107, d1 - 0.013, d1 - 0.0095, bevel=0), F, **own)
    put('tenementred', block(-0.074, 0.074, 0.001, 0.112, d1 - 0.0095, d1 - 0.006, bevel=0.001), F, **own)
    put('tenementenamel', block(-0.048, 0.048, 0.034, 0.084, d1 - 0.006, d1 - 0.0028, bevel=0), F, **own)
    put('tenementbrass', [geo(turn(ring(0.012, 0.0028, 12, 5), 'x', 80)).xf(shift(0, 0.016, d1 - 0.001))], F, **own)
    room.spot('label', frame(M @ F, 0, 0.059, d1 - 0.0020))
    # The flag on its mast: a plate that turns over between the ends of a fork.
    mx, my, mz = -0.212, 0.560, 0.030
    put('tenementbrass', [lathe([(0.026, 0.0965), (0.024, 0.106), (0.012, 0.114), (0.0085, 0.130), (0.0085, 0.250), (0.014, 0.258), (0.014, 0.266), (0.0085, 0.274), (0.0080, 0.462), (0.013, 0.470), (0, 0.478)], 14)], shift(mx, 0, 0))
    put('tenementbrass', tube([(mx - 0.112, my, mz), (mx - 0.112, my - 0.050, mz * 0.6), (mx - 0.075, my - 0.092, 0.006), (mx, my - 0.094, 0.0), (mx + 0.075, my - 0.092, 0.006), (mx + 0.112, my - 0.050, mz * 0.6), (mx + 0.112, my, mz)], 0.0060, 7))
    put('gilt', [geo(ball(0.0125, (mx + s * 0.114, my, mz), 1)) for s in (-1, 1)])
    room.pivot('flag', spot(M, mx, my, mz))
    G = shift(mx, my, mz)
    flag = dict(to='flag', lit_at=(-0.12, 0.10, 0))
    put('tenementenamel', block(-0.100, 0.100, -0.044, 0.044, -0.0035, 0.0035, bevel=0), G, **flag)
    put('tenementbrass', [block(-0.106, 0.106, s * 0.046 - 0.004, s * 0.046 + 0.004, -0.0058, 0.0058, bevel=0.0015) for s in (-1, 1)] + [block(s * 0.102 - 0.004, s * 0.102 + 0.004, -0.046, 0.046, -0.0058, 0.0058, bevel=0.0015) for s in (-1, 1)], G, **flag)
    # The spout, and the dish what it gives lies in.
    x = 0.212
    put('tenementbrass', [lathe([(0.030, 0.0965), (0.028, 0.106), (0.012, 0.116), (0.009, 0.150), (0.016, 0.160), (0.009, 0.172), (0.012, 0.196), (0.050, 0.210), (0.072, 0.232), (0.066, 0.229), (0.046, 0.215), (0, 0.213)], 24)], shift(x, 0, 0.030))
    put('tenementbrass', [tube([(0.10, 0.500, -0.090), (0.150, 0.560, -0.080), (0.200, 0.560, -0.040), (x, 0.520, 0.010), (x, 0.470, 0.030)], [0.017, 0.017, 0.017, 0.018, 0.021], 12), geo(ring(0.0235, 0.0045, 18, 5)).xf(shift(x, 0.470, 0.030)), geo(turn(ring(0.0205, 0.0040, 14, 5), 'z', 62)).xf(shift(0.128, 0.535, -0.086))])
    put('tenementbrass', tube([(x + 0.045, 0.0965, -0.060), (x + 0.045, 0.430, -0.060), (x + 0.030, 0.490, -0.030), (x + 0.004, 0.512, 0.004)], 0.0065, 7))
    room.pivot('cube', spot(M, x, 0.245, 0.030))
    room.pivot('orb', spot(M, x, 0.245, 0.030))
    put('tenementblue', geo(tkit.box(0.052, 0.052, 0.052, (0, 0, 0), bevel=0.005)), shift(x, 0.2435, 0.030) @ rot('y', 28), to='cube', lit_at=(-0.05, 0.03, 0))
    put('tenementamber', geo(ball(0.0315, (0, 0, 0), 3)), shift(x, 0.2465, 0.030), to='orb', lit_at=(-0.05, 0.03, 0))
    # Its works, over the rack: two wheels on a bridge, and a crank.
    for name, gx, gy, r, n in (('gearone', -0.030, 0.632, 0.078, 16), ('geartwo', 0.082, 0.664, 0.040, 8)):
        room.pivot(name, spot(M, gx, gy, -0.060))
        put('tenementbrass', gear(r, n, 0.014, 5, 0.17), shift(gx, gy, -0.060), to=name)
    put('iron', [block(-0.075, 0.115, 0.546, 0.562, -0.095, -0.080, bevel=0.003), tube([(-0.030, 0.55, -0.088), (-0.030, 0.632, -0.088), (-0.030, 0.632, -0.045)], 0.0055, 6), tube([(0.082, 0.55, -0.088), (0.082, 0.664, -0.088), (0.082, 0.664, -0.045)], 0.0055, 6)])
    room.pivot('crank', spot(M, -0.322, 0.056, 0.060))
    put('ironworn', [tube([(-0.312, 0.056, 0.060), (-0.352, 0.056, 0.060), (-0.352, 0.056, 0.060), (-0.352, 0.134, 0.060)], 0.0065, 7)], to='crank')
    put('tenementred', geo(turn(lathe([(0, 0), (0.010, 0.002), (0.013, 0.020), (0.010, 0.044), (0, 0.048)], 12), 'z', 90)).xf(shift(-0.352, 0.134, 0.060)), to='crank')


def page(M):
    """Its page, on a board that leans back: a title and four lines, each a strip of its own. The site lifts what is no longer true."""
    P = M @ rot('x', -13)
    put = put_in(P)
    put(WOOD, block(-0.305, 0.305, 0.030, 0.775, -0.022, -0.004, bevel=0.004), grain='y', dice=0.075)
    put(WOOD, bars(0.560, 0.700, 0.055, 0.032, 0.012, -0.026), grain='x', dice=0.25)
    put('tenementbrass', [geo(ball(0.0095, (sx * 0.296, y, 0.013), 1, (1, 1, 0.5))) for sx in (-1, 1) for y in (0.039, 0.771)])
    put('paper', block(-0.274, 0.274, 0.062, 0.748, -0.004, 0.0, bevel=0), dice=0.10, only=[tuple(P[:3, 2])], tone=0.7, lit_at=(-0.06, 0, 0))
    put(WOOD, block(-0.337, 0.337, 0.004, 0.024, -0.030, 0.062, bevel=0.005), grain='x', dice=0.2)
    put(WOOD, block(-0.337, 0.337, 0.024, 0.036, 0.048, 0.062, bevel=0.004), grain='x', dice=0.3)
    put('tenementbrass', block(-0.080, 0.080, 0.006, 0.034, 0.062, 0.0655, bevel=0.0012))
    room.spot('doc', frame(P, 0, 0.020, 0.0662))
    room.spot('page', (*frame(P, 0, 0.405, 0.0015), *[float(v) for v in P[:3, 2]]))
    put(WOOD, tube([(0, 0.60, -0.024), (0, 0.02, -0.170)], 0.012, 8), grain='y', lit_at=(0.10, 0.05, 0))


def stool(M):
    put = put_in(M)
    put(WOOD, [tube([(0.17 * math.cos(a), 0, 0.17 * math.sin(a)), (0.135 * math.cos(a), 0.30, 0.135 * math.sin(a)), (0.10 * math.cos(a), 0.61, 0.10 * math.sin(a))], [0.015, 0.021, 0.015], 9) for a in (0.4, 0.4 + TAU / 3, 0.4 + 2 * TAU / 3)])
    put('tenementbrass', geo(ring(0.148, 0.0065, 26, 5)), shift(0, 0.22, 0))
    put(WOOD, lathe([(0, 0.605), (0.165, 0.605), (0.175, 0.615), (0.172, 0.632), (0, 0.632)], 26))
    put('leather', lathe([(0.168, 0.632), (0.172, 0.645), (0.150, 0.664), (0.080, 0.672), (0, 0.669)], 26))
    put('tenementbrass', [geo(ball(0.0055, (0.1725 * math.cos(a), 0.638, 0.1725 * math.sin(a)), 0)) for a in (TAU * k / 18 for k in range(18))])
    if not DAY:
        heron(M @ shift(0, 0.669, 0) @ rot('y', 262) @ np.diag([1.28, 1.28, 1.28, 1.0]))
    else:                                                       # who sat there has left a satchel of pages, and a cap
        put('leather', geo(tkit.box(0.24, 0.055, 0.17, (0, 0.028, 0), bevel=0.014)), shift(0, 0.669, 0) @ rot('y', 24))
        put('paper', geo(tkit.box(0.21, 0.012, 0.15, (0, 0.006, 0), bevel=0.002)), shift(0.004, 0.725, 0.004) @ rot('y', 33), tone=0.7)
        put('cloth', tube([(0.0, 0.742, -0.080), (0.0, 0.744, 0.0), (0.0, 0.742, 0.080)], 0.006, 6), rot('y', 24))


def heron(M):
    """After hours the page is read by a heron: she stands on the stool with her neck drawn back, looking down her bill, which has ink on it."""
    body = S.blend(0.030, S.ell((0, 0.425, -0.020), (0.078, 0.088, 0.150), (22, 0, 0)), S.ell((0, 0.465, 0.070), (0.055, 0.066, 0.070)))
    neck = S.path(S.curve([(0, 0.480, 0.085), (0, 0.560, 0.150), (0, 0.660, 0.140), (0, 0.735, 0.070), (0, 0.815, 0.058), (0, 0.878, 0.105)], 5), S.along([0.050, 0.036, 0.028, 0.026, 0.027, 0.028], 26))
    head = S.blend(0.012, S.ell((0, 0.893, 0.135), (0.030, 0.031, 0.050), (14, 0, 0)), S.ell((0, 0.884, 0.180), (0.019, 0.018, 0.030)))
    wings = S.both(S.blend(0.010, S.ell((0.066, 0.430, -0.050), (0.026, 0.070, 0.155), (24, 4, 0)), S.ell((0.060, 0.375, -0.150), (0.016, 0.034, 0.090), (32, 6, 0))))
    tail = S.ell((0, 0.345, -0.185), (0.030, 0.014, 0.075), (34, 0, 0))
    f = S.blend(0.012, S.blend(0.020, body, neck, head), wings, tail)
    room.add('tenementplume', S.mould(f, 0.0064, 3000, None, 'skin', lambda P: np.clip(0.30 + 0.55 * np.clip((P[:, 1] - 0.62) / 0.2, 0, 1) - 0.25 * (np.abs(P[:, 0]) > 0.055) + 0.35 * np.clip((P[:, 2] - 0.06) / 0.05, 0, 1) * (P[:, 1] < 0.62), 0, 1)), M, soft=True)
    room.add('soot', [tube(S.curve([(s * 0.022, 0.914, 0.128), (s * 0.020, 0.916, 0.070), (s * 0.012, 0.890, -0.010), (s * 0.006, 0.850, -0.060)], 3), 0.0062, 6) for s in (-1, 1)], M)
    room.add('tenementamber', loft([[(q * math.cos(a), 0.884 - 0.10 * t + 0.72 * q * math.sin(a), 0.196 + 0.190 * t) for a in (TAU * k / 9 for k in range(9))] for t, q in ((0.0, 0.0165), (0.25, 0.0120), (0.6, 0.0075), (0.80, 0.0050))]), M, tone=0.4)
    room.add('soot', loft([[(q * math.cos(a), 0.884 - 0.10 * t + 0.72 * q * math.sin(a), 0.196 + 0.190 * t) for a in (TAU * k / 9 for k in range(9))] for t, q in ((0.79, 0.0054), (0.90, 0.0040), (1.0, 0.0010))]), M)
    room.add('eye', [geo(ball(0.0068, (s * 0.0275, 0.898, 0.158), 2, (0.7, 1, 1))) for s in (-1, 1)], M)
    room.add('soot', [geo(ball(0.0036, (s * 0.0318, 0.898, 0.160), 1, (0.6, 1, 1))) for s in (-1, 1)], M)
    for s in (-1, 1):
        room.add('horn', [tube([(s * 0.030, 0.360, -0.010), (s * 0.034, 0.200, -0.030 + 0.03 * s), (s * 0.034, 0.012, 0.012)], [0.012, 0.0085, 0.0070], 8), *[tube([(s * 0.034, 0.010, 0.010), (s * 0.034 + 0.055 * math.sin(a), 0.005, 0.010 + 0.055 * math.cos(a))], [0.0062, 0.0030], 6) for a in (-0.6, 0.0, 0.6, math.pi)]], M, tone=0.3)


# -- the north wall: a charge, and a claim

def trial():
    """Prove it or drop it. A charge hangs from a carriage on a rail; over the trap it is asked for the line that proves it. With one it runs on to the tray,
    without it falls through into the basket."""
    M = at(7.3, 0, Z0)
    put = put_in(M)
    W, D, T = 0.98, 0.40, 0.88
    hx, hw = 0.05, 0.17                                          # the trap, and the niche under it
    for a, b in ((-W, hx - 0.30), (hx + 0.30, W)):
        put(PEAR, block(a, b, 0.06, T - 0.035, 0, D - 0.018, bevel=0.003), grain='x', dice=0.4)
        panelled(put, a, b, 0.10, T - 0.06, D - 0.018, 2, PEAR, 'tenementgreen', True)
        put(DARK, block(a, b, 0, 0.06, 0, D - 0.05, bevel=0))
    put(DARK, block(hx - 0.30, hx + 0.30, 0, 0.012, 0, D - 0.02, bevel=0), dice=0.2, only=[(0, 1, 0), (0, 0, 1)])
    put(DARK, block(hx - 0.30, hx + 0.30, 0.012, T - 0.035, 0, 0.012, bevel=0), dice=0.16, only=[(0, 0, 1)])
    for a, b in ((-W - 0.02, hx - hw), (hx + hw, W + 0.02)):
        put(PEAR, block(a, b, T - 0.035, T, 0, D + 0.015, bevel=0.009), grain='x', dice=0.17)
    put(PEAR, [block(hx - hw, hx + hw, T - 0.035, T, 0, 0.075, bevel=0.002), block(hx - hw, hx + hw, T - 0.035, T, D - 0.055, D + 0.015, bevel=0.006)], grain='x')
    put('tenementbrass', [block(hx + s * hw - 0.006, hx + s * hw + 0.006, T, T + 0.004, 0.075, D - 0.055, bevel=0.001) for s in (-1, 1)] + [block(hx - hw, hx + hw, T, T + 0.004, z - 0.005, z + 0.005, bevel=0.001) for z in (0.072, D - 0.052)])
    for s, name in ((-1, 'trapone'), (1, 'traptwo')):
        room.pivot(name, spot(M, hx + s * (hw - 0.007), T - 0.006, 0.21))
        put('tenementred', block(*sorted((hx + s * 0.002, hx + s * (hw - 0.008))), T - 0.020, T - 0.004, 0.079, D - 0.059, bevel=0.002), to=name, grain='z', lit_at=(0, 0.03, 0))
        put('tenementbrass', [geo(prism([(hx + s * 0.040, z), (hx + s * 0.056, z - 0.010), (hx + s * 0.072, z - 0.005), (hx + s * (hw - 0.026), z - 0.011), (hx + s * (hw - 0.012), z - 0.011), (hx + s * (hw - 0.012), z + 0.011), (hx + s * (hw - 0.026), z + 0.011), (hx + s * 0.072, z + 0.005), (hx + s * 0.056, z + 0.010)][::s], T - 0.004, T - 0.0012, 'y', 0)) for z in (0.13, 0.29)] + [tube([(hx + s * (hw - 0.009), T - 0.001, z - 0.018), (hx + s * (hw - 0.009), T - 0.001, z + 0.018)], 0.0048, 7) for z in (0.13, 0.29)], to=name, lit_at=(0, 0.03, 0))      # strap hinges, and their pins
    # What fell: a basket of crumpled sheets.
    B = M @ shift(hx, 0.012, 0.20)
    for k in range(9):
        y, r = 0.020 + 0.036 * k, 0.155 + 0.0045 * k
        room.add('rope', loft([[((r + (0.006 if (j + k) % 2 else -0.004) + 0.007 * math.cos(a)) * math.cos(t), y + 0.019 * math.sin(a), 0.94 * (r + (0.006 if (j + k) % 2 else -0.004) + 0.007 * math.cos(a)) * math.sin(t)) for a in (0.0, 2.09, 4.19)] for j, t in enumerate(TAU * j / 22 for j in range(22))], loop=True), B, tone=0.3 + 0.05 * k)
    room.add('rope', geo(ring(0.198, 0.011, 26, 6, 0.94)), B @ shift(0, 0.34, 0))
    q = rng('crumpled')
    for k in range(11):
        a, r = 2.4 * k, 0.128 * math.sqrt((k % 8) / 8)
        bm = ball(0.055 + 0.012 * q.random(), (0, 0, 0), 2)
        ways = [np.array([q.random() - 0.5, q.random() - 0.5, q.random() - 0.5]) for _ in range(7)]
        for v in bm.verts:                                       # creased along a few planes, not faceted like a stone
            n_ = np.array(v.co[:]) / v.co.length
            v.co *= 0.83 + 0.19 * min(1.0, min(abs(float(n_ @ (w_ / np.linalg.norm(w_)))) for w_ in ways) * 4.0) + 0.05 * q.random()
        room.add('tenementcrumple', geo(bm), B @ place(r * math.cos(a), 0.300 + 0.060 * (k > 7) + 0.025 * q.random() - 0.10 * (r > 0.11), 0.92 * r * math.sin(a), 70 * k), tone=0.4 + 0.5 * q.random())
    # The board behind, its rail and its carriage.
    y0, y1 = 0.96, 2.32
    put('tenementgreen', block(-W + 0.04, W - 0.04, y0, y1, 0.006, 0.018, bevel=0), grain='x', dice=0.15, only=[(0, 0, 1)])
    put(PEAR, bars(2 * W - 0.10, y1 - y0, y0, 0.050, 0.036), grain='x', dice=0.3)
    put('gilt', join(*[block(-W + 0.075, W - 0.075, y - 0.003, y + 0.003, 0.018, 0.021, bevel=0) for y in (y0 + 0.035, y1 - 0.035)], *[block(s * (W - 0.075) - 0.003, s * (W - 0.075) + 0.003, y0 + 0.035, y1 - 0.035, 0.018, 0.021, bevel=0) for s in (-1, 1)]), lit_at=(0, 0, 0.02))
    room.spot('trialhead', frame(M, 0, 2.175, 0.0205))
    room.spot('tally', frame(M, 0.575, 1.085, 0.0205))
    ry, rz = 1.965, 0.165
    put('tenementbrass', [tube([(-0.90, ry, rz), (0.90, ry, rz)], 0.0085, 9), *[geo(ball(0.017, (s * 0.905, ry, rz), 2)) for s in (-1, 1)], *[tube([(x, ry + 0.045, 0.02), (x, ry + 0.040, rz * 0.6), (x, ry + 0.008, rz)], 0.0062, 7) for x in (-0.80, 0.31, 0.86)]])
    room.pivot('carriage', spot(M, 0, ry, rz))
    C = shift(0, ry, rz)
    put('tenementbrass', [*[geo(turn(lathe([(0, -0.007), (0.021, -0.007), (0.017, -0.002), (0.017, 0.002), (0.021, 0.007), (0, 0.007)], 18), 'x', 90)).xf(shift(s * 0.045, 0.026, 0)) for s in (-1, 1)], block(-0.066, 0.066, -0.044, 0.040, 0.010, 0.015, bevel=0.002), block(-0.050, 0.050, -0.074, -0.044, -0.004, 0.017, bevel=0.004)], C, to='carriage')
    put('tenementred', geo(ball(0.0095, (0, 0.004, 0.017), 1)), C, to='carriage')
    cw, ch = 0.330, 0.400
    room.pivot('charge', spot(M, 0, ry - 0.072, rz + 0.008))
    A = shift(0, ry - 0.072, rz + 0.008)
    sheet_ = [[(cw * (u - 0.5), -ch * v, 0.012 * math.sin(2.2 * v) + 0.007 * math.cos(6 * u) * v) for u in np.linspace(0, 1, 7)] for v in np.linspace(0, 1, 7)]
    put('paper', loft([row + [(x, y, z - 0.0018) for x, y, z in row[::-1]] for row in sheet_]), A, to='charge', tone=0.75, lit_at=(0, 0, 0.12))
    # Those that wait, on a hook at the left; and the ones that were proved, pinned down in a tray on the right.
    put('tenementbrass', [tube([(-0.80, 1.86, 0.02), (-0.80, 1.84, 0.08), (-0.80, 1.872, 0.095)], 0.006, 7)])
    for k in range(4):
        put('paper', loft([[(cw * 0.86 * (u - 0.5), -ch * 0.94 * v, 0.010 * math.sin(3 * v + k) + 0.004 * math.cos(5 * u + k)) for u in (0, 0.33, 0.67, 1)] + [(cw * 0.86 * (u - 0.5), -ch * 0.94 * v, 0.010 * math.sin(3 * v + k) + 0.004 * math.cos(5 * u + k) - 0.0014) for u in (1, 0.67, 0.33, 0)] for v in np.linspace(0, 1, 5)]), shift(-0.790 + 0.008 * k, 1.862, 0.036 + 0.014 * k) @ rot('z', 5 * math.sin(2.7 * k)), tone=0.4 + 0.12 * k)
    room.spot('waiting', frame(M @ shift(-0.766, 1.862, 0.036 + 0.042) @ rot('z', 5 * math.sin(8.1)), 0, -0.17, 0.0125))
    K = shift(0.72, T, 0.215)
    put(PEAR, join(block(-0.205, 0.205, 0, 0.012, -0.150, 0.150, bevel=0.002), *[block(-0.205, 0.205, 0, 0.060, s * 0.144 - 0.007, s * 0.144 + 0.007, bevel=0.003) for s in (-1, 1)], *[block(s * 0.199 - 0.007, s * 0.199 + 0.007, 0, 0.060, -0.150, 0.150, bevel=0.003) for s in (-1, 1)]), K, grain='x')
    for k in range(5):
        put('paper', geo(tkit.box(0.325, 0.0035, 0.225, (0, 0, 0), bevel=0)), K @ place(0.006 * math.sin(3 * k), 0.015 + 0.0045 * k, 0.005 * math.cos(2 * k), 3 * math.sin(4 * k)), tone=0.6 + 0.07 * k)
    put('tenementbrass', [lathe([(0, 0.034), (0.024, 0.034), (0.026, 0.040), (0.020, 0.050), (0.008, 0.056), (0.012, 0.072), (0, 0.078)], 18)], K @ shift(0.05, 0, 0.02))
    # The place where the line is shown.
    put(PEAR, bars(0.50, 0.30, 1.40, 0.022, 0.034, 0.018), shift(0.575, 0, 0), grain='x')
    put('touch', block(-0.25, 0.25, 1.40, 1.70, 0.019, 0.024, bevel=0), shift(0.575, 0, 0), dice=0.12, only=[(0, 0, 1)], lit_at=(0, 0, 0.02))
    room.spot('cite', frame(M, 0.575, 1.55, 0.0255))
    over(M, 1.5, 2.45, 0.32, 13)
    # On the counter's left: a jar of pins, a ball of red thread.
    J = shift(-0.72, T, 0.24)
    put('tenementred', [geo(ball(0.050, (0, 0.047, 0), 2)), *[geo(ring(0.0500, 0.0024, 18, 3)).xf(shift(0, 0.047, 0) @ rot('x', 37 * k) @ rot('z', 61 * k)) for k in range(6)]], J)
    put('tenementred', tube(S.curve([(0.03, 0.006, 0.030), (0.09, 0.003, 0.062), (0.15, 0.003, 0.040), (0.19, 0.003, 0.064), (0.225, 0.003, 0.030), (0.18, 0.003, 0.014), (0.21, 0.003, -0.030), (0.28, 0.003, -0.020)], 4), 0.0021, 4), J)
    put('glaze', lathe([(0, 0), (0.034, 0), (0.042, 0.010), (0.044, 0.050), (0.036, 0.066), (0.040, 0.076), (0.034, 0.076), (0.030, 0.062), (0, 0.055)], 22), J @ shift(-0.14, 0, 0.02), tone=0.1)
    put('ironworn', [tube([(0.010 * math.cos(a), 0.05, 0.010 * math.sin(a)), (0.028 * math.cos(a), 0.125, 0.028 * math.sin(a))], 0.0014, 4) for a in (TAU * k / 7 for k in range(7))], J @ shift(-0.14, 0, 0.02))
    put('tenementred', [geo(ball(0.0058, (0.0285 * math.cos(a), 0.127, 0.0285 * math.sin(a)), 1)) for a in (TAU * k / 7 for k in range(7))], J @ shift(-0.14, 0, 0.02))


STEPS = (0.74, 1.23, 1.72, 2.21)


def ladder():
    """The freshness ladder: four rungs, the cheapest first. A lantern with the claim under it is drawn up, and stops at the first rung that catches."""
    M = at(10.05, 0, Z0)
    put = put_in(M)
    lean = lambda y: 0.330 - 0.270 * y / 2.74
    for x in (0.235, 0.745):                                     # past its boards, so that from the door nothing stands before them
        put('oak', loft([[(x + sx * 0.024, y, lean(y) + sz * 0.036) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in np.linspace(0, 2.74, 5)]), grain='y')
        put('tenementbrass', geo(tkit.box(0.056, 0.050, 0.080, (x, 0.025, lean(0.0)), bevel=0.004)))
    for y in STEPS:
        put('oak', block(0.235, 0.745, y - 0.036, y, lean(y) - 0.055, lean(y) + 0.055, bevel=0.007), grain='x', dice=0.2)
    put('oak', block(0.21, 0.77, 2.66, 2.71, lean(2.68) - 0.03, lean(2.68) + 0.03, bevel=0.008), grain='x', lit_at=(0, -0.10, 0.10))
    cx, cz = 0.49, lean(2.62) + 0.215                           # the cord hangs clear of the rungs
    put('iron', [tube([(cx, 2.86, 0.01), (cx, 2.88, cz * 0.6), (cx, 2.80, cz)], 0.009, 7)])
    put('tenementbrass', geo(turn(lathe([(0, -0.010), (0.036, -0.010), (0.028, -0.003), (0.028, 0.003), (0.036, 0.010), (0, 0.010)], 20), 'x', 90)).xf(shift(cx, 2.775, cz)))
    room.spot('pulley', spot(M, cx, 2.775, cz))
    G = shift(cx, 0.36, cz)                                       # where it starts, by the floor
    room.pivot('lantern', spot(M @ G))
    own = dict(to='lantern', lit_at=(0, 0.9, 0.10))
    put('tenementbrass', [lathe([(0, 0.0), (0.040, 0.002), (0.052, 0.012), (0.050, 0.020), (0, 0.020)], 18), lathe([(0.052, 0.126), (0.056, 0.134), (0.036, 0.156), (0.014, 0.170), (0.010, 0.186), (0, 0.190)], 18), geo(turn(ring(0.013, 0.0032, 12, 5), 'x', 90)).xf(shift(0, 0.200, 0)), *[tube([(0.046 * math.cos(a), 0.018, 0.046 * math.sin(a)), (0.047 * math.cos(a), 0.130, 0.047 * math.sin(a))], 0.0034, 5) for a in (TAU * k / 6 for k in range(6))]], G, **own)
    put('gem', lathe([(0, 0.022), (0.022, 0.024), (0.032, 0.050), (0.030, 0.090), (0.016, 0.120), (0, 0.128)], 16), G, tone=0.87, **own)
    put('paper', geo(loft([[(x, y, 0.004 * math.sin(9 * y)) for x, y in ((-0.180, v), (0.180, v))] + [(0.180, v, 0.004 * math.sin(9 * v) - 0.0016), (-0.180, v, 0.004 * math.sin(9 * v) - 0.0016)] for v in (-0.040, -0.115, -0.190, -0.265)])), G, tone=0.75, **own)
    put('tenementbrass', [tube([(s * 0.03, 0.004, 0), (s * 0.12, -0.042, 0.002)], 0.0022, 4) for s in (-1, 1)] + [block(-0.186, 0.186, -0.046, -0.034, -0.005, 0.006, bevel=0.002)], G, **own)
    # What each rung asks, on a board of its own, and a glass that lights as the claim gets by.
    for k, y in enumerate(STEPS):
        B = shift(-0.355, y - 0.02, 0)
        put('tenementgreen', block(-0.50, 0.46, -0.175, 0.175, 0.004, 0.020, bevel=0.004), B, grain='x', dice=0.16)
        put('gilt', join(*[block(-0.485, 0.445, s * 0.160 - 0.0025, s * 0.160 + 0.0025, 0.020, 0.0225, bevel=0) for s in (-1, 1)], *[block(x - 0.0025, x + 0.0025, -0.160, 0.160, 0.020, 0.0225, bevel=0) for x in (-0.485, 0.445)]), B, lit_at=(0, 0, 0.02))
        room.spot('rung%d' % k, frame(M @ B, 0.075, 0, 0.0215))
        L = B @ shift(-0.390, 0, 0.022)
        put('tenementbrass', [geo(turn(lathe([(0.048, 0), (0.050, 0.010), (0.040, 0.020), (0.034, 0.014), (0, 0.004)], 22), 'x', 90))], L)
        put('tenementenamel', geo(turn(lathe([(0.034, 0.012), (0.026, 0.026), (0.012, 0.034), (0, 0.036)], 18), 'x', 90)), L, tone=0.2, lit_at=(0, 0, 0.07))
        room.pivot('glass%d' % k, spot(M @ L))
        put('gem', geo(turn(lathe([(0.0345, 0.012), (0.0265, 0.0268), (0.0125, 0.0348), (0, 0.0368)], 18), 'x', 90)), L, to='glass%d' % k, tone=0.27)
        room.pivot('stop%d' % k, spot(M @ L))
        put('gem', geo(turn(lathe([(0.0345, 0.012), (0.0265, 0.0268), (0.0125, 0.0348), (0, 0.0368)], 18), 'x', 90)), L, to='stop%d' % k, tone=0.06)
    H_ = shift(-0.355, 2.55, 0)
    put(PEAR, prism([(-0.50, -0.10), (0.46, -0.10), (0.46, 0.05), (0.30, 0.10), (-0.02, 0.135), (-0.34, 0.10), (-0.50, 0.05)], 0.004, 0.030, 'z', 0.006), H_, grain='x')
    room.spot('ladderhead', frame(M @ H_, -0.02, 0.0, 0.0312))
    over(M @ shift(-0.355, 0, 0), 0.80, 2.80, 0.34, 13, 1.2)


# -- the south wall: the judge, and the scanner

def judge():
    """A sloped desk with six tags on green cloth, a question on each; over it two scores in lit glass. Turned over, every tag ends in the answer."""
    M = at(7.25, 0, Z1, 180)
    put = put_in(M)
    W, D = 0.93, 0.44
    side = [(0, 0), (D - 0.03, 0), (D - 0.03, 0.80), (D, 0.86), (0.05, 1.02), (0, 1.02)]
    for s in (-1, 1):
        put(MAHOGANY, prism(side, *sorted((s * W, s * (W - 0.035))), 'x', bevel=0.004), grain='y')
    put(MAHOGANY, block(-W + 0.035, W - 0.035, 0.08, 0.84, 0, D - 0.05, bevel=0), grain='x', dice=0.4, only=[(0, 0, -1)])
    put(DARK, block(-W + 0.035, W - 0.035, 0, 0.08, 0, D - 0.08, bevel=0))
    panelled(put, -W + 0.035, W - 0.035, 0.12, 0.78, D - 0.05, 4, MAHOGANY, 'tenementgreen', True)
    tilt = math.degrees(math.atan2(0.16, D - 0.05))
    A = shift(0, 0.865, D + 0.012) @ rot('x', tilt)
    long = 0.445
    put(MAHOGANY, block(-W - 0.012, W + 0.012, -0.022, 0.0, -long, 0.0, bevel=0.006), A, grain='x', dice=0.17)
    put('felt', block(-0.72, 0.72, 0.0, 0.002, -long + 0.045, -0.040, bevel=0), A, dice=0.10, only=[tuple((M @ A)[:3, 1])])
    put(MAHOGANY, join(*[block(-0.75, 0.75, 0.0, 0.017, z - 0.012, z + 0.012, bevel=0.004) for z in (-0.028, -long + 0.034)], *[block(s * 0.735 - 0.013, s * 0.735 + 0.013, 0.0, 0.017, -long + 0.034, -0.028, bevel=0.004) for s in (-1, 1)]), A, grain='x')
    for k in range(6):
        x, z = -0.46 + 0.46 * (k % 3), -0.312 + 0.186 * (k // 3)
        T = A @ place(x, 0.0085, z, 2.2 * math.sin(5 * k + 1))
        room.pivot('tag%d' % k, spot(M @ T))
        room.spot('tag%d' % k, frame(M @ T @ rot('x', -90), 0, 0, 0))
        own = dict(to='tag%d' % k, lit_at=(0, 0.03, 0))
        outline = [(-0.190, -0.056), (-0.168, -0.078), (0.190, -0.078), (0.190, 0.078), (-0.168, 0.078), (-0.190, 0.056)]
        put('tenementenamel', prism(outline, -0.004, 0.004, 'y', 0.0012), T, tone=0.4 + 0.08 * k, **own)
        put('tenementbrass', [geo(ring(0.0095, 0.0032, 10, 4)).xf(shift(-0.170, 0.0, 0))], T, **own)
        put('tenementred', tube([(-0.170, 0.004, 0), (-0.200, 0.006, 0.012), (-0.224, 0.0, 0.004)], 0.0026, 5), T, **own)
    put(MAHOGANY, block(-W - 0.012, W + 0.012, 1.005, 1.030, 0, 0.075, bevel=0.005), grain='x', dice=0.3)
    # The gavel, and a pen.
    V = shift(0.835, 0.905, D - 0.110) @ rot('x', tilt) @ rot('y', 64)
    put(MAHOGANY, [geo(turn(lathe([(0, -0.048), (0.026, -0.048), (0.030, -0.040), (0.030, -0.028), (0.022, -0.020), (0.022, 0.020), (0.030, 0.028), (0.030, 0.040), (0.026, 0.048), (0, 0.048)], 20), 'z', 90)).xf(shift(0, 0.034, 0)), tube([(0, 0.034, 0.020), (0, 0.022, 0.090), (0, 0.014, 0.170)], [0.0085, 0.0075, 0.0110], 9)], V)
    put('tenementbrass', [geo(turn(lathe([(0.0228, -0.007), (0.0245, -0.005), (0.0245, 0.005), (0.0228, 0.007)], 20), 'z', 90)).xf(shift(0, 0.034, 0))], V)
    # The scores: two round glasses in brass on a board, and under them what the judge was shown.
    put('tenementgreen', block(-0.80, 0.80, 1.12, 2.32, 0.004, 0.018, bevel=0), grain='x', dice=0.15, only=[(0, 0, -1)])
    put(MAHOGANY, bars(1.60, 1.20, 1.12, 0.046, 0.034), grain='x', dice=0.3)
    put('gilt', join(*[block(-0.765, 0.765, y - 0.003, y + 0.003, 0.018, 0.021, bevel=0) for y in (1.155, 2.285)], *[block(s * 0.765 - 0.003, s * 0.765 + 0.003, 1.155, 2.285, 0.018, 0.021, bevel=0) for s in (-1, 1)]), lit_at=(0, 0, -0.02))
    for s, name in ((-1, 'recall'), (1, 'specific')):
        C = shift(s * 0.37, 1.83, 0.018)
        put('tenementbrass', geo(turn(lathe([(0.262, 0.0), (0.268, 0.016), (0.250, 0.034), (0.232, 0.040), (0.222, 0.030), (0.216, 0.010)], 48), 'x', 90)), C)
        put('tenementbrass', [geo(ball(0.0085, (0.246 * math.cos(a), 0.246 * math.sin(a), 0.036), 1)) for a in (TAU * k / 16 for k in range(16))], C)
        put('touch', geo(turn(lathe([(0, 0.004), (0.12, 0.0036), (0.218, 0.003)], 36), 'x', 90)), C, lit_at=(0, 0, -0.03))
        room.spot(name, frame(M @ C, 0, 0, 0.012))
    room.spot('scorehead', frame(M, 0, 2.205, 0.0205))
    put('paper', block(-0.60, 0.60, 1.190, 1.475, 0.018, 0.021, bevel=0), dice=0.12, only=[(0, 0, -1)], tone=0.7, lit_at=(0, 0, -0.03))
    put('tenementbrass', [geo(ball(0.0085, (sx * 0.585, y, 0.022), 1, (1, 1, 0.6))) for sx in (-1, 1) for y in (1.205, 1.460)])
    room.spot('notice', frame(M, 0, 1.3325, 0.0218))
    over(M, 1.30, 2.45, 0.32, 13)


def scanner():
    """The engine that was built on a Wednesday and deleted the same day: four hoppers, a drum, a boiler, wheels, in a case. Its lever sends all of it down into the
    cabinet, and there is the one page on the board behind that does its work."""
    M = at(10.05, 0, Z1, 180)
    put = put_in(M)
    W, D, T = 0.94, 0.53, 0.92
    put(EBONY, block(-W, W, 0.07, T - 0.03, D - 0.030, D, bevel=0.003), grain='x', dice=0.35)
    put(EBONY, [block(*sorted((s * W, s * (W - 0.03))), 0.07, T - 0.03, 0, D - 0.03, bevel=0.003) for s in (-1, 1)], grain='y', dice=0.4)
    put(DARK, block(-W, W, 0, 0.07, 0, D - 0.04, bevel=0))
    panelled(put, -W + 0.02, W - 0.20, 0.11, T - 0.06, D, 3, EBONY, 'tenementgreen')
    a, b, c, d = -0.80, 0.80, 0.045, 0.455                       # the well it goes down into
    put(EBONY, join(block(-W - 0.02, a, T - 0.03, T, 0, D + 0.02, bevel=0.006), block(b, W + 0.02, T - 0.03, T, 0, D + 0.02, bevel=0.006), block(a, b, T - 0.03, T, d, D + 0.02, bevel=0.006), block(a, b, T - 0.03, T, 0, c, bevel=0)), grain='x', dice=0.3)
    put('tenementmahogany', [block(a, b, 0.10, T - 0.03, c - 0.012, c, bevel=0), block(a, b, 0.10, T - 0.03, d, d + 0.012, bevel=0)], grain='x', dice=0.25)      # the shaft it goes down, boarded, with a lamp in it
    put('tenementmahogany', [block(a - 0.012, a, 0.10, T - 0.03, c, d, bevel=0), block(b, b + 0.012, 0.10, T - 0.03, c, d, bevel=0)], grain='y', dice=0.25)
    put(DARK, block(a, b, 0.09, 0.10, c, d, bevel=0), dice=0.3, only=[(0, 1, 0)])
    room.area(LAMP, spot(M, 0, T - 0.05, 0.40), spot(M, 0, 0.35, 0.10), 1.3, 0.05, 5 if DAY else 6)
    put('tenementbrass', [block(a, b, T, T + 0.004, z - 0.006, z + 0.006, bevel=0) for z in (c, d)] + [block(x - 0.006, x + 0.006, T, T + 0.004, c, d, bevel=0) for x in (a, b)])
    # Its case.
    top = 2.36
    put('tenementgreen', block(-0.86, 0.86, T, top, 0.004, 0.022, bevel=0), grain='x', dice=0.13, only=[(0, 0, -1)], lit_at=(0, 0, -0.45))
    for s in (-1, 1):
        put(EBONY, block(*sorted((s * 0.86, s * 0.90)), T, top, 0, 0.34, bevel=0.006), grain='y', dice=0.35)
        put('gilt', block(*sorted((s * 0.875, s * 0.885)), T + 0.04, top - 0.20, 0.336, 0.3490, bevel=0.0015))
    arc = [(0.86 * math.cos(t), top - 0.13 + 0.10 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]
    put(EBONY, prism([*arc, (-0.86, top - 0.13), (-0.86, top + 0.02), (0.86, top + 0.02), (0.86, top - 0.13)], 0.300, 0.336, 'z'))
    prof = [(0.34, 0.0), (0.365, 0.02), (0.37, 0.05), (0.42, 0.085), (0.43, 0.12), (0.0, 0.12), (0.0, 0.0)]
    put(EBONY, loft([[(x * (0.90 + max(0, z - 0.34)), top + v, z) for z, v in prof] for x in np.linspace(-1, 1, 7)]), grain='x')
    put(EBONY, block(-0.30, 0.30, top + 0.12, top + 0.29, 0.27, 0.30, bevel=0.008), grain='x')
    put('tenementbrass', bars(0.55, 0.115, top + 0.147, 0.008, 0.305, 0.298))
    room.spot('scanhead', frame(M, 0, top + 0.2045, 0.3012))
    room.area(LAMP, spot(M, 0, top - 0.04, 0.27), spot(M, 0, 1.4, 0.10), 1.5, 0.05, 11 if DAY else 17)
    room.area(LAMP, spot(M, 0, 2.20, 0.95), spot(M, 0, 1.25, 0.20), 1.3, 0.25, 14 if DAY else 13)
    # The one page behind it all.
    put('paper', loft([[(-0.282, y, 0.036 + 0.004 * math.sin(4 * y)), (0.197, y, 0.036 + 0.004 * math.sin(4 * y)), (0.197, y, 0.030), (-0.282, y, 0.030)] for y in np.linspace(1.135, 1.862, 7)]), lit_at=(0, 0, -0.45), tone=0.8, only=[(0, 0, -1)])
    put('tenementred', geo(ball(0.0135, (-0.0425, 1.838, 0.043), 1, (1, 1, 0.7))), lit_at=(0, 0, -0.45))
    room.spot('slip', frame(M, -0.0425, 1.495, 0.0412))
    room.spot('ghost', frame(M, 0, 1.42, 0.0228))                 # on the board, what the engine kept the light from
    # The engine.
    room.pivot('engine', spot(M, 0, T, 0.25))
    e = put_in(M, to='engine', lit_at=(0, 0.05, -0.62), only=[(0, 0, -1), (0.94, 0, -0.34), (-0.94, 0, -0.34), (0, 1, 0), (0, -0.94, -0.34)])      # lit as if it stood before its case: in it, half of it would be black. It has no back: that is to the board
    e('iron', join(block(-0.76, 0.76, T + 0.006, T + 0.046, 0.075, 0.425, bevel=0.006)), dice=0.3)
    # What it measured, on a panel of six dials; the panel hides what is pinned up behind.
    e('tenementred', block(-0.300, 0.215, T + 0.046, 1.872, 0.075, 0.095, bevel=0.004))
    e('tenementbrass', join(*[block(-0.292, 0.207, y - 0.003, y + 0.003, 0.095, 0.0975, bevel=0) for y in (1.352, 1.862)], *[block(x - 0.003, x + 0.003, 1.352, 1.862, 0.095, 0.0975, bevel=0) for x in (-0.289, 0.204)]))
    for k in range(6):
        x, y = -0.206 + 0.1635 * (k % 3), 1.745 - 0.232 * (k // 3)
        e('tenementbrass', geo(turn(lathe([(0.070, 0.0), (0.072, 0.012), (0.064, 0.018), (0.058, 0.006)], 26), 'x', 90)), shift(x, y, 0.095))
        e('tenementenamel', geo(turn(lathe([(0, 0.006), (0.060, 0.006)], 26), 'x', 90)), shift(x, y, 0.095))
        e('soot', prism([(-0.0035, -0.012), (0.0035, -0.012), (0.0008, 0.046), (-0.0008, 0.046)], 0.0085, 0.0105, 'z', 0), shift(x, y - 0.008, 0.095) @ rot('z', (-62, 18, 48, -35, 70, -8)[k]))
        room.spot('dial%d' % k, frame(M, x, y - 0.092, 0.0965))
    e('tenementbrass', [geo(turn(lathe([(0.009, 0), (0.007, 0.005), (0, 0.005)], 6), 'x', 90)).xf(shift(x, y, 0.095)) for x in (-0.272, 0.187) for y in (1.842, 1.372, 1.330, 1.000)])
    e('ironworn', [prism([(-0.075, 0.0), (0.075, 0.0), (0.022, 0.185), (0.022, 0.215), (-0.022, 0.215), (-0.022, 0.185)], 0.368, 0.382, 'z', 0.002)], shift(0.480, T + 0.046, 0))      # what the great wheel turns in
    # The drum its long strip of findings comes off, between two cast cheeks.
    for z in (0.135, 0.395):
        e('tenementred', prism([(-0.150, T + 0.046), (-0.050, 1.150), (-0.052, 1.185), (-0.030, 1.212), (0.030, 1.212), (0.052, 1.185), (0.050, 1.150), (0.150, T + 0.046), (0.105, T + 0.046), (0.030, 1.115), (-0.030, 1.115), (-0.105, T + 0.046)], z - 0.010, z + 0.010, 'z', 0.003))
    e('tenementbrass', [geo(turn(lathe([(0, -0.020), (0.020, -0.020), (0.024, -0.012), (0.024, 0.0), (0, 0.004)], 14), 'x', 90)).xf(shift(0, 1.165, 0.418))])
    e('paper', geo(turn(lathe([(0, -0.112), (0.118, -0.112), (0.122, -0.107), (0.122, 0.107), (0.118, 0.112), (0, 0.112)], 26), 'x', 90)), shift(0, 1.165, 0.265), tone=0.7)
    e('tenementbrass', [geo(turn(lathe([(0.0, -0.006), (0.134, -0.006), (0.134, 0.006), (0, 0.006)], 28), 'x', 90)).xf(shift(0, 1.165, z)) for z in (0.150, 0.380)])
    e('paper', loft([[(-0.105 - 0.11 * t - 0.012 * math.sin(5 * t), 1.215 - 0.235 * t ** 0.7 + 0.012 * math.sin(7 * t), z) for z in (0.165, 0.366)] + [(-0.105 - 0.11 * t - 0.012 * math.sin(5 * t) + 0.002, 1.215 - 0.235 * t ** 0.7 + 0.012 * math.sin(7 * t) - 0.002, z) for z in (0.366, 0.165)] for t in np.linspace(0, 1, 10)]), tone=0.8)      # what it had to say
    # Its boiler, riveted, with a gauge.
    P = shift(-0.52, T + 0.046, 0.25)
    e('domus-copper', lathe([(0.135, 0.0), (0.135, 0.05), (0.128, 0.06), (0.128, 0.40), (0.126, 0.430), (0.118, 0.462), (0.104, 0.490), (0.084, 0.513), (0.060, 0.532), (0.044, 0.545), (0.039, 0.560), (0.040, 0.600), (0.050, 0.618), (0.052, 0.630), (0.048, 0.640), (0, 0.640)], 32), P)
    e('tenementbrass', [geo(ring(0.1300, 0.0065, 30, 4)).xf(shift(0, y, 0)) for y in (0.10, 0.24, 0.38)], P)
    e('tenementbrass', [geo(ball(0.0062, (0.130 * math.cos(a), y, 0.130 * math.sin(a)), 0)) for y in (0.075, 0.405) for a in (TAU * k / 18 for k in range(18)) if math.sin(a) > -0.3], P)
    e('tenementbrass', [geo(turn(lathe([(0.052, 0.0), (0.056, 0.012), (0.048, 0.020), (0.044, 0.012)], 28), 'x', 90)).xf(shift(0, 0.31, 0.122)), tube(S.curve([(0.0, 0.62, 0.0), (0.02, 0.68, 0.0), (0.06, 0.72, -0.01), (0.13, 0.735, -0.04), (0.19, 0.715, -0.09), (0.215, 0.70, -0.15)], 2), 0.020, 11), *[geo(ring(0.025, 0.006, 14, 5)).xf(shift(*q) @ rot('z', w_)) for q, w_ in (((0.0, 0.640, 0), 0), ((0.215, 0.70, -0.148), 0))]], P)
    e('tenementenamel', geo(turn(lathe([(0, 0.0125), (0.045, 0.0125)], 24), 'x', 90)).xf(shift(0, 0.31, 0.122)), P)
    e('tenementred', prism([(-0.004, -0.010), (0.004, -0.010), (0.0, 0.036)], 0.0135, 0.0165, 'z', 0), P @ shift(0, 0.31, 0.122) @ rot('z', -58))
    # Four hoppers, one for each language it could read, and the pipe under them.
    for k in range(4):
        Q = shift(0.275 + 0.137 * k, 1.60, 0.20 + 0.05 * (k % 2))
        e(('tenementblue', 'tenementamber', 'verde', 'tenementred')[k], lathe([(0.014, -0.080), (0.018, -0.040), (0.062, 0.050), (0.066, 0.090), (0.060, 0.090), (0.056, 0.052), (0.010, -0.040)], 18), Q)
        e('tenementbrass', [geo(ring(0.0645, 0.0048, 24, 5)).xf(shift(0, 0.090, 0)), tube([(0, -0.070, 0), (0, -0.16, 0), (0, -0.20, 0.25 - (0.20 + 0.05 * (k % 2)))], 0.011, 8)], Q)
    e('tenementbrass', [tube([(0.21, 1.40, 0.25), (0.45, 1.40, 0.25), (0.70, 1.40, 0.25)], 0.021, 11), geo(ball(0.030, (0.70, 1.40, 0.25), 2)), *[tube([(x, T + 0.046, 0.25), (x, 1.40, 0.25)], 0.012, 8) for x in (0.33, 0.68)]])
    room.pivot('cogone', spot(M, 0.480, 1.165, 0.405))
    put('tenementbrass', gear(0.150, 24, 0.022, 6, 0.16), shift(0.480, 1.165, 0.405), to='cogone', lit_at=(0, 0.05, -0.62), only=[(0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)])
    e('ironworn', gear(0.070, 11, 0.022, 6, 0.16), shift(0.268, 1.105, 0.392))      # out of gear with the great one, behind it: it stands still, and is one draw less
    e('iron', [tube([(0.480, 1.165, 0.25), (0.480, 1.165, 0.44)], 0.011, 8), tube([(0.268, 1.105, 0.25), (0.268, 1.105, 0.43)], 0.009, 8), block(0.24, 0.52, T + 0.046, 1.00, 0.24, 0.28, bevel=0.004)])
    # The lever at its right hand.
    room.pivot('lever', spot(M, W - 0.09, 0.60, D + 0.030))
    put('iron', prism([(-0.045, 0.40), (0.045, 0.40), (0.045, 0.80), (-0.045, 0.80)], D, D + 0.008, 'z', 0.002), shift(W - 0.09, 0, 0))
    put('soot', block(-0.010, 0.010, 0.43, 0.77, D + 0.008, D + 0.009, bevel=0), shift(W - 0.09, 0, 0), only=[(0, 0, -1)])
    put('ironworn', [tube([(0, 0, -0.02), (0, 0.06, 0.055), (0, 0.13, 0.100)], [0.010, 0.0095, 0.0085], 9)], shift(W - 0.09, 0.60, D + 0.030), to='lever')
    put('tenementred', geo(ball(0.026, (0, 0.142, 0.108), 2)), shift(W - 0.09, 0.60, D + 0.030), to='lever')


# -- the end of the room

HEAD = (8.62, 1.185, Z0 + 0.165, -27.0)                         # the logician: his pillar's middle, how high it is, and which way his shoulders are turned, degrees: to whoever comes in (tenement.js BUST)
# The foot under him was turned, so it is turned again here to the circles that fit the scan best, about a middle that lies behind the axis of the head. Radius, height
FOOT, MIDDLE, SEAT = [(0.1145, 0.0), (0.1168, 0.004), (0.1168, 0.015), (0.1110, 0.0215), (0.0930, 0.030), (0.0800, 0.044), (0.0785, 0.054), (0.0850, 0.061), (0.0935, 0.068), (0.0945, 0.077), (0.0915, 0.0900), (0.0880, 0.0935), (0.0450, 0.0940)], (-0.0105, -0.0580), 0.0940


def logician():
    """Between the trial and the ladder, on a pillar as such heads were set on: Chrysippos, a museum's scan of a cast of his portrait (scan.py, ../SOURCES.md)."""
    x, top, z, gaze = HEAD
    M = at(x, 0, z)
    square = lambda rows: loft([[(sx * w, y, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in rows])      # noqa: E731
    room.add('marble', tkit.bev(square([(0.0, 0.158), (0.085, 0.158)]), 0.005), M, grain='x', dice=0.2)
    room.add('marble', square([(0.085, 0.150), (0.098, 0.151), (0.112, 0.143), (0.126, 0.132)]), M, grain='x')
    room.add('marble', tkit.bev(square([(0.122, 0.126), (top - 0.082, 0.126)]), 0.004), M, dice=0.17)
    room.add('marble', square([(top - 0.086, 0.131), (top - 0.076, 0.133), (top - 0.062, 0.145), (top - 0.046, 0.150)]), M, grain='x')
    room.add('marble', tkit.bev(square([(top - 0.046, 0.157), (top, 0.157)]), 0.005), M, grain='x', dice=0.1)
    room.add('marble', lathe(FOOT, 32), M @ shift(0, top, 0))
    room.spot('name', frame(M, 0, top - 0.200, 0.1268))
    G = M @ shift(0, top, 0) @ rot('y', gaze) @ shift(-MIDDLE[0], 0, -MIDDLE[1])
    room.pivot('bust', spot(G))
    skin = cast('chrysippos')
    T, N = skin.L.reshape(-1, 3), skin.N.reshape(-1, 3, 3)
    mid, way = skin.V[T].mean(axis=1) @ G[:3, :3].T + G[:3, 3], N.mean(axis=1) @ G[:3, :3].T
    eyes = np.array([(a, y, b) for a in np.linspace(X0, X1 - 0.6, 9) for y in (1.1, 1.6, 2.5) for b in (Z0 + 0.30, Z0 + 0.8, MID, Z1 - 0.5)])
    met = np.max((eyes[None] - mid[:, None]) @ way[:, :, None], axis=1)[:, 0] > 0.0      # his back is to the wall, and nobody comes round him
    keep = met & np.all(skin.V[T][:, :, 1] > SEAT - 0.010, axis=1)
    room.add('statuary', type(skin)(skin.V, T[keep], N[keep].reshape(-1, 3), skin.K.reshape(-1, 3)[keep].ravel(), skin.ramp, skin.finish), G, to='bust')
    room.close = ['bust']
    over(at(x, 0, Z0), 0.46, 2.26, 0.42, 2.4, 0.75)
    room.area(LAMP, (x - 0.62, 2.20, Z0 + 1.05), (x - 0.05, top + 0.36, z + 0.10), 0.12, 0.12, 1.5 if DAY else 1.5, spread=30)      # the same lamp's light as his face has it: more of it from one side


ROLL = (8.615, Z1 - 0.114, 13.0, 1.344, 0.77, 0.551)            # the papyrus: its board's middle, how far that is turned to the door, degrees, its foot, how wide and how high it lies open (tenement.js SCROLL)


def papyrus():
    """Between the judge and the scanner, on a board like the others, turned a little to whoever comes in: a roll of papyrus on its two rods, open at the weighing of a heart. The site lays the picture on it."""
    x, z, turned_, y0, w, h = ROLL
    M = at(x, 0, z, 180 + turned_)
    put = put_in(M)
    a, b = 1.225, 2.075
    put('tenementgreen', block(-0.465, 0.465, a, b, 0.004, 0.018, bevel=0), grain='x', dice=0.13, only=[(0, 0, -1)])
    put(MAHOGANY, bars(0.93, b - a, a, 0.026, 0.034), grain='x', dice=0.3)
    put('gilt', join(*[block(-0.456, 0.456, y - 0.002, y + 0.002, 0.018, 0.0205, bevel=0) for y in (a + 0.017, b - 0.017)], *[block(s * 0.456 - 0.002, s * 0.456 + 0.002, a + 0.017, b - 0.017, 0.018, 0.0205, bevel=0) for s in (-1, 1)]), lit_at=(0, 0, -0.02))
    for y in (a - 0.026, b + 0.014):                            # the case that holds it off the wall
        put(MAHOGANY, prism([(-0.485, 0.004), (0.485, 0.004), (-0.435, -0.212)], y, y + 0.012, 'y', 0), grain='x')
    y1, out = y0 + h, 0.058
    sag = lambda u: 0.028 + 0.013 * (1 - u * u) + 0.0022 * math.sin(7.0 * u + 0.6)      # what is painted is on the inside of the roll, so the sheet comes out from behind its rods  # noqa: E731
    put('paper', loft([[(0.5 * w * u, y, sag(u)) for y in np.linspace(y0, y1, 4)] + [(0.5 * w * u, y, sag(u) - 0.0016) for y in np.linspace(y1, y0, 4)] for u in np.linspace(-1, 1, 17)]), tone=0.5, only=[(0, 0, -1)])
    for s, r in ((-1, 0.034), (1, 0.027)):                       # what is rolled up on either side: more is still to come on the left
        P = shift(s * (0.5 * w + 0.004), 0, out)
        put('paper', lathe([(0.006, y0 + 0.002), (r, y0 + 0.002), (r * 1.03, y0 + 0.5 * h), (r, y1 - 0.002), (0.006, y1 - 0.002)], 18), P, tone=0.2)      # its outside, which is bare
        put('horn', [lathe([(0, e_ - g * 0.049), (0.0070, e_ - g * 0.0475), (0.0115, e_ - g * 0.043), (0.0130, e_ - g * 0.036), (0.0115, e_ - g * 0.029), (0.0075, e_ - g * 0.024), (0.0075, e_)][::g], 16) for e_, g in ((y0, 1), (y1, -1))], P, tone=0.22)
        put('tenementbrass', [tube([(0, y, 0.016 - out), (0, y, 0.0)], 0.0042, 6) for y in (y0 - 0.014, y1 + 0.014)], P)      # the pegs it hangs on
    room.spot('weighhead', frame(M, 0, 2.006, 0.0205))
    room.spot('weighfoot', frame(M, 0, 1.279, 0.0205))
    over(M, 0.66, 2.27, 0.34, 8.5 if DAY else 3.6, 0.62)


def rolls():
    """Either side of the window, a case of pigeonholes with all that has been copied: rolls by day, bound books after hours."""
    q = rng('rolls')
    for side, z in ((-1, 108.80), (1, 111.75)):
        M = at(X1, 0, z, 270)
        put = put_in(M)
        W, D, T = 0.59, 0.34, 2.46
        put(DARK, block(-W, W, 0.0, 0.07, 0, D - 0.03, bevel=0))
        put(WOOD, block(-W, W, 0.07, 0.62, 0, D, bevel=0.003), grain='x', dice=0.3)
        panelled(put, -W, W, 0.10, 0.60, D, 2, WOOD, 'tenementgreen', True)
        put(DARK, block(-W, W, 0.62, T, 0, 0.010, bevel=0), only=[(-1, 0, 0)])
        cols, rows_ = 4, 6
        cw, rh = 2 * W / cols, (T - 0.62) / rows_
        put(WOOD, [block(-W + cw * k - 0.009, -W + cw * k + 0.009, 0.62, T, 0.012, D - 0.012, bevel=0) for k in range(1, cols)] + [block(s * W - 0.016, s * W + 0.016, 0.62, T, 0, D, bevel=0.004) for s in (-1, 1)], grain='y', dice=0.35)
        put(WOOD, [block(-W, W, 0.62 + rh * k - 0.010, 0.62 + rh * k + 0.010, 0.012, D - (0.0 if k in (0, rows_) else 0.006), bevel=0.003) for k in range(rows_ + 1)], grain='x', dice=0.3)
        put(WOOD, loft([[(x * (W + max(0, z_ - D)), T + v, z_) for z_, v in ((D, 0.0), (D + 0.015, 0.02), (D + 0.05, 0.055), (D + 0.055, 0.085), (0.0, 0.085), (0.0, 0.0))] for x in np.linspace(-1, 1, 5)]), grain='x')
        put('gilt', tube([(-W - 0.012, T + 0.014, D + 0.012), (W + 0.012, T + 0.014, D + 0.012)], 0.005, 6))
        for i in range(cols):
            for j in range(rows_):
                # Each hole is lined by itself: boards that ran on behind the shelves would take their light from corners no lamp reaches.
                a, b, c, d = -W + cw * i + 0.012, -W + cw * (i + 1) - 0.012, 0.62 + rh * j + 0.013, 0.62 + rh * (j + 1) - 0.013
                put(PEAR if DAY else WOOD, [block(a, b, c, d, 0.010, 0.013, bevel=0), block(a - 0.002, a, c, d, 0.016, D - 0.018, bevel=0), block(b, b + 0.002, c, d, 0.016, D - 0.018, bevel=0)], grain='y', tone=upright(i * 7 + j), only=[(-1, 0, 0), (0, 0, -1), (0, 0, 1)])
                x, y = -W + cw * (i + 0.5), 0.63 + rh * j
                lift = (-0.10, 0.0, 0)
                if DAY:
                    r = 0.034
                    n = int(3 + 2.6 * q.random())
                    for k, (dx, dy) in enumerate(((-0.074, 0), (0.0, 0), (0.074, 0), (-0.037, 0.062), (0.037, 0.062))[:n]):
                        back = 0.04 * q.random()
                        tone = q.random()
                        put('parch', geo(turn(lathe([(r, -0.0005), (r, -0.20)], 14), 'x', 90)), shift(x + dx, y + 0.012 + r + dy, D - 0.035 - back), tone=tone, lit_at=lift)
                        put('card', face(2.06 * r, 2.06 * r), shift(x + dx, y + 0.012 - 0.03 * r + dy, D - 0.035 - back), face=True, tone=0.52 + 0.48 * tone, lit_at=lift)      # its end: the site draws how it is wound, and cuts it round (tenement.js)
                    if (i * 2 + j) % 3 == 1:
                        S_ = shift(x + 0.004, y + 0.046, D - 0.014) @ rot('z', 14 * (q.random() - 0.5))      # a tag of red leather on its string
                        put('tenementred', prism([(-0.013, -0.066), (0.013, -0.066), (0.013, -0.024), (0.006, -0.014), (-0.006, -0.014), (-0.013, -0.024)], 0, 0.0016, 'z', 0), S_, lit_at=lift)
                        put('rope', tube([(0, -0.018, 0.001), (0.001, 0.004, -0.004), (0, 0.012, -0.030)], 0.0011, 4), S_, lit_at=lift)
                else:
                    u = -cw / 2 + 0.022
                    while u < cw / 2 - 0.055:
                        th, h = 0.028 + 0.022 * q.random(), 0.17 + 0.075 * q.random()
                        if q.random() < 0.71:
                            mat = q.choice(('tenementmahogany', 'tenementgreen', 'leather', 'tenementmahogany', 'tenementebony', 'tenementpear'))
                            put(mat, geo(loft([[(t * th / 2, y_, 0.016 * math.sqrt(max(0.0, 1 - t * t)))for t in (-1, -0.42, 0.42, 1)] + [(th / 2, y_, -0.16), (-th / 2, y_, -0.16)] for y_ in (0.0, h)])), shift(x + u + th / 2, y + 0.010, D - 0.060) @ rot('z', 3 * (q.random() - 0.5)), tone=q.random(), lit_at=lift)
                            if q.random() < 0.8:
                                put('gilt', block(-th / 2, th / 2, h * 0.74, h * 0.74 + 0.007, 0.0, 0.0172, bevel=0), shift(x + u + th / 2, y + 0.010, D - 0.060), only=[(-1, 0, 0)], lit_at=lift)
                        u += th + 0.003
        room.area(LAMP, spot(M, 0, 2.95, 0.95), spot(M, 0, 1.35, 0.15), 0.9, 0.15, 7 if DAY else 11)
        room.spot('case%d' % (side > 0), frame(M, 0, T + 0.045, D + 0.0535))
        if side < 0:                                             # on its top, what did not fit
            put('glaze', jug(0.27, 0.085, 0.036, 0.048, 22), shift(-0.30, T + 0.085, 0.17), tone=0.1 if DAY else 0.6)
        put('rope', geo(ring(0.105, 0.012, 16, 5)).xf(shift(0.24, T + 0.10, 0.17)))
        put('parch', [geo(turn(cylinder(0.034, 0.46, (0, 0, 0), 12, 0.003), 'z', 90)).xf(shift(0.24, T + 0.122 + dy, 0.17 + dz) @ rot('y', 9 * dz / 0.03)) for dy, dz in ((0, -0.034), (0, 0.034), (0.058, 0.0))])


def evergreen():
    """Before the window, in a box: a clipped fir. By day it is only green; after hours it is hung with lights."""
    M = at(11.75, 0, MID)
    q = rng('fir')
    B = 0.27
    room.add('tenementgreen', loft([[(sx * w, y, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0.06, B * 0.88), (0.44, B))]), M, grain='x', dice=0.15)
    room.add(WOOD, [block(sx * B * 0.95 - 0.028, sx * B * 0.95 + 0.028, 0.0, 0.485, sz * B * 0.95 - 0.028, sz * B * 0.95 + 0.028, bevel=0.007) for sx in (-1, 1) for sz in (-1, 1)], M)
    room.add(WOOD, tkit.ring_moulding([(0.0, 0.425), (0.022, 0.425), (0.026, 0.440), (0.026, 0.462), (-0.025, 0.462), (-0.025, 0.425)], -B, B, -B, B), M, grain='x')
    room.add('tenementbrass', [geo(ball(0.026, (sx * B * 0.95, 0.505, sz * B * 0.95), 2)) for sx in (-1, 1) for sz in (-1, 1)], M)
    room.add('soot', block(-B + 0.02, B - 0.02, 0.40, 0.415, -B + 0.02, B - 0.02, bevel=0), M, only=[(0, 1, 0)])
    room.add('oakdark', tube([(0, 0.40, 0), (0.008, 0.80, 0.004), (0, 1.9, 0)], [0.036, 0.030, 0.008], 9), M)
    room.add('tenementfir', lathe([(0.0, 0.76), (0.11, 0.74), (0.09, 1.00), (0.06, 1.40), (0.02, 1.75), (0, 1.85)], 9), M, tone=0.02)      # what is dark between its boughs
    foot, head = 0.62, 2.16
    n = 800 if DAY else 400
    card = lambda w, h: tkit.Geo(np.array([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], dtype=float), np.array([0, 1, 2, 3], dtype=np.int64), np.array([4], dtype=np.int64))
    for k in range(n):
        t = 1 - math.sqrt(1 - (k + 0.5) / n * 0.985)
        y = foot + (head - foot) * t
        a = 2.39996 * k
        tier = 0.5 + 0.5 * math.cos(t * TAU * 5.5)
        deep_ = k % 4 == 3                                        # one in four stands further in, and fills it
        r = (0.44 * (1 - t) ** 0.92 * (0.80 + 0.20 * tier) + 0.015) * (0.60 if deep_ else 1.0)
        long = 0.21 * (1 - 0.45 * t)
        P = M @ place(0, y, 0, math.degrees(a)) @ shift(0, 0, r - long * 0.62) @ rot('x', 90 + 14 - 34 * t + 16 * (q.random() - 0.5)) @ rot('y', 50 * (q.random() - 0.5))
        tone = float(np.clip((0.12 if deep_ else 0.34) + 0.40 * tier + 0.25 * q.random(), 0, 1))
        for back in (0, 1):
            room.add('back', card(long * 0.74, long), P @ (rot('y', 180) if back else np.eye(4)), tone=tone, face=True, soft=True, lit_at=(P[0, 1] * 0.16, 0.05, P[2, 1] * 0.16))
    coat = 110 if DAY else 84
    for k in range(coat):                                        # an inner coat that looks outward, so that nothing of the stem shows between the boughs
        t = (k + 0.5) / coat
        P = M @ place(0, foot + 0.02 + (head - foot - 0.22) * t, 0, 137.5 * k) @ shift(0, 0, 0.030 + 0.20 * (1 - t)) @ rot('x', -18) @ rot('z', 180 + 40 * (q.random() - 0.5)) @ shift(0, -0.10, 0)
        room.add('back', card(0.20 - 0.07 * t, 0.24 - 0.08 * t), P, tone=0.20 + 0.22 * q.random(), face=True, soft=True, lit_at=(P[0, 2] * 0.35, 0.05, P[2, 2] * 0.35))
    for k in range(26):                                         # its leader, close set and turned up
        t = k / 25
        P = M @ place(0, head - 0.30 + 0.24 * t, 0, 137.5 * k) @ shift(0, 0, 0.004) @ rot('x', 62 - 50 * t)
        for back in (0, 1):
            room.add('back', card(0.075, 0.135 - 0.02 * t), P @ (rot('y', 180) if back else np.eye(4)), tone=0.62 + 0.3 * q.random(), face=True, soft=True, lit_at=(P[0, 1] * 0.2, 0.05, P[2, 1] * 0.2))
    if DAY:
        # The wheel of lamps has the desk between: this is what reaches the tree.
        room.point(LAMP, spot(M, 0.10, 1.35, 1.05), 9, 0.30)
        for k in range(34):                                     # and what else a midwinter tree has by daylight: berries
            t = (k + 0.5) / 36
            a, r = 2.39996 * k + 1.1, 0.445 * (1 - t) ** 0.92 + 0.008
            room.add('tenementred', geo(ball(0.0175, (0, 0, 0), 1)), M @ shift(1.02 * r * math.cos(a), foot + 0.02 + (head - foot) * t, r * math.sin(a)), lit_at=(-0.10, 0.03, 0))
        for k in range(9):                                      # its cones
            t = 0.12 + 0.78 * k / 9
            a, r = 2.39996 * k * 3 + 0.6, 0.44 * (1 - t) ** 0.92
            room.add('oak', lathe([(0, 0), (0.014, 0.006), (0.019, 0.022), (0.014, 0.046), (0, 0.060)], 9), M @ shift(r * math.cos(a), foot + (head - foot) * t - 0.055, r * math.sin(a)), tone=0.5)
    else:
        lights = []
        for k in range(44):
            t = (k + 0.5) / 46
            a, r = TAU * 6.2 * (1 - (1 - t) ** 1.5), 0.455 * (1 - t) ** 0.92 + 0.012
            p = (r * math.cos(a), foot + 0.03 + (head - foot) * t, r * math.sin(a))
            room.add('gem', lathe([(0, -0.024), (0.013, -0.013), (0.0165, 0.0), (0.009, 0.015), (0, 0.021)], 5), M @ shift(*p), tone=(0.87, 0.06, 0.87, 0.47)[k % 4], ghost=True)
            lights.extend(spot(M, *p))
        room.spot('firlights', lights)
        room.point(LAMP, spot(M, -0.62, 1.10, 0.0), 22, 0.30)
        room.point(LAMP, spot(M, 0.0, 1.0, 0.75), 6, 0.25)
        room.point(LAMP, spot(M, 0.0, 1.0, -0.75), 6, 0.25)
    star = [((0.075 if j % 2 == 0 else 0.030) * math.sin(TAU * j / 10), (0.075 if j % 2 == 0 else 0.030) * math.cos(TAU * j / 10)) for j in range(10)]
    if not DAY:
        room.add('gem', loft([[(0.02 * x, 0.02 * y, -0.022) for x, y in star], [(x, y, 0.0) for x, y in star], [(0.02 * x, 0.02 * y, 0.022) for x, y in star]]), M @ place(0, head + 0.10, 0, 270), tone=0.87, ghost=True)
        room.spot('star', spot(M, 0, head + 0.10, 0))


def drying():
    """Fresh copies, pegged on cords along both sides to dry."""
    q = rng('drying')
    for z, side in ((Z0 + 0.62, 1), (Z1 - 0.62, -1)):
        a, b = 5.75, 11.25
        y = CEIL - BEAM - 0.04
        room.add('rope', tube([(a + (b - a) * t, y - 0.07 * math.sin(math.pi * t * 5) ** 2, z) for t in np.linspace(0, 1, 21)], 0.0045, 5))
        x = a + 0.28
        while x < b - 0.2:
            t = (x - a) / (b - a)
            yy = y - 0.07 * math.sin(math.pi * t * 5) ** 2
            w, h = 0.24 + 0.05 * q.random(), 0.34 + 0.07 * q.random()
            ph = 6 * q.random()
            M = place(x, yy + 0.004, z, 0 if side > 0 else 180) @ rot('y', 16 * (q.random() - 0.5))
            sheet_ = lambda s: tkit.Geo(np.array([(w * (u - 0.5) * s, -h * v, 0.018 * math.sin(3.0 * v + ph) * v + 0.008 * math.sin(4 * u + ph) * v) for v in (1, 0.66, 0.33, 0) for u in (0, 0.5, 1)], dtype=float), np.array([i for r_ in range(3) for c_ in range(2) for i in (r_ * 3 + c_, r_ * 3 + c_ + 1, r_ * 3 + c_ + 4, r_ * 3 + c_ + 3)], dtype=np.int64), np.full(6, 4, dtype=np.int64))
            tone = 0.48 * q.random()                            # over a half it would be a roll's end (tenement.js)
            room.add('card', sheet_(1), M, face=True, tone=tone)
            room.add('card', sheet_(-1), M @ shift(0, 0, -0.001), face=True, tone=tone)
            room.add('oak', [block(dx - 0.006, dx + 0.006, -0.030, 0.022, -0.009, 0.009, bevel=0) for dx in (-w * 0.36, w * 0.36)], M, only=[(0, 0, -1), (0, 0, 1)])
            x += w + 0.10 + 0.16 * q.random()


def corners():
    for z, s in ((108.42, 1), (112.13, -1)):                     # behind the leaves as they stand open
        room.add('clay', jug(0.46, 0.17, 0.070, 0.090, 20), shift(5.05, 0, z), tone=0.4)


fabric()
hanging()
sconces()
desk()
trial()
ladder()
judge()
scanner()
logician()
papyrus()
rolls()
evergreen()
drying()
corners()
room.spot('flames', LIT)
room.write(FOLDER)
