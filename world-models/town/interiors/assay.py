# The assay room's inside (rooms.py 'assay'), at the south end of the west row: whether a thing is what it is said to be is found out here. In the middle one
# gold cup on a drum of marble, and round it three screens, each with a judge's stool behind it, so that nobody judges by what another saw. On the
# north wall the touchstone wheel with its ten lamps; behind the far screen the place where the cup is poured a second time by somebody who has not
# seen the first; on the south wall the ledger, over it an old painting of a smith's work held up before the one it is for (assay.js draws it), and at its
# right an emperor whose head was struck on gold; in the corner the furnace. After hours the cup is a dragon's egg, and the judges are at their places.
#
#   blender --background --python assay.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the ground; src/world/village/interiors/plan.js has the same stands as solids. The door is
# to the east, so the back wall is at X0 and the front at X1.
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import parts                                                  # noqa: E402
import sculpt                                                 # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, block, cylinder, join, place, prism, rot, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.things import band, boards, bowl, drape, fitted, flame, ring, staves, turned      # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['assay']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
CEIL, BEAM = 3.92, 0.26
CX, CZ = -30.95, 70.85                                         # the drum's middle
RING = 1.28                                                    # how far from it the screens stand
SIDES = (270, 30, 150)                                         # which way each is from it, as place() turns: the far one first
WINDOW = (70.35, 71.35, 2.72, 3.42)                            # high in the back wall: z from and to, y from and to
WX, WY, WR = -30.95, 1.66, 0.74                                # the wheel's middle on the north wall, and how far out its lamps are
room = Room('assay', MODE)
BEAMLIGHT, WALLS, SKY = 0, 1, 2  # the light map's three: what falls on the cup, the lamps and the furnace, the door
FINE = 1.0 if DAY else 0.90      # after hours there is more in it, so its rounds have fewer sides


def lathe(profile, segments=32):
    return tkit.lathe(profile, max(7, round(segments * FINE)))


HAVE = fitted(room, DAY, WALLS)
bottle, book, candle, chest, basket, sconce = (getattr(HAVE, k) for k in 'bottle book candle chest basket sconce'.split())


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('assay', name))


def fabric():
    room.add('mosaic', block(X0, X1 + 0.02, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    room.add('fresco', parts.wall(Z1 - Z0, 0.0, CEIL, 0.06, [{'u': DOOR['mid'] - Z0, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring'], 'arch': True}]), at(X1, 0, Z0, 270), mapped=True, only=[(-1, 0, 0)])
    a, b, y0, y1 = WINDOW
    for q in (block(X0 - 0.1, X0, 0, CEIL, Z0, a, bevel=0), block(X0 - 0.1, X0, 0, CEIL, b, Z1, bevel=0), block(X0 - 0.1, X0, 0, y0, a, b, bevel=0), block(X0 - 0.1, X0, y1, CEIL, a, b, bevel=0)):
        room.add('fresco', q, mapped=True, only=[(1, 0, 0)])
    room.add('fresco', block(X0, X1, 0, CEIL, Z0 - 0.1, Z0, bevel=0), mapped=True, only=[(0, 0, 1)])
    room.add('fresco', block(X0, X1, 0, CEIL, Z1, Z1 + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    room.add('boards', block(X0, X1, CEIL, CEIL + 0.03, Z0, Z1, bevel=0), grain='x', mapped=True, only=[(0, -1, 0)])
    n = 6
    for k in range(n):
        x = X0 + (X1 - X0) * (k + 0.5) / n
        room.add('oak', block(x - 0.10, x + 0.10, CEIL - BEAM, CEIL, Z0, Z1, bevel=0.016), grain='z', dice=0.7)
    prof = [(0.0, 0.0), (0.03, 0.0), (0.045, 0.03), (0.045, 0.06), (0.09, 0.11), (0.10, 0.15), (0.0, 0.15)]
    y = CEIL - BEAM - 0.15
    for g in (shift(0, y, Z0), shift(0, y, Z1) @ np.diag([1, 1, -1, 1])):
        room.add('lacquer', tkit.loft([[(x, v, z) for z, v in prof] for x in np.linspace(X0, X1, 7)]), g, grain='x')
    for g in (shift(X0, y, 0), shift(X1, y, 0) @ np.diag([-1, 1, 1, 1])):
        room.add('lacquer', tkit.loft([[(d, v, z) for d, v in prof] for z in np.linspace(Z0, Z1, 7)]), g, grain='z')
    # The high window: its splay, a stone frame, a bronze grille, and what is seen of the sky.
    for q in (prism([(X0, y0), (X0, y0 - 0.12), (X0 - 0.4, y0), (X0 - 0.4, y0 + 0.02)], a, b, 'z'), block(X0 - 0.4, X0, y1, y1 + 0.05, a, b, bevel=0), block(X0 - 0.4, X0, y0 - 0.1, y1, a - 0.05, a, bevel=0), block(X0 - 0.4, X0, y0 - 0.1, y1, b, b + 0.05, bevel=0)):
        room.add('limewash', q, dice=0.3)
    room.add('stone', join(*[block(X0 - 0.01, X0 + 0.055, c, d, e, f, bevel=0.012) for c, d, e, f in ((y0 - 0.21, y0 - 0.12, a - 0.12, b + 0.12), (y1, y1 + 0.09, a - 0.10, b + 0.10), (y0 - 0.12, y1, a - 0.09, a), (y0 - 0.12, y1, b, b + 0.09))]))
    room.add('bronze', [tube([(X0 - 0.2, y0, z), (X0 - 0.2, y1, z)], 0.009, 7) for z in np.linspace(a, b, 7)[1:-1]] + [tube([(X0 - 0.2, v, a), (X0 - 0.2, v, b)], 0.007, 6) for v in (y0 + 0.24, y0 + 0.48)])
    room.add('sky', block(X0 - 0.40, X0 - 0.39, y0 - 0.1, y1, a, b, bevel=0), ghost=True, only=[(1, 0, 0)])


# -- the middle

def treasure(M, mat, to='still', lit_at=None):
    """What is judged: by day a two-handled cup, after hours a dragon's egg in a claw of a stand."""
    if DAY:
        room.add(mat, lathe([(0, 0), (0.062, 0), (0.066, 0.006), (0.060, 0.014), (0.026, 0.024), (0.016, 0.045), (0.022, 0.056), (0.030, 0.062), (0.022, 0.069), (0.018, 0.082), (0.050, 0.100), (0.086, 0.134), (0.104, 0.180), (0.110, 0.222), (0.116, 0.230), (0.110, 0.232), (0.098, 0.182), (0.076, 0.138), (0, 0.112)], 44), M, to=to, lit_at=lit_at)
        for s in (-1, 1):
            bow = sculpt.curve([(s * 0.092, 0.150, 0), (s * 0.132, 0.152, 0), (s * 0.162, 0.184, 0), (s * 0.160, 0.226, 0), (s * 0.136, 0.246, 0), (s * 0.110, 0.222, 0)], 4)
            room.add(mat, tube([tuple(p) for p in bow], [0.0072 + 0.0018 * abs(2 * i / (len(bow) - 1) - 1) for i in range(len(bow))], 9), M, to=to, lit_at=lit_at)
        room.add(mat, [tkit.ball(0.0085, (0.101 * math.cos(a), 0.168, 0.101 * math.sin(a)), 1) for a in (TAU * k / 18 for k in range(18))], M, to=to, lit_at=lit_at)
        return
    egg = [(0.118 * math.sin(t) * (1 - 0.13 * math.cos(t)), 0.215 - 0.150 * math.cos(t)) for t in np.linspace(0, math.pi, 22)]
    room.add('scale' if to == 'still' and mat == 'gold' else mat, lathe(egg, 40), M, to=to, lit_at=lit_at, tone=0.62)
    room.add('bronze', lathe([(0, 0), (0.080, 0), (0.084, 0.008), (0.060, 0.020), (0.030, 0.030), (0.026, 0.050), (0.045, 0.062), (0.055, 0.072), (0, 0.070)], 28), M, to=to, lit_at=lit_at)
    for k in range(4):
        C = M @ rot('y', 90 * k + 45)
        room.add('bronze', tube([(0.040, 0.060, 0), (0.092, 0.085, 0), (0.122, 0.150, 0), (0.121, 0.205, 0), (0.106, 0.245, 0)], [0.012, 0.011, 0.009, 0.007, 0.002], 9), C, to=to, lit_at=lit_at)


def drum():
    """A length of fluted column, a slab on it, a cushion, and the thing itself; a rail about its foot."""
    M = at(CX, 0, CZ)
    n = 20
    flute = lambda r, y: [((r - 0.016 * abs(math.sin(n * a / 2)) ** 0.8) * math.cos(a), y, (r - 0.016 * abs(math.sin(n * a / 2)) ** 0.8) * math.sin(a)) for a in (TAU * k / 120 for k in range(120))]
    room.add('marble', tkit.loft([flute(0.250, 0.14), flute(0.246, 0.40), flute(0.238, 0.84)]), M, tone=0.6)
    room.add('marble', [lathe([(0, 0), (0.34, 0), (0.345, 0.012), (0.345, 0.050), (0.318, 0.062), (0.300, 0.080), (0.306, 0.100), (0.296, 0.122), (0.262, 0.140), (0, 0.140)], 48), lathe([(0, 0.835), (0.240, 0.835), (0.262, 0.850), (0.285, 0.880), (0.312, 0.892), (0.318, 0.902), (0.318, 0.945), (0.308, 0.956), (0, 0.956)], 48)], M, tone=0.75)
    pad = [[(0.175 * k * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 0.956 + y, 0.175 * k * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a))) for a in (TAU * i / 32 for i in range(32))] for y, k in ((0.0, 0.92), (0.014, 1.0), (0.034, 1.0), (0.048, 0.9), (0.052, 0.6), (0.046, 0.3))]
    room.add('cloth', tkit.loft(pad), M @ rot('y', 20))
    room.add('bronze', [lathe([(0, 0), (0.012, 0.004), (0.010, 0.016), (0.004, 0.020), (0.012, 0.050), (0, 0.054)], 10)], M @ rot('y', 20) @ shift(0.168, 0.958, 0.168) @ rot('z', -100))
    treasure(M @ shift(0, 1.003, 0) @ rot('y', 70), 'gold')
    room.spot('cup', (CX, 1.18, CZ))
    # A ring let into the floor that the screens run on.
    room.add('bronze', lathe([(RING - 0.024, 0.0), (RING - 0.022, 0.007), (RING - 0.007, 0.007), (RING - 0.005, 0.002), (RING + 0.005, 0.002), (RING + 0.007, 0.007), (RING + 0.022, 0.007), (RING + 0.024, 0.0)], 96), M)


def screen(k):
    """Three leaves on a bend: a frame, crossed laths, and paper behind them. The far one's paper is a blind of its own, which goes up."""
    S = at(CX, 0, CZ, SIDES[k])
    step, y0, y1 = 23.0, 0.17, 1.72
    half = RING * math.tan(math.radians(step / 2)) - 0.004
    for j in (-1, 0, 1):
        L = S @ rot('y', step * j) @ shift(0, 0, RING)
        room.add('lacquer', [block(s * (half - 0.018) - 0.018, s * (half - 0.018) + 0.018, 0.03, y1 + 0.07, -0.019, 0.019, bevel=0.005) for s in (-1, 1)], L, dice=0.5)
        room.add('lacquer', [block(-half + 0.036, half - 0.036, a, b, -0.015, 0.015, bevel=0.004) for a, b in ((y0 - 0.05, y0), (y0 + 0.46, y0 + 0.49), (y1, y1 + 0.045))], L, grain='x')
        crest = [(half - 0.03, y1 + 0.045), *[(half * 0.94 * math.cos(t), y1 + 0.045 + 0.085 * math.sin(t) ** 0.8) for t in np.linspace(0.12, math.pi - 0.12, 15)], (-half + 0.03, y1 + 0.045)]
        room.add('lacquer', prism(crest, -0.012, 0.012, 'z', bevel=0.003), L, grain='x')
        room.add('bronze', [tkit.geo(turn(lathe([(0, 0), (0.024, 0), (0.021, 0.006), (0.008, 0.010), (0, 0.011)], 16), 'x', 90)).xf(shift(0, y1 + 0.082, 0.012)), *[tkit.geo(lathe([(0, 0), (0.010, 0.0), (0.021, 0.014), (0.020, 0.028), (0.010, 0.038), (0, 0.040)], 14)).xf(shift(s * (half - 0.018), y1 + 0.070, 0)) for s in (-1, 1)]], L)
        w = 2 * half - 0.072
        for i in range(1, 4):                                   # the laths, on the judge's side
            x = -w / 2 + w * i / 4
            room.add('oak', block(x - 0.005, x + 0.005, y0 + 0.49, y1, 0.004, 0.013, bevel=0), L)
        for i in range(1, 7):
            y = y0 + 0.49 + (y1 - y0 - 0.49) * i / 7
            room.add('oak', block(-w / 2, w / 2, y - 0.005, y + 0.005, 0.005, 0.014, bevel=0), L, grain='x')
        room.add('lacquer', block(-w / 2, w / 2, y0, y0 + 0.46, -0.006, 0.006, bevel=0), L, grain='x', tone=0.2)
        room.add('bronze', join(*[block(a, b, c, d, z0, z1, bevel=0) for z0, z1 in ((0.006, 0.010), (-0.010, -0.006)) for a, b, c, d in ((-w / 2 + 0.04, w / 2 - 0.04, y0 + 0.04, y0 + 0.048), (-w / 2 + 0.04, w / 2 - 0.04, y0 + 0.412, y0 + 0.42), (-w / 2 + 0.04, -w / 2 + 0.048, y0 + 0.048, y0 + 0.412), (w / 2 - 0.048, w / 2 - 0.04, y0 + 0.048, y0 + 0.412))]), L)
        for z, ways in ((0.002, 1), (-0.002, -1)):
            room.add('paper', tkit.dice(tkit.to_bm(tkit.Geo(np.array([(-w / 2, y0 + 0.49, z), (w / 2, y0 + 0.49, z), (w / 2, y1, z), (-w / 2, y1, z)])[::ways].copy(), np.array([0, 1, 2, 3]), np.array([4]))), 0.3), L, to='blind' if k == 0 else 'still', tone=0.5)
    if k == 0:
        room.pivot('blind', (CX, y1, CZ))


def over_stool(k):
    """A cloak let fall across a round seat: flat on it, over its rim all the way round, and down in folds that open as they fall."""
    rows = [(0.010, 0.4965), (0.090, 0.4960), (0.160, 0.4955), (0.186, 0.4900), (0.194, 0.4700), (0.197, 0.4000), (0.202, 0.3200), (0.208, 0.2350)]
    turns = np.linspace(-1.15, 1.15, 25)
    out = []
    for thick in (0.0, -0.004):
        for r, y in rows if not out else rows[::-1]:
            low = max(0.0, (0.47 - y) / 0.235)
            out.append([((r + thick + 0.016 * low * math.sin(9.5 * a + k)) * math.sin(a), y + thick - 0.055 * low * (0.5 + 0.5 * math.sin(2.1 * a + 2 * k)), (r + thick + 0.016 * low * math.sin(9.5 * a + k)) * math.cos(a)) for a in turns])
        if thick:
            break
    return tkit.loft([list(c) for c in zip(*out)])


def judge(k):
    """What is behind each: a stool, a slate for the verdict; by day a cloak left on it, after hours whoever judges."""
    S = at(CX, 0, CZ, SIDES[k]) @ shift(0, 0, RING + 0.52)
    if k:
        room.add('oak', lathe([(0, 0.455), (0.170, 0.455), (0.182, 0.462), (0.184, 0.478), (0.176, 0.490), (0.10, 0.484), (0, 0.482)], 32), S, grain='x')
        for j in range(3):
            a = TAU * j / 3 + 0.4
            room.add('oak', tkit.geo(turned(0.46, 0.025, 12)).xf(shift(0.115 * math.cos(a), 0, 0.115 * math.sin(a)) @ rot('z', 5 * math.cos(a)) @ rot('x', -5 * math.sin(a))), S)
        room.add('oak', tkit.geo(ring(0.112, 0.008, 24, 6)).xf(shift(0, 0.17, 0)), S)
        if DAY:
            room.add('cloth' if k == 1 else 'felt', over_stool(k), S @ rot('y', 24 if k == 1 else -20))
        else:
            (owl if k == 1 else toad)(S @ shift(0, 0.487, 0) @ rot('y', 180))
        # The slate, hung on the screen's own frame.
        T = at(CX, 0, CZ, SIDES[k]) @ shift(0, 1.02, RING + 0.040) @ rot('x', 4)
        room.add('oak', join(*[block(a, b, c, d, 0, 0.014, bevel=0.003) for a, b, c, d in ((-0.10, 0.10, -0.012, 0.012), (-0.10, 0.10, 0.248, 0.272), (-0.112, -0.088, -0.012, 0.272), (0.088, 0.112, -0.012, 0.272))]), T)
        room.add('coal', block(-0.09, 0.09, 0.01, 0.25, 0.002, 0.007, bevel=0), T, tone=0.1)
        room.add('marble', [block(x - 0.003, x + 0.003, 0.17 - 0.05 * r, 0.205 - 0.05 * r, 0.0072, 0.0078, bevel=0) for r in range(3) for x in np.linspace(-0.065, 0.065, 5)[:5 - r]], T, tone=0.9)
        return
    again(S)


def again(S):
    """Behind the far screen: a table, a crucible hung in a frame over a small fire pot, and the cup that is poured without a sight of the first."""
    room.add('oak', boards(-0.46, 0.46, 0.74, 0.775, -0.23, 0.23, 2, 'x', 0.008), S, grain='x', dice=0.4)
    for x in (-0.40, 0.40):
        for z in (-0.17, 0.17):
            room.add('oak', turned(0.74, 0.030, 14), S @ shift(x, 0, z))
    room.add('oak', [block(-0.40, 0.40, 0.65, 0.74, z - 0.012, z + 0.012, bevel=0.004) for z in (-0.17, 0.17)] + [block(-0.40, 0.40, 0.14, 0.17, -0.014, 0.014, bevel=0.004)], S, grain='x')
    P = S @ shift(-0.16, 0.775, 0)
    if DAY:
        treasure(P @ rot('y', 20), 'lead')
    else:                                                       # a mould of clay in two halves, with a funnel on it, which is gone when what was poured has set
        room.pivot('mould', (P @ np.array([0, 0, 0, 1.0]))[:3])
        half = [(0.128 * math.sin(t) * (1 - 0.13 * math.cos(t)), 0.215 - 0.160 * math.cos(t)) for t in np.linspace(0.35, math.pi - 0.22, 14)]
        room.add('clay', [lathe([(0, 0.0), (0.085, 0.0), (0.080, 0.050), *half[1:]], 30), lathe([(0.030, 0.366), (0.034, 0.380), (0.062, 0.412), (0.068, 0.412), (0.040, 0.372), (0.036, 0.360)], 22)], P, to='mould', lit_at=(0, 0.35, 0), tone=0.2)
        room.add('iron', [tkit.geo(band(0.129, 0.131, y, y + 0.016, 0.004, 28)) for y in (0.206,)], P, to='mould', lit_at=(0, 0.35, 0))
    room.pivot('poured', (P @ np.array([0, 0, 0, 1.0]))[:3])
    treasure(P @ rot('y', 20) @ np.diag([1.018, 1.004, 1.018, 1]), 'gold', to='poured', lit_at=(0, 0.35, 0))
    room.spot('fill', (0.775, 0.785 + (0.248 if DAY else 0.366), 0))        # from its foot to its rim, over the ground
    room.spot('mouth', (P @ np.array([0, 0.17 if DAY else 0.385, 0, 1.0]))[:3])
    # The crucible: two posts, a yoke between them, a pot that tips toward the cup.
    F = S @ shift(0.08, 0.775, 0)
    high = 0.56 if DAY else 0.74                                # the mould stands taller than the cup
    for z in (-0.135, 0.135):
        room.add('iron', tube([(0, 0, z), (0, high, z)], 0.0095, 8), F)
        room.add('iron', lathe([(0, 0), (0.035, 0), (0.030, 0.008), (0, 0.010)], 16), F @ shift(0, 0, z))
        room.add('bronze', tkit.ball(0.016, (0, high + 0.012, z), 1), F)
    room.pivot('crucible', (F @ np.array([0, high - 0.06, 0, 1.0]))[:3])
    C = F @ shift(0, high - 0.06, 0)
    room.add('clay', lathe([(0, -0.105), (0.040, -0.102), (0.060, -0.075), (0.072, -0.010), (0.073, 0.040), (0.066, 0.046), (0.060, 0.038), (0.057, -0.010), (0, -0.018)], 26), C, to='crucible', tone=0.05)
    room.add('clay', tube([(-0.060, 0.034, 0), (-0.086, 0.042, 0), (-0.100, 0.038, 0)], [0.018, 0.013, 0.009], 9), C, to='crucible', tone=0.05)
    room.add('hot', lathe([(0, 0.018), (0.0585, 0.018)], 22), C, to='crucible', ghost=True)
    room.add('iron', [tkit.geo(band(0.0735, 0.0738, -0.022, 0.0, 0.006, 26)), tkit.geo(turn(cylinder(0.0085, 0.27, (0, 0, 0), 10), 'x', 90)).xf(shift(0, -0.011, 0))], C, to='crucible')
    room.add('oak', tkit.geo(turn(lathe([(0, 0), (0.011, 0), (0.014, 0.04), (0.012, 0.08), (0, 0.085)], 12), 'x', 90)).xf(shift(0, -0.011, 0.150)), C, to='crucible')
    room.add('clay', bowl(0.075, 0.060, 24), F, tone=0.1)
    room.add('ember', [tkit.geo(tkit.ball(0.016, (0.035 * math.cos(2.4 * j) * (j > 0), 0.046 + 0.006 * (j % 2), 0.035 * math.sin(2.4 * j) * (j > 0)), 1)) for j in range(7)], F, ghost=True)
    room.point(WALLS, tuple((F @ np.array([0, 0.12, 0, 1.0]))[:3]), 6, 0.03)
    if not DAY:
        hedgehog(at(CX, 0, CZ, SIDES[0]) @ shift(0.05, 0.0, RING + 1.02) @ rot('y', 180))


# -- the judges, after hours

def shaped(f, step, tris, mat, M, tone=0.5):
    room.add(mat, sculpt.mould(f, step, tris), M, tone=tone)


def eyes(M, spots, r, back=None):
    for x, y, z in spots:
        room.add('eye', tkit.ball(r, (x, y, z), 2), M)
        way = np.array([x * 0.55, 0.0, 1.0])
        way /= np.linalg.norm(way)
        room.add('soot', tkit.ball(r * 0.62, (x + way[0] * r * 0.55, y, z + way[2] * r * 0.55), 1, (0.75, 1.0, 0.75)), M)


def owl(M):
    S = sculpt
    body = S.blend(0.05, S.ell((0, 0.20, 0), (0.135, 0.195, 0.120)), S.ell((0, 0.40, 0.012), (0.125, 0.100, 0.105)))
    body = S.blend(0.02, body, *[S.path([(s * 0.06, 0.465, 0.02), (s * 0.095, 0.535, 0.0)], [0.028, 0.004]) for s in (-1, 1)], *[S.ell((s * 0.125, 0.19, -0.015), (0.035, 0.150, 0.090)) for s in (-1, 1)], S.path([(0, 0.06, -0.09), (0, -0.05, -0.15)], [0.055, 0.030]))
    shaped(body, 0.013, 1900, 'feather', M, 0.30)
    for s in (-1, 1):                                           # the discs about its eyes
        D = M @ shift(s * 0.050, 0.405, 0.098) @ rot('y', s * 20)
        room.add('horn', tkit.geo(turn(lathe([(0, 0.010), (0.030, 0.012), (0.052, 0.006), (0.058, -0.012), (0, -0.012)], 26), 'x', 90)), D, tone=0.8)
        room.add('horn', [tkit.geo(tkit.ball(0.014, (s * 0.045 + 0.020 * j, 0.004, 0.115), 1, (0.8, 0.7, 1.7))) for j in (-1, 0, 1)], M, tone=0.3)
    eyes(M, ((-0.053, 0.407, 0.108), (0.053, 0.407, 0.108)), 0.021)
    room.add('horn', tkit.loft([[(w * math.cos(a), y, z + w * 0.8 * math.sin(a)) for a in (TAU * i / 8 for i in range(8))] for y, z, w in ((0.396, 0.112, 0.013), (0.372, 0.130, 0.011), (0.350, 0.128, 0.002))]), M, tone=0.1)
    # Its glasses, on a chain, for it is a judge.
    room.add('bronze', [tkit.geo(turn(ring(0.036, 0.003, 24, 5), 'x', 90)).xf(shift(s * 0.052, 0.406, 0.128) @ rot('y', s * 14)) for s in (-1, 1)] + [tkit.geo(tube([(-0.017, 0.412, 0.136), (0, 0.418, 0.139), (0.017, 0.412, 0.136)], 0.003, 5))], M)


def toad(M):
    S = sculpt
    body = S.blend(0.05, S.ell((0, 0.115, -0.01), (0.165, 0.115, 0.150)), S.ell((0, 0.205, 0.065), (0.135, 0.080, 0.105)))
    body = S.blend(0.022, body, *[S.ell((s * 0.072, 0.272, 0.062), (0.040, 0.036, 0.038)) for s in (-1, 1)], *[S.ell((s * 0.150, 0.075, 0.010), (0.060, 0.070, 0.105)) for s in (-1, 1)], *[S.path([(s * 0.115, 0.135, 0.095), (s * 0.140, 0.055, 0.135), (s * 0.115, 0.010, 0.170)], [0.036, 0.026, 0.024]) for s in (-1, 1)],
                   *[S.path([(s * 0.115, 0.010, 0.170), (s * (0.115 + 0.035 * j), 0.004, 0.215)], [0.012, 0.007]) for s in (-1, 1) for j in (-1, 0, 1)], *[S.ell((0.13 * math.sin(2.4 * j) * (0.5 + 0.05 * j), 0.215 + 0.010 * math.cos(3 * j), -0.03 - 0.012 * j), (0.014, 0.012, 0.014)) for j in range(7)])
    shaped(body, 0.012, 1800, 'hide', M, 0.42)
    room.add('soot', tube([(-0.120, 0.192, 0.105), (-0.070, 0.176, 0.155), (0, 0.170, 0.172), (0.070, 0.176, 0.155), (0.120, 0.192, 0.105)], 0.0035, 5), M)
    eyes(M, ((-0.074, 0.284, 0.083), (0.074, 0.284, 0.083)), 0.026)
    room.add('cloth', lathe([(0.128, 0.128), (0.150, 0.122), (0.165, 0.105), (0.158, 0.100), (0.130, 0.116)], 30), M @ shift(0, 0.025, 0.030) @ rot('x', 16))      # a ruff


def hedgehog(M):
    """On its own box, for it is the smallest."""
    S = sculpt
    room.add('oak', join(block(-0.17, 0.17, 0, 0.30, -0.14, 0.14, bevel=0.010)), M, dice=0.4)
    room.add('oakdark', [block(-0.175, 0.175, y, y + 0.035, -0.145, 0.145, bevel=0.005) for y in (0.03, 0.235)], M, grain='x')
    H = M @ shift(0, 0.30, 0)
    body = S.blend(0.03, S.ell((0, 0.13, -0.01), (0.105, 0.130, 0.100)), S.ell((0, 0.235, 0.035), (0.070, 0.062, 0.068)), S.path([(0, 0.232, 0.080), (0, 0.226, 0.130)], [0.034, 0.012]))
    body = S.blend(0.012, body, *[S.ell((s * 0.055, 0.280, 0.030), (0.020, 0.020, 0.010)) for s in (-1, 1)], *[S.path([(s * 0.085, 0.170, 0.050), (s * 0.075, 0.120, 0.105), (s * 0.030, 0.118, 0.120)], [0.022, 0.018, 0.013]) for s in (-1, 1)], *[S.ell((s * 0.055, 0.012, 0.090), (0.026, 0.014, 0.040)) for s in (-1, 1)])
    shaped(body, 0.010, 1300, 'leather', H, 0.85)
    room.add('soot', tkit.ball(0.012, (0, 0.230, 0.142), 1), H)
    eyes(H, ((-0.032, 0.254, 0.092), (0.032, 0.254, 0.092)), 0.0105)
    q = rng('spines')
    quills = []
    for k in range(230):
        v, a = q.random(), math.pi * (1.0 + (q.random() - 0.5) * 1.35)      # over its back and crown
        y = 0.03 + 0.265 * v
        r = 0.103 * math.sqrt(max(0.05, 1 - ((y - 0.135) / 0.185) ** 2))
        way = np.array([math.sin(a), 0.35 + 0.5 * v, math.cos(a) - 0.1])
        way /= np.linalg.norm(way)
        base = np.array([r * math.sin(a), y, r * math.cos(a) - 0.008])
        side = np.cross(way, [0, 1, 0])
        side /= np.linalg.norm(side)
        up = np.cross(side, way)
        tip = base + way * (0.055 + 0.02 * q.random())
        ringed = [base + 0.0042 * (side * math.cos(t) + up * math.sin(t)) for t in (0, 2.09, 4.19)]
        quills.append(tkit.Geo(np.array([*ringed, tip]), np.array([0, 1, 3, 1, 2, 3, 2, 0, 3]), np.array([3, 3, 3])))
    room.add('horn', tkit.merge(quills), H, tone=0.35)


# -- the wheel

def wheel():
    """On the north wall: a ring of ten lamps about a wheel of touchstone, streaked with what has been tried on it."""
    M = at(WX, WY, Z0)
    room.add('lacquer', tkit.geo(turn(lathe([(0.48, 0), (WR + 0.17, 0), (WR + 0.17, 0.030), (WR + 0.14, 0.045), (WR + 0.07, 0.045), (WR, 0.045), (WR - 0.07, 0.045), (WR - 0.14, 0.045), (0.48, 0.045)], 64), 'x', 90)), M, tone=0.3)
    room.add('bronze', [tkit.geo(turn(lathe([(r - w, 0.040), (r - w * 0.8, 0.060), (r, 0.068), (r + w * 0.8, 0.060), (r + w, 0.040)], 72), 'x', 90)) for r, w in ((WR + 0.155, 0.022), (0.505, 0.018))], M)
    room.pivot('wheel', (WX, WY, Z0 + 0.10))
    W = M @ shift(0, 0, 0.10)
    room.add('touch', tkit.geo(turn(lathe([(0, -0.03), (0.44, -0.03), (0.455, -0.018), (0.455, 0.018), (0.440, 0.032), (0.12, 0.032), (0.10, 0.026), (0, 0.026)], 56), 'x', 90)), W, to='wheel', tone=0.3)
    q = rng('streaks')
    for k in range(17):                                         # gold drawn across the stone, some of it true
        a, r, long = q.random() * TAU, 0.17 + 0.20 * q.random(), 0.07 + 0.09 * q.random()
        room.add(('streak', 'streak', 'copper', 'ironworn')[k % 4], tkit.loft([[(x, w * v, 0.0332) for v in (-1, 1)] for x, w in ((-long / 2, 0.002), (-long / 4, 0.0075), (long / 4, 0.0065), (long / 2, 0.001))], caps=False, ring_closed=False), W @ rot('z', math.degrees(a)) @ shift(0, r, 0) @ rot('z', 40 * (q.random() - 0.5)), to='wheel', tone=q.random())
    room.add('bronze', [tkit.geo(turn(lathe([(0, 0.02), (0.075, 0.02), (0.070, 0.045), (0.035, 0.060), (0.025, 0.085), (0, 0.090)], 28), 'x', 90)), *[tkit.geo(block(-0.010, 0.010, 0.06, 0.40, 0.033, 0.041, bevel=0.003)).xf(rot('z', 90 * j + 45)) for j in range(4)], *[tkit.geo(turn(lathe([(0, 0.03), (0.017, 0.03), (0.013, 0.046), (0, 0.050)], 14), 'x', 90)).xf(rot('z', 90 * j + 45) @ shift(0, 0.40, 0)) for j in range(4)]], W, to='wheel')
    room.add('oak', tkit.geo(turn(lathe([(0, 0), (0.013, 0), (0.018, 0.04), (0.015, 0.09), (0.019, 0.115), (0, 0.12)], 14), 'x', 90)).xf(shift(0.26, -0.26, 0.04)), W, to='wheel')
    for k in range(10):                                         # the lamps, one a criterion, each on a bracket with a plate behind it
        a = TAU * k / 10
        L = M @ shift(WR * math.sin(a), WR * math.cos(a) - 0.03, 0.045)
        room.add('bronze', tkit.geo(turn(lathe([(0, 0), (0.066, 0), (0.068, 0.004), (0.058, 0.008), (0, 0.012)], 26), 'x', 90)).xf(shift(0, 0.030, 0)), L)
        room.add('bronze', [tkit.geo(lathe([(0, -0.012), (0.018, -0.010), (0.038, 0.004), (0.040, 0.012), (0.030, 0.018), (0, 0.018)], 22)).xf(shift(0, -0.020, 0.070)), tkit.geo(tube([(0, -0.02, 0.0), (0, -0.036, 0.035), (0, -0.030, 0.068)], 0.006, 7)), tkit.geo(tube([(0, -0.010, 0.10), (0, -0.004, 0.125)], [0.016, 0.011], 9))], L)
        P = (L @ np.array([0, 0.002, 0.127, 1.0]))[:3]
        room.pivot('flame%d' % k, P)
        room.add('flame', flame(0.070, 0.012, 7), at(*P), to='flame%d' % k, ghost=True)
        room.add('marble', join(*[block(-0.0035, 0.0035, -0.012, 0.012, 0, 0.003, bevel=0)]), M @ rot('z', -math.degrees(a)) @ shift(0, WR - 0.115, 0.046))
    room.spot('wheel', (WX, WY, Z0 + 0.42))
    # Under it a shelf with the touch needles in their stand, cupels in rows, a cloth.
    T = at(WX, 0, Z0)
    room.add('oak', boards(-0.95, 0.95, 0.56, 0.60, 0.0, 0.36, 2, 'x', 0.008), T, grain='x', dice=0.4)
    room.add('oak', [prism([(0, 0.56), (0.30, 0.56), (0.27, 0.51), (0.06, 0.36), (0, 0.30)], x - 0.025, x + 0.025, 'x', bevel=0.006) for x in (-0.75, 0.0, 0.75)], T)
    room.add('oakdark', block(-0.62, -0.22, 0.60, 0.645, 0.10, 0.22, bevel=0.006), T, grain='x')
    for k in range(9):
        room.add(('gold', 'copper', 'bronze')[k % 3], join(tube([(0, 0, 0), (0, 0.15, 0)], 0.0045, 6), lathe([(0, 0.145), (0.010, 0.150), (0.008, 0.162), (0, 0.166)], 8)), T @ shift(-0.59 + 0.0425 * k, 0.635, 0.16) @ rot('x', 4 * math.sin(k)))
    for k in range(12):
        room.add('limewash', lathe([(0, 0), (0.026, 0), (0.032, 0.026), (0.027, 0.028), (0.016, 0.014), (0, 0.012)], 18), T @ shift(0.06 + 0.075 * (k % 6), 0.60, 0.13 + 0.085 * (k // 6)))
        if k % 3 == 0:
            room.add('gold', tkit.ball(0.010, (0, 0.017, 0), 1, (1, 0.7, 1)), T @ shift(0.06 + 0.075 * (k % 6), 0.60, 0.13 + 0.085 * (k // 6)))
    room.add('cloth', drape(0.26, 0.24, 11), T @ shift(0.72, 0.60, 0.355))


# -- the ledger

LX, LZ = -30.75, 73.80


def ledger():
    """A tall desk on the south wall with the great book on it, a page of it the site's to turn; the seal that closes it hangs unpressed."""
    M = at(LX, 0, LZ, 180)
    tilt = 17
    room.add('lacquer', block(-0.46, 0.46, 0.0, 0.09, -0.24, 0.24, bevel=0.014), M, grain='x', dice=0.4)
    room.add('lacquer', [block(s * 0.37 - 0.035, s * 0.37 + 0.035, 0.09, 0.98, -0.17, 0.17, bevel=0.010) for s in (-1, 1)], M, dice=0.4)
    room.add('lacquer', [block(-0.335, 0.335, a, b, -0.15, 0.15, bevel=0.006) for a, b in ((0.30, 0.33), (0.62, 0.65))], M, grain='x', dice=0.35)
    room.add('lacquer', block(-0.335, 0.335, 0.09, 0.98, -0.165, -0.15, bevel=0), M, tone=0.1)
    T = M @ shift(0, 1.035, 0) @ rot('x', tilt)
    room.add('lacquer', block(-0.52, 0.52, -0.045, 0.0, -0.30, 0.31, bevel=0.010), T, grain='x', dice=0.4)
    room.add('lacquer', block(-0.52, 0.52, 0.0, 0.045, 0.285, 0.31, bevel=0.007), T, grain='x')
    room.add('bronze', [tkit.geo(tkit.ball(0.012, (x, 0.024, 0.312), 1)) for x in np.linspace(-0.48, 0.48, 9)], T)
    book(T @ shift(0, 0.002, 0.03), 0.34, 0.46)
    room.pivot('page', (T @ np.array([0, 0.046, 0.03, 1.0]))[:3])
    room.spot('hinge', T[:3, 2])
    leaf = [[(x, 0.003 + 0.010 * math.sin(math.pi * x / 0.32), z) for z in (-0.222, 0.222)] for x in np.linspace(0.004, 0.322, 9)]
    top = tkit.loft(leaf, caps=False, ring_closed=False)
    room.add('parch', top, T @ shift(0, 0.046, 0.03), to='page', tone=0.75)
    room.add('soot', [block(0.05, 0.27 - 0.06 * (k % 3 == 2), 0.0125, 0.0135, -0.165 + 0.038 * k, -0.160 + 0.038 * k, bevel=0) for k in range(9)], T @ shift(0, 0.046, 0.03), to='page')
    # Ribbons with a seal that nobody has set.
    for s, d in ((-1, 0.10), (1, 0.16)):
        room.add('cloth', tkit.loft([[(0.20 + s * 0.018 + w, 0.006 - 0.004 * t, 0.26 + 0.05 * t) if t < 1 else (0.20 + s * 0.018 + w, -0.05 - d * (t - 1), 0.318 + 0.006 * math.sin(5 * t)) for w in (-0.012, 0.012)] for t in (0, 0.5, 1.0, 1.4, 1.8, 2.2)], caps=False, ring_closed=False), T)
    room.add('wax', tkit.geo(turn(lathe([(0, 0), (0.030, 0), (0.034, 0.005), (0.031, 0.012), (0.022, 0.010), (0, 0.010)], 26), 'x', 90)).xf(shift(0.20, -0.10, 0.322)), T, tone=0.1)
    q = rng('rolls')
    for y, n in ((0.09, 5), (0.33, 6), (0.65, 6)):
        for k in range(n):
            room.add('parch' if k % 4 else 'leather', tkit.geo(cylinder(0.034 - 0.006 * (k % 3 == 1), 0.27, (0, 0, 0), 16, 0.003)).xf(shift(-0.27 + 0.105 * k, y + 0.036, 0.0) @ rot('x', 90)), M, tone=0.3 + 0.5 * q.random())
            room.add('soot', tkit.geo(cylinder(0.010, 0.002, (0, 0, 0), 10)).xf(shift(-0.27 + 0.105 * k, y + 0.036, 0.136) @ rot('x', 90)), M)
    candle(at(LX + 0.44, 1.10, LZ + 0.24), WALLS, tall=0.10)
    room.add('lacquer', [block(LX + s * 0.44 - 0.07, LX + s * 0.44 + 0.07, 1.08, 1.10, LZ + 0.17, LZ + 0.31, bevel=0.004) for s in (-1, 1)])
    room.add('glaze', lathe([(0, 0), (0.030, 0), (0.036, 0.010), (0.036, 0.036), (0.020, 0.046), (0.022, 0.054), (0.015, 0.054), (0.013, 0.044), (0, 0.040)], 22), at(LX - 0.44, 1.10, LZ + 0.24), tone=0.15)
    room.add('straw', tkit.loft([[(sx * w_, y, 0.0015 * sz) for sx, sz in ((-1, 0), (0, -1), (1, 0), (0, 1))] for y, w_ in ((0, 0.0012), (0.07, 0.0016), (0.09, 0.010), (0.18, 0.012), (0.24, 0.002))]), at(LX - 0.44, 1.12, LZ + 0.24, 20) @ rot('z', 26))


# -- the emperor

EX, EZ, STAND, GAZE = -32.225, 73.885, 1.12, 146                  # where he stands, how high, and which way he looks: at whoever comes in


def emperor():
    """At the ledger's right on a pillar of veined marble (assay.js has its veins): Marcus Aurelius. He is the museum's scan of a cast (scan.py)."""
    M = at(EX, 0, EZ, 180)
    square = lambda rows: tkit.loft([[(sx * w, y, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in rows])      # noqa: E731
    room.add('giallo', [tkit.bev(square([(0, 0.185), (0.085, 0.185)]), 0.006), tkit.bev(square([(0.135, 0.142), (STAND - 0.100, 0.142)]), 0.005)], M, dice=0.28, tone=0.30)
    room.add('giallo', [square([(0.085, 0.176), (0.094, 0.179), (0.104, 0.176), (0.112, 0.164), (0.120, 0.153), (0.135, 0.149)]), square([(STAND - 0.115, 0.146), (STAND - 0.103, 0.149), (STAND - 0.090, 0.152), (STAND - 0.072, 0.166), (STAND - 0.056, 0.176), (STAND - 0.045, 0.177)])], M, tone=0.30)
    room.add('giallo', tkit.bev(square([(STAND - 0.045, 0.185), (STAND, 0.185)]), 0.005), M, dice=0.13, tone=0.30)
    G = at(EX, STAND, EZ, GAZE)
    room.pivot('bust', (G @ np.array([0, 0, 0, 1.0]))[:3])
    room.add('statuary', cast('marcus-aurelius'), G, to='bust')
    room.close = ['bust']
    room.spot('name', (M @ np.array([0, STAND - 0.235, 0.1435, 1.0]))[:3])
    room.spot('forge', (LX - 0.20, 1.245, Z1 - 0.004))


# -- the furnace

FX, FZ = -33.42, 68.05                                          # its middle


def furnace():
    """A muffle furnace in the corner: a brick body, a stone lip, a dome of clay, an iron door on a chain, a flue into the ceiling."""
    M = at(FX, 0, FZ)
    w, d = 0.62, 0.55
    room.add('brick', parts.wall(2 * w, 0.0, 0.86, 2 * d, [{'u': w, 'w': 0.46, 'y0': 0.0, 'y1': 0.26, 'arch': True, 'rise': 0.20}]), M @ shift(-w, 0, d), dice=0.5)
    room.add('soot', block(-0.26, 0.26, 0, 0.5, -0.10, -0.08, bevel=0), M)
    room.add('oak', [tkit.geo(tkit.loft([[(x, r_ * math.sin(a) * k, r_ * math.cos(a) * k) for a in (TAU * i / 7 for i in range(7))] for x, k in ((-0.20, 0.96), (0.20, 1.0))])).xf(shift(0, 0.05 + 0.095 * (j // 3), 0.12 + 0.105 * (j % 3) + 0.05 * (j // 3)) @ rot('x', 40 * j)) for j, r_ in enumerate((0.05, 0.047, 0.052, 0.046, 0.05))], M, grain='x')
    room.add('stone', block(-w - 0.05, w + 0.05, 0.86, 0.94, -d, d + 0.06, bevel=0.014), M, grain='x', dice=0.4)
    dome = [(0.50, 0.94), (0.505, 1.02), (0.485, 1.18), (0.42, 1.34), (0.30, 1.46), (0.19, 1.52), (0.16, 1.60), (0.155, CEIL)]
    shell = tkit.loft([[(r * math.cos(a), y, r * math.sin(a) - 0.02) for a in (TAU * k / 40 for k in range(40))] for r, y in dome], caps=False)
    cut = tkit.to_bm(tkit.geo(shell))
    import bmesh
    gone = [f for f in cut.faces if f.calc_center_median().z > 0.30 and abs(f.calc_center_median().x) < 0.21 and f.calc_center_median().y < 1.16]
    bmesh.ops.delete(cut, geom=gone, context='FACES')
    room.add('clay', cut, M, dice=0.3, tone=0.1)
    room.add('iron', [tkit.geo(band(r, r2, y, y + 0.03, 0.006, 40)).xf(shift(0, 0, -0.02)) for r, r2, y in ((0.200, 0.185, 1.50), (0.156, 0.156, 2.40), (0.156, 0.156, 3.30))], M)
    # Its mouth: an arch of clay, the muffle inside it all aglow, a tray with a cupel and its button of gold.
    room.add('clay', tkit.loft([[(r * math.cos(t), 0.94 + (r + 0.02) * max(0.0, math.sin(t)) * 1.10, z) for r, z in ((0.21, 0.24), (0.255, 0.24), (0.262, 0.54), (0.250, 0.56), (0.215, 0.56), (0.205, 0.54))] for t in np.linspace(0, math.pi, 19)], ring_closed=True), M, tone=0.3)
    inner = tkit.geo(tkit.loft([[(0.205 * math.cos(t) * k, 0.945 + 0.245 * math.sin(t) * k, z) for t in np.linspace(0, math.pi, 13)] for z, k in ((0.50, 0.95), (0.34, 0.95), (0.10, 0.90), (0.0, 0.68))], caps=False, ring_closed=False))
    for g in (inner, tkit.Geo(inner.V, *tkit._flip(inner.L, inner.C))):
        room.add('hot', g, M, ghost=True, tone=0.4)
    room.add('hot', block(-0.19, 0.19, 0.945, 1.13, 0.0, 0.01, bevel=0), M, ghost=True, tone=0.7)
    room.add('limewash', [tkit.geo(lathe([(0, 0), (0.026, 0), (0.033, 0.026), (0.027, 0.028), (0.016, 0.014), (0, 0.012)], 18)).xf(shift(x, 0.948, 0.36 + 0.05 * abs(x))) for x in (-0.09, 0.0, 0.09)], M)
    room.add('hot', [tkit.geo(tkit.ball(0.012, (x, 0.966, 0.36 + 0.05 * abs(x)), 1, (1, 0.7, 1))) for x in (-0.09, 0.0, 0.09)], M, ghost=True)
    room.pivot('hatch', (FX, 0.945, FZ + 0.575))
    H = M @ shift(0, 0.945, 0.575)
    arch = [(0.235, 0.0), *[(0.235 * math.cos(t), 0.02 + 0.260 * math.sin(t)) for t in np.linspace(0.02, math.pi - 0.02, 21)], (-0.235, 0.0)]
    room.add('iron', prism(arch, 0.0, 0.016, 'z', bevel=0.004), H, to='hatch', lit_at=(0, 0.3, 0.25))
    room.add('iron', [tkit.geo(tube([(-0.075, 0.105, 0.018), (-0.075, 0.105, 0.055), (0.075, 0.105, 0.055), (0.075, 0.105, 0.018)], 0.008, 8)), *[tkit.geo(tkit.ball(0.010, (0.195 * math.cos(t), 0.02 + 0.218 * math.sin(t), 0.017), 1)) for t in np.linspace(0.15, math.pi - 0.15, 8)]], H, to='hatch', lit_at=(0, 0.3, 0.25))
    room.add('iron', [tkit.geo(tube([(s * 0.13, 0.225, 0.010), (s * 0.05, 0.36, -0.02), (0, 0.44, -0.05)], 0.0045, 6)) for s in (-1, 1)], H, to='hatch', lit_at=(0, 0.3, 0.25))      # the chains it is drawn up by, to a ring on the dome
    room.add('iron', tube([(0, 0, 0), (0, 0.44, -0.10)], 0.0055, 6), M @ shift(0, 1.385, 0.525))
    room.spot('heat', (FX, 1.12, FZ + 0.92))
    room.point(WALLS, (FX, 1.16, FZ + 1.00), 15 if DAY else 19, 0.12)      # what gets round its door: off from the mouth, or its clay is burnt white
    room.point(WALLS, (FX, 0.20, FZ + 0.42), 7, 0.05)
    # What tends it, leaned on its side, and on the lip.
    room.add('iron', [tkit.geo(tube([(0, 0, 0), (0, 1.25, 0)], 0.009, 8)), tkit.geo(tube([(0, 0, 0), (0.05, -0.02, 0), (0.09, 0.03, 0)], 0.008, 7)), tkit.geo(turn(ring(0.028, 0.006, 16, 6), 'x', 90)).xf(shift(0, 1.28, 0))], at(FX + 0.76, 0.03, FZ + 0.32) @ rot('z', 6))
    room.add('iron', [tkit.geo(tube([(0, 0, s * 0.030), (0.32, 0.002, s * 0.014), (0.42, 0.004, 0.0), (0.50, 0, -s * 0.030), (0.58, 0, -s * 0.006)], [0.006, 0.007, 0.011, 0.008, 0.006], 7)) for s in (-1, 1)], at(FX + 0.30, 0.949, FZ + 0.10, 82))
    room.add('clay', [tkit.geo(lathe([(0, 0), (0.038, 0), (0.052, 0.045), (0.056, 0.095), (0.050, 0.098), (0.044, 0.050), (0, 0.020)], 22)).xf(shift(x, 0.94, z)) for x, z in ((0.50, 0.32), (0.56, 0.20), (-0.55, 0.42))], M, tone=0.05)


# -- shelves

def vials():
    """On the back wall south of the window, and round to the south one: acids and salts, by day in glazed ware, after hours alight."""
    q = rng('vials')
    F = at(X0, 0, 72.95, 90)                                    # x to the visitor's right, which is north
    L = 2.05
    for r, y in enumerate((0.92, 1.34, 1.76)):
        deep = 0.36 if r == 0 else 0.22
        room.add('oak', boards(-L / 2, L / 2, y - 0.030, y, 0, deep, 1, 'x', 0.007), F, grain='x', dice=0.4)
        for x in (-L / 2 + 0.12, L / 2 - 0.12):
            room.add('oak', prism([(0, y - 0.03), (deep - 0.03, y - 0.03), (deep - 0.05, y - 0.055), (0.045, y - 0.16), (0, y - 0.19)], x - 0.018, x + 0.018, 'x', bevel=0.004), F)
        room.add('bronze', tube([(-L / 2 + 0.02, y + 0.045, deep - 0.010), (L / 2 - 0.02, y + 0.045, deep - 0.010)], 0.0035, 6), F)
        x, k = -L / 2 + 0.11, 0
        while x < L / 2 - 0.08:
            s = 0.90 + 0.42 * q.random()
            P = F @ place(x, y, deep * 0.5)
            if DAY or r == 2:
                h, c = 0.19 * s, 0.050 * s
                # Four kinds: a straight jar tied over with cloth, a squat one with a lid and a knob, a waisted drug jar, a small flask with a stopper.
                kind = int(4 * q.random())
                prof, cap, mat = [
                    ([(0, 0), (c * 0.8, 0), (c, h * 0.12), (c, h * 0.62), (c * 0.62, h * 0.78), (c * 0.62, h * 0.86), (c * 0.76, h * 0.90), (0, h * 0.92)], [(c * 0.80, h * 0.86), (c * 0.74, h * 0.98), (0, h * 1.03)], 'cloth'),
                    ([(0, 0), (c * 0.7, 0), (c * 1.25, h * 0.20), (c * 1.30, h * 0.36), (c * 0.95, h * 0.54), (c * 1.02, h * 0.58), (0, h * 0.58)], [(c * 1.06, h * 0.575), (c * 0.90, h * 0.64), (c * 0.20, h * 0.69), (c * 0.26, h * 0.76), (0, h * 0.79)], 'bronze'),
                    ([(0, 0), (c * 0.86, 0), (c * 0.90, h * 0.10), (c * 0.68, h * 0.42), (c * 0.70, h * 0.62), (c * 0.92, h * 0.94), (c * 0.70, h * 1.0), (c * 0.86, h * 1.05), (0, h * 1.02)], [(c * 0.90, h * 1.02), (c * 0.82, h * 1.12), (0, h * 1.15)], 'parch'),
                    ([(0, 0), (c * 0.6, 0), (c * 1.02, h * 0.22), (c * 0.90, h * 0.42), (c * 0.34, h * 0.60), (c * 0.30, h * 0.84), (c * 0.44, h * 0.88), (0, h * 0.88)], [(c * 0.24, h * 0.88), (c * 0.30, h * 0.98), (0, h * 1.0)], 'straw')][kind]
                room.add(('glaze', 'glaze', 'glaze', 'clay', 'clay', 'limewash', 'marble')[int(7 * q.random())], lathe(prof, 16), P, tone=(0.10, 0.35, 0.62, 0.90)[int(4 * q.random())])
                room.add(mat, lathe(cap, 11), P, tone=0.8)
                if kind != 1 and q.random() < 0.8:
                    out = (c, 0, c * 0.79, c * 1.02)[kind]
                    room.add('parch', block(-0.020 * s, 0.020 * s, h * 0.24, h * 0.44, out - 0.004, out + 0.003, bevel=0), P @ rot('y', 14 * (q.random() - 0.5)), tone=0.6)
            else:
                bottle(P, s, (k + 2 * r) % 5, (k * 3 + r) % 4, k)
            x += 0.150 + 0.075 * q.random()
            k += 1
        a, b = (F @ np.array([0, y + (0.36 if r < 2 else 0.42), deep - 0.015, 1.0]))[:3], (F @ np.array([0, y + 0.08, 0.02, 1.0]))[:3]      # small flames behind each lip light what is under it
        room.area(WALLS, tuple(a), tuple(b), 0.03, L * 0.9, 11.0 if DAY else 4.0)
    # Under it a chest of small drawers, for weights.
    C = at(X0, 0, 72.95, 90)
    room.add('lacquer', block(-0.86, 0.86, 0.0, 0.74, 0, 0.40, bevel=0.008), C, dice=0.4)
    room.add('lacquer', block(-0.89, 0.89, 0.74, 0.775, 0, 0.43, bevel=0.010), C, grain='x', dice=0.4)
    for r in range(3):
        for k in range(6):
            x, y = -0.715 + 0.286 * k, 0.07 + 0.222 * r
            room.add('lacquer', block(x - 0.130, x + 0.130, y, y + 0.200, 0.40, 0.413, bevel=0.005), C, grain='x')
            room.add('bronze', tkit.geo(turn(lathe([(0, 0), (0.016, 0), (0.013, 0.008), (0.018, 0.018), (0, 0.024)], 14), 'x', 90)).xf(shift(x, y + 0.075, 0.413)), C)
            room.add('parch', block(x - 0.045, x + 0.045, y + 0.125, y + 0.160, 0.413, 0.4145, bevel=0), C, tone=0.4)


def by_the_door():
    """The north-east corner: a chest with bars in it; behind the south leaf, a jar."""
    chest(at(-27.72, 0, 67.80, 0), 0.92, 0.50, 0.46)
    q = rng('bars')
    for k in range(7):
        room.add('gold' if k % 3 else 'ironworn', tkit.bev(tkit.loft([[(sx * 0.10 * a, y, sz * 0.038 * b) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, a, b in ((0, 1, 1), (0.042, 0.9, 0.7))]), 0.004), at(-28.75 + 0.09 * (k % 4) + 0.045 * (k // 4), 0.255 + 0.044 * (k // 4), 67.72, 90 + 4 * (q.random() - 0.5)))
    room.add('oak', boards(-28.98, -28.38, 0.215, 0.25, 67.50, 67.94, 2, 'x', 0.008), grain='x')
    room.add('oak', [block(x - 0.03, x + 0.03, 0, 0.215, z - 0.03, z + 0.03, bevel=0.007) for x in (-28.92, -28.44) for z in (67.56, 67.88)])
    basket(at(-29.92, 0, 73.84), 0.20, 0.30)
    for k in range(6):
        room.add('parch', tkit.geo(cylinder(0.019, 0.50, (0, 0.25, 0), 14, 0.002)), at(-29.92 + 0.06 * math.sin(2.1 * k), 0.10, 73.84 + 0.06 * math.cos(2.1 * k)) @ rot('z', 9 * math.sin(k * 1.7)) @ rot('x', 8 * math.cos(k * 2.3)))
    room.add('clay', lathe([(0, 0), (0.12, 0), (0.14, 0.02), (0.235, 0.26), (0.250, 0.44), (0.21, 0.62), (0.13, 0.72), (0.135, 0.76), (0.165, 0.78), (0.155, 0.80), (0.115, 0.78), (0.11, 0.70), (0, 0.66)], 30), at(-27.62, 0, 73.78), tone=0.6)
    room.add('oak', staves(0.32, 0.13, 0.155, 12, 0.014), at(-29.42, 0, 73.86))
    room.add('iron', [band(0.139, 0.143, 0.05, 0.075, 0.004, 26), band(0.151, 0.155, 0.24, 0.265, 0.004, 26)], at(-29.42, 0, 73.86))


def hung():
    """Over the drum: by day nothing is between it and the window; after hours a lamp of pierced bronze."""
    if DAY:
        return
    y = 2.36
    M = at(CX, y, CZ)
    body = [(0.0, -0.17), (0.02, -0.165), (0.05, -0.13), (0.115, -0.07), (0.150, 0.0), (0.130, 0.07), (0.070, 0.125), (0.040, 0.15), (0.030, 0.19), (0, 0.20)]
    for k in range(12):                                         # ribs, and glass between them
        a = TAU * k / 12
        room.add('bronze', tube([(r * math.cos(a), v, r * math.sin(a)) for r, v in body[2:8]], 0.0055, 6), M)
    room.add('shade', lathe([(r * 0.95, v) for r, v in body[2:8]], 24), M, ghost=True)
    room.add('bronze', [lathe([(0, -0.20), (0.012, -0.195), (0.022, -0.165), (0.058, -0.125), (0.050, -0.120), (0, -0.14)], 24), lathe([(0.151, -0.012), (0.162, -0.006), (0.162, 0.008), (0.151, 0.014)], 36), lathe([(0.072, 0.120), (0.045, 0.150), (0.028, 0.195), (0.010, 0.215), (0, 0.215), (0, 0.14)], 24)], M)
    room.add('bronze', tube([(CX, y + 0.20, CZ), (CX, CEIL - 0.02, CZ)], 0.006, 6))


def lights():
    a, b, y0, y1 = WINDOW
    mid = ((y0 + y1) / 2, (a + b) / 2)
    if DAY:
        way = np.array([X0 - 0.2 - CX, mid[0] - 1.10, mid[1] - CZ])
        room.sun(BEAMLIGHT, tuple(way / np.linalg.norm(way)), 9.0, 1.6)
        room.area(BEAMLIGHT, (X0 - 0.35, mid[0], mid[1]), (CX, 0.9, CZ), b - a, y1 - y0, 60)
        room.area(BEAMLIGHT, (CX, 1.9, CZ), (CX, 1.0, CZ), 0.10, 0.10, 3)
    else:
        room.point(BEAMLIGHT, (CX, 2.10, CZ), 125, 0.06)
        room.point(BEAMLIGHT, (CX, 2.62, CZ), 30, 0.10)
    if DAY:
        room.sun(SKY, (0.68, 0.72, -0.10), 3.2, 1.2)              # what of the day comes in over the threshold
    room.area(SKY, (X1 + 0.75, 2.1, DOOR['mid']), (X1 - 3.2, 0.7, DOOR['mid']), 3.0, 3.4, 210 if DAY else 60)
    room.area(SKY, (EX + 1.55, 2.20, EZ - 0.55), (EX, STAND + 0.42, EZ), 0.36, 0.36, 0.75 if DAY else 0.6, spread=36)      # and what of it finds his face
    # Nothing comes in but by the door and the window.
    room.shade(block(X1 + 0.55, X1 + 0.60, 4.0, 9.0, Z0 - 1, Z1 + 1, bevel=0))
    room.shade(block(X0 - 0.6, X1 + 1, CEIL + 0.10, CEIL + 0.2, Z0 - 1, Z1 + 1, bevel=0))
    for q in (block(X0 - 0.60, X0 - 0.45, 0, 4.2, Z0 - 0.5, a - 0.05, bevel=0), block(X0 - 0.60, X0 - 0.45, 0, 4.2, b + 0.05, Z1 + 0.5, bevel=0), block(X0 - 0.60, X0 - 0.45, 0, y0 - 0.12, a - 0.05, b + 0.05, bevel=0), block(X0 - 0.60, X0 - 0.45, y1 + 0.05, 4.2, a - 0.05, b + 0.05, bevel=0)):
        room.shade(q)


fabric()
drum()
for each in range(3):
    screen(each)
    judge(each)
wheel()
ledger()
emperor()
furnace()
vials()
by_the_door()
hung()
sconce(at(-28.75, 1.86, Z1, 180), 26 if DAY else 38)
sconce(at(-29.55, 1.96, Z0, 0), 32 if DAY else 42)
sconce(at(-32.35, 1.96, Z0, 0), 32 if DAY else 38)
room.area(WALLS, (WX, 1.05, Z0 + 0.95), (WX, WY + 0.1, Z0), 0.9, 0.5, 34.0 if DAY else 5.0)      # and what the two of them get back off the floor
lights()
room.outside = [(x, 1.6, z) for x in (-24.6, -20.0) for z in (69.6, 71.62, 73.6)]
room.write(FOLDER)
