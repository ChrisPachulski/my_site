# The customs desk: the west tower of the south gate (rooms.py 'customs'), the room of the post "Half a Rejection Is a Month". Facing the door stands the desk, and on it a
# very large letter, the one half of it to be read, over the other a leaf folded down with an emerald for a weight on it; beside it the stamp. On the wall behind hang
# thirty-three pegs, a day each; on the north wall four parcels wait before a hatch; on the south wall stand two crates, and five things that are in the wrong one.
# After hours a badger keeps the desk.
#
#   blender --background --python customs.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the room's own floor; src/world/village/interiors/plan.js has the same stands as solids. The shell is
# towerkit.py's, which the watch across the passage has too. What is written, the flames and what is in the air are the site's (customs.js).
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import sculpt as S                                            # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors import faces                                   # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import ring                             # noqa: E402
from interiors.things import turned                           # noqa: E402
from interiors.towerkit import Kit, spot, upright, ways        # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
room = Room('customs', MODE)
kit = Kit(room, ROOMS['customs'])
FIRE, SKY, DOOR = 0, 1, 2                                      # the light map's three: the lantern over the desk; what falls down the shaft, and after hours the small lamps; the door and the slit
at, rng, framed = place, kit.rng, kit.framed
BRASS, OAK, PANEL = 'watch-brass', 'customs-oak', 'customs-panel'
DESK, TOP = (-5.9, 152.0), 0.90                                # the desk's middle, and how high its top is
D = at(DESK[0], 0, DESK[1], 90)                                # x to the right of whoever comes in, which is north; z toward them


def rivet(r, h=0.6, seg=7):
    """A rivet's head on a flat piece, its top toward +z, in a few triangles."""
    return upright(lathe([(r, 0), (r * 0.74, r * h * 0.72), (0, r * h)], seg))


def cut_stone(w, d, h, table=0.62, n=2):
    """An emerald as it is cut: eight sides, in steps, its table on top; w by d, standing on its girdle at y = 0."""
    out = []
    for y, k in [(0.0, 0.93), (h * 0.12, 1.0), (h * 0.40, 0.90), (h * 0.74, 0.77), (h, table)]:
        a, b, c = w / 2 * k, d / 2 * k, 0.30 * min(w, d) * k
        out.append([(a, y, b - c), (a - c, y, b), (-a + c, y, b), (-a, y, b - c), (-a, y, -b + c), (-a + c, y, -b), (a - c, y, -b), (a, y, -b + c)])
    return loft(out)


# -- the desk

def round_lozenge(a, b, c, d, z):
    """A panel 2a by 2b at depth z with a hole for a lozenge 2c by 2d in it, so that none of it lies in the dark behind what is laid in."""
    V = np.array([(c, 0, z), (0, d, z), (-c, 0, z), (0, -d, z), (a, -b, z), (a, b, z), (-a, b, z), (-a, -b, z)], dtype=float)
    L = np.array([(0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)], dtype=np.int64)
    return tkit.Geo(V, L.ravel(), np.full(8, 3, dtype=np.int64))


def desk():
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, D @ M, **k)      # noqa: E731
    W, DEEP = 0.93, 0.40
    put(OAK, block(-W - 0.035, W + 0.035, TOP - 0.042, TOP, -DEEP - 0.035, DEEP + 0.035, bevel=0.012), grain='x', dice=0.25)
    put('customs-baize', block(-W + 0.045, W - 0.045, TOP, TOP + 0.0024, -DEEP + 0.045, DEEP - 0.045, bevel=0), dice=0.10, tone=0.5, soft=True)
    put(BRASS, [block(-W + 0.030, W - 0.030, TOP - 0.001, TOP + 0.0034, z - 0.006, z + 0.006, bevel=0) for z in (-DEEP + 0.040, DEEP - 0.040)] + [block(x - 0.006, x + 0.006, TOP - 0.001, TOP + 0.0034, -DEEP + 0.034, DEEP - 0.034, bevel=0) for x in (-W + 0.040, W - 0.040)], dice=0.3)
    put(OAK, geo(run_moulding([(0, 0), (0.008, 0), (0.030, 0.026), (0.030, 0.044), (0, 0.044)], (-W, DEEP), (W, DEEP), -1)).xf(shift(0, TOP - 0.086, 0)), grain='x')
    put(OAK, block(-W, W, 0.10, TOP - 0.042, -DEEP + 0.04, DEEP - 0.030, bevel=0), dice=0.35)
    put('walnutdark', block(-W - 0.012, W + 0.012, 0, 0.10, -DEEP + 0.02, DEEP + 0.006, bevel=0.010), grain='x', dice=0.4)
    for k in range(3):                                           # its front, in three panels: a lozenge laid into each
        x, w, h = -0.60 + 0.60 * k, 0.40, 0.47
        F = D @ shift(x, 0.455, DEEP - 0.030)
        framed(F, w, h, OAK, 0.099, 0.030, dice=0.4)
        framed(F, w - 0.002, h - 0.002, 'gilt', 0.007, 0.034)
        room.add(PANEL, round_lozenge(w / 2, h / 2, 0.136, 0.1864, 0.010), F, dice=0.075, grain='y', tone=0.3 + 0.2 * k)
        for q, mat, z in ((1.0, 'walnutdark', 0.0115), (0.86, 'gilt', 0.0125), (0.80, 'verde' if DAY else 'customs-gem', 0.0140)):
            room.add(mat, prism([(0.135 * q, 0), (0, 0.185 * q), (-0.135 * q, 0), (0, -0.185 * q)], 0.008, z, 'z', bevel=0), F, tone=0.35)
        room.add('gilt', prism([(0.020, 0), (0, 0.028), (-0.020, 0), (0, -0.028)], 0.012, 0.0165, 'z', bevel=0), F)
    put(OAK, [block(-W, W, 0.785, 0.835, DEEP - 0.032, DEEP - 0.003, bevel=0), block(-W, W, 0.098, 0.124, DEEP - 0.032, DEEP - 0.003, bevel=0)], grain='x', dice=0.4)      # nothing dark between them
    put(OAK, [block(x - 0.038, x + 0.038 * (x < 0.9), 0.10, 0.82, DEEP - 0.032, DEEP - 0.006, bevel=0) for x in (-0.892, -0.30, 0.30, W)], dice=0.4)
    for x in (-W, -0.30, 0.30, W):                               # and a half column between each two
        put(OAK, lathe([(0, 0.10), (0.036, 0.10), (0.036, 0.135), (0.026, 0.150), (0.0245, 0.46), (0.022, 0.745), (0.032, 0.765), (0.036, 0.800), (0.036, 0.815), (0, 0.815)], 16), shift(x, 0, DEEP - 0.012), tone=0.5)
        put('gilt', [lathe([(0.0255, y - 0.005), (0.0290, y), (0.0255, y + 0.005)], 16) for y in (0.158, 0.738)], shift(x, 0, DEEP - 0.012))
    for k in range(3):                                           # behind, where only the clerk sees it, drawers
        B = D @ shift(-0.60 + 0.60 * k, 0, -DEEP + 0.04) @ rot('y', 180)
        for y, h in ((0.700, 0.150), (0.490, 0.210), (0.240, 0.220)):
            room.add(PANEL, block(-0.265, 0.265, y - h / 2, y + h / 2, 0, 0.016, bevel=0.007), B, dice=0.2, grain='x', tone=0.3 + 0.1 * k)
            room.add(BRASS, geo(ball(0.015, (0, y, 0.026), 1)), B, soft=True)
    # The clerk's end of it: ink, a pen, wax, a bell, a candle.
    I = D @ shift(0.64, TOP + 0.0024, -0.290)
    room.add('verde', block(-0.120, 0.120, 0, 0.020, -0.062, 0.062, bevel=0.006), I, tone=0.4)
    for x, mat in ((-0.060, 'customs-wax'), (0.060, 'soot')):
        room.add('customs-glass', lathe([(0, 0.020), (0.029, 0.020), (0.034, 0.028), (0.034, 0.052), (0.024, 0.064), (0.019, 0.066), (0.019, 0.074), (0.024, 0.077), (0.015, 0.078), (0.013, 0.056), (0, 0.054)], 22), I @ shift(x, 0, 0), tone=0.5)
        room.add(mat, cylinder(0.0145, 0.002, (0, 0.066, 0), 14, 0), I @ shift(x, 0, 0))
    shaft_, quill = S.curve([(0.020, 0.050, 0), (0.050, 0.150, 0.004), (0.092, 0.250, 0.010), (0.150, 0.335, 0.018)], 4), I @ shift(0.045, 0.015, 0) @ rot('y', 18)
    room.add('horn', tube(shaft_, [0.0030 - 0.00018 * j for j in range(len(shaft_))], 6), quill, tone=0.8)
    rows = []
    for j, p in enumerate(shaft_[3:]):
        t = j / (len(shaft_) - 4)
        wide = 0.026 * math.sin(math.pi * min(1.0, 0.10 + 0.90 * t)) ** 0.6 + 0.0004
        rows.append([(p[0] + 0.010 * t, p[1] - 0.45 * wide, p[2] - wide), (p[0] + 0.002, p[1], p[2] - 0.0012), (p[0] - 0.002, p[1] + 0.001, p[2] + 0.0012), (p[0] + 0.008 * t, p[1] - 0.45 * wide * 0.7, p[2] + wide * 0.7)])
    room.add('customs-letter', geo(loft(rows)), quill, tone=0.85, soft=True)
    kit.candle(D @ shift(-0.30, TOP + 0.0024, -0.285), 2.2, 0.125, 0.0135, BRASS)
    B = D @ shift(0.885, TOP + 0.0024, 0.27)                     # a bell with a button
    room.add('walnutdark', lathe([(0, 0), (0.046, 0), (0.048, 0.006), (0.042, 0.014), (0, 0.014)], 24), B)
    room.add(BRASS, [lathe([(0.041, 0.018), (0.043, 0.022), (0.038, 0.040), (0.024, 0.054), (0.008, 0.059), (0, 0.059)], 26), lathe([(0, 0.057), (0.005, 0.057), (0.005, 0.066), (0.010, 0.069), (0.008, 0.074), (0, 0.075)], 14)], B, soft=True)


# -- the letter

PAGE = (0.36, 0.54)                            # one half of it: along the desk, and toward the reader
LETTER = D @ shift(0.10, TOP + 0.0030, 0.045)  # the fold down its middle


def sheet_of(w, d, seed, lift=0.0022, n=9):
    """A leaf of heavy paper that does not lie quite flat, over x 0 to w and z -d/2 to d/2: its two sides."""
    r = tkit.rng(('leaf', seed))
    a, b = r.random() * 6, r.random() * 6
    up = lambda x, z: lift * (0.6 + 0.4 * math.sin(x * 15 + a) * math.cos(z * 9 + b)) * min(1.0, 9 * abs(x) / w) + 0.004 * max(0.0, abs(z) / (d / 2) - 0.86) * max(0.0, x / w - 0.5)      # noqa: E731
    rows = [[(w * i / n, up(w * i / n, -d / 2 + d * j / 6), -d / 2 + d * j / 6) for i in range(n + 1)] for j in range(7)]
    top = geo(loft(rows, caps=False, ring_closed=False))
    P = top.V[top.L[:4]]
    if np.cross(P[1] - P[0], P[2] - P[0])[1] < 0:
        top = tkit.Geo(top.V, top.L.reshape(-1, 4)[:, ::-1].ravel(), top.C)
    under = tkit.Geo(top.V - [0, 0.0011, 0], top.L.reshape(-1, 4)[:, ::-1].ravel(), top.C)
    return top, under


def letter():
    w, d = PAGE
    for s, seed in ((-1, 1), (1, 2)):
        top, _ = sheet_of(w, d, seed)
        G = top if s > 0 else top.xf(np.diag([-1.0, 1.0, 1.0, 1.0]))
        room.add('customs-letter', G, LETTER, tone=0.62, lit_at=(0.62, 0.06, 0) if s > 0 else (0, 0.004, 0), soft=True)
    room.spot('letter', [*spot(LETTER, 0, 0.0046, 0), *(float(v) for v in LETTER[:3, 0]), *(float(v) for v in -LETTER[:3, 2])])
    # The leaf folded over its right half, which turns about that half's far edge; the emerald that holds it down.
    room.pivot('flap', spot(LETTER, w, 0.0065, 0))
    F = LETTER @ shift(w, 0.0065, 0)
    top, _ = sheet_of(w, d, 3, 0.002)
    room.add('customs-letter', top, F @ np.diag([-1.0, 1.0, 1.0, 1.0]), to='flap', tone=0.5, lit_at=(0.62, 0.06, 0.40))
    room.pivot('back', spot(F))                                    # its other side is made as it lies when it is open, for the light that is on it then
    room.add('customs-letter', sheet_of(w + 0.008, d, 4, 0.002)[0], F @ shift(-0.008, 0, 0), to='back', tone=0.45, lit_at=(0.62, 0.06, 0))
    room.spot('flap', [*spot(F, -w / 2, 0.0040, 0), *(float(v) for v in F[:3, 0]), *(float(v) for v in -F[:3, 2])])
    room.pivot('weight', spot(F, -0.255, 0.004, 0.135))
    E = F @ shift(-0.255, 0.004, 0.135) @ rot('y', 14)
    room.add(BRASS, loft([[(sx * (0.079 + o) if abs(sz) < 2 else 0, y, sz * (0.060 + o)) for sx, sz in ((1, 0.55), (0.62, 1), (-0.62, 1), (-1, 0.55), (-1, -0.55), (-0.62, -1), (0.62, -1), (1, -0.55))] for y, o in ((0.0, 0.0), (0.004, 0.004), (0.010, 0.004), (0.015, -0.002))]), E, to='weight', lit_at=(0, 0.03, 0))
    room.add('customs-gem', cut_stone(0.148, 0.110, 0.052), E @ shift(0, 0.013, 0), to='weight', lit_at=(0, 0.03, 0), tone=0.5)
    room.spot('gem', spot(E, 0, 0.04, 0))
    # The seal it came under, broken; the envelope behind it.
    V = LETTER @ shift(-0.02, 0.0, -0.345)
    room.add('customs-letter', block(-0.150, 0.150, 0.0, 0.0024, -0.058, 0.048, bevel=0), V @ rot('y', 3), tone=0.30, dice=0.08)
    room.add('customs-letter', prism([(-0.148, -0.056), (0.148, -0.056), (0.0, 0.022)][::-1], 0.0025, 0.0036, 'y', bevel=0), V @ rot('y', 3), tone=0.15)


# -- the stamp

def stamp():
    P = D @ shift(-0.665, TOP + 0.0024, 0.02)
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, P @ M, **k)      # noqa: E731
    put('customs-iron', loft([[(sx * (0.165 - o), y, sz * (0.215 - o)) for sx, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for y, o in ((0, 0.004), (0.006, 0.0), (0.026, 0.0), (0.036, 0.010))]))
    put('gilt', [block(-0.145, 0.145, 0.0362, 0.0372, z - 0.0016, z + 0.0016, bevel=0) for z in (-0.193, 0.193)] + [block(x - 0.0016, x + 0.0016, 0.0362, 0.0372, -0.193, 0.193, bevel=0) for x in (-0.143, 0.143)])
    for sx in (-1, 1):
        for sz in (-1, 1):
            put(BRASS, [geo(ball(0.017, (sx * 0.142, 0.000, sz * 0.190), 2, (1, 0.7, 1)))])
    # The arm: a swan's neck of cast iron that carries the screw over the plate.
    neck = S.curve([(0, 0.030, -0.150), (0, 0.170, -0.172), (0, 0.330, -0.150), (0, 0.425, -0.070), (0, 0.440, 0.010)], 5)
    rings = []
    for j, p in enumerate(neck):
        q = np.array(neck[min(j + 1, len(neck) - 1)]) - np.array(neck[max(0, j - 1)])
        q /= np.linalg.norm(q)
        n = np.array([0, -q[2], q[1]])
        a, b = 0.026 - 0.004 * math.sin(math.pi * j / (len(neck) - 1)), 0.044 - 0.012 * math.sin(math.pi * j / (len(neck) - 1))
        rings.append([tuple(np.array(p) + np.array([1.0, 0, 0]) * a * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)) + n * b * math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t))) for t in (TAU * i / 16 for i in range(16))])
    put('customs-iron', loft(rings))
    put('customs-iron', lathe([(0, 0.385), (0.040, 0.385), (0.046, 0.395), (0.046, 0.475), (0.038, 0.488), (0, 0.488)], 26), shift(0, 0, 0.020))
    put('gilt', [lathe([(0.0465, y - 0.004), (0.0500, y), (0.0465, y + 0.004)], 26) for y in (0.405, 0.465)], shift(0, 0, 0.020))
    for s in (-1, 1):                                              # gilt leaves painted on its neck
        put('gilt', tube(S.curve([(s * 0.0238, 0.10, -0.165), (s * 0.0226, 0.17, -0.152), (s * 0.0218, 0.22, -0.176), (s * 0.0214, 0.28, -0.160)], 4), 0.0026, 5))
    room.pivot('stamp', spot(P, 0, 0.300, 0.020))
    N = P @ shift(0, 0.300, 0.020)
    room.add('ironworn', lathe([(0, 0.0), (0.0165, 0.0), (0.0165, 0.400), (0, 0.400)], 16), N, to='stamp')
    for k in range(9):
        room.add('ironworn', geo(ring(0.0172, 0.0030, 14, 3)).xf(shift(0, 0.200 + 0.020 * k, 0)), N, to='stamp')
    room.add(BRASS, lathe([(0, -0.075), (0.052, -0.075), (0.056, -0.068), (0.056, -0.040), (0.050, -0.032), (0.026, -0.024), (0.022, 0.004), (0, 0.006)], 32), N, to='stamp')
    room.add('customs-red', lathe([(0, -0.083), (0.050, -0.083), (0.052, -0.080), (0.052, -0.074), (0, -0.074)], 32), N, to='stamp')
    room.pivot('lever', spot(P, 0, 0.700, 0.020))                 # a bar through its head, a weight at each end
    H = P @ shift(0, 0.700, 0.020) @ rot('y', 24)
    room.add(BRASS, lathe([(0, -0.016), (0.026, -0.016), (0.029, -0.006), (0.029, 0.010), (0.018, 0.020), (0.010, 0.034), (0, 0.037)], 22), H, to='lever')
    room.add('ironworn', geo(turn(lathe([(0, -0.155), (0.0085, -0.155), (0.0100, 0.0), (0.0085, 0.155), (0, 0.155)], 12), 'z', 90)), H, to='lever', grain='x')
    knob = geo(lathe([(0.030 * math.sin(math.pi * j / 11), -0.030 * math.cos(math.pi * j / 11)) for j in range(12)], 26))
    room.add('customs-iron', [knob.xf(shift(s * 0.172, 0, 0)) for s in (-1, 1)], H, to='lever')
    room.add('gilt', [geo(turn(ring(0.0305, 0.0028, 26, 5), 'z', 90)).xf(shift(s * 0.172, 0, 0)) for s in (-1, 1)], H, to='lever')
    # What lies under it: a docket. A pad of green ink stands by.
    put('customs-letter', block(-0.098, 0.098, 0.0386, 0.0412, -0.068, 0.168, bevel=0), tone=0.7, dice=0.06, soft=True)
    room.spot('docket', [*spot(P, 0, 0.0424, 0.050), *(float(v) for v in P[:3, 0]), *(float(v) for v in -P[:3, 2])])
    room.spot('strike', spot(P, 0, 0.05, 0.02))


# -- a month of pegs

DAYS = 33                                                      # 11 September, a Friday, to 13 October


def peg_at(k):
    """Where the k-th day hangs on the board: weeks down it, Monday to Sunday across."""
    n = k + 4
    return -0.66 + 0.22 * (n % 7), 1.835 - 0.150 * (n // 7)


def ledger(M, mat, t, h, d, tone):
    """A closed book standing on its foot, t thick, h high, d deep, its back toward +z: boards, a rounded back with two gilt bands, the leaves between."""
    room.add('paper', block(0.003, t - 0.003, 0.004, h - 0.005, 0.004, d - 0.005, bevel=0), M, tone=0.5)
    room.add(mat, [block(0, 0.0034, 0, h, 0, d - 0.003, bevel=0), block(t - 0.0034, t, 0, h, 0, d - 0.003, bevel=0)], M, tone=tone)
    back = [(0, d - 0.006), (t, d - 0.006), (t, d - 0.002), (t * 0.75, d + 0.0025), (t * 0.25, d + 0.0025), (0, d - 0.002)]
    room.add(mat, prism(back, 0, h, 'y', bevel=0), M, tone=tone)
    for f in (0.20, 0.80):
        room.add('gilt', prism([(-0.0004 + (t + 0.0008) * u / t if t else 0, z + 0.0008) for u, z in back], h * f - 0.0018, h * f + 0.0018, 'y', bevel=0), M)


def pegs():
    B = kit.far_wall(152.0)
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, B @ M, **k)      # noqa: E731
    y0, y1, w = 0.98, 2.13, 0.86
    put(PANEL, block(-w, w, y0, y1, 0, 0.022, bevel=0), dice=0.095, grain='x', tone=0.5, soft=True)
    framed(B @ shift(0, (y0 + y1) / 2, 0), 2 * w, y1 - y0, OAK, 0.070, 0.060, dice=0.4)
    framed(B @ shift(0, (y0 + y1) / 2, 0.020), 2 * w - 0.03, y1 - y0 - 0.03, 'gilt', 0.009, 0.008)
    for j in range(6):                                             # a rail for each week
        put('walnutdark', block(-0.76, 0.76, 1.835 - 0.150 * j - 0.013, 1.835 - 0.150 * j + 0.013, 0.022, 0.032, bevel=0.003), grain='x', dice=0.4)
    peg = lathe([(0, 0.0), (0.0110, 0.0), (0.0085, 0.012), (0.0070, 0.024), (0.0105, 0.032), (0.0165, 0.040), (0.0180, 0.050), (0.0140, 0.060), (0, 0.064)], 12)
    peg = upright(peg)
    for k in range(DAYS):
        x, y = peg_at(k)
        put('customs-peg', peg, shift(x, y, 0.030) @ rot('x', 6), tone=(k + 0.5) / DAYS, soft=True)
    room.spot('days', [v for k in range(DAYS) for v in spot(B, *peg_at(k), 0.096)])
    room.spot('month', ways(B @ shift(0, (y0 + y1) / 2, 0.0232)))
    room.pivot('marker', spot(B, *peg_at(0), 0.096))
    M = B @ shift(*peg_at(0), 0.096)                                # a ring of brass that goes from day to day, an emerald hung from it
    room.add(BRASS, geo(turn(ring(0.0290, 0.0046, 26, 7), 'x', 90)), M @ shift(0, 0, -0.030), to='marker', lit_at=(0.04, 0, 0))
    room.add('customs-gem', geo(turn(cut_stone(0.026, 0.034, 0.014), 'x', 90)), M @ shift(0, -0.052, -0.030), to='marker', lit_at=(0.04, 0, 0), tone=0.5)
    room.add(BRASS, geo(turn(ring(0.0200, 0.0026, 20, 5, 1.25), 'x', 90)), M @ shift(0, -0.052, -0.030), to='marker', lit_at=(0.04, 0, 0))
    # A shelf under it: ledgers on their sides, a box of pegs not used.
    put(OAK, block(-0.92, 0.92, 0.845, 0.880, 0, 0.17, bevel=0.009), grain='x', dice=0.3)
    put(OAK, [prism([(0, 0), (0.14, 0), (0.12, -0.03), (0.03, -0.15), (0, -0.20)], s - 0.020, s + 0.020, 'x', bevel=0.005) for s in (-0.72, 0, 0.72)], shift(0, 0.845, 0))
    kit.oil(B @ place(0.76, 0.880, 0.10, -20), 1.3, 0.95, 0.05, BRASS)
    kit.oil(B @ place(-0.76, 0.880, 0.10, 200), 1.3, 0.95, 0.05, BRASS)
    r = rng('ledgers')
    x = -0.52
    for k, mat in enumerate(('leather', 'domus-green', 'watch-red', 'leather', 'domus-green')):
        t, dp = 0.028 + 0.016 * r.random(), 0.115
        ledger(B @ (shift(x + 0.21, 0.8805, 0.030) @ rot('z', 90) if k == 0 else shift(x, 0.8805, 0.030)), mat, t, 0.21 if k == 0 else 0.088 + 0.012 * r.random(), dp, r.random())
        x += 0.25 if k == 0 else t + 0.003


# -- four builds

HATCH = 0.60                                                   # the hatch's middle, from the bench's, and where the four stand before it
PARCELS = (-0.005, -0.29, -0.575, -0.86)


def builds():
    N = kit.north(-5.9)                                            # x to the right, which is east
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, N @ M, **k)      # noqa: E731
    W, H, DEEP = 1.08, 0.88, 0.50
    put(OAK, block(-W, W, H - 0.045, H, 0, DEEP + 0.03, bevel=0.011), grain='x', dice=0.3)
    put(OAK, block(-W + 0.05, W - 0.05, H - 0.20, H - 0.045, DEEP - 0.030, DEEP - 0.004, bevel=0.005), grain='x', dice=0.4)
    for x in (-W + 0.07, W - 0.07):
        for z in (0.05, DEEP - 0.045):
            put(OAK, turned(H - 0.045, 0.040, 18), shift(x, 0, z))
        put(OAK, block(x - 0.016, x + 0.016, 0.13, 0.17, 0.05, DEEP - 0.045, bevel=0.006), grain='z')
    # A roller table let into it, from the parcels to the hatch.
    for k in range(17):
        x = -0.98 + 0.108 * k
        if x < 0.80:
            put('ironworn', geo(turn(lathe([(0, -0.145), (0.0155, -0.145), (0.0165, -0.138), (0.0165, 0.138), (0.0155, 0.145), (0, 0.145)], 12), 'x', 90)), shift(x, H + 0.006, 0.255), grain='z')
    put(BRASS, [block(-1.02, 0.84, H - 0.004, H + 0.020, z - 0.005, z + 0.005, bevel=0.002) for z in (0.100, 0.410)], grain='x', dice=0.4)
    # The hatch: a small gate in the wall, its shutter drawn up on two cords; over it a lamp of green glass.
    X = N @ shift(HATCH, H, 0)
    room.add('soot', block(-0.150, 0.150, 0.0, 0.330, 0.0, 0.200, bevel=0), X, lit_at=(0, 0.2, 0.5))
    for s in (-1, 1):
        room.add('stone', [block(*sorted((s * 0.150, s * 0.215)), 0.115 * k + 0.002, 0.115 * (k + 1) - 0.002, 0, 0.225 + 0.012 * (k % 2), bevel=0.009) for k in range(3)], X, dice=0.12)
    room.add('stone', block(-0.245, 0.245, 0.345, 0.430, 0, 0.250, bevel=0.012), X, grain='x', dice=0.12)
    room.add('stone', geo(run_moulding([(0, 0), (0.012, 0), (0.035, 0.025), (0.035, 0.045), (0, 0.045)], (-0.245, 0.250), (0.245, 0.250), -1)).xf(shift(0, 0.430, 0)), X, grain='x')
    room.pivot('hatch', spot(X, 0, 0.0, 0.205))
    H_ = X @ shift(0, 0, 0.205)
    room.add(OAK, [block(-0.149 + 0.0745 * k + 0.001, -0.149 + 0.0745 * (k + 1) - 0.001, 0.006, 0.342, -0.012, 0.004 + 0.002 * (k % 2), bevel=0.004) for k in range(4)], H_, to='hatch', tone=0.5)
    room.add('customs-iron', [block(-0.146, 0.146, y - 0.013, y + 0.013, 0.005, 0.010, bevel=0.002) for y in (0.075, 0.270)], H_, to='hatch')
    room.add(BRASS, [rivet(0.0062).xf(shift(-0.112 + 0.0745 * k, y, 0.010)) for y in (0.075, 0.270) for k in range(4)] + [geo(turn(ring(0.022, 0.004, 20, 6), 'x', 90)).xf(shift(0, 0.150, 0.014))], H_, to='hatch')
    room.spot('hatch', ways(X @ shift(0, 0.3875, 0.2515)))
    G = X @ shift(0, 0.4295, 0.12)
    room.add(BRASS, [lathe([(0, 0), (0.044, 0), (0.046, 0.008), (0.024, 0.016), (0, 0.016)], 22), geo(ball(0.010, (0, 0.128, 0), 2))], G)
    room.add('customs-lamp', lathe([(0.026, 0.016), (0.044, 0.042), (0.046, 0.066), (0.034, 0.098), (0.012, 0.120), (0, 0.122)], 22), G, tone=0.25)
    # The parcels: paper, string, a seal; a number on each. They are not of a size.
    r = rng('parcels')
    tags = []
    for k, x in enumerate(PARCELS):
        a, h, d = 0.105 + 0.010 * r.random(), 0.135 + 0.034 * r.random(), 0.112 + 0.012 * r.random()
        name = 'parcel%d' % k
        room.pivot(name, spot(N, x, H + 0.0230, 0.255))
        Q = N @ shift(x, H + 0.0230, 0.255) @ rot('y', 5 * (r.random() - 0.5))
        body = tkit.bev(loft([[(sx * (a - o), y, sz * (d - o)) for sx, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for y, o in ((0.0, 0.003), (0.006, 0.0), (h * 0.5, -0.003), (h - 0.006, 0.0), (h, 0.004))]), 0.004)
        room.add('customs-wrap', body, Q, dice=0.13, to=name, tone=0.3 + 0.15 * k, lit_at=(0, 0.05, 0.05))
        for s in (-1, 1):                                          # folded ends
            room.add('customs-wrap', prism([(-d + 0.012, 0.012), (d - 0.012, 0.012), (0, h * 0.58)], *sorted((s * (a + 0.0005), s * (a + 0.0024))), 'x', bevel=0), Q, to=name, tone=0.10 + 0.15 * k, lit_at=(0, 0.05, 0.05))
        e = 0.0030
        cord = [[(-a - e, h * 0.0, 0.012), (-a - e, h + e, 0.012), (a + e, h + e, 0.012), (a + e, 0.0, 0.012)], [(0.010, 0.0, -d - e), (0.010, h + e, -d - e), (0.010, h + e, d + e), (0.010, 0.0, d + e)]]
        room.add('rope', [tube(line, 0.0030, 6) for line in cord], Q, to=name, tone=0.6, lit_at=(0, 0.05, 0.05))
        room.add('rope', [tube(S.curve([(0.010, h + 0.006, 0.012), (0.010 + s * 0.030, h + 0.022, 0.030), (0.010 + s * 0.048, h + 0.008, 0.014), (0.010 + s * 0.020, h + 0.007, 0.006), (0.010, h + 0.006, 0.012)], 2), 0.0026, 4) for s in (-1, 1)], Q, to=name, tone=0.6, lit_at=(0, 0.05, 0.05))
        room.add('customs-wax', lathe([(0, h + 0.004), (0.019, h + 0.003), (0.022, h + 0.006), (0.019, h + 0.010), (0.013, h + 0.009), (0, h + 0.0085)], 20), Q @ shift(0.010 - 0.055, 0, -0.045), to=name, lit_at=(0, 0.05, 0.05))
        tags += ways(Q @ shift(-0.052, h * 0.44, d + 0.0040))
    room.spot('parcels', tags)
    # On the wall over them a slate that says what came back.
    S_ = N @ shift(-0.42, 1.66, 0)
    room.add('watch-slate', block(-0.56, 0.56, -0.275, 0.275, 0.004, 0.018, bevel=0), S_, dice=0.12)
    framed(S_, 1.10, 0.54, OAK, 0.050, 0.040, dice=0.3)
    room.spot('came-back', ways(S_ @ shift(0, 0, 0.0195)))
    # Under the bench: sacks of what has been and gone, tied.
    for k, (x, z, s) in enumerate(((-0.62, 0.25, 1.0), (-0.22, 0.27, 0.86), (0.36, 0.24, 1.05))):
        rows = []
        for y, q, g in ((0.0, 0.74, 0.0), (0.016, 0.95, 0.0), (0.080, 1.09, 0.008), (0.165, 1.06, 0.018), (0.245, 0.93, 0.040), (0.315, 0.68, 0.075), (0.362, 0.40, 0.11), (0.392, 0.25, 0.10), (0.415, 0.31, 0.13), (0.458, 0.50, 0.17), (0.466, 0.44, 0.17)):      # g: how deep the string draws it into folds
            lean = 0.030 * math.sin(2.1 * k + 0.6) * (y / 0.4) ** 2
            rows.append([(0.150 * s * q * math.cos(a) * (1 + 0.045 * math.sin(2 * a + 1.7 * k + 5 * y) + g * math.sin(6 * a + k + 0.7 * math.sin(2 * a))) + lean, (y - 0.012 * (0.1 < y < 0.3) * math.sin(3 * a + k)) * s, 0.140 * s * q * math.sin(a) * (1 + g * math.sin(6 * a + k + 0.7 * math.sin(2 * a)))) for a in (TAU * i / 36 for i in range(36))])
        put('bakery-sack', loft(rows), shift(x, 0, z) @ rot('y', 70 * k), tone=0.35 + 0.2 * k, soft=True)
        put('rope', [geo(ring(0.042 * s, 0.0060, 16, 5)).xf(shift(0.030 * math.sin(2.1 * k + 0.6), 0.386 * s + 0.010 * j, 0)) for j in (0, 1)], shift(x, 0, z), tone=0.4)


# -- two crates

LEFT, RIGHT = -0.46, 0.46                                      # their middles along the south wall, as one faces it


def crate(M, seed):
    """Boards on four corner posts, open above; straw in it nearly to its rim."""
    r = rng(('crate', seed))
    w, d, h = 0.375, 0.235, 0.46
    for k in range(4):
        y0, y1 = 0.035 + 0.106 * k, 0.035 + 0.106 * (k + 1) - 0.007
        for s in (-1, 1):
            z = s * (d - 0.009)
            room.add('deal', block(-w, w, y0 + 0.002 * r.random(), y1, z - 0.009, z + 0.009, bevel=0.004), M, grain='x', dice=0.4, tone=0.2 + 0.6 * r.random())
            room.add('deal', block(*sorted((s * (w - 0.018), s * w)), y0, y1 - 0.002 * r.random(), -d + 0.018, d - 0.018, bevel=0.004), M, grain='z', tone=0.2 + 0.6 * r.random())
    for sx in (-1, 1):
        room.add('deal', [block(*sorted((sx * (w - 0.058), sx * (w + 0.002))), 0.0, h + 0.004, d, d + 0.016, bevel=0.004)], M, tone=0.35)
        room.add('ironworn', [rivet(0.0058, 0.6, 7).xf(shift(sx * (w - 0.028) + dx, 0.085 + 0.106 * k, d + 0.016)) for k in range(4) for dx in (-0.014, 0.014)], M)
        room.add('customs-iron', tube(S.curve([(sx * (w + 0.002), 0.30, -0.075), (sx * (w + 0.030), 0.285, -0.050), (sx * (w + 0.030), 0.285, 0.050), (sx * (w + 0.002), 0.30, 0.075)], 3), 0.0065, 7), M)
    room.add('deal', [block(x - 0.035, x + 0.035, 0, 0.035, -d + 0.01, d - 0.01, bevel=0.004) for x in (-0.28, 0.28)], M, grain='z')
    n, m = 13, 9                                                   # the straw: a heap, and stalks that stick out of it
    hill = [[(-w + 0.02 + (2 * w - 0.04) * i / n, 0.375 + 0.030 * math.sin(i * 1.3 + j) * math.cos(j * 1.1) + 0.012 * r.random(), -d + 0.02 + (2 * d - 0.04) * j / m) for i in range(n + 1)] for j in range(m + 1)]
    top = geo(loft(hill, caps=False, ring_closed=False))
    P = top.V[top.L[:4]]
    room.add('straw', tkit.Geo(top.V, top.L if np.cross(P[1] - P[0], P[2] - P[0])[1] > 0 else top.L.reshape(-1, 4)[:, ::-1].ravel(), top.C), M, tone=0.35)
    for _ in range(58):
        x, z, a, up = (r.random() * 2 - 1) * (w - 0.05), (r.random() * 2 - 1) * (d - 0.04), r.random() * TAU, 0.3 + 0.9 * r.random()
        long = 0.07 + 0.07 * r.random()
        c, s = math.cos(a) * long, math.sin(a) * long
        kept = lambda u, lim: max(-lim, min(lim, u))      # noqa: E731      none of it through the boards
        room.add('straw', tube([(x, 0.385, z), (kept(x + 0.5 * c, w - 0.022), 0.392 + 0.030 * up, kept(z + 0.5 * s, d - 0.022)), (kept(x + c, w - 0.024), 0.386 + 0.030 * up * r.random(), kept(z + s, d - 0.024))], 0.0021, 3, caps=False), M, tone=0.3 + 0.7 * r.random())


def goods():
    """Five things, each about its own middle, standing on y = 0: (what it is, [(paint, shape)])."""
    out = []
    dial = [('walnut', block(-0.075, 0.075, 0.010, 0.130, -0.040, 0.040, bevel=0.012)), ('customs-glass', loft([[(sx * (0.044 - o), 0.072 + sy * (0.034 - o), z) for sx, sy in ((-1, -0.7), (-0.8, -1), (0.8, -1), (1, -0.7), (1, 0.7), (0.8, 1), (-0.8, 1), (-1, 0.7))] for z, o in ((0.040, 0.0), (0.045, 0.004), (0.047, 0.014))])),
            (BRASS, [upright(lathe([(0.008, 0.040), (0.008, 0.047), (0, 0.048)], 12)).xf(shift(0.060, y, 0)) for y in (0.055, 0.090)] + [tube([(0.0, 0.128, 0), (s * 0.055, 0.225, -0.01)], 0.0024, 6) for s in (-1, 1)] + [geo(ball(0.0055, (s * 0.055, 0.226, -0.01), 1)) for s in (-1, 1)] + [geo(ball(0.010, (sx * 0.055, 0.006, sz * 0.026), 1)) for sx in (-1, 1) for sz in (-1, 1)])]
    out.append(dial)                                               # live TV
    wheel = [(BRASS, geo(turn(lathe([(0.014, -0.014), (0.080, -0.014), (0.082, -0.010), (0.080, -0.008), (0.020, -0.008), (0.020, 0.008), (0.080, 0.008), (0.082, 0.010), (0.080, 0.014), (0.014, 0.014)], 32), 'x', 90)).xf(shift(0, 0.095, 0))), ('soot', geo(turn(lathe([(0.020, -0.007), (0.066, -0.007), (0.068, 0.0), (0.066, 0.007), (0.020, 0.007)], 30), 'x', 90)).xf(shift(0, 0.095, 0))),
             ('soot', [upright(lathe([(0.014, 0.0130), (0.014, 0.0160), (0, 0.0162)], 16)).xf(shift(0.046 * math.cos(a), 0.095 + 0.046 * math.sin(a), 0)) for a in (TAU * k / 5 + 0.3 for k in range(5))]), ('walnutdark', block(-0.050, 0.050, 0, 0.016, -0.030, 0.030, bevel=0.004))]
    out.append(wheel)                                              # recording
    out.append([('domus-cream', [block(-0.058, 0.058, 0.004 + 0.027 * k, 0.027 + 0.027 * k, -0.044, 0.044, bevel=0.004) for k in range(4)]), ('watch-blue', [block(-0.0585, -0.040, 0.004 + 0.027 * k, 0.027 + 0.027 * k, 0.040, 0.0446, bevel=0.001) for k in range(4)]), ('rope', tube([(0.02, 0.0, 0.046), (0.02, 0.114, 0.046), (0.02, 0.114, -0.046), (0.02, 0.0, -0.046)], 0.0026, 5))])      # the downloads' queue
    row = [shift(0.066 * (k - 1), 0.052, 0.008 * abs(k - 1)) @ rot('y', -14 * (k - 1)) @ rot('x', -10) for k in range(3)]
    out.append([('domus-cream', [geo(block(-0.030, 0.030, -0.034, 0.034, -0.003, 0.003, bevel=0.002)).xf(M) for M in row]), ('watch-blue', [geo(block(-0.025, 0.025, -0.012, 0.028, 0.0030, 0.0036, bevel=0)).xf(M) for M in row]), ('marble', [geo(prism([(-0.009, -0.004), (0.013, 0.008), (-0.009, 0.020)], 0.0036, 0.0050, 'z', bevel=0)).xf(M) for M in row]), ('walnutdark', block(-0.105, 0.105, 0, 0.018, -0.022, 0.026, bevel=0.004))])      # the row of videos
    out.append([('ironworn', [prism([(-0.011, 0.010), (0.011, 0.010), (0.009, 0.120), (-0.009, 0.120)], -0.005, 0.005, 'z', bevel=0.002), loft([[(q * math.cos(t), 0.140 + q * math.sin(t), z) for q, z in ((0.014, -0.006), (0.030, -0.006), (0.030, 0.006), (0.014, 0.006))] for t in np.linspace(math.radians(125), math.radians(415), 17)])]), (OAK, [tube([(0.040, 0.004, 0.012), (0.034, 0.105, 0.010)], [0.012, 0.010], 12)]), ('iron', block(0.004, 0.066, 0.100, 0.128, -0.004, 0.024, bevel=0.004))])      # the tools that manage a library
    return out


def crates():
    F = kit.south(-5.6)
    for x, seed in ((LEFT, 1), (RIGHT, 2)):
        crate(F @ shift(x, 0, 0.285), seed)
    spots, there = [], []
    r = rng('goods')
    stands = ((-0.235, 0.035), (-0.055, -0.070), (0.090, 0.075), (0.200, -0.035), (-0.10, 0.125))
    for k, (x, z) in enumerate(stands):
        name = 'good%d' % k
        turn_ = 26 * (r.random() - 0.5)
        G = F @ shift(LEFT + x, 0.372, 0.285 + z) @ rot('y', turn_) @ rot('x', -4) @ np.diag([1.35, 1.35, 1.35, 1.0])
        room.pivot(name, spot(G))
        for mat, g in goods()[k]:
            room.add(mat, g, G, to=name, tone=0.5, lit_at=(0, 0.10, 0))
        spots += spot(G)
        there += spot(F @ shift(RIGHT + x, 0.372, 0.285 + z))
    room.spot('there', there)
    # What stays: a member's own library, a row of films in their boxes.
    for k in range(5):
        room.add(('leather', 'domus-green', 'verde', 'leather', 'domus-green')[k], block(-0.0135, 0.0135, 0, 0.128 - 0.006 * (k % 3), -0.045, 0.045, bevel=0.003), F @ shift(LEFT + 0.085 + 0.030 * k, 0.378, 0.285 - 0.150) @ rot('z', -4 + 2 * k), tone=0.3 + 0.1 * k)
    for name, x in (('store', LEFT), ('house', RIGHT)):
        P = F @ shift(x, 0.245, 0.285 + 0.235)
        room.add(BRASS, block(-0.215, 0.215, -0.058, 0.058, 0, 0.0065, bevel=0.002), P, tone=0.5, dice=0.15)
        room.add('customs-ink', block(-0.206, 0.206, -0.049, 0.049, 0.0060, 0.0084, bevel=0), P, dice=0.12, soft=True)
        room.spot(name, ways(P @ shift(0, 0, 0.0096)))


def rights():
    """On the wall over the crates, what was sent along the second time: whose the films are. Two seals on ribbons."""
    C = kit.south(-5.6) @ shift(-0.44, 1.66, 0)
    room.add('customs-letter', block(-0.27, 0.27, -0.35, 0.35, 0.004, 0.016, bevel=0), C, dice=0.09, tone=0.6)
    framed(C, 0.54, 0.70, 'gilt', 0.034, 0.030, dice=0.3)
    framed(C, 0.60, 0.76, OAK, 0.030, 0.042, dice=0.4)
    room.spot('rights', ways(C @ shift(0, 0, 0.0172)))
    for s in (-1, 1):
        for q in (-1, 1):
            room.add('customs-coat' if s > 0 else 'watch-red', prism([(-0.012, 0), (0.012, 0), (0.012, -0.088), (0, -0.074), (-0.012, -0.088)], 0.0165, 0.0180 + 0.0012 * (q > 0), 'z', bevel=0), C @ shift(s * 0.165, -0.225, 0) @ rot('z', 13 * q), tone=0.5)
        room.add('customs-wax', upright(lathe([(0.036, 0.0175), (0.039, 0.021), (0.036, 0.026), (0.026, 0.025), (0.024, 0.0225), (0, 0.0225)], 22)), C @ shift(s * 0.165, -0.225, 0), soft=True)


# -- the lantern, the wall by the door, who keeps the desk

def lantern():
    """Over the desk, on a chain from the bars of the shaft: eight panes of green glass, cut as the stone is."""
    C = at(DESK[0] + 0.14, 2.34, DESK[1])
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, C @ M, **k)      # noqa: E731
    eight = lambda r, y: [(r * math.sin(a), y, r * math.cos(a)) for a in (TAU * (k + 0.5) / 8 for k in range(8))]      # noqa: E731
    levels = [(0.085, -0.235), (0.160, -0.150), (0.185, 0.0), (0.160, 0.115), (0.105, 0.175)]
    for (r0, y0), (r1, y1) in zip(levels, levels[1:]):
        a, b = eight(r0, y0), eight(r1, y1)
        for k in range(8):
            q = [a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]]
            put('customs-lamp', tkit.Geo(np.array(q), np.array([0, 1, 2, 3], dtype=np.int64), np.array([4], dtype=np.int64)), tone=0.5 + 0.05 * (k % 3), ghost=True)
            put(BRASS, tube([a[k], b[k]], 0.0058, 6))
    for r0, y0 in levels:
        ring_ = eight(r0, y0)
        put(BRASS, tube(ring_ + [ring_[0]], 0.0068 if y0 == 0 else 0.0056, 6))
    put(BRASS, [lathe([(0, -0.300), (0.008, -0.296), (0.014, -0.280), (0.008, -0.262), (0.020, -0.252), (0.084, -0.240), (0.084, -0.230), (0, -0.232)], 24), lathe([(0.108, 0.170), (0.116, 0.178), (0.104, 0.192), (0.060, 0.228), (0.034, 0.246), (0.030, 0.270), (0.014, 0.282), (0.010, 0.300), (0, 0.302)], 28)])
    put(BRASS, geo(turn(ring(0.017, 0.0036, 16, 6), 'x', 90)), shift(0, 0.316, 0))
    link = geo(turn(ring(0.0165, 0.0038, 8, 4, 1.5), 'x', 90))
    y, k = 0.352, 0
    while 2.34 + y < kit.eye[4] + 0.33:
        put('iron', link, shift(0, y, 0) @ rot('y', 90 * (k % 2)) @ np.diag([1.0, 1.35, 1.0, 1.0]))
        y, k = y + 0.0455, k + 1
    room.spot('lantern', spot(C, 0, -0.03, 0))
    room.point(FIRE, spot(C, 0, -0.02, 0), 92 if DAY else 165, 0.11)


def by_the_door():
    W = kit.door_wall(153.62, 1.86)
    room.add('porphyry' if not DAY else 'verde', block(-0.60, 0.60, -0.23, 0.23, 0, 0.030, bevel=0), W, dice=0.25, tone=0.45)
    framed(W, 1.20, 0.46, 'gilt', 0.032, 0.048, dice=0.4)
    room.spot('rule', ways(W @ shift(0, 0, 0.0330)))
    # Under it a rack of pigeonholes, and what waits in them.
    R = kit.door_wall(153.62, 0)
    w, y0, y1, d = 0.60, 0.42, 1.34, 0.25
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, R @ M, **k)      # noqa: E731
    put(OAK, [block(s * w - 0.013, s * w + 0.013, y0 - 0.42, y1, 0, d, bevel=0.005) for s in (-1, 1)], dice=0.4)
    put(OAK, [block(-w - 0.030, w + 0.030, y1, y1 + 0.030, 0, d + 0.022, bevel=0.008), block(-w, w, y0 - 0.013, y0 + 0.013, 0, d, bevel=0.004)], grain='x', dice=0.3)
    put('walnutdark', block(-w, w, y0, y1, 0, 0.010, bevel=0), dice=0.2, tone=0.3)
    r = rng('holes')
    for j in range(1, 4):
        put(OAK, block(-w + 0.013, w - 0.013, y0 + 0.23 * j - 0.007, y0 + 0.23 * j + 0.007, 0, d - 0.006, bevel=0.003), grain='x', dice=0.3)
    for k in range(1, 5):
        put(OAK, block(-w + 0.24 * k - 0.007, -w + 0.24 * k + 0.007, y0 + 0.013, y1, 0, d - 0.008, bevel=0.003), dice=0.25)
    for j in range(4):
        for k in range(5):
            x, y = -w + 0.24 * (k + 0.5), y0 + 0.23 * j + (0.008 if j else 0.014)
            put(BRASS, block(x - 0.020, x + 0.020, y - 0.0205, y - 0.0085, d - 0.006, d + 0.0005, bevel=0) if j else block(x - 0.020, x + 0.020, y - 0.020, y - 0.008, d, d + 0.002, bevel=0))
            what = r.random()
            if what < 0.42:                                        # letters, tied
                n = 3 + int(4 * r.random())
                for i in range(n):
                    put('customs-letter', block(-0.080, 0.080, 0.0065 * i, 0.0065 * i + 0.0050, 0, 0.17, bevel=0), shift(x + 0.004 * (r.random() - 0.5), y, 0.05 + 0.010 * r.random()), tone=0.2 + 0.5 * r.random())
                put('customs-wax', block(-0.007, 0.007, -0.001, 0.0065 * n + 0.0012, 0.0, 0.0012, bevel=0), shift(x, y, 0.2322))
            elif what < 0.80:                                      # rolls
                for i in range(2 + int(2 * r.random())):
                    q = 0.022 + 0.006 * r.random()
                    put('customs-letter', geo(turn(lathe([(q * 0.35, 0.0), (q * 0.4, 0.190), (q * 0.75, 0.193), (q, 0.190), (q, 0.0)], 10), 'x', 90)), shift(x - 0.060 + 0.055 * i, y + q, 0.03 + 0.02 * r.random()), tone=0.3 + 0.4 * r.random())
    kit.candle(R @ shift(0.50, y1 + 0.030, 0.15), 0.5, 0.075, 0.0125, BRASS)
    put('customs-gem', cut_stone(0.060, 0.044, 0.024), shift(-0.35, y1 + 0.031, 0.14) @ rot('y', 25), tone=0.4)


MAN = (-7.56, 154.40)                                          # the pillar's middle, in the corner beyond the slit (plan.js 'magistrate')
STAND, GAZE = 0.98, 137                                        # how high he stands, and which way he looks: past the desk, at whoever comes in (customs.js BUST)
HARBOUR = 150.22                                               # the old painting's middle, on the wall to the right of the pegs (customs.js PORT)


def magistrate():
    """A man in a toga on a pillar, a museum's scan of a cast (scan.py): green marble, white under and over it."""
    P = at(MAN[0], 0, MAN[1], 180)
    put = lambda mat, g, **k: room.add(mat, g, P, **k)      # noqa: E731
    square = lambda rows: loft([[(sx * w, y, sz * d) for sx, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for y, w, d in rows])      # noqa: E731
    put('marble', tkit.bev(square([(0.0, 0.192, 0.192), (0.085, 0.192, 0.192)]), 0.005), dice=0.20, grain='x')
    put('marble', square([(0.085, 0.188, 0.188), (0.094, 0.186, 0.186), (0.106, 0.176, 0.176), (0.116, 0.166, 0.166), (0.128, 0.162, 0.162)]), grain='x', dice=0.20)
    put('verde', tkit.bev(square([(0.128, 0.150, 0.150), (STAND - 0.092, 0.150, 0.150)]), 0.004), dice=0.16, tone=0.45)
    put('marble', square([(STAND - 0.092, 0.160, 0.160), (STAND - 0.080, 0.163, 0.163), (STAND - 0.066, 0.174, 0.174), (STAND - 0.052, 0.186, 0.186), (STAND - 0.044, 0.188, 0.188)]), grain='x', dice=0.20)
    put('marble', tkit.bev(square([(STAND - 0.044, 0.194, 0.194), (STAND, 0.194, 0.194)]), 0.005), dice=0.10, grain='x')
    G = at(MAN[0], STAND, MAN[1], GAZE)
    room.pivot('bust', spot(G))
    room.add('statuary', cast('togate-man'), G, to='bust')
    room.close = ['bust']
    room.spot('name', spot(P, 0, 0.655, 0.1515))
    room.spot('harbour', (kit.far + 0.004, 1.0015, HARBOUR))
    room.area(DOOR if DAY else SKY, (-6.50, 2.12, 154.22), (MAN[0] + 0.03, STAND + 0.54, MAN[1] - 0.04), 0.20, 0.34, 0.9, spread=44)      # from the slit's side and over him: the lantern is straight before him, and lit from in front a face is flat


def stool():
    M = at(-6.80, 0, DESK[1], 90)
    for sx in (-1, 1):
        for sz in (-1, 1):
            room.add(OAK, tube([(sx * 0.165, 0, sz * 0.165), (sx * 0.120, 0.60, sz * 0.120)], [0.017, 0.021], 12), M)
    for y, q in ((0.20, 0.150), (0.34, 0.140)):
        room.add(OAK, [tube([(-q, y, s * q), (q, y, s * q)], 0.011, 9) for s in (-1, 1)] + [tube([(s * q, y + 0.05, -q), (s * q, y + 0.05, q)], 0.011, 9) for s in (-1, 1)], M)
    room.add('leather', lathe([(0, 0.600), (0.170, 0.600), (0.190, 0.614), (0.192, 0.632), (0.176, 0.652), (0.10, 0.664), (0, 0.666)], 32), M)
    room.add(BRASS, [geo(ball(0.0060, (0.191 * math.cos(TAU * k / 16), 0.614, 0.191 * math.sin(TAU * k / 16)), 1)) for k in range(16)], M)


def clerk():
    """After hours: a badger in a green coat, standing at his desk with his paws on it, his spectacles down his nose."""
    M = at(-6.62, 0.0, DESK[1], 90)
    k = 1.55                                                       # faces.py cuts them life size for a shelf
    head = faces.beast('badger')
    size = np.array([k, k, k])
    lift = np.array([0, 1.40, 0.055])
    a = math.radians(14)                                            # he looks down at the letter
    R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]], dtype=S.F32)
    f = S.Field(lambda P: head.d(((P - lift) @ R / size).astype(S.F32)) * k, np.array(head.lo) * k + lift - 0.05, np.array(head.hi) * k + lift + 0.05)
    def tint(P):                                                    # black and white: a white face, a black band through each eye, white rims to the ears
        Q = (P - lift) @ R / k
        x, y, z = np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]
        band = np.exp(-((x - (0.024 + 0.10 * np.clip(0.05 - z, 0, 0.09))) / 0.0125) ** 2) * (z > -0.05) * (z < 0.118)
        fur = np.where(z < -0.02, 0.42, 0.93) - 0.88 * band
        fur = np.where((y > 0.052) & (x > 0.052), 0.95, fur)
        fur = np.where((z > 0.121) & (y > -0.022), 0.02, fur)
        return np.clip(np.where(y < -0.052, 0.38, fur), 0.0, 1.0)
    level, S.LEVEL = S.LEVEL, 1.0
    room.add('customs-fur', S.mould(f, 0.0066, 3500, None, 'skin', tint, dear=lambda P: np.clip(1.25 - np.linalg.norm(P - (lift + np.array([0, 0.0, 0.09])), axis=1) / 0.16, 0, 1) * 0.8), M)
    # His coat: a body under it, two sleeves to the desk, folds that fall from the shoulders.
    body = S.blend(0.07, S.ell((0, 1.02, -0.02), (0.225, 0.230, 0.170)), S.ell((0, 1.19, -0.02), (0.195, 0.095, 0.125)), S.ell((0, 0.78, -0.02), (0.235, 0.200, 0.185)), S.path([(0, 0.70, -0.02), (0, 0.10, -0.03)], [0.205, 0.225]))
    arms = [S.path(S.curve([(s * 0.175, 1.20, -0.02), (s * 0.275, 1.05, 0.07), (s * 0.235, 0.965, 0.21), (s * 0.165, 0.950, 0.315)], 5), S.along([0.080, 0.078, 0.066, 0.062], 16)) for s in (-1, 1)]
    coat = S.blend(0.030, body, *arms)
    folds = [S.path(S.curve([(s * (0.05 + 0.055 * j), 1.17 - 0.02 * j, 0.115 - 0.012 * j), (s * (0.07 + 0.06 * j), 1.00, 0.150 - 0.020 * j), (s * (0.06 + 0.07 * j), 0.80, 0.165 - 0.024 * j)], 4), 0.0125) for s in (-1, 1) for j in range(3)]
    folds += [S.path(S.curve([(0.17 * math.sin(a), 0.78, -0.03 - 0.17 * math.cos(a)), (0.205 * math.sin(a), 0.45, -0.03 - 0.205 * math.cos(a)), (0.222 * math.sin(a), 0.09, -0.03 - 0.222 * math.cos(a))], 4), [0.008] * 4 + [0.016] * 4 + [0.022]) for a in np.linspace(-1.9, 1.9, 9)]      # and its skirts, which fall to the floor behind the desk
    creases = [S.path(S.curve([(s * 0.300, 1.09 - 0.05 * j, 0.03 + 0.05 * j), (s * 0.262, 1.045 - 0.04 * j, 0.095 + 0.045 * j), (s * 0.205, 1.065 - 0.05 * j, 0.09 + 0.05 * j)], 3), 0.0070) for s in (-1, 1) for j in range(3)]
    coat = S.within(S.blend(0.020, coat, *folds, *creases), S.slab((-0.5, 0.075, -0.4), (0.5, 1.5, 0.5)))
    room.add('customs-coat', S.mould(coat, 0.0125, 3000, None, 'skin', lambda P: np.clip(0.55 + 0.4 * (P[:, 1] - 1.0), 0, 1)), M)
    for s in (-1, 1):
        room.add('domus-cream', geo(loft([[(s * 0.159 + (0.056 + o) * math.cos(t), 0.946 + (0.050 + o) * math.sin(t), z) for t in (TAU * i / 20 for i in range(20))] for z, o in ((0.318, -0.002), (0.332, 0.010), (0.366, 0.013), (0.384, 0.009), (0.385, -0.004), (0.374, -0.018))])), M, tone=0.6, soft=True)
        room.add('customs-fur', geo(ball(0.075, (s * 0.10, 0.045, 0.16), 2, (0.9, 0.6, 1.5))), M, tone=0.12)
        paw = S.blend(0.010, S.ell((s * 0.155, 0.935, 0.378), (0.042, 0.026, 0.046)), *[S.path([(s * 0.155 + dx, 0.934, 0.400), (s * 0.155 + dx * 1.25, 0.930, 0.436)], [0.0130, 0.0105]) for dx in (-0.029, -0.010, 0.010, 0.029)])
        room.add('customs-fur', S.mould(paw, 0.0060, 420, None, 'skin', lambda P: np.full(len(P), 0.10)), M)
        room.add('horn', [tube(S.curve([(s * 0.155 + dx * 1.25, 0.934, 0.440), (s * 0.155 + dx * 1.35, 0.932, 0.458), (s * 0.155 + dx * 1.35, 0.916, 0.470)], 2), [0.0045, 0.0038, 0.0030, 0.0018, 0.0008], 4) for dx in (-0.029, -0.010, 0.010, 0.029)], M)
    S.LEVEL = level
    # A collar turned down, a half belt behind with two buttons, a hem of braid.
    room.add('domus-cream', geo(lathe([(0.152, 1.224), (0.158, 1.232), (0.134, 1.272), (0.120, 1.292), (0.110, 1.286)], 30)).xf(np.diag([1.0, 1.0, 0.84, 1.0])), M @ shift(0, 0, -0.018), tone=0.6, soft=True)
    belt = lambda q, y: [(q * k_ * 0.235 * math.sin(a), y, -0.026 - q * k_ * 0.190 * math.cos(a)) for a in np.linspace(-1.35, 1.35, 15) for k_ in [1 - 0.13 * (abs(a) / 1.35) ** 5]]      # noqa: E731
    room.add('customs-coat', loft([belt(1.0, 0.880) + belt(0.95, 0.880)[::-1], belt(1.02, 0.886) + belt(0.95, 0.886)[::-1], belt(1.02, 0.924) + belt(0.95, 0.924)[::-1], belt(1.0, 0.930) + belt(0.95, 0.930)[::-1]]), M, tone=0.95)
    room.add('gilt', [upright(lathe([(0.0125, 0), (0.0105, 0.004), (0, 0.006)], 14)).xf(rot('y', 180 - s * 38)).xf(shift(s * 0.147, 0.905, -0.177)) for s in (-1, 1)], M)
    room.add('gilt', [upright(lathe([(0.0115, 0), (0.0100, 0.004), (0, 0.006)], 14)).xf(shift(0.0, 1.10 - 0.075 * j, 0.158 + 0.004 * j)) for j in range(4)], M)
    # His eyes, and the spectacles he looks over.
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R.T * 1.0, lift
    head_ = M @ T @ np.diag([k, k, k, 1.0])
    for s in (-1, 1):
        room.add('customs-eye', geo(ball(0.0089, (s * 0.030, 0.0140, 0.0575), 2)), head_)
        room.add(BRASS, geo(turn(ring(0.0190, 0.0013, 26, 6), 'x', 90)), head_ @ shift(s * 0.0235, 0.0035, 0.0800) @ rot('x', -16))
        room.add(BRASS, tube([(s * 0.0425, 0.005, 0.0785), (s * 0.0600, 0.010, 0.040), (s * 0.0680, 0.012, 0.000)], 0.0011, 5), head_)
    room.add(BRASS, tube([(-0.0050, 0.007, 0.0815), (0, 0.0115, 0.0850), (0.0050, 0.007, 0.0815)], 0.0013, 6), head_)
    cap = head_ @ shift(0, 0.071, -0.024) @ rot('x', -10)              # a clerk's cap, green, a tassel to it
    room.add('customs-coat', lathe([(0.046, 0.0), (0.050, 0.002), (0.049, 0.026), (0.044, 0.034), (0, 0.037)], 28), cap, tone=0.8)
    room.add('gilt', [lathe([(0.0495, 0.003), (0.0510, 0.006), (0.0495, 0.009)], 28), geo(ball(0.0035, (0, 0.038, 0), 1)), tube([(0, 0.038, 0), (0.030, 0.040, 0.018), (0.050, 0.030, 0.026), (0.052, 0.004, 0.027)], 0.0011, 5), geo(lathe([(0, -0.020), (0.0045, -0.019), (0.0030, 0.0), (0, 0.003)], 8)).xf(shift(0.052, 0.004, 0.027))], cap)


kit.fabric('watch-wall', 'watch-floor', 'watch-vault', 'watch-view')
(kit.by_day if DAY else kit.by_night)(SKY, DOOR)
desk()
letter()
stamp()
pegs()
builds()
crates()
rights()
lantern()
by_the_door()
magistrate()
if DAY:
    stool()
else:
    clerk()
kit.lamps(SKY, 3.6 if DAY else 15)
room.write(FOLDER)
