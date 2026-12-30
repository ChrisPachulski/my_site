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
from interiors.scan import cast                               # noqa: E402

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
    for s in (-1, 1):                                              # -1 the north slope
        M = lambda x, d: shift(x, EAVE, MID + s * half) @ rot('y', 0 if s < 0 else 180) @ rot('x', -pitch) @ shift(0, 0, d)
        cells = [(X0, X1, 0.0, half)] if s < 0 else [(X0, lx0, 0.0, half), (lx1, X1, 0.0, half), (lx0, lx1, 0.0, Z1 - lz1), (lx0, lx1, Z1 - lz0, half)]
        for a, b, d0, d1 in cells:                                  # the boards, drawn on one face (look.js boards)
            room.add('boards', block(-(b - a) / 2, (b - a) / 2, 0.0, 0.03, d0 * run, d1 * run, bevel=0), M((a + b) / 2, 0), grain='x', mapped=True, only=[(0, -1, 0)])
        for x in np.arange(X0 + 0.42, X1, 0.62):                    # rafters
            pieces = [(0.0, half * run)]
            if s > 0 and lx0 - 0.05 < x < lx1 + 0.05:
                pieces = [(0.0, (Z1 - lz1) * run), ((Z1 - lz0) * run, half * run)]
            for a, b in pieces:
                room.add('oak', block(-0.045, 0.045, -0.13, 0.0, a, b, bevel=0), M(x, 0), grain='z', dice=2.2)
        for d in (0.36, 0.70):                                      # purlins
            y = under(MID + s * half * (1 - d))
            room.add('oak', block(X0, X1, y - 0.33, y - 0.15, MID + s * half * (1 - d) - 0.08, MID + s * half * (1 - d) + 0.08, bevel=0.014), grain='x', dice=1.3)
    room.add('oak', block(X0, X1, RIDGE - 0.36, RIDGE - 0.12, MID - 0.07, MID + 0.07, bevel=0.012), grain='x', dice=1.3)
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
    room.add('oak', block(x - 0.13, x + 0.13, y - 0.28, y, Z0, Z1, bevel=0.022), grain='z', dice=1.0)
    long = math.hypot(half, half * SLOPE)
    for s in (-1, 1):
        a = math.degrees(math.atan2(half * SLOPE, half))
        room.add('oak', block(-0.11, 0.11, -0.36, -0.15, 0.1, long, bevel=0.018), shift(x, EAVE, MID + s * half) @ rot('y', 0 if s < 0 else 180) @ rot('x', -a), grain='z', dice=1.3)
        room.add('oak', block(-0.08, 0.08, -0.08, 0.08, 0, 2.36, bevel=0.014), shift(x, y + 0.12, MID + s * 0.12) @ rot('y', 0 if s > 0 else 180) @ rot('x', -38), grain='z', dice=1.0)
        room.add('stone', prism([(0, 0), (0.42, 0), (0.42, -0.10), (0.30, -0.14), (0.16, -0.36), (0, -0.44)] if s < 0 else [(0, 0), (-0.42, 0), (-0.42, -0.10), (-0.30, -0.14), (-0.16, -0.36), (0, -0.44)], -0.16, 0.16, 'x', bevel=0.012), shift(x, y - 0.28, MID + s * half))
    room.add('oak', block(x - 0.10, x + 0.10, y - 0.05, RIDGE - 0.3, MID - 0.10, MID + 0.10, bevel=0.018), grain='y', dice=0.6)
    room.add('iron', join(block(x - 0.137, x + 0.137, y - 0.30, y + 0.55, MID - 0.035, MID + 0.035, bevel=0.004), *[tkit.box(0.016, 0.030, 0.030, (x + s * 0.142, yy, MID), 0) for s in (-1, 1) for yy in (y - 0.18, y + 0.2, y + 0.42)]))


# -- the hearth

HX0, HX1, HZ0, HZ1 = 34.3, X1, 42.4, 45.6


def hearth():
    # Its front has an arch for the fuel, a yard deep.
    front = [{'u': (HZ1 - HZ0) / 2, 'w': 1.30, 'y0': 0.0, 'y1': 0.30, 'arch': True, 'rise': 0.30}]
    room.add('brick', parts.wall(HZ1 - HZ0, 0.0, 0.82, 0.92, front), at(HX0, 0, HZ0, 270), dice=0.6)
    room.add('soot', block(HX0 + 0.90, HX0 + 0.95, 0, 0.7, MID - 0.7, MID + 0.7, bevel=0))
    room.add('stone', [tkit.geo(v).xf(at(HX0, 0, MID, 270)) for v in tkit.voussoirs(1.30, 0.30, 0.10, thick=0.13, n=9, rise=0.30, proud=0.012, bevel=0.006)])
    room.shade(block(HX0 + 0.9, HX1, 0, 0.8, HZ0 + 0.02, HZ1 - 0.02, bevel=0))
    room.add('brick', [block(HX0 + 0.92, HX1, 0, 0.82, z, z + 0.02, bevel=0) for z in (HZ0, HZ1 - 0.02)], dice=0.7)
    room.add('stone', block(HX0 - 0.07, HX1, 0.82, 0.93, HZ0 - 0.07, HZ1 + 0.07, bevel=0.018), dice=0.45)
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
    # Its inside, black with years of smoke, as one sees it from below.
    inner = tkit.loft([[(x + 0.05, y, za + 0.05), (x + 0.05, y, zb - 0.05), (X1 + 0.02, y, zb - 0.05), (X1 + 0.02, y, za + 0.05)] for x, za, zb, y in rings[1:]], caps=False)
    import bmesh
    bmesh.ops.recalc_face_normals(inner, faces=inner.faces)
    g = tkit.geo(inner)
    L, C = tkit._flip(g.L, g.C)
    room.add('soot', tkit.Geo(g.V, L, C), dice=0.9)


# -- small things that are used more than once

def rng(name):
    return tkit.rng(('smithy', name))


def ring(r, bar, n=20, seg=6, squash=1.0):
    return tkit.loft([[((r + bar * math.cos(a)) * math.cos(t), bar * math.sin(a), (r + bar * math.cos(a)) * math.sin(t) * squash) for a in (tkit.TAU * k / seg for k in range(seg))] for t in (tkit.TAU * j / n for j in range(n))], loop=True)


def band(r0, r1, y0, y1, thick=0.006, n=28):
    """A hoop round something that narrows from r0 at y0 to r1 at y1."""
    return lathe([(r0, y0), (r0 + thick, y0 + 0.002), (r1 + thick, y1 - 0.002), (r1, y1)], n)


def staves(h, r0, r1, n=12, thick=0.028, belly=0.0):
    """A tub's boards, each its own: a wedge of the round, its joints open a hair."""
    out = []
    for k in range(n):
        a0, a1 = tkit.TAU * (k + 0.03) / n, tkit.TAU * (k + 0.97) / n
        rings = []
        for t in (0.0, 0.5, 1.0) if belly else (0.0, 1.0):
            r = r0 + (r1 - r0) * t + belly * 4 * t * (1 - t)
            rings.append([(rr * math.cos(a), h * t, rr * math.sin(a)) for rr, a in ((r, a0), (r, (a0 + a1) / 2), (r, a1), (r - thick, a1), (r - thick, a0))])
        out.append(tkit.loft(rings))
    return out


def tongs(long=0.62, jaw=0.05, spread=0.035):
    """Laid along x, its jaws at the far end; flat in y."""
    out = []
    for s in (-1, 1):
        out.append(tube([(0, 0, s * spread), (long * 0.55, 0.002 * s, s * spread * 0.55), (long * 0.72, 0.004 * s, 0.0), (long * 0.82, 0, -s * jaw * 0.5), (long, 0, -s * 0.008)], [0.007, 0.008, 0.012, 0.010, 0.008], 6))
    return join(*out, cylinder(0.014, 0.03, (long * 0.72, 0, 0), 8, 0.003))


def hammer(long=0.40, w=0.045, h=0.13, kind=0):
    """Its helve up y from 0, its head across x at the top: (helve, head)."""
    helve = tkit.loft([[(rx * math.cos(a), y, rz * math.sin(a)) for a in (tkit.TAU * k / 8 for k in range(8))] for y, rx, rz in ((0, 0.016, 0.012), (long * 0.3, 0.018, 0.013), (long * 0.8, 0.013, 0.010), (long + 0.03, 0.014, 0.010))])
    b = w / 2
    if kind == 0:                                                   # a cross pein: one end square, one drawn to an edge
        head = tkit.loft([[(x, long + sy * hy, sz * hz) for sy, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for x, hy, hz in ((-h / 2, b * 0.82, b * 0.82), (-h / 2 + 0.012, b, b), (h * 0.12, b, b), (h * 0.42, b * 0.5, b * 1.05), (h / 2, b * 0.12, b * 1.05))])
    elif kind == 1:                                                 # a sledge
        head = tkit.box(h, w, w, (0, long, 0), 0.010)
    else:                                                           # a ball pein
        head = join(tkit.box(h * 0.6, w, w, (-h * 0.1, long, 0), 0.007), tkit.ball(w * 0.48, (h * 0.32, long, 0), 2))
    return helve, head


def lump(r, seed, rough=0.28):
    """A broken lump: coal, slag."""
    q = tkit.rng(('lump', seed))
    bm = tkit.ball(r, (0, 0, 0), 1)
    for v in bm.verts:
        v.co *= 1 + rough * (q.random() * 2 - 1)
    return bm


def log(long, r, seed):
    """A split log along x: a half or a quarter round, bark on its back."""
    q = tkit.rng(('log', seed))
    cut = q.choice((2, 3, 4))
    pts = [(0.0, 0.0)] + [(r * (1 + 0.06 * q.random()) * math.cos(a), r * (1 + 0.06 * q.random()) * math.sin(a)) for a in np.linspace(0, tkit.TAU / cut, 7)]
    return tkit.loft([[(x, y * k, z * k) for z, y in pts] for x, k in ((-long / 2, 0.98), (long / 2, 1.0))])


def jug(h, r, neck, lip, seg=15):
    return lathe([(0, 0), (r * 0.52, 0), (r * 0.56, 0.01), (r * 0.60, 0.02), (r * 0.94, h * 0.30), (r, h * 0.44), (r * 0.93, h * 0.58), (r * 0.60, h * 0.74), (neck, h * 0.82), (neck * 0.98, h * 0.90), (lip, h * 0.985), (lip, h), (lip - 0.008, h), (neck - 0.008, h * 0.88), (0, h * 0.80)], seg)


def bowl(r, h, seg=18):
    return lathe([(0, 0.004), (r * 0.42, 0), (r * 0.46, 0.008), (r * 0.80, h * 0.42), (r, h * 0.96), (r + 0.004, h), (r - 0.008, h), (r * 0.76, h * 0.46), (r * 0.40, 0.020), (0, 0.016)], seg)


def ingot(l=0.24, w=0.09, h=0.05):
    b = 0.7
    return tkit.bev(tkit.loft([[(sx * l / 2 * k, y, sz * w / 2 * k2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, k, k2 in ((0, 1, 1), (h, 0.9, b))]), 0.005)


def chain(top, n, size=0.045):
    return [tkit.geo(turn(ring(size * 0.5, 0.0065, 8, 3, 1.6), 'x', 90)).xf(shift(top[0], top[1] - k * size * 1.34 - size * 0.8, top[2]) @ rot('y', 90 * (k % 2))) for k in range(n)]


def legs(x0, x1, z0, z1, h, w=0.075):
    return [block(x - w / 2, x + w / 2, 0, h, z - w / 2, z + w / 2, bevel=0.010) for x in (x0, x1) for z in (z0, z1)]


def boards(x0, x1, y0, y1, z0, z1, n, along='x', bevel=0.007):
    """A top of n boards, none quite level with the next."""
    q, out = tkit.rng(('boards', x0, z0, n)), []
    for k in range(n):
        d = 0.004 * (q.random() - 0.5)
        if along == 'x':
            a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n - 0.004
            out.append(block(x0 + 0.01 * q.random(), x1 - 0.01 * q.random(), y0, y1 + d, a, b, bevel=bevel))
        else:
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n - 0.004
            out.append(block(a, b, y0, y1 + d, z0 + 0.01 * q.random(), z1 - 0.01 * q.random(), bevel=bevel))
    return out


# -- on the hearth, and before it

def fire():
    q = rng('fire')
    c = (35.32, 0.93, MID)
    bed = lathe([(0.96, 0.002), (0.80, 0.024), (0.55, 0.052), (0, 0.060)], 24)
    for v in bed.verts:                                             # raked and spilt, not turned
        a = math.atan2(v.co.z, v.co.x)
        v.co.x, v.co.z = (w * (0.84 + 0.08 * math.sin(3 * a + 1) + 0.07 * math.sin(7 * a) + 0.05 * math.sin(12 * a + 2)) for w in (v.co.x, v.co.z))
    room.add('ash', bed, at(*c) @ np.diag([0.72, 1, 1.0, 1]), dice=0.3)
    for k in range(46):
        a, d = q.random() * 6.283, math.sqrt(q.random())
        x, z = c[0] + 0.50 * d * math.cos(a), c[2] + 0.80 * d * math.sin(a)
        y = c[1] + 0.03 + 0.20 * (1 - d * d) * (0.5 + 0.5 * q.random())
        hot = d < 0.66 + 0.2 * q.random()
        room.add('ember' if hot else 'coal', lump(0.038 + 0.030 * q.random(), k, 0.20), at(x, y, z, q.random() * 360), ghost=hot)
    for k, (x, z, yaw, tilt) in enumerate(((35.2, 43.55, 20, 14), (35.45, 44.3, 150, 18), (35.25, 44.1, 80, 26), (35.5, 43.9, 45, 34))):       # split logs burning
        room.add('coal' if k % 2 else 'ember', log(0.55, 0.07, k), at(x, 1.10, z, yaw) @ rot('z', tilt), ghost=k % 2 == 0)
    # Two bars in the coals to heat, and what tends the fire.
    for z, yaw in ((43.2, 200), (44.75, 160)):
        M = at(35.05, 1.05, z, yaw) @ rot('z', -5)
        room.add('iron', block(0.08, 0.95, -0.012, 0.012, -0.012, 0.012, bevel=0.003), M, grain='x')
        room.add('hot', block(-0.22, 0.08, -0.012, 0.012, -0.012, 0.012, bevel=0.003), M, grain='x', ghost=True)
    room.add('iron', tongs(0.72), at(34.55, 0.95, 45.15, 80))
    helve, head = hammer(0.34, 0.042, 0.12, 0)
    M = at(34.46, 0.955, 42.75, 12) @ rot('x', 90) @ rot('y', 20)
    room.add('oak', helve, M)
    room.add('ironworn', head, M)
    # Slaked and swept: a rake and a shovel against the north cheek.
    for k, (x, z, lean) in enumerate(((34.05, 42.52, 7), (34.03, 45.42, -8))):
        M = at(x, 0.0, z) @ rot('x', lean) @ rot('z', -5)
        room.add('iron', tube([(0, 0.05, 0), (0, 1.35, 0)], 0.010, 8), M)
        room.add('iron', ring(0.03, 0.007, 12, 5), M @ shift(0, 1.372, 0) @ rot('x', 90))
        room.add('ironworn', block(-0.075, 0.075, -0.02, 0.18, -0.005, 0.005, bevel=0.003) if k else join(block(-0.09, 0.09, 0.02, 0.06, -0.006, 0.006, bevel=0.003), *[block(x_ - 0.006, x_ + 0.006, -0.05, 0.03, -0.006, 0.006, bevel=0.002) for x_ in (-0.08, -0.04, 0.0, 0.04, 0.08)]), M)


def fuel():
    """What is stacked in the hearth's arch, under the fire."""
    q = rng('fuel')
    for r in range(3):
        for k in range(8 - r):
            room.add('oak' if (r + k) % 3 else 'oakdark', log(0.60, 0.072, r * 9 + k), at(HX0 + 0.44 + 0.05 * q.random(), 0.045 + 0.112 * r, MID - 0.50 + 0.143 * k + 0.07 * r, 3 * (q.random() - 0.5)) @ rot('x', 360 * q.random()), grain='x')


def anvil():
    c = (32.0, 43.55)
    M = at(c[0], 0, c[1], 102)                                       # broadside to the door
    room.add('oak', lathe([(0, 0), (0.335, 0), (0.345, 0.03), (0.318, 0.24), (0.300, 0.50), (0.288, 0.535), (0.27, 0.545), (0, 0.545)], 30), M, grain='y')
    for y in (0.13, 0.43):
        room.add('iron', band(0.334 - 0.05 * y, 0.332 - 0.05 * y, y, y + 0.045, 0.007, 30), M)
    # The anvil: a foot, a waist, a long face and a horn, its top worn bright.
    sect = lambda y, hx, hz, dx=0.0: [(dx + sx * hx, y, sz * hz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    body = tkit.bev(tkit.loft([sect(0.545, 0.20, 0.125), sect(0.60, 0.19, 0.115), sect(0.645, 0.115, 0.070), sect(0.70, 0.115, 0.068), sect(0.755, 0.215, 0.078, 0.0), sect(0.850, 0.225, 0.080)]), 0.007)
    room.add('iron', body, M)
    room.add('ironworn', block(-0.225, 0.225, 0.848, 0.866, -0.080, 0.080, bevel=0.005), M, grain='x')
    horn = tkit.loft([[(-0.222 - d, 0.792 + e + r * 0.95 * math.sin(a), r * 1.15 * math.cos(a)) for a in (tkit.TAU * k / 16 for k in range(16))] for d, r, e in ((0, 0.062, 0), (0.08, 0.058, 0.006), (0.16, 0.045, 0.018), (0.23, 0.026, 0.034), (0.265, 0.010, 0.046))])
    room.add('ironworn', horn, M)
    for s in (-1, 1):                                               # spiked down
        room.add('iron', tube([(s * 0.17, 0.62, 0.10), (s * 0.19, 0.56, 0.15), (s * 0.19, 0.50, 0.155)], 0.009, 6), M)
    # The bar being worked, held in tongs that lie over the face; the hammer rests on it and is lifted by the site.
    room.pivot('bar', (c[0], 0.878, c[1]))
    room.add('hot', block(-0.16, 0.09, 0.867, 0.889, -0.016, 0.016, bevel=0.004), M @ rot('y', -14), to='bar', grain='x', ghost=True)
    room.add('iron', block(0.09, 0.30, 0.867, 0.889, -0.016, 0.016, bevel=0.004), M @ rot('y', -14), grain='x')
    room.add('iron', tongs(0.62), M @ rot('y', -14) @ shift(0.84, 0.882, 0) @ rot('z', 6) @ rot('y', 180))
    helve, head = hammer(0.42, 0.056, 0.15, 0)
    H = M @ shift(-0.02, 0.905, 0.0) @ rot('y', 65)
    hand = (H @ np.array([0, 0.03, 0.42, 1.0]))[:3]
    room.pivot('hammer', hand)
    room.spot('strike', (M @ np.array([-0.06, 0.89, 0, 1.0]))[:3])
    room.spot('across', H[:3, 0])
    K = H @ shift(0, 0.03, 0.42) @ rot('x', -90) @ rot('y', 90)
    room.add('oak', helve, K, to='hammer')
    room.add('ironworn', head, K, to='hammer')
    # Scale, and dropped nails, round its foot.
    q = rng('scale')
    for k in range(18):
        a, d = q.random() * 6.283, 0.42 + 0.55 * q.random()
        room.add('iron', block(-0.012, 0.012, 0, 0.003, -0.008, 0.008, bevel=0), at(c[0] + d * math.cos(a), 0.001, c[1] + d * math.sin(a), q.random() * 360, 0.6 + q.random()))


def tub():
    c = (33.0, 46.3)
    M = at(c[0], 0, c[1])
    room.add('oak', staves(0.58, 0.36, 0.42, 16), M)
    for y, r in ((0.08, 0.369), (0.29, 0.391), (0.50, 0.413)):
        room.add('iron', band(r, r + 0.004, y, y + 0.035, 0.005, 32), M)
    room.add('water', lathe([(0, 0.47), (0.2, 0.47), (0.385, 0.47)], 28), M, ghost=not DAY)
    room.add('iron', tongs(0.70), M @ shift(0.33, 0.50, 0.20) @ rot('y', 200) @ rot('z', 28))
    room.add('ironworn', block(-0.02, 0.62, -0.010, 0.010, -0.014, 0.014, bevel=0.003), M @ shift(-0.28, 0.42, -0.10) @ rot('y', -35) @ rot('z', 52), grain='x')
    room.add('cloth', drape(0.42, 0.34, 7), M @ shift(-0.02, 0.60, 0.40) @ rot('y', 4))


def drape(w, h, seed):
    """A rag hung over an edge, along x: down in front (+z) and a little behind."""
    q = tkit.rng(('drape', seed))
    rows = [(-0.03, -h * 0.35), (-0.02, -0.03), (0.0, 0.006), (0.03, -0.02), (0.045, -h * 0.5), (0.05, -h)]
    ph = q.random() * 6
    V = [[(-w / 2 + w * i / 16, y + (0.012 * math.sin(i * 0.9 + ph) if y < -0.05 else 0), z + (0.018 * math.sin(i * 1.25 + ph) * min(1, -y * 6) if y < 0 else 0)) for i in range(17)] for z, y in rows]
    front = [p for p in V]
    back = [[(x, y, z - 0.005) for x, y, z in row] for row in V]
    return tkit.loft([f + b[::-1] for f, b in zip(front, back)])


# -- the casting place: an original, a mould, and its copy in another metal

def arm(claw, tris=3500, step=0.0055):
    """A votive forearm, its hand open: the original, and what the mould gives back. After hours it is a dragon's."""
    import sculpt
    S = sculpt
    wrist = np.array([0, 0.30, 0.0])
    parts_ = [S.path([(0, 0.0, 0), (0, 0.10, 0.004), (0, 0.20, 0.002), tuple(wrist)], [0.058, 0.062, 0.050, 0.036], ((0, 0, 1), 0.86)),
              S.path([tuple(wrist), (0.002, 0.355, 0.0), (0.0, 0.40, 0.0)], [0.036, 0.046, 0.050], ((0, 0, 1), 0.52))]
    base = [(-0.036, 0.415), (-0.012, 0.428), (0.013, 0.424), (0.035, 0.408)]
    for k, ((x, y), long, r) in enumerate(zip(base, (0.082, 0.096, 0.088, 0.066), (0.0125, 0.0130, 0.0125, 0.0110))):
        out_ = x * 0.55
        bend = (0.10, 0.22, 0.42, 0.62)[k] * (1.6 if claw else 1.0)
        pts, p, a = [], np.array([x, y - 0.03, 0.0]), 0.0
        for j in range(4):
            pts.append(tuple(p))
            step = (0.03, long * 0.46, long * 0.32, long * 0.26)[j]
            p = p + step * np.array([out_ * 2.2, math.cos(a), math.sin(a)])
            a += bend
        parts_.append(S.path(pts, [r * 1.12, r * 1.05, r * 0.96, r * (0.45 if claw else 0.84)]))
        if claw:
            e = np.array(pts[-1])
            parts_.append(S.path([tuple(e), tuple(e + [0, 0.018, 0.016]), tuple(e + [0, 0.020, 0.040])], [r * 0.7, r * 0.42, 0.0012]))
    parts_.append(S.path([(-0.030, 0.345, 0.006), (-0.060, 0.375, 0.020), (-0.078, 0.408, 0.030), (-0.084, 0.436, 0.034)], [0.019, 0.0155, 0.0135, 0.0105 if not claw else 0.004]))
    body = S.blend(0.018, *parts_)
    if claw:
        body = S.blend(0.012, body, *[S.path([(0.0, y, -0.045), (0.0, y + 0.018, -0.072)], [0.012, 0.002]) for y in (0.06, 0.12, 0.18, 0.24)])
    return S.mould(body, step, tris)


def SMALL(made={}):
    """The same arm in fewer triangles, for where it is small."""
    if 'arm' not in made:
        made['arm'] = arm(not DAY, 1000, 0.009)
    return made['arm']


def casting():
    c = (31.0, 47.75)
    A = arm(not DAY)
    # A kerb of cut stone round a bed of sand.
    for x0, x1, z0, z1 in ((-0.95, 0.95, -0.55, -0.41), (-0.95, 0.95, 0.41, 0.55), (-0.95, -0.81, -0.405, 0.405), (0.81, 0.95, -0.405, 0.405)):
        for k in range(2 if x1 - x0 > 1 else 1):
            a, b = (x0 + (x1 - x0) * k / 2, x0 + (x1 - x0) * (k + 1) / 2 - 0.006) if x1 - x0 > 1 else (x0, x1)
            room.add('stone', block(a, b, 0, 0.20, z0, z1, bevel=0.014), at(c[0], 0, c[1]), dice=0.22, grain='x')
    room.add('limewash', block(-0.806, 0.806, 0.0, 0.145, -0.402, 0.402, bevel=0), at(c[0], 0, c[1]), dice=0.14, only=[(0, 1, 0)], tone=0.2)
    # The mould: two halves of burnt clay bound with iron, the front one hinged on the site's say; the copy stands in it.
    mx = c[0] - 0.18
    M = at(mx, 0.145, c[1])
    outer = [(0.150, 0.0), (0.155, 0.04), (0.135, 0.16), (0.120, 0.32), (0.150, 0.44), (0.142, 0.54), (0.100, 0.60), (0.055, 0.615), (0.045, 0.655), (0.075, 0.70), (0.066, 0.70), (0.034, 0.655), (0.030, 0.60)]
    inner = [(0.105, 0.50), (0.100, 0.42), (0.078, 0.32), (0.086, 0.16), (0.092, 0.0)]
    for half, name in ((0, 'still'), (1, 'lid')):
        angles = np.linspace(-math.pi / 2, math.pi / 2, 14) + (0 if half == 0 else math.pi)       # +x half stays, -x half is the lid... turned so the lid is to the visitor
        rings = [[(r * math.sin(a), y, -r * math.cos(a)) for a in angles] for r, y in outer + inner]
        bm = tkit.loft(rings, loop=True, caps=False, ring_closed=False)
        import bmesh
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        room.add('clay', bm, M @ rot('y', 180), to=name, tone=0.3)
        for y, r in ((0.10, 0.150), (0.40, 0.146)):
            hoop = tkit.loft([[(rr * math.sin(a), yy, -rr * math.cos(a)) for rr, yy in ((r, y), (r + 0.010, y), (r + 0.010, y + 0.028), (r, y + 0.028))] for a in angles])
            room.add('iron', hoop, M @ rot('y', 180), to=name)
    room.pivot('lid', (mx + 0.155, 0.145, c[1]))
    room.pivot('copy', (mx, 0.165, c[1]))
    room.add('bronze' if DAY else 'copper', A, M @ shift(0, 0.02, 0) @ rot('y', 180), to='copy', lit_at=(-0.30, 0.35, -0.75))
    room.spot('sprue', (mx, 0.145 + 0.69, c[1]))
    # The crucible in its cradle, hung on trunnions between two posts: it tips to the mould.
    px, py = mx + 0.36, 1.30
    room.pivot('crucible', (px, py, c[1]))
    C = at(px, py, c[1])
    room.add('clay', lathe([(0, -0.20), (0.075, -0.195), (0.105, -0.15), (0.128, -0.02), (0.130, 0.07), (0.122, 0.085), (0.108, 0.075), (0.104, -0.02), (0, -0.03)], 24), C, to='crucible', tone=0.05)
    room.add('hot', lathe([(0, 0.035), (0.106, 0.035)], 24), C, to='crucible', ghost=True)
    room.add('clay', tube([(-0.105, 0.070, 0), (-0.150, 0.082, 0), (-0.172, 0.078, 0)], [0.034, 0.024, 0.018], 10), C, to='crucible', tone=0.05)
    room.add('iron', band(0.128, 0.130, -0.035, 0.0, 0.010, 28), C, to='crucible')
    for s in (-1, 1):
        room.add('iron', tkit.geo(turn(cylinder(0.015, 0.22, (0, 0, 0), 12, 0.003), 'x', 90)), C @ shift(0, -0.017, s * 0.23), to='crucible')
        room.add('oak', block(px - 0.05, px + 0.05, 0.20, 1.42, c[1] + s * 0.42 - 0.05, c[1] + s * 0.42 + 0.05, bevel=0.012), dice=0.3)
        room.add('oak', block(-0.035, 0.035, 0, 0.52, -0.03, 0.03, bevel=0.008), at(px + 0.30, 0.20, c[1] + s * 0.42) @ rot('z', 32))
        room.add('iron', block(px - 0.056, px + 0.056, 1.22, 1.34, c[1] + s * 0.42 - 0.056, c[1] + s * 0.42 + 0.056, bevel=0.006))
    room.add('oak', block(px - 0.045, px + 0.045, 1.42, 1.50, c[1] - 0.52, c[1] + 0.52, bevel=0.012), grain='z', dice=0.3)
    room.add('ironworn', tube([(0.02, -0.01, 0.35), (0.02, -0.01, 0.50), (0.26, -0.05, 0.52), (0.42, -0.07, 0.52)], 0.012, 8), C, to='crucible')      # the tipping handle
    # The original beside it, on a block.
    ox, oz = c[0] - 0.62, c[1] - 0.02
    room.add('marble', lathe([(0, 0.145), (0.125, 0.145), (0.125, 0.175), (0.108, 0.190), (0.100, 0.30), (0.112, 0.318), (0.118, 0.345), (0, 0.345)], 32), at(ox, 0, oz))
    room.add('marble' if DAY else 'horn', A, at(ox, 0.345, oz, 180), tone=0.8)
    # Casting sand trodden about, a skimmer, a wax pattern half made.
    room.add('iron', tube([(0, 0, 0), (0.55, 0.0, 0.03)], 0.007, 6), at(c[0] + 0.35, 0.215, c[1] - 0.48, 4))
    room.add('iron', bowl(0.045, 0.022, 16), at(c[0] + 0.90, 0.205, c[1] - 0.45))
    room.add('wax', SMALL(), at(c[0] + 0.62, 0.155, c[1] + 0.18, 210) @ rot('z', 74) @ rot('y', 40), tone=0.6)


# -- the balance

def balance():
    c = (29.9, 41.3)
    M = at(c[0], 0, c[1])
    room.add('oak', boards(-0.33, 0.33, 0.74, 0.79, -0.60, 0.60, 4, 'z', 0.008), M, grain='z', dice=0.4)
    room.add('oak', legs(-0.26, 0.26, -0.50, 0.50, 0.74, 0.07), M)
    room.add('oak', [block(-0.26, 0.26, 0.16, 0.22, z - 0.022, z + 0.022, bevel=0.008) for z in (-0.5, 0.5)] + [block(-0.022, 0.022, 0.16, 0.21, -0.5, 0.5, bevel=0.008)], M, grain='z')
    # A turned bronze pillar on a stepped foot; the beam on a knife edge at 1.72.
    room.add('bronze', lathe([(0, 0.79), (0.115, 0.79), (0.118, 0.802), (0.100, 0.815), (0.085, 0.820), (0.060, 0.845), (0.028, 0.870), (0.020, 0.90), (0.030, 0.925), (0.021, 0.95), (0.017, 1.20), (0.018, 1.45), (0.028, 1.475), (0.018, 1.50), (0.015, 1.68), (0.026, 1.70), (0.010, 1.735), (0, 1.74)], 14), M)
    room.pivot('beam', (c[0], 1.72, c[1]))
    B = M @ shift(0, 1.72, 0)
    beam_ = tkit.loft([[(x * hx, y + yy * hy, z) for x, yy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, hx, hy, y in ((-0.44, 0.005, 0.006, 0.010), (-0.36, 0.006, 0.009, 0.0), (-0.12, 0.008, 0.016, 0.010), (0, 0.010, 0.024, 0.018), (0.12, 0.008, 0.016, 0.010), (0.36, 0.006, 0.009, 0.0), (0.44, 0.005, 0.006, 0.010))])
    room.add('bronze', tkit.bev(beam_, 0.002), B, to='beam')
    room.add('bronze', tkit.geo(turn(cylinder(0.030, 0.022, (0, 0, 0), 24, 0.004), 'z', 90)), B @ shift(0, 0.018, 0), to='beam')
    room.add('ironworn', tkit.loft([[(sx * w, y, sz * 0.002) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0.03, 0.004), (0.20, 0.0008))]), B @ rot('y', 90), to='beam')     # its pointer
    room.add('bronze', tube([(0, 0.20 * math.cos(a) + 0.02, 0.20 * math.sin(a)) for a in np.linspace(-0.55, 0.55, 11)], 0.004, 6), B @ shift(0.018, 0, 0))              # the arc it reads against
    for name, s in (('pan-a', -1), ('pan-b', 1)):
        top = (c[0], 1.72, c[1] + s * 0.43)
        room.pivot(name, top)
        P = at(*top)
        for k in range(3):
            a = tkit.TAU * k / 3 + 0.5
            room.add('iron', tube([(0, 0, 0), (0.155 * math.cos(a), -0.565, 0.155 * math.sin(a))], 0.0025, 4), P, to=name)
        room.add('bronze', bowl(0.165, 0.045, 21), P @ shift(0, -0.605, 0), to=name)
        room.add('bronze', tkit.geo(turn(ring(0.012, 0.003, 12, 5), 'x', 90)), P @ shift(0, 0.0, 0), to=name)
    # The original in one pan; the copy lies on the table until it is weighed.
    small = tkit.place(0, 0, 0, 0, 0.42)
    A = SMALL()
    lie = rot('z', 90) @ small @ shift(0, -0.22, 0)
    room.add('marble' if DAY else 'horn', A, at(c[0], 1.72 - 0.555, c[1] - 0.43, 30) @ lie, to='pan-a', tone=0.8)
    room.pivot('weighed', (c[0] + 0.02, 0.815, c[1] + 0.12))
    room.add('bronze' if DAY else 'copper', A, at(c[0] + 0.14, 0.815, c[1] + 0.16, 75) @ lie, to='weighed')
    room.spot('pan', (c[0], 1.72 - 0.555, c[1] + 0.43))
    # Its weights in a block, a tablet to write the figures on.
    room.add('oakdark', block(0.12, 0.27, 0.79, 0.825, -0.50, -0.20, bevel=0.005), M, grain='z')
    for k, (r, h) in enumerate(((0.030, 0.055), (0.025, 0.046), (0.021, 0.038), (0.017, 0.030), (0.013, 0.024))):
        room.add('bronze', lathe([(0, 0), (r * 0.92, 0), (r, 0.004), (r, h * 0.72), (r * 0.5, h * 0.80), (r * 0.30, h * 0.90), (r * 0.42, h), (0, h * 1.06)], 12), M @ shift(0.195, 0.826, -0.455 + 0.060 * k))
    room.add('oak', block(-0.26, -0.08, 0.792, 0.806, 0.20, 0.46, bevel=0.004), M @ rot('y', 8), grain='z')
    room.add('wax', block(-0.245, -0.095, 0.805, 0.808, 0.215, 0.445, bevel=0), M @ rot('y', 8))
    room.add('ironworn', tube([(-0.05, 0.798, 0.24), (-0.04, 0.798, 0.40)], [0.0015, 0.004], 6), M)


# -- along the walls

def bench():
    z0, z1 = 38.42, 39.20
    room.add('oak', boards(28.55, 32.85, 0.80, 0.87, z0, z1, 5, 'x', 0.010), grain='x', dice=0.7)
    room.add('oak', legs(28.75, 32.65, z0 + 0.10, z1 - 0.12, 0.80, 0.11) + legs(30.68, 30.72, z0 + 0.10, z1 - 0.12, 0.80, 0.10)[:2], dice=0.4)
    room.add('oak', [block(28.75, 32.65, 0.22, 0.29, z - 0.03, z + 0.03, bevel=0.010) for z in (z0 + 0.10, z1 - 0.12)] + boards(28.85, 32.55, 0.29, 0.315, z0 + 0.10, z1 - 0.14, 3, 'x'), grain='x', dice=0.5)
    # Under it: a crate of scrap, a jar, a coil of rope.
    crate(at(29.45, 0.315, 38.82, 3), 0.62, 0.30, 0.42)
    q = rng('scrap')
    for k in range(12):
        room.add(q.choice(('iron', 'ironworn', 'bronze', 'iron')), block(-0.10, 0.10, -0.008, 0.008, -0.014, 0.014, bevel=0), at(29.45 + 0.4 * (q.random() - 0.5), 0.52 + 0.10 * q.random(), 38.82 + 0.26 * (q.random() - 0.5), 360 * q.random()) @ rot('z', 50 * (q.random() - 0.5)), grain='x')
    room.add('clay', jug(0.40, 0.17, 0.055, 0.085), at(30.35, 0.315, 38.80))
    room.add('rope', [tkit.geo(ring(0.155 - 0.004 * k, 0.017, 22, 5)).xf(shift(31.45, 0.335 + 0.030 * k, 38.80)) for k in range(3)])
    room.add('clay', jug(0.34, 0.14, 0.05, 0.075), at(32.10, 0.315, 38.78, 40))
    # On it: a stake anvil in its block, files in a roll, a mallet, a bronze pan being chased, shavings.
    room.add('oakdark', cylinder(0.15, 0.13, (0, 0.065, 0), 28, 0.008), at(29.2, 0.87, 38.86))
    room.add('ironworn', join(lathe([(0, 0.13), (0.030, 0.13), (0.022, 0.20), (0.026, 0.25), (0.040, 0.268), (0, 0.285)], 20)), at(29.2, 0.87, 38.86))
    room.add('leather', block(-0.24, 0.24, 0, 0.012, -0.14, 0.14, bevel=0.004), at(30.05, 0.872, 38.88, 4))
    for k in range(7):
        M = at(29.86 + 0.062 * k, 0.890, 38.80 + 0.012 * (k % 2), 4)
        room.add('ironworn' if k % 3 else 'iron', block(-0.009 - 0.001 * (k % 3), 0.009 + 0.001 * (k % 3), -0.004, 0.004, -0.02, 0.15, bevel=0.002), M, grain='z')
        room.add('oak', lathe([(0, 0), (0.010, 0), (0.014, 0.02), (0.012, 0.06), (0.007, 0.085), (0, 0.088)], 7), M @ shift(0, 0, -0.02) @ rot('x', -90))
    room.add('bronze', bowl(0.17, 0.055, 28), at(30.72, 0.872, 38.76))
    room.add('oak', join(cylinder(0.045, 0.12, (0, 0.045, 0), 20, 0.008)), at(31.15, 0.872, 38.96, 30) @ rot('z', 90))
    room.add('oak', tube([(0, 0, 0), (0, 0.26, 0)], [0.014, 0.011], 8), at(31.15, 0.917, 38.98, 30) @ rot('x', 84))
    vise = at(31.95, 0.0, 39.14)                                    # a leg vice on the front edge
    for s in (-1, 1):
        room.add('iron', tkit.bev(tkit.loft([[(sx * w, y, s * (d + sz * t)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d, t in ((0.05 if s > 0 else 0.35, 0.020, 0.028, 0.014), (0.60, 0.024, 0.040, 0.016), (0.86, 0.030, 0.052, 0.020), (0.95, 0.055, 0.022, 0.020), (0.985, 0.055, 0.020, 0.018))]), 0.003), vise @ shift(0, 0, 0.12))
    room.add('ironworn', tkit.geo(turn(cylinder(0.014, 0.24, (0, 0, 0), 12, 0.003), 'x', 90)), vise @ shift(0, 0.78, 0.22))
    room.add('bronze', tube([(-0.12, 0, 0), (0.12, 0, 0)], 0.010, 8), vise @ shift(0, 0.78, 0.33) @ rot('z', 25))
    rack()


def rack():
    """Over the bench: a rail with hooks, and what hangs on it, each its own size."""
    z = 38.42
    for y in (1.62, 2.10):
        room.add('oak', block(28.6, 32.9, y, y + 0.09, z, z + 0.035, bevel=0.008), grain='x', dice=0.6)
    q = rng('rack')
    x = 28.78
    k = 0
    while x < 32.7:
        y = 2.13 if k % 2 == 0 else 1.65
        room.add('iron', tube([(x, y, z + 0.03), (x, y - 0.005, z + 0.085), (x, y + 0.022, z + 0.10)], 0.005, 5))
        M = at(x, y - 0.005, z + 0.075)
        kind = k % 7
        if kind in (0, 3):
            long = 0.44 + 0.14 * q.random()
            room.add('iron', tongs(long, 0.05 + 0.02 * q.random()), M @ rot('z', -90 + 3 * (q.random() - 0.5)) @ shift(-0.03, 0, 0) @ rot('x', 90))
        elif kind in (1, 4, 6):
            big = 1.0 + 0.7 * q.random()
            helve, head = hammer(0.30 * big, 0.034 * big, 0.10 * big, (0, 2, 1)[k % 3])
            H = M @ shift(0, -0.30 * big - 0.020, 0) @ rot('z', 2 * (q.random() - 0.5))
            room.add('oak', helve, H)
            room.add('ironworn' if k % 4 else 'iron', head, H)
        elif kind == 2:                                             # shears
            for s in (-1, 1):
                room.add('ironworn', tkit.bev(prism([(0, 0), (0.022, -0.02), (0.018, -0.24), (0.002, -0.26)], -0.003, 0.003, 'z'), 0.001), M @ shift(0, -0.16, 0.004 * s) @ np.diag([s, 1, 1, 1]))
            room.add('iron', tube([(0.014 * math.cos(a) - 0.0, 0.0 + 0.045 * math.sin(a) - 0.05, 0) for a in np.linspace(-0.6, 3.74, 12)], 0.006, 6), M)
            room.add('iron', [tube([(s * 0.013, -0.06, 0), (s * 0.010, -0.18, 0)], 0.006, 6) for s in (-1, 1)], M)
        else:                                                       # a saw, or a sickle to mend
            pts = [(0.17 * math.cos(a), 0.17 * math.sin(a) - 0.22) for a in np.linspace(1.9, 5.2, 13)]
            blade = [(px * (1 - 0.14 * (1 - i / 12)), (py + 0.22) * (1 - 0.14 * (1 - i / 12)) - 0.22) for i, (px, py) in enumerate(pts)]
            room.add('ironworn', prism(pts + blade[::-1], -0.0025, 0.0025, 'z'), M)
            room.add('oak', tube([(pts[0][0], pts[0][1], 0), (pts[0][0] + 0.03, pts[0][1] + 0.13, 0)], [0.012, 0.016], 8), M)
        x += 0.33 + 0.10 * q.random()
        k += 1


def crate(M, w, h, d):
    n = 3
    for k in range(n):
        y0, y1 = h * k / n + 0.004, h * (k + 1) / n - 0.004
        for s in (-1, 1):
            room.add('oak', block(-w / 2, w / 2, y0, y1, s * d / 2 - 0.009, s * d / 2 + 0.009, bevel=0.003), M, grain='x')
            room.add('oak', block(s * w / 2 - 0.009, s * w / 2 + 0.009, y0, y1, -d / 2 + 0.01, d / 2 - 0.01, bevel=0.003), M, grain='z')
    room.add('oakdark', [block(sx * w / 2 - 0.02 - 0.012 * sx, sx * w / 2 + 0.02 - 0.012 * sx, 0, h + 0.01, sz * d / 2 - 0.03, sz * d / 2 + 0.03, bevel=0.004) for sx in (-1, 1) for sz in (-1, 1)], M)
    room.add('oakdark', block(-w / 2, w / 2, 0.0, 0.012, -d / 2, d / 2, bevel=0), M, grain='x')


def shelf():
    """Along the south wall: three boards on brackets, with moulds, jars, ingots and finished casts."""
    x0, x1, z1 = 28.25, 33.55, Z1
    for y in (0.62, 1.18, 1.74):
        room.add('oak', boards(x0, x1, y, y + 0.045, z1 - 0.42, z1 - 0.01, 2, 'x', 0.006), grain='x', dice=1.4)
    for x in (x0 + 0.08, (x0 + x1) / 2, x1 - 0.08):
        room.add('oak', block(x - 0.045, x + 0.045, 0, 2.02, z1 - 0.44, z1 - 0.36, bevel=0.010), dice=0.7)
        room.add('oak', [block(x - 0.035, x + 0.035, y - 0.07, y, z1 - 0.42, z1 - 0.01, bevel=0.006) for y in (0.62, 1.18, 1.74)], grain='z')
    q = rng('shelf')
    z = z1 - 0.215
    A = SMALL()
    top = (0.665, 1.225, 1.785)
    # The four pairs: an original, and beside it the same thing in bronze.
    pairs = (lambda s: jug(0.26, 0.085, 0.026, 0.042, 16), lambda s: bowl(0.13, 0.085, 18), lambda s: lathe([(0, 0), (0.07, 0), (0.075, 0.015), (0.035, 0.035), (0.020, 0.07), (0.024, 0.13), (0.055, 0.17), (0.060, 0.19), (0.05, 0.192), (0.02, 0.15), (0, 0.145)], 18),
             lambda s: tkit.bev(prism([(0.085 * math.cos(tkit.TAU * k / 6), 0.085 * math.sin(tkit.TAU * k / 6)) for k in range(6)], 0, 0.16, 'y'), 0.012))
    for k, make in enumerate(pairs):
        x = 28.72 + 0.62 * k + (0.12 if k > 1 else 0)
        room.add('clay' if DAY or k % 2 else 'horn', make(0), at(x - 0.13, top[1], z, 20 * k), tone=0.75)
        room.add('bronze', make(0), at(x + 0.15, top[1], z + 0.02, 20 * k))
    for k in range(9):                                              # clay moulds, stacked in halves
        x, y = 31.32 + 0.25 * (k % 5) + 0.02 * q.random(), top[1] + 0.075 * (k // 5)
        room.add('clay', block(-0.105, 0.105, 0, 0.068, -0.15, 0.15, bevel=0.012), at(x + (0.12 if k > 4 else 0), y, z, 8 * (q.random() - 0.5)))
    for k in range(12):                                             # ingots, crossed
        r, i = divmod(k, 4)
        room.add('bronze' if k % 5 else 'copper', ingot(), at(28.62 + (0.105 * i if r % 2 == 0 else 0.155), top[0] + 0.052 * r, z + (0 if r % 2 == 0 else 0.10 * i - 0.15), 90 if r % 2 == 0 else 0))
    for k in range(6):
        room.add('lead', ingot(0.20, 0.08, 0.045), at(29.35 + 0.09 * (k % 3) + 0.045 * (k // 3), top[0] + 0.047 * (k // 3), z, 90))
    for x, h, r in ((30.02, 0.30, 0.115), (30.32, 0.25, 0.10), (31.16, 0.34, 0.13), (31.50, 0.28, 0.105)):
        room.add('clay', jug(h, r, r * 0.36, r * 0.52, 15), at(x, top[0], z + 0.03 * (q.random() - 0.5), 360 * q.random()))
        room.add('cloth', lathe([(r * 0.62, h * 0.93), (r * 0.60, h + 0.006), (r * 0.40, h + 0.020), (0, h + 0.026)], 16), at(x, top[0], z)) if q.random() < 0.5 else None
    basket(at(32.15, top[0], z), 0.18, 0.21)
    crate(at(32.95, top[0], z), 0.44, 0.17, 0.30)
    for k in range(8):                                              # the finished work, polished, at the eye's height
        x = 28.58 + 0.66 * k
        kind = k % 5
        P = at(x, top[2], z, 30 * k)
        if kind == 0:
            room.add('bronze', jug(0.34, 0.12, 0.035, 0.055), P)
            room.add('bronze', tube([(0.035, 0.29, 0), (0.10, 0.31, 0), (0.135, 0.25, 0), (0.118, 0.17, 0)], [0.007, 0.008, 0.008, 0.010], 8), P)
        elif kind == 1:                                             # a dish stood on edge
            room.add('bronze' if k < 5 else 'copper', bowl(0.19, 0.035, 24), at(x, top[2] + 0.187, Z1 - 0.10) @ rot('x', -100))
        elif kind == 2:
            room.add('marble' if DAY else 'crystal', A, at(x, top[2], z, 180 + 20 * k) @ np.diag([0.72, 0.72, 0.72, 1]), tone=0.9)
        elif kind == 3:                                             # a cup on a foot, with two high handles
            room.add('bronze', lathe([(0, 0), (0.062, 0), (0.064, 0.008), (0.022, 0.026), (0.014, 0.060), (0.024, 0.074), (0.074, 0.096), (0.092, 0.140), (0.106, 0.215), (0.110, 0.222), (0.102, 0.222), (0.084, 0.140), (0, 0.092)], 22), P)
            room.add('bronze', [tube([(s * 0.082, 0.118, 0), (s * 0.140, 0.150, 0), (s * 0.158, 0.225, 0), (s * 0.138, 0.262, 0), (s * 0.106, 0.216, 0)], [0.006, 0.007, 0.007, 0.007, 0.006], 6) for s in (-1, 1)], P)
        else:
            room.add('copper', lathe([(0, 0), (0.10, 0), (0.13, 0.03), (0.135, 0.10), (0.125, 0.14), (0.130, 0.15), (0.122, 0.152), (0.118, 0.10), (0, 0.02)], 22), P)
            room.add('iron', tube([(-0.128, 0.13, 0), (-0.11, 0.24, 0), (0, 0.285, 0), (0.11, 0.24, 0), (0.128, 0.13, 0)], 0.006, 6), P)


def basket(M, r, h):
    """Woven: rods round uprights."""
    n = 8
    for k in range(int(h / 0.032)):
        y = 0.016 + 0.032 * k
        rr = r * (0.78 + 0.22 * y / h)
        bm = tkit.loft([[((rr + (0.006 if (j + k) % 2 else -0.004) + 0.0085 * math.cos(a)) * math.cos(t), y + 0.0155 * math.sin(a), (rr + (0.006 if (j + k) % 2 else -0.004) + 0.0085 * math.cos(a)) * math.sin(t)) for a in (0.0, 2.09, 4.19)] for j, t in enumerate(tkit.TAU * j / (2 * n) for j in range(2 * n))], loop=True)
        room.add('rope', bm, M)
    room.add('rope', ring(r + 0.004, 0.013, 26, 6), M @ shift(0, h, 0))


def coal():
    """A boarded bin of charcoal in the corner by the hearth, a shovel in it."""
    x0, x1, z0, z1 = 34.35, X1 - 0.02, 47.25, Z1 - 0.02
    room.add('oakdark', [block(x0 - 0.045, x0, 0.02 + 0.19 * k, 0.20 + 0.19 * k, z0 - 0.02, z1, bevel=0.008) for k in range(4)], grain='z', dice=0.5)
    room.add('oakdark', [block(x0 - 0.02, x1, 0.02 + 0.19 * k, 0.20 + 0.19 * k, z0 - 0.045, z0, bevel=0.008) for k in range(4)], grain='x', dice=0.5)
    room.add('oak', [block(x - 0.05, x + 0.05, 0, 0.86, z - 0.05, z + 0.05, bevel=0.010) for x, z in ((x0 - 0.05, z0 - 0.05), (x0 - 0.05, (z0 + z1) / 2), (x1 - 0.06, z0 - 0.05))], dice=0.4)
    n = 14
    H = lambda x, z: 0.34 + 0.62 * ((x - x0) / (x1 - x0)) * 0.75 + 0.42 * ((z - z0) / (z1 - z0)) * 0.8 + 0.05 * math.sin(9 * x) * math.cos(8 * z)
    V = [[(x, H(x, z), z) for x in np.linspace(x0, x1, n)] for z in np.linspace(z0, z1, n)]
    g = tkit.geo(tkit.loft(V, caps=False, ring_closed=False))
    a, b, c = (np.array(g.V[i]) for i in g.L[:3])
    room.add('coal', g if np.cross(b - a, c - a)[1] > 0 else tkit.Geo(g.V, *tkit._flip(g.L, g.C)))      # the heap itself, its face up
    q = rng('coal')
    for k in range(26):
        x, z = x0 + 0.05 + (x1 - x0 - 0.1) * q.random(), z0 + 0.05 + (z1 - z0 - 0.1) * q.random() ** 1.15
        room.add('coal', lump(0.055 + 0.050 * q.random(), 200 + k % 9, 0.32), at(x, H(x, z) + 0.01, z, 360 * q.random()))
    for k in range(9):
        room.add('coal', lump(0.025 + 0.02 * q.random(), 300 + k), at(x0 - 0.15 - 0.55 * q.random(), 0.018, z0 + 0.2 + 1.2 * q.random()))
    M = at(34.95, 0.86, 48.0, 25) @ rot('z', 38) @ rot('x', 10)
    room.add('ironworn', tkit.bev(prism([(-0.12, 0), (0.12, 0), (0.13, -0.24), (0.0, -0.30), (-0.13, -0.24)], -0.004, 0.004, 'z'), 0.002), M)
    room.add('oak', tube([(0, -0.03, 0), (0, 0.5, 0.01), (0, 0.98, 0.0)], [0.017, 0.016, 0.017], 10), M)
    room.add('oak', tube([(-0.06, 1.0, 0), (0.06, 1.0, 0)], 0.015, 10), M)


def stock():
    """The north-east corner: bars on end, billets, a barrel, a stone trough's worth of water."""
    q = rng('stock')
    M = at(34.2, 0, 38.86)
    room.add('oak', staves(0.86, 0.255, 0.255, 15, 0.024, 0.055), M)
    for y, r in ((0.05, 0.262), (0.24, 0.299), (0.58, 0.300), (0.78, 0.268)):
        room.add('iron', band(r, r + (0.004 if y < 0.4 else -0.004), y, y + 0.035, 0.005, 30), M)
    room.add('oakdark', cylinder(0.232, 0.02, (0, 0.80, 0), 24, 0.0), M)
    for k in range(12):                                             # bars and rods on end in the barrel
        a, d = q.random() * 6.283, 0.17 * math.sqrt(q.random())
        long = 1.0 + 0.8 * q.random()
        B = M @ shift(d * math.cos(a), 0.80, d * math.sin(a)) @ rot('y', 360 * q.random()) @ rot('z', 9 * q.random())
        if k % 3:
            room.add('ironworn' if k % 4 == 0 else 'iron', block(-0.010, 0.010, 0, long * 0.55, -0.010, 0.010, bevel=0.002), B, dice=0.5)
        else:
            room.add('bronze' if k % 2 else 'iron', tube([(0, 0, 0), (0, long * 0.6, 0)], 0.009, 7), B)
    for r in range(4):                                              # billets stacked crosswise
        for k in range(4):
            u = -0.24 + 0.16 * k
            b = block(-0.33, 0.33, 0, 0.075, -0.045, 0.045, bevel=0.008)
            room.add('iron' if (r + k) % 5 else 'ironworn', b, at(35.05 + (0 if r % 2 == 0 else u), 0.078 * r, 38.87 + (u if r % 2 == 0 else 0), (0 if r % 2 == 0 else 90) + 3 * (q.random() - 0.5)), grain='x')
    M = at(35.92, 0, 38.90)
    room.add('clay', lathe([(0, 0), (0.17, 0), (0.19, 0.02), (0.31, 0.32), (0.34, 0.56), (0.30, 0.78), (0.22, 0.90), (0.235, 0.94), (0.265, 0.96), (0.255, 0.985), (0.20, 0.97), (0.19, 0.90), (0, 0.86)], 26), M)
    room.add('water', lathe([(0, 0.875), (0.20, 0.875)], 24), M, ghost=not DAY)


def logs():
    q = rng('logs')
    x = 27.62
    for r in range(6 if DAY else 4):
        for k in range(12 - (r % 2) - max(0, r - 3) * 2):
            room.add('oak' if q.random() < 0.7 else 'oakdark', log(0.86 + 0.06 * q.random(), 0.078, 100 + r * 13 + k), at(x + 0.03 * (q.random() - 0.5), 0.045 + 0.118 * r, 47.98 + 0.137 * k + 0.068 * (r % 2), 4 * (q.random() - 0.5)) @ rot('x', 360 * q.random()), grain='x')
    room.add('oakdark', [block(x - 0.42 + 0.78 * s, x - 0.34 + 0.78 * s, 0, 0.92, z - 0.04, z + 0.04, bevel=0.008) for s in (0, 1) for z in (47.86, 49.56)], dice=0.5)
    # An axe left in a round of oak would be in the way; it leans on the stack.
    helve, head = hammer(0.72, 0.05, 0.16, 0)
    M = at(28.17, 0.0, 47.75) @ rot('x', 9) @ rot('z', 6)
    room.add('oak', helve, M)
    room.add('ironworn', head, M)


def walls():
    """What has been hung up and stood against the walls: shields, a wheel, an apron, and the workshop's own small shrine."""
    B = lambda y, z, tip=4: at(X1 - 0.05, y, z, -90) @ rot('x', -tip)      # its back to the east wall
    for y, z, r, mat in ((2.62, 40.05, 0.40, 'bronze'), (3.02, 41.45, 0.27, 'copper'), (2.80, 48.78, 0.44, 'bronze')):
        S = B(y, z) @ rot('x', 90)
        room.add(mat, lathe([(r, 0.0), (r + 0.004, 0.006), (r * 0.94, 0.020), (r * 0.90, 0.016), (r * 0.70, 0.050), (r * 0.34, 0.078), (r * 0.30, 0.074), (r * 0.27, 0.086), (r * 0.24, 0.135), (r * 0.12, 0.165), (0, 0.172)], 26), S)
        room.add('iron', [tkit.geo(lathe([(0.013, 0.012), (0.009, 0.026), (0, 0.030)], 6)).xf(shift(r * 0.92 * math.cos(a), 0, r * 0.92 * math.sin(a))) for a in (tkit.TAU * k / 8 for k in range(8))], S)
    # Two spears crossed behind the great one.
    for s in (-1, 1):
        P = at(X1 - 0.035, 2.80, 48.78) @ rot('x', s * 33)
        room.add('oak', tube([(0, -0.95, 0), (0, 0.95, 0)], 0.013, 7), P)
        room.add('ironworn', tkit.loft([[(sx * d, y, sz * w) for sx, sz in ((-1, 0), (0, -1), (1, 0), (0, 1))] for y, d, w in ((0.94, 0.013, 0.013), (1.00, 0.010, 0.036), (1.10, 0.007, 0.028), (1.24, 0.001, 0.001))]), P)
    # A cart's wheel, its new tyre on, leaning by the coal.
    r = 0.52
    W = at(X1 - 0.30, r * 0.985 + 0.02, 46.42, -90) @ rot('x', -15)
    room.add('iron', tkit.geo(turn(tkit.loft([[(q * math.cos(a), y, q * math.sin(a)) for q, y in ((r, -0.032), (r + 0.014, -0.032), (r + 0.014, 0.032), (r, 0.032))] for a in (tkit.TAU * k / 32 for k in range(32))], loop=True), 'x', 90)), W)
    room.add('oak', tkit.geo(turn(tkit.loft([[(q * math.cos(a), y, q * math.sin(a)) for q, y in ((r - 0.085, -0.036), (r - 0.001, -0.036), (r - 0.001, 0.036), (r - 0.085, 0.036))] for a in (tkit.TAU * k / 32 for k in range(32))], loop=True), 'x', 90)), W)
    room.add('oak', tkit.geo(turn(lathe([(0, -0.11), (0.052, -0.11), (0.075, -0.06), (0.080, 0.0), (0.075, 0.06), (0.052, 0.11), (0, 0.11)], 20), 'x', 90)), W)
    room.add('oak', [tkit.geo(tkit.loft([[(w * math.cos(b), y, w * 0.72 * math.sin(b)) for b in (tkit.TAU * i / 6 for i in range(6))] for y, w in ((0.07, 0.022), (0.24, 0.018), (r - 0.08, 0.021))])).xf(rot('z', 36 * k)) for k in range(10)], W)
    # An apron and a cloak on pegs by the bench's end.
    for x, mat, w, h, y, n in ((33.42, 'leather', 0.44, 0.78, 1.78, 3), (33.98, 'cloth', 0.50, 1.02, 1.86, 9)):
        room.add('oak', tube([(x, y, Z0), (x, y + 0.02, Z0 + 0.11)], [0.014, 0.011], 7))
        rows = []
        for t, k in ((0.0, 0.10), (0.06, 0.45), (0.2, 0.72), (0.5, 0.92), (0.8, 1.0), (1.0, 1.04)):
            row = [(x + w / 2 * k * (2 * i / 14 - 1), y + 0.015 - h * t - 0.03 * abs(2 * i / 14 - 1) * (t < 0.1), Z0 + 0.075 - 0.03 * t + 0.030 * k * math.sin(i * 1.55 + n) * (0.3 + t)) for i in range(15)]
            rows.append(row + [(a, b, c - 0.008) for a, b, c in row[::-1]])
        room.add(mat, tkit.loft(rows))
    shrine()


def shrine():
    """The founders' god in his niche by the window, a lamp before him: Vulcan by day; after hours the first drake."""
    x, y, z = 28.10, 1.62, Z0
    room.add('stone', [block(x - 0.27, x + 0.27, y - 0.07, y, z, z + 0.24, bevel=0.012), block(x - 0.24, x + 0.24, y - 0.12, y - 0.07, z, z + 0.18, bevel=0.012)], grain='x')
    room.add('marble', [lathe([(0, 0), (0.032, 0), (0.032, 0.015), (0.022, 0.025), (0.020, 0.36), (0.030, 0.378), (0.030, 0.395), (0, 0.395)], 11)], at(x - 0.20, y, z + 0.17))
    room.add('marble', [lathe([(0, 0), (0.032, 0), (0.032, 0.015), (0.022, 0.025), (0.020, 0.36), (0.030, 0.378), (0.030, 0.395), (0, 0.395)], 11)], at(x + 0.20, y, z + 0.17))
    room.add('stone', [block(x - 0.27, x + 0.27, y + 0.395, y + 0.45, z, z + 0.24, bevel=0.010), prism([(x - 0.28, y + 0.45), (x + 0.28, y + 0.45), (x, y + 0.62)], z, z + 0.22, 'z', bevel=0.010)], grain='x')
    room.add('soot', block(x - 0.22, x + 0.22, y, y + 0.395, z + 0.002, z + 0.010, bevel=0))
    import sculpt as S
    if DAY:                                                         # a bearded smith with his hammer up
        f = S.blend(0.010, S.path([(0, 0.03, 0), (0, 0.13, 0)], [0.036, 0.030]), S.ell((0, 0.165, 0), (0.040, 0.045, 0.028)), S.path([(-0.036, 0.185, 0), (-0.062, 0.235, 0.012), (-0.040, 0.275, 0.016)], [0.015, 0.012, 0.010]), S.path([(0.036, 0.185, 0), (0.056, 0.140, 0.012), (0.040, 0.105, 0.030)], [0.015, 0.012, 0.010]), S.ell((0, 0.238, 0.002), (0.020, 0.026, 0.022)), S.ell((0, 0.218, 0.014), (0.013, 0.020, 0.012)))
        room.add('bronze', S.mould(f, 0.006, 1700), at(x, y, z + 0.12))
        room.add('bronze', [block(-0.072, -0.012, 0.284, 0.306, 0.006, 0.028, bevel=0.003)], at(x, y, z + 0.12))
    else:
        f = S.blend(0.012, S.path(S.curve([(0.055, 0.02, -0.02), (0.0, 0.018, 0.03), (-0.055, 0.03, 0.0), (-0.02, 0.055, -0.035), (0.035, 0.085, -0.01), (0.02, 0.140, 0.012), (-0.015, 0.185, 0.0), (-0.004, 0.225, 0.018), (0.012, 0.232, 0.052)], 4), S.along([0.008, 0.018, 0.026, 0.030, 0.028, 0.022, 0.019, 0.022, 0.012], 33)), S.path([(-0.006, 0.236, 0.010), (-0.020, 0.275, -0.012)], [0.008, 0.002]), S.path([(0.010, 0.238, 0.008), (0.012, 0.279, -0.014)], [0.008, 0.002]))
        room.add('bronze', S.mould(f, 0.006, 2100), at(x, y, z + 0.12))
    room.add('clay', lathe([(0, 0), (0.030, 0), (0.042, 0.012), (0.040, 0.024), (0.020, 0.030), (0, 0.030)], 16), at(x + 0.10, y, z + 0.17))
    room.add('flame', tkit.loft([[(r * math.cos(b), h, r * math.sin(b)) for b in (tkit.TAU * i / 7 for i in range(7))] for h, r in ((0.026, 0.004), (0.040, 0.010), (0.056, 0.008), (0.080, 0.001))]), at(x + 0.135, y, z + 0.175), ghost=True)


# -- what is real and old in it (../SOURCES.md): a museum's scan by the casting place, and a painting let into the wall past the hearth, which smithy.js draws

HEAD = (32.95, 1.22, 47.95, 218.0)                             # the post's middle and its top, and which way he looks, degrees: down, over the anvil, to whoever comes in; his shoulders are square to the post (smithy.js BUST)
SEAT, MIDDLE = 0.160, (-0.0595, 0.0165)                        # the scan's turned foot and the block on it end here; how far the foot stands off the axis through his head
SQUARE, BLOCK = -40.0, ((-0.115, 0.053), (-0.052, 0.120))      # his shoulders and that block are turned so far from his face, degrees; the block's sides, across them and before them
VASE = (46.94, 1.505)                                          # the painting's middle along the wall, and its foot (smithy.js VASE)


def portrait():
    """The strong man at rest, on an iron-bound post of oak beside the mould: Herakles, of the Farnese type (scan.py), as if he were the next to be cast."""
    x, top, z, gaze = HEAD
    M = at(x, 0, z, 180)
    room.add('oak', block(-0.165, 0.165, 0, top - 0.055, -0.165, 0.165, bevel=0.012), M, dice=0.4)
    room.add('oakdark', block(-0.200, 0.200, top - 0.055, top, -0.200, 0.200, bevel=0), M, grain='x', dice=0.2)
    for y in (0.10, top - 0.20):
        room.add('iron', block(-0.171, 0.171, y, y + 0.052, -0.171, 0.171, bevel=0.003), M, grain='x')
        room.add('ironworn', [block(u - 0.010, u + 0.010, y + 0.016, y + 0.036, 0.168, 0.178, bevel=0.004) for u in (-0.115, 0.115)], M)
        room.add('ironworn', [block(0.168, 0.178, y + 0.016, y + 0.036, u - 0.010, u + 0.010, bevel=0.004) for u in (-0.115, 0.115)], M)
    room.add('marble', block(-0.128, 0.128, top - 0.385, top - 0.255, 0.160, 0.171, bevel=0.003), M, grain='x')
    room.add('ironworn', [block(u - 0.005, u + 0.005, top - 0.325, top - 0.315, 0.170, 0.175, bevel=0) for u in (-0.118, 0.118)], M)
    room.spot('name', (M @ np.array([0, top - 0.320, 0.1716, 1.0]))[:3])
    room.spot('vase', (X1 - 0.004, VASE[1] - 0.134, VASE[0]))
    G = at(x, top, z, gaze) @ shift(-MIDDLE[0], 0, -MIDDLE[1])
    room.pivot('bust', (G @ np.array([0, 0, 0, 1.0]))[:3])
    skin, turned = cast('herakles-farnese'), rot('y', SQUARE)[:3, :3]
    T = skin.L.reshape(-1, 3)
    up = np.any(skin.V[T][:, :, 1] > SEAT, axis=1)
    low = skin.V[:, 1] < SEAT                                       # what reaches down into the block ends in it
    inside = np.clip(skin.V @ turned, [BLOCK[0][0] + 0.004, SEAT - 0.003, BLOCK[1][0] + 0.004], [BLOCK[0][1] - 0.004, SEAT - 0.003, BLOCK[1][1] - 0.004]) @ turned.T
    V = np.where(low[:, None], inside, skin.V)
    room.add('statuary', type(skin)(V, T[up], skin.N.reshape(-1, 3, 3)[up].reshape(-1, 3), skin.K.reshape(-1, 3)[up].ravel(), skin.ramp, skin.finish), G, to='bust')
    room.add('statuary', block(*BLOCK[0], 0.108, SEAT + 0.002, *BLOCK[1], bevel=0.003), G @ rot('y', SQUARE), to='bust', tone=0.62)
    room.add('statuary', lathe([(0.116, 0), (0.121, 0.012), (0.117, 0.027), (0.106, 0.033), (0.082, 0.047), (0.074, 0.063), (0.079, 0.079), (0.097, 0.089), (0.103, 0.099), (0.099, 0.110), (0, 0.112)], 30), G @ shift(MIDDLE[0], 0, MIDDLE[1]), to='bust', tone=0.62)
    room.close = ['bust']


def small_folk():
    """After hours the bench has a second shop on it, for smiths a hand high: an anvil on a bobbin, a hammer, a stool, a ladder up."""
    M = at(30.62, 0.872, 39.02, 200) if not DAY else None
    if M is None:
        return
    room.add('oak', lathe([(0, 0), (0.040, 0), (0.040, 0.012), (0.026, 0.020), (0.026, 0.055), (0.040, 0.063), (0.040, 0.075), (0, 0.075)], 18), M)
    sect = lambda y, hx, hz: [(sx * hx, y, sz * hz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    room.add('ironworn', tkit.bev(tkit.loft([sect(0.075, 0.026, 0.017), sect(0.084, 0.016, 0.010), sect(0.092, 0.016, 0.010), sect(0.102, 0.032, 0.012), sect(0.116, 0.033, 0.012)]), 0.0015), M)
    helve, head = hammer(0.085, 0.013, 0.034, 0)
    H = M @ shift(0.015, 0.123, 0.02) @ rot('y', 40) @ rot('x', 84)
    room.add('oak', helve, H @ np.diag([0.35, 1, 0.35, 1]))
    room.add('ironworn', head, H)
    room.add('hot', block(-0.024, 0.010, 0.116, 0.121, -0.003, 0.003, bevel=0.001), M, ghost=True)
    room.add('oak', lathe([(0, 0.038), (0.022, 0.038), (0.022, 0.046), (0, 0.047)], 14), M @ shift(-0.03, 0, 0.085))
    room.add('oak', [tube([(-0.03 + 0.014 * math.cos(a), 0.04, 0.085 + 0.014 * math.sin(a)), (-0.03 + 0.021 * math.cos(a), 0, 0.085 + 0.021 * math.sin(a))], 0.003, 5) for a in (0.3, 2.4, 4.5)], M)
    room.add('copper', bowl(0.028, 0.016, 14), M @ shift(0.085, 0, 0.05))
    L = at(30.40, 0.0, 39.42) @ rot('x', -13)
    room.add('oak', [tube([(s * 0.032, 0.0, 0), (s * 0.028, 0.93, 0)], 0.006, 6) for s in (-1, 1)] + [tube([(-0.032, 0.06 + 0.072 * k, 0), (0.032, 0.06 + 0.072 * k, 0)], 0.0042, 5) for k in range(12)], L)


def on_the_bench():
    """More of the day's work: a saucepan just off the lathe, plates, a lamp, wire."""
    pan = at(29.62, 0.872, 38.76, 24)
    room.add('bronze', lathe([(0, 0), (0.078, 0), (0.092, 0.012), (0.104, 0.090), (0.110, 0.096), (0.110, 0.102), (0.100, 0.100), (0.086, 0.016), (0, 0.010)], 24), pan)
    room.add('bronze', prism([(0.100, 0.020), (0.150, 0.011), (0.225, 0.013), (0.250, 0.028), (0.262, 0.0), (0.250, -0.028), (0.225, -0.013), (0.150, -0.011), (0.100, -0.020)][::-1], -0.004, 0.004, 'z', 0.0015), pan @ shift(0, 0.095, 0) @ rot('x', 90))
    for k in range(3):
        room.add('bronze' if k % 2 else 'copper', bowl(0.155 - 0.004 * k, 0.026, 18), at(31.52, 0.872 + 0.016 * k, 38.70))
    room.add('bronze', [tkit.geo(ring(0.075 - 0.002 * k, 0.0045, 16, 4)).xf(shift(32.45, 0.879 + 0.008 * k, 38.76)) for k in range(5)])
    lampstand = at(28.82, 0.872, 38.62)
    room.add('bronze', lathe([(0, 0), (0.060, 0), (0.062, 0.010), (0.022, 0.026), (0.011, 0.05), (0.011, 0.20), (0.020, 0.215), (0.052, 0.228), (0.056, 0.240), (0, 0.236)], 22), lampstand)
    room.add('bronze', lathe([(0, 0.238), (0.030, 0.240), (0.044, 0.256), (0.038, 0.270), (0.015, 0.276), (0, 0.276)], 20), lampstand)
    room.add('bronze', tube([(0.036, 0.256, 0), (0.066, 0.262, 0), (0.080, 0.270, 0)], [0.016, 0.011, 0.010], 9), lampstand)
    room.add('flame', tkit.loft([[(r * math.cos(b), h, r * math.sin(b)) for b in (tkit.TAU * i / 7 for i in range(7))] for h, r in ((0.270, 0.004), (0.286, 0.010), (0.304, 0.008), (0.332, 0.001))]), lampstand @ shift(0.080, 0, 0), ghost=True)


def hung():
    """What hangs from the beams: a chain and hook over the anvil, lamps, coils, herbs."""
    room.add('iron', chain((31.35, EAVE - 0.26, 45.2), 18, 0.066), dice=None)
    room.add('ironworn', tube([(31.35, 2.38, 45.2), (31.35, 2.30, 45.2), (31.39, 2.24, 45.2), (31.37, 2.17, 45.2), (31.30, 2.17, 45.2), (31.27, 2.23, 45.2)], [0.012, 0.013, 0.014, 0.014, 0.011, 0.005], 9))
    for k, (x, y, z) in enumerate(LAMPS):
        lamp(x, y, z, k)
    for x, z, r in ((29.55, 47.3, 0.20),):
        room.add('rope', [tkit.geo(turn(ring(r - 0.006 * k, 0.015, 22, 6, 1.25), 'x', 90)).xf(shift(x + 0.15 + 0.012 * k, EAVE - 0.42, z)) for k in range(3)])
        room.add('iron', tube([(x + 0.13, EAVE - 0.10, z), (x + 0.20, EAVE - 0.16, z), (x + 0.20, EAVE - 0.12, z)], 0.007, 6))


LAMPS = ((31.35, 3.02, 47.35), (29.55, 2.86, 40.9), (33.75, 3.1, 40.2))


def lamp(x, y, z, k):
    """A bronze hanging lamp with three spouts, on chains from a tie beam."""
    M = at(x, y, z, 25 * k)
    room.add('bronze', lathe([(0, -0.055), (0.03, -0.05), (0.085, -0.02), (0.105, 0.015), (0.098, 0.035), (0.055, 0.045), (0.050, 0.060), (0.030, 0.075), (0, 0.080)], 20), M)
    for j in range(3):
        a = tkit.TAU * j / 3
        S = M @ rot('y', math.degrees(a))
        room.add('bronze', tube([(0.085, -0.004, 0), (0.135, 0.002, 0), (0.165, 0.014, 0)], [0.030, 0.021, 0.020], 10), S)
        if not DAY:
            room.add('flame', tkit.loft([[(r * math.cos(b), h, r * math.sin(b)) for b in (tkit.TAU * i / 8 for i in range(6))] for h, r in ((0.018, 0.006), (0.040, 0.013), (0.085, 0.002))]), S @ shift(0.160, 0, 0), ghost=True)
            if j == 0:
                room.spot('lamp-%d' % k, (x, y + 0.06, z))
    run = EAVE - 0.26 - y
    for j in range(3):
        a = tkit.TAU * (j + 0.5) / 3
        room.add('bronze', tube([(0.092 * math.cos(a), 0.030, 0.092 * math.sin(a)), (0, 0.42, 0)], 0.0035, 5), M)
    room.add('iron', tube([(x, y + 0.42, z), (x, EAVE - 0.26, z)], 0.005, 5))


def litter():
    """What is on the floor: a pail, a broom, a stool, straw, a scrap or two."""
    q = rng('litter')
    M = at(34.08, 0, 46.93, 20)
    room.add('oak', staves(0.27, 0.115, 0.145, 11, 0.014), M)
    room.add('iron', [band(0.122, 0.126, 0.04, 0.062, 0.004, 24), band(0.140, 0.144, 0.20, 0.222, 0.004, 24), tube([(-0.142, 0.25, 0), (-0.12, 0.36, 0), (0, 0.41, 0), (0.12, 0.36, 0), (0.142, 0.25, 0)], 0.006, 6)], M)
    # A three-legged stool by the bench.
    S = at(31.55, 0, 39.75, 15)
    room.add('oak', lathe([(0, 0.44), (0.165, 0.44), (0.172, 0.452), (0.168, 0.478), (0.12, 0.482), (0, 0.476)], 28), S, grain='x')
    for j in range(3):
        a = tkit.TAU * j / 3
        room.add('oak', tube([(0.10 * math.cos(a), 0.45, 0.10 * math.sin(a)), (0.185 * math.cos(a), 0, 0.185 * math.sin(a))], [0.018, 0.015], 9), S)
    # Straw and shavings, drifted against things.
    for x, z, n, r in ((28.9, 39.6, 16, 0.5), (28.4, 47.6, 20, 0.5), (33.9, 40.0, 12, 0.5), (30.1, 46.9, 12, 0.5))[:4 if DAY else 2]:
        for k in range(n):
            a, d = 6.283 * q.random(), r * math.sqrt(q.random())
            room.add('straw', tkit.loft([[(s * 0.0022, 0.002 + e, t) for s, e in ((-1, 0), (1, 0), (0, 0.003))] for t in (-0.05 - 0.05 * q.random(), 0.05 + 0.05 * q.random())]), at(x + d * math.cos(a), 0.002 * (k % 4), z + d * math.sin(a), 360 * q.random()))
    broom = at(33.42, 0.02, 38.62) @ rot('x', 8) @ rot('z', -7)
    room.add('oak', tube([(0, 0.35, 0), (0, 1.45, 0)], 0.013, 8), broom)
    room.add('straw', [tube([(0.012 * math.cos(b), 0.42, 0.012 * math.sin(b)), (0.055 * math.cos(b), 0.20, 0.035 * math.sin(b)), (0.085 * math.cos(b), 0.0, 0.05 * math.sin(b))], [0.010, 0.013, 0.008], 5) for b in (tkit.TAU * j / 12 for j in range(12))], broom)
    room.add('rope', band(0.028, 0.034, 0.34, 0.40, 0.006, 16), broom)


# -- who blows the fire

def bellows():
    """Office hours: a pair of pear-shaped boards with pleated leather between, on a frame, its nose in the hearth's cheek."""
    c = np.array([35.15, 0.0, 41.05])
    M = at(c[0], 0.78, c[2], 0)                                       # its long axis is z: the nose toward the hearth (+z)
    out_ = lambda k, t: 0.40 * k * (math.sin(math.pi * min(1, (t + 0.03) / 1.03) ** 0.62) ** 0.72) if 0 < t < 1 else 0.0
    T = [0.0, 0.03, 0.09, 0.18, 0.30, 0.42, 0.55, 0.68, 0.80, 0.90, 0.97]
    wide = lambda t: 0.09 + 0.36 * math.sin(math.pi * (1 - t) ** 0.75 * 0.98 + 0.02) ** 0.8
    outline = [(wide(t), 0.62 - 1.30 * (1 - t)) for t in T]
    poly = [(x, z) for x, z in outline] + [(-x, z) for x, z in outline[::-1]]
    room.add('oak', tkit.bev(prism(poly, -0.025, 0.02, 'y'), 0.008), M, grain='z', dice=0.4)
    room.pivot('bellows', (c[0], 0.86, c[2] + 0.60))
    tilt = rot('x', 15)
    P = at(c[0], 0.86, c[2] + 0.60) @ tilt @ shift(0, 0, -0.60)
    room.add('oak', tkit.bev(prism(poly, 0.0, 0.045, 'y'), 0.010), P, to='bellows', grain='z', dice=0.4)
    room.add('oak', block(-0.30, 0.30, 0.045, 0.10, -0.42, -0.34, bevel=0.012), P, to='bellows', grain='x')
    room.add('oak', block(-0.24, 0.24, 0.045, 0.09, 0.02, 0.09, bevel=0.012), P, to='bellows', grain='x')
    room.add('iron', [tkit.geo(lathe([(0.013, 0.043), (0.009, 0.056), (0, 0.060)], 6)).xf(shift(0.92 * x, 0, z)) for x, z in poly[1:-1:2]], P, to='bellows')
    # The leather: pleats between the two boards, drawn in at the folds; squashed by the site as the board comes down.
    rows, n = [], 9
    for k in range(n):
        f = k / (n - 1)
        q = 1.0 if k % 2 == 0 else 0.86
        L = at(c[0], 0.80 + 0.06 * f, c[2] + 0.60 * f) @ rot('x', 15 * f) @ shift(0, 0, -0.60 * f)
        rows.append([tuple((L @ np.array([x * q * 0.985, 0, (z + 0.03) * q - 0.03, 1.0]))[:3]) for x, z in poly])
    room.add('leather', tkit.loft(rows, caps=False), to='skin')
    room.pivot('skin', (c[0], 0.80, c[2] + 0.60))
    # Nose, frame, weight and the pole that works it.
    room.add('iron', lathe([(0.10, 0), (0.085, 0.08), (0.045, 0.30), (0.036, 0.62), (0.044, 0.63), (0.026, 0.64), (0, 0.62)], 22), at(c[0], 0.80, c[2] + 0.58) @ rot('x', 90))
    room.add('oak', legs(c[0] - 0.36, c[0] + 0.36, c[2] - 0.55, c[2] + 0.42, 0.755, 0.09), dice=0.4)
    room.add('oak', [block(c[0] - 0.40, c[0] + 0.40, 0.66, 0.755, z - 0.045, z + 0.045, bevel=0.012) for z in (c[2] - 0.55, c[2] + 0.42)], grain='x', dice=0.4)
    room.add('oak', [block(x - 0.035, x + 0.035, 0.20, 0.27, c[2] - 0.55, c[2] + 0.42, bevel=0.010) for x in (c[0] - 0.36, c[0] + 0.36)], grain='z', dice=0.4)
    room.add('oak', [block(x - 0.05, x + 0.05, 0, 2.25, c[2] - 0.80, c[2] - 0.70, bevel=0.014) for x in (c[0] - 0.42, c[0] + 0.42)], dice=0.5)
    room.add('oak', block(c[0] - 0.52, c[0] + 0.52, 2.18, 2.28, c[2] - 0.81, c[2] - 0.69, bevel=0.014), grain='x', dice=0.4)
    room.pivot('pole', (c[0], 2.05, c[2] - 0.75))
    room.add('oak', tube([(c[0] + 0.01, 2.05, c[2] + 0.35), (c[0], 2.05, c[2] - 0.75), (c[0], 2.05, c[2] - 1.35)], [0.026, 0.034, 0.030], 12), to='pole', grain='z')
    room.add('iron', tube([(c[0], 2.02, c[2] - 1.28), (c[0], 1.32, c[2] - 1.28)], 0.007, 6), to='pole')
    room.add('oak', tube([(c[0] - 0.13, 1.30, c[2] - 1.28), (c[0] + 0.13, 1.30, c[2] - 1.28)], 0.019, 10), to='pole', grain='x')
    room.add('iron', chain((c[0], 2.03, c[2] + 0.28), 13, 0.05), to='pole')
    room.spot('tuyere', (c[0], 0.98, HZ0 + 0.2))


def drake():
    """After hours: a drake as long as a man lies along the hearth's end, its head over the cheek, and breathes on the coals. Its head and neck are the
    site's to move."""
    import companions
    import sculpt
    sculpt.LEVEL = 0.150                                           # it was made for half this size, and half the budget
    size = 1.0
    r = companions.wyrmling('forge-drake', size)
    fold = {}
    for sg, side in ((-1, 'R'), (1, 'L')):
        fold['wing.' + side] = (0, sg * -74, sg * 26)
        fold['wing-fore.' + side] = (0, sg * 112, sg * -30)
        fold['wing-hand.' + side] = (0, sg * -152, sg * 10)
        fold['fore.' + side] = (44, 0, sg * 6)
        fold['fore-low.' + side] = (-124, 0, 0)
        fold['fore-paw.' + side] = (78, 0, 0)
        fold['hind.' + side] = (-58, 0, sg * 12)
        fold['hind-low.' + side] = (132, 0, 0)
        fold['hind-paw.' + side] = (-74, 0, 0)
    pose = {**fold, 'neck0': (-6, 0, 0), 'neck1': (10, -4, 0), 'neck2': (12, -6, 0), 'neck3': (8, -6, 0), 'head': (4, -6, 0), 'jaw': (12, 0, 0), 'tail0': (4, -30, 0), 'tail1': (4, -38, 0), 'tail2': (4, -38, 0), 'tail3': (2, -34, 0), 'tail4': (0, -26, 0)}
    W = r.matrices(pose)
    M = at(35.30, -0.10, 41.02, 2)
    paint = {'stone-scale-teal': 'scale', 'stone-scale-gold': 'scale', 'stone-horn': 'horn', 'stone-membrane': 'membrane', 'stone-eye': 'eye', 'lit-eye': 'eye', 'stone-skin': 'membrane'}      # the last: the roof of its mouth, and its tongue
    head = M @ np.array(W['neck1'])
    room.pivot('head', (head @ np.array([*r.bones['neck1'][1], 1.0]))[:3])
    room.pivot('jaw', (M @ np.array(W['head']) @ np.array([*r.bones['jaw'][1], 1.0]))[:3])
    room.spot('mouth', (M @ np.array(W['head']) @ np.array([0, 1.42 * size, 1.30 * size, 1.0]))[:3])
    for bone, mat, g in r.parts:
        to = 'jaw' if bone == 'jaw' else 'head' if bone in ('neck1', 'neck2', 'neck3', 'head') else 'still'
        if hasattr(g, 'K') and paint[mat] == 'scale':              # its place on its four colours (companions.py HIDE), as a share, and a little lighter than out of doors: by the fire the dark of its back would be black
            g = type(g)(g.V, g.L.reshape(-1, 3), g.N, 0.24 + 0.76 * np.asarray(g.K, dtype=float) / 3, g.ramp, g.finish)
        room.add(paint[mat], g, M @ np.array(W[bone]), to=to, tone=None if hasattr(g, 'K') else 0.5)
    # The bed it lies on: sacking and straw on a low stone shelf, worn hollow.
    room.add('stone', block(34.45, X1 - 0.04, 0, 0.12, 39.75, 42.30, bevel=0.02), dice=0.5)
    q = rng('nest')
    for k in range(14):
        a, d = 6.283 * q.random(), 0.75 + 0.25 * q.random()
        room.add('straw', tkit.loft([[(s * 0.003, 0.002 + e, t) for s, e in ((-1, 0), (1, 0), (0, 0.004))] for t in (-0.10, 0.10)]), at(35.42 + 0.85 * d * math.cos(a), 0.125 + 0.004 * (k % 5), 41.0 + 1.15 * d * math.sin(a), 360 * q.random()))


def everything():
    fire()
    fuel()
    anvil()
    tub()
    casting()
    balance()
    bench()
    shelf()
    coal()
    stock()
    logs()
    hung()
    walls()
    on_the_bench()
    small_folk()
    portrait()
    litter()
    if DAY:
        bellows()
    else:
        drake()


def lights():
    room.point(FIRE, (HX0 + 0.75, 1.35, MID), 260, 0.22)
    if DAY:
        room.sun(SUNNY, SUN, 6.0, 0.8)
        c = ((LOUVRE[0] + LOUVRE[1]) / 2, under((LOUVRE[2] + LOUVRE[3]) / 2) + 0.45, (LOUVRE[2] + LOUVRE[3]) / 2)
        room.area(SUNNY, c, (c[0], 0, c[2] - 0.6), 1.3, 1.2, 70)
        room.point(SUNNY, (28.90, 1.22, 38.70), 1.6, 0.02)              # the lamp on the bench, and the shrine's
        room.point(SUNNY, (28.24, 1.72, 38.62), 0.5, 0.02)
        room.area(SKY, (26.3, 2.0, MID), (30, 0.9, MID), 3.4, 3.9, 240)
    else:
        for k, (x, y, z) in enumerate(LAMPS):
            for j in range(3):                                      # from each of its flames
                a = math.radians(25 * k) + tkit.TAU * j / 3
                room.point(SUNNY, (x + 0.20 * math.cos(a), y + 0.05, z - 0.20 * math.sin(a)), 34, 0.03)
        room.point(SUNNY, (28.90, 1.24, 38.72), 26, 0.02)
        room.point(SUNNY, (28.24, 1.74, 38.64), 4, 0.02)
        room.sun(SKY, MOON, 1.2, 1.2)
        room.area(SKY, (26.3, 2.0, MID), (30, 0.9, MID), 3.4, 3.9, 80)
    for a, b, y0, y1 in PLAN['windows']:
        room.area(SKY, (X0 - 0.4, (y0 + y1) / 2, (a + b) / 2), (X0 + 3, (y0 + y1) / 2 - 1.0, (a + b) / 2), b - a, y1 - y0, 60 if DAY else 14)
    # What comes in at the door and up off the floor, after hours what the lamps throw: bent down as he is, his face would be in its own shade. And the same for the painting, which looks at the door.
    room.area(SKY if DAY else SUNNY, (31.95, 1.15, 46.75), (32.90, 1.78, 47.85), 0.30, 0.30, 0.28 if DAY else 0.42, spread=34)
    room.area(SKY if DAY else SUNNY, (34.90, 1.93, VASE[0]), (X1, 2.09, VASE[0]), 0.50, 0.50, 2.2 if DAY else 1.7, spread=75)
    # Nothing comes in but by the openings.
    room.shade(parts.wall(16, 0.0, 9.0, 0.3, [{'u': 16 - (51.6 - MID) + 0.4, 'w': DOOR['w'], 'y0': 0.0, 'y1': DOOR['spring'], 'arch': True}]) and block(X1 + 0.12, X1 + 0.3, 0, 8, Z0 - 0.5, Z1 + 0.5, bevel=0))


fabric()
hearth()
everything()
lights()
room.outside = [(x, y, z) for x in (24.5, 19.0) for z in (42.0, 44.0, 46.0) for y in (1.6,)]
room.write(FOLDER)
