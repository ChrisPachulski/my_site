# The post's inside (rooms.py 'post'), the dovecote at the end of the street: the room of the post "Every Workspace Is a Spaceship". A shaft as high as the
# building, its walls full of nests that go up out of sight; in thirty-two of the lowest a little ship is berthed, nose out. Facing the door, over the desk, a
# gilded one with a white dove on its bow and a red lamp over her: she has a question. Rung for, she comes down to her perch, the question unrolls behind
# her, and it is answered in two presses, never in one. On the north wall five perches, a machine's each; in the corner a planet with its moons; along the
# south wall the counter, its rack of letters, and the scales a rebuilt ship is weighed on. By Office hours the sun comes in at the cap; after hours the
# spire over it goes up to its violet lantern, and bats and small dragons have the upper nests.
#
#   blender --background --python post.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the ground; src/world/village/interiors/plan.js has the same stands as solids. The door is to the
# east: X1 is the front, X0 the back wall. What is written, the lamps that say how a machine is, and the flames are the site's (post.js).
import math
import os
import sys

import bmesh  # noqa: F401
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
if 'night' in sys.argv:                                       # its light map is a step smaller: the bats and dragons use what that saves
    os.environ.setdefault('ROOM_MAP', '896')
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, geo, lathe, loft, place, prism, rot, shift, tube, turn      # noqa: E402
from interiors import postbirds as birds                      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import bowl, ring, sheet, strip         # noqa: E402
from interiors.things import fitted, turned                   # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['post']
X0, X1, Z0, Z1 = PLAN['room']
DOOR, LOFT = PLAN['door'], PLAN['loft'][MODE]
MID, HALF, SPRING = DOOR['mid'], DOOR['w'] / 2, DOOR['spring']
CX, CZ, IN = (X0 + X1) / 2, (Z0 + Z1) / 2, (X1 - X0) / 2       # the shaft's middle, and half its width
HEAD = 10.35 if DAY else 9.9                                   # the walls' head
FRIEZE = 3.06                                                  # over the painted band the nests begin
SUN = (0.167, 0.872, 0.460)                                    # toward it, src/world/sky.js sunDir(11)
LAMP, SKY, OUT = 0, 1, 2                                       # the light map's three: the ring of lamps; the cap, by day the sun, after hours the violet lantern; the door
FLAMES = []
room = Room('post', MODE)
have = fitted(room, DAY, LAMP)
at = place
WALLS = {'west': at(X0, 0, CZ, 90), 'north': at(CX, 0, Z0, 0), 'south': at(CX, 0, Z1, 180), 'east': at(X1, 0, CZ, 270)}      # x to the right as one faces it, z out into the room


def rng(name):
    return tkit.rng(('post', name))


def spot(M, x=0.0, y=0.0, z=0.0):
    return tuple(float(v) for v in (M @ np.array([x, y, z, 1.0]))[:3])


def ways(M):
    """A frame's middle, its right and its up, as the site's code asks for them to lay writing on."""
    return [*spot(M), *(float(v) for v in M[:3, 0]), *(float(v) for v in M[:3, 1])]


def size(*k):
    return np.diag([*(k * 3 if len(k) == 1 else k), 1.0])


def upright(bm):
    """Turned about y, now about z: what is set on a wall."""
    return geo(turn(bm, 'x', 90))


def framed(M, w, h, mat='gatehouse-walnut', t=0.05, d=0.04, to='still', **k):
    """Four mitred bars round an opening w by h, its middle at M's origin, standing d out of the wall."""
    out, cut = [], min(0.006, 0.18 * t) if t > 0.015 else 0      # a narrower one's bevel is less than a pixel, and glitters
    for s in (-1, 1):
        out.append(prism([(s * w / 2, -h / 2), (s * (w / 2 + t), -h / 2 - t), (s * (w / 2 + t), h / 2 + t), (s * w / 2, h / 2)][::s], 0, d, 'z', bevel=cut))
        out.append(prism([(-w / 2, s * h / 2), (w / 2, s * h / 2), (w / 2 + t, s * (h / 2 + t)), (-w / 2 - t, s * (h / 2 + t))][::s], 0, d, 'z', bevel=cut))
    room.add(mat, out[0::2], M, grain='y', to=to, **k)
    room.add(mat, out[1::2], M, grain='x', to=to, **k)


def fielded(M, w, h, mat='walnut', d=0.018):
    """A drawer's or a door's front: a flat border, a cut round it, and the field raised in the middle."""
    ring_ = lambda q, z: [(-w / 2 + q, -h / 2 + q, z), (w / 2 - q, -h / 2 + q, z), (w / 2 - q, h / 2 - q, z), (-w / 2 + q, h / 2 - q, z)]      # noqa: E731
    e = 0.13 * min(w, h)
    room.add(mat, loft([ring_(0, 0), ring_(0, d), ring_(e, d), ring_(e + 0.011, d - 0.009), ring_(e + 0.018, d - 0.009), ring_(e + 0.046, d + 0.003)]), M, grain='x' if w > h else 'y')


def pull(M, k=1.0):
    """A ring that hangs from a rose."""
    room.add('bronze', [upright(lathe([(0, 0), (0.026, 0), (0.026, 0.003), (0.017, 0.006), (0.010, 0.018), (0, 0.021)], 8)), geo(turn(ring(0.024, 0.0036, 12, 3), 'x', 84)).xf(shift(0, -0.022, 0.016))], M @ size(k))


# -- the shaft

def rows():
    """The nests' rows: (how high, how large). Each stands a little nearer the last and is a little smaller, so the shaft goes up further than it does."""
    y, step, k, out = 3.30, 0.60, 1.0, []
    while y < HEAD - 0.62:
        out.append((y, k))
        y, step, k = y + step, step * 0.965, k * 0.975
    return out


ROWS = rows()
WIDE, SPR = 0.140, 0.200                                       # a nest's mouth: half its width, and where its arch springs


def across(j):
    return [0.0, -0.8, 0.8, -1.6, 1.6] if j % 2 == 0 else [-0.4, 0.4, -1.2, 1.2, -2.0, 2.0]


def mouth(u, y, k, n=7, grow=1.0):
    w = WIDE * k * grow
    return [(u - w, y), (u + w, y)] + [(u + w * math.cos(a), y + SPR * k + w * math.sin(a)) for a in np.linspace(0, math.pi, n)]


def hers(wall, j, u):
    """The one nest that is the waiting dove's: her ship stands before it."""
    return wall == 'west' and j == 0 and u == 0.0


def nests():
    """(wall, row, u, y, size) of every one."""
    return [(w, j, u, y, k) for w in WALLS for j, (y, k) in enumerate(ROWS) for u in across(j)]


def fabric():
    room.add('postfloor', block(X0, X1 + 0.02, -0.05, 0.0, Z0, Z1, bevel=0), mapped=True, only=[(0, 1, 0)])
    arch = [(HALF * math.cos(a), SPRING + HALF * math.sin(a)) for a in np.linspace(0, math.pi, 21)]
    for name, F in WALLS.items():
        put = lambda outline, holes: room.add('postwall', sheet(outline, holes, lambda u, v: (u, v, 0.0), (0, 0, 1)), F, mapped=True)      # noqa: E731
        if name == 'east':
            put([(-IN, 0), (-HALF, 0), (-HALF, SPRING), *arch[::-1][1:-1], (HALF, SPRING), (HALF, 0), (IN, 0), (IN, FRIEZE), (-IN, FRIEZE)], [])
        else:
            put([(-IN, 0), (IN, 0), (IN, FRIEZE), (-IN, FRIEZE)], [])
        edges = [FRIEZE] + [y - 0.09 for y, _ in ROWS[1:]] + [HEAD]
        for j, (y, k) in enumerate(ROWS):
            put([(-IN, edges[j]), (IN, edges[j]), (IN, edges[j + 1]), (-IN, edges[j + 1])], [mouth(u, y, k, 7 if j < 4 else 5 if j < 7 else 4) for u in across(j)])
    r = rng('nests')
    for name, j, u, y, k in nests():
        F, n = WALLS[name], 7 if j < 4 else 5 if j < 7 else 4
        front, back = mouth(u, y, k, n), mouth(u, y + 0.012, k, n, 0.84)
        deep = -0.27 * k
        A, B = [(a, b, 0.0) for a, b in front], [(a, b, deep) for a, b in back]
        inner = strip(A[1:] + A[:1], B[1:] + B[:1], (u, y + 0.17 * k, deep / 2))      # it has no floor: nobody stands so high
        room.add('limewash', tkit.merge([inner, tkit.Geo(np.array(B), np.arange(len(B)), np.array([len(B)]))]), F, tone=0.3 + 0.4 * r.random())
        if hers(name, j, u):
            continue
        w, out = (0.155 + 0.030 * r.random()) * k, (0.088 + 0.030 * r.random()) * k      # what a bird lands on: a brick let into the wall by eye, worn round at its front
        lip = [(0.0, -0.048), (out, -0.034), (out, -0.008), (out - 0.010, 0.0), (0.0, 0.002)] if j < 3 else [(0.0, -0.044), (out, -0.036), (out, 0.0), (0.0, 0.002)]
        room.add('postclay', prism([(z, v) for z, v in lip], u - w, u + w, 'x', bevel=0), F @ shift(u, y, 0) @ rot('z', 5.0 * (r.random() - 0.5)) @ rot('y', 7.0 * (r.random() - 0.5)) @ shift(-u, 0, 0), only=None)
        if j < 1 and not (name == 'east' and abs(u) < 1.0):      # and round the lowest, which one can see into, a rolled lip of clay
            path = [(a, b, 0.004) for a, b in mouth(u, y, k, 7, 1.07)[1:]] + [(u - WIDE * k * 1.07, y, 0.004)]
            room.add('postclay', tube(path, 0.018, 3, caps=False), F, soft=True)
    for F in WALLS.values():                                    # a cut-stone string under the nests, and one at the walls' head
        room.add('stone', geo(loft([[(x, FRIEZE - 0.03 + y, z) for z, y in ((0, 0), (0.030, 0.0), (0.050, 0.022), (0.078, 0.032), (0.078, 0.070), (0.058, 0.082), (0, 0.090))] for x in (-IN, 0.0, IN)])), F, dice=0.9, grain='x')
        room.add('stone', geo(loft([[(x, HEAD - 0.16 + y, z) for z, y in ((0, 0), (0.06, 0.05), (0.13, 0.10), (0.13, 0.17), (0, 0.17))] for x in (-IN, 0.0, IN)])), F, dice=1.3, grain='x')
    for name, spans in (('west', ((-IN, IN),)), ('north', ((-IN, IN),)), ('south', ((-IN, IN),)), ('east', ((-IN, -HALF - 0.16), (HALF + 0.16, IN)))):
        for a, b in spans:
            room.add('stone', geo(loft([[(x, y, z) for z, y in ((0, 0), (0.035, 0.0), (0.035, 0.11), (0.018, 0.135), (0, 0.14))] for x in (a, b)])), WALLS[name], dice=1.0, grain='x')
    E = WALLS['east']                                           # the door's own stone, from inside
    for s in (-1, 1):
        room.add('stone', [block(*sorted((s * (HALF - 0.004), s * (HALF + 0.15))), y, y + 0.41, -0.02, 0.026 + 0.006 * r.random(), bevel=0.008) for y in (0.0, 0.42, 0.84, 1.26)], E, dice=0.5)
    n = 13
    for k in range(n):
        t0, t1, key = math.pi * (k + 0.012) / n, math.pi * (k + 0.988) / n, k == n // 2
        rings = [[(q * math.cos(t), SPRING + q * math.sin(t), z) for q, z in ((HALF - 0.004, -0.02), (HALF - 0.004, 0.030), (HALF + (0.20 if key else 0.15), 0.030), (HALF + (0.20 if key else 0.15), -0.02))] for t in (t0, t1)]
        room.add('stone', tkit.bev(loft(rings), 0.007), E, dice=0.5)
    room.outside = [(X1 + 0.5, 1.6, MID), (X1 + 1.4, 1.6, MID + 0.4), (X1 + 2.4, 1.6, MID - 0.5)]
    room.area(OUT, (X1 - 0.07, 1.35, MID), (X1 - 3.0, 0.7, MID), 2.3, 2.3, 190 if DAY else 60)
    if DAY:
        cap()
    else:
        spire()


def slope(y0, h0, y1, h1, mat, dice=None):
    """The four sides of a roof from half a width of h0 at y0 to h1 at y1, looking in and down."""
    for yaw in (0, 90, 180, 270):
        g = tkit.Geo(np.array([(-h0, y0, h0), (h0, y0, h0), (h1, y1, h1), (-h1, y1, h1)], dtype=float), np.array([3, 2, 1, 0]), np.array([4]))
        room.add(mat, g, at(CX, 0, CZ, yaw), dice=dice, only=None, grain='x')


def cap():
    """By day: rafters and boards up to a louvred cap, and the sky in it."""
    y0, y1, top, c = HEAD, 11.30, 11.58, 0.66
    slope(y0, IN + 0.02, y1, c, 'boards', 0.8)
    for yaw in (0, 90, 180, 270):
        F = at(CX, 0, CZ, yaw)
        for u in (-1.75, -0.875, 0.0, 0.875, 1.75):              # each rafter as far up as the hip lets it
            h = max(c, abs(u))
            yy = y0 + (y1 - y0) * (IN - h) / (IN - c)
            room.add('oakdark', tube([(u, y0 - 0.02, IN - 0.05), (u, yy - 0.05, h - 0.02)], 0.058, 4), F, grain='y')
        room.add('oakdark', tube([(IN - 0.05, y0 - 0.02, IN - 0.05), (c, y1 - 0.06, c)], 0.075, 5), F, grain='y')
        room.add('oakdark', block(-c - 0.05, c + 0.05, y1 - 0.10, y1 + 0.02, c - 0.05, c + 0.06, bevel=0.008), F, grain='x')
        room.add('oakdark', block(-1.62, 1.62, 10.74, 10.84, 1.54, 1.63, bevel=0), F, grain='x')
        room.add('oak', [prism([(c - 0.02, y1 + 0.02 + 0.075 * k), (c - 0.11, y1 + 0.075 + 0.075 * k), (c - 0.10, y1 + 0.087 + 0.075 * k), (c - 0.01, y1 + 0.032 + 0.075 * k)], -c, c, 'x') for k in range(3)], F, grain='x')
    room.add('sky', block(CX - 0.7, CX + 0.7, top, top + 0.01, CZ - 0.7, CZ + 0.7, bevel=0), only=[(0, -1, 0)], ghost=True)
    room.sun(SKY, SUN, 26.0, 0.7)
    room.area(SKY, (CX, top - 0.05, CZ), (CX, 0, CZ), 1.2, 1.2, 420)
    room.area(SKY, (CX, top - 0.05, CZ), (CX, 0, CZ), 1.1, 1.1, 270, spread=22.0)      # and down the middle of the shaft, on to the round floor
    room.point(SKY, (CX, 9.7, CZ), 360, 0.5)
    # (the last is what comes back up off the walls on to the rafters)
    for a, b, p, q in ((-9, -c, -9, 9), (c, 9, -9, 9), (-c, c, -9, -c), (-c, c, c, 9)):
        room.shade(block(CX + a, CX + b, top + 0.02, top + 0.05, CZ + p, CZ + q, bevel=0))
    for yaw in (0, 90, 180, 270):                                # and no sun through the backs of the walls
        room.shade(geo(block(-9, 9, -0.2, top + 0.05, IN + 0.5, IN + 0.6, bevel=0)).xf(at(CX, 0, CZ, yaw)))


def spire():
    """After hours: the timber spire from within, hoop over hoop, and the violet lantern at its end."""
    prof = [(9.9, IN + 0.02), (12.1, 1.72), (15.2, 0.74), (16.05, 0.70)]
    wide = lambda y: float(np.interp(y, *zip(*prof)))            # noqa: E731
    for (a, h0), (b, h1) in zip(prof, prof[1:]):
        slope(a, h0, b, h1, 'boards', 0.9)
    for yaw in (0, 90, 180, 270):
        F = at(CX, 0, CZ, yaw)
        room.add('oakdark', tube([(h - 0.04, y, h - 0.04) for y, h in prof], [0.085, 0.075, 0.055, 0.05], 5), F, grain='y')
        for u in (-0.62, 0.0, 0.62):
            room.add('oakdark', tube([(u * wide(y), y, wide(y) - 0.03) for y in (9.9, 12.1, 15.2)], [0.06, 0.052, 0.036], 4), F, grain='y')
        for y in (10.75, 11.65, 12.55, 13.4, 14.2, 14.95, 15.6):
            h = wide(y)
            room.add('oakdark', block(-h, h, y - 0.05, y + 0.05, h - 0.15, h - 0.03, bevel=0), F, grain='x')
    room.add('postglow', block(CX - 0.72, CX + 0.72, 16.04, 16.05, CZ - 0.72, CZ + 0.72, bevel=0), only=[(0, -1, 0)], ghost=True, tone=0.95)
    # The lantern itself, on its chain: eight panes in iron, a cap, a drop under it.
    L, n = at(CX, 11.0, CZ) @ size(1.45), 8
    room.spot('lantern', spot(L))
    turnt = [(TAU * (k + 0.5) / n) for k in range(n)]
    room.add('postglow', geo(lathe([(0, -0.44), (0.27, -0.44), (0.40, 0.36), (0.22, 0.52), (0, 0.52)], n)).xf(rot('y', 22.5)), L, ghost=True, tone=0.99)
    room.add('iron', [tube([(0.10 * math.cos(a), -0.60, 0.10 * math.sin(a)), (0.285 * math.cos(a), -0.45, 0.285 * math.sin(a)), (0.42 * math.cos(a), 0.36, 0.42 * math.sin(a)), (0.23 * math.cos(a), 0.54, 0.23 * math.sin(a)), (0.05, 0.72, 0.0)], 0.017, 5) for a in turnt], L)
    room.add('iron', [geo(lathe([(q - 0.02, h - 0.018), (q + 0.02, h - 0.018), (q + 0.02, h + 0.018), (q - 0.02, h + 0.018), (q - 0.02, h - 0.018)], n)).xf(rot('y', 22.5)) for q, h in ((0.285, -0.45), (0.355, -0.04), (0.425, 0.36), (0.235, 0.53))], L)
    room.add('iron', [lathe([(0, -0.78), (0.016, -0.74), (0.036, -0.69), (0.018, -0.64), (0.11, -0.60), (0.11, -0.58), (0, -0.58)], 14), tube([(0, 0.70, 0), (0, 3.4, 0)], 0.010, 5)], L)
    for a in np.linspace(0, TAU, 5)[:-1]:                         # lit from round the lantern, so that its own ribs throw no wedge
        room.point(SKY, (CX + 0.74 * math.cos(a), 10.8, CZ + 0.74 * math.sin(a)), 230, 0.25)
    room.area(SKY, (CX, 15.95, CZ), (CX, 0, CZ), 1.2, 1.2, 240)


def berths():
    """Thirty-two of the lowest nests hold a ship, its bow out over the landing brick; hers is the gilded one."""
    r = rng('berths')
    low = [n for n in nests() if n[1] < 3 and not (n[0] == 'east' and abs(n[2]) == 1.2) and not hers(*n[:3]) and not (n[0] == 'east' and n[1] == 0 and n[2] == 0.0)]
    r.shuffle(low)
    held = sorted(low[:31], key=lambda n: (n[0], n[1], n[2]))
    for i, (name, j, u, y, k) in enumerate(held):
        A = WALLS[name] @ at(u, y + 0.004, 0.0, 8 * (r.random() - 0.5)) @ size(0.98 * k)
        ship(A, (0.06 + 0.2 * (i % 5)), near=j < 1)
    return held


BOW = [(-0.12, 0.092, 0.020, 0.112), (0.02, 0.096, 0.016, 0.112), (0.11, 0.082, 0.020, 0.120), (0.18, 0.050, 0.036, 0.138), (0.232, 0.010, 0.070, 0.162)]
WHOLE = [(-0.226, 0.008, 0.092, 0.172), (-0.192, 0.044, 0.050, 0.146), (-0.125, 0.080, 0.024, 0.122), (-0.03, 0.097, 0.015, 0.111), (0.07, 0.090, 0.017, 0.114), (0.14, 0.069, 0.026, 0.126), (0.198, 0.036, 0.047, 0.147), (0.234, 0.008, 0.074, 0.165)]


def strakes(prof):
    """Where a corner is on a hull: its boards run from stem to stern and narrow with it, five to a side; the deck's run straight."""
    zs, ws, los, his = (np.array(c) for c in zip(*prof))

    def lay(P):
        x, y, z = P.T
        w, lo, hi = (np.interp(z, zs, c) for c in (ws, los, his))
        up = np.clip((y - lo) / (hi - lo), 0, 1)
        round_ = np.interp(up, (0.0, 0.14, 0.55, 1.0), (0.0, 0.40, 0.72, 1.0))
        deck = (up.reshape(-1, 3).min(axis=1) > 0.86).repeat(3)
        return np.stack([z + 3.0, np.where(deck, x + 5.0, 4.2 + 0.105 * round_)], axis=1)
    return lay


def ship(M, tone, near=True, to='still', mat='posthull', whole=False, **more):
    """A little ship, nose out along +z: planked sides, a deck, a stem that curls over. 0.19 across the beam. whole: a stern too, a rail that
    stands round a sunk deck, a house on it, a mast with its sail furled."""
    prof = WHOLE if whole else BOW
    d = 0.013 if whole else 0.0
    cut = lambda w, lo, hi: [(-w, hi), (-0.97 * w, lo + 0.55 * (hi - lo)), (-0.62 * w, lo + 0.14 * (hi - lo)), (0.0, lo), (0.62 * w, lo + 0.14 * (hi - lo)), (0.97 * w, lo + 0.55 * (hi - lo)), (w, hi)] + ([(0.90 * w, hi), (0.88 * w, hi - d), (-0.88 * w, hi - d), (-0.90 * w, hi)] if whole else [])      # noqa: E731
    room.add(mat, loft([[(x, y, z) for x, y in cut(w, lo, hi)] for z, w, lo, hi in prof]), M, tone=tone, to=to, lay=strakes(prof), **more)
    side = [(w + 0.002, hi, z) for z, w, _, hi in prof]
    trim = [(-x, y, z) for x, y, z in side] + side[::-1] if whole else [(-x, y, z) for x, y, z in side[1:]] + side[1:][::-1]
    if near or whole:
        room.add('gilt', tube(trim, 0.0055, 4), M, to=to, **more)
    stem = [(0, 0.078, 0.226), (0, 0.150, 0.250), (0, 0.205, 0.246), (0, 0.222, 0.222), (0, 0.206, 0.206)]
    room.add('gilt', tube(tkit.kit.spline(stem, 2) if near else stem, 0.0085, 5 if near else 3), M, to=to, **more)
    if whole:
        room.add('gilt', [tube(tkit.kit.spline([(0, 0.088, -0.222), (0, 0.170, -0.246), (0, 0.232, -0.232), (0, 0.240, -0.196)], 2), [0.0085, 0.0085, 0.0085, 0.008, 0.0075, 0.007, 0.006], 5), tube([(0, lo - 0.003, z) for z, _, lo, _ in prof], 0.0065, 4)], M, to=to, **more)
        room.add('walnut', [block(-0.040, 0.040, 0.095, 0.150, -0.140, -0.060, bevel=0.003), prism([(-0.050, 0.148), (0.050, 0.148), (0.0, 0.178)], -0.150, -0.050, 'z', bevel=0)], M, to=to, grain='z', **more)
        room.add('deal', [tube([(0, 0.10, 0.045), (0, 0.330, 0.035)], [0.0075, 0.0045], 6), tube([(-0.105, 0.285, 0.048), (0.105, 0.285, 0.048)], 0.0045, 5)], M, to=to, **more)
        room.add('cloth', tube([(-0.095, 0.272, 0.052), (-0.05, 0.268, 0.054), (0.0, 0.272, 0.052), (0.05, 0.268, 0.054), (0.095, 0.272, 0.052)], [0.007, 0.015, 0.010, 0.015, 0.007], 7), M, to=to, soft=True, **more)


MANY, HOMES = (12, 44) if DAY else (9, 30)                      # how many nests somebody sits in, and how many are kept as homes


def flock():
    """Who lives in it. By day doves; after hours bats under the landing bricks and small dragons on them."""
    r = rng('flock')
    free = [n for n in nests() if 0 < n[1] < 5 and not (n[0] == 'east' and abs(n[2]) == 1.2) and (n[0], n[1], n[2]) not in {h[:3] for h in HELD}]
    r.shuffle(free)
    for i, (name, j, u, y, k) in enumerate(free[:MANY]):
        side = r.choice((-1, 1))
        A = WALLS[name] @ at(u + 0.03 * side, y + 0.004, 0.055 * k, r.uniform(-60, 60))
        if DAY:
            birds.dove(room, A @ size(0.92 * (0.9 + 0.1 * k)), 1 if r.random() < 0.4 else 0, coat=r.choice((0, 0, 1, 2)), fine=False)
        elif i % 6 == 0:
            birds.wyrmling(room, A @ size(0.9), coat=i)
        elif i % 3 < 2:
            birds.dove(room, A @ size(0.92), 1, coat=r.choice((0, 1, 2)), fine=False)
        else:
            birds.bat(room, WALLS[name] @ at(u, y - 0.05, 0.075 * k, r.uniform(-25, 25)))
    shut = [n for n in nests() if n[0] == 'east' and n[1] in (1, 3) and abs(n[2]) == 1.2]      # the arch's own edge runs up through the wall behind these
    rest = [n for n in nests() if n not in shut and n[1] < 6 and (n[0], n[1], n[2]) not in {h[:3] for h in HELD} and not hers(*n[:3]) and n not in free[:MANY]]
    r.shuffle(rest)
    rest = [q for k in range(4) for q in (shut[k], *rest[5 * k:5 * k + 5])] + rest[20:]      # shut ones stand where a shutter is hung, and closed
    for i, (name, j, u, y, k) in enumerate(rest[:HOMES]):                                    # no two homes kept alike: a shutter, straw, a clutch of eggs
        F = WALLS[name] @ at(u, y, 0) @ size(k)
        if i % 3 == 0:
            swing = r.uniform(18, 100) if i % 2 else 0.0
            room.add('posthull', tkit.geo(prism([(0.004, 0.0), (0.268, 0.0), *[(0.136 + 0.132 * math.cos(a), 0.196 + 0.132 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]], -0.010, 0.010, 'z', bevel=0)), F @ at(-0.136, 0.004, 0.012, -swing), tone=0.06 + 0.2 * r.randrange(4), grain='x')
        else:
            for _ in range(4):
                a = r.uniform(-50, 50)
                room.add('straw', tube([(0, 0.0, -0.10), (0.02, 0.012, 0.0), (0.03, -0.01, 0.075), (0.035, -0.05 - 0.05 * r.random(), 0.115)], 0.0032, 3, caps=False), F @ at(r.uniform(-0.08, 0.08), 0.012 + 0.02 * r.random(), 0.0, a))
            if i % 3 == 1:
                room.add('postplume', [geo(ball(0.024, (dx, 0.030, dz), 1, (0.85, 0.85, 1.15))) for dx, dz in ((-0.03, -0.01), (0.032, 0.005), (0.0, 0.035))], F, tone=0.02)
    if not DAY:                                                  # somebody is up, here and there
        lit = [n for n in nests() if n[1] > 0 and (n[0], n[1], n[2]) not in {h[:3] for h in HELD} and n not in free[:MANY] and n not in rest[:HOMES]]
        r.shuffle(lit)
        for name, j, u, y, k in lit[:30]:
            pane = mouth(u, y + 0.004, k, 7, 0.97)
            room.add('postglow', tkit.Geo(np.array([(a, b, -0.030) for a, b in pane]), np.arange(len(pane)), np.array([len(pane)])), WALLS[name], ghost=True, tone=r.choice((0.1, 0.2, 0.3, 0.4)))
            room.point(LAMP, spot(WALLS[name], u, y + 0.16 * k, 0.07), 0.55 * k, 0.05)


# -- what faces the door

W = WALLS['west']
KEYS = (-0.58, 0.0, 0.58)                                      # the three answers, left to right


def desk():
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, W @ M, **k)
    put('walnut', block(-0.95, 0.95, 0.955, 1.0, 0.0, 0.58, bevel=0.012), grain='x', dice=0.4)
    put('walnut', geo(loft([[(x, y, z) for z, y in ((0.40, 0.88), (0.52, 0.88), (0.545, 0.905), (0.555, 0.955), (0.40, 0.955))] for x in (-0.93, 0.93)])), grain='x', dice=0.5)
    put('walnutdark', block(-0.90, 0.90, 0.12, 0.90, 0.0, 0.42, bevel=0), dice=0.4)
    put('walnut', block(-0.94, 0.94, 0.0, 0.12, 0.0, 0.50, bevel=0.012), grain='x', dice=0.5)
    for x in (-0.87, -0.29, 0.29, 0.87):
        put('walnut', turned(0.76, 0.042, 11), shift(x, 0.12, 0.46))
    for x in KEYS:
        fielded(W @ shift(x, 0.525, 0.42), 0.42, 0.56)
        framed(W @ shift(x, 0.525, 0.42), 0.43, 0.57, 'walnut', 0.030, 0.026)
        pull(W @ shift(x + (0.135 if x else -0.135), 0.555, 0.436))
    # the three answers: tablets of ivory in gilt, each on its own hinge in a slot of brass
    for i, u in enumerate(KEYS):
        K = W @ shift(u, 1.012, 0.43)
        room.pivot('key%d' % i, spot(K))
        put('bronze', [block(u - 0.225, u + 0.225, 0.998, 1.016, 0.405, 0.462, bevel=0.004), *[geo(ball(0.0075, (u + s * 0.205, 1.018, 0.434), 1, (1, 0.6, 1))) for s in (-1, 1)]], grain='x')
        T = K @ rot('x', -24)
        room.add('tenementenamel', block(-0.195, 0.195, 0.012, 0.202, -0.009, 0.004, bevel=0.003), T, to='key%d' % i, dice=0.2)
        framed(T @ shift(0, 0.107, -0.010), 0.386, 0.186, 'gilt', 0.013, 0.021, to='key%d' % i)
        room.add('bronze', geo(tube([(0, 0.215, 0), (0, 0.232, 0), (0, 0.240, 0.004)], [0.007, 0.006, 0.011], 8)), T, to='key%d' % i)
        room.add('bronze', [tube([(s * 0.11, -0.075, -0.003), (s * 0.11, 0.016, -0.003)], 0.0055, 6, caps=False) for s in (-1, 1)], T, to='key%d' % i, lit_at=(0, 0.075, 0), soft=True)      # and what it stands up on
        room.spot('key%d' % i, ways(T @ shift(0, 0.107, 0.0055)))
    # her perch
    put('bronze', lathe([(0, 0), (0.105, 0.0), (0.110, 0.010), (0.075, 0.022), (0.030, 0.034), (0.017, 0.060), (0.023, 0.085), (0.015, 0.100), (0.013, 0.22), (0.021, 0.235), (0.013, 0.250), (0.013, 0.330), (0, 0.332)], 18), shift(0, 1.0, 0.20))
    put('oak', geo(turn(lathe([(0, -0.19), (0.013, -0.187), (0.016, -0.15), (0.0135, 0.0), (0.016, 0.15), (0.013, 0.187), (0, 0.19)], 12), 'z', 90)), shift(0, 1.338, 0.20), grain='x')
    room.spot('perch', spot(W, 0, 1.353, 0.20))
    # an inkstand, a stub of wax, a pen: what is left out on it
    put('tenementblue', lathe([(0, 0), (0.030, 0), (0.034, 0.006), (0.034, 0.030), (0.016, 0.045), (0.019, 0.052), (0.013, 0.052), (0.012, 0.040), (0, 0.038)], 20), shift(-0.868, 1.0, 0.42))
    put('postplume', birds.quill(), shift(-0.868, 1.040, 0.42) @ rot('y', 35) @ rot('x', 24))
    have.candle(W @ shift(0.870, 1.0, 0.43), LAMP)
    # over it the roll the question is written on: a rod on two brackets, the sheet, a batten at its foot
    room.pivot('roll', spot(W, 0, 2.70, 0.075))
    B = W @ shift(0, 2.70, 0.075)
    bent = lambda x: 0.022 * max(0.0, (abs(x) - 0.655) / 0.063) ** 1.6      # noqa: E731      (its edges have been rolled so long that they lean out)
    strip_ = lambda xs: loft([[(x, y, bent(x) + z) for y, z in ((-0.90, -0.0015), (0.0, -0.0015), (0.0, 0.0015), (-0.90, 0.0015))] for x in xs])      # noqa: E731
    room.add('paper', strip_((-0.682, -0.668, -0.655, 0.0, 0.655, 0.668, 0.682)), B, to='roll', lit_at=(0.9, 0, 0))
    room.add('cloth', [strip_((s * 0.682, s * 0.700, s * 0.718)[::s]) for s in (-1, 1)], B, to='roll', lit_at=(0.9, 0, 0))
    put('paper', geo(turn(lathe([(0.020, -0.70), (0.036, -0.70), (0.0375, -0.35), (0.036, 0.0), (0.0375, 0.35), (0.036, 0.70), (0.020, 0.70)], 18), 'z', 90)), shift(0, 2.725, 0.075), grain='x', soft=True)      # and the rest of the roll is still on its rod
    put('cloth', [geo(turn(lathe([(0.0365, s * 0.690 - 0.012), (0.0385, s * 0.690 - 0.012), (0.0385, s * 0.690 + 0.011), (0.0365, s * 0.690 + 0.011)], 18), 'z', 90)) for s in (-1, 1)], shift(0, 2.725, 0.075))
    room.spot('question', ways(B @ shift(0, -0.45, 0.004)))
    room.pivot('batten', spot(W, 0, 1.80, 0.075))
    room.add('walnut', geo(turn(lathe([(0, -0.74), (0.016, -0.74), (0.020, -0.72), (0.014, -0.70), (0.014, 0.70), (0.020, 0.72), (0.016, 0.74), (0, 0.74)], 12), 'z', 90)), W @ shift(0, 1.80, 0.075), to='batten', grain='x', lit_at=(0.9, 0, 0))
    room.add('gilt', [geo(ball(0.026, (s * 0.755, 1.80, 0.075), 2)) for s in (-1, 1)], W, to='batten', lit_at=(0.9, 0, 0))
    put('walnut', geo(turn(lathe([(0, -0.80), (0.028, -0.80), (0.030, -0.76), (0.024, -0.74), (0.024, 0.74), (0.030, 0.76), (0.028, 0.80), (0, 0.80)], 18), 'z', 90)), shift(0, 2.725, 0.075), grain='x')
    put('gilt', [geo(ball(0.036, (s * 0.825, 2.725, 0.075), 2)) for s in (-1, 1)])
    put('bronze', [prism([(0.0, 2.64), (0.055, 2.690), (0.105, 2.700), (0.105, 2.716), (0.05, 2.712), (0.0, 2.80)][::-1], s * 0.765 - 0.010, s * 0.765 + 0.010, 'x', bevel=0.003) for s in (-1, 1)])


LAIN = at(0, 3.24, 0.32, 62)                                   # her ship: how high, how far out of the wall, and how far it is turned along it


def birds_home():
    """Where she sits, at the bow: x, y, z on the west wall."""
    return tuple((LAIN @ np.array([0, 0.158 * 2.35, 0.172 * 2.35, 1.0]))[:3])


def berth():
    """Hers: a ship larger than the rest, gilt at the bow, side on to the door in a cradle; a lamp over it that is red while she waits."""
    ship(W @ LAIN @ size(2.35), 0.86, whole=True)
    for z in (-0.24, 0.24):                                      # two chocks cut to her sides, on two beams that lie on the string course
        room.add('oakdark', prism([(-0.15, -0.025), (0.15, -0.025), (0.15, 0.100), (0.115, 0.108), (0.075, 0.040), (0.0, 0.026), (-0.075, 0.040), (-0.115, 0.108), (-0.15, 0.100)], z - 0.024, z + 0.024, 'z', bevel=0.003), W @ LAIN, grain='x')
    for s, far in ((-1, 0.44), (1, 0.60)):
        room.add('oakdark', prism([(0.0, 3.155), (far - 0.055, 3.155), (far, 3.180), (far, 3.215), (0.0, 3.215)], s * 0.212 - 0.027, s * 0.212 + 0.027, 'x', bevel=0.005), W, grain='z')
        room.add('gilt', geo(ball(0.017, (s * 0.212, 3.186, far + 0.003), 1)), W)
    room.add('postclay', tube([(a, b, 0.006) for a, b in mouth(0, ROWS[0][0], 1.0, 13, 1.35)[1:]] + [(-WIDE * 1.35, ROWS[0][0], 0.006)], 0.024, 7, caps=False), W)
    x, y, z = birds_home()
    room.spot('home', spot(W, x, y, z))
    room.add('gilt', geo(turn(lathe([(0, -0.115), (0.010, -0.112), (0.013, 0.0), (0.010, 0.112), (0, 0.115)], 9), 'z', 90)), W @ LAIN @ shift(0, 0.158 * 2.35 - 0.012, 0.172 * 2.35 + 0.01), grain='x')
    room.add('iron', tube([(x, 4.36, 0.0), (x, 4.43, 0.14), (x, 4.43, z - 0.08), (x, 4.36, z)], 0.011, 7), W)
    room.add('iron', upright(lathe([(0, 0), (0.05, 0), (0.045, 0.012), (0, 0.016)], 16)), W @ shift(x, 4.36, 0))
    room.add('bronze', lathe([(0.082, -0.012), (0.090, 0.0), (0.074, 0.024), (0.030, 0.052), (0.014, 0.062), (0.018, 0.078), (0, 0.086)], 24), W @ shift(x, 4.255, z))
    room.spot('waiting', spot(W, x, 4.245, z))


def dove_herself():
    """The one that waits: her body, her wings folded, and each wing spread, for the site to fly. All stand at the ship's bow, where they are baked."""
    H = W @ at(*np.array(birds_home()), 0)
    room.pivot('dove', spot(H))
    birds.dove(room, H @ size(1.12), 0, coat=0, fine=2, to='dove')
    room.pivot('folded', spot(H))
    birds.folded(room, H @ size(1.12), to='folded')
    for s, name in ((1, 'wingl'), (-1, 'wingr')):
        S = H @ size(1.12) @ shift(s * 0.040, 0.142, 0.020)
        room.pivot(name, spot(S))
        room.add('postplume', birds.wing(s), S, to=name, lit_at=(0.5, 0.2, 0))


def bell():
    """By the desk, on a scrolled arm: rung by a cord."""
    B = W @ shift(1.24, 0, 0)
    room.add('iron', [tube(tkit.kit.spline([(0, 1.92, 0.0), (0, 2.13, 0.02), (0, 2.20, 0.12), (0, 2.16, 0.20)], 4), 0.010, 7), tube(tkit.kit.spline([(0, 1.98, 0.012), (0, 2.02, 0.09), (0, 2.09, 0.10), (0, 2.09, 0.05), (0, 2.06, 0.05)], 3), 0.006, 6)], B)
    room.add('iron', block(-0.030, 0.030, 1.88, 2.16, 0, 0.012, bevel=0.004), B)
    room.pivot('bell', spot(B, 0, 2.155, 0.20))
    room.add('bronze', lathe([(0.0, 0.0), (0.012, -0.002), (0.014, -0.020), (0.036, -0.032), (0.046, -0.060), (0.052, -0.110), (0.070, -0.146), (0.082, -0.160), (0.078, -0.164), (0.062, -0.148), (0.044, -0.110), (0.036, -0.060), (0, -0.045)], 18), B @ shift(0, 2.150, 0.20), to='bell')
    room.add('ironworn', [tube([(0, -0.05, 0), (0, -0.155, 0)], 0.005, 6), geo(ball(0.017, (0, -0.165, 0), 2))], B @ shift(0, 2.150, 0.20), to='bell')
    room.pivot('cord', spot(B, 0, 1.98, 0.20))
    room.add('rope', tube([(0, 1.98, 0.20), (0.004, 1.70, 0.202), (0, 1.42, 0.20)], 0.0065, 7), B, to='cord')
    room.add('cloth', [geo(ball(0.022, (0, 1.41, 0.20), 2)), geo(lathe([(0, 1.40), (0.015, 1.395), (0.020, 1.33), (0.027, 1.27), (0, 1.275)], 14)).xf(shift(0, 0, 0.20))], B, to='cord')
    room.add('walnut', block(-0.10, 0.10, 0.86, 0.90, 0.0, 0.17, bevel=0.008), B, grain='x')      # a bracket shelf under it with a cup of grain
    room.add('walnut', prism([(0.0, 0.64), (0.0, 0.86), (0.14, 0.86), (0.12, 0.80)], -0.016, 0.016, 'x', bevel=0.004), B)
    room.add('clay', bowl(0.060, 0.045, 24), B @ shift(0, 0.90, 0.09))
    room.add('straw', geo(ball(0.044, (0, 0.028, 0), 2, (1, 0.42, 1))), B @ shift(0, 0.90, 0.09))


# -- the north wall: five perches, a machine each

N = at(-9.4, 0, Z0, 0)
BAYS = (-1.04, -0.52, 0.0, 0.52, 1.04)


def bays():
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, N @ M, **k)
    put('gatehouse-walnut', block(-1.34, 1.34, 1.215, 1.265, 0.0, 0.30, bevel=0.010), grain='x', dice=0.4)
    put('gatehouse-walnut', geo(loft([[(x, y, z) for z, y in ((0.0, 1.13), (0.20, 1.13), (0.245, 1.165), (0.265, 1.215), (0.0, 1.215))] for x in (-1.31, 1.31)])), grain='x', dice=0.5)
    for x in (-1.30, -0.78, -0.26, 0.26, 0.78, 1.30):
        put('gatehouse-walnut', prism([(0.0, 0.80), (0.045, 0.86), (0.075, 0.98), (0.19, 1.10), (0.20, 1.13), (0.0, 1.13)][::-1], x - 0.022, x + 0.022, 'x', bevel=0.005))
    put('postchart', block(-1.31, 1.31, 1.30, 2.24, 0.0, 0.018, bevel=0), dice=0.30, grain='x')      # a painted board behind them
    framed(N @ shift(0, 1.77, 0.0), 2.62, 0.94, 'gatehouse-walnut', 0.055, 0.050)
    put('gatehouse-walnut', geo(loft([[(x, y, z) for z, y in ((0.0, 2.30), (0.07, 2.30), (0.10, 2.335), (0.10, 2.36), (0.0, 2.385))] for x in (-1.40, 1.40)])), grain='x')
    room.spot('heading', ways(N @ shift(0, 2.505, 0.020)))
    put('libraryband', block(-1.05, 1.05, 2.40, 2.61, 0.0, 0.016, bevel=0), dice=0.4)
    framed(N @ shift(0, 2.505, 0.0), 2.10, 0.21, 'gilt', 0.018, 0.028)
    for i, x in enumerate(BAYS):
        put('tenementenamel', block(x - 0.225, x + 0.225, 0.885, 1.085, 0.196, 0.212, bevel=0.003), dice=0.25)
        framed(N @ shift(x, 0.985, 0.194), 0.45, 0.20, 'bronze', 0.012, 0.026)
        put('iron', [block(x + s * 0.15 - 0.008, x + s * 0.15 + 0.008, 1.07, 1.14, 0.185, 0.197, bevel=0) for s in (-1, 1)])
        room.spot('plate%d' % i, ways(N @ shift(x, 0.985, 0.2145)))
        put('bronze', lathe([(0, 0), (0.062, 0.0), (0.066, 0.007), (0.040, 0.016), (0.014, 0.028), (0.010, 0.050), (0.010, 0.120), (0, 0.121)], 16), shift(x, 1.265, 0.165))
        put('oak', geo(turn(lathe([(0, -0.115), (0.010, -0.113), (0.0125, -0.09), (0.0105, 0.0), (0.0125, 0.09), (0.010, 0.113), (0, 0.115)], 10), 'z', 90)), shift(x, 1.394, 0.165), grain='x')
        B = N @ at(x, 1.405, 0.165, (-28, 12, -8, 24, 34)[i]) @ size(0.92)
        room.pivot('mach%d' % i, spot(B))
        if DAY or i in (0, 2, 3):
            birds.dove(room, B, 0 if i in (0, 1) else 1, coat=(1, 0, 2, 1, 2)[i], fine=True, to='mach%d' % i)
        else:
            birds.wyrmling(room, B, coat=i, to='mach%d' % i)
        put('bronze', [upright(lathe([(0, 0), (0.046, 0), (0.042, 0.010), (0.016, 0.016), (0.012, 0.055), (0, 0.055)], 14)), tube([(0, 0, 0.05), (0, 0.006, 0.105), (0, -0.018, 0.135)], 0.008, 7)], shift(x, 2.03, 0.018))
        put('bronze', lathe([(0.050, -0.010), (0.056, 0.0), (0.046, 0.015), (0.020, 0.032), (0.010, 0.040), (0, 0.044)], 20), shift(x, 1.975, 0.153))
        room.spot('state%d' % i, spot(N, x, 1.968, 0.153))
    C = N @ shift(1.34, 1.175, 0.13)                              # the crank all five are asked by
    room.pivot('crank', spot(C))
    room.add('bronze', [geo(turn(lathe([(0, 0), (0.030, 0.0), (0.030, 0.014), (0.016, 0.022), (0, 0.026)], 20), 'z', -90)), block(0.014, 0.026, -0.018, 0.150, -0.013, 0.013, bevel=0.004)], C, to='crank')
    room.add('walnut', geo(turn(lathe([(0, 0), (0.012, 0), (0.018, 0.02), (0.019, 0.05), (0.013, 0.075), (0, 0.08)], 14), 'z', -90)).xf(shift(0.022, 0.135, 0)), C, to='crank')


# -- the corner: a space as a sky of its own

O = at(-11.52, 0, 141.06, 0)
MOONS = ((0.150, 0.026, 8.0), (0.205, 0.021, -13.0), (0.262, 0.030, 18.0), (0.320, 0.023, -6.0))      # how far out, how large, how far its way leans


def orrery():
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, O @ M, **k)
    put('verde' if DAY else 'porphyry', lathe([(0, 0), (0.30, 0), (0.30, 0.06), (0.275, 0.075), (0.24, 0.085), (0.24, 0.10), (0, 0.10)], 32), tone=0.5)
    for k in range(3):                                           # three feet that run up into one stem
        A = rot('y', 120 * k + 20)
        put('bronze', geo(tube(tkit.kit.spline([(0.215, 0.10, 0), (0.200, 0.13, 0), (0.110, 0.32, 0), (0.075, 0.52, 0), (0.120, 0.70, 0), (0.190, 0.80, 0)], 2), [0.020, 0.0185, 0.017, 0.0155, 0.014, 0.0135, 0.013, 0.0125, 0.012, 0.0125, 0.014], 7)), A)
        put('bronze', geo(ball(0.026, (0.218, 0.118, 0), 2)), A)
    put('bronze', lathe([(0, 0.44), (0.080, 0.46), (0.088, 0.50), (0.070, 0.53), (0, 0.55)], 24))
    put('walnut', lathe([(0.33, 0.800), (0.385, 0.800), (0.395, 0.815), (0.395, 0.842), (0.380, 0.852), (0.33, 0.852), (0.325, 0.826), (0.33, 0.800)], 42), grain='x')      # its horizon
    put('bronze', [geo(tube([(0.19 * math.cos(a), 0.80, 0.19 * math.sin(a)), (0.345 * math.cos(a), 0.806, 0.345 * math.sin(a))], 0.010, 6)) for a in np.radians((20, 140, 260)) * -1])
    put('bronze', lathe([(0, 0.53), (0.012, 0.53), (0.012, 1.12), (0.020, 1.135), (0.012, 1.155), (0, 1.158)], 14))
    put('gilt', geo(ring(0.362, 0.0045, 44, 3)).xf(shift(0, 0.854, 0)))
    for n, r, x, h in ((16, 0.058, 0.0, 1.050), (10, 0.034, 0.094, 1.050)):      # the train that turns them: a wheel on the stem, a pinion on its own post
        put('gilt', prism([((r + (0.006 if q % 4 in (1, 2) else 0.0)) * math.cos(TAU * q / (4 * n)), (r + (0.006 if q % 4 in (1, 2) else 0.0)) * math.sin(TAU * q / (4 * n))) for q in range(4 * n)], -0.004, 0.004, 'z'), shift(x, h, 0) @ rot('x', 90))
    put('bronze', [tube([(0.094, 0.98, 0), (0.094, 1.075, 0)], 0.006, 6), block(0.0, 0.104, 0.972, 0.984, -0.010, 0.010, bevel=0.002)])
    room.pivot('planet', spot(O, 0, 1.245, 0))
    room.add('postplanet', geo(ball(0.092, (0, 0, 0), 3)), O @ shift(0, 1.245, 0) @ rot('z', 17), to='planet', tone=0.5)
    room.add('gilt', geo(lathe([(0.122, -0.0014), (0.168, -0.0014), (0.168, 0.0014), (0.122, 0.0014), (0.122, -0.0014)], 44)), O @ shift(0, 1.245, 0) @ rot('z', 17), to='planet')
    for i, (far, r, lean) in enumerate(MOONS):
        room.pivot('moon%d' % i, spot(O, 0, 1.245, 0))
        A = O @ shift(0, 1.245, 0) @ rot('x', lean) @ rot('y', 100 * i + 30)
        d = far + 0.055
        room.add('bronze', [tube([(0, -0.125 - 0.012 * i, 0), (0.05, -0.128 - 0.012 * i, 0), (d * 0.8, -0.110, 0), (d, -0.055, 0), (d, -r, 0)], 0.0035, 6), lathe([(0.0125, -0.131 - 0.012 * i), (0.018, -0.131 - 0.012 * i), (0.018, -0.120 - 0.012 * i), (0.0125, -0.120 - 0.012 * i)], 12)], A, to='moon%d' % i)
        room.add(('statuary', 'tenementblue', 'copper', 'verde' if not DAY else 'porphyry')[i], geo(ball(r, (d, 0, 0), 2)), A, to='moon%d' % i, tone=0.7)
        if i == 2:
            room.spot('pulsing', [*((rot('x', lean) @ rot('y', 100 * i + 30)) @ np.array([d, 0, 0, 1.0]))[:3]])
    put('tenementenamel', block(-0.20, 0.20, -0.062, 0.062, 0, 0.010, bevel=0.003), at(0.255, 0.70, 0.255, 45) @ rot('x', -12), dice=0.2)
    framed(O @ at(0.255, 0.70, 0.255, 45) @ rot('x', -12), 0.40, 0.124, 'bronze', 0.010, 0.016)
    room.spot('orbit', ways(O @ at(0.255, 0.70, 0.255, 45) @ rot('x', -12) @ shift(0, 0, 0.0125)))


# -- the south wall: the counter, its rack, the scales

S = at(-10.1, 0, Z1, 180)                                      # x to the west
CELL, HIGH, FOOT = 0.166, 0.212, 1.235                         # a pigeonhole's width and height, and the rack's foot: a row is a bay, a hole one of its eight berths
TAKEN = {(i, j) for j in range(5) for i in range(8)} - {(6, 0), (7, 0), (2, 2), (5, 2), (7, 3), (0, 4), (4, 4), (7, 4)}      # thirty-two of the forty


def letter(M, tone, near=True, **more):
    n = 12
    rim = [(0.024 * math.cos(TAU * k / n), 0.024 * math.sin(TAU * k / n)) for k in range(n)]
    room.add('postroll', tkit.Geo(np.array([(a, b, 0.0) for a, b in rim]), np.arange(n), np.array([n])), M @ rot('z', 360 * tone), tone=tone, face=True, **more)      # its end, on which the site draws the turns of it
    room.add('parch', tkit.Geo(np.array([(a, b, z) for z in (0.0, -0.16) for a, b in rim]), np.array([i for k in range(n) for i in (n + k, n + (k + 1) % n, (k + 1) % n, k)]), np.full(n, 4)), M, tone=tone, soft=True, **more)
    if not near:
        return
    band = [(c * 0.0257, s * 0.0257, z) for z in (-0.054, -0.066) for c, s in ((math.cos(TAU * k / n), math.sin(TAU * k / n)) for k in range(n))]      # a ribbon round it, and its bow
    red = 'cloth' if tone < 0.6 else 'felt'
    room.add(red, tkit.Geo(np.array(band), np.array([i for k in range(n) for i in (n + k, n + (k + 1) % n, (k + 1) % n, k)]), np.full(n, 4)), M, soft=True, **more)
    if near != 'tied':
        return
    a = TAU * (0.25 + 0.12 * (tone - 0.5))
    room.add(red, [tube([(0.0, 0.0, 0.0), (s * 0.014, 0.008, 0.002), (s * 0.022, -0.001, 0.006)], [0.0035, 0.0030, 0.0008], 4, caps=False) for s in (-1, 1)], M @ rot('z', math.degrees(a) - 90) @ shift(0, 0.0262, -0.060), **more)


def creel(M, r, h):
    """A basket, woven in the paint (postweave) over a belly of its own: a foot, a plaited rim, two ears."""
    n, prof = 24, [(0.74, 0.0), (0.80, 0.06), (0.90, 0.40), (0.98, 0.80), (1.0, 1.0)]
    room.add('postweave', geo(lathe([(r * q, h * y) for q, y in prof] + [(r * 0.95, h), (r * 0.72, h * 0.10), (0, h * 0.10)], n)), M, soft=True, lay=lambda P: np.stack([np.arctan2(P[:, 2], P[:, 0]) / TAU + 2.0, P[:, 1] / h + 2.0], axis=1))
    for s in (0.0, math.pi):                                     # the rim's two rods, one round the other
        room.add('postrod', tube([((r + 0.004 + 0.007 * math.cos(9 * a + s)) * math.cos(a), h + 0.007 * math.sin(9 * a + s), (r + 0.004 + 0.007 * math.cos(9 * a + s)) * math.sin(a)) for a in (TAU * k / 45 for k in range(46))], 0.0064, 3, caps=False), M, soft=True)
    for s in (-1, 1):
        room.add('postrod', tube([(s * (r + 0.004), h + 0.004, -0.035), (s * (r + 0.020), h + 0.036, -0.022), (s * (r + 0.024), h + 0.046, 0.0), (s * (r + 0.020), h + 0.036, 0.022), (s * (r + 0.004), h + 0.004, 0.035)], 0.0062, 6), M, soft=True)


def counter():
    r = rng('counter')
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, S @ M, **k)
    put('deal', block(-1.45, 1.45, 0.935, 0.98, 0.0, 0.54, bevel=0.012), grain='x', dice=0.4)
    put('walnutdark', block(-1.41, 1.41, 0.10, 0.935, 0.0, 0.44, bevel=0), dice=0.45)
    put('oak', block(-1.44, 1.44, 0.0, 0.10, 0.0, 0.47, bevel=0.010), grain='x', dice=0.6)
    for k in range(7):
        x = -1.41 + 0.47 * k
        put('gatehouse-walnut', block(x - 0.038, x + 0.038, 0.10, 0.935, 0.44, 0.465, bevel=0.005))
        if k < 6:
            for y0, y1 in ((0.14, 0.52), (0.56, 0.90)):
                fielded(S @ shift(x + 0.235, (y0 + y1) / 2, 0.44), 0.36, y1 - y0)
                pull(S @ shift(x + 0.235, (y0 + y1) / 2 + 0.012, 0.460))
    # the rack
    x0, x1, y1 = -0.02, -0.02 + 8 * CELL, FOOT + 5 * HIGH
    put('walnut', block(x0 - 0.02, x1 + 0.02, FOOT, y1, 0.0, 0.012, bevel=0), dice=0.4)
    for k in range(6):
        put('walnut', block(x0 - 0.025, x1 + 0.025, FOOT + k * HIGH - 0.008, FOOT + k * HIGH + 0.008, 0.0, 0.200, bevel=0.003), grain='x', dice=0.5)
    for k in range(9):
        put('walnut', block(x0 + k * CELL - 0.006, x0 + k * CELL + 0.006, FOOT, y1, 0.0, 0.196, bevel=0.003), dice=0.6)
    put('walnut', geo(loft([[(x, y1 + y, z) for z, y in ((0.0, 0.008), (0.205, 0.008), (0.215, 0.022), (0.215, 0.150), (0.235, 0.165), (0.262, 0.178), (0.262, 0.200), (0.0, 0.212))] for x in (x0 - 0.05, x1 + 0.05)])), grain='x', dice=0.6)
    put('libraryband', block(x0 + 0.03, x1 - 0.03, y1 + 0.036, y1 + 0.138, 0.2145, 0.2185, bevel=0), dice=0.4)
    room.spot('rack', ways(S @ shift((x0 + x1) / 2, y1 + 0.087, 0.2195)))
    room.spot('holes', ways(S @ shift((x0 + x1) / 2, (FOOT + y1) / 2, 0.2018)))
    put('walnut', [prism([(0.0, FOOT - 0.18), (0.05, FOOT - 0.12), (0.17, FOOT - 0.03), (0.18, FOOT - 0.008), (0.0, FOOT - 0.008)][::-1], x - 0.018, x + 0.018, 'x', bevel=0.004) for x in (x0 + 0.04, (x0 + x1) / 2, x1 - 0.04)])
    for i in range(8):
        for j in range(5):
            put('tenementenamel', block(-0.028, 0.028, -0.0075, 0.0075, 0, 0.0015, bevel=0), shift(x0 + CELL * (i + 0.5), FOOT + HIGH * j, 0.2000), only=[tuple(S[:3, 2])])
    for i, j in sorted(TAKEN - {HERS}):
        x, y = x0 + CELL * (i + 0.5), FOOT + HIGH * j + 0.010
        for q, (dx, dy) in enumerate(((-0.040, 0.024), (0.010, 0.024), (0.0585, 0.025), (-0.014, 0.066), (0.036, 0.066))[:r.choice((1, 1, 2, 2, 2, 3))]):
            letter(S @ at(x + dx, y + dy, 0.150 + 0.045 * r.random(), 7 * (r.random() - 0.5)), r.random(), near=j < 4)
    # the one that came with something in it: a folded sheet, and the page that is taken out of it
    L = S @ shift(x0 + CELL * (HERS[0] + 0.5), FOOT + HIGH * HERS[1] + 0.012, 0.150)
    room.pivot('letter', spot(L))
    put_ = lambda mat, g, **k: room.add(mat, g, L, to='letter', lit_at=(0, 0.1, -0.30), **k)      # noqa: E731      (it stands on a slide, which comes out with it)
    put_('walnut', [block(-0.076, 0.076, -0.002, 0.006, -0.140, 0.046, bevel=0.0015), block(-0.076, 0.076, 0.004, 0.016, 0.018, 0.026, bevel=0.0015), prism([(-0.030, 0.004), (-0.012, 0.004), (-0.006, 0.070), (-0.012, 0.070)], -0.012, 0.012, 'x', bevel=0)], grain='x')
    put_('bronze', geo(ball(0.008, (0, 0.002, 0.050), 1)))
    F = L @ rot('x', -6)
    room.add('parch', block(-0.070, 0.070, 0.0, 0.112, 0.0, 0.007, bevel=0.0015), F, to='letter', dice=0.1, lit_at=(0, 0.1, -0.42))
    room.add('libraryband', geo(turn(lathe([(0, 0), (0.014, 0), (0.0155, 0.002), (0.013, 0.0045), (0.010, 0.0035), (0, 0.0038)], 14), 'x', 90)), F @ shift(0, 0.060, 0.007), to='letter', lit_at=(0, 0.1, -0.42))
    room.spot('letter', ways(F @ shift(0, 0.059, 0.0078)))
    room.pivot('page', spot(L))
    room.add('paper', block(-0.065, 0.065, 0.006, 0.107, -0.0022, -0.0006, bevel=0), F, to='page', dice=0.1, lit_at=(0.02, 0.30, -0.42))
    room.spot('page', ways(F @ shift(0, 0.059, 0.0)))
    # what lies about: a tray of the sorted, a basket of the unsorted, wax and a seal
    T = S @ at(0.42, 0.98, 0.30, 4)
    room.add('walnut', [block(-0.20, 0.20, 0, 0.010, -0.13, 0.13, bevel=0.002), *[block(x - 0.005, x + 0.005, 0, 0.052, -0.13, 0.13, bevel=0.002) for x in (-0.20, -0.067, 0.067, 0.20)], *[block(-0.205, 0.205, 0, 0.056, z - 0.005, z + 0.005, bevel=0.002) for z in (-0.13, 0.13)]], T, grain='x')
    for i in range(3):
        for k in range((3, 2, 4)[i]):
            letter(T @ at(-0.133 + 0.133 * i + 0.052 * (k % 2) - 0.026, 0.036 + 0.044 * (k // 2), 0.085, 6 * (r.random() - 0.5)), r.random(), near='tied')
    creel(S @ at(1.10, 0.98, 0.29), 0.135, 0.13)
    for k in range(9):
        a, d = 2.4 * k, 0.085 * math.sqrt((k + 0.3) / 9)
        letter(S @ at(1.10 + 0.8 * d * math.sin(a), 1.150 + 0.02 * r.random(), 0.29 + 0.8 * d * math.cos(a), 66 * k) @ rot('x', -(62 + 20 * r.random())) @ size(0.95, 0.95, 0.88), r.random(), near='tied')
    room.add('tenementred', [block(-0.045, 0.045, 0, 0.011, -0.008, 0.008, bevel=0.003), geo(block(-0.038, 0.040, 0, 0.011, -0.008, 0.008, bevel=0.003)).xf(at(0.01, 0, 0.026, 14))], S @ at(0.02, 0.98, 0.40, 24))
    room.add('bronze', lathe([(0, 0), (0.016, 0), (0.017, 0.009), (0.008, 0.015), (0.012, 0.040), (0.010, 0.064), (0, 0.072)], 16), S @ shift(-0.10, 0.98, 0.42))
    scales()


HERS = (3, 1)                                                 # the pigeonhole the letter is in: berth, bay
ARM = 0.205


def scales():
    B = S @ shift(-0.98, 0.98, 0.25)
    room.add('verde' if not DAY else 'porphyry', block(-0.27, 0.27, 0.0, 0.028, -0.12, 0.12, bevel=0.006), B, dice=0.2)
    room.add('bronze', lathe([(0, 0.028), (0.070, 0.028), (0.074, 0.038), (0.040, 0.056), (0.018, 0.082), (0.013, 0.12), (0.019, 0.26), (0.013, 0.36), (0.013, 0.555), (0.023, 0.570), (0.013, 0.590), (0.0, 0.625)], 20), B)
    room.pivot('beam', spot(B, 0, 0.560, 0.022))
    A = B @ shift(0, 0.560, 0.022)
    room.add('gilt', geo(loft([[(x, y, z) for y, z in ((-h, -0.005), (h, -0.005), (h, 0.005), (-h, 0.005))] for x, h in ((-ARM - 0.012, 0.004), (-ARM * 0.5, 0.010), (0, 0.020), (ARM * 0.5, 0.010), (ARM + 0.012, 0.004))])), A, to='beam')
    room.add('gilt', [upright(lathe([(0, -0.012), (0.020, -0.010), (0.020, 0.010), (0, 0.012)], 18)), prism([(-0.004, -0.012), (0.004, -0.012), (0.0012, -0.150), (-0.0012, -0.150)][::-1], -0.0016, 0.0016, 'z')], A, to='beam')
    for i, s in enumerate((-1, 1)):
        P = A @ shift(s * ARM, 0, 0)
        room.pivot('pan%d' % i, spot(P))
        turnt = np.radians((90, 210, 330))
        room.add('bronze', [*[tube([(0, 0.002, 0), (0.111 * math.cos(a), -0.338, 0.111 * math.sin(a))], 0.0016, 4) for a in turnt], *[geo(ball(0.0055, (0.111 * math.cos(a), -0.341, 0.111 * math.sin(a)), 1)) for a in turnt]], P, to='pan%d' % i)
        room.add('gilt', lathe([(0, -0.374), (0.045, -0.372), (0.085, -0.363), (0.110, -0.345), (0.115, -0.342), (0.113, -0.338), (0.106, -0.342), (0.082, -0.357), (0.044, -0.366), (0, -0.368)], 21), P, to='pan%d' % i)
        ship(P @ shift(0, -0.374, 0) @ rot('y', 90) @ size(0.40), (0.46, 0.06)[i], to='pan%d' % i, whole=True)
    room.spot('verdict', ways(S @ shift(-0.92, 2.10, 0.020)))
    room.add('tenementmahogany', block(-1.36, -0.48, 1.79, 2.41, 0.0, 0.016, bevel=0), S, grain='x', dice=0.3)
    framed(S @ shift(-0.92, 2.10, 0.0), 0.88, 0.62, 'gilt', 0.026, 0.036)


def cages():
    """Between the desk and the corner, under the old painting, two travelling cages of withies, a sleeper in one, and the grain."""
    M = at(-11.90, 0, 144.42, 86)
    room.add('walnut', [block(-0.24, 0.24, 0.30, 0.335, -0.22, 0.22, bevel=0.008)], M, grain='x')
    room.add('walnut', [block(sx * 0.20 - 0.02, sx * 0.20 + 0.02, 0, 0.30, sz * 0.18 - 0.02, sz * 0.18 + 0.02, bevel=0.005) for sx in (-1, 1) for sz in (-1, 1)], M)
    for y, k, yaw in ((0.335, 1.0, 0), (0.80, 0.86, 40)):
        C = M @ at(0.01, y, 0.0, yaw) @ size(k)
        room.add('deal', lathe([(0, 0.004), (0.200, 0.004), (0.208, 0.014), (0.200, 0.030), (0, 0.022)], 26), C)
        room.add('postrod', [tube([(q * math.cos(a), h, q * math.sin(a)) for q, h in ((0.19, 0.02), (0.202, 0.12), (0.198, 0.21), (0.183, 0.283), (0.150, 0.345), (0.094, 0.392), (0.02, 0.412))], 0.0050, 3, caps=False) for a in (TAU * i / 12 for i in range(12))], C, soft=True)
        room.add('postrod', [geo(ring(q, 0.0055, 20, 3)).xf(shift(0, h, 0)) for h, q in ((0.09, 0.200), (0.18, 0.201), (0.29, 0.179))], C, soft=True)
        room.add('postrod', geo(turn(ring(0.034, 0.006, 14, 5), 'x', 90)).xf(shift(0, 0.440, 0)), C)
        way = np.linalg.inv(C)[:3, :3] @ np.array([0.94, 0, -0.34])      # its door, toward the room, and the peg that shuts it
        a = math.atan2(way[2], way[0])
        room.add('postrod', tube([(0.209 * math.cos(a + q), h, 0.209 * math.sin(a + q)) for q, h in ((-0.27, 0.05), (-0.27, 0.225), (0.0, 0.232), (0.27, 0.225), (0.27, 0.05), (0.0, 0.046), (-0.27, 0.05))], 0.0062, 4, caps=False), C)
        room.add('bronze', geo(ball(0.011, (0.213 * math.cos(a + 0.27), 0.140, 0.213 * math.sin(a + 0.27)), 2)), C)
    birds.dove(room, M @ at(0.0, 0.365, 0.0, 60) @ size(0.9), 1, coat=1, fine=True)
    room.add('bakery-sack', geo(lathe([(0, 0), (0.112, 0.004), (0.150, 0.045), (0.153, 0.11), (0.138, 0.185), (0.128, 0.222), (0.136, 0.246), (0.150, 0.250), (0.152, 0.264), (0.140, 0.276), (0.122, 0.272), (0.116, 0.255)], 22)), at(-11.96, 0, 144.86), soft=True)
    room.add('straw', geo(lathe([(0.119, 0.252), (0.092, 0.278), (0.050, 0.298), (0, 0.306)], 22)), at(-11.96, 0, 144.86), soft=True)


# -- the corner by the counter: the head from the messenger god's statue

HIS = (-11.87, 1.24, 145.23, 128)                             # the pillar: x, its top, z; and which way he looks: post.js BUST has the same
LIFE, TURNED = 1.08, [(0.104, 0), (0.111, 0.007), (0.109, 0.018), (0.095, 0.024), (0.080, 0.030), (0.068, 0.045), (0.064, 0.064), (0.069, 0.088), (0.085, 0.102), (0.090, 0.113), (0.086, 0.124), (0.074, 0.128), (0, 0.128)]      # how much larger he stands than scan.py makes him; and a turned foot in place of the scan's own

MIDDLE = (0.0203, -0.0433)                                    # that foot's middle, off the axis through his head


def portrait():
    """On a pillar of green marble set across the corner: a museum's scan of a cast (scan.py, ../SOURCES.md) of a head that was once on a statue of Hermes, who carried messages."""
    x, top, z, gaze = HIS
    M = at(x, 0, z, 135)
    square = lambda rows_: loft([[(sx * w, y, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in rows_])      # noqa: E731
    room.add('statuary', tkit.bev(square([(0.0, 0.164), (0.085, 0.164)]), 0.005), M, dice=0.17)
    room.add('statuary', square([(0.085, 0.157), (0.098, 0.158), (0.110, 0.151), (0.122, 0.141), (0.136, 0.137)]), M)
    room.add('verde', square([(0.132, 0.131), (top - 0.106, 0.131)]), M, dice=0.16, tone=0.45)
    room.add('statuary', square([(top - 0.110, 0.137), (top - 0.100, 0.139), (top - 0.086, 0.144), (top - 0.072, 0.155), (top - 0.060, 0.162), (top - 0.046, 0.163)]), M)
    room.add('statuary', tkit.bev(square([(top - 0.046, 0.170), (top, 0.170)]), 0.005), M, dice=0.10)
    G = at(x, top, z, gaze) @ size(LIFE) @ shift(-MIDDLE[0], 0, -MIDDLE[1])      # his foot stands in the middle of the pillar, and he a little out over it
    room.pivot('bust', spot(G))
    skin = cast('phocion')
    T, V = skin.L.reshape(-1, 3), skin.V.copy()
    low = (V[:, 1] < 0.137) & (V[:, 2] < 0.050)                # the block his neck ends in, its foot drawn in to stand on the round one: the scan's is ragged there
    out = V[low][:, [0, 2]] - MIDDLE
    V[np.ix_(low, [0, 2])] = MIDDLE + out * np.minimum(1.0, 0.074 / np.maximum(np.hypot(*out.T), 1e-6))[:, None]
    V[low, 1] = np.where(V[low, 1] < 0.130, 0.1265, V[low, 1])
    C = V[T]
    F = np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0])
    eyes = np.array([(a, 1.6, b, 1.0) for a in np.linspace(X0 + 0.3, X1 - 0.1, 11) for b in np.linspace(Z0 + 0.3, Z1 - 0.3, 11)]) @ np.linalg.inv(G).T
    seen = (np.einsum('ijk,ik->ij', eyes[None, :, :3] - C.mean(axis=1)[:, None], F) > 0).any(axis=1)                       # not what of his back looks into the corner, but for the row next to what is seen
    rim = np.zeros(len(V), dtype=bool)
    rim[T[seen]] = True
    seen = rim[T].any(axis=1) & np.any(C[:, :, 1] > 0.1266, axis=1)
    room.add('statuary', type(skin)(V, T[seen], skin.N.reshape(-1, 3, 3)[seen].reshape(-1, 3), skin.K.reshape(-1, 3)[seen].ravel(), skin.ramp, skin.finish), G, to='bust')
    room.add('statuary', lathe(TURNED, 34), G @ shift(MIDDLE[0], 0, MIDDLE[1]), to='bust', tone=0.62, soft=True)
    room.close = ['bust']
    room.spot('name', ways(M @ shift(0, top - 0.29, 0.1325)))
    room.spot('bird', ways(W @ shift(-1.29, 1.475, 0.004)))
    room.area(SKY if DAY else LAMP, (-10.95, 1.72, 145.08), (x, top + 0.29, z), 0.14, 0.14, 1.5 if DAY else 0.75, spread=24)      # what comes back off the counter, on one side of his face and up under the helmet's brim: from the ring of lamps alone his eyes are in the dark


def corona():
    """A ring of five lamps under the shaft, a machine each, on four chains from the walls: one looks up through it."""
    y, R = 4.30, 0.92
    M = at(CX, y, CZ)
    room.add('bronze', geo(loft([[(q * math.cos(a), h, q * math.sin(a)) for q, h in ((R - 0.012, -0.045), (R + 0.012, -0.045), (R + 0.020, 0.0), (R + 0.012, 0.045), (R - 0.012, 0.045), (R - 0.020, 0.0))] for a in (TAU * i / 48 for i in range(48))], loop=True)), M, soft=True)
    room.add('gilt', [upright(lathe([(0.013, 0), (0.010, 0.007), (0, 0.009)], 6)).xf(at((R + 0.018) * math.sin(a), 0, (R + 0.018) * math.cos(a), math.degrees(a))) for a in (TAU * i / 15 for i in range(15))], M)
    room.add('gilt', [geo(ring(R + 0.012, 0.006, 36, 3)).xf(shift(0, h, 0)) for h in (-0.046, 0.046)], M)
    for i in range(5):
        a = TAU * i / 5 + 0.3
        L = M @ at(R * math.cos(a), 0, R * math.sin(a), -math.degrees(a))
        room.add('bronze', [lathe([(0, 0.040), (0.010, 0.040), (0.012, 0.050), (0.052, 0.062), (0.068, 0.082), (0.040, 0.076), (0, 0.072)], 13), lathe([(0.0, -0.262), (0.018, -0.240), (0, -0.222)], 9), geo(ring(0.083, 0.005, 20, 3)).xf(shift(0, -0.118, 0))], L)
        room.add('postglow', lathe([(0, -0.226), (0.030, -0.220), (0.058, -0.200), (0.077, -0.165), (0.082, -0.118)], 16), L, ghost=True, tone=0.46)
        room.add('bronze', [tube([(0.083 * math.cos(b), -0.118, 0.083 * math.sin(b)), (0.012 * math.cos(b), -0.030, 0.012 * math.sin(b))], 0.0032, 3, caps=False) for b in (TAU * q / 3 for q in range(3))], L)
        FLAMES.extend(spot(L, 0, 0.074, 0))
        room.point(LAMP, spot(L, 0, -0.30, 0), 11.0 if DAY else 24.0, 0.07)
        room.point(LAMP, spot(L, 0, 0.18, 0), 2.0 if DAY else 5.0, 0.05)
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        p, q = np.array(spot(M, R * math.cos(a), 0.04, R * math.sin(a))), np.array((CX + (IN - 0.05) * math.copysign(1, math.cos(a)), 5.52, CZ + (IN - 0.05) * math.copysign(1, math.sin(a))))
        sag = [tuple(p + (q - p) * t - np.array([0, 0.07 * math.sin(math.pi * t), 0])) for t in np.linspace(0, 1, 7)]
        room.add('bronze', tube(sag, 0.0055, 3, caps=False), None, soft=True)
        room.add('bronze', [upright(lathe([(0, 0), (0.058, 0), (0.054, 0.010), (0.020, 0.016), (0.014, 0.045), (0, 0.050)], 14)), geo(ring(0.020, 0.0055, 12, 4)).xf(shift(0, 0, 0.060))], at(q[0] + 0.02 * math.copysign(1, math.cos(a)), 5.52, q[2] + 0.02 * math.copysign(1, math.sin(a)), math.degrees(math.atan2(-math.cos(a), -math.sin(a)))))
    room.spot('flames', FLAMES)


fabric()
HELD = berths()
flock()
desk()
berth()
dove_herself()
bell()
bays()
orrery()
counter()
cages()
portrait()
corona()
room.point(LAMP, spot(W, birds_home()[0], 4.16, birds_home()[2] + 0.06), 5.0 if DAY else 9.0, 0.05)
room.point(LAMP, (CX, 2.75, CZ), 10.0 if DAY else 22.0, 0.35)            # and on the counters under them
room.point(LAMP, spot(W, 0, 2.35, 0.95), 5.0 if DAY else 9.0, 0.12)      # what the lamps throw back on the question
room.write(FOLDER)
