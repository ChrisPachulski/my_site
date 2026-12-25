# The tavern's inside (rooms.py 'tavern'), behind the west row's fifth arch: a room for a card game. In the middle a round table with a game half
# played, one lamp hung low over it; against the back wall a cabinet with every card there is; on the north wall the deck's fifty places; along the
# south wall the counter with its hot wine. By Office hours the cards are painted tablets and the lamp is bronze; after hours they are cards, the
# lamp's shade is green glass, and bottles stand where the jugs did.
#
#   blender --background --python tavern.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the ground; src/world/village/interiors/plan.js has the same stands as solids. The door is
# to the east, so the back wall is at X0 and the front at X1.
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import parts                                                  # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, block, cylinder, join, lathe, place, prism, rot, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.things import band, boards, bowl, chain, drape, face, flame, jug, legs, ring, staves, turned      # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['tavern']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
MID = DOOR['mid']
CEIL = 3.92                                                    # the boards over the beams
BEAM = 0.26
TX = -31.05                                                    # the table's middle, on the door's own line
room = Room('tavern', MODE)
LAMP, WALLS, SKY = 0, 1, 2                                     # the light map's three: the lamp over the table, the lamps on the walls, the door


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('tavern', name))


# -- the fabric

def fabric():
    room.add('mosaic', block(X0, X1 + 0.02, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    room.add('fresco', parts.wall(Z1 - Z0, 0.0, CEIL, 0.06, [{'u': MID - Z0, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring'], 'arch': True}]), at(X1, 0, Z0, 270), mapped=True, only=[(-1, 0, 0)])
    room.add('fresco', block(X0 - 0.1, X0, 0, CEIL, Z0, Z1, bevel=0), mapped=True, only=[(1, 0, 0)])
    room.add('fresco', block(X0, X1, 0, CEIL, Z0 - 0.1, Z0, bevel=0), mapped=True, only=[(0, 0, 1)])
    room.add('fresco', block(X0, X1, 0, CEIL, Z1, Z1 + 0.1, bevel=0), mapped=True, only=[(0, 0, -1)])
    room.add('boards', block(X0, X1, CEIL, CEIL + 0.03, Z0, Z1, bevel=0), grain='x', mapped=True, only=[(0, -1, 0)])
    # Seven beams from side to side on a wall plate, a moulding under it, and between them short cross pieces: a coffered ceiling.
    n = 6
    for k in range(n):
        x = X0 + (X1 - X0) * (k + 0.5) / n
        room.add('oak', block(x - 0.10, x + 0.10, CEIL - BEAM, CEIL, Z0, Z1, bevel=0.016), grain='z', dice=0.6)
    for j in range(5):
        z = Z0 + (Z1 - Z0) * (j + 0.5) / 5
        room.add('oakdark', block(X0, X1, CEIL - 0.13, CEIL, z - 0.055, z + 0.055, bevel=0.010), grain='x', dice=0.6)
    prof = [(0.0, 0.0), (0.03, 0.0), (0.045, 0.03), (0.045, 0.06), (0.09, 0.11), (0.10, 0.15), (0.0, 0.15)]
    y = CEIL - BEAM - 0.15
    for g, a, b in ((shift(0, y, Z0), X0, X1), (shift(0, y, Z1) @ np.diag([1, 1, -1, 1]), X0, X1)):
        room.add('lacquer', tkit.loft([[(x, v, z) for z, v in prof] for x in np.linspace(a, b, 9)]), g, grain='x')
    for g in (shift(X0, y, 0), shift(X1, y, 0) @ np.diag([-1, 1, 1, 1])):
        room.add('lacquer', tkit.loft([[(d, v, z) for d, v in prof] for z in np.linspace(Z0, Z1, 9)]), g, grain='z')


# -- cards: tablets of painted wood by day

def card(M, tone, w=0.105, h=0.147, to='still', back=True, lit_at=None, thick=None):
    """One, its picture along +z of M, its foot on y = 0. tone: which it is."""
    t = thick or (0.007 if DAY else 0.0022)
    room.add('oak' if DAY else 'parch', block(-w / 2, w / 2, 0, h, -t, -0.0004, bevel=0), M, to=to, tone=0.5, lit_at=lit_at, only=None)
    room.add('card', face(w, h), M, to=to, tone=tone, lit_at=lit_at, face=True)
    if back:
        room.add('back', face(w, h), M @ shift(0, 0, -t - 0.0004) @ rot('y', 180), to=to, tone=tone, lit_at=lit_at, face=True)


def cabinet():
    """Every card there is: eight posts of four, each post a spindle that turns its cards from their backs to their faces."""
    W, H, D = 3.28, 2.72, 0.46
    M = at(X0, 0, MID, 90)                                      # x to the visitor's right as they look at it, z out of the wall
    put = lambda mat, g, **k: room.add(mat, g, M, **k)
    # Plinth and drawers.
    put('lacquer', block(-W / 2 - 0.05, W / 2 + 0.05, 0, 0.09, 0, D + 0.07, bevel=0.012), grain='x', dice=0.5)
    put('lacquer', block(-W / 2, W / 2, 0.09, 0.50, 0, D + 0.02, bevel=0.006), grain='x', dice=0.4)
    put('lacquer', block(-W / 2 - 0.05, W / 2 + 0.05, 0.50, 0.56, 0, D + 0.08, bevel=0.016), grain='x', dice=0.3)
    for k in range(6):
        x = -W / 2 + W * (k + 0.5) / 6
        w = W / 12 - 0.035
        put('lacquer', block(x - w, x + w, 0.125, 0.465, D + 0.02, D + 0.036, bevel=0.007), grain='x', dice=0.3)
        put('lacquer', block(x - w + 0.045, x + w - 0.045, 0.17, 0.42, D + 0.036, D + 0.046, bevel=0.006), grain='x', dice=0.3)
        put('bronze', tkit.geo(turn(lathe([(0, 0), (0.024, 0), (0.022, 0.006), (0.010, 0.012), (0, 0.014)], 18), 'x', 90)).xf(shift(x, 0.315, D + 0.046)))
        put('bronze', tkit.geo(turn(ring(0.026, 0.0042, 20, 6), 'x', 82)).xf(shift(x, 0.290, D + 0.060)))
    # The case: ends, a post between its two halves, the back, shelves.
    y0, y1 = 0.56, H
    for x in (-W / 2 + 0.035, 0.0, W / 2 - 0.035):
        put('lacquer', block(x - 0.035, x + 0.035, y0, y1, 0, D, bevel=0.006), dice=0.3)
        put('lacquer', join(block(x - 0.052, x + 0.052, y0, y1 + 0.02, D - 0.01, D + 0.018, bevel=0.006), block(x - 0.030, x + 0.030, y0 + 0.10, y1 - 0.08, D + 0.018, D + 0.030, bevel=0.005)), dice=0.3)
        put('bronze', tkit.geo(turn(lathe([(0, 0), (0.030, 0), (0.027, 0.008), (0.014, 0.014), (0.010, 0.024), (0, 0.026)], 18), 'x', 90)).xf(shift(x, y1 - 0.03, D + 0.018)))
    put('lacquer', block(-W / 2, W / 2, y0, y1, 0, 0.02, bevel=0), dice=0.35, tone=0.1)
    pitch = (y1 - y0) / 4
    for r in range(1, 4):
        y = y0 + pitch * r
        for s in (-1, 1):
            a, b = sorted((s * 0.035, s * (W / 2 - 0.07)))
            put('lacquer', block(a, b, y - 0.026, y, 0.02, D - 0.05, bevel=0.005), grain='x', dice=0.22)
    for r in range(4):                                          # a rail along the front of every shelf, on little posts
        y = y0 + pitch * r
        for s in (-1, 1):
            a, b = sorted((s * 0.040, s * (W / 2 - 0.075)))
            put('bronze', tube([(a, y + 0.050, D - 0.065), (b, y + 0.050, D - 0.065)], 0.0042, 6))
            put('bronze', [cylinder(0.0034, 0.05, (a + (b - a) * (j + 0.5) / 5, y + 0.025, D - 0.065), 6) for j in range(5)])
    # Its head: an arch over each half with a gilt edge, and a cornice.
    for s in (-1, 1):
        a, b = sorted((s * 0.052, s * (W / 2 - 0.087)))
        mid, half = (a + b) / 2, (b - a) / 2
        arc = [(mid + half * math.cos(t), y1 - 0.30 + 0.27 * math.sin(t)) for t in np.linspace(0, math.pi, 33)]
        for p, q in ((arc[:17], (b, y1 + 0.02)), (arc[16:], (a, y1 + 0.02))):      # the two spandrels
            put('lacquer', prism([*p, (mid, y1 + 0.02), q] if q[0] == b else [*p, q, (mid, y1 + 0.02)], D - 0.03, D + 0.010, 'z'))
        rim = [tkit.geo(tkit.loft([[(mid + (half + dr) * math.cos(t), y1 - 0.30 + (0.27 + dr) * math.sin(t), z) for dr, z in ((-0.012, D + 0.006), (-0.012, D + 0.020), (0.006, D + 0.026), (0.020, D + 0.016), (0.020, D + 0.006))] for t in np.linspace(0, math.pi, 37)]))]
        put('bronze', rim)
        for u in (-1, 1):                                       # a leaf in each corner
            put('bronze', tkit.loft([[(mid + u * (half - 0.03 - 0.20 * t) + w * 0.5, y1 - 0.035 + w * (0.30 + 0.5 * t) - 0.012 * t, D + 0.010 + z) for w, z in ((-0.030 * math.sin(math.pi * (0.1 + 0.9 * t)), 0), (0, 0.012), (0.030 * math.sin(math.pi * (0.1 + 0.9 * t)), 0))] for t in np.linspace(0, 1, 9)]))
    prof = [(D, 0.02), (D + 0.03, 0.02), (D + 0.045, 0.05), (D + 0.05, 0.08), (D + 0.11, 0.13), (D + 0.13, 0.17), (D + 0.13, 0.20), (0.0, 0.20), (0.0, 0.02)]
    put('lacquer', tkit.loft([[(x * (W / 2 + max(0, z - D)) , y1 + v, z) for z, v in prof] for x in np.linspace(-1, 1, 13)]), grain='x')
    put('bronze', tube([(-W / 2 - 0.04, y1 + 0.055, D + 0.048), (W / 2 + 0.04, y1 + 0.055, D + 0.048)], 0.006, 8))
    # Finials.
    for x in (-W / 2 + 0.05, W / 2 - 0.05):
        room.add('bronze', lathe([(0, 0.0), (0.055, 0.0), (0.055, 0.015), (0.030, 0.03), (0.022, 0.05), (0.050, 0.09), (0.058, 0.12), (0.046, 0.155), (0.018, 0.185), (0.010, 0.21), (0, 0.22)], 24), M @ shift(x, y1 + 0.20, D - 0.02))
    # The posts: a spindle through four shelves, four cards on it.
    half = W / 2 - 0.07 - 0.035
    for p in range(8):
        k = p % 4
        x = (-W / 2 + 0.07 if p < 4 else 0.035) + half * (k + 0.5) / 4
        z = D * 0.52
        name = 'post%d' % p
        room.pivot(name, (M @ np.array([x, 0.0, z, 1.0]))[:3])
        put('bronze', cylinder(0.0055, y1 - y0 - 0.02, (x, (y0 + y1) / 2, z - 0.010), 8), to=name)
        for r in range(4):
            y = y0 + pitch * r + 0.085
            tone = ((p * 5 + r * 11) % 32 + 0.5) / 32
            C = M @ shift(x, y, z)
            w, h = 0.232, 0.325
            room.add('bronze', join(block(-w / 2 - 0.009, w / 2 + 0.009, -0.010, 0.0, -0.012, 0.006, bevel=0.002), block(-w / 2 - 0.009, w / 2 + 0.009, h, h + 0.009, -0.012, 0.006, bevel=0.002), *[block(q * (w / 2 + 0.0045) - 0.0045, q * (w / 2 + 0.0045) + 0.0045, 0, h, -0.012, 0.006, bevel=0.002) for q in (-1, 1)]), C, to=name, lit_at=(0.35, 0, 0))
            card(C, tone, w, h, to=name, lit_at=(0.35, 0, 0), thick=0.006)
    # The crank that turns them, on the right-hand end post.
    cx, cy = W / 2 + 0.0, 1.18
    room.add('bronze', tkit.geo(turn(lathe([(0, 0), (0.060, 0), (0.056, 0.010), (0.030, 0.018), (0.022, 0.050), (0, 0.052)], 24), 'z', -90)), M @ shift(cx, cy, D - 0.14))
    room.pivot('crank', (M @ np.array([cx + 0.05, cy, D - 0.14, 1.0]))[:3])
    K = M @ shift(cx + 0.05, cy, D - 0.14)
    room.add('ironworn', block(-0.007, 0.007, -0.02, 0.17, -0.014, 0.014, bevel=0.004), K, to='crank')
    room.add('oak', tkit.geo(turn(lathe([(0, 0), (0.014, 0.0), (0.018, 0.03), (0.016, 0.07), (0.019, 0.095), (0, 0.10)], 14), 'z', -90)), K @ shift(0.004, 0.155, 0), to='crank')
    room.spot('cabinet', (M @ np.array([0, 1.6, D, 1.0]))[:3])


# -- the game

def table():
    M = at(TX, 0, MID)
    R = 0.80
    room.add('oak', lathe([(0, 0.715), (R - 0.10, 0.715), (R - 0.03, 0.722), (R, 0.738), (R + 0.004, 0.752), (R - 0.006, 0.766), (R - 0.03, 0.772), (R - 0.085, 0.772), (R - 0.085, 0.766), (0, 0.766)], 56), M, grain='x', dice=0.4)
    room.add('bronze', lathe([(R - 0.098, 0.766), (R - 0.098, 0.7735), (R - 0.084, 0.7735), (R - 0.084, 0.766)], 56), M)
    room.add('felt', lathe([(0, 0.7685), (0.30, 0.7685), (R - 0.098, 0.7685)], 48), M, dice=0.20)
    room.add('bronze', [tkit.ball(0.0095, ((R + 0.001) * math.cos(a), 0.745, (R + 0.001) * math.sin(a)), 1) for a in (TAU * k / 40 for k in range(40))], M)
    room.add('oak', lathe([(0, 0.30), (0.085, 0.30), (0.120, 0.335), (0.125, 0.36), (0.070, 0.40), (0.058, 0.44), (0.085, 0.50), (0.105, 0.56), (0.075, 0.625), (0.090, 0.645), (0.20, 0.690), (0.26, 0.715), (0, 0.715)], 32), M)
    for k in range(3):                                          # three legs out of the pillar, each on a paw
        L = M @ rot('y', 120 * k + 30)
        path = [(0.05, 0.345, 0), (0.17, 0.35, 0), (0.29, 0.27, 0), (0.37, 0.15, 0), (0.43, 0.07, 0), (0.50, 0.035, 0)]
        room.add('oak', tube(path, [0.052, 0.050, 0.044, 0.038, 0.036, 0.040], 14), L)
        room.add('bronze', tkit.ball(0.050, (0.505, 0.036, 0), 2, (1.25, 0.72, 0.95)), L)
        room.add('bronze', [tkit.ball(0.017, (0.565, 0.018, dz), 1, (1.4, 1, 0.9)) for dz in (-0.030, 0.0, 0.030)], L)


# What lies on it. South is the visitor's own side as they come round by the left; both hands are the same to whoever sits behind them.
FELT = 0.7690


def game():
    q = rng('game')
    M = at(TX, FELT, MID)
    flat = lambda x, z, yaw=0.0, lift=0.0: M @ place(x, 0.0085 + lift if DAY else 0.0035 + lift, z, yaw) @ rot('x', -90)
    w, h = 0.105, 0.147
    for s, tones in ((1, (0.11, 0.36, 0.70, 0.86)), (-1, (0.20, 0.52, 0.61, 0.95))):       # in play, before each
        for k, tone in enumerate(tones):
            tired = (s > 0 and k == 1) or (s < 0 and k == 2)    # one a side has been used, and lies crosswise
            card(flat(s * (-0.215 + 0.143 * k), s * 0.165, (0 if s > 0 else 180) + (90 if tired else 0) + 5 * (q.random() - 0.5)) @ shift(0, -h / 2, 0), tone, back=False)
        # Its leader, larger, set apart in a frame.
        L = M @ place(s * 0.42, 0.012, s * 0.10, (0 if s > 0 else 180) + 2) @ rot('x', -90)
        room.add('bronze', join(*[block(a, b, c, d, -0.010, 0.003, bevel=0.002) for a, b, c, d in ((-0.066, 0.066, -0.092, -0.083), (-0.066, 0.066, 0.083, 0.092), (-0.066, -0.057, -0.083, 0.083), (0.057, 0.066, -0.083, 0.083))]), L)
        card(L @ shift(0, -0.083, 0), 0.03 if s > 0 else 0.78, 0.114, 0.166, back=False)
        # What is left to draw, backs up, not quite square; and what has been thrown away beside it.
        for k in range(9):
            C = M @ place(-s * 0.40 + 0.003 * (q.random() - 0.5), 0.0042 + 0.0068 * k, s * 0.155 + 0.004 * (q.random() - 0.5), 4 * (q.random() - 0.5)) @ rot('x', -90)
            room.add('oak' if DAY else 'parch', block(-w / 2, w / 2, -h / 2, h / 2, -0.0042, 0.0022, bevel=0), C, tone=0.3 + 0.4 * q.random())
            if k == 8:
                room.add('back', face(w, h), C @ shift(0, -h / 2, 0.0026), tone=0.4, face=True)
        for k in range(5):                                      # what they pay with
            a = -0.24 + 0.052 * k
            room.add('gem' if not DAY else 'bronze', lathe([(0, 0), (0.017, 0), (0.019, 0.003), (0.019, 0.007), (0.014, 0.010), (0, 0.011)], 18), M @ place(s * a, 0.0005, s * 0.315 + 0.006 * math.sin(3 * k)), tone=0.15 + 0.35 * (s > 0))
        # Each hand's stand: a curved bar with a groove, seven degrees back.
        rack = [[(r * math.sin(a), y, s * (0.10 + r * math.cos(a) * 1.0)) for r, y in ((0.395, 0), (0.455, 0), (0.452, 0.020), (0.434, 0.026), (0.430, 0.012), (0.422, 0.012), (0.418, 0.032), (0.399, 0.028))] for a in np.linspace(-0.74, 0.74, 21)]
        room.add('oak', tkit.loft(rack), M, grain='x')
    hand(1)
    hand(-1)
    # Cups, and a pair of dice by the far hand.
    cup = lathe([(0, 0), (0.026, 0), (0.028, 0.004), (0.012, 0.012), (0.010, 0.030), (0.030, 0.048), (0.040, 0.075), (0.041, 0.098), (0.038, 0.098), (0.036, 0.076), (0.026, 0.055), (0, 0.050)], 24)
    cup = tkit.geo(cup)
    if DAY:
        for x, z in ((0.60, 0.30), (-0.62, -0.28)):
            room.add('glaze', cup, M @ shift(x, 0, z), tone=0.9 if x > 0 else 0.1)
            room.add('water', lathe([(0, 0.083), (0.037, 0.083)], 20), M @ shift(x, 0, z))
    else:
        for x, z, yaw in ((0.60, 0.30, 30), (-0.62, -0.28, 200)):
            mug(M @ place(x, 0, z, yaw))
    for k, (x, z, yaw) in enumerate(((0.575, -0.10, 20), (0.625, -0.055, 65))):
        D = M @ place(x, 0.0, z, yaw)
        room.add('marble', block(-0.011, 0.011, 0, 0.022, -0.011, 0.011, bevel=0.003), D)
        room.add('soot', [tkit.geo(cylinder(0.0021, 0.0006, (a, 0.0223, b), 8)) for a, b in ((-0.005, -0.005), (0.005, 0.005), (0, 0), (-0.005, 0.005), (0.005, -0.005))[:5 if k else 3]], D)


def hand(s):
    """Five cards in a stand, seen from behind it only. The south one's are the site's to lift."""
    for k in range(5):
        a = -0.60 + 0.30 * k
        r = 0.426
        P = (r * math.sin(a), 0.012, s * (0.10 + r * math.cos(a)))
        M = at(TX, FELT, MID) @ shift(*P) @ rot('y', math.degrees(a) if s > 0 else 180 - math.degrees(a)) @ rot('x', -9)
        tone = (0.045, 0.295, 0.42, 0.67, 0.92)[k] if s > 0 else (0.17, 0.545, 0.80, 0.23, 0.36)[k]
        to = 'hand%d' % k if s > 0 else 'still'
        if s > 0:
            room.pivot(to, (M @ np.array([0, 0, 0, 1.0]))[:3])
        card(M, tone, 0.112, 0.157, to=to)


def mug(M):
    """A staved mug with a handle and a head on it."""
    room.add('oak', staves(0.115, 0.040, 0.037, 10, 0.006), M)
    room.add('bronze', [band(0.0402, 0.0398, 0.014, 0.024, 0.0025, 24), band(0.0386, 0.0382, 0.086, 0.096, 0.0025, 24)], M)
    room.add('oak', tube([(0.036, 0.092, 0), (0.066, 0.090, 0), (0.074, 0.060, 0), (0.064, 0.030, 0), (0.038, 0.028, 0)], 0.0065, 8), M)
    room.add('marble', lathe([(0.034, 0.100), (0.036, 0.112), (0.030, 0.122), (0.012, 0.126), (0, 0.124)], 16), M, tone=0.9)


def lamp():
    """Over the table, on three chains: bronze with five spouts by day, and after hours a shade of green glass in a bronze rim."""
    y = 1.86
    M = at(TX, y, MID)
    top = CEIL - BEAM
    if DAY:
        room.add('bronze', lathe([(0, -0.085), (0.020, -0.080), (0.030, -0.062), (0.075, -0.050), (0.150, -0.018), (0.170, 0.012), (0.160, 0.030), (0.105, 0.036), (0.060, 0.050), (0.052, 0.085), (0.070, 0.100), (0.030, 0.125), (0, 0.130)], 36), M)
        for j in range(5):
            S = M @ rot('y', 72 * j + 18)
            room.add('bronze', tube([(0.140, 0.004, 0), (0.205, 0.004, 0), (0.248, 0.016, 0)], [0.040, 0.027, 0.026], 14), S)
            room.add('soot', cylinder(0.016, 0.004, (0.250, 0.030, 0), 12), S)
            room.add('flame', flame(0.085, 0.013, 8), S @ shift(0.250, 0.030, 0), ghost=True)
        room.spot('lamp', (TX, y + 0.09, MID))
        hang, r = 0.62, 0.150
    else:
        out = [(0.062, 0.190), (0.085, 0.178), (0.170, 0.120), (0.245, 0.030), (0.290, -0.060), (0.302, -0.095)]
        shade = [*out, *[(q - 0.006, v - 0.004) for q, v in out[::-1]]]
        room.add('shade', lathe(shade, 44), M, ghost=False)
        room.add('bronze', [lathe([(0.296, -0.108), (0.309, -0.108), (0.312, -0.098), (0.309, -0.088), (0.296, -0.090)], 44), lathe([(0, 0.250), (0.020, 0.245), (0.030, 0.225), (0.066, 0.205), (0.070, 0.186), (0.060, 0.180), (0, 0.185)], 28)], M)
        room.add('bronze', [tube([(q * math.cos(a) * 1.004, v + 0.002, q * math.sin(a) * 1.004) for q, v in out], 0.0032, 5) for a in (TAU * k / 8 for k in range(8))], M)
        room.add('bronze', lathe([(0, -0.050), (0.030, -0.046), (0.062, -0.022), (0.060, -0.004), (0.022, 0.006), (0, 0.006)], 24), M)
        room.add('flame', flame(0.095, 0.019, 9), M @ shift(0, 0.006, 0), ghost=True)
        room.spot('lamp', (TX, y - 0.02, MID))
        hang, r = 0.60, 0.075
    for j in range(3):
        a = TAU * (j + 0.5) / 3
        room.add('bronze', tube([(r * math.cos(a), 0.03 if DAY else 0.19, r * math.sin(a)), (0, hang, 0)], 0.0042, 6), M)
    room.add('bronze', lathe([(0, hang - 0.02), (0.018, hang - 0.012), (0.022, hang + 0.008), (0.008, hang + 0.030), (0, hang + 0.03)], 16), M)
    room.add('bronze', chain((TX, top - 0.02, MID), int((top - y - hang - 0.05) / 0.0603), 0.045))
    room.add('bronze', lathe([(0, 0), (0.05, 0), (0.045, -0.012), (0.015, -0.022), (0.010, -0.05), (0, -0.05)][::-1], 20), at(TX, top, MID))


def chair(x, z, yaw, cloak=False):
    """High backed, its legs turned, a cushion on it."""
    M = at(x, 0, z, yaw)                                        # it faces along +z
    for sx in (-1, 1):
        room.add('oak', turned(0.43, 0.030, 16), M @ shift(sx * 0.205, 0, 0.185))
        room.add('oak', tube([(sx * 0.195, 0, -0.215), (sx * 0.200, 0.43, -0.190), (sx * 0.198, 0.80, -0.225), (sx * 0.190, 1.10, -0.285)], [0.019, 0.024, 0.021, 0.016], 12), M)
        room.add('bronze', tkit.ball(0.024, (sx * 0.190, 1.118, -0.288), 2), M)
        room.add('oak', tube([(sx * 0.205, 0.16, 0.185), (sx * 0.198, 0.16, -0.206)], 0.012, 10), M, grain='z')
    room.add('oak', tube([(-0.2, 0.16, -0.01), (0.2, 0.16, -0.01)], 0.012, 10), M, grain='x')
    room.add('oak', block(-0.245, 0.245, 0.43, 0.465, -0.225, 0.235, bevel=0.012), M, grain='x')
    pad = tkit.loft([[(sx * (0.205 - k) + 0.0, 0.465 + y, sz * (0.200 - k)) for sx, sz in [(math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a))) for a in (TAU * i / 28 for i in range(28))]] for y, k in ((0.0, 0.012), (0.012, 0.0), (0.034, -0.002), (0.052, 0.018), (0.062, 0.07), (0.064, 0.13))])
    room.add('felt' if not DAY else 'cloth', pad, M, tone=0.5)
    for y, dz, bow in ((0.99, -0.262, 0.050), (0.70, -0.214, 0.032)):      # its rails, bowed
        rail = [[(u * 0.195, y + v * 0.045 + 0.028 * (1 - u * u) * (y > 0.9), dz - bow * (1 - u * u) + w * 0.011) for v, w in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for u in np.linspace(-1, 1, 11)]
        room.add('oak', tkit.bev(tkit.loft(rail), 0.004), M, grain='x')
    for u in (-0.105, -0.035, 0.035, 0.105):
        room.add('oak', tube([(u, 0.735, -0.245), (u, 0.86, -0.276), (u, 0.955, -0.302)], [0.0085, 0.011, 0.0085], 9), M)
    if cloak:
        w = 0.40
        rows = []
        for t, drop, z in ((0, -0.34, -0.350), (0.2, -0.12, -0.345), (0.4, 0.02, -0.330), (0.5, 0.052, -0.305), (0.6, 0.020, -0.278), (0.8, -0.16, -0.262), (1, -0.30, -0.250)):
            row = [((i / 16 - 0.5) * w * (1 + 0.10 * abs(t - 0.5)), 1.03 + drop + 0.012 * math.sin(i * 1.3), z + 0.013 * math.sin(i * 1.45 + 2 * t) * (abs(t - 0.5) * 2)) for i in range(17)]
            rows.append(row + [(a, b - 0.004 * (abs(t - 0.5) < 0.2), c + (0.006 if t > 0.5 else -0.006)) for a, b, c in row[::-1]])
        room.add('cloth', tkit.loft(rows), M)


# -- the deck's fifty places

NX, NY, SX, SY = 10, 5, 0.198, 0.232
DX, DY = -31.05, 1.02                                          # the board's middle, and its foot


def deck():
    """On the north wall a board with fifty places, ten by five: forty-seven are filled. Under it a desk with what is left over."""
    q = rng('deck')
    M = at(DX, DY, Z0)
    W, H = NX * SX, NY * SY
    room.add('lacquer', block(-W / 2 - 0.02, W / 2 + 0.02, -0.02, H + 0.02, 0, 0.022, bevel=0), M, grain='x', dice=0.25, tone=0.15)
    for x in [-W / 2 - 0.045, W / 2 + 0.045]:
        room.add('oak', block(x - 0.045, x + 0.045, -0.09, H + 0.09, 0, 0.085, bevel=0.012), M, dice=0.4)
    for y, k in ((-0.045, 0.0), (H + 0.045, 0.03)):
        room.add('oak', block(-W / 2 - 0.10 - k, W / 2 + 0.10 + k, y - 0.045, y + 0.045, 0, 0.090 + k, bevel=0.014), M, grain='x', dice=0.4)
    for k in range(1, NX):
        room.add('oak', block(-W / 2 + SX * k - 0.0055, -W / 2 + SX * k + 0.0055, 0, H, 0.018, 0.050, bevel=0.003), M, dice=0.5)
    for r in range(1, NY):
        room.add('oak', block(-W / 2, W / 2, SY * r - 0.0055, SY * r + 0.0055, 0.018, 0.056, bevel=0.003), M, grain='x', dice=0.4)
    w, h = 0.146, 0.204

    def slot(i):                                                # from the top left, as one reads
        return M @ shift(-W / 2 + SX * (i % NX + 0.5) + 0.004 * (q.random() - 0.5), H - SY * (i // NX + 1) + 0.010, 0.030) @ rot('x', -2.2)
    for i in range(47):
        card(slot(i), ((i * 7) % 32 + 0.5) / 32, w, h, back=False)
    for j in range(3):                                          # the three that are wanted, and one too many: each lies on the desk until it is added
        C = slot(47 + j)
        room.pivot('add%d' % j, (C @ np.array([0, h / 2, 0, 1.0]))[:3])
        card(C, (0.36, 0.955, 0.17)[j], w, h, to='add%d' % j)
        room.add('bronze', join(*[block(a, b, c, d, 0.0, 0.004, bevel=0) for a, b, c, d in ((-0.080, 0.080, -0.004, 0.000), (-0.080, 0.080, 0.206, 0.210), (-0.080, -0.076, 0, 0.206), (0.076, 0.080, 0, 0.206))]), C @ shift(0, 0, -0.006))       # the empty place is rimmed
    C = M @ place(W / 2 + 0.045, 0.40, 0.118, -6) @ rot('z', -7)
    room.pivot('over', (C @ np.array([0, h / 2, 0, 1.0]))[:3])
    card(C, 0.61, w, h, to='over')
    room.spot('pile', (DX + 0.62, 0.90, Z0 + 0.36))
    # The desk under it.
    T = at(DX, 0, Z0)
    room.add('oak', boards(-1.18, 1.18, 0.80, 0.84, 0.03, 0.56, 3, 'x', 0.009), T, grain='x', dice=0.35)
    room.add('oak', [block(-1.10, 1.10, 0.69, 0.80, z - 0.018, z + 0.018, bevel=0.006) for z in (0.07, 0.51)], T, grain='x', dice=0.5)
    for x in (-1.09, 1.09):
        for z in (0.09, 0.49):
            room.add('oak', turned(0.70, 0.036, 16), T @ shift(x, 0, z))
        room.add('oak', block(x - 0.016, x + 0.016, 0.69, 0.80, 0.07, 0.51, bevel=0.005), T, grain='z')
        room.add('oak', block(x - 0.022, x + 0.022, 0.13, 0.17, 0.09, 0.49, bevel=0.006), T, grain='z')
    room.add('oak', block(-1.09, 1.09, 0.13, 0.17, 0.27, 0.31, bevel=0.006), T, grain='x', dice=0.5)
    # On it: cards still to sort in three heaps, a book of rules open at a page, a candle, an ink pot and a pen; under it a chest and two baskets.
    for k in range(17):
        C = T @ place(0.62 + 0.006 * (q.random() - 0.5), 0.844 + 0.0066 * k, 0.33 + 0.008 * (q.random() - 0.5), 8 * (q.random() - 0.5)) @ rot('x', -90)
        room.add('oak' if DAY else 'parch', block(-w / 2, w / 2, -h / 2, h / 2, 0.0, 0.0064, bevel=0), C, tone=0.2 + 0.6 * q.random())
        if k == 16:
            room.add('back', face(w, h), C @ shift(0, -h / 2, 0.0068), tone=0.4, face=True)
    for k, (x, z, yaw, tone) in enumerate(((0.26, 0.36, 14, 0.30), (0.31, 0.29, -9, 0.80), (0.92, 0.30, 24, 0.55), (0.985, 0.38, -12, 0.08))):
        C = T @ place(x, 0.845 + 0.007 * (k % 2), z, yaw) @ rot('x', -90)
        card(C @ shift(0, -h / 2, 0.007), tone, w, h, back=False)
    book(T @ place(-0.42, 0.842, 0.30, 4), 0.30, 0.40)
    room.add('glaze', lathe([(0, 0), (0.030, 0), (0.036, 0.010), (0.036, 0.036), (0.020, 0.046), (0.022, 0.054), (0.015, 0.054), (0.013, 0.044), (0, 0.040)], 24), T @ shift(-0.02, 0.842, 0.20), tone=0.15)
    room.add('straw', tkit.loft([[(sx * w_, y, 0.0015 * sz) for sx, sz in ((-1, 0), (0, -1), (1, 0), (0, 1))] for y, w_ in ((0, 0.0012), (0.07, 0.0016), (0.09, 0.009), (0.17, 0.011), (0.22, 0.002))]), T @ shift(-0.02, 0.862, 0.20) @ rot('z', -24) @ rot('x', 10))
    candle(T @ shift(-0.90, 0.842, 0.24), WALLS)
    chest(at(DX - 0.45, 0.0, Z0 + 0.31, 0), 0.74, 0.42, 0.36)
    basket(at(DX + 0.42, 0, Z0 + 0.30), 0.20, 0.27)
    basket(at(DX + 0.84, 0, Z0 + 0.26), 0.16, 0.36)
    for k in range(7):
        room.add('parch', tkit.geo(cylinder(0.018, 0.46, (0, 0.23, 0), 14, 0.002)), at(DX + 0.84 + 0.055 * math.sin(2.1 * k), 0.10 + 0.02 * (k % 3), Z0 + 0.26 + 0.055 * math.cos(2.1 * k)) @ rot('z', 9 * math.sin(k * 1.7)) @ rot('x', 8 * math.cos(k * 2.3)))
    # The lamp over the board: a lantern on a bracket, dark until the count is right.
    y = DY + H + 0.30
    room.add('iron', [tube([(0, y + 0.08, 0.0), (0, y + 0.10, 0.10), (0, y + 0.16, 0.22), (0, y + 0.12, 0.31), (0, y + 0.06, 0.32)], 0.009, 8), block(-0.030, 0.030, y - 0.02, y + 0.16, 0, 0.012, bevel=0.004)], at(DX, 0, Z0))
    L = at(DX, y - 0.19, Z0 + 0.32)
    room.add('bronze', [lathe([(0, 0), (0.075, 0), (0.078, 0.008), (0.066, 0.018), (0, 0.020)], 24), lathe([(0, 0.245), (0.012, 0.243), (0.016, 0.225), (0.040, 0.205), (0.075, 0.180), (0.080, 0.170), (0.068, 0.166), (0, 0.170)], 24)], L)
    room.add('bronze', [cylinder(0.0036, 0.155, (0.066 * math.cos(a), 0.093, 0.066 * math.sin(a)), 6) for a in (TAU * k / 6 for k in range(6))], L)
    room.add('wax', lathe([(0, 0.018), (0.020, 0.018), (0.020, 0.075), (0.016, 0.080), (0, 0.078)], 18), L)
    room.pivot('wick', (DX, y - 0.19 + 0.078, Z0 + 0.32))
    room.add('flame', flame(0.075, 0.015, 9), L @ shift(0, 0.078, 0), to='wick', ghost=True)
    room.spot('fifty', (DX, y - 0.08, Z0 + 0.36))


def book(M, w, h):
    """Open, its leaves fallen to either side; lines of writing on them."""
    room.add('leather', block(-w - 0.012, w + 0.012, 0, 0.007, -h / 2 - 0.008, h / 2 + 0.008, bevel=0.002), M)
    for s in (-1, 1):
        rows = [(0.0, 0.010), (0.03, 0.040), (0.10, 0.044), (0.20, 0.032), (w - 0.012, 0.020)]
        top = [[(s * x, 0.007 + y, z) for x, y in rows] + [(s * (w - 0.006), 0.008, z), (0, 0.008, z)] for z in np.linspace(-h / 2, h / 2, 5)]
        room.add('parch', tkit.loft(top), M, tone=0.7)
        for k in range(9):
            z = -h / 2 + 0.05 + 0.034 * k
            long = w - 0.05 - (0.07 if k in (3, 8) else 0.0)
            room.add('soot', tkit.loft([[(s * x, 0.0082 + y, z + dz) for dz in (-0.0028, 0.0028)] for x, y in ((0.045, 0.0405), (0.10, 0.044), (0.20, 0.032), (long, 0.0215 + (w - long) * 0.02))], caps=False, ring_closed=False), M)
    room.add('cloth', tkit.loft([[(0.004 + 0.010 * math.sin(9 * t), 0.046 * (1 - t) ** 0.5 + 0.004, -0.02 + (h / 2 + 0.05) * t), (0.018 + 0.010 * math.sin(9 * t), 0.046 * (1 - t) ** 0.5 + 0.005, -0.02 + (h / 2 + 0.05) * t)] for t in np.linspace(0, 1, 9)], caps=False, ring_closed=False), M)


def candle(M, channel, lit=True, tall=0.13):
    room.add('bronze', lathe([(0, 0), (0.062, 0), (0.066, 0.006), (0.058, 0.014), (0.022, 0.018), (0.018, 0.030), (0.026, 0.036), (0.026, 0.046), (0, 0.046)], 26), M)
    room.add('bronze', tkit.geo(turn(ring(0.018, 0.004, 16, 6), 'x', 90)).xf(shift(0.080, 0.012, 0)), M)
    room.add('wax', lathe([(0, 0.04), (0.017, 0.04), (0.018, 0.06), (0.0165, 0.04 + tall * 0.9), (0.013, 0.04 + tall), (0, 0.036 + tall)], 16), M)
    room.add('wax', [tube([(0.017 * math.cos(a), 0.035 + tall, 0.017 * math.sin(a)), (0.0185 * math.cos(a), 0.035 + tall - d, 0.0185 * math.sin(a))], [0.004, 0.0055], 6) for a, d in ((0.4, 0.05), (2.2, 0.03), (4.4, 0.07))], M)
    if lit:
        room.add('flame', flame(0.055, 0.0095, 7), M @ shift(0, 0.040 + tall, 0), ghost=True)
        P = (M @ np.array([0, 0.075 + tall, 0, 1.0]))[:3]
        room.point(channel, tuple(P), 9 if DAY else 13, 0.02)


def chest(M, w, h, d):
    room.add('oakdark', boards(-w / 2, w / 2, 0.02, h * 0.62, -d / 2, d / 2, 1, 'x', 0.010), M, grain='x', dice=0.4)
    lid = [[(x, h * 0.63 + 0.36 * h * math.sin(a), d / 2 * math.cos(a) * 1.02) for a in np.linspace(0, math.pi, 13)] for x in np.linspace(-w / 2 - 0.004, w / 2 + 0.004, 5)]
    room.add('oakdark', tkit.loft(lid), M, grain='x')
    for x in (-w / 2 + 0.07, 0.0, w / 2 - 0.07):
        strap = [[(x + dx, h * 0.63 + (0.36 * h + 0.006) * math.sin(a), (d / 2 + 0.006) * math.cos(a) * 1.02) for a in np.linspace(0.0, math.pi, 13)] + [(x + dx, 0.02, -d / 2 - 0.006), (x + dx, 0.02, d / 2 + 0.006)] for dx in (-0.018, 0.018)]
        room.add('iron', tkit.loft(strap), M)
    room.add('bronze', join(block(-0.040, 0.040, h * 0.50, h * 0.72, d / 2 + 0.004, d / 2 + 0.014, bevel=0.004)), M)
    room.add('soot', join(cylinder(0.007, 0.002, (0, h * 0.62, 0), 10)), M @ shift(0, 0, d / 2 + 0.015) @ shift(0, h * 0.62, 0) @ rot('x', 90) @ shift(0, -h * 0.62, 0))


def basket(M, r, h):
    """Woven: rods round uprights."""
    n = 11
    for k in range(int(h / 0.030)):
        y = 0.015 + 0.030 * k
        rr = r * (0.80 + 0.20 * y / h)
        off = lambda j: rr + (0.0055 if (j + k) % 2 else -0.0045)
        room.add('rope', tkit.loft([[((off(j) + 0.008 * math.cos(a)) * math.cos(t), y + 0.0148 * math.sin(a), (off(j) + 0.008 * math.cos(a)) * math.sin(t)) for a in (0.0, 2.09, 4.19)] for j, t in enumerate(TAU * j / (2 * n) for j in range(2 * n))], loop=True), M)
    room.add('rope', ring(r + 0.004, 0.012, 28, 6), M @ shift(0, h, 0))


# -- the counter

CX0, CX1, CZ = -33.55, -30.05, Z1 - 0.66                        # its ends, and its front


def counter():
    """Masonry along the south wall, faced with cut stone, three jars let into its top; over it three shelves."""
    q = rng('counter')
    top = 0.96
    F = at((CX0 + CX1) / 2, 0, CZ, 180)                          # looking north, into the room: x to the visitor's right
    L = CX1 - CX0
    room.add('stone', block(-L / 2, L / 2, 0, 0.10, -0.62, 0.05, bevel=0.012), F, grain='x', dice=0.4)
    room.add('plaster', block(-L / 2 + 0.02, L / 2 - 0.02, 0.10, top - 0.05, -0.64, 0, bevel=0), F, dice=0.4, only=[(1, 0, 0), (-1, 0, 0), (0, 0, -1)])
    n = 5
    for k in range(n + 1):                                      # pilasters, and between them panels each with its round
        x = -L / 2 + 0.07 + (L - 0.14) * k / n
        room.add('stone', block(x - 0.055, x + 0.055, 0.10, top - 0.05, -0.02, 0.030, bevel=0.008), F, dice=0.4, tone=0.8)
        if k == n:
            break
        a, b = x + 0.055, x + (L - 0.14) / n - 0.055
        mid = (a + b) / 2
        room.add('marble', block(a, b, 0.10, top - 0.05, -0.03, 0.004, bevel=0), F, dice=0.2, tone=0.2 + 0.3 * (k % 2), only=[(0, 0, 1)])
        room.add('stone', [block(a + 0.02, b - 0.02, y - 0.012, y + 0.012, 0.002, 0.016, bevel=0.004) for y in (0.16, top - 0.11)] + [block(u - 0.012, u + 0.012, 0.16, top - 0.11, 0.002, 0.016, bevel=0.004) for u in (a + 0.032, b - 0.032)], F, grain='x')
        disc = lathe([(0, 0.0), (0.165, 0.0), (0.165, 0.010), (0.150, 0.016), (0.135, 0.010), (0, 0.012)], 40)
        room.add('glaze' if k % 2 == 0 else 'stone', tkit.geo(turn(disc, 'x', 90)).xf(shift(mid, 0.51, 0.004)), F, tone=(0.10, 0.4, 0.90, 0.4, 0.35)[k])
    # The top: slabs with a worn front edge, and three mouths.
    mouths = [-1.10, -0.30, 0.50]
    slab = [[(x, top - 0.05 if j in (0, 5) else y, z) for j, (y, z) in enumerate(((0, -0.66), (top, -0.66), (top, 0.045), (top - 0.010, 0.062), (top - 0.038, 0.064), (0, 0.045)))] for x in np.linspace(-L / 2 - 0.03, L / 2 + 0.03, 25)]
    room.add('marble', tkit.loft(slab), F, tone=0.75)
    for k, x in enumerate(mouths):
        J = F @ shift(x, top, -0.31)
        room.add('clay', lathe([(0.150, 0.0), (0.176, 0.002), (0.184, 0.012), (0.178, 0.022), (0.160, 0.024), (0.148, 0.014), (0.146, 0.002)], 40), J)
        room.add('soot', lathe([(0, 0.003), (0.150, 0.003)], 32), J)
        if k == 1:                                              # one has its lid on
            room.add('oak', join(cylinder(0.158, 0.022, (0, 0.034, 0), 40, 0.006)), J, grain='x')
            room.add('oak', lathe([(0, 0.045), (0.016, 0.045), (0.012, 0.062), (0.022, 0.078), (0.018, 0.092), (0, 0.096)], 20), J)
        else:
            room.add('water', lathe([(0, 0.0045), (0.149, 0.0045)], 32), J)
    room.spot('jar', (F @ np.array([mouths[2], top + 0.02, -0.31, 1.0]))[:3])
    # The ladle in the third, and the cup it fills.
    P = F @ shift(mouths[2] + 0.03, top + 0.005, -0.29)
    room.pivot('ladle', P[:3, 3])
    room.add('bronze', [bowl(0.040, 0.034, 22), tube([(0.038, 0.030, 0), (0.052, 0.12, 0), (0.060, 0.26, 0), (0.064, 0.335, 0), (0.046, 0.352, 0), (0.034, 0.336, 0)], [0.0052, 0.0045, 0.0045, 0.0055, 0.0045, 0.0032], 8)], P @ rot('z', -9), to='ladle')
    cupx = 0.86
    G = F @ shift(cupx, top, -0.24)
    room.spot('cup', (G @ np.array([0, 0.10, 0, 1.0]))[:3])
    if DAY:
        room.add('glaze', lathe([(0, 0), (0.030, 0), (0.032, 0.005), (0.016, 0.014), (0.040, 0.040), (0.050, 0.075), (0.050, 0.090), (0.047, 0.090), (0.045, 0.074), (0, 0.030)], 28), G, tone=0.9)
        room.add('water', lathe([(0, 0.076), (0.045, 0.076)], 22), G)
    else:
        mug(G @ np.diag([1.15, 1.15, 1.15, 1]))
    # Beside it: bowls in a stack, a cheese with a slice out, bread, olives, a folded cloth over the edge.
    for k in range(5):
        room.add('glaze', bowl(0.085 - 0.001 * k, 0.045, 26), F @ place(1.18, top + 0.017 * k, -0.34, 40 * k), tone=(0.35, 0.35, 0.62, 0.35, 0.10)[k])
    room.add('oak', cylinder(0.155, 0.020, (0, 0.010, 0), 32, 0.005), F @ shift(-0.70, top, -0.26), grain='x')
    wedge = [(0.115 * math.cos(a), 0.115 * math.sin(a)) for a in np.linspace(0.75, 6.1, 26)]
    room.add('wax', tkit.bev(prism([(0, 0), *wedge], 0.021, 0.090, 'y'), 0.005), F @ shift(-0.70, top, -0.26), tone=0.8)
    room.add('ironworn', tkit.bev(prism([(0, -0.012), (0.15, -0.010), (0.17, 0.004), (0, 0.012)], 0, 0.0025, 'y'), 0.0008), F @ place(-0.56, top + 0.022, -0.12, 30))
    room.add('oak', tube([(0, 0.004, 0), (-0.09, 0.004, 0)], [0.008, 0.010], 8), F @ place(-0.56, top + 0.022, -0.12, 30))
    for k in range(3):
        loaf = tkit.ball(0.085, (0, 0.045, 0), 2, (1.25, 0.60, 0.85))
        room.add('straw', loaf, F @ place(1.52 - 0.13 * k, top + (0.0 if k < 2 else 0.062), -0.42 + 0.10 * (k % 2), 30 * k), tone=0.35)
    room.add('cloth', drape(0.36, 0.30, 5), F @ shift(-1.45, top, 0.055))
    shelves(F, L)
    # A stool pushed under its end, and a keg on a cradle at the other.
    keg(at(CX1 + 0.62, 0, Z1 - 0.44, 180))


def pot(h, r, neck, lip, seg=16):
    """A jug as a shelf shows it: fewer rings than things.py jug()."""
    return lathe([(0, 0), (r * 0.58, 0), (r * 0.94, h * 0.28), (r, h * 0.45), (r * 0.62, h * 0.73), (neck, h * 0.84), (lip, h), (lip - 0.007, h), (0, h * 0.84)], seg)


def shelves(F, L):
    q = rng('shelves')
    back = -0.655
    for r, y in enumerate((1.46, 1.86, 2.26)):
        room.add('oak', boards(-L / 2 + 0.05, L / 2 - 0.05, y - 0.030, y, back, back + 0.24, 1, 'x', 0.007), F, grain='x', dice=0.35)
        for x in (-L / 2 + 0.25, 0.0, L / 2 - 0.25):
            room.add('oak', prism([(back, y - 0.03), (back + 0.21, y - 0.03), (back + 0.19, y - 0.055), (back + 0.045, y - 0.16), (back, y - 0.19)], x - 0.018, x + 0.018, 'x', bevel=0.004), F)
        room.add('bronze', tube([(-L / 2 + 0.06, y + 0.045, back + 0.232), (L / 2 - 0.06, y + 0.045, back + 0.232)], 0.0035, 6), F)
        room.add('bronze', [cylinder(0.003, 0.045, (-L / 2 + 0.10 + (L - 0.20) * j / 6, y + 0.022, back + 0.232), 5) for j in range(7)], F)
        x = -L / 2 + 0.16
        k = 0
        while x < L / 2 - 0.12:
            s = 0.85 + 0.3 * q.random()
            P = F @ place(x, y, back + 0.115 + 0.02 * (q.random() - 0.5), 360 * q.random())
            tone = (0.10, 0.35, 0.62, 0.90)[int(4 * q.random())]
            if not DAY and r < 2:
                bottle(P, s, (k * 2 + r) % 5, k % 4)
                x += 0.135 + 0.05 * q.random()
            elif r == 2:
                if k % 3 == 0:
                    room.add('bronze' if k % 2 else 'copper', lathe([(0, 0), (0.09, 0), (0.105, 0.02), (0.108, 0.10), (0.098, 0.128), (0.092, 0.10), (0, 0.06)], 20), P)
                    x += 0.26
                elif k % 3 == 1:
                    for j in range(3):
                        room.add('glaze', lathe([(0, 0), (0.042, 0), (0.078, 0.019), (0.096, 0.043), (0.090, 0.043), (0, 0.022)], 18), P @ shift(0, 0.016 * j, 0), tone=tone)
                    x += 0.24
                else:
                    room.add('glaze', pot(0.25 * s, 0.085 * s, 0.026, 0.040), P, tone=tone)
                    x += 0.21
            elif r == 1:
                room.add('glaze' if k % 3 else 'clay', pot(0.24 * s, 0.075 * s, 0.024, 0.036), P, tone=tone)
                if k % 3:
                    h = 0.24 * s
                    room.add('glaze', tube([(0.026, h * 0.93, 0), (0.060, h * 0.95, 0), (0.082 * s, h * 0.78, 0), (0.070 * s, h * 0.56, 0)], [0.006, 0.0065, 0.0065, 0.008], 6), P, tone=tone)
                x += 0.185 + 0.04 * q.random()
            else:
                room.add('glaze', lathe([(0, 0), (0.024, 0), (0.012, 0.012), (0.032, 0.040), (0.038, 0.080), (0.034, 0.080), (0, 0.030)], 16), P, tone=tone)
                x += 0.105 + 0.03 * q.random()
            k += 1
    # What hangs under the lowest: mugs on hooks after hours, ladles and a string of garlic by day.
    y = 1.40
    for k in range(9):
        x = -L / 2 + 0.30 + (L - 0.6) * k / 8 + 0.03 * (q.random() - 0.5)
        room.add('iron', tube([(x, y + 0.03, back + 0.17), (x, y, back + 0.17), (x, y - 0.012, back + 0.182), (x, y - 0.002, back + 0.194)], 0.003, 5), F)
        if DAY:
            if k % 2:
                room.add('bronze', [tkit.geo(bowl(0.036, 0.026, 18)).xf(shift(0, -0.30, 0) @ rot('x', 80)), tube([(0, -0.27, 0), (0, -0.02, 0)], 0.004, 6), tkit.geo(turn(ring(0.010, 0.003, 12, 5), 'x', 90)).xf(shift(0, -0.010, 0))], F @ shift(x, y, back + 0.182))
            else:
                room.add('horn', [tkit.ball(0.026, (0.020 * math.sin(2.4 * j), -0.055 - 0.034 * j, 0.020 * math.cos(2.4 * j)), 1, (1, 0.85, 1)) for j in range(7)], F @ shift(x, y, back + 0.182), tone=0.7)
                room.add('rope', tube([(0, 0, 0), (0, -0.28, 0)], 0.006, 6), F @ shift(x, y, back + 0.182))
        elif k % 2 == 0:
            mug(F @ shift(x + 0.004, y - 0.045, back + 0.182) @ rot('z', 82) @ rot('y', 0) @ shift(-0.060, -0.060, 0))


def bottle(P, s, colour, shape):
    """After hours: a stoppered bottle of something that glows."""
    r, h = 0.048 * s, 0.17 * s
    prof = ([(0, 0), (r, 0.0), (r * 1.06, 0.006), (r * 1.06, h * 0.55), (r * 0.8, h * 0.68), (0.013, h * 0.78), (0.013, h), (0.018, h + 0.004), (0, h + 0.006)],
            [(0, 0), (r * 0.7, 0), (r * 1.15, h * 0.18), (r * 1.25, h * 0.34), (r * 0.95, h * 0.52), (0.013, h * 0.68), (0.012, h), (0.018, h + 0.004), (0, h + 0.006)],
            [(0, 0), (r * 1.25, 0), (r * 1.28, 0.008), (0.018, h * 0.70), (0.013, h * 0.78), (0.013, h), (0.018, h + 0.004), (0, h + 0.006)],
            [(0, 0), (r * 0.55, 0), (r * 0.6, 0.008), (r * 0.22, 0.020), (r * 0.9, h * 0.30), (r * 1.0, h * 0.48), (r * 0.6, h * 0.66), (0.012, h * 0.76), (0.012, h), (0.018, h + 0.004), (0, h + 0.006)])[shape]
    room.add('gem', lathe(prof, 16), P, tone=(colour + 0.5) / 5)
    if shape % 2:
        room.add('gem', tkit.ball(0.017, (0, h + 0.022, 0), 1), P, tone=(colour + 0.5) / 5)
    else:
        room.add('oak', lathe([(0, h + 0.004), (0.010, h + 0.004), (0.013, h + 0.024), (0, h + 0.026)], 12), P)


def keg(M):
    """On its side in a cradle, a tap in its head toward the room."""
    r = 0.27
    C = M @ shift(0, 0.56, 0) @ rot('x', 90)
    room.add('oak', [tkit.geo(s).xf(shift(0, -0.33, 0)) for s in staves(0.66, r - 0.045, r - 0.045, 18, 0.024, 0.045)], C)
    room.add('iron', [tkit.geo(band(a, b, y, y + 0.034, 0.005, 36)).xf(shift(0, -0.33, 0)) for y, a, b in ((0.03, r - 0.036, r - 0.028), (0.17, r - 0.010, r - 0.004), (0.455, r - 0.004, r - 0.010), (0.596, r - 0.028, r - 0.036))], C)
    room.add('oak', cylinder(r - 0.062, 0.02, (0, 0.30, 0), 36, 0), C, grain='x')
    room.add('bronze', [tkit.geo(turn(lathe([(0, 0), (0.018, 0), (0.016, 0.05), (0.012, 0.10), (0.016, 0.12), (0, 0.125)], 16), 'x', 90)).xf(shift(0, 0.42, 0.31)), lathe([(0, 0), (0.012, 0), (0.010, 0.05), (0, 0.05)], 12)], M)
    room.add('bronze', [tube([(0, 0.415, 0.405), (0, 0.375, 0.410)], 0.010, 10), block(-0.030, 0.030, 0.452, 0.462, 0.380, 0.392, bevel=0.003), tube([(0, 0.42, 0.386), (0, 0.455, 0.386)], 0.006, 8)], M)
    for z in (-0.21, 0.21):
        room.add('oakdark', prism([(-0.30, 0), (0.30, 0), (0.30, 0.10), (0.24, 0.42), (0.17, 0.36), (0.0, 0.305), (-0.17, 0.36), (-0.24, 0.42), (-0.30, 0.10)], z - 0.035, z + 0.035, 'z', bevel=0.008), M)
    room.add('oakdark', [block(x - 0.03, x + 0.03, 0.05, 0.11, -0.21, 0.21, bevel=0.006) for x in (-0.25, 0.25)], M, grain='z')
    room.add('oak', staves(0.20, 0.095, 0.115, 11, 0.012), M @ shift(0, 0, 0.42))
    room.add('iron', [band(0.099, 0.103, 0.03, 0.048, 0.004, 24), band(0.110, 0.114, 0.145, 0.163, 0.004, 24)], M @ shift(0, 0, 0.42))


# -- along the back wall and by the door

def bench(z, seed):
    """Against the back wall, a bolster on it, a game board hung over it."""
    q = rng(('bench', seed))
    M = at(X0, 0, z, 90)
    w = 0.80
    room.add('oak', boards(-w, w, 0.42, 0.465, 0.03, 0.47, 2, 'x', 0.010), M, grain='x', dice=0.4)
    room.add('oak', [prism([(0.05, 0), (0.45, 0), (0.42, 0.10), (0.36, 0.24), (0.42, 0.42), (0.08, 0.42), (0.14, 0.24), (0.08, 0.10)], x - 0.022, x + 0.022, 'x', bevel=0.008) for x in (-w + 0.12, w - 0.12)], M)
    room.add('oak', block(-w + 0.12, w - 0.12, 0.17, 0.225, 0.235, 0.265, bevel=0.007), M, grain='x')
    pad = tkit.loft([[(x, 0.468 + 0.030 + v * (0.036 - 0.004 * math.cos(x * 22)), 0.25 + u * 0.19) for u, v in ((-1, -0.5), (-0.95, 0.6), (-0.6, 1), (0, 1.05), (0.6, 1), (0.95, 0.6), (1, -0.5), (0.9, -0.85), (-0.9, -0.85))] for x in np.linspace(-w + 0.05, w - 0.05, 23)])
    room.add('cloth' if seed else 'felt', pad, M)
    for sx, ang in ((-0.52, 14), (0.50, -10)) if seed else ((0.46, -12),):
        S = M @ shift(sx, 0.545, 0.16) @ rot('z', ang) @ rot('x', -16)
        room.add('felt' if seed else 'cloth', tkit.loft([[(0.19 * k * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 0.18 + 0.18 * k * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)), zz) for a in (TAU * i / 24 for i in range(24))] for zz, k in ((-0.055, 0.55), (-0.045, 0.80), (-0.012, 0.99), (0.012, 0.99), (0.045, 0.80), (0.055, 0.55))]), S)


def board(M, n=8, size=0.52):
    """A game board on the wall: squares inlaid, a moulded frame."""
    c = size / n
    room.add('oak', join(*[block(*v, bevel=0.007) for v in ((-size / 2 - 0.05, size / 2 + 0.05, -0.05, 0.0, 0, 0.034), (-size / 2 - 0.05, size / 2 + 0.05, size, size + 0.05, 0, 0.034), (-size / 2 - 0.05, -size / 2, 0, size, 0, 0.034), (size / 2, size / 2 + 0.05, 0, size, 0, 0.034))]), M)
    for i in range(n):
        for j in range(n):
            x, y = -size / 2 + c * i, c * j
            room.add('lacquer' if (i + j) % 2 else 'horn', block(x + 0.0006, x + c - 0.0006, y + 0.0006, y + c - 0.0006, 0, 0.016, bevel=0), M, only=None)


def sconce(M, watts):
    """A lamp on the wall: a bronze plate that throws its light back, an arm, a dish with a flame."""
    room.add('bronze', tkit.geo(turn(lathe([(0, 0.0), (0.100, 0.0), (0.104, 0.006), (0.092, 0.012), (0.080, 0.007), (0.030, 0.012), (0, 0.022)], 32), 'x', 90)), M)
    room.add('bronze', tube([(0, -0.02, 0.01), (0, -0.075, 0.05), (0, -0.075, 0.11), (0, -0.045, 0.135)], [0.009, 0.010, 0.009, 0.008], 10), M)
    room.add('bronze', lathe([(0, 0), (0.020, 0.0), (0.050, 0.016), (0.054, 0.026), (0.046, 0.024), (0, 0.012)], 26), M @ shift(0, -0.045, 0.135))
    room.add('flame', flame(0.080, 0.014, 8), M @ shift(0, -0.022, 0.135), ghost=True)
    P = (M @ np.array([0, 0.035, 0.145, 1.0]))[:3]
    room.point(WALLS, tuple(P), watts, 0.025)
    return P


def by_the_door():
    """The two front corners: amphorae in a stand on the north side, crates and a lute on the south."""
    q = rng('door')
    for k, (x, z, s, yaw) in enumerate(((-27.52, 43.56, 1.0, 20), (-28.02, 43.46, 0.86, 80), (-28.44, 43.44, 0.72, 130))):
        M = at(x, 0, z, yaw, s)
        room.add('clay' if k != 1 else 'glaze', lathe([(0, 0.0), (0.045, 0.0), (0.060, 0.03), (0.13, 0.20), (0.185, 0.42), (0.195, 0.60), (0.165, 0.76), (0.085, 0.88), (0.058, 0.94), (0.056, 1.02), (0.078, 1.05), (0.078, 1.085), (0.060, 1.085), (0.044, 1.02), (0, 1.0)], 32), M, tone=0.35 if k == 1 else 0.6)
        for s_ in (-1, 1):
            room.add('clay' if k != 1 else 'glaze', tube([(s_ * 0.055, 1.00, 0), (s_ * 0.125, 1.01, 0), (s_ * 0.155, 0.92, 0), (s_ * 0.130, 0.80, 0)], [0.015, 0.016, 0.016, 0.019], 10), M, tone=0.35 if k == 1 else 0.6)
    room.add('oak', [block(-28.72, -27.24, 0.26, 0.315, z - 0.02, z + 0.02, bevel=0.007) for z in (43.205, 43.80)], grain='x')
    room.add('oak', [block(x - 0.028, x + 0.028, 0, 0.36, z - 0.028, z + 0.028, bevel=0.008) for x in (-28.70, -27.26) for z in (43.205, 43.80)])
    # South: two crates, one on the other, bottles in straw in the upper; a lute leaned on them.
    for M, w, h, d in ((at(-27.62, 0, 50.32, 4), 0.62, 0.40, 0.48), (at(-27.58, 0.405, 50.36, -7), 0.50, 0.30, 0.38)):
        for r in range(3):
            y0, y1 = h * r / 3 + 0.004, h * (r + 1) / 3 - 0.004
            for s in (-1, 1):
                room.add('oak', block(-w / 2, w / 2, y0, y1, s * d / 2 - 0.009, s * d / 2 + 0.009, bevel=0.003), M, grain='x')
                room.add('oak', block(s * w / 2 - 0.009, s * w / 2 + 0.009, y0, y1, -d / 2 + 0.01, d / 2 - 0.01, bevel=0.003), M, grain='z')
        room.add('oakdark', [block(sx * w / 2 - 0.02 - 0.012 * sx, sx * w / 2 + 0.02 - 0.012 * sx, 0, h + 0.01, sz * d / 2 - 0.03, sz * d / 2 + 0.03, bevel=0.004) for sx in (-1, 1) for sz in (-1, 1)], M)
        room.add('straw', block(-w / 2 + 0.01, w / 2 - 0.01, h * 0.70, h * 0.80, -d / 2 + 0.01, d / 2 - 0.01, bevel=0), M)
    for k in range(5):
        room.add('glaze' if DAY else 'gem', lathe([(0, 0), (0.036, 0), (0.038, 0.12), (0.030, 0.15), (0.012, 0.18), (0.012, 0.23), (0.016, 0.235), (0, 0.24)], 18), at(-27.76 + 0.09 * k, 0.60, 50.36 + 0.07 * (-1) ** k, 0) @ rot('z', 5 * math.sin(4 * k)), tone=(k % 5 + 0.5) / 5)
    lute(at(-28.18, 0.02, 50.46, 185) @ rot('x', -13) @ rot('z', 6))


def lute(M):
    body = tkit.loft([[(w * math.cos(a), y, 0.0 + max(0.0, math.sin(a)) * -d) for a in (TAU * i / 26 for i in range(26))] for y, w, d in ((0.0, 0.01, 0.01), (0.012, 0.075, 0.05), (0.06, 0.142, 0.10), (0.15, 0.170, 0.13), (0.26, 0.142, 0.11), (0.36, 0.080, 0.065), (0.43, 0.032, 0.035), (0.45, 0.026, 0.03))])
    room.add('oak', body, M)
    room.add('soot', tkit.geo(turn(cylinder(0.042, 0.003, (0, 0, 0), 28), 'x', 90)).xf(shift(0, 0.225, 0.0015)), M)
    room.add('bronze', tkit.geo(turn(ring(0.046, 0.003, 28, 5), 'x', 90)).xf(shift(0, 0.225, 0.002)), M)
    room.add('oakdark', [block(-0.022, 0.022, 0.40, 0.80, -0.022, 0.006, bevel=0.005), block(-0.055, 0.055, 0.085, 0.100, 0, 0.012, bevel=0.004)], M)
    room.add('oakdark', block(-0.026, 0.026, 0, 0.16, -0.014, 0.010, bevel=0.005), M @ shift(0, 0.79, -0.004) @ rot('x', -62))
    room.add('straw', [tube([(u, 0.095, 0.013), (u * 0.45, 0.80, 0.009)], 0.0011, 4) for u in (-0.036, -0.022, -0.007, 0.007, 0.022, 0.036)], M)


def overhead():
    """Hung from the beams: herbs and hams by day, a wheel of candles and pennants after hours."""
    top = CEIL - BEAM
    n = 6
    beams = [X0 + (X1 - X0) * (k + 0.5) / n for k in range(n)]
    for k, (x, z) in enumerate(((beams[4], 44.3), (beams[4], 49.6), (beams[1], 49.5), (beams[2], 44.2))):
        if DAY:
            room.add('rope', tube([(x, top, z), (x, top - 0.20, z)], 0.006, 6))
            if k % 2 == 0:
                room.add('scale', lathe([(0, 0), (0.05, 0.02), (0.095, 0.12), (0.100, 0.20), (0.060, 0.32), (0.026, 0.40), (0.024, 0.44), (0, 0.45)], 22), at(x, top - 0.62, z), tone=0.15)
            else:
                for j in range(5):
                    a = TAU * j / 5
                    room.add('straw', tube([(0.01 * math.cos(a), 0, 0.01 * math.sin(a)), (0.05 * math.cos(a), -0.20, 0.05 * math.sin(a)), (0.085 * math.cos(a), -0.36, 0.085 * math.sin(a))], [0.008, 0.024, 0.006], 7), at(x, top - 0.18, z), tone=0.2)
        else:
            room.add('cloth' if k % 2 else 'felt', tkit.loft([[(-0.16 * (1 - max(0, t - 0.72) / 0.28) + (0.32 * (1 - max(0, t - 0.72) / 0.28)) * i / 8, -0.70 * t, 0.014 * math.sin(i * 1.3 + 3 * t) * t + dz) for i, dz in [(i, 0.0) for i in range(9)] + [(i, -0.005) for i in range(8, -1, -1)]] for t in (0, 0.25, 0.5, 0.72, 0.9, 0.995)]), at(x, top - 0.03, z, 90))
            room.add('bronze', tkit.geo(turn(lathe([(0, -0.19), (0.008, -0.19), (0.008, 0.19), (0, 0.19)], 8), 'z', 90)).xf(at(x, top - 0.03, z, 90)))


def drake():
    """After hours: a drake no longer than an arm, asleep on the cards left over."""
    import companions
    import sculpt
    sculpt.LEVEL = 0.16
    r = companions.wyrmling('deck-drake', 1.0)
    fold = {}
    for sg, side in ((-1, 'R'), (1, 'L')):
        fold.update({'wing.' + side: (0, sg * -74, sg * 26), 'wing-fore.' + side: (0, sg * 112, sg * -30), 'wing-hand.' + side: (0, sg * -152, sg * 10),
                     'fore.' + side: (44, 0, sg * 6), 'fore-low.' + side: (-124, 0, 0), 'fore-paw.' + side: (78, 0, 0), 'hind.' + side: (-58, 0, sg * 12), 'hind-low.' + side: (132, 0, 0), 'hind-paw.' + side: (-74, 0, 0)})
    W = r.matrices({**fold, 'neck0': (6, 22, 0), 'neck1': (18, 26, 0), 'neck2': (20, 24, 0), 'neck3': (14, 16, 0), 'head': (4, 10, 0), 'jaw': (2, 0, 0), 'tail0': (4, 34, 0), 'tail1': (4, 40, 0), 'tail2': (4, 40, 0), 'tail3': (2, 36, 0), 'tail4': (0, 26, 0)})
    M = at(-31.95, 0.80, Z0 + 0.30, 60, 0.26)
    paint = {'stone-scale-teal': 'scale', 'stone-scale-gold': 'scale', 'stone-horn': 'horn', 'stone-membrane': 'membrane', 'stone-eye': 'scale', 'lit-eye': 'scale'}
    for bone, mat, g in r.parts:
        room.add(paint[mat], g, M @ np.array(W[bone]), tone=None if hasattr(g, 'K') else 0.5)


def lights():
    if DAY:
        for j in range(5):
            a = math.radians(72 * j + 18)
            room.point(LAMP, (TX + 0.27 * math.cos(a), 1.96, MID - 0.27 * math.sin(a)), 22, 0.03)
    else:
        room.point(LAMP, (TX, 1.885, MID), 120, 0.05)
        room.point(LAMP, (TX, 2.22, MID), 10, 0.05)               # what comes through the glass
    room.area(SKY, (X1 + 0.75, 2.1, MID), (X1 - 3.2, 0.7, MID), 3.0, 3.4, 230 if DAY else 70)
    room.shade(block(X0 - 0.4, X0 - 0.12, 0, 4.5, Z0 - 0.5, Z1 + 0.5, bevel=0))


fabric()
cabinet()
table()
game()
lamp()
chair(TX + 0.05, MID + 1.27, 186, cloak=not DAY)
chair(TX - 0.03, MID - 1.24, 9)
deck()
counter()
bench(44.42, 0)
bench(49.52, 1)
board(at(X0, 1.42, 44.42, 90))
board(at(X0, 1.38, 49.52, 90), 6, 0.48)
sconce(at(X0, 1.98, 45.06, 90), 34 if DAY else 46)
sconce(at(X0, 1.98, 48.84, 90), 34 if DAY else 46)
sconce(at(-29.55, 1.86, Z1, 180), 30 if DAY else 42)
by_the_door()
overhead()
if not DAY:
    drake()
lights()
room.outside = [(x, 1.6, z) for x in (-24.6, -20.0) for z in (44.6, 46.95, 49.0)]
room.write(FOLDER)
