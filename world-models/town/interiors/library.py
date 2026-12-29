# The library's inside (rooms.py 'library'): a Roman reading room, two tiers of shelves round a long table, a goddess in her niche and a tall window over her.
# Every post of the site is a scroll in one of the eight cupboards of the lower tier, by what it is about; the gallery's eight bays are the eight ages of the
# canon the owner's paper was read for. After hours the shelves hold bound books, the niche a sage of the folk, and what flies along the gallery is a dragon.
#
#   blender --background --python library.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the room's own floor, 0.36 over the piazza; src/world/village/interiors/plan.js has the same stands
# as solids, and the cupboards' places (BAYS, ROWS, STEP) must be its own. The rolls and books on the shelves are written here as one small triangle each,
# with its light: the site makes the roll of it (library.js). What is written anywhere is the site's too.
import math
import os
import sys

import bmesh
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import sculpt as S                                             # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, place, prism, rot, shift, tube, turn      # noqa: E402
from interiors import faces                                    # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import arc, bowl, jug, lamp, ring, sheet, strip      # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
PLAN = ROOMS['library']
X0, X1, Z0, Z1 = PLAN['room']
DOOR = PLAN['door']
CX = DOOR['mid']
CEIL = 6.40
DEEP = 1.15                                                    # the gallery, from the wall to the middle of its columns
BEAM = 0.17                                                    # half of what lies on them
UNDER, OVER = 3.12, 3.70                                       # the gallery's soffit, and its floor
NICHE = (1.20, 2.55)                                           # the goddess's: half its width, where its arch springs
LIGHT = (0.95, 4.35, 5.20)                                     # the window: half its width, its sill, where its arch springs
SUN = (0.10, 0.70, 0.70) if DAY else (-0.34, 0.72, 0.60)       # toward the sun, or the moon: lower than the town's, or it would never reach the table
BAYS = [((X0, 82.65), 90), ((X0, 85.38), 90), ((X0, 88.10), 90), ((-19.30, Z1), 180), ((-12.70, Z1), 180), ((X1, 88.10), -90), ((X1, 85.38), -90), ((X1, 82.65), -90)]
ROWS, STEP, COLUMNS = (1.82, 1.46, 1.10), 0.42, 5
STACK = (3.75, 0.40, 5)                                        # the gallery's shelves: the lowest, how far apart, how many
room = Room('library', MODE)
LAMPS, HIGH, SKY = 0, 1, 2                                     # the light map's three: every flame; what comes by the window; what comes by the door
FLAMES, LIT = [], []


def at(x, y, z, yaw=0.0, scale=1.0):
    return place(x, y, z, yaw, scale)


def rng(name):
    return tkit.rng(('library', name))


def plain_lamp():
    """shapes.lamp() for one that hangs out of reach."""
    return [lathe([(0, 0.004), (0.030, 0.010), (0.062, 0.050), (0.038, 0.073), (0, 0.068)], 12), tube([(0.045, 0.046, 0), (0.095, 0.050, 0), (0.118, 0.062, 0)], [0.024, 0.016, 0.017], 6)], (0.120, 0.112, 0.0)


def near_lamp():
    """The same for one that hangs at the height of the eye: round, with a filling hole and a rim."""
    body = shaft([(0.030, 0.004), (0.052, 0.018), (0.063, 0.040), (0.060, 0.056), (0.044, 0.070), (0.022, 0.074)], 12)
    return [body, tube(S.curve([(0.045, 0.044, 0), (0.095, 0.048, 0), (0.122, 0.064, 0)], 2), S.along([0.026, 0.016, 0.018], 5), 7)], (0.122, 0.114, 0.0)


def oil(M, k=0, watts=1.0, size=1.0, far=False, eye=False):
    F = M @ np.diag([size, size, size, 1.0])
    bronze, nose = near_lamp() if eye else plain_lamp() if far else lamp()
    room.add('bronze', bronze, F)
    LIT.extend((F @ np.array([nose[0], nose[1] - 0.050, nose[2], 1.0]))[:3])
    FLAMES.append(((F @ np.array([*nose, 1.0]))[:3], watts))


def solid(bm):
    """Closed, its faces turned outward."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return geo(bm)


def mitred(section, path, fine=0.7, out=1.0):
    """A moulding [(off, y)] along a line of (x, z), its corners cut at the half angle. off goes to the left of the way it runs (out = 1)."""
    P = [np.array(p, dtype=float) for p in path]
    line = []
    for a, b in zip(P, P[1:]):
        n = max(1, round(float(np.linalg.norm(b - a)) / fine))
        line += [a + (b - a) * k / n for k in range(n)]
    line.append(P[-1])
    ways = [(b - a) / np.linalg.norm(b - a) for a, b in zip(line, line[1:])]
    side = [np.array([w[1], -w[0]]) * out for w in ways]
    rings = []
    for i, p in enumerate(line):
        a, b = side[max(0, i - 1)], side[min(i, len(side) - 1)]
        m = (a + b) / (1.0 + a @ b)
        rings.append([(p[0] + m[0] * o, y, p[1] + m[1] * o) for o, y in section])
    return solid(loft(rings))


def gallery_line(s, off=0.0):
    """The gallery's edge on one side, seen from the room: down the side wall, along the back, and in to the wall by the niche. s: -1 west, 1 east."""
    a, b, c, d = CX + s * (X1 - CX - DEEP + BEAM * -1 + off * -1), Z0, Z1 - DEEP - BEAM - off, CX + s * (1.75 - BEAM - off)
    return [(a, b), (a, c), (d, c), (d, Z1)]


def way(s):
    return 1.0 if s < 0 else -1.0


# -- the fabric

def fabric():
    room.add('libraryfloor', block(X0 - 0.02, X1 + 0.02, -0.05, 0.012, Z0 - 0.02, Z1 + 0.02, bevel=0), mapped=True, only=[(0, 1, 0)])
    room.add('libraryfloor', prism([(CX - NICHE[0], Z1 - 0.02), *arc(CX, Z1, NICHE[0], 180, 0, 20)[1:-1], (CX + NICHE[0], Z1 - 0.02)], -0.05, 0.012, 'y'), mapped=True, only=[(0, 1, 0)])
    for x, s in ((X0, 1), (X1, -1)):
        room.add('rubro', sheet([(Z0, 0), (Z1, 0), (Z1, UNDER), (Z0, UNDER)], [], lambda u, v, x=x: (x, v, u), (s, 0, 0)), mapped=True)
        room.add('rubro', sheet([(Z0, OVER), (Z1, OVER), (Z1, CEIL), (Z0, CEIL)], [], lambda u, v, x=x: (x, v, u), (s, 0, 0)), mapped=True)
    half = (X1 - X0) / 2
    hw, sp = DOOR['w'] / 2, DOOR['spring']
    F = lambda u, v: (CX + u, v, Z0)
    room.add('librarywall', sheet([(-half, 0), (-hw, 0), *arc(0, sp, hw, 180, 0, 24), (hw, 0), (half, 0), (half, CEIL), (-half, CEIL)], [], F, (0, 0, 1)), mapped=True)
    room.add('walnutdark', strip([(CX + u, v, Z0 - 0.015) for u, v in [(-hw, 0), *arc(0, sp, hw, 180, 0, 24), (hw, 0)]], [(CX + u, v, Z0) for u, v in [(-hw, 0), *arc(0, sp, hw, 180, 0, 24), (hw, 0)]], (CX, 1.4, Z0)))
    nw, ns = NICHE
    w, y0, ws = LIGHT
    B = lambda u, v: (CX + u, v, Z1)
    window = [(-w, y0), (w, y0), *arc(0, ws, w, 0, 180, 16)]
    room.add('librarywall', sheet([(-half, 0), (-nw, 0), *arc(0, ns, nw, 180, 0, 32), (nw, 0), (half, 0), (half, CEIL), (-half, CEIL)], [window], B, (0, 0, -1)), mapped=True)
    niche()
    # The window: a splayed reveal, bars of bronze in lozenges, the sky behind.
    wide = [(u * 1.10, y0 - 0.16 + (v - y0) * 1.12) for u, v in window]
    loop = window + window[:1], wide + wide[:1]
    room.add('limewash', strip([(CX + u, v, Z1) for u, v in loop[0]], [(CX + u, v, Z1 + 0.42) for u, v in loop[1]], (CX, 5.1, Z1 + 0.2)), dice=0.35)
    room.add('sky', sheet(wide, [], lambda u, v: (CX + u, v, Z1 + 0.41), (0, 0, -1)), ghost=True)
    top = lambda u: ws + math.sqrt(max(0.0, w * w - u * u))
    for k in range(-7, 8):                                          # two ways of slanting bars
        for d in (-1, 1):
            pts = [(u, y0 + (u * d + 0.27 * k + 0.95)) for u in np.linspace(-w, w, 241)]
            pts = [p for p in pts if y0 - 0.012 <= p[1] <= top(p[0]) + 0.012]
            if len(pts) > 1:
                room.add('bronze', tube([(CX + pts[0][0], pts[0][1], Z1 + 0.09), (CX + pts[-1][0], pts[-1][1], Z1 + 0.09)], 0.011, 5))
    for k in range(1, 4):
        u = -w + 2 * w * k / 4
        room.add('bronze', block(CX + u - 0.016, CX + u + 0.016, y0, top(u), Z1 + 0.07, Z1 + 0.115, bevel=0.004))
    room.add('bronze', block(CX - w, CX + w, ws - 0.018, ws + 0.018, Z1 + 0.07, Z1 + 0.115, bevel=0.004))
    frame(window, lambda o, z: (o, Z1 + z), (0, 0.3))
    door_case()
    ceiling()


def frame(line, to, _):
    """A moulded frame round the window, in marble with a gilt bead."""
    n = len(line)
    P = np.array(line)
    outw = []
    for i in range(n):
        a, b = P[i] - P[i - 1], P[(i + 1) % n] - P[i]
        na, nb = (np.array([d[1], -d[0]]) / (np.linalg.norm(d) or 1) for d in (a, b))
        outw.append((na + nb) / max(0.4, 1 + na @ nb))
    for mat, sec in (('marble', [(0, 0), (0, -0.05), (0.03, -0.07), (0.07, -0.06), (0.10, -0.075), (0.15, -0.10), (0.17, -0.09), (0.17, 0)]), ('gilt', [(0.062, -0.055), (0.066, -0.082), (0.082, -0.090), (0.096, -0.082), (0.10, -0.055)])):
        room.add(mat, loft([[(CX + P[i][0] + outw[i][0] * o, P[i][1] + outw[i][1] * o, Z1 + z) for o, z in sec] for i in range(n)], loop=True))


def niche():
    """A half round with a shell over it: thirteen flutes that open from a palm at the back of its spring, gilt on their ridges."""
    nw, ns = NICHE
    wall = arc(CX, Z1, nw, 180, 0, 28)
    room.add('libraryniche', strip([(x, 0, z) for x, z in wall], [(x, ns - 0.10, z) for x, z in wall], (CX, 1.2, Z1)), mapped=True)
    room.add('marble', strip([(x, ns - 0.10, z) for x, z in wall], [(x, ns + 0.02, z) for x, z in wall], (CX, 1.2, Z1)), dice=0.3)
    n, fine = 13, 4
    hub = np.array([0.0, ns, nw * 0.86])
    rows = []
    for t in np.linspace(0, 1, 8):
        row = []
        for j in range(n * fine + 1):
            a = math.pi * j / (n * fine)
            edge = np.array([-nw * math.cos(a), ns + nw * math.sin(a), 0.0])
            way_ = np.array([-math.cos(a), math.sin(a)])
            k = math.sin(math.pi * t / 2)
            p = np.array([way_[0] * nw * k, ns + way_[1] * nw * k, nw * math.cos(math.pi * t / 2) * 0.99])
            dip = 0.075 * t * abs(math.sin(math.pi * j / fine))
            mid = np.array([0, ns + 0.2, 0])
            out = (p - mid) / np.linalg.norm(p - mid)
            row.append(tuple(np.array([CX, 0, Z1]) + p + out * dip * np.array([1, 1, 1]) - np.array([0, 0, 0.012 * t])))
        rows.append(row)
    V = np.array([p for row in rows for p in row], dtype=float)
    room.add('statuary', woven(V, len(rows), len(rows[0]), False, lambda m: np.array([CX, ns + 0.3, Z1 - 0.8]) - m))
    for j in range(1, n):
        room.add('gilt', tube([tuple(np.array(rows[i][j * fine]) - [0, 0, 0.004]) for i in range(1, 8)], [0.004 + 0.011 * i / 7 for i in range(1, 8)], 3))
    del hub, edge
    room.add('gilt', geo(ball(0.13, (0, 0, 0), 2, (1.0, 0.7, 0.35))).xf(shift(CX, ns + 0.05, Z1 + nw * 0.95)))
    path = [(-nw, 0.0), (-nw, 1.3), (-nw, ns)] + [(nw * -math.cos(a), ns + nw * math.sin(a)) for a in np.linspace(0, math.pi, 29)][1:-1] + [(nw, ns), (nw, 1.3), (nw, 0.0)]
    outs = [(-1, 0)] * 3 + [(-math.cos(a), math.sin(a)) for a in np.linspace(0, math.pi, 29)][1:-1] + [(1, 0)] * 3
    for mat, sec in (('librarygiallo', [(0, 0), (0, -0.05), (0.025, -0.075), (0.05, -0.05), (0.07, -0.055), (0.15, -0.09), (0.19, -0.105), (0.215, -0.10), (0.215, 0)]), ('gilt', [(0.070, -0.045), (0.074, -0.080), (0.086, -0.092), (0.100, -0.090), (0.108, -0.062)])):
        room.add(mat, loft([[(CX + x + ox * o, y + oy * o, Z1 + z) for o, z in sec] for (x, y), (ox, oy) in zip(path, outs)]))
    room.add('marble', prism([(CX - 0.09, ns + nw - 0.05), (CX + 0.09, ns + nw - 0.05), (CX + 0.14, ns + nw + 0.32), (CX - 0.14, ns + nw + 0.32)], Z1 - 0.18, Z1, 'z', 0.012))


def door_case():
    hw, sp = DOOR['w'] / 2, DOOR['spring']
    path = [(-hw, 0.0), (-hw, 0.9), (-hw, sp)] + [(hw * -math.cos(a), sp + hw * math.sin(a)) for a in np.linspace(0, math.pi, 23)][1:-1] + [(hw, sp), (hw, 0.9), (hw, 0.0)]
    outs = [(-1, 0)] * 3 + [(-math.cos(a), math.sin(a)) for a in np.linspace(0, math.pi, 23)][1:-1] + [(1, 0)] * 3
    for mat, sec in (('walnutdark', [(0, 0), (0, 0.024), (0.030, 0.026)]), ('marble', [(0.030, 0.010), (0.030, 0.028), (0.055, 0.040), (0.11, 0.044), (0.13, 0.060), (0.16, 0.060), (0.16, 0)]), ('gilt', [(0.112, 0.040), (0.116, 0.056), (0.128, 0.060), (0.128, 0.040)])):
        room.add(mat, loft([[(CX + x + ox * o, y + oy * o, Z0 + z) for o, z in sec] for (x, y), (ox, oy) in zip(path, outs)]))
    # Over it, between the galleries, a long tablet for an inscription, and panels of coloured stone.
    slab(CX - 2.6, CX + 2.6, 3.36, 3.98, Z0, 1, 'marble', 0.05)
    room.spot('motto', (CX, 3.67, Z0 + 0.052))
    for a, b in ((-4.4, -2.15), (-1.95, 1.95), (2.15, 4.4)):
        slab(CX + a, CX + b, 4.25, 6.0, Z0, 1, 'porphyry' if abs(a + b) < 0.1 else 'verde', 0.03)
        room.spot('panel-%d' % round(a + b), (CX + (a + b) / 2, 5.125, Z0 + 0.024))


def slab(a, b, y0, y1, z, s, mat, proud, rim='gilt'):
    """A panel let into a wall across z, looking toward s, in a moulded rim."""
    room.add(mat, block(a + 0.05, b - 0.05, y0 + 0.05, y1 - 0.05, *sorted((z, z + s * proud * 0.6)), bevel=0), only=[(0, 0, s)], dice=0.5)
    sec = [(0, 0), (0, proud), (0.018, proud + 0.012), (0.040, proud), (0.055, proud * 0.6), (0.06, 0)]
    corners = [(a, y0, 1, 1), (b, y0, -1, 1), (b, y1, -1, -1), (a, y1, 1, -1)]
    room.add(rim, solid(loft([[(x + dx * o, y + dy * o, z + s * q) for o, q in sec] for x, y, dx, dy in corners], loop=True)), dice=0.9)


def ceiling():
    """Coffers eight by six: walnut beams, a gilt step, a painted ground, a rose in each."""
    nx, nz, deep = 8, 6, 0.28
    dx, dz = (X1 - X0) / nx, (Z1 - Z0) / nz
    rose = woven(np.array([(r * math.cos(t), y, r * math.sin(t)) for r, y in ((0.074, 0.0), (0.056, -0.036), (0.001, -0.052)) for t in (TAU * k / 8 for k in range(8))]), 3, 8, True, lambda m: (m[0], -0.02, m[2]))      # the boss in the middle; its petals are painted (library.js)
    room.add('soot', sheet([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], [], lambda u, v: (u, CEIL + deep + 0.02, v), (0, -1, 0)), only=[(0, 1, 0)])
    for i in range(nx):
        for k in range(nz):
            x0, z0 = X0 + i * dx, Z0 + k * dz
            loop = lambda o, y: [(x0 + o, y, z0 + o), (x0 + dx - o, y, z0 + o), (x0 + dx - o, y, z0 + dz - o), (x0 + o, y, z0 + dz - o), (x0 + o, y, z0 + o)]
            mid = (x0 + dx / 2, CEIL - 0.5, z0 + dz / 2)
            down = lambda m: (0, -1, 0)
            for mat, a, b, to in (('walnut', loop(0, CEIL), loop(0.115, CEIL), down), ('walnut', loop(0.115, CEIL), loop(0.120, CEIL + 0.10), mid), ('gilt', loop(0.120, CEIL + 0.10), loop(0.165, CEIL + 0.10), down),
                                  ('walnut', loop(0.165, CEIL + 0.10), loop(0.170, CEIL + 0.19), mid), ('gilt', loop(0.170, CEIL + 0.19), loop(0.205, CEIL + 0.21), down), ('rubro', loop(0.205, CEIL + 0.21), loop(0.205, CEIL + deep), mid)):
                room.add(mat, strip(a, b, to), grain='x')
            room.add('librarylid', sheet([(x0 + 0.2, z0 + 0.2), (x0 + dx - 0.2, z0 + 0.2), (x0 + dx - 0.2, z0 + dz - 0.2), (x0 + 0.2, z0 + dz - 0.2)], [], lambda u, v: (u, CEIL + deep, v), (0, -1, 0)), mapped=True)
            room.add('gilt', rose, at(x0 + dx / 2, CEIL + deep, z0 + dz / 2, 11))
    # A cornice where it meets the walls.
    CROWN = [(0, 6.14), (0.03, 6.14), (0.04, 6.19), (0.09, 6.24), (0.10, 6.29), (0.16, 6.35), (0.16, CEIL), (0, CEIL)]
    room.add('marble', mitred(CROWN, [(X0, Z0), (X0, Z1), (CX - 1.25, Z1)], 1.9, 1.0))
    room.add('marble', mitred(CROWN, [(X1, Z0), (X1, Z1), (CX + 1.25, Z1)], 1.9, -1.0))
    room.add('marble', mitred(CROWN, [(X0, Z0), (X1, Z0)], 1.2, -1.0))


# -- the gallery and what carries it

ENTAB = [(0, 3.10), (0.0, 3.12), (0.015, 3.125), (0.015, 3.20), (0.030, 3.205), (0.030, 3.28), (0.055, 3.30), (0.055, 3.33), (0.020, 3.34), (0.020, 3.545), (0.045, 3.555), (0.060, 3.59), (0.115, 3.62), (0.120, 3.655), (0.150, 3.665), (0.150, 3.70), (0, 3.70)]


def shaft(profile, n):
    """A turned surface from its foot up, open at both ends: nobody sees them."""
    V = np.array([(r * math.cos(t), y, r * math.sin(t)) for r, y in profile for t in (TAU * k / n for k in range(n))])
    return woven(V, len(profile), n, True, lambda m: (m[0], 0.0, m[2]))


def woven(V, rows, n, round_, toward):
    """Rows of as many corners each as one skin, which shades smoothly over all of it; looking the way toward() says of a face's middle."""
    F = []
    for i in range(rows - 1):
        for k in range(n if round_ else n - 1):
            j = (k + 1) % n
            f = [i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k]
            P = V[f]
            F.append(f if np.cross(P[2] - P[0], P[3] - P[1]) @ np.array(toward(P.mean(axis=0))) > 0 else f[::-1])
    return tkit.Geo(V, np.array(F, dtype=np.int64).ravel(), np.full(len(F), 4, dtype=np.int64))


def frond(w, h, out):
    """One leaf of a capital: a keel and two sides, its tip turned over toward +z."""
    rows = [[(-w * k, y * h, z * out - 0.012), (0, y * h, z * out + 0.008), (w * k, y * h, z * out - 0.012)] for y, z, k in ((0, 0, 0.70), (0.42, 0.10, 0.98), (0.82, 0.45, 0.86), (1.0, 1.0, 0.56), (0.90, 1.30, 0.22))]
    return woven(np.array([p for row in rows for p in row], dtype=float), len(rows), 3, False, lambda m: (0, 0.35, 1))


def pillar(x, z, more=()):
    """A shaft of yellow marble on an Attic base, its capital gilt, in two rows of leaves. more: heights between which something on it takes the light, for the shaft to have corners at."""
    h, r = UNDER - 0.02, 0.155
    M = at(x, 0, z, 9)
    prof = [(r * 1.02, 0.232), (r, 0.40), (r * 0.99, 1.10), (r * 0.95, 1.95), (r * 0.88, 2.66), (r * 0.96, 2.69), (r * 0.86, 2.71)]
    prof = sorted(prof + [(float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof])), y) for y in more], key=lambda p: p[1])
    room.add('librarygiallo', shaft(prof, 18), M)
    room.add('marble', [block(-0.225, 0.225, 0, 0.075, -0.225, 0.225, bevel=0), shaft([(0.205, 0.075), (0.224, 0.098), (0.200, 0.126), (0.172, 0.148), (0.192, 0.180), (0.168, 0.216), (0.150, 0.231)], 16)], at(x, 0, z))
    q = r * 0.88
    room.add('gilt', shaft([(q * 0.96, 2.71), (q * 1.02, 2.88), (q * 1.45, 3.02)], 10), M)
    for row, (y, high, n, out) in enumerate(((2.715, 0.165, 8, 0.055), (2.760, 0.235, 8, 0.080))):
        one = frond(0.060, high, out)
        for k in range(n):
            room.add('gilt', one, M @ rot('y', 360 * (k + 0.5 * row) / n) @ shift(0, y, q * (1.0 + 0.10 * row)))
    for k in range(4):
        curl = [(0.150 * math.cos(0) - 0.030 * (1 - t) * math.cos(5.2 * t), 3.005 - 0.034 * (1 - 0.75 * t) * math.sin(5.2 * t) * 1.0 - 0.018, 0) for t in np.linspace(0, 1, 6)]
        room.add('gilt', tube([(0.115, 2.86, 0), (0.150, 2.965, 0), *curl], [0.012, 0.017] + [0.016 - 0.0012 * j for j in range(6)], 3), at(x, 0, z, 45 + 90 * k) @ shift(0.045, 0, 0))
    room.add('marble', block(-0.205, 0.205, 3.02, UNDER, -0.205, 0.205, bevel=0), at(x, 0, z))


def gallery():
    for s in (-1, 1):
        room.add('marble', mitred(ENTAB, gallery_line(s), 1.6, way(s)))
        room.add('libraryband', mitred([(0.018, 3.362), (0.030, 3.362), (0.030, 3.522), (0.018, 3.522)], gallery_line(s), 1.1, way(s)))
        for y in (3.352, 3.532):
            room.add('gilt', mitred([(0.018, y - 0.007), (0.034, y - 0.007), (0.038, y), (0.034, y + 0.007), (0.018, y + 0.007)], gallery_line(s), 1.6, way(s)))
        # Its underside: boards, a beam over each column, a gilt line round each field.
        x0, x1 = sorted((CX + s * 6.0, CX + s * 4.68))
        room.add('walnut', sheet([(x0, Z0), (x1, Z0), (x1, Z1), (x0, Z1)], [], lambda u, v: (u, UNDER, v), (0, -1, 0)), mapped=True)
        a, b = sorted((CX + s * 4.68, CX + s * 1.58))
        room.add('walnut', sheet([(a, 89.28), (b, 89.28), (b, Z1), (a, Z1)], [], lambda u, v: (u, UNDER, v), (0, -1, 0)), mapped=True)
        for z in (84.0, 86.75, 89.45):
            room.add('walnutdark', block(x0, x1, UNDER - 0.10, UNDER, z - 0.09, z + 0.09, bevel=0.012), grain='x', dice=0.4)
        for z0, z1 in ((81.2, 83.88), (84.12, 86.63), (86.87, 89.33)):
            box_line((x0 + 0.10, x1 - 0.10, z0 + 0.10, z1 - 0.10), UNDER - 0.004)
        box_line((a + 0.12, b - 0.12, 89.36, Z1 - 0.12), UNDER - 0.004)
        rail(s)
        for x, z, yaw in ((4.74, 81.6, 0), (4.74, 84.0, 0), (4.74, 86.75, 0), (4.74, 89.34, 0), (1.66, 89.34, 0)):
            cresset(CX + s * x, z, yaw)
        for x, z in ((4.85, 84.0), (4.85, 86.75), (4.85, 89.45), (1.75, 89.45)):
            pillar(CX + s * x, z, (0.80, 0.94, 1.40) if z == 86.75 else (0.84, 1.02, 2.33) if (s, x) == (-1, 1.75) else ())
        # Where the beam meets the front wall it lies on a bracket.
        room.add('marble', prism([(Z0, 2.70), (Z0 + 0.10, 2.72), (Z0 + 0.16, 2.84), (Z0 + 0.30, 2.94), (Z0 + 0.42, 3.03), (Z0 + 0.42, UNDER), (Z0, UNDER)], CX + s * 4.85 - 0.13, CX + s * 4.85 + 0.13, 'x', 0.010))
        room.shade(sheet([(x0, Z0), (x1, Z0), (x1, Z1), (x0, Z1)], [], lambda u, v: (u, OVER - 0.02, v), (0, 1, 0)))
        room.shade(sheet([(a, 89.28), (b, 89.28), (b, Z1), (a, Z1)], [], lambda u, v: (u, OVER - 0.02, v), (0, 1, 0)))


ABOVE = []


def cresset(x, z, yaw):
    """A small bronze lamp on the gallery's rail, that lights the shelves behind it."""
    M = at(x, OVER + 0.825, z, yaw)
    room.add('bronze', shaft([(0.012, 0.0), (0.014, 0.05), (0.052, 0.085), (0.050, 0.098), (0.0, 0.085)], 9), M)
    tip = (M @ np.array([0, 0.090, 0, 1.0]))[:3]
    LIT.extend(tip)
    ABOVE.append(tuple(tip + [0, 0.10, 0]))


def box_line(box_, y, r=0.012):
    x0, x1, z0, z1 = box_
    room.add('gilt', [tube([(x0, y, z0), (x1, y, z0)], r, 4), tube([(x0, y, z1), (x1, y, z1)], r, 4), tube([(x0, y, z0), (x0, y, z1)], r, 4), tube([(x1, y, z0), (x1, y, z1)], r, 4)])


def rail(s):
    """Bronze between the gallery and the air: posts, two rails, and lozenges with a ring where they cross."""
    path = [np.array(p) for p in gallery_line(s, -0.06)]
    hoop = geo(turn(ring(0.052, 0.0090, 8, 3), 'x', 90))
    post = shaft([(0.030, 0.0), (0.016, 0.08), (0.023, 0.40), (0.013, 0.50), (0.022, 0.78)], 5)
    knob = geo(ball(0.034, (0, 0.868, 0), 1))
    for a, b in zip(path, path[1:]):
        long = float(np.linalg.norm(b - a))
        n = max(1, round(long / 0.92))
        yaw = math.degrees(math.atan2(-(b - a)[1], (b - a)[0]))
        for k in range(n):
            p = a + (b - a) * k / n
            M = at(p[0], OVER, p[1], yaw)
            room.add('bronze', post, M)
            if k % 3 == 0:
                room.add('gilt', knob, M)
            w = long / n
            N = M @ shift(w / 2, 0.42, 0)
            h, v = w / 2 - 0.02, 0.29
            room.add('bronze', [tube([(-h, d * -v, 0), (h, d * v, 0)], 0.0080, 3) for d in (-1, 1)], N)
            if k % 2 == 0:
                room.add('gilt', hoop, N)
    for y, r in ((0.09, 0.012), (0.80, 0.027)):
        room.add('bronze' if y < 0.5 else 'gilt', mitred([(r * math.cos(t), OVER + y + r * math.sin(t)) for t in (TAU * j / 6 for j in range(6))], [tuple(p) for p in path], 1.6, way(s)))


def stacks():
    """The gallery's shelves: boards and uprights here, what stands on them drawn by the site on the panel behind (library.js, 'librarystack')."""
    y0, up, n = STACK
    top = y0 + up * n
    for s in (-1, 1):
        x = CX + s * 6.0
        inn = -s
        room.add('librarystack', sheet([(Z0, y0), (Z1, y0), (Z1, top), (Z0, top)], [], lambda u, v: (x + inn * 0.10, v, u), (inn, 0, 0)), mapped=True)
        a, b = sorted((CX + s * 5.9, CX + s * 1.62))
        room.add('librarystack', sheet([(a, y0), (b, y0), (b, top), (a, top)], [], lambda u, v: (u, v, Z1 - 0.10), (0, 0, -1)), mapped=True)
        for i in range(n + 1):
            y = y0 + up * i
            t = 0.035 if i == n else 0.022
            room.add('walnut', block(*sorted((x + inn * 0.09, x + inn * 0.36)), y - 0.012, y + t - 0.012, Z0, Z1 - 0.34, bevel=0), grain='z', dice=1.7, only=[(inn, 0, 0), (0, -1, 0)])
            room.add('walnut', block(a, b, y - 0.012, y + t - 0.012, Z1 - 0.36, Z1 - 0.09, bevel=0), grain='x', dice=1.7, only=[(0, 0, -1), (0, -1, 0)])
        for z in [Z0 + 0.03 + (Z1 - 0.36 - Z0) * k / 9 for k in range(10)]:
            wide = 0.050 if round((z - Z0) / 0.9) % 3 == 0 else 0.022
            room.add('walnut', block(*sorted((x + inn * 0.09, x + inn * (0.375 if wide > 0.03 else 0.355))), y0, top, z - wide, z + wide, bevel=0), dice=2.2, only=[(inn, 0, 0), (0, 0, 1), (0, 0, -1)])
        for k in range(5):
            u = a + 0.03 + (b - a - 0.06) * k / 4
            wide = 0.050 if k in (0, 4) else 0.022
            room.add('walnut', block(u - wide, u + wide, y0, top, Z1 - (0.375 if wide > 0.03 else 0.355), Z1 - 0.09, bevel=0), dice=2.2, only=[(0, 0, -1), (1, 0, 0), (-1, 0, 0)])
        line = [(x + inn * 0.36, Z0), (x + inn * 0.36, Z1 - 0.36), (CX + s * 1.62, Z1 - 0.36), (CX + s * 1.62, Z1)]
        room.add('walnut', mitred([(-0.02, top), (0.012, top), (0.015, top + 0.05), (0.05, top + 0.075), (0.08, top + 0.13), (0.08, top + 0.155), (-0.02, top + 0.155)], line, 0.95, way(s)))
        room.add('gilt', mitred([(0.010, top + 0.046), (0.030, top + 0.050), (0.030, top + 0.064), (0.010, top + 0.066)], line, 1.6, way(s)))


# -- the cupboards, where the site's own writing is

def rimmed(w, h, section, filled=False):
    """A frame about the middle of a wall's piece, [(in from its edge, out of the wall)] all round; filled: closed within its last line."""
    rows = [[(sx * (w - o), sy * (h - o), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for o, z in section]
    parts_ = []
    for (oa, za), (ob, zb), a, b in zip(section, section[1:], rows, rows[1:]):
        def looks(m, up=zb - za, in_=ob - oa):                         # a face that rises looks away from the middle, one that falls toward it
            side = w - abs(m[0]) < h - abs(m[1])
            return (math.copysign(up, m[0] * up) * side, math.copysign(up, m[1] * up) * (not side), in_ + 1e-6)
        parts_.append(strip(a, b, looks))
    if filled:
        r = rows[-1]
        parts_.append(strip([r[0], r[1]], [r[3], r[2]], lambda m: (0, 0, 1)))
    return tkit.merge(parts_)


def cupboard(M, k):
    W, D, H = 1.18, 0.50, 2.94
    q = rng(('cupboard', k))
    room.add('walnut', sheet([(-W + 0.04, 0.9), (W - 0.04, 0.9), (W - 0.04, H), (-W + 0.04, H)], [], lambda u, v: (u, v, 0.05), (0, 0, 1)), M, mapped=True)
    room.add('walnut', [block(*sorted((s * (W - 0.045), s * W)), 0.05, H, 0.0, D - 0.045, bevel=0) for s in (-1, 1)], M, dice=1.1)
    room.add('walnut', block(-W - 0.035, W + 0.035, 0, 0.115, 0, D + 0.035, bevel=0.014), M, grain='x')
    room.add('walnut', block(-W + 0.03, W - 0.03, 0.115, 0.88, 0, D - 0.05, bevel=0), M, grain='x', dice=0.9)
    for j in range(4):                                              # four doors below: a frame, a field of stone, a ring to pull
        a, b = -W + 0.055 + (2 * W - 0.11) * j / 4 + 0.006, -W + 0.055 + (2 * W - 0.11) * (j + 1) / 4 - 0.006
        F = M @ shift((a + b) / 2, 0.5025, D - 0.052)
        w, h = (b - a) / 2, 0.3625
        room.add('walnut', rimmed(w, h, [(0, 0), (0, 0.034), (0.072, 0.034), (0.088, 0.004)]), F)
        room.add('verde' if (j + k) % 2 else 'porphyry', rimmed(w - 0.086, h - 0.086, [(0, 0.004), (0.014, 0.022), (0.030, 0.022)], True), F)
        x = (w - 0.036) * (-1 if j % 2 else 1)
        room.add('bronze', geo(turn(ring(0.024, 0.0062, 6, 3), 'x', 84)).xf(shift(x, 0.010, 0.044)), F)
    room.add('walnut', block(-W - 0.02, W + 0.02, 0.88, 0.918, 0, D + 0.022, bevel=0.010), M, grain='x', dice=1.3)
    boards = [r_ - 0.18 for r_ in ROWS[:2]] + [2.0, 2.305, 2.61]
    for y in boards:
        room.add('walnut', block(-W + 0.045, W - 0.045, y - 0.011, y + 0.011, 0.05, D - 0.045, bevel=0), M, grain='x', dice=0.62)
    for j in range(COLUMNS + 1):
        u = (j - COLUMNS / 2) * STEP
        room.add('walnut', block(u - 0.010, u + 0.010, 0.918, H, 0.05, D - 0.048, bevel=0), M, dice=1.1)
    room.add('gilt', [block(-W + 0.05, W - 0.05, y - 0.005, y + 0.005, D - 0.046, D - 0.038, bevel=0) for y in boards[2:]], M, only=[tuple(M[:3, 2]), (0, 1, 0)])
    for s in (-1, 1):                                               # reeded pilasters, their caps gilt
        x = s * (W - 0.062)
        line = [(-0.062, -0.034), (-0.062, 0)] + [(0.031 * j + 0.013 * u, 0.011 * v) for j in (-1, 0, 1) for u, v in ((-1, 0), (-0.55, 0.9), (0.55, 0.9), (1, 0))] + [(0.062, 0), (0.062, -0.034)]
        rows = [[(x + u, y, D - 0.018 + v) for u, v in line] for y in (0.968, 2.728)]
        for a_, b_ in zip(rows, rows[1:]):
            room.add('walnut', strip(a_, b_, lambda m: (0.3 * (m[0] - x), 0, 1)), M)
        room.add('gilt', [block(x - 0.068, x + 0.068, 0.920, 0.965, D - 0.05, D - 0.002, bevel=0), block(x - 0.074, x + 0.074, 2.80, 2.835, D - 0.05, D + 0.004, bevel=0)] + [tube([(x + 0.030 * j, 2.735, D - 0.012), (x + 0.036 * j, 2.780, D + 0.002), (x + 0.042 * j, 2.800, D + 0.014)], [0.014, 0.016, 0.006], 3) for j in (-1, 0, 1)], M)
    for prof, mat in (([(0, 0), (0.012, 0), (0.016, 0.035), (0.050, 0.060), (0.075, 0.105), (0.075, 0.130), (0, 0.130)], 'walnut'), ([(0, 0.030), (0.028, 0.030), (0.028, 0.044), (0, 0.044)], 'gilt')):
        rings = [[(-W - o, H - 0.05 + y, 0) for o, y in prof], [(-W - o, H - 0.05 + y, D - 0.02 + o) for o, y in prof], *[[(u, H - 0.05 + y, D - 0.02 + o) for o, y in prof] for u in (0.0,)], [(W + o, H - 0.05 + y, D - 0.02 + o) for o, y in prof], [(W + o, H - 0.05 + y, 0) for o, y in prof]]
        room.add(mat, loft(rings), M, grain='x')
    for cy in ROWS:                                                 # the site's own: one small triangle where a post's scroll lies, whose plate and rest it makes too
        for c in range(COLUMNS):
            u = (c - (COLUMNS - 1) / 2) * STEP
            room.add('parch', dot(0.05), M @ shift(u, cy - 0.02, D - 0.06), to='slots', tone=q.random())
            room.shade(tkit.geo(tkit.turn(lathe([(0, 0), (0.05, 0), (0.05, 0.28), (0, 0.28)], 7), 'x', -90)).xf(M @ shift(u, cy - 0.05, D - 0.075)))
    for y0 in (2.011, 2.316, 2.621):
        for c in range(COLUMNS):
            u = (c - (COLUMNS - 1) / 2) * STEP
            (heap if DAY else books)(M @ shift(u, y0, 0), q, STEP - 0.024, 0.275, D - 0.05)
    oil(M @ shift(0, 2.66, 1.04) @ rot('y', -90), 0, 1.0, 1.25, True)
    room.add('bronze', [tube([(0, 2.72, 1.04), (0, UNDER, 1.04)], 0.0055, 5), geo(turn(ring(0.030, 0.005, 8, 3), 'x', 90)).xf(shift(0, 2.755, 1.04))], M)
    room.spot('name-%d' % k, (M @ np.array([0, 3.44, DEEP + BEAM + 0.036, 1.0]))[:3])


def dot(r):
    """A triangle that stands for a roll's end or a book's back: the way it looks is the thing's, its middle is, and its size."""
    return tkit.Geo(np.array([(r * math.cos(a), r * math.sin(a), 0) for a in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 + 2 * TAU / 3)]), np.array([0, 1, 2], dtype=np.int64), np.array([3], dtype=np.int64))


def heap(M, q, wide, high, deep):
    """Rolls piled on a shelf from its foot, along x, their ends toward +z."""
    r = 0.029 + 0.006 * q.random()
    n = int(wide / (2.06 * r))
    many = q.choice((7, 8, 9, 10, 11, 12)) if q.random() > 0.08 else 2
    spots = [(-wide / 2 + r * 1.05 + 2.06 * r * a, r) for a in range(n)] + [(-wide / 2 + r * 2.08 + 2.06 * r * a, r * 2.78) for a in range(n - 1)] + [(-wide / 2 + r * 3.11 + 2.06 * r * a, r * 4.56) for a in range(n - 2)]
    if q.random() < 0.5:
        spots = [(-x, y) for x, y in spots]
    for x, y in spots[:many]:
        z = deep - 0.02 - 0.075 * q.random()
        room.add('parch', dot(r * 0.8), M @ shift(x, y, z), to='rolls', tone=q.random())
        room.shade(tkit.geo(tkit.turn(lathe([(0, 0), (r * 0.96, 0), (r * 0.96, 0.26), (0, 0.26)], 6), 'x', -90)).xf(M @ shift(x, y, z - 0.006)))


def books(M, q, wide, high, deep):
    """Bound books standing in a row, some gone, the last one leaning; their backs toward +z. A book's height goes by its tone: library.js has the same rule."""
    x = -wide / 2 + 0.004
    while x < wide / 2 - 0.05:
        t, tone = 0.026 + 0.026 * q.random(), q.random()
        h = 0.185 + 0.075 * abs((tone * 7.0) % 2.0 - 1.0)
        if x + t > wide / 2 - 0.004:
            break
        if q.random() < 0.94:
            z = deep - 0.025 - 0.03 * q.random()
            room.add('leather', dot(t), M @ shift(x + t / 2, h / 2, z), to='rolls', tone=tone)
            room.shade(tkit.geo(block(x, x + t * 0.96, 0, h, z - 0.19, z - 0.004, bevel=0)).xf(M))
        x += t + 0.0015


# -- the long table and its scroll

TABLE = (CX, 85.6, 1.90, 0.50, 0.80)                           # its middle, half its length and depth, its top


def lion_leg(M, s):
    """A beast's leg in bronze, its paw toward x = s."""
    room.add('bronze', tube([(0, 0.70, 0), (0.030 * s, 0.60, 0), (0.045 * s, 0.48, 0), (0.0, 0.32, 0), (-0.030 * s, 0.18, 0), (-0.012 * s, 0.075, 0), (0.030 * s, 0.045, 0)], [0.040, 0.056, 0.050, 0.030, 0.022, 0.026, 0.036], 9), M)
    room.add('bronze', [ball(0.021, ((0.066 + 0.004 * (j == 0)) * s, 0.024, 0.024 * j), 1, (1.3, 0.95, 0.85)) for j in (-1, 0, 1)] + [lathe([(0, 0), (0.060, 0), (0.060, 0.018), (0, 0.018)], 13)], M)
    room.add('gilt', [lathe([(0.044, 0.655), (0.058, 0.665), (0.058, 0.680), (0.044, 0.690)], 12), *[tube([(0.036 * s + 0.034 * math.cos(a) , 0.55, 0.050 * math.sin(a)), (0.052 * s + 0.050 * math.cos(a), 0.61, 0.064 * math.sin(a)), (0.030 * s + 0.054 * math.cos(a), 0.655, 0.060 * math.sin(a))], [0.004, 0.013, 0.005], 3) for a in (TAU * j / 5 for j in range(5))]], M)


def table():
    x, z, a, b, y = TABLE
    room.add('walnut', block(x - a, x + a, y - 0.055, y - 0.004, z - b, z + b, bevel=0.012), grain='x', dice=0.7)
    for z0, z1, fine in ((z - b + 0.11, z - 0.292, 0.22), (z - 0.292, z + 0.132, 2.0), (z + 0.132, z + b - 0.11, 0.22)):      # cloth: before the scroll, under it, behind it, so its shade stays its own
        room.add('felt', block(x - a + 0.11, x + a - 0.11, y - 0.010, y + 0.001, z0, z1, bevel=0), dice=fine, only=[(0, 1, 0)])
    for o in (0.075, 0.092):
        room.add('gilt', [block(x - a + o, x + a - o, y - 0.006, y + 0.002, zz - 0.004, zz + 0.004, bevel=0) for zz in (z - b + o, z + b - o)] + [block(xx - 0.004, xx + 0.004, y - 0.006, y + 0.002, z - b + o, z + b - o, bevel=0) for xx in (x - a + o, x + a - o)], dice=0.9, only=[(0, 1, 0)])
    room.add('walnut', solid(tkit.ring_moulding([(0, y - 0.15), (0.0, y - 0.055), (0.012, y - 0.06), (0.004, y - 0.09), (0.004, y - 0.135), (0.010, y - 0.15)], x - a + 0.09, x + a - 0.09, z - b + 0.07, z + b - 0.07)), dice=0.9)
    for sx in (-1, 1):
        for sz in (-1, 1):
            lion_leg(at(x + sx * (a - 0.30), 0, z + sz * (b - 0.13)), sx)
        room.add('bronze', tube([(x + sx * (a - 0.30), 0.30, z - b + 0.13), (x + sx * (a - 0.34), 0.22, z), (x + sx * (a - 0.30), 0.30, z + b - 0.13)], [0.014, 0.018, 0.014], 9))
    room.add('bronze', [tube([(x - a + 0.34, 0.22, z), (x, 0.17, z), (x + a - 0.34, 0.22, z)], [0.014, 0.019, 0.014], 9), geo(ball(0.040, (x, 0.17, z), 2, (1, 1, 1)))])
    # One long scroll, from a roll on the floor over the table to another.
    w, zc = 0.205, z - 0.08
    line = [(-a - 0.105, 0.115)] + [(-a - 0.035 - 0.05 * math.sin(math.pi * t), 0.14 + (y - 0.16) * t) for t in np.linspace(0.05, 0.95, 8)] + [(-a - 0.012, y + 0.008), (-a + 0.03, y + 0.018)]
    flat = [(u, y + 0.010 + 0.005 * math.sin(3.7 * u + 0.6) ** 2) for u in np.linspace(-a + 0.12, a - 0.12, 27)]
    line = line + flat + [(-u, v) for u, v in line[::-1]]
    rows = [[(x + u, v, zc + d) for u, v in line] for d in (-w, 0, w)]
    for p, q in zip(rows, rows[1:]):
        room.add('parch', strip(p, q, lambda m: (m[0] - x if abs(m[0] - x) > a else 0, 1.0 if abs(m[0] - x) < a + 0.02 else 0.0, 0)), tone=0.55)
    for s in (-1, 1):                                               # what is still rolled, on the floor
        R = at(x + s * (a + 0.17), 0.082, zc) @ rot('x', 90)
        room.add('parch', lathe([(0.018, -w), (0.035, -w + 0.004), (0.055, -w), (0.080, -w), (0.080, w), (0.055, w), (0.035, w - 0.004), (0.018, w)], 16), R, tone=0.5)
        room.add('walnutdark', lathe([(0, -w - 0.075), (0.018, -w - 0.070), (0.024, -w - 0.050), (0.013, -w - 0.035), (0.013, w + 0.035), (0.024, w + 0.050), (0, w + 0.075)], 11), R)
    room.spot('scroll', (x, y + 0.020, zc))
    # The rod: bronze, on two runners, across the sheet; the site slides it.
    room.pivot('rod', (x, y, zc))
    for zz in (-0.29, 0.29):
        room.add('gilt', lathe([(0, 0.002), (0.034, 0.002), (0.036, 0.010), (0.018, 0.020), (0.012, 0.038), (0.019, 0.050), (0.012, 0.066), (0, 0.072)], 13), at(x, y, zc + zz), to='rod')
    room.add('bronze', tube([(x, y + 0.050, zc - 0.29), (x, y + 0.050, zc + 0.29)], 0.0075, 10), to='rod')
    room.add('bronze', prism([(-0.030, 0), (0.030, 0), (0, 0.055)], -0.003, 0.003, 'z', 0.001), at(x, y + 0.052, zc + 0.27) @ rot('x', 0), to='rod')
    # Two lamps to read by, on stems, and what a reader leaves.
    for s in (-1, 1):
        L = at(x + s * 1.22, y, z + 0.33, 20 * s)
        room.add('bronze', lathe([(0, 0), (0.078, 0), (0.082, 0.010), (0.050, 0.024), (0.018, 0.036), (0.012, 0.070), (0.020, 0.085), (0.011, 0.100), (0.010, 0.300), (0.022, 0.312), (0.062, 0.336), (0, 0.334)], 16), L)
        oil(L @ shift(0, 0.336, 0) @ rot('y', 90 + 40 * s), s, 0.85)
        if not DAY:                                                 # after hours a green shade behind each flame
            room.add('shade', loft([[(0.150 * k * math.cos(t), 0.52 - 0.115 * (k - 0.35), 0.150 * k * math.sin(t)) for t in np.linspace(0, TAU, 25)[:-1]] for k in (1.0, 0.99, 0.80, 0.36, 0.34)], caps=False), L, ghost=True, tone=0.5)
            room.add('bronze', [tube([(0, 0.33, -0.055), (0, 0.45, -0.075), (0, 0.585, 0)], 0.0045, 6), geo(ball(0.016, (0, 0.600, 0), 1))], L)
    tablets(at(x + 0.62, y + 0.002, z + 0.30, -14))
    q = rng('table')
    for k, (u, v, yaw) in enumerate(((-0.52, 0.34, 8), (-0.50, 0.275, 14), (0.05 if DAY else -0.25, 0.375, 86), (1.55, -0.28, 64))):
        roll(at(x + u, y + 0.033, z + v, yaw), 0.030, 0.27, q.random())
    C = at(x - 0.92, y, z + 0.32)
    room.add('bronze', lathe([(0, 0), (0.034, 0), (0.036, 0.008), (0.030, 0.030), (0.034, 0.056), (0.027, 0.062), (0.016, 0.056), (0, 0.042)], 22), C)
    room.add('straw', tube([(0.0, 0.045, 0), (0.05, 0.13, 0.02), (0.085, 0.20, 0.034)], [0.0028, 0.0032, 0.0024], 6), C)
    if not DAY:                                                     # a book left open, and two shut
        openbook(at(x + 0.12, y + 0.002, z + 0.30, 6))
        for j, (mat, yaw) in enumerate((('leather', 12), ('verde', -8))):
            shut(at(x - 1.55, y + 0.002 + 0.046 * j, z + 0.27, yaw), mat, 0.20, 0.27, 0.044)


def roll(M, r, long, tone):
    """A closed roll lying along x, wound tight, a cord round it."""
    room.add('parch', geo(turn(lathe([(0, -long / 2 + 0.010), (r * 0.6, -long / 2 + 0.004), (r, -long / 2), (r, long / 2), (r * 0.6, long / 2 - 0.004), (0, long / 2 - 0.010)], 14), 'z', 90)), M, tone=tone)
    room.add('cloth', geo(turn(ring(r * 1.03, 0.0030, 14, 3), 'z', 90)), M)


def tablets(M):
    """Three wax tablets, one open: a frame of box wood, black wax in it, a stylus."""
    for j, (dx, dz, yaw) in enumerate(((0, 0, 0), (0.02, 0.01, 7))):
        T = M @ shift(dx, 0.017 * j, dz) @ rot('y', yaw)
        room.add('deal', block(-0.115, 0.115, 0, 0.015, -0.075, 0.075, bevel=0.003), T, grain='x')
        if j:
            room.add('touch', block(-0.098, 0.098, 0.013, 0.0155, -0.058, 0.058, bevel=0), T, only=[(0, 1, 0)])
    room.add('bronze', tube([(-0.05, 0.037, 0.03), (0.09, 0.040, -0.02)], [0.0018, 0.0036], 7), M)


def shut(M, mat, w, h, t):
    room.add(mat, [block(0, w, 0, 0.004, -h / 2, h / 2, bevel=0.0015), block(0, w, t - 0.004, t, -h / 2, h / 2, bevel=0.0015), block(-0.004, 0.006, 0, t, -h / 2, h / 2, bevel=0.003)], M)
    room.add('parch', block(0.006, w - 0.006, 0.004, t - 0.004, -h / 2 + 0.005, h / 2 - 0.005, bevel=0), M, tone=0.8)


def openbook(M):
    room.add('leather', block(-0.205, 0.205, 0, 0.007, -0.145, 0.145, bevel=0.002), M)
    for s in (-1, 1):
        top = [[(s * u, 0.007 + v, zz) for u, v in ((0.0, 0.010), (0.03, 0.036), (0.09, 0.038), (0.15, 0.028), (0.192, 0.014))] + [(s * 0.196, 0.008, zz), (0, 0.008, zz)] for zz in np.linspace(-0.137, 0.137, 5)]
        room.add('parch', solid(loft(top)), M, tone=0.7)
    room.spot('book', (M @ np.array([0, 0.05, 0, 1.0]))[:3])


# -- the things that are worked

def drum():
    """An eight-sided case of rolls that turns on a stand: a subject on each side."""
    x, z = -13.1, 83.5
    M = at(x, 0, z)
    room.add('marble', [lathe([(0, 0), (0.36, 0), (0.37, 0.02), (0.355, 0.06), (0.30, 0.075), (0.27, 0.10), (0, 0.10)], 22)], M)
    for k in range(3):
        L = M @ rot('y', 120 * k + 30)
        room.add('bronze', tube(S.curve([(0.05, 0.62, 0), (0.15, 0.54, 0), (0.15, 0.34, 0), (0.10, 0.20, 0), (0.19, 0.120, 0)], 3), S.along([0.022, 0.029, 0.021, 0.017, 0.024], 13), 9), L)
        room.add('bronze', ball(0.030, (0.215, 0.122, 0), 1, (1.3, 0.8, 1.1)), L)
    room.add('bronze', lathe([(0, 0.10), (0.030, 0.10), (0.022, 0.16), (0.022, 0.52), (0.050, 0.58), (0.070, 0.64), (0.165, 0.690), (0, 0.695)], 16), M)
    room.pivot('drum', (x, 0, z))
    R, y0, y1 = 0.335, 0.745, 1.42
    eight = lambda r, y: [(r * math.cos(TAU * (k + 0.5) / 8), y, r * math.sin(TAU * (k + 0.5) / 8)) for k in range(8)]
    for mat, rows in (('walnut', [(0.0, 0.70), (0.31, 0.70), (0.375, 0.725), (0.378, y0), (R, y0 + 0.004)]), ('walnut', [(R, y0), (R, y1)]), ('walnut', [(R, y1 - 0.004), (0.378, y1), (0.392, y1 + 0.030), (0.36, y1 + 0.050), (0.20, y1 + 0.125), (0.09, y1 + 0.150), (0.0, y1 + 0.152)])):
        for (r0, a), (r1, b) in zip(rows, rows[1:]):
            P, Q = eight(max(r0, 1e-4), a), eight(max(r1, 1e-4), b)
            room.add(mat, strip(P + P[:1], Q + Q[:1], lambda m, up=b - a, dr=r1 - r0: (m[0] * (up if abs(up) > 1e-6 else 0), -dr, m[2] * (up if abs(up) > 1e-6 else 0)) if abs(up) + abs(dr) > 0 else (0, 1, 0)), M, to='drum', dice=0.2)
    ri = R * math.cos(math.pi / 8)
    for k in range(8):
        F = M @ rot('y', 45 * k) @ shift(0, 0, ri)
        room.add('gilt', solid(loft([[(sx * (0.118 - o), 1.085 + sy * (0.300 - o), zz) for o, zz in ((-0.006, 0.0), (-0.006, 0.010), (0.004, 0.015), (0.014, 0.008), (0.016, 0.0))] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], loop=True)), F, to='drum')
        room.add('paper', block(-0.104, 0.104, 0.80, 1.37, 0, 0.0035, bevel=0), F, to='drum', tone=0.6, only=[tuple(F[:3, 2])])
        E = M @ rot('y', 45 * k + 22.5)
        room.add('gilt', [tube([(0, y0 + 0.01, R + 0.001), (0, y1 - 0.01, R + 0.001)], 0.010, 6)], E, to='drum')
        room.add('gilt', geo(ball(0.016, (0, y1 + 0.044, 0.372), 1)), E, to='drum')
    room.add('gilt', lathe([(0, y1 + 0.145), (0.050, y1 + 0.15), (0.030, y1 + 0.175), (0.024, y1 + 0.20), (0.052, y1 + 0.235), (0.060, y1 + 0.265), (0.040, y1 + 0.300), (0.008, y1 + 0.340), (0, y1 + 0.375)], 12), M, to='drum')
    for k in range(4):                                              # what it is turned by
        room.add('bronze', [tube([(0.375, 0.735, 0), (0.455, 0.735, 0)], 0.009, 8), geo(ball(0.020, (0.468, 0.735, 0), 1))], M @ rot('y', 90 * k + 22.5), to='drum')
    room.spot('drum', (x, 1.085, z))
    room.spot('drum-r', (ri + 0.0050, 0, 0))


YEARS = (-20.4, 0.78, 0.95, 2.14)                              # the tablet: its middle, half its width, its foot, its top


def years():
    """A parapegma: a marble tablet with a hole by each year, and one gilt peg."""
    x, w, y0, y1 = YEARS
    room.add('statuary', block(x - w, x + w, y0, y1, Z0, Z0 + 0.055, bevel=0.008), dice=0.28)
    for mat, sc in (('librarygiallo', [(-0.03, 0.0), (-0.03, 0.07), (-0.005, 0.092), (0.02, 0.080), (0.045, 0.086), (0.065, 0.055)]), ('gilt', [(0.063, 0.050), (0.066, 0.064), (0.076, 0.066), (0.080, 0.054)])):
        room.add(mat, solid(loft([[(x + sx * (w - o), (y0 + y1) / 2 + sy * ((y1 - y0) / 2 - o), Z0 + z) for o, z in sc] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], loop=True)), dice=0.5)
    room.add('marble', prism([(x - w - 0.05, y1 + 0.03), (x + w + 0.05, y1 + 0.03), (x + w + 0.02, y1 + 0.08), (x, y1 + 0.33), (x - w - 0.02, y1 + 0.08)], Z0, Z0 + 0.10, 'z', 0.010), dice=0.4)
    room.add('gilt', [geo(ball(0.075, (x, y1 + 0.155, Z0 + 0.10), 2, (1, 1, 0.45)))] + [tube([(x + 0.09 * math.cos(a), y1 + 0.155 + 0.09 * math.sin(a), Z0 + 0.105), (x + 0.135 * math.cos(a), y1 + 0.155 + (0.115 if abs(math.cos(a)) < 0.9 else 0.10) * math.sin(a), Z0 + 0.105)], [0.012, 0.002], 5) for a in (TAU * k / 12 for k in range(12))])
    for s in (-1, 1):
        room.add('marble', prism([(Z0, 0.70), (Z0 + 0.05, 0.71), (Z0 + 0.12, 0.84), (Z0 + 0.12, 0.905), (Z0, 0.905)], x + s * 0.55 - 0.05, x + s * 0.55 + 0.05, 'x', 0.008))
    room.add('marble', block(x - w - 0.03, x + w + 0.03, 0.905, 0.945, Z0, Z0 + 0.15, bevel=0.010), dice=0.4)
    room.spot('years', (x, (y0 + y1) / 2, Z0 + 0.0565))
    room.pivot('peg', (x, 0, Z0 + 0.055))
    P = at(x, 0, Z0 + 0.055)
    room.add('gilt', [geo(turn(lathe([(0, 0), (0.0105, 0), (0.0125, 0.038), (0.026, 0.046), (0.030, 0.060), (0.020, 0.076), (0, 0.082)], 16), 'x', 90))], P, to='peg')
    room.add('cloth', solid(loft([[(sx * 0.016 + 0.004 * math.sin(9 * t), -0.018 - 0.20 * t, 0.034 + 0.006 * math.sin(5 * t) + d) for sx, d in ((-1, 0), (1, 0), (1, 0.003), (-1, 0.003))] for t in np.linspace(0, 1, 7)])), P, to='peg')


def pegs():
    """A shallow case of thirty places, a roll in each with a bone tag on a thread: one is empty."""
    x, w, y0, y1, d = -11.6, 0.76, 0.86, 2.12, 0.30
    M = at(x, 0, Z0)
    q = rng('pegs')
    room.add('walnut', sheet([(-w, y0), (w, y0), (w, y1), (-w, y1)], [], lambda u, v: (u, v, 0.02), (0, 0, 1)), M, mapped=True)
    room.add('walnut', [block(-w - 0.03, -w, y0 - 0.03, y1 + 0.03, 0, d, bevel=0.005), block(w, w + 0.03, y0 - 0.03, y1 + 0.03, 0, d, bevel=0.005)], M, dice=0.5)
    room.add('walnut', [block(-w - 0.05, w + 0.05, y0 - 0.07, y0 - 0.02, 0, d + 0.03, bevel=0.010), block(-w - 0.03, w + 0.03, y1 + 0.02, y1 + 0.05, 0, d + 0.01, bevel=0.005), block(-w - 0.06, w + 0.06, y1 + 0.05, y1 + 0.10, 0, d + 0.05, bevel=0.014)], M, grain='x', dice=0.5)
    room.add('walnut', [block(-w - 0.03, w + 0.03, 0.02, 0.10, 0, d, bevel=0.010), block(-w, w, 0.10, y0 - 0.07, 0, d - 0.03, bevel=0)], M, grain='x', dice=0.4)
    for j in range(3):
        a = -w + 2 * w * j / 3 + 0.02
        b = a + 2 * w / 3 - 0.04
        room.add('walnut', solid(loft([[((a + b) / 2 + sx * ((b - a) / 2 - o), 0.445 + sy * (0.30 - o), d - 0.03 + z) for o, z in ((0, 0), (0, 0.028), (0.055, 0.028), (0.065, 0.010), (0.075, 0.0))] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], loop=True)), M)
        room.add('porphyry', block(a + 0.075, b - 0.075, 0.22, 0.67, d - 0.032, d - 0.012, bevel=0.008), M)
        room.add('bronze', [geo(turn(ring(0.026, 0.0060, 6, 3), 'x', 84)).xf(shift(b - 0.030, 0.44, d + 0.010)), ball(0.013, (b - 0.030, 0.468, d + 0.002), 1)], M)
    nx, ny = 6, 5
    dx, dy = 2 * w / nx, (y1 - y0) / ny
    room.add('walnut', [block(-w, w, y0 + dy * j - 0.009, y0 + dy * j + 0.009, 0.02, d - 0.012, bevel=0) for j in range(1, ny)], M, grain='x', dice=0.3)
    room.add('walnut', [block(-w + dx * i - 0.009, -w + dx * i + 0.009, y0, y1, 0.02, d - 0.014, bevel=0) for i in range(1, nx)], M, dice=0.3)
    gone = (3, 2)
    for i in range(nx):
        for j in range(ny):
            u, v = -w + dx * (i + 0.5), y0 + dy * j
            T = M @ shift(u, v + dy - 0.022, d - 0.004)
            if (i, j) == gone:
                room.pivot('tag', T[:3, 3])
                room.add('gilt', ball(0.012, (0, 0, 0.004), 1), T)
                room.add('statuary', block(-0.052, 0.052, -0.125, -0.030, -0.003, 0.003, bevel=0.002), T @ shift(0, 0, 0.012), to='tag')
                room.add('cloth', tube([(0, 0.002, 0.012), (0.004, -0.030, 0.012)], 0.0022, 4), T, to='tag')
                room.spot('tag', (T @ np.array([0, -0.0775, 0.0155, 1.0]))[:3])
                room.spot('gone', (M @ np.array([u, v + dy / 2, 0.03, 1.0]))[:3])
                continue
            r = 0.050 + 0.018 * q.random()
            room.add('parch', dot(r * 0.8), M @ shift(u + 0.02 * (q.random() - 0.5), v + 0.010 + r, d - 0.05 - 0.05 * q.random()), to='rolls', tone=q.random())
            if q.random() < 0.8:
                H = T @ shift(0.03 * (q.random() - 0.5), 0, 0.004) @ rot('z', 16 * (q.random() - 0.5))
                room.add('statuary' if q.random() < 0.6 else 'rubro', block(-0.015, 0.015, -0.062, -0.018, 0.0, 0.003, bevel=0), H)
                room.add('rope', tube([(0, 0.016, -0.002), (0, -0.020, 0.0015)], 0.0014, 3), H)


def jar(M, h, s):
    room.add('glaze' if not DAY else 'clay', jug(h, h * 0.33, h * 0.12, h * 0.20, 12), M, tone=0.3 + 0.2 * s)


def goddess():
    """By day Minerva in marble, helmet, spear and a shield at her knee; after hours a sage of the folk with a lamp in its hand."""
    x, z = CX, 91.0
    M = at(x, 0, z, 180)
    room.add('marble', [block(-0.60, 0.60, 0, 0.13, -0.42, 0.56, bevel=0.014), block(-0.48, 0.48, 0.17, 0.80, -0.32, 0.45, bevel=0.0), block(-0.56, 0.56, 0.80, 0.90, -0.38, 0.52, bevel=0.016)], M, dice=0.4)
    room.add('marble', solid(tkit.ring_moulding([(0, 0.13), (0.055, 0.13), (0.050, 0.155), (0.020, 0.170), (0.012, 0.20), (0, 0.20)], -0.48, 0.48, -0.32, 0.45)), M, dice=0.5)
    room.add('porphyry', block(-0.38, 0.38, 0.27, 0.72, 0.445, 0.462, bevel=0.006), M, dice=0.3)
    room.add('gilt', solid(loft([[(sx * (0.40 - o), 0.495 + sy * (0.245 - o), 0.448 + zz) for o, zz in ((-0.006, 0), (-0.004, 0.016), (0.012, 0.022), (0.026, 0.008), (0.028, 0))] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], loop=True)), M)
    room.spot('plinth', (M @ np.array([0, 0.495, 0.4645, 1.0]))[:3])
    skin = figure()
    room.add('statuary', skin, M @ shift(0, 0.90, 0.05))
    if DAY:
        room.add('gilt', [tube([(-0.385, 0.90, 0.20), (-0.385, 3.02, 0.16)], 0.0125, 9), loft([[(-0.385 + r_ * math.cos(t), y, 0.16 + 0.35 * r_ * math.sin(t)) for t in (TAU * j / 6 for j in range(6))] for y, r_ in ((3.00, 0.012), (3.05, 0.040), (3.24, 0.001))])], M)
        S_ = M @ shift(0.40, 1.31, 0.17) @ rot('y', 24) @ rot('x', 82)
        room.add('gilt', lathe([(0, 0.075), (0.040, 0.070), (0.060, 0.050), (0.075, 0.052), (0.30, 0.018), (0.315, 0.030), (0.36, 0.022), (0.372, 0.004), (0.36, -0.006), (0, -0.006)], 40), S_)
    else:
        oil(M @ shift(-0.30, 2.055, 0.375) @ rot('y', -60), 0, 1.3, 1.2)
        # Under the other hand the heavens: a blue globe with its circles in gilt, on a turned foot.
        K = M @ shift(0.355, 0.90, 0.262)
        room.add('gilt', shaft([(0.095, 0.0), (0.098, 0.018), (0.050, 0.040), (0.024, 0.085), (0.036, 0.170), (0.020, 0.250), (0.030, 0.340), (0.075, 0.398)], 12), K)
        room.add('azure', shaft([(0.168 * math.cos(a), 0.546 + 0.168 * math.sin(a)) for a in np.linspace(-1.35, 1.50, 9)], 18), K)
        room.add('gilt', [geo(ring(0.172, 0.0055, 20, 3)).xf(shift(0, 0.546, 0) @ rot('x', t)) for t in (24, 90)], K)


def figure():
    """Cut as one solid: a long dress in deep folds, a mantle over the left shoulder, 1.78 m high, its foot at y = 0."""
    E, P, B = S.ell, S.path, S.blend
    parts_ = [E((0, 1.30, 0.00), (0.165, 0.20, 0.105)), E((0, 1.42, -0.01), (0.190, 0.070, 0.085)), E((0, 1.06, 0.0), (0.150, 0.16, 0.110)), P([(0, 1.0, 0.0), (0.0, 0.55, 0.01), (0, 0.06, 0.02)], [0.150, 0.165, 0.185]), P([(0, 1.45, -0.005), (0, 1.58, 0.0)], [0.058, 0.050])]
    f = B(0.05, *parts_)
    folds = []
    for k in range(19):                                              # the dress, falling from the girdle in pipes
        a = TAU * k / 19 + 0.13 * math.sin(5 * k)
        lean = 0.020 * math.sin(3.1 * k)
        r0, r1 = 0.142, 0.192 + 0.014 * math.sin(2.2 * k)
        folds.append(P(S.curve([(r0 * math.cos(a) * 1.02, 1.02, 0.115 / 0.142 * r0 * math.sin(a)), (0.166 * math.cos(a + lean), 0.60, 0.156 * math.sin(a + lean)), (r1 * math.cos(a + 2 * lean), 0.03, 0.02 + r1 * math.sin(a + 2 * lean))], 4), S.along([0.010, 0.020, 0.027], 9)))
    f = B(0.012, f, *folds)
    over = []
    for k in range(9):                                               # the mantle: across from the left shoulder to the right hip, and round
        t = k / 8
        a, b = np.array([0.170 - 0.030 * t, 1.47 - 0.05 * t, 0.020 + 0.040 * t]), np.array([-0.165 + 0.010 * t, 1.16 - 0.36 * t, 0.040 + 0.055 * t])
        mid = (a + b) / 2 + np.array([0.01, -0.055 - 0.05 * t, 0.115 + 0.020 * t])
        over.append(P(S.curve([tuple(a + [0.012, -0.01, -0.09]), tuple(a), tuple(mid), tuple(b), tuple(b + [0.01, 0.02, -0.11])], 5), S.along([0.012, 0.020, 0.0185, 0.021, 0.012], 21)))
    for k in range(4):
        over.append(P(S.curve([(0.190 - 0.010 * k, 1.46, -0.03 + 0.03 * k), (0.228 - 0.012 * k, 1.10, 0.02 + 0.03 * k), (0.225 - 0.014 * k, 0.62 - 0.05 * k, 0.03 + 0.036 * k)], 5), S.along([0.018, 0.024, 0.014], 11)))
    f = B(0.010, f, *over)
    arms = [P(S.curve([(-0.185, 1.43, 0.0), (-0.275, 1.30, 0.02), (-0.345, 1.36, 0.12), (-0.375, 1.52, 0.17)] if DAY else [(-0.185, 1.43, 0.0), (-0.262, 1.22, 0.02), (-0.285, 1.13, 0.16), (-0.30, 1.135, 0.27)], 5), S.along([0.052, 0.044, 0.036, 0.026], 16)), P(S.curve([(0.190, 1.42, 0.0), (0.268, 1.20, 0.03), (0.318, 1.02, 0.12), (0.340, 0.86, 0.19)], 5), S.along([0.052, 0.044, 0.036, 0.026], 16))]
    hand = (-0.385, 1.545, 0.178) if DAY else (-0.300, 1.140, 0.300)
    arms += [E(hand, (0.026, 0.036, 0.026)), E((0.350, 0.800, 0.200), (0.028, 0.040, 0.022))]
    if DAY:                                                         # four fingers closed round the spear, the thumb up it
        grip = [P(S.curve([(-0.352, 1.518 + 0.0205 * k, 0.140), (-0.362, 1.520 + 0.0205 * k, 0.172), (-0.392, 1.522 + 0.0205 * k, 0.176), (-0.414, 1.522 + 0.0205 * k, 0.150)], 4), S.along([0.0105, 0.0105, 0.0085], 13)) for k in range(4)]
        grip += [P(S.curve([(-0.352, 1.535, 0.125), (-0.360, 1.590, 0.118), (-0.382, 1.622, 0.112)], 4), S.along([0.013, 0.0115, 0.008], 9)), E((-0.360, 1.545, 0.140), (0.020, 0.040, 0.026))]
    else:                                                           # an open hand under the lamp
        grip = [P(S.curve([(-0.327 + 0.0185 * k, 1.128, 0.300), (-0.330 + 0.0200 * k, 1.118, 0.345), (-0.328 + 0.0195 * k, 1.138, 0.382)], 4), S.along([0.0110, 0.0100, 0.0075], 9)) for k in range(4)] + [P(S.curve([(-0.270, 1.135, 0.285), (-0.243, 1.150, 0.315), (-0.250, 1.172, 0.338)], 4), S.along([0.0125, 0.0110, 0.008], 9)), E((-0.300, 1.128, 0.300), (0.034, 0.018, 0.034))]
    rest = [P(S.curve([(0.330 + 0.0135 * k, 0.800, 0.206), (0.327 + 0.0165 * k, 0.752, 0.226), (0.326 + 0.0172 * k, 0.712 + 0.004 * abs(k - 1.5), 0.222)], 4), S.along([0.0105, 0.0100, 0.0075], 9)) for k in range(4)] + [P(S.curve([(0.328, 0.822, 0.200), (0.306, 0.780, 0.216), (0.303, 0.752, 0.226)], 4), S.along([0.012, 0.0105, 0.008], 9)), E((0.350, 0.800, 0.204), (0.031, 0.036, 0.018))]
    grip.append(P([(-0.374, 1.490, 0.162), (-0.368, 1.535, 0.150)], [0.027, 0.024]) if DAY else P([(-0.297, 1.135, 0.225), (-0.300, 1.130, 0.300)], [0.028, 0.026]))
    rest.append(P([(0.336, 0.895, 0.176), (0.345, 0.835, 0.197), (0.350, 0.800, 0.204)], [0.0275, 0.0240, 0.0240]))      # the wrists, well up in the sleeve of the arm
    hands = B(0.006, *grip), B(0.006, *rest)
    f = B(0.014, f, *arms)
    f = S.blend(0.02, f, S.path([(0, 0.0, 0.01), (0, 0.035, 0.01)], [0.225, 0.215], None))
    base = E((0, 0.0, 0.02), (0.27, 0.045, 0.25))
    f = B(0.008, f, base)
    size = 1.0 if DAY else 1.45
    h = faces.human(age=26, wide=0.95, jaw=0.92, hair='waves', brow=0.6, nose=0.9, seed=4) if DAY else faces.beast('owl')
    c, sn = math.cos(math.radians(8)), math.sin(math.radians(8))
    Rm = np.array([[c, 0, sn], [0, 1, 0], [-sn, 0, c]], dtype=S.F32) / size
    if DAY:                                                         # marble has no dark in its eyes: the sockets are filled to a full lid
        h = B(0.004, h, *[E((s * 0.0295, 0.003, 0.0560), (0.0170, 0.0125, 0.0165)) for s in (-1, 1)])
    up = np.array([0, 1.69 if DAY else 1.655, 0.015], dtype=S.F32)
    r_ = 0.24 * size
    top = S.Field(lambda Q: h.d(((Q - up) @ Rm).astype(S.F32)) * size, up - r_, up + r_)
    if DAY:                                                         # a helmet pushed back, its crest from brow to nape, and locks on her shoulders
        cap = B(0.006, E((0, 1.765, -0.020), (0.098, 0.090, 0.118)), P(S.curve([(0, 1.800, 0.110), (0, 1.905, 0.040), (0, 1.900, -0.080), (0, 1.780, -0.165), (0, 1.62, -0.170)], 6), S.along([0.012, 0.022, 0.026, 0.024, 0.010], 25)))
        cap = B(0.004, cap, P(S.curve([(-0.098, 1.745, 0.030), (-0.055, 1.765, 0.100), (0, 1.785, 0.122), (0.055, 1.765, 0.100), (0.098, 1.745, 0.030)], 5), 0.009))
        locks = [P(S.curve([(s * 0.070, 1.70, 0.04), (s * 0.092, 1.62, 0.02), (s * 0.100, 1.52, 0.05), (s * (0.085 + 0.02 * j), 1.42, 0.075)], 4), S.along([0.018, 0.017, 0.015, 0.006], 13)) for s in (-1, 1) for j in (1,)]
        top = B(0.004, top, cap, *locks)
    else:                                                           # a ruff of feathers, three rows, from the head down over the shoulders
        ruff = [E((0, 1.505, -0.005), (0.128, 0.075, 0.108))]
        for row, (y, wide, long) in enumerate(((1.585, 0.100, 0.052), (1.540, 0.128, 0.060), (1.492, 0.150, 0.066))):
            for k in range(15):
                a = TAU * (k + 0.5 * (row % 2)) / 15
                s, c_ = math.sin(a), math.cos(a)
                ruff.append(P(S.curve([(wide * 0.86 * s, y + 0.030, wide * 0.72 * c_), (wide * 1.02 * s, y, wide * 0.90 * c_), (wide * 1.12 * s, y - long, wide * 1.00 * c_)], 3), S.along([0.013, 0.019, 0.006], 7)))
        top = S.Field(top.d, np.array([-0.26, 1.36, -0.24], dtype=S.F32), np.array([0.26, 1.92, 0.28], dtype=S.F32))
        top = B(0.006, top, *ruff)
    front = np.array([0, 1.69, 0.09])
    return [faces.cut(f, 0.0100, 1650 if DAY else 1200), *[faces.cut(g, 0.0046, 290) for g in hands], faces.cut(top, 0.0042 if DAY else 0.0060, 2100 if DAY else 1700, lambda Q: np.clip(1.25 - np.linalg.norm(Q - front, axis=1) / 0.085, 0, 1) * 0.9)]


def urn():
    """The lot's: an alabaster jar on a tripod, slips of wood in it; one comes up when it is asked."""
    x, z = CX - 0.95, 89.80
    M = at(x, 0, z)
    for k in range(3):
        L = M @ rot('y', 120 * k)
        room.add('bronze', tube([(0.15, 0.66, 0), (0.175, 0.62, 0), (0.135, 0.34, 0), (0.165, 0.10, 0), (0.205, 0.022, 0), (0.235, 0.018, 0)], [0.012, 0.014, 0.011, 0.011, 0.015, 0.018], 7), L)
        room.add('bronze', tube([(0.140, 0.34, 0), (0, 0.30, 0)], 0.0065, 7), L)
        room.add('gilt', geo(ball(0.024, (0.172, 0.645, 0), 1)), L)
    room.add('gilt', geo(ball(0.026, (0, 0.30, 0), 2)), M)
    room.add('bronze', geo(ring(0.152, 0.013, 18, 4)), M @ shift(0, 0.66, 0))
    room.add('statuary' if DAY else 'azure', lathe([(0, 0.50), (0.045, 0.50), (0.090, 0.545), (0.140, 0.640), (0.158, 0.730), (0.150, 0.800), (0.112, 0.855), (0.096, 0.880), (0.100, 0.900), (0.132, 0.925), (0.134, 0.935), (0.118, 0.934), (0.086, 0.900), (0, 0.86)], 20), M)
    room.add('gilt', [geo(ring(0.150, 0.0060, 20, 3)).xf(shift(0, 0.800, 0)), geo(ring(0.115, 0.0050, 20, 3)).xf(shift(0, 0.855, 0))], M)
    for s in (-1, 1):
        room.add('gilt', tube(S.curve([(s * 0.098, 0.885, 0), (s * 0.175, 0.900, 0), (s * 0.186, 0.810, 0), (s * 0.150, 0.765, 0)], 4), [0.0105] * 13, 6), M)
    q = rng('lots')
    for k in range(9):
        a = TAU * k / 9
        room.add('deal', block(-0.011, 0.011, -0.10, 0.085 + 0.02 * q.random(), -0.0022, 0.0022, bevel=0), M @ shift(0.052 * math.cos(a), 0.93, 0.052 * math.sin(a)) @ rot('z', -13 * math.cos(a)) @ rot('y', 360 * q.random()), tone=q.random())
    room.pivot('lot', (x, 0.93, z))
    room.add('gilt', block(-0.017, 0.017, -0.315, 0.075, -0.003, 0.003, bevel=0.0015), M @ shift(0, 0.93, 0), to='lot', lit_at=(0, 0.35, 0))


def flyer():
    """What goes from bay to bay of the gallery when the lamp by the goddess is raised: an owl, or a young dragon. Its feet at the pivot, looking along +z; the site sets it down."""
    room.pivot('flyer', (0, 0, 0))
    away = (CX, 4.75, 86.0)
    E, P, B = S.ell, S.path, S.blend
    if DAY:
        f = B(0.03, E((0, 0.125, 0.0), (0.070, 0.115, 0.072), (-10, 0, 0)), E((0, 0.245, 0.018), (0.062, 0.056, 0.058)))
        f = B(0.012, f, P([(0, 0.06, -0.045), (0, 0.0, -0.085), (0, -0.075, -0.115)], [0.045, 0.040, 0.026]))
        f = S.carve(f, S.both(E((0.026, 0.248, 0.078), (0.025, 0.028, 0.013))), 0.006)
        f = B(0.004, f, S.both(E((0.026, 0.250, 0.063), (0.0135, 0.0135, 0.0095))), P([(0, 0.252, 0.074), (0, 0.236, 0.086), (0, 0.222, 0.079)], [0.006, 0.0070, 0.0018]))
        f = B(0.005, f, S.both(P([(0.012, 0.275, 0.068), (0.034, 0.290, 0.052), (0.052, 0.312, 0.022)], [0.006, 0.010, 0.002])), S.both(P([(0.025, 0.035, 0.030), (0.027, 0.010, 0.040), (0.027, 0.004, 0.066)], [0.018, 0.012, 0.006])))
        room.add('feather', faces.cut(f, 0.0065, 1200, lambda Q: np.clip(1.2 - np.linalg.norm(Q - np.array([0, 0.25, 0.06]), axis=1) / 0.08, 0, 1) * 0.8), to='flyer', lit_at=away)
        room.add('eye', [ball(0.0088, (s * 0.026, 0.250, 0.0665), 2) for s in (-1, 1)], to='flyer', lit_at=away)
        wing_, mat = [(0, 0.03), (0.16, 0.055), (0.30, 0.02), (0.385, -0.05), (0.37, -0.075), (0.325, -0.075), (0.32, -0.115), (0.27, -0.105), (0.26, -0.145), (0.205, -0.125), (0.19, -0.155), (0.13, -0.13), (0.10, -0.145), (0.0, -0.10)], 'feather'
    else:
        f = B(0.022, E((0, 0.115, 0.0), (0.052, 0.062, 0.095), (-22, 0, 0)), P(S.curve([(0, 0.15, 0.05), (0, 0.215, 0.085), (0, 0.275, 0.080)], 4), S.along([0.034, 0.024, 0.022], 9)), E((0, 0.295, 0.098), (0.030, 0.026, 0.040)), E((0, 0.283, 0.142), (0.019, 0.013, 0.028)))
        f = B(0.014, f, P(S.curve([(0, 0.075, -0.075), (0.03, 0.035, -0.15), (0.10, -0.06, -0.175), (0.09, -0.20, -0.16), (0.03, -0.27, -0.15)], 5), S.along([0.032, 0.020, 0.013, 0.008, 0.002], 21)))
        f = B(0.006, f, S.both(P([(0.014, 0.312, 0.085), (0.024, 0.335, 0.050), (0.028, 0.342, 0.012)], [0.008, 0.006, 0.0014])), S.both(P([(0.030, 0.07, 0.03), (0.036, 0.03, 0.045), (0.036, 0.008, 0.070)], [0.024, 0.014, 0.008])))
        room.add('scale', faces.cut(f, 0.0062, 1200, lambda Q: np.clip(1.2 - np.linalg.norm(Q - np.array([0, 0.29, 0.10]), axis=1) / 0.08, 0, 1) * 0.8), to='flyer', lit_at=away)
        room.add('eye', [ball(0.0068, (s * 0.0225, 0.302, 0.117), 2) for s in (-1, 1)], to='flyer', lit_at=away)
        wing_, mat = [(0, 0.03), (0.13, 0.085), (0.18, 0.07), (0.40, 0.01), (0.31, -0.055), (0.30, -0.135), (0.215, -0.085), (0.165, -0.165), (0.10, -0.085), (0.0, -0.11)], 'membrane'
    for s, name in ((-1, 'wing-a'), (1, 'wing-b')):
        hinge = (s * 0.050, 0.175, -0.010)
        room.pivot(name, hinge)
        lift = lambda u, v: 0.020 * math.sin(3.0 * u / 0.4) - 0.10 * u * u
        top = [(s * u, lift(u, v), v) for u, v in wing_]
        for up in (1, -1):
            room.add(mat, sheet([(p[0], p[2]) for p in top], [], lambda a, b, up=up: (hinge[0] + a, hinge[1] + lift(abs(a), b) + 0.0022 * up, hinge[2] + b), (0, up, 0)), to=name, lit_at=away)
        bones = [(0, 0.03), (wing_[1][0], wing_[1][1]), (wing_[3][0] * 0.97, wing_[3][1])]
        room.add(mat if DAY else 'scale', tube([(hinge[0] + s * u, hinge[1] + lift(u, v), hinge[2] + v) for u, v in bones], [0.016, 0.012, 0.004], 7), to=name, lit_at=away)
        for a_, b_ in ((wing_[1], wing_[5]), (wing_[1], wing_[7])):
            room.add(mat if DAY else 'scale', tube([(hinge[0] + s * u, hinge[1] + lift(u, v) + 0.003, hinge[2] + v) for u, v in (a_, ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2), b_)], [0.006, 0.005, 0.002], 5), to=name, lit_at=away)


ARM = 0.36                                                     # how long the arm is that the caller's lamp hangs from


def signal():
    """On a ring round the column by the goddess's left: an arm on a hinge, and hung from its end a small lamp, which is raised to call whoever is up in the gallery."""
    x, z = CX + 1.75, 89.45
    M = at(x, 0, z, 180)
    spot = lambda T, *p: [float(v) for v in (T @ np.array([*(p or (0, 0, 0)), 1.0]))[:3]]      # noqa: E731
    room.add('bronze', [geo(ring(0.168, 0.014, 26, 5)).xf(shift(0, 2.06, 0)), block(-0.016, 0.016, 2.028, 2.092, 0.165, 0.205, bevel=0.004)], M)
    A = M @ shift(0, 2.06, 0.200)                                # its hinge; as made it stands straight out
    room.pivot('arm', spot(A))
    room.add('bronze', [tube([(0, 0, 0), (0, 0.022, 0.12), (0, 0.022, 0.25), (0, 0, ARM)], [0.011, 0.010, 0.0085, 0.0065], 8), geo(turn(cylinder(0.013, 0.046, (0, 0, 0), 12), 'z', 90)), ball(0.011, (0, 0, ARM), 1)], A, to='arm')
    L = A @ shift(0, 0, ARM)
    room.pivot('lamp', spot(L))
    bronze, nose = lamp()
    H = L @ shift(0, -0.330, 0) @ rot('y', -90)
    room.add('gilt', bronze, H, to='lamp', lit_at=(0, 0.02, 0))
    room.add('bronze', [tube([(0, -0.012, 0), (0.045 * c, -0.270, 0.045 * s)], 0.0028, 4) for c, s in ((0, 1), (0.87, -0.5), (-0.87, -0.5))], L, to='lamp')
    room.spot('signal', [*spot(A), *spot(L), *spot(H, nose[0], nose[1] - 0.050, nose[2])])


def chandelier():
    """Two bronze hoops on chains over the table, lamps round each."""
    x, z = CX, 85.5
    for r, y, n, bar in ((0.98, 4.02, 12, 0.030), (0.52, 4.52, 6, 0.024)):
        M = at(x, y, z)
        room.add('bronze', lathe([(r - 0.020, -0.046), (r + 0.018, -0.054), (r + 0.012, -0.022), (r + 0.012, 0.022), (r + 0.020, 0.052), (r - 0.020, 0.046), (r - 0.020, -0.046)], 32 if r > 0.9 else 20), M)
        room.add('gilt', [geo(ball(0.017, (r + 0.012, 0, 0), 1)).xf(rot('y', 360 * (k + 0.5) / n)) for k in range(n if r > 0.9 else 0)], M)
        for k in range(n):
            A = M @ rot('y', 360 * k / n)
            room.add('bronze', [tube([(r + 0.012, -0.02, 0), (r + 0.075, -0.045, 0), (r + 0.100, 0.005, 0)], [0.009, 0.008, 0.008], 4)], A)
            cup = A @ shift(r + 0.100, 0.0, 0)
            room.add('bronze', lathe([(0, 0.0), (0.024, 0.004), (0.049, 0.034), (0, 0.026)], 7), cup)
            room.add('wax', shaft([(0.014, 0.02), (0.013, 0.106), (0.004, 0.112)], 6), cup)
            tip = (cup @ np.array([0, 0.112, 0, 1.0]))[:3]
            LIT.extend(tip)
            FLAMES.append((tip + [0, 0.05, 0], 0.0))
        for k in range(3):
            A = M @ rot('y', 120 * k + 15)
            to = (x, 4.52 + 0.04, z) if r > 0.9 else (x, 5.42, z)
            a = (A @ np.array([r, 0.04, 0, 1.0]))[:3]
            b = np.array(to) + (np.array([a[0] - x, 0, a[2] - z]) / r * (0.52 if r > 0.9 else 0.03))
            links(a, b)
    links(np.array([x, 5.42, z]), np.array([x, CEIL + 0.02, z]), 0.016)
    room.add('bronze', [lathe([(0, 5.34), (0.030, 5.36), (0.050, 5.40), (0.040, 5.44), (0.014, 5.48), (0, 5.49)], 18), lathe([(0, 3.86), (0.010, 3.87), (0.030, 3.92), (0.052, 3.98), (0.030, 4.04), (0.016, 4.10), (0.016, 4.44), (0.040, 4.50), (0.016, 4.56), (0.012, 5.40), (0, 5.40)], 18)], at(x, 0, z))
    for k in range(3):                                              # spokes from the stem to the great hoop
        A = at(x, 4.02, z) @ rot('y', 120 * k + 45)
        room.add('bronze', tube([(0.03, -0.02, 0), (0.35, 0.05, 0), (0.70, -0.04, 0), (0.975, 0.0, 0)], [0.012, 0.010, 0.010, 0.012], 6), A)
    room.add('gilt', geo(ball(0.036, (x, 3.85, z), 2)))


def links(a, b, r=0.012):
    """A chain: links by turns flat and on edge."""
    d = np.linalg.norm(b - a)
    n = min(4, max(2, round(d / (r * 5.6))))
    up = (b - a) / d
    side = np.cross(up, [0, 0, 1.0])
    side = side / np.linalg.norm(side) if np.linalg.norm(side) > 1e-3 else np.array([1.0, 0, 0])
    other = np.cross(up, side)
    long = d / n * 0.62
    for k in range(n):
        c = a + (b - a) * (k + 0.5) / n
        s = side if k % 2 else other
        room.add('bronze', loft([[tuple(c + s * (r * math.cos(t)) * (1 + 0.28 * math.cos(p)) + up * (long * math.sin(t)) * (1 + 0.10 * math.cos(p)) + np.cross(up, s) * 0.28 * r * math.sin(p)) for p in (0.5, 2.6, 4.7)] for t in (TAU * j / 5 for j in range(5))], loop=True))


def lampstand():
    """A tall bronze stand on three lion's feet, five lamps on its arms."""
    x, z = -18.9, 83.5
    M = at(x, 0, z)
    for k in range(3):
        L = M @ rot('y', 120 * k + 60)
        room.add('bronze', [tube([(0.02, 0.19, 0), (0.09, 0.17, 0), (0.15, 0.08, 0), (0.185, 0.032, 0), (0.215, 0.022, 0)], [0.022, 0.022, 0.017, 0.019, 0.025], 10), *[ball(0.012, (0.236, 0.012, 0.016 * j), 1) for j in (-1, 0, 1)]], L)
    room.add('bronze', lathe([(0, 0.15), (0.045, 0.17), (0.050, 0.20), (0.026, 0.225), (0.034, 0.25), (0.020, 0.28), (0.018, 0.75), (0.030, 0.775), (0.030, 0.795), (0.017, 0.82), (0.015, 1.42), (0.026, 1.45), (0.042, 1.50), (0.034, 1.54), (0.018, 1.56), (0.018, 1.62), (0.112, 1.672), (0.112, 1.685), (0, 1.68)], 15), M)
    oil(M @ shift(0, 1.683, 0) @ rot('y', 40), 0, 1.3, 1.25, eye=True)
    for k in range(4):
        A = M @ rot('y', 90 * k)
        room.add('bronze', [tube(S.curve([(0.02, 1.50, 0), (0.12, 1.42, 0), (0.22, 1.42, 0), (0.262, 1.49, 0), (0.245, 1.535, 0)], 3), S.along([0.013, 0.012, 0.011, 0.010, 0.007], 13), 6), tube([(0.13, 1.42, 0), (0.16, 1.375, 0), (0.135, 1.350, 0), (0.115, 1.372, 0)], [0.008, 0.008, 0.007, 0.004], 6)], A)
        links((A @ np.array([0.262, 1.49, 0, 1.0]))[:3], (A @ np.array([0.262, 1.335, 0, 1.0]))[:3], 0.007)
        oil(A @ shift(0.262, 1.262, 0) @ rot('y', -20), 0, 0.5, 0.95, eye=True)


def ladder():
    """Up to the gallery on the east side: two poles, a dozen rungs, two hooks over the rail."""
    foot, top, z = CX + 3.52, CX + 4.60, 87.13
    y1 = OVER + 0.84
    for s in (-1, 1):
        line = [(foot + (top - foot) * t, y1 * t, z + s * (0.235 - 0.030 * t)) for t in (0.0, 0.35, 0.7, 1.0)]
        room.add('walnut', tube(line, [0.026, 0.023, 0.023, 0.021], 6))
        room.add('bronze', tube([(top - 0.02, y1 - 0.03, z + s * 0.206), (top + 0.05, y1 + 0.045, z + s * 0.206), (top + 0.125, y1 + 0.01, z + s * 0.206), (top + 0.125, y1 - 0.09, z + s * 0.206)], 0.010, 4))
        room.add('bronze', shaft([(0.030, 0.0), (0.030, 0.045), (0.027, 0.050)], 8), at(foot + 0.005, 0, z + s * 0.235))
    for k in range(1, 13):
        t = k / 13
        room.add('walnut', tube([(foot + (top - foot) * t, y1 * t, z + s * (0.213 - 0.030 * t)) for s in (-1, 1)], 0.0145, 5))


def stool(x, z, yaw):
    """A folding stool of crossed legs with a seat of leather, and a cushion."""
    M = at(x, 0, z, yaw)
    for sz in (-1, 1):
        for d in (-1, 1):
            room.add('bronze', tube([(d * 0.185, 0.0, sz * 0.165), (d * 0.150, 0.10, sz * 0.165), (0, 0.235, sz * (0.165 + 0.010 * d)), (-d * 0.150, 0.37, sz * 0.165), (-d * 0.185, 0.465, sz * 0.165)], [0.018, 0.012, 0.014, 0.012, 0.015], 7), M)
        room.add('gilt', geo(ball(0.020, (0, 0.235, sz * 0.180), 1)), M)
    for d in (-1, 1):
        room.add('walnut', tube([(d * 0.185, 0.468, -0.195), (d * 0.185, 0.468, 0.195)], 0.017, 10), M)
    rows = [[(u * 0.185, 0.476 - 0.030 * (1 - u * u) + t, v * 0.175) for u in np.linspace(-1, 1, 9)] for v, t in ((-1, 0), (1, 0))]
    room.add('leather', strip(rows[0], rows[1], (0, 9, 0)), M, dice=0.2)
    pad = loft([[(sx * (0.175 - k), 0.458 + y, sz * (0.168 - k)) for sx, sz in [(math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a))) for a in (TAU * (i + 0.5) / 16 for i in range(16))]] for y, k in ((0.0, 0.016), (0.014, 0.0), (0.040, -0.003), (0.062, 0.016), (0.073, 0.050), (0.079, 0.095), (0.081, 0.150))])
    room.add('libraryband' if DAY else 'felt', solid(pad), M, tone=0.5)


def bucket(M, k):
    """A leather case for rolls, open, standing on the floor."""
    q = rng(('bucket', k))
    room.add('leather', lathe([(0, 0), (0.120, 0), (0.124, 0.012), (0.130, 0.33), (0.135, 0.338), (0.126, 0.338), (0.118, 0.20)], 18), M)
    room.add('bronze', [geo(ring(0.128, 0.0060, 12, 3)).xf(shift(0, y, 0)) for y in (0.06, 0.28)], M)
    for j in range(5):
        a, off = TAU * j / 5, 0.070
        h, r = 0.38 + 0.07 * q.random(), 0.030
        room.add('parch', lathe([(r, 0.26), (r, h), (r * 0.55, h - 0.007), (0, h - 0.002)], 9), M @ shift(off * math.cos(a), 0, off * math.sin(a)) @ rot('x', 4 * math.sin(a)) @ rot('z', -4 * math.cos(a)), tone=q.random())


def litter():
    bucket(at(-20.95, 0, 90.05, 10), 0)
    bucket(at(-11.0, 0, 90.10, 60), 1)
    jar(at(-21.62, 0, 90.22), 0.62, 1)
    jar(at(-10.38, 0, 90.22), 0.66, -1)


def chair(x, z, yaw):
    """A reader's: a curved high back, legs that sweep out, a cushion; and a small round table by it with what was being read."""
    M = at(x, 0, z, yaw)
    for sx in (-1, 1):
        for sz in (-1, 1):
            room.add('walnut', tube(S.curve([(sx * 0.255, 0.0, sz * 0.285), (sx * 0.205, 0.16, sz * 0.215), (sx * 0.225, 0.40, sz * 0.205)], 2), S.along([0.017, 0.020, 0.028], 5), 7), M)
    room.add('walnut', block(-0.275, 0.275, 0.395, 0.440, -0.255, 0.255, bevel=0.010), M, grain='x', dice=0.3)
    turns = np.linspace(-1.22, 1.22, 13)
    rail_ = lambda r, y, back: [(r * math.sin(a), y, -0.02 - (r - 0.02) * math.cos(a) * 0.95 - back) for a in turns]
    inner = woven(np.array(rail_(0.270, 0.44, 0.0) + rail_(0.285, 0.72, 0.035) + rail_(0.300, 1.00, 0.095)), 3, 13, False, lambda m: (-m[0], 0.0, -m[2] - 0.02))
    outer = woven(np.array(rail_(0.292, 0.44, 0.0) + rail_(0.307, 0.72, 0.035) + rail_(0.322, 1.00, 0.095)), 3, 13, False, lambda m: (m[0], 0.0, m[2] + 0.02))
    room.add('walnut', [inner, outer], M, grain='x')
    room.add('gilt', tube(rail_(0.311, 1.003, 0.095), 0.019, 6), M)
    pad = lambda k, y: [(sx * (0.225 - k), 0.440 + y, sz * (0.205 - k)) for sx, sz in [(math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a))) for a in (TAU * (i + 0.5) / 16 for i in range(16))]]
    room.add('libraryband' if DAY else 'felt', solid(loft([pad(k, y) for y, k in ((0.0, 0.010), (0.022, -0.004), (0.048, 0.004), (0.064, 0.050), (0.070, 0.110), (0.072, 0.185))])), M, tone=0.5)
    T = M @ shift(-0.56, 0, 0.10)
    room.add('walnut', shaft([(0.150, 0.0), (0.155, 0.018), (0.060, 0.045), (0.026, 0.090), (0.040, 0.200), (0.022, 0.330), (0.034, 0.520), (0.120, 0.575)], 12), T)
    room.add('walnut', lathe([(0, 0.572), (0.225, 0.572), (0.236, 0.584), (0.230, 0.600), (0, 0.602)], 22), T, grain='x')
    if DAY:
        roll(T @ shift(-0.02, 0.636, 0.05) @ rot('y', 28), 0.033, 0.27, 0.35)
        roll(T @ shift(0.03, 0.632, -0.055) @ rot('y', 8), 0.029, 0.25, 0.75)
    else:
        for j, (mat, turn_) in enumerate((('leather', 10), ('verde', -14), ('porphyry', 22))):
            shut(T @ shift(-0.10, 0.603 + 0.040 * j, 0) @ rot('y', turn_), mat, 0.18, 0.24, 0.038)


# -- what is older than the town: two authors' portraits and a painting, each a museum's (../SOURCES.md)

AUTHORS = {'homer': (-1, 0.0), 'plato': (1, 0.070)}             # which of the two middle columns, and what lifts it so that both look one in the eye
# Their feet were turned: turned again here, to the circles that fit each scan's own surface best. The middle, off the axis of the head; (height, radius); under which height the scan's own go, and how far from that middle its last corners may be, to end inside the turned one;
# and up to which height what looks back at the column goes too: it is a hand's breadth from it, and nobody can stand there.
FEET = {
    'homer': ((0.0098, -0.0057), [(0.0, 0.0772), (0.0085, 0.0812), (0.0160, 0.0782), (0.0222, 0.0700), (0.0285, 0.0500), (0.0373, 0.0428), (0.0510, 0.0392), (0.0570, 0.0410), (0.0645, 0.0552), (0.0725, 0.0583), (0.0790, 0.0565), (0.0835, 0.0480)], 0.0785, 0.050, 0.335),
    'plato': ((-0.0111, -0.0274), [(0.0, 0.0893), (0.0030, 0.0885), (0.0085, 0.0788), (0.0115, 0.0740), (0.0150, 0.0628), (0.0215, 0.0553), (0.0310, 0.0505), (0.0400, 0.0491), (0.0500, 0.0515), (0.0550, 0.0548), (0.0580, 0.0670), (0.0640, 0.0675), (0.0710, 0.0660), (0.0760, 0.0610)], 0.0725, 0.058, 0.200),
}
TOP = 1.390                                                    # the brackets'
OUT_ = 0.312                                                   # from the column's axis to the head's
SUNK = 0.008                                                   # a foot's rim is coarse: it stands a little in its stone
TURN, GAZE = 122, 132                                          # the way a bracket looks, and who stands on it: past the table, to whoever comes in


def authors():
    """A bracket on each of the two columns past the table, as the colonnades of the east had them, and an author on it."""
    room.pivot('authors', (CX, TOP, 86.75))
    for name, (s, lift) in AUTHORS.items():
        M = at(CX + 4.85 * s, 0, 86.75, -s * TURN)
        put = lambda g, **k: room.add('statuary', g, M, **k)      # noqa: B023, E731
        put(prism([(0.10, 0.950), (0.170, 0.955), (0.184, 0.972), (0.184, 0.992), (0.172, 1.012), (0.182, 1.075), (0.214, 1.140), (0.270, 1.195), (0.345, 1.228), (0.390, 1.236), (0.390, 1.258), (0.10, 1.258)], -0.074, 0.074, 'x', 0.005))
        put(block(-0.128, 0.128, 1.258, 1.352, 0.09, 0.430, bevel=0.004))
        put(block(-0.150, 0.150, 1.352, TOP, 0.09, 0.455, bevel=0.006), dice=0.075 if lift else 0.12)
        room.spot('name-' + name, (M @ np.array([0, 1.305, 0.4312, 1.0]))[:3])
        if lift:
            put(solid(loft([[(sx * r, TOP + y, OUT_ - 0.027 + sz * r) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, r in ((0.0005, 0.116), (0.018, 0.116), (0.022, 0.111), (0.028, 0.101), (0.044, 0.097), (0.052, 0.101), (0.056, 0.107), (0.068, 0.107), (lift, 0.105))])))
        skin = cast(name)
        T = skin.L.reshape(-1, 3)
        (dx, dz), foot, low, wide, high = FEET[name]
        V = skin.V.copy()
        C = V[T]
        F = np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0])
        up = ~np.all(C[:, :, 1] < low, axis=1) & ~((F[:, 2] < -0.5 * np.linalg.norm(F, axis=1)) & (C[:, :, 1].mean(axis=1) < high))
        under = V[:, 1] < low
        off = V[:, [0, 2]] - [dx, dz]
        off *= np.minimum(1.0, wide / np.maximum(np.linalg.norm(off, axis=1), 1e-6))[:, None]
        V[under] = np.stack([off[:, 0] + dx, np.full(len(V), low), off[:, 1] + dz], axis=1)[under]
        G = (M @ np.array([0, TOP + lift - SUNK, OUT_, 1.0]))[:3]
        room.add('statuary', S.Skin(V, T[up], skin.N.reshape(-1, 3, 3)[up].reshape(-1, 3), skin.K.reshape(-1, 3)[up].ravel(), None, 'stone'), at(*G, -s * GAZE), to='authors')
        room.add('statuary', shaft([(r, y) for y, r in foot], 20), at(*G, -s * GAZE) @ shift(dx, 0, dz), to='authors', tone=0.37)
        if not DAY:                                            # the chandelier's light, as if there were more of it: on the brow, and past it on the shelves
            room.point(LAMPS, (G[0] - s * 0.62, G[1] + 0.98, G[2] - 0.42), 5.0, 0.03)
    room.close = ['authors']


MUSE = (0.640, 1.004, 1.735)                                   # how wide the painting is, how high, and its middle


def muse():
    """On the column across from the lamp on its arm a piece of an older wall, framed and hung by a cord as paintings were: a muse, on yellow."""
    x, z = CX - 1.75, 89.45
    M = at(x, 0, z, 180)
    w, h, y = MUSE[0] / 2, MUSE[1] / 2, MUSE[2]
    room.add('walnutdark', block(-w - 0.040, w + 0.040, y - h - 0.040, y + h + 0.040, 0.160, 0.182, bevel=0), M)
    a, b = w - 0.0062, h - 0.0062                              # to the lip of its frame and not behind it, where no light is
    room.add('librarywall', sheet([(-a, y - b), (a, y - b), (a, y + b), (-a, y + b)], [], lambda u, v: (u, v, 0.202), (0, 0, 1)), M, dice=0.16)
    for mat, sec in (('walnut', [(0.010, 0.194), (0.012, 0.221), (0.034, 0.224), (0.050, 0.216), (0.058, 0.200), (0.058, 0.160)]), ('gilt', [(-0.007, 0.200), (-0.005, 0.209), (0.002, 0.2165), (0.0115, 0.2175), (0.015, 0.209)])):
        ends = [[(sx * (w + o), y + sy * (h + o), q) for o, q in sec] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):                                     # four lengths, the grain along each
            room.add(mat, solid(loft([ends[k], ends[(k + 1) % 4]])), M, grain='y' if k % 2 else 'x', dice=0.52)
    room.add('statuary', block(-0.120, 0.120, y - h - 0.172, y - h - 0.082, 0.140, 0.176, bevel=0.005), M)
    room.spot('name-muse', (M @ np.array([0, y - h - 0.127, 0.1772, 1.0]))[:3])
    for s in (-1, 1):
        room.add('bronze', tube([(s * 0.235, y + h + 0.052, 0.200), (s * 0.010, 2.600, 0.166)], 0.0050, 5), M)
    room.add('gilt', geo(ball(0.021, (0, 2.602, 0.156), 1)), M)


# -- light

def lights():
    x = CX
    for p, w in FLAMES:
        if w:
            room.point(LAMPS, tuple(p), (27 if DAY else 17) * w, 0.07)
    for k in range(6):                                              # the chandelier's, as six
        a = TAU * k / 6
        room.point(LAMPS, (x + 1.08 * math.cos(a), 4.25, 85.5 + 1.08 * math.sin(a)), 15 if DAY else 42, 0.05)
    for p in ABOVE:
        room.point(LAMPS, p, 13 if DAY else 15, 0.16)
    w, y0, ws = LIGHT
    if DAY:
        room.sun(HIGH, SUN, 26.0, 3.0)
        room.area(HIGH, (x, 5.35, Z1 + 0.30), (x, 2.2, 85.0), 1.9, 1.9, 330)
        room.area(SKY, (x, 1.7, Z0 - 0.9), (x, 1.2, Z0 + 4), 2.4, 3.0, 330)
    else:
        room.sun(HIGH, SUN, 9.0, 3.0)
        room.area(HIGH, (x, 5.35, Z1 + 0.30), (x, 2.2, 85.0), 1.9, 1.9, 70)
        room.area(SKY, (x, 1.7, Z0 - 0.9), (x, 1.2, Z0 + 4), 2.4, 3.0, 90)
    # Nothing comes in but by the window and the door.
    window = [(-w, y0), (w, y0), *arc(0, ws, w, 0, 180, 24)]
    wide = [(u * 1.13, y0 - 0.18 + (v - y0) * 1.14) for u, v in window]
    far = [(-7.5, -1), (7.5, -1), (7.5, 9), (-7.5, 9)]
    room.shade(sheet(far, [wide], lambda u, v: (x + u, v, Z1 + 1.32), (0, 0, 1)))
    room.shade(sheet([(-7.5, 3.9), (7.5, 3.9), (7.5, 9), (-7.5, 9)], [wide], lambda u, v: (x + u, v, Z1 + 0.44), (0, 0, 1)))
    hw, sp = DOOR['w'] / 2, DOOR['spring']
    room.shade(sheet([(-7.5, -1), (-hw, -1), (-hw, 0), *arc(0, sp, hw, 180, 0, 24), (hw, 0), (hw, -1), (7.5, -1), (7.5, 9), (-7.5, 9)], [], lambda u, v: (x + u, v, Z0 - 0.10), (0, 0, -1)))
    box_ = [(x - 7.4, -0.9, 0), (x - 7.4, 8.9, 0), (x + 7.4, 8.9, 0), (x + 7.4, -0.9, 0), (x - 7.4, -0.9, 0)]
    room.shade(strip([(a, b, Z0 - 0.10) for a, b, _ in box_], [(a, b, Z1 + 1.32) for a, b, _ in box_], (x, 4, 86)))


fabric()
gallery()
stacks()
for k_, (spot_, yaw_) in enumerate(BAYS):
    cupboard(at(spot_[0], 0, spot_[1], yaw_), k_)
table()
drum()
years()
pegs()
goddess()
urn()
flyer()
signal()
chandelier()
lampstand()
ladder()
stool(CX - 1.0, 86.62, 12)
stool(CX + 1.0, 86.62, -20)
chair(CX - 3.45, 87.45, 128)
litter()
authors()
muse()
lights()
room.spot('flames', LIT)
room.outside = [(x, y, z) for x in (-16.8, -16.0, -15.2) for z in (79.4, 77.2) for y in (1.6, 0.6)]
room.write(FOLDER)
