# The shrine's inside (rooms.py 'shrine'): a records room. Romans kept their dead as wax faces in cupboards, joined by painted lines; here the lines are
# a tree in bronze on the back wall with a glass leaf for each of the 167 people in the owner's own family tree. By Office hours it is lit by a round
# eye over the tree and by the open door; after hours by the flame, by lamps, and by the moon in the same eye.
#
#   blender --background --python shrine.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame on the ground, metres, y from the room's own floor, which is 1.7 m over the piazza;
# src/world/village/interiors/plan.js has the same stands as solids. The leaves' glass is the site's (shrine.js): this file says where each one is.
import math
import os
import sys

import bmesh
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors import faces                                    # noqa: E402
from interiors.scan import cast                                # noqa: E402
from interiors.shapes import arc, bowl, coiled, head, jug, ring, sheet, strip      # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['shrine']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
CX = DOOR['mid']
SPRING = 3.05                                                  # where the vault starts, on the side walls
R = (X1 - X0) / 2                                              # and how wide it is: a half round along z
ARCH = (1.95, 2.75, 0.30)                                      # the tree's niche: half its width, where its arch springs, how deep it is
SHELF = (13.56, 18.44, 93.84, 0.95)                            # the altar shelf under it: x, x, its front, its top
EYE = (CX, 5.60, 0.55)                                         # the round eye over it, in the back wall
FLAME = (CX, 91.75)
SUN = (0.167, 0.872, 0.460)                                    # toward it, src/world/sky.js sunDir(11)
MOON = (-0.62, 0.64, 0.45)                                     # toward it, src/world/village/index.js MOON
GODDESS = (19.00, 1.24, 94.27, 212.0)                          # the portrait's foot, and which way it looks, degrees: to whoever comes in (shrine.js BUST)
room = Room('shrine', MODE)
FIRE, HIGH, SKY = 0, 1, 2                                      # the light map's three: the flame and by night every lamp; what comes by the eye; what comes by the door


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('shrine', name))


# -- shapes

def swept(section, path, out):
    """A moulding whose section [(off, up)] is carried along a curve in the back wall's plane: path [(x, y)], out(i) the way 'off' points there."""
    rings = []
    for i, (x, y) in enumerate(path):
        ox, oy = out(i)
        rings.append([(x + ox * a, y + oy * a, z) for a, z in section])
    return loft(rings)


CORNICE = [(0, 0.0), (0.03, 0.0), (0.03, 0.05), (0.07, 0.075), (0.07, 0.11), (0.10, 0.125), (0.155, 0.175), (0.155, 0.215), (0.135, 0.235), (0, 0.235)]
BASE = [(0, 0), (0.07, 0), (0.07, 0.09), (0.055, 0.115), (0.03, 0.13), (0.02, 0.155), (0, 0.16)]


# -- the fabric

def fabric():
    room.add('sectile', block(X0 - 0.02, X1 + 0.02, -0.05, 0.012, Z0 - 0.02, Z1 + 0.02, bevel=0), mapped=True, only=[(0, 1, 0)])      # laid on the podium's own top
    aw, ay, ad = ARCH
    top = lambda x: SPRING + math.sqrt(max(0.0, R * R - (x - CX) ** 2))
    # The side walls, to the cornice.
    for x, s in ((X0, 1), (X1, -1)):
        room.add('pavon', sheet([(Z0, 0), (Z1, 0), (Z1, SPRING), (Z0, SPRING)], [], lambda u, v, x=x: (x, v, u), (s, 0, 0)), mapped=True)
    # The front wall round its door, and over it the vault's half round.
    hw, dh = DOOR['w'] / 2, DOOR['spring']
    F = lambda u, v: (CX + u, v, Z0)
    for s in (-1, 1):
        room.add('pavon', sheet([(s * R, 0), (s * hw, 0), (s * hw, SPRING), (s * R, SPRING)], [], F, (0, 0, 1)), mapped=True)
    room.add('azure', sheet([(-R, SPRING), (-hw, SPRING), (-hw, dh), (hw, dh), (hw, SPRING), (R, SPRING)] + arc(0, SPRING, R, 0, 180, 40)[1:-1], [], F, (0, 0, 1)), mapped=True)
    # The back wall: beside the niche, and over it the half round with the eye in it.
    B = lambda u, v: (CX + u, v, Z1)
    side = math.degrees(math.asin((SPRING - ay) / aw))
    for s in (-1, 1):
        room.add('pavon', sheet([(s * R, 0), (s * aw, 0)] + [(s * u, v) for u, v in arc(0, ay, aw, 0, side, 4)] + [(s * R, SPRING)], [], B, (0, 0, -1)), mapped=True)
    over = [(-R, SPRING)] + arc(0, ay, aw, 180 - side, side, 40) + [(R, SPRING)] + arc(0, SPRING, R, 0, 180, 48)[1:-1]
    room.add('azure', sheet(over, [arc(0, EYE[1], EYE[2], 0, 360, 36)[:-1]], B, (0, 0, -1)), mapped=True)
    # The niche: its back, and its reveal round the arch.
    inner = [(-aw, 0.9), *arc(0, ay, aw, 180, 0, 40), (aw, 0.9)]
    room.add('azure', sheet(inner, [], lambda u, v: (CX + u, v, Z1 + ad), (0, 0, -1)), mapped=True)
    room.add('giallo', strip([(CX + u, v, Z1) for u, v in inner], [(CX + u, v, Z1 + ad) for u, v in inner], (CX, 2.6, Z1)), mapped=True)
    # The eye: a drum through the wall, splayed up toward the sun.
    c, r = EYE[1], EYE[2]
    a = arc(0, c, r, 0, 360, 36)
    b = [(u * 1.12, c + 0.90 + (v - c) * 1.25) for u, v in a]
    room.add('limewash', strip([(CX + u, v, Z1) for u, v in a], [(CX + u, v, Z1 + 0.5) for u, v in b], (CX, c + 0.3, Z1 + 0.2)))
    frame = [(0.0, -0.002), (0.0, -0.045), (0.05, -0.060), (0.09, -0.040), (0.13, -0.050), (0.17, -0.025), (0.18, 0.0)]
    room.add('gilt', loft([[(CX + (r + o) * math.cos(t), c + (r + o) * math.sin(t), Z1 + z) for o, z in frame] for t in (TAU * k / 48 for k in range(48))], loop=True))
    for t in (0, 90):                                               # a bronze cross in it, for its panes
        room.add('bronze', geo(block(-r - 0.02, r + 0.02, -0.016, 0.016, 0.02, 0.05, bevel=0.004)).xf(shift(CX, c, Z1) @ rot('z', t)))
    vault()
    trim()


def vault():
    """Eleven coffers round by five along: a white grid, a red step, a blue ground, a gilt flower in each."""
    na, nz = 11, 5
    P = lambda a, z, d: (CX + (R + d) * math.cos(a), SPRING + 0.02 + (R + d) * math.sin(a), z)
    da, dz = math.pi / na, (Z1 - Z0) / nz
    axis = lambda m: (CX - m[0], SPRING - m[1], 0.0)
    flower = loft([[(rr * (1 + w * math.cos(8 * t)) * math.cos(t), y, rr * (1 + w * math.cos(8 * t)) * math.sin(t)) for t in (TAU * k / 16 for k in range(16))] for rr, y, w in ((0.150, 0.004, 0.20), (0.046, 0.036, 0.05))])
    bmesh.ops.delete(flower, geom=[f for f in flower.faces if len(f.verts) > 4 and f.calc_center_median().y < 0.01], context='FACES')
    flower = geo(flower)
    for i in range(na):
        for k in range(nz):
            a0, a1, z0, z1 = math.pi - (i + 1) * da, math.pi - i * da, Z0 + k * dz, Z0 + (k + 1) * dz
            am, zm = (a0 + a1) / 2, (z0 + z1) / 2

            def loop(inset, d):
                a_, b_, c_, e_ = a0 + inset / R, a1 - inset / R, z0 + inset, z1 - inset
                As, Zs = [a_, (a_ + b_) / 2, b_], [c_, e_]
                return [P(a, c_, d) for a in As] + [P(b_, z, d) for z in Zs[1:]] + [P(a, e_, d) for a in As[::-1][1:]] + [P(a_, z, d) for z in Zs[::-1][1:]]
            rims = [loop(0, 0), loop(0.095, 0), loop(0.112, 0.10), loop(0.180, 0.10), loop(0.200, 0.115), loop(0.215, 0.20)]
            inn = lambda m: np.array(P(am, zm, -0.4)) - m
            for mat, a, b, to in (('limewash', 0, 1, axis), ('rubro', 1, 2, inn), ('rubro', 2, 3, axis), ('gilt', 3, 4, axis), ('rubro', 4, 5, inn)):
                room.add(mat, strip(rims[a], rims[b], to))
            As, Zs = np.linspace(a0 + 0.215 / R, a1 - 0.215 / R, 3), (z0 + 0.215, z1 - 0.215)
            room.add('azure', strip([P(a, Zs[0], 0.20) for a in As], [P(a, Zs[1], 0.20) for a in As], axis))
            M = shift(*P(am, zm, 0.195)) @ rot('z', math.degrees(am) + 90) @ rot('y', 22.5 * ((i + k) % 2))
            room.add('gilt', flower, M)


def trim():
    """The cornice the vault stands on, the foot of the walls, the arch's own frame, the inside of the door."""
    y = SPRING - 0.215
    for (p, q, side) in (((X0, Z0), (X0, Z1), 1), ((X1, Z0), (X1, Z1), -1)):
        room.add('marble', geo(run_moulding(CORNICE, p, q, side)).xf(shift(0, y, 0)), dice=1.0)
        room.add('gilt', geo(run_moulding([(0, 0.105), (0.078, 0.105), (0.078, 0.122), (0, 0.122)], p, q, side)).xf(shift(0, y, 0)), dice=1.5)
        room.add('verde', geo(run_moulding(BASE, p, q, side)), dice=1.0)
    aw, ay, _ = ARCH
    for s in (-1, 1):
        for prof, mat in ((CORNICE, 'marble'), ([(0, 0.105), (0.078, 0.105), (0.078, 0.122), (0, 0.122)], 'gilt')):
            room.add(mat, geo(run_moulding(prof, (CX + s * (aw + 0.22), Z1), (CX + s * R, Z1), s)).xf(shift(0, y, 0)), dice=1.0)
            room.add(mat, geo(run_moulding(prof, (CX + s * (DOOR['w'] / 2 + 0.20), Z0), (CX + s * R, Z0), -s)).xf(shift(0, y, 0)), dice=1.0)
        room.add('verde', geo(run_moulding(BASE, (CX + s * (DOOR['w'] / 2 + 0.20), Z0), (CX + s * R, Z0), -s)))
        # Between the niche and the corner: a tall panel of red stone in a yellow frame.
        a, b = sorted((CX + s * 2.42, CX + s * (R - 0.10)))
        if s < 0:                                                   # at the tree's right an old wall is let into that frame, over a low field of the red stone: the site paints it (shrine.js OLD)
            panel(a, b, 0.30, 0.875, lambda u, v, w: (u, v, Z1 - w), 'porphyry')
            panel(a, b, 0.80, 2.66, lambda u, v, w: (u, v, Z1 - w), 'porphyry', fine=0.17)
        else:
            panel(a, b, 0.30, 2.66, lambda u, v, w: (u, v, Z1 - w), 'porphyry')
        a, b = sorted((CX + s * 1.42, CX + s * (R - 0.12)))
        panel(a, b, 0.30, 2.66, lambda u, v, w: (u, v, Z0 + w), 'verde')
    # The arch: a roll, a fillet, a hollow; and its keystone.
    prof = [(0.0, 0.0), (0.0, -0.05), (0.025, -0.075), (0.05, -0.05), (0.07, -0.055), (0.15, -0.09), (0.19, -0.105), (0.215, -0.10), (0.215, 0.0)]
    path = arc(CX, ay, aw, 0, 180, 40)
    room.add('marble', swept([(a, Z1 + z) for a, z in prof], path, lambda i: (math.cos(math.pi * i / 40), math.sin(math.pi * i / 40))))
    room.add('gilt', swept([(a, Z1 + z) for a, z in [(0.070, -0.045), (0.074, -0.080), (0.086, -0.092), (0.100, -0.090), (0.108, -0.062)]], path, lambda i: (math.cos(math.pi * i / 40), math.sin(math.pi * i / 40))))
    room.add('marble', prism([(CX - 0.085, ay + aw - 0.05), (CX + 0.085, ay + aw - 0.05), (CX + 0.13, ay + aw + 0.30), (CX - 0.13, ay + aw + 0.30)], Z1 - 0.17, Z1, 'z', 0.012))
    # Two columns of yellow marble on the shelf carry it.
    h = ay - SHELF[3]
    col = {k: geo(v) for k, v in tkit.column(h, 0.092, 0, 'tuscan', seg=24).items() if k == 'shaft'}
    bell = join(lathe([(0, h - 0.215), (0.082, h - 0.215), (0.090, h - 0.205), (0.080, h - 0.195), (0.078, h - 0.12), (0.090, h - 0.06), (0.118, h - 0.028), (0, h - 0.028)], 20), prism([(-0.135, -0.135), (0.135, -0.135), (0.135, 0.135), (-0.135, 0.135)], h - 0.030, h, 'y', 0.006))
    for k in range(8):
        a = TAU * k / 8
        bell = join(bell, tube([(0.080 * math.cos(a), h - 0.195, 0.080 * math.sin(a)), (0.092 * math.cos(a), h - 0.125, 0.092 * math.sin(a)), (0.112 * math.cos(a), h - 0.085, 0.112 * math.sin(a)), (0.128 * math.cos(a), h - 0.095, 0.128 * math.sin(a))], [0.020, 0.026, 0.020, 0.006], 5))
    col['capital'] = geo(bell)
    col['base'] = geo(join(block(-0.13, 0.13, 0, 0.028, -0.13, 0.13, bevel=0.005), lathe([(0.120, 0.028), (0.128, 0.040), (0.118, 0.052), (0.104, 0.058), (0.102, 0.068), (0.112, 0.076), (0.106, 0.088), (0.090, 0.092)], 24)))
    for s in (-1, 1):
        M = at(CX + s * (aw + 0.105), SHELF[3], Z1 - 0.15)
        room.add('giallo', col['shaft'], M, dice=0.4)
        room.add('marble', col['base'], M)
        room.add('gilt', col['capital'], M)
        room.add('marble', block(CX + s * (aw + 0.105) - 0.16, CX + s * (aw + 0.105) + 0.16, ay - 0.004, ay + 0.055, Z1 - 0.30, Z1, bevel=0.008))
    # Round the door: an architrave of three steps.
    hw, dh = DOOR['w'] / 2, DOOR['spring']
    for d0, d1, w in ((0.0, 0.07, 0.022), (0.07, 0.14, 0.032), (0.14, 0.19, 0.050)):
        for s in (-1, 1):
            room.add('marble', block(*sorted((CX + s * (hw + d0), CX + s * (hw + d1))), 0, dh + d1, Z0 - 0.01, Z0 + w, bevel=0.004), dice=0.9)
        room.add('marble', block(CX - hw - d0, CX + hw + d0, dh + d0, dh + d1, Z0 - 0.01, Z0 + w, bevel=0.004), dice=0.6)
    for s in (-1, 1):                                               # the reveal, as deep as the leaves leave it
        room.add('marble', strip([(CX + s * hw, 0, Z0 - 0.12), (CX + s * hw, dh, Z0 - 0.12)], [(CX + s * hw, 0, Z0), (CX + s * hw, dh, Z0)], (CX, 1.8, Z0)))


def panel(a, b, y0, y1, to, mat, frame='giallo', fine=0.6):
    """A slab of coloured stone let into a wall, in a raised frame: u, v over the wall, w out of it."""
    def slab(u0, u1, v0, v1, w, m, bevel, **more):
        g = geo(block(u0, u1, v0, v1, 0, w, bevel=bevel))
        P = np.array([to(*p) for p in g.V])
        bm = tkit.to_bm(tkit.Geo(P, g.L, g.C))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        room.add(m, geo(bm), **more)
    slab(a + 0.07, b - 0.07, y0 + 0.07, y1 - 0.07, 0.012, mat, 0, dice=fine)
    for u0, u1, v0, v1 in ((a, b, y0, y0 + 0.075), (a, b, y1 - 0.075, y1), (a, a + 0.075, y0 + 0.075, y1 - 0.075), (b - 0.075, b, y0 + 0.075, y1 - 0.075)):
        slab(u0, u1, v0, v1, 0.030, frame, 0.008, dice=0.8)


# -- the shelf and the tree

def shelf():
    x0, x1, zf, y = SHELF
    room.add('marble', block(x0 + 0.05, x1 - 0.05, 0.0, y - 0.07, zf + 0.05, Z1, bevel=0), mapped=True, only=[(0, 0, -1), (1, 0, 0), (-1, 0, 0)])
    room.add('marble', block(x0 - 0.02, x1 + 0.02, y - 0.07, y - 0.001, zf - 0.018, Z1 + 0.02, bevel=0), mapped=True, only=[(0, 1, 0)])
    room.add('marble', block(CX - ARCH[0], CX + ARCH[0], y - 0.07, y - 0.001, Z1 + 0.02, Z1 + ARCH[2], bevel=0), mapped=True, only=[(0, 1, 0)])
    room.add('marble', geo(run_moulding([(0, -0.07), (0.02, -0.07), (0.034, -0.055), (0.034, -0.014), (0.020, 0.0), (0, 0.0)], (x0 - 0.02, zf - 0.002), (x1 + 0.02, zf - 0.002), 1)).xf(shift(0, y, 0)), dice=0.3)
    for s, x in ((-1, x0 - 0.02), (1, x1 + 0.02)):
        room.add('marble', block(*sorted((x, x - s * 0.02)), y - 0.07, y, zf - 0.018, Z1, bevel=0), dice=0.3)
    for prof, up in ((BASE, 0.0), ([(0, 0), (0.02, 0.0), (0.02, 0.02), (0.055, 0.05), (0.055, 0.07), (0, 0.07)], y - 0.14)):
        room.add('marble' if up else 'verde', geo(run_moulding(prof, (x0 + 0.05, zf + 0.05), (x1 - 0.05, zf + 0.05), 1)).xf(shift(0, up, 0)), dice=0.5)
    # Its face: seven fields of coloured stone between little pilasters.
    n = 7
    for k in range(n):
        a, b = x0 + 0.09 + (x1 - x0 - 0.18) * k / n, x0 + 0.09 + (x1 - x0 - 0.18) * (k + 1) / n
        mat = ('porphyry', 'verde', 'giallo', None, 'giallo', 'verde', 'porphyry')[k]
        if mat:
            room.add(mat, block(a + 0.09, b - 0.09, 0.235, 0.745, zf + 0.026, zf + 0.052, bevel=0.007), dice=0.3)
            room.add('gilt', [block(p, q, u, v, zf + 0.020, zf + 0.050, bevel=0) for p, q, u, v in ((a + 0.075, b - 0.075, 0.215, 0.233), (a + 0.075, b - 0.075, 0.747, 0.765), (a + 0.075, a + 0.093, 0.215, 0.765), (b - 0.093, b - 0.075, 0.215, 0.765))])
        for x in ([a] if k else []) :
            room.add('marble', block(x - 0.045, x + 0.045, 0.16, 0.81, zf + 0.015, zf + 0.05, bevel=0.008), dice=0.4)


COUNTS = (('Germany', 3), ('Poland', 37), ('Ireland', 5), ('Scotland', 46), ('England', 10), ('Canada', 18), ('USA', 15), ('China', 6), ('Korea', 7), ('Japan', 12), ('Tahiti', 3))      # not-found-beats-a-guess: left to right over the tree
ROOT = np.array([CX, 1.78, Z1 + 0.02])                         # where the trunk parts


def crown():
    """167 places in the arch, evenly apart, dealt to the eleven origins by the way they lie from the trunk's fork. -> [(origin, spot)], 11 to a line"""
    q = np.random.default_rng(1923)
    aw, ay, _ = ARCH
    inside = lambda P: (np.abs(P[:, 0]) < aw - 0.17) & ((P[:, 1] < ay) | (np.hypot(P[:, 0], P[:, 1] - ay) < aw - 0.17)) & (P[:, 1] > 1.62 + 0.16 * np.abs(P[:, 0])) & (np.hypot(P[:, 0], P[:, 1] - ROOT[1]) > 0.46)
    n = sum(c for _, c in COUNTS)
    pool = q.uniform([-aw, 1.5], [aw, ay + aw], (60000, 2))
    pool = pool[inside(pool)]
    C = pool[:n].copy()
    for _ in range(60):                                             # each to the middle of what is nearest to it: even, but no grid
        near = np.argmin(((pool[:, None, :] - C[None]) ** 2).sum(axis=2), axis=1) if len(pool) * n < 6e6 else np.concatenate([np.argmin(((p[:, None, :] - C[None]) ** 2).sum(axis=2), axis=1) for p in np.array_split(pool, 12)])
        C = np.array([pool[near == k].mean(axis=0) if (near == k).any() else C[k] for k in range(n)])
    turn_ = np.arctan2(C[:, 1] - ROOT[1], C[:, 0])                   # from the left round to the right
    turn_ = np.where(turn_ < -math.pi / 2, turn_ + TAU, turn_)
    order = np.argsort(-turn_)
    out, k = [], 0
    for i, (_, c) in enumerate(COUNTS):
        out += [(i, C[j]) for j in order[k:k + c]]
        k += c
    return out


def tree():
    """The bronze: a trunk of eleven strands, a bough for each origin, a twig to every leaf."""
    import sculpt as S
    q = rng('tree')
    leaves = crown()
    back = Z1 + 0.10
    spots = []
    grown = []                                                      # every stick: (points, radii)
    for i in range(len(COUNTS)):
        own = [p for j, p in leaves if j == i]
        own.sort(key=lambda p: np.hypot(p[0], p[1] - ROOT[1]))
        mean = np.mean(own, axis=0)
        a = math.atan2(mean[1] - ROOT[1], mean[0])
        foot = np.array([0.105 * math.cos(math.pi * (1 - i / 10)), 1.0])
        nodes = [dict(at=np.array([0.055 * math.cos(math.pi * (1 - i / 10)), ROOT[1] + 0.03 * math.sin(math.pi * i / 10)]), up=None, load=0, depth=0.0)]
        for p in own:
            d = np.hypot(p[0] - nodes[0]['at'][0], p[1] - nodes[0]['at'][1])
            best = min(range(len(nodes)), key=lambda k: np.hypot(*(p - nodes[k]['at'])) + 0.42 * nodes[k]['depth'] + (9 if nodes[k].get('leaf') else 0))
            parent = nodes[best]
            v = p - parent['at']
            far = np.hypot(*v)
            up = best
            steps = max(1, int(far / 0.20))
            bow = 0.10 * far * (1 if (p[0] > 0) else -1) * (0.4 + 0.6 * q.random())
            side = np.array([-v[1], v[0]]) / max(far, 1e-6)
            for s in range(1, steps + 1):
                t = s / (steps + 0.35) if s < steps else 1.0
                end = s == steps
                spot = parent['at'] + v * t + side * bow * math.sin(math.pi * t) * (0 if end else 1)
                if end:
                    spot = p - v / max(far, 1e-6) * 0.045            # to the leaf's foot, not its middle
                nodes.append(dict(at=spot, up=up, load=0, depth=nodes[up]['depth'] + np.hypot(*(spot - nodes[up]['at'])), leaf=end))
                up = len(nodes) - 1
            k = up
            while k is not None:
                nodes[k]['load'] += 1
                k = nodes[k]['up']
            spots.append((i, p, math.atan2(v[1], v[0])))
            del d
        for n in nodes:
            n['r'] = 0.0052 * max(1, n['load']) ** 0.44
            n['z'] = back - 0.05 - 0.10 * min(1.0, n['load'] / 14) - 0.05 * math.sin(3.1 * n['at'][0] + 2.3 * n['at'][1])
        # Sticks: from each leaf down until a node another stick has taken.
        taken = set()
        order = sorted((k for k, n in enumerate(nodes) if n.get('leaf')), key=lambda k: -nodes[k]['depth'])
        longest = None
        for k in order:
            line = [k]
            while nodes[line[-1]]['up'] is not None and line[-1] not in taken:
                taken.add(line[-1])
                line.append(nodes[line[-1]]['up'])
            if len(line) < 2:
                continue
            line = line[::-1]
            if longest is None:
                longest = line
            pts = [np.array([CX + nodes[m]['at'][0], nodes[m]['at'][1], nodes[m]['z']]) for m in line]
            first = nodes[line[1]]['r']
            grown.append((pts, [min(nodes[m]['r'], first * 1.12) for m in line], False))
        # The strand of it in the trunk, down to the shelf, twisting once with the rest.
        top = nodes[0]
        strand = []
        for t in np.linspace(0, 1, 9):
            y = 0.95 + (top['at'][1] - 0.95) * t
            wide = 0.20 * (1 - t) ** 2.2 + 0.085 * (1 - 0.35 * math.sin(math.pi * t))
            b = math.pi * (1 - i / 10) + 1.5 * (1 - t) ** 1.0 * 0.9
            strand.append(np.array([CX + wide * math.cos(b), y, back - 0.10 - 0.62 * wide * abs(math.sin(b)) - 0.05 * (1 - t)]))
        strand[-1] = np.array([CX + top['at'][0], top['at'][1], top['z']])
        r = top['r']
        grown.append((strand, [r * (1.35 - 0.35 * t) + 0.006 for t in np.linspace(0, 1, 9)], True))
        room.spot('bough-%d' % i, [c for p in strand + [np.array([CX + nodes[m]['at'][0], nodes[m]['at'][1], nodes[m]['z']]) for m in longest[1:]] for c in p])
    trunk = []
    for pts, radii, stem in grown:
        if stem:
            trunk.append(S.path(pts, [r * 1.12 for r in radii]))
            continue
        seg = 9 if max(radii) > 0.018 else 6 if max(radii) > 0.010 else 4
        room.add('bronze', tube([tuple(p) for p in pts], [float(r) for r in radii], seg), tone=0.35 + 0.3 * q.random())
    # The trunk: its strands, the body they wind round and the roots over the shelf, one casting.
    trunk.append(S.path([(CX, 0.94, back - 0.115), (CX, 1.10, back - 0.105), (CX, 1.40, back - 0.095), (CX, 1.72, back - 0.085)], [0.130, 0.090, 0.066, 0.040]))
    for k in range(9):
        a = math.pi * (k + 0.5) / 9 + 0.2 * (q.random() - 0.5)
        long = 0.26 + 0.22 * q.random()
        pts = [(CX + (0.05 + (0.07 + long) * u) * math.cos(a) + 0.030 * math.sin(6 * u + k), 0.957 + 0.125 * (1 - u) ** 2.6, back - 0.10 - (0.02 + 0.60 * long * u) * math.sin(a)) for u in np.linspace(0, 1, 9)]
        trunk.append(S.path(pts, [0.044 * (1 - u) ** 0.8 + 0.006 for u in np.linspace(0, 1, 9)]))
    solid = S.within(S.blend(0.026, *trunk), S.slab((CX - 1.0, 0.951, back - 0.9), (CX + 1.0, 2.6, back + 0.4)))
    room.add('bronze', faces.cut(solid, 0.0085, 2900 if DAY else 2500), tone=0.4)
    # The leaves' places: the site hangs glass there. 162 with an origin, the four at the root, and one lead at the edge.
    flat = []
    for i, p, a in spots:
        flat += [CX + p[0], p[1], back - 0.155 - 0.035 * q.random()]
    for x, y in ((-0.075, 1.30), (0.075, 1.30), (-0.095, 1.50), (0.095, 1.50)):
        flat += [CX + x, y, back - 0.245]
    flat += [CX + 1.66, 1.66, back - 0.16]
    room.spot('leaves', flat)
    room.add('bronze', tube([(CX + 1.38, 1.98, back - 0.07), (CX + 1.52, 1.82, back - 0.08), (CX + 1.62, 1.735, back - 0.13), (CX + 1.655, 1.722, back - 0.158)], [0.007, 0.006, 0.005, 0.004], 5))


def threads():
    """Eleven threads come down from the trunk over the shelf's edge to a bronze weight each: the site draws the thread, and pulls."""
    y, zf = SHELF[3], SHELF[2]
    room.add('bronze', tube([(CX - 1.0, y + 0.075, zf + 0.045), (CX + 1.0, y + 0.075, zf + 0.045)], 0.011, 12))
    for s in (-1, 1):
        room.add('bronze', lathe([(0, 0), (0.036, 0), (0.038, 0.008), (0.018, 0.022), (0.012, 0.045), (0.018, 0.062), (0.020, 0.080), (0.012, 0.094), (0, 0.098)], 20), at(CX + s * 1.0, y, zf + 0.045))
    for i in range(11):
        x = CX - 0.875 + 0.175 * i
        room.add('gilt', geo(turn(ring(0.017, 0.0045, 10, 4), 'z', 90)), at(x, y + 0.075, zf + 0.045))
        w = at(x, 0.56, zf - 0.045)
        room.pivot('weight-%d' % i, (x, 0.56, zf - 0.045))
        room.add('bronze', lathe([(0, -0.115), (0.020, -0.100), (0.031, -0.060), (0.026, -0.018), (0.010, 0.008), (0.013, 0.024), (0, 0.034)], 10), w, to='weight-%d' % i, tone=0.15 + 0.07 * i)


def offerings():
    """What has been set down on the shelf: lamps, a dish of figs, a flask, a garland, a box; and who keeps the tree's foot."""
    y = SHELF[3]
    q = rng('offerings')
    for k, (x, z, yaw) in enumerate(((13.92, 94.10, 60), (14.95, 94.22, 100), (17.26, 94.00, 80), (18.12, 94.08, 130))):
        lamp(at(x, y, z, yaw), 1.0, k)
    M = at(14.42, y, 94.16)
    room.add('bronze', bowl(0.16, 0.075), M)
    fig = geo(lathe([(0, 0), (0.024, 0.004), (0.033, 0.022), (0.026, 0.042), (0.009, 0.058), (0, 0.068)], 9))
    for k in range(9):
        a = 2.4 * k
        room.add('porphyry', fig, M @ shift(0.085 * math.sqrt(k / 9) * math.cos(a) * 1.2, 0.045 + 0.022 * (k < 3), 0.085 * math.sqrt(k / 9) * math.sin(a) * 1.2) @ rot('x', 40 * math.sin(a)) @ rot('z', 40 * math.cos(3 * a)), tone=q.random())
    room.add('glass', jug(0.24, 0.062, 0.020, 0.036), at(17.42, y, 94.24))
    room.add('verde', lathe([(0, 0), (0.046, 0), (0.050, 0.006), (0.060, 0.022), (0.072, 0.045), (0.079, 0.072), (0.079, 0.098), (0.070, 0.126), (0.052, 0.152), (0.036, 0.170), (0.029, 0.184), (0.029, 0.198), (0.036, 0.210), (0.044, 0.215), (0.038, 0.216), (0.022, 0.196), (0, 0.19)], 30), at(17.62, y, 94.06))
    # A box for a lock of hair, its lid ajar; a folded letter under a stone.
    room.add('oak', block(-0.13, 0.13, 0, 0.09, -0.08, 0.08, bevel=0.006), at(13.72, y, 94.32, 20), grain='x')
    room.add('oak', block(-0.135, 0.135, 0, 0.018, -0.085, 0.085, bevel=0.005), at(13.72, y + 0.092, 94.32, 20) @ rot('x', -14), grain='x')
    room.add('bronze', [block(x - 0.008, x + 0.008, -0.002, 0.094, -0.084, 0.084, bevel=0.002) for x in (-0.09, 0.09)], at(13.72, y, 94.32, 20))
    room.add('parch', [block(-0.10, 0.10, 0.003 * k, 0.003 * k + 0.002, -0.07, 0.07, bevel=0) for k in range(3)], at(18.30, y, 94.36, -15))
    keeper()


def keeper():
    """At the tree's foot: by day the household's serpent in bronze, drinking from its bowl; after hours a small old dragon, asleep round it."""
    import sculpt as S
    y = SHELF[3]
    M = at(16.62, y, 94.12, 0)
    if DAY:
        line = S.curve([(0.20, 0.022, 0.10), (0.02, 0.024, 0.17), (-0.17, 0.024, 0.08), (-0.14, 0.024, -0.09), (0.06, 0.026, -0.12), (0.17, 0.035, -0.02), (0.08, 0.070, 0.07), (-0.05, 0.090, 0.03), (-0.04, 0.150, -0.02), (0.02, 0.240, 0.0), (-0.01, 0.315, 0.02), (-0.075, 0.330, 0.045)], 5)
        body = S.path(line, S.along([0.004, 0.012, 0.018, 0.022, 0.024, 0.024, 0.023, 0.021, 0.019, 0.017, 0.016, 0.014], len(line)))
        skull = S.blend(0.010, S.ell((-0.080, 0.333, 0.048), (0.027, 0.0155, 0.022), (0, -30, 0)), S.ell((-0.105, 0.327, 0.062), (0.022, 0.0095, 0.0145), (0, -30, 0)))
        skull = S.carve(skull, S.path([(-0.080, 0.324, 0.075), (-0.108, 0.3225, 0.080), (-0.129, 0.322, 0.070), (-0.118, 0.3225, 0.046), (-0.092, 0.324, 0.030)], 0.0016), 0.002)
        comb = [S.path([(-0.062 + 0.020 * k, 0.343 - 0.004 * k, 0.040 - 0.008 * k), (-0.050 + 0.022 * k, 0.368 - 0.006 * k, 0.034 - 0.008 * k)], [0.006, 0.0015]) for k in range(3)]
        scales = [S.path([tuple(np.array(line[k]) + [0, 0.0185, 0]), tuple(np.array(line[k + 1]) + [0, 0.0200, 0])], [0.0062, 0.0025]) for k in range(8, len(line) - 6, 2)]
        room.add('copper', faces.cut(S.blend(0.006, S.blend(0.012, body, skull), *comb, *scales), 0.0042, 2300), M, tone=0.6)
        room.add('gilt', [ball(0.0042, (-0.0955 + 0.0, 0.3370, 0.0735), 1), ball(0.0042, (-0.0845, 0.3370, 0.0290), 1)], M)
        room.add('gilt', bowl(0.062, 0.034, 20), at(16.44, y, 94.02))
        return
    hide, horns, eyes = coiled(2400)
    M = at(16.74, y, 94.27, 196, 0.86)                                # behind the threads' bar, clear of the lamps
    room.add('scale', hide, M)
    room.add('horn', horns, M)
    room.add('eye', eyes, M)


def lamp(M, size=1.0, k=0, lit=True, watts=1.0):
    """A bronze lamp with one spout: a round body, a leaf over its handle, a flame at its nose."""
    S_ = M @ np.diag([size, size, size, 1.0])
    room.add('bronze', lathe([(0.040, 0), (0.030, 0.014), (0.056, 0.034), (0.063, 0.052), (0.040, 0.073), (0.028, 0.067), (0, 0.066)], 16), S_)
    room.add('bronze', tube([(0.045, 0.046, 0), (0.090, 0.050, 0), (0.118, 0.060, 0)], [0.024, 0.016, 0.017], 8), S_)
    room.add('bronze', geo(turn(ring(0.026, 0.006, 10, 4), 'x', 90)), S_ @ shift(-0.080, 0.060, 0))
    if lit:
        LIT.extend((S_ @ np.array([0.120, 0.064, 0, 1.0]))[:3])         # where its flame stands: the site draws it
        NIGHTS.append(((S_ @ np.array([0.120, 0.112, 0, 1.0]))[:3], watts))


NIGHTS = []                                                    # where the lamps' light comes from, and how strong
LIT = []                                                       # and where their flames stand


# -- the flame in the middle

def flame():
    x, z = FLAME
    M = at(x, 0, z)
    room.add('marble', lathe([(0, 0), (0.42, 0), (0.42, 0.055), (0.405, 0.075), (0, 0.075)], 44), M)
    # Three legs, a lion's foot to each, a ring that holds them, a wide bowl on their shoulders.
    for k in range(3):
        L = M @ rot('y', 120 * k + 30)
        leg = [(0.245, 0.075, 0.034), (0.262, 0.098, 0.036), (0.235, 0.125, 0.022), (0.195, 0.22, 0.015), (0.175, 0.36, 0.0145), (0.190, 0.52, 0.016), (0.235, 0.66, 0.020), (0.285, 0.74, 0.024), (0.300, 0.80, 0.020)]
        room.add('bronze', tube([(r, y, 0) for r, y, _ in leg], [w for *_, w in leg], 12), L, tone=0.3)
        room.add('bronze', [tube([(0.262, 0.100, s * 0.012), (0.292, 0.092, s * 0.019), (0.305, 0.078, s * 0.021)], [0.014, 0.013, 0.007], 7) for s in (-1, 0, 1)], L, tone=0.3)
        room.add('gilt', join(ball(0.030, (0.312, 0.795, 0), 2, (0.8, 1.15, 0.9)), ball(0.016, (0.336, 0.785, 0), 1), *[ball(0.012, (0.318, 0.822, s * 0.020), 1) for s in (-1, 1)]), L)
        room.add('bronze', tube([(0.0, 0.36, 0), (0.176, 0.36, 0)], 0.008, 7), L)
    room.add('bronze', geo(ring(0.176, 0.010, 40, 7)).xf(shift(0, 0.36, 0)), M)
    room.add('bronze', lathe([(0, 0.70), (0.10, 0.70), (0.13, 0.715), (0.25, 0.765), (0.315, 0.83), (0.345, 0.845), (0.350, 0.862), (0.330, 0.868), (0.300, 0.830)], 32), M)
    room.add('gilt', [ball(0.0125, (0.346 * math.cos(a), 0.853, 0.346 * math.sin(a)), 0) for a in (TAU * k / 20 for k in range(20))], M)
    q = rng('coals')
    room.add('coal', lathe([(0, 0.852), (0.12, 0.850), (0.22, 0.845), (0.322, 0.846)], 28), M)
    for k in range(34):
        a, d = q.random() * TAU, 0.27 * math.sqrt(q.random())
        bm = ball(0.028 + 0.018 * q.random(), (0, 0, 0), 0)
        for v in bm.verts:
            v.co *= 1 + 0.5 * (q.random() - 0.5)
        room.add('ember' if d < 0.19 or k % 3 == 0 else 'coal', bm, M @ shift(d * math.cos(a), 0.850 + 0.030 * (1 - d / 0.27) + 0.016 * q.random(), d * math.sin(a)), ghost=d < 0.19)
    for k in range(4):
        room.add('oakdark', tube([(0, 0, -0.17), (0.01, 0.012, 0), (0, 0, 0.17)], [0.022, 0.026, 0.019], 8), M @ shift(0.02 * k - 0.03, 0.892 + 0.014 * k, 0) @ rot('y', 42 * k + 10) @ rot('x', 9 * (-1) ** k), grain='z')
    # Beside it on the step: tongs, and a dish of incense.
    room.add('ironworn', tube([(-0.18, 0.082, 0), (0, 0.084, 0.006), (0.18, 0.082, 0)], 0.006, 6), M @ shift(-0.05, 0, -0.33) @ rot('y', 14))
    room.add('clay', bowl(0.055, 0.035, 18), M @ shift(0.24, 0.076, -0.24))


# -- the ancestors in their cupboards

FOLK = ('bear', 'fox', 'owl', 'hare', 'badger', 'fox')


def bust(M, k):
    """After hours, those whose places by the shrine's side stand empty: a marble portrait on its foot."""
    skin, foot = faces.portrait(FOLK[k], (8, -10, 0, -8, 16, -16)[k], 1500)
    B = M @ shift(0, 0.330 * 1.28, 0.02) @ np.diag([1.28, 1.28, 1.28, 1.0])
    room.add('statuary', skin, B, tone=0.6)
    room.add('statuary', foot, B, tone=0.4)


def mask(M, k):
    """By day: a face in wax, taken from the dead, on its dark board, a gilt wreath on its hair."""
    F = M @ shift(0, 0.50, 0.0) @ np.diag([1.86, 1.86, 1.86, 1.0])
    room.add('imago', faces.mask(k, 2250), F, tone=0.30 + 0.12 * k)
    a_, b_, cy = 0.31, 0.385, 0.50
    room.add('verde', prism([(a_ * math.cos(a), cy + b_ * math.sin(a)) for a in (TAU * i / 32 for i in range(32))], -0.035, -0.010, 'z', 0), M, tone=0.3, dice=0.2, only=[tuple(M[:3, 2])])
    room.add('gilt', loft([[((a_ + o) * math.cos(a), cy + (b_ + o) * math.sin(a), z) for o, z in ((-0.014, -0.012), (0.000, 0.008), (0.018, -0.030))] for a in (TAU * i / 36 for i in range(36))], loop=True), M)

    def add(c, along, wide, out):
        for a, b in faces.leaf(c, along, wide, out, 0.046, 0.0120):
            room.add('gilt', strip(a, b, lambda m: tuple(out)), F)
    faces.wreath(add)


def cupboard(M, wide, k, blank=False):
    """One cupboard, its back to the wall at z = 0 and its face at z = 0.48: pigeonholes of records below, a face behind an arch above."""
    d, h, w = 0.48, 2.42, wide / 2
    t = 0.035
    room.add('walnutdark', [block(-w, -w + t, 0, h, 0, d, bevel=0), block(w - t, w, 0, h, 0, d, bevel=0), block(-w, w, h - t, h, 0, d, bevel=0)], M, dice=0.8)
    room.add('rubro', block(-w + t, w - t, 1.06, h - t, 0.0, 0.02, bevel=0), M, dice=0.25, only=[tuple(M[:3, 2])], tone=0.5)      # the niche is painted red, as a household's was
    room.add('rubro', [block(-w + t, -w + t + 0.003, 1.066, h - t, 0.02, d - 0.036, bevel=0), block(w - t - 0.003, w - t, 1.066, h - t, 0.02, d - 0.036, bevel=0)], M, dice=0.25, only=[tuple(M[:3, 0]), tuple(-M[:3, 0])], tone=0.5)
    room.add('walnut', block(-w + t, w - t, 0.02, 1.06, 0.0, 0.075, bevel=0), M, only=[tuple(M[:3, 2])])
    room.add('walnut', [block(-w - 0.01, w + 0.01, 0, 0.11, 0, d + 0.02, bevel=0.010), block(-w + t, w - t, 1.02, 1.065, 0.02, d - 0.01, bevel=0.007)], M, grain='x', dice=0.4)
    # Two half columns and an arch between them, cut from a board; a moulded top with a gilt line.
    r, spring = w - 0.10, 2.20 - (w - 0.10)
    face = [(-w, 1.06), (-w + 0.095, 1.06), *[(-r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, math.pi, 17)], (w - 0.095, 1.06), (w, 1.06), (w, h), (-w, h)]
    room.add('walnut', prism(face, d - 0.035, d, 'z', 0.004), M, grain='x', dice=0.5)
    room.add('gilt', loft([[(-(r + o) * math.cos(a), spring + (r + o) * math.sin(a), d + z) for o, z in ((0.004, 0.0), (0.008, 0.010), (0.020, 0.010), (0.024, 0.0))] for a in np.linspace(0, math.pi, 17)]), M)
    for s in (-1, 1):
        room.add('walnut', lathe([(0.044, 1.075), (0.044, 1.10), (0.028, 1.125), (0.026, 1.40), (0.023, spring - 0.05)], 12), M @ shift(s * (w - 0.048), 0, d + 0.004))
        room.add('gilt', lathe([(0.023, spring - 0.05), (0.030, spring - 0.035), (0.026, spring - 0.02), (0.044, spring + 0.005), (0.044, spring + 0.025)], 12), M @ shift(s * (w - 0.048), 0, d + 0.004))
    for prof, mat in (([(0, 0), (0.02, 0), (0.028, 0.03), (0.060, 0.055), (0.078, 0.085), (0.078, 0.105), (0, 0.105)], 'walnut'), ([(0, 0.026), (0.036, 0.026), (0.036, 0.038), (0, 0.038)], 'gilt')):
        rings = [[(-w - o, h + y, 0) for o, y in prof], [(-w - o, h + y, d + o) for o, y in prof], [(w + o, h + y, d + o) for o, y in prof], [(w + o, h + y, 0) for o, y in prof]]
        room.add(mat, loft(rings), M, grain='x')
    # A gilt palmette on its corners.
    for s in (-1, 1):
        room.add('gilt', [tube([(s * (w - 0.02) + 0.010 * j, h + 0.105, d - 0.03), (s * (w - 0.02) + 0.045 * j, h + 0.165 - 0.012 * abs(j), d - 0.03), (s * (w - 0.02) + 0.062 * j, h + 0.225 - 0.034 * abs(j), d - 0.025)], [0.012, 0.016, 0.003], 4) for j in (-1.4, 0, 1.4)], M)
    pigeonholes(M, w, d, t, k)
    N = M @ shift(0, 1.065, 0.20)
    if blank:
        return
    (mask if DAY else bust)(M @ shift(0, 1.065 if DAY else 1.10, 0.07 if DAY else 0.235), k)
    room.add('gilt', block(-0.15, 0.15, 0, 0.055, 0, 0.012, bevel=0.004), M @ shift(0, 1.085, d - 0.050) @ rot('x', -16))
    lamp(N @ shift(-w + 0.19, 0, 0.17) @ rot('y', 35), 0.72, k, watts=3.4 if DAY else 1.9)


def pigeonholes(M, w, d, t, k):
    q = rng(('holes', k))
    rows, cols = 3, max(3, round(wide_of(w) / 0.28))
    x0, x1, y0, y1 = -w + t, w - t, 0.11, 1.02
    room.add('walnut', [block(x0, x1, y - 0.011, y + 0.011, 0.02, d - 0.015, bevel=0) for y in np.linspace(y0, y1, rows + 1)[1:-1]], M, grain='x', dice=0.5)
    room.add('walnut', [block(x - 0.011, x + 0.011, y0, y1, 0.02, d - 0.018, bevel=0) for x in np.linspace(x0, x1, cols + 1)[1:-1]], M, dice=0.5)
    dx, dy = (x1 - x0) / cols, (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            cx, cy = x0 + dx * (i + 0.5), y0 + dy * j + 0.012
            kind = q.random()
            if kind < 0.16:                                          # an empty one is dark
                continue
            if kind < 0.34:                                          # tablets on edge
                for n in range(int(3 + 2 * q.random())):
                    u = cx - dx * 0.36 + 0.030 * n
                    room.add(('walnut', 'walnutdark', 'leather')[int(3 * q.random())], block(u, u + 0.021, cy, cy + dy * (0.66 + 0.16 * q.random()), 0.10, d - 0.05 - 0.05 * q.random(), bevel=0), M, grain='y')
                continue
            r = 0.024 + 0.008 * q.random()
            row = [(a, 0) for a in range(4)] + [(a + 0.5, 1) for a in range(3)] + [(a + 1, 2) for a in range(2)]
            for a, b in row[:int(3 + 5 * q.random())]:
                x, y = cx + (a - 1.5) * 2.08 * r, cy + r + b * 1.76 * r
                z = d - 0.045 - 0.055 * q.random()
                if abs(x - cx) > dx / 2 - r - 0.012:
                    continue
                end = lathe([(0, -0.010), (r, -0.002), (r, -0.12)], 9)
                room.add('parch', geo(turn(end, 'x', 90)), M @ shift(x, y, z), tone=0.2 + 0.7 * q.random())
                if q.random() < 0.35:                                # its tag hangs out
                    room.add('rubro' if q.random() < 0.5 else 'parch', strip([(-0.011, 0, 0), (0.011, 0, 0)], [(-0.011, -0.050, 0.006), (0.011, -0.050, 0.006)], lambda m: (0, 0, 1)), M @ shift(x, y - r * 0.3, z + 0.012) @ rot('z', 14 * (q.random() - 0.5)))


def wide_of(w):
    return 2 * w - 0.07


def cupboards():
    for k, z in enumerate((93.33, 92.10, 90.87)):
        cupboard(at(X0, 0, z, 90), 1.21, k)
    cupboard(at(X1, 0, 90.75, -90), 0.98, 3)
    z = 93.45
    M = at(X1, 0, z, -90)
    cupboard(M, 0.98, 6, blank=True)
    # The last one's two doors, which the site opens; and in it a lamp before a board with nothing on it.
    w, d = 0.49, 0.48
    r, spring = w - 0.10, 2.20 - (w - 0.10)
    for s, name in ((-1, 'blank-a'), (1, 'blank-b')):
        hinge = M @ np.array([s * (w - 0.094), 0, d - 0.045, 1.0])
        room.pivot(name, hinge[:3])
        top = [(s * r * math.cos(a), spring + r * math.sin(a) - 0.004) for a in np.linspace(0, math.pi / 2, 9)]
        leaf = [(s * 0.003, 1.072), (s * (w - 0.100), 1.072), *top[:-1], (s * 0.003, top[-1][1])]
        away = (-0.42 * M[0, 2] * 0, 0.0, 0.0)
        room.add('oak', prism(leaf, d - 0.062, d - 0.040, 'z', 0.003), M, to=name, lit_at=away)
        inset = [(s * 0.045, 1.13), (s * (w - 0.150), 1.13), *[(s * (r - 0.055) * math.cos(a), spring + (r - 0.055) * math.sin(a)) for a in np.linspace(0.12, math.pi / 2 - 0.13, 7)]]
        room.add('verde', prism(inset, d - 0.044, d - 0.034, 'z', 0.003), M, to=name)
        room.add('gilt', tube([(*p, d - 0.036) for p in inset + inset[:1]], 0.0042, 5), M, to=name)
        room.add('gilt', join(ball(0.013, (s * 0.024, 1.52, d - 0.030), 2), tube([(s * 0.024 + 0.020 * math.sin(a), 1.498 + 0.020 * math.cos(a), d - 0.022) for a in (TAU * k / 14 for k in range(15))], 0.0032, 5)), M, to=name)
    room.add('oakdark', prism([(0.28 * math.cos(a), 0.50 + 0.385 * math.sin(a)) for a in (TAU * i / 28 for i in range(28))], -0.035, -0.010, 'z', 0), M @ shift(0, 1.065, 0.07))
    room.add('gilt', loft([[((0.28 + o) * math.cos(a), 0.50 + (0.385 + o) * math.sin(a), zz) for o, zz in ((-0.012, -0.012), (0.000, 0.004), (0.014, -0.030))] for a in (TAU * i / 28 for i in range(28))], loop=True), M @ shift(0, 1.065, 0.07))
    room.spot('blank', (M @ np.array([0, 1.565, 0.063, 1.0]))[:3])
    lamp(M @ shift(-0.20, 1.065, 0.29) @ rot('y', 35), 0.72, watts=3.4 if DAY else 1.9)


# -- the act under its lens, and the map

def desk():
    x, z = 19.22, 92.10
    M = at(X1, 0, z, -90)                                           # its back to the wall; the reader stands at +z of it
    # A sloped top on two turned legs and a cupboard foot.
    room.add('walnut', [block(-0.60, 0.60, 0.78, 0.84, 0.03, 0.42, bevel=0.010)], M, grain='x', dice=0.35)
    room.add('walnutdark', [block(-0.56, 0.56, 0.10, 0.78, 0.04, 0.30, bevel=0.006)], M, grain='y', dice=0.4)
    room.add('walnut', [block(-0.60, 0.60, 0, 0.10, 0.02, 0.36, bevel=0.012)], M, grain='x', dice=0.5)
    for s in (-1, 0, 1):
        room.add('walnut', lathe([(0, 0.10), (0.040, 0.10), (0.040, 0.14), (0.026, 0.165), (0.036, 0.22), (0.030, 0.40), (0.024, 0.58), (0.036, 0.63), (0.026, 0.66), (0.040, 0.70), (0.040, 0.78)], 12), M @ shift(s * 0.545, 0, 0.345), dice=0.6)
    for a, b in ((-0.50, -0.045), (0.045, 0.50)):
        room.add('walnut', [block(p, q, u, v, 0.295, 0.325, bevel=0.005) for p, q, u, v in ((a, b, 0.16, 0.22), (a, b, 0.66, 0.72), (a, a + 0.06, 0.22, 0.66), (b - 0.06, b, 0.22, 0.66))], M, grain='x')
    # The reading slope.
    T = M @ shift(0, 0.84, 0.40) @ rot('x', 24)                      # its near edge low
    room.add('walnut', block(-0.56, 0.56, 0.012, 0.045, -0.40, 0.0, bevel=0), T, grain='x', dice=0.09, only=[tuple(T[:3, 1])])
    room.add('walnut', block(-0.56, 0.56, 0.030, 0.075, -0.018, 0.014, bevel=0.006), T, grain='x')
    room.add('walnutdark', prism([(0.02, 0.84), (0.385, 0.84), (0.02, 1.01)], -0.54, 0.54, 'x'), M)
    # The act: two pages of a register, their edges lifting, held by two lead weights.
    for s in (-1, 1):
        rows = [[(s * u * 0.300 + 0.012, 0.047 + 0.012 * math.sin(math.pi * u) ** 1.5 + (0.010 * u ** 6), -0.375 + v * 0.345) for u in np.linspace(0, 1, 9)] for v in (0.0, 0.5, 1.0)]
        for a, b in zip(rows, rows[1:]):
            room.add('parch', strip([tuple(p) for p in a], [tuple(p) for p in b], lambda m: (0, 1, 0)), T, tone=0.62)
    room.add('leather', block(-0.305, 0.330, 0.044, 0.049, -0.385, -0.022, bevel=0.002), T)
    room.spot('act', (T @ np.array([0.012, 0.066, -0.2025, 1.0]))[:3])
    room.spot('act-u', T[:3, 0])
    room.spot('act-v', -T[:3, 2])
    # Ink, a pen, a rule, wax.
    room.add('bronze', lathe([(0, 0), (0.034, 0), (0.036, 0.008), (0.030, 0.030), (0.034, 0.052), (0.026, 0.058), (0.016, 0.054), (0, 0.040)], 22), T @ shift(0.455, 0.045, -0.28))
    room.add('straw', tube([(0.41, 0.052, -0.06), (0.50, 0.056, -0.20)], [0.002, 0.004], 7), T)
    room.add('ironworn', block(-0.50, -0.475, 0.045, 0.050, -0.34, -0.05, bevel=0.001), T, grain='z')
    room.add('rubro', join(cylinder(0.018, 0.012, (0, 0, 0), 18, 0.004)), T @ shift(-0.42, 0.052, -0.09))
    # The lens: a disc of glass in a gilt hoop on a jointed arm, which the site swings over the page.
    foot = T @ np.array([-0.40, 0.045, -0.33, 1.0])
    room.add('bronze', lathe([(0, 0), (0.042, 0), (0.044, 0.010), (0.022, 0.022), (0.010, 0.040), (0.010, 0.215), (0.016, 0.225), (0.016, 0.245), (0, 0.250)], 22), at(*foot[:3]))
    p = foot[:3] + [0, 0.235, 0]
    room.pivot('lens', p)
    mid = (T @ np.array([-0.150, 0.19, -0.200, 1.0]))[:3]
    L = np.eye(4)
    L[:3, :3], L[:3, 3] = T[:3, :3], mid
    room.add('bronze', tube([tuple(p), tuple(p * 0.5 + mid * 0.5 + [0, 0.055, 0]), tuple(mid + L[:3, :3] @ np.array([-0.110, 0.004, -0.062]))], [0.008, 0.007, 0.006], 9), to='lens')
    room.add('bronze', ball(0.014, tuple(p), 1), to='lens')
    room.add('gilt', loft([[((0.128 + o) * math.cos(a), yy, (0.128 + o) * math.sin(a)) for o, yy in ((0, -0.010), (0.010, -0.007), (0.013, 0.0), (0.010, 0.007), (0, 0.010))] for a in (TAU * k / 32 for k in range(32))], loop=True), L, to='lens')
    room.spot('lens', mid)
    # The map over it, in a frame of walnut and gilt.
    y0, y1, a, b = 1.42, 2.36, -0.60, 0.60
    room.add('parch', block(a, b, y0, y1, 0.030, 0.034, bevel=0), M, dice=0.3, only=[tuple(M[:3, 2])], tone=0.45)
    for u0, u1, v0, v1 in ((a - 0.07, b + 0.07, y0 - 0.07, y0), (a - 0.07, b + 0.07, y1, y1 + 0.07), (a - 0.07, a, y0, y1), (b, b + 0.07, y0, y1)):
        room.add('walnutdark', block(u0, u1, v0, v1, 0.0, 0.065, bevel=0.012), M, grain='x' if u1 - u0 > 0.5 else 'y', dice=0.4)
    room.add('gilt', [tube([(a - 0.004, v, 0.050), (b + 0.004, v, 0.050)], 0.007, 7) for v in (y0 - 0.004, y1 + 0.004)] + [tube([(u, y0 - 0.004, 0.050), (u, y1 + 0.004, 0.050)], 0.007, 7) for u in (a - 0.004, b + 0.004)], M)
    room.spot('map', (M @ np.array([0, (y0 + y1) / 2, 0.036, 1.0]))[:3])


def stand(M, high=1.12):
    """A marble stand with a field of red stone in its face."""
    room.add('marble', [block(-0.21, 0.21, 0, 0.08, -0.17, 0.17, bevel=0.012), block(-0.175, 0.175, 0.08, 0.13, -0.14, 0.14, bevel=0.010), prism([(-0.14, 0.13), (0.14, 0.13), (0.165, high - 0.06), (-0.165, high - 0.06)], -0.12, 0.12, 'z', 0.008), block(-0.20, 0.20, high - 0.06, high, -0.155, 0.155, bevel=0.012)], M, dice=0.4)
    room.add('porphyry', prism([(-0.098, 0.24), (0.098, 0.24), (0.114, high - 0.18), (-0.114, high - 0.18)], 0.116, 0.128, 'z', 0.004), M)


def corners():
    """In each corner by the door a stand: by day a tall bronze lamp, after hours another of the ancestors, who looks to the tree."""
    for s, k in ((-1, 4), (1, 5)):
        M = at(CX + s * 2.72, 0, 89.92, -s * 52)
        stand(M)
        if not DAY:
            bust(M @ shift(0, 1.12, 0), k)
            continue
        room.add('bronze', lathe([(0, 1.12), (0.090, 1.12), (0.094, 1.135), (0.050, 1.155), (0.022, 1.18), (0.030, 1.20), (0.017, 1.23), (0.014, 1.55), (0.018, 1.58), (0.036, 1.60), (0.080, 1.625), (0.085, 1.645), (0, 1.640)], 24), M)
        lamp(M @ shift(0, 1.645, 0) @ rot('y', 60 * s), 1.0)


def goddess():
    """At the tree's left, by the marriage act: the goddess of marriage, looking down at whoever stands there. The museum's scan of a real head (scan.py, ../SOURCES.md)."""
    x, y, z, yaw = GODDESS
    G = at(x, y, z, yaw)
    M = G @ shift(0, -y, -0.055)                                    # her foot is behind her head, which leans
    stand(M, y)
    room.pivot('bust', (x, y, z))
    skin = cast('hera-barberini')
    up = skin.V[skin.L][:, 1] / 0.58
    skin.K = np.maximum(np.where(up < 0.5, 7 / 12, skin.K), np.where(up < 0.63, 5 / 12, 2 / 12))      # the scan was looked at from round the head: how deep her neck and breast lie it does not know; and no dirt about her mouth
    # The foot is turned, and in the scan's few triangles it was no longer round: the same outline, drawn.
    tri = skin.L.reshape(-1, 3)
    kept = ~np.all(skin.V[tri][:, :, 1] < 0.110, axis=1)
    skin = type(skin)(skin.V, tri[kept], skin.N.reshape(-1, 3, 3)[kept].reshape(-1, 3), skin.K.reshape(-1, 3)[kept].ravel(), skin.ramp, skin.finish)
    room.add('statuary', skin, G, to='bust')
    room.add('statuary', lathe([(0.0905, 0), (0.0945, 0.007), (0.0925, 0.019), (0.080, 0.029), (0.061, 0.037), (0.0542, 0.052), (0.0542, 0.071), (0.0600, 0.083), (0.0705, 0.088), (0.0705, 0.095), (0.060, 0.106), (0.048, 0.110)], 26), G @ shift(-0.0025, 0, -0.0521), to='bust', tone=0.62)
    room.close = ['bust']
    room.spot('name', (M @ np.array([0, y - 0.32, 0.1295, 1.0]))[:3])
    room.spot('name-u', M[:3, 0])


def hung():
    """Four bronze lamps on long chains from the vault, each with three flames: one each side of the fire, one before the old painting, one before the goddess."""
    for x, y, z in ((CX - 1.95, 2.75, 91.55), (CX + 1.95, 2.75, 91.55), *WALLED):
        M = at(x, y, z, 20)
        room.add('bronze', lathe([(0, -0.085), (0.018, -0.080), (0.022, -0.062), (0.045, -0.050), (0.105, -0.012), (0.125, 0.020), (0.116, 0.040), (0.070, 0.050), (0.030, 0.085), (0, 0.105)], 22 if z < 93 else 14), M)
        for j in range(3):
            S_ = M @ rot('y', 120 * j)
            room.add('bronze', tube([(0.100, 0.0, 0), (0.158, 0.006, 0), (0.192, 0.020, 0)], [0.032, 0.022, 0.021], 8 if z < 93 else 6), S_)
            LIT.extend((S_ @ np.array([0.196, 0.030, 0, 1.0]))[:3])
            HANGING.append(((S_ @ np.array([0.196, 0.075, 0, 1.0]))[:3], (2.6 if DAY else 1.0) if z > 93 else 1.0))
            room.add('bronze', tube([(0.112, 0.036, 0.0), (0.012, 0.52, 0.0)], 0.0036, 5), S_ @ rot('y', 60))
        top = SPRING + math.sqrt(R * R - (x - CX) ** 2) + 0.1
        room.add('bronze', [tube([(x, y + 0.51, z), (x, top, z)], 0.0045, 5), *[ball(0.012, (x, y + 0.56 + 0.42 * k, z), 0, (1, 1.8, 1)) for k in range(int((top - y - 0.6) / 0.42) if z < 93 else 0)]])
        if z > 93:                                                  # what their chains hang from
            room.add('gilt', ball(0.045, (x, top - 0.085, z), 1, (1, 0.6, 1)))


HANGING = []                                                   # where the flames of those are, and how strong
WALLED = ((13.12, 2.78, 93.59), (18.82, 2.78, 93.59))          # the two at the back wall, under the vault's last rib but one


def litter():
    """On the floor: petals before the shelf, a leather bucket of rolls, a stool at the desk's end, a roll somebody dropped."""
    q = rng('litter')
    for k in range(34):
        a, d = TAU * q.random(), 1.15 * math.sqrt(q.random())
        x, z = CX + 1.5 * d * math.cos(a), 93.45 - 0.55 * abs(d * math.sin(a))
        room.add('rubro' if k % 4 else 'giallo', strip([(-0.017, 0.007, 0.0), (0.0, 0.003, -0.012), (0.017, 0.008, 0.0)], [(-0.017, 0.007, 0.001), (0.0, 0.003, 0.012), (0.017, 0.008, 0.001)], lambda m: (0, 1, 0)), at(x, 0.0, z, 360 * q.random(), 0.8 + 0.5 * q.random()))
    M = at(18.86, 0, 91.36, 12)
    room.add('leather', lathe([(0, 0), (0.100, 0), (0.104, 0.012), (0.110, 0.30), (0.114, 0.306), (0.106, 0.306), (0.100, 0.02)], 20), M)
    room.add('bronze', [geo(ring(0.108, 0.005, 28, 5)).xf(shift(0, y, 0)) for y in (0.06, 0.25)], M)
    for k in range(7):
        a = TAU * k / 6
        r = 0.027
        off = 0.0 if k == 6 else 0.064
        room.add('parch', lathe([(r, 0.02), (r, 0.36 + 0.03 * (k % 3)), (r * 0.7, 0.366 + 0.03 * (k % 3)), (r * 0.3, 0.355 + 0.03 * (k % 3)), (0, 0.355 + 0.03 * (k % 3))], 12), M @ shift(off * math.cos(a), 0, off * math.sin(a)) @ rot('x', 3 * math.cos(a)), tone=q.random())


def lights():
    x, z = FLAME
    if DAY:
        room.point(FIRE, (x, 1.14, z), 46, 0.12)
        for p, w in NIGHTS:
            room.point(FIRE, p, 6.5 * w, 0.015)
        for p, w in HANGING:
            room.point(FIRE, p, 2.4 * w, 0.015)
        room.sun(HIGH, SUN, 16.0, 0.7)
        room.area(HIGH, (CX, EYE[1] + 0.30, Z1 + 0.30), (CX - 0.2, 1.2, Z1 - 2.6), 1.0, 1.0, 62)
        room.area(SKY, (CX, 2.0, Z0 - 0.9), (CX, 1.7, Z0 + 3), 2.3, 3.5, 210)
    else:
        room.point(FIRE, (x, 1.16, z), 130, 0.14)
        for p, w in NIGHTS:
            room.point(FIRE, p, 9 * w, 0.015)
        for p, w in HANGING:
            room.point(FIRE, p, 13 * w, 0.02)
        room.sun(HIGH, MOON, 11.0, 0.9)
        room.area(HIGH, (CX, EYE[1] + 0.30, Z1 + 0.30), (CX + 0.8, 1.2, Z1 - 2.4), 1.0, 1.0, 22)
        room.area(SKY, (CX, 2.0, Z0 - 0.9), (CX, 1.7, Z0 + 3), 2.3, 3.5, 60)
    # Nothing comes in but by the eye and the door.
    r, c = EYE[2], EYE[1]
    a = arc(0, c, r, 0, 360, 36)[:-1]
    b = [(u * 1.14, c + 0.90 + (v - c) * 1.27) for u, v in a]
    room.shade(sheet([(-6, -1), (6, -1), (6, 9), (-6, 9)], [b], lambda u, v: (CX + u, v, Z1 + 0.52), (0, 0, 1)))
    room.shade(strip([(CX - 6, -1, Z0 - 2), (CX - 6, 9, Z0 - 2), (CX + 6, 9, Z0 - 2), (CX + 6, -1, Z0 - 2)], [(CX - 6, -1, Z1 + 0.53), (CX - 6, 9, Z1 + 0.53), (CX + 6, 9, Z1 + 0.53), (CX + 6, -1, Z1 + 0.53)], (CX, 4, 92)))
    hw, dh = DOOR['w'] / 2, DOOR['spring']
    room.shade(sheet([(-6, -1), (-hw, -1), (-hw, dh), (hw, dh), (hw, -1), (6, -1), (6, 9), (-6, 9)], [], lambda u, v: (CX + u, v, Z0 - 0.14), (0, 0, -1)))


fabric()
shelf()
tree()
threads()
offerings()
flame()
cupboards()
desk()
corners()
goddess()
hung()
litter()
lights()
room.spot('flames', LIT)
def quiet(pic, r=5, near=0.9):
    """The moon's share of the light map without the bake's grain: each spot the mean of those round it that are lit much as it is, so a shadow keeps its edge."""
    mid = np.median(np.stack([np.roll(pic, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)]), axis=0)
    level = np.log(mid + 1e-5)
    total, weight = np.zeros_like(pic), np.zeros_like(pic)
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            other = np.roll(mid, (a, b), (0, 1))
            w = np.exp(-((np.roll(level, (a, b), (0, 1)) - level) / near) ** 2) * (other > 1e-6)
            total += w * other
            weight += w
    return np.where(pic > 1e-6, total / np.maximum(weight, 1e-9), pic)


def baked(bake=room.bake):
    maps = bake()
    maps[HIGH] = quiet(maps[HIGH])
    return maps


if not DAY:                                                    # so little comes by the eye after hours that its grain was most of the file
    room.bake = baked
room.outside = [(x, y, z) for x in (15.2, 16.0, 16.8) for z in (87.6, 84.0) for y in (1.6, 0.6)]
room.write(FOLDER)
