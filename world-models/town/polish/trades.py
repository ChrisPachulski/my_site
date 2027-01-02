# The trades' own gear in the forecourt: the smith's hearth with its bellows, anvil, trough and tools; the baker's oven and his
# table of loaves; the money-changer's table and strongbox; and the two tavern tables with their stools and games.
#
# Each stands in the frame of the function it takes the place of (props.py) and keeps its anchors, its lights and the heights the
# figures' hands were posed on. Brickwork is laid brick by brick over a core of mortar: one brick and a matrix for each, so soot is
# a matter of which bricks are black. What is by day and what after hours is told by layer; the table under it is one table.
import math

import bmesh
import numpy as np
from mathutils import Vector, noise

import cast_place
import flora
import props
import tkit
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn


# -- small helpers

def size(x, y=None, z=None):
    y, z = x if y is None else y, x if z is None else z
    return np.diag([x, y, z, 1.0])


def rough(x, y=0.0, z=0.0):
    """Smooth random number, -1 to 1, of a place."""
    return noise.noise(Vector((x + 3.7, y + 11.3, z + 5.1)))


def lay(m, layer, by):
    """What a dict of (material, name of a piece) -> [4x4] holds, put by for the model: finished() sets it down."""
    held = m.__dict__.setdefault('held', {})
    for (mat, name), mats in by.items():
        held.setdefault((layer, mat, name), []).extend(mats)


def finished(m):
    """Every piece laid at once, so that each is stored once however many hands put it there."""
    for (layer, mat, name), mats in m.__dict__.pop('held', {}).items():
        shape = piece(name)
        m.add(mat, tkit.scatter(shape, mats if len(mats) > 1 or shape.tris < 60 else mats * 2), layer)      # one alone is laid twice: laid once it would be stored again
    return m


def ring(R, r, n=24, k=8):
    """A hoop of round bar lying flat about the origin."""
    return loft([[((R + r * math.cos(TAU * j / k)) * math.sin(TAU * i / n), r * math.sin(TAU * j / k), (R + r * math.cos(TAU * j / k)) * math.cos(TAU * i / n)) for j in range(k)] for i in range(n)], loop=True)


def hoop(R, y, high=0.035, thick=0.005, n=28):
    """A flat iron band round something R across half its width, about its middle height y."""
    h = high / 2
    return loft([[((R + a) * math.sin(TAU * i / n), y + b, (R + a) * math.cos(TAU * i / n)) for a, b in ((-0.004, -h), (thick, -h), (thick, h), (-0.004, h))] for i in range(n)], loop=True)


def bow(pts, r, n=5, k=6):
    """A bar bent through a few points, smoothly."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]
    path = [0.5 * ((2 * P[i]) + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t * t + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3)
            for i in range(1, len(P) - 2) for t in (j / n for j in range(n))] + [P[-2]]
    rad = r if not isinstance(r, (list, tuple)) else [float(v) for v in np.interp(np.linspace(0, len(r) - 1, len(path)), range(len(r)), r)]
    return tube(path, rad, k)


def sheet(at, spread, seed=0, rings=(0.45, 0.8, 1.0), n=26, ragged=0.35, sink=0.003):
    """A stain, a spill or a dusting: a thin skin with a ragged edge. at(u, v) gives the spot on what it lies on, a little off it, and
    the way out of it there; spread(angle) how far it reaches; its rim goes down into what it lies on."""
    V, L, C = [], [], []
    p, out = at(0.0, 0.0)
    V.append(Vector(p))
    for j, f in enumerate(rings):
        for i in range(n):
            a = TAU * i / n
            d = f * spread(a) * (1 + ragged * f * (1.1 * rough(1.5 * math.cos(a) + seed * 7.1, 1.5 * math.sin(a), seed) + 0.40 * rough(3.4 * math.cos(a), 3.4 * math.sin(a) + seed * 3.3)))
            p, out = at(d * math.cos(a), d * math.sin(a))
            V.append(Vector(p) - Vector(out) * (sink if j == len(rings) - 1 else 0.0))
    for i in range(n):
        k = (i + 1) % n
        L += [0, 1 + i, 1 + k]
        C.append(3)
        for j in range(len(rings) - 1):
            a, b = 1 + j * n, 1 + (j + 1) * n
            L += [a + i, b + i, b + k, a + k]
            C.append(4)
    g = tkit.Geo(np.array([tuple(v) for v in V], dtype=np.float64), np.array(L, dtype=np.int64), np.array(C, dtype=np.int64))
    a, b, c = (Vector(g.V[i]) for i in g.L[:3])
    if (b - a).cross(c - a).dot(Vector(at(0.0, 0.0)[1])) < 0:
        g = tkit.Geo(g.V, *tkit._flip(g.L, g.C))
    return g


def stains(m, layer, mat, spots, M=None):
    """What has been spilt on something flat, each (x, y, z, how far it reaches along x, along z, a number of its own): wine and beer lie
    in a pool with a drop beside it; flour, ash and soot in flecks, thick in the middle and thinning outward."""
    by = {}
    for x, y, z, rx, rz, seed in spots:
        if 'glaze' in mat or mat in ('stone-wax', 'stone-membrane'):
            b = 2.1 * seed
            for A in (shift(x, y, z) @ size(rx, 1.0, rz) @ rot('y', 57 * seed), shift(x + 1.02 * rx * math.sin(b), y - 0.0008, z + 1.02 * rz * math.cos(b)) @ size(0.20 * rx + 0.004, 1.0, 0.20 * rz + 0.004) @ rot('y', 80 * seed)):
                by.setdefault((mat, 'stain-' + 'ab'[seed % 2]), []).append(A)
            continue
        r = tkit.rng(('flecks', seed))
        for _ in range(30):
            a, d = TAU * r.random(), r.random() ** 0.85 * 1.15
            s = (0.013 * (1 - 0.72 * min(1.0, d)) + 0.002) * (0.6 + 0.8 * r.random())
            by.setdefault((mat, 'fleck'), []).append(place(x + d * rx * math.sin(a), y - 0.0005 + 0.002 * r.random(), z + d * rz * math.cos(a), 360 * r.random(), (s, 1.0, s * 0.7)))
    lay(m, layer, by if M is None else {key: [M @ A for A in mats] for key, mats in by.items()})


def bar(by, mat, a, b, r, name='bar'):
    """A round stick from a to b, laid from one piece; 'leg' is thickest at its middle."""
    a, b = Vector(a), Vector(b)
    d = b - a
    x = (d.orthogonal() if abs(d.normalized().y) < 0.999 else Vector((1, 0, 0))).normalized()
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x * r, d, x.cross(d.normalized()) * r, a
    by.setdefault((mat, name), []).append(M)


def slab(by, mat, x0, x1, y0, y1, z0, z1, M=None):
    """A plain bar with square edges, laid from one piece."""
    A = shift((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) @ size(x1 - x0, y1 - y0, z1 - z0)
    by.setdefault((mat, 'box'), []).append(A if M is None else M @ A)


def band(by, mat, R, y, high, M=None):
    """A flat iron hoop round something R across half its width."""
    A = shift(0, y, 0) @ size(R, high, R)
    by.setdefault((mat, 'band'), []).append(A if M is None else M @ A)


def rounded(hx, hz, r, y, cx=0.0, cz=0.0, n=2):
    """A rectangle with round corners, as a ring of points at height y."""
    out = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = (a0 + (90 * k / n if n else 45)) * tkit.RAD
            out.append((cx + sx * (hx - r) + r * math.cos(a), y, cz + sz * (hz - r) + r * math.sin(a)))
    return out


# -- bricks

BRICK = (0.24, 0.054, 0.10)
ROW = 0.063


def brick_shape(w, h, d, c=0.005):
    """A brick by what shows of it: its face about the origin looking along +z, a worn edge round it, and its four sides going in."""
    if d < 0.2:                                                         # in a wall: what is deeper than the mortar is not made
        V = [(sx * (w / 2 - i), sy * (h / 2 - i), z) for z, i in ((-min(d, 0.030), -0.001), (0.0, c)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return tkit.Geo(np.array(V, dtype=np.float64), np.array([4, 5, 6, 7] + [v for i in range(4) for v in (i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i)], dtype=np.int64), np.full(5, 4, dtype=np.int64))
    V = [(sx * (w / 2 - i), sy * (h / 2 - i), z) for z, i in ((-d, 0), (-c, 0), (0.0, c)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    L, C = [8, 9, 10, 11], [4]
    for a in (0, 4):
        for i in range(4):
            j = (i + 1) % 4
            L += [a + i, a + j, a + 4 + j, a + 4 + i]
            C.append(4)
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.array(C, dtype=np.int64))


def plain_brick(w, h, d):
    """The same for where nobody comes near: its face and its sides."""
    V = [(sx * w / 2, sy * h / 2, z) for z in (-d, 0.0) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    L = [4, 5, 6, 7] + [v for i in range(4) for v in (i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(5, 4, dtype=np.int64))


def skin_shape(pts, high=0.0016):
    """A shape painted on a card or a board: its upper side only."""
    area = sum(ax * bz - bx * az for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]))
    return tkit.Geo(np.array([(x, high, z) for x, z in (pts if area < 0 else pts[::-1])], dtype=np.float64), np.arange(len(pts), dtype=np.int64), np.array([len(pts)], dtype=np.int64))


def skin_square(x=1.0, z=1.0):
    return skin_shape([(-x / 2, -z / 2), (-x / 2, z / 2), (x / 2, z / 2), (x / 2, -z / 2)])


def fired(r, soot):
    """Which brick: most are red, some burnt brown, and the more of the fire's smoke has been over a place the blacker."""
    s = soot + 0.34 * (r.random() - 0.5)
    if s > 0.62:
        return 'stone-soot'
    if s > 0.42:
        return 'stone-feather'
    if s > 0.24:
        return 'stone-leather'
    return 'stone-leather' if r.random() < 0.07 else 'stone-clay'


def courses(by, face, span, high, seed, soot=None, skip=None, row=ROW, name='brick', hole=None):
    """Bricks over a wall. face: a 4x4 whose x runs along the wall, y up it and z out of it; span(y): from where to where."""
    r = tkit.rng(('courses', seed))
    row, long_ = (row, 1.0) if name == 'brick' else (row * 1.32, 1.30)
    n = max(1, round(high / row))
    for k in range(n):
        y = high * (k + 0.5) / n
        x0, x1 = span(y)
        x = x0
        first = True
        while x < x1 - 0.02:
            w = (0.125 if first and k % 2 else 0.25) * long_ * (0.94, 1.0, 1.06)[int(3 * r.random())]
            if x1 - x - w < 0.07:
                w = x1 - x
            gap = hole(y) if hole else None
            parts = [(x, x + w)] if not gap or x >= gap[1] or x + w <= gap[0] else [(x, gap[0]), (gap[1], x + w)]
            for c, w_ in (((a + b) / 2, b - a) for a, b in parts if b - a > 0.03):
                if skip and skip(c, y):
                    continue
                chip = 0.005 if r.random() < 0.08 else 0.0
                M = face @ shift(c, y, 0.002 * int(3 * r.random()) - chip) @ size((w_ - 0.009) / BRICK[0], (high / n - 0.009) / BRICK[1], 1.0)
                by.setdefault((fired(r, soot(c, y) if soot else 0.0), name), []).append(M)
            x += w
            first = False


def arch(by, face, r0, wide, spring, n, seed, soot=0.0, deep=0.10, a0=0.0, a1=180.0, crown=0.0):
    """A ring of bricks on edge, close set, their faces out along the face's z."""
    r = tkit.rng(('arch', seed))
    mid = r0 + wide / 2
    name = 'wedge %.4f %.4f %.4f %.2f' % (mid, wide * 0.97, mid * math.radians((a1 - a0) / n) - 0.005, deep)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        M = face @ shift(mid * math.cos(a * tkit.RAD), spring + mid * math.sin(a * tkit.RAD), 0.005 * (r.random() - 0.5)) @ rot('z', a + 0.8 * (r.random() - 0.5))
        by.setdefault((fired(r, soot + crown * max(0.0, math.sin(a * tkit.RAD)) ** 3), name), []).append(M)


def facing(x, y, z, yaw=0.0, lean=0.0):
    """A wall's 4x4: its foot at (x, y, z), looking yaw degrees round from +z, leaning back lean degrees."""
    return place(x, y, z, yaw) @ rot('x', -lean)


# -- pieces laid many times

def loaf(cuts=8, r=0.13, h=0.078, deep=0.020, waist=0.0, seed=0, n=32, off=None):
    """A round loaf scored across: crust swelled between the cuts. off: (from, to) in degrees, a part torn away."""
    rows = [(0.0, 1.0), (0.42, 0.98), (0.74, 0.84), (0.94, 0.50), (1.0, 0.24), (0.93, 0.03)]
    bm = bmesh.new()
    top = bm.verts.new((0, h - deep * (1.0 if cuts else 0.0), 0))
    loops = []
    for f, up in rows[1:]:
        loop = []
        for i in range(n):
            a = TAU * i / n
            groove = 0.0
            if cuts:
                d = abs((a * cuts / TAU + 0.5) % 1.0 - 0.5) * TAU / cuts * f * r                 # metres from the nearest cut
                groove = math.exp(-(d / 0.0085) ** 2)
            lump = 1 + 0.045 * rough(3 * math.cos(a) + seed, 3 * math.sin(a), f * 2 + seed * 5)
            rr = r * f * lump * (1 - 0.05 * groove - (waist if 0.05 < up < 0.2 else 0.0))
            y = h * up * (1 + 0.05 * rough(9 * f * math.cos(a), seed * 3, 9 * f * math.sin(a))) - deep * groove * min(1.0, up * 1.6)
            loop.append(bm.verts.new((rr * math.sin(a), max(0.0, y), rr * math.cos(a))))
        loops.append(loop)
    gone = (lambda i: off and off[0] <= 360.0 * (i + 0.5) / n < off[1])
    for i in range(n):
        if gone(i):
            continue
        bm.faces.new((top, loops[0][i], loops[0][(i + 1) % n]))
        for lo, hi in zip(loops, loops[1:]):
            bm.faces.new((lo[i], hi[i], hi[(i + 1) % n], lo[(i + 1) % n]))
    if not off:
        bm.faces.new(loops[-1])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    return bm


def crumb(r=0.13, h=0.078, under=0.011, n=16, off=None):
    """What is under the crust, a little below it: it shows where the crust was cut, and where a piece is torn out."""
    rows = [(0.0, 1.0), (0.48, 0.975), (0.78, 0.80), (0.965, 0.32), (0.93, 0.06)]
    a0, a1 = (math.radians(off[1]), math.radians(off[0]) + TAU) if off else (0.0, TAU)
    k = n + (1 if off else 0)
    bm = bmesh.new()
    top, foot = bm.verts.new((0, h - under, 0)), bm.verts.new((0, 0.003, 0))
    loops = []
    for f, up in rows[1:]:
        loops.append([bm.verts.new(((r * f - under * 0.55) * math.sin(a), max(0.003, h * up - under * min(1.0, up * 2)), (r * f - under * 0.55) * math.cos(a))) for a in (a0 + (a1 - a0) * i / n for i in range(k))])
    for i in range(n):
        j = (i + 1) % k
        bm.faces.new((top, loops[0][i], loops[0][j]))
        for lo, hi in zip(loops, loops[1:]):
            bm.faces.new((lo[i], hi[i], hi[j], lo[j]))
    if off:                                                            # the torn faces, pulled about
        for i in (0, k - 1):
            line = [top, *[l[i] for l in loops], foot]
            c = bm.verts.new(sum((v.co for v in line), Vector()) / len(line) + Vector((0.004, 0.004, -0.003)))
            for a, b in zip(line, line[1:] + line[:1]):
                bm.faces.new((a, b, c))
    return bm


def long_loaf(L=0.36, r=0.042, slashes=5, deep=0.012, seed=0, n=10, k=17):
    """A long loaf with slanting slashes in its top."""
    rings = []
    for i in range(k + 1):
        t = i / k
        x = (t - 0.5) * L
        f = max(0.05, (1 - abs(2 * t - 1) ** 3.2) ** 0.55) * (1 + 0.05 * rough(x * 14, seed))
        row = []
        for j in range(n):
            a = TAU * j / n
            y, z = r * f * 0.86 * math.cos(a), r * f * math.sin(a)
            d = abs(((x - 0.9 * z) / L * (slashes + 1)) % 1.0 - 0.5) * L / (slashes + 1)
            g = math.exp(-(d / 0.007) ** 2) * max(0.0, math.cos(a)) ** 0.5 * (1 if abs(x) < L * 0.42 else 0)
            row.append((x, max(0.0, y - deep * g + r * 0.62), z))
        rings.append(row)
    return loft(rings)


def coal(seed):
    b = ball(1.0, (0, 0, 0), 1, (1.0, 0.72, 0.86))
    flora.rough(b, 0.55, 1.4, seed)
    return b


def log(seed, L=0.42, r=0.055):
    """A billet of firewood, split down the middle, its bark left on: (wood, bark)."""
    rr = tkit.rng(('log', seed))
    n = 5
    arc = [(r * (0.95 + 0.12 * rr.random()) * math.cos(math.pi * i / (n - 1)), r * (0.95 + 0.12 * rr.random()) * math.sin(math.pi * i / (n - 1))) for i in range(n)]
    wood = prism([(x * 0.93, y * 0.93) for x, y in arc] + [(0.0, -0.006)], 0, L, 'z')
    skin = prism(arc + [(x * 0.90, y * 0.90) for x, y in arc[::-1]], 0.006, L - 0.006, 'z')
    return wood, skin


def coin(n=11):
    """A struck coin: its edge, its raised rim and the device on it. Nobody sees its under side."""
    return lathe([(0.030, 0), (0.030, 0.0078), (0.0250, 0.0085), (0.0230, 0.0070), (0, 0.0086)], n)


def heaped():
    return lathe([(0.030, 0), (0.030, 0.0075), (0, 0.0086)], 12)


def stacked():
    """A coin with another on it."""
    return lathe([(0.030, 0), (0.030, 0.0078), (0.0240, 0.0085)], 11)


def link(n=8):
    """One link of a chain, long in y."""
    bar = [(0.15, -0.10), (-0.02, 0.16), (-0.15, -0.10)]
    turns = [(math.sin(TAU * (i + 0.5) / n), math.cos(TAU * (i + 0.5) / n)) for i in range(n)]
    return loft([[((0.42 + a) * s, (0.42 + a) * c * 1.2 + (0.25 if c > 0 else -0.25), b) for a, b in bar] for s, c in turns], loop=True)


def dome(r=1.0, h=0.55, n=6):
    return lathe([(r, 0), (r * 0.68, h * 0.72), (0, h)], n)


def card():
    return block(-0.031, 0.031, 0, 0.0016, -0.046, 0.046, bevel=0)


def die():
    return block(-0.5, 0.5, 0, 1, -0.5, 0.5, bevel=0.10)


def counter():
    return lathe([(0, 0), (0.92, 0), (1.0, 0.18), (0.85, 0.50), (0, 0.72)], 10)


def tuft():
    """A grain, a crumb, a flake: a small broken lump."""
    return flora.rough(lathe([(0, -0.1), (1.0, 0.4), (0, 1.0)], 4), 0.4, 1.1, 4)


PIECES = {
    'brick': lambda: brick_shape(*BRICK), 'deep-brick': lambda: brick_shape(BRICK[0], BRICK[1], 0.42), 'block': lambda: brick_shape(1.0, 0.27, 0.14, 0.014),
    'loaf-8': lambda: loaf(8, waist=0.05), 'crumb-8': lambda: crumb(), 'loaf-4': lambda: loaf(4, 0.12, 0.088, 0.026, seed=3), 'crumb-4': lambda: crumb(0.12, 0.088, 0.013),
    'loaf-torn': lambda: loaf(8, 0.13, 0.080, waist=0.05, seed=5, off=(90, 180)), 'crumb-torn': lambda: crumb(0.13, 0.080, 0.007, off=(90, 180)),
    'long': lambda: long_loaf(), 'long-in': lambda: long_loaf(0.342, 0.0350, 0, 0, 0, 6, 6),
    'roll': lambda: loaf(2, 0.045, 0.040, 0.010, seed=8, n=12),
    'coal-a': lambda: coal(1), 'coal-b': lambda: coal(5), 'coal-c': lambda: coal(9),
    'wood-a': lambda: log(1)[0], 'bark-a': lambda: log(1)[1], 'wood-b': lambda: log(4)[0], 'bark-b': lambda: log(4)[1],
    'coin': coin, 'heaped': heaped, 'stacked': stacked, 'link': link, 'stud': dome, 'dome': lambda: dome(1.0, 0.8, 12), 'card': card, 'die': die, 'counter': counter, 'tuft': tuft,
    'far-brick': lambda: plain_brick(*BRICK),
    'square': lambda: skin_square(), 'back': lambda: skin_square(0.054, 0.084), 'lozenge': lambda: skin_shape([(0, -1), (1, 0), (0, 1), (-1, 0)]), 'pip': lambda: skin_shape([(math.sin(TAU * i / 10), math.cos(TAU * i / 10)) for i in range(10)]),
    'stroke': lambda: skin_square(1.0, 0.0032), 'rod': lambda: tube([(0, 0, -0.5), (0, 0, 0.5)], 1.0, 6), 'nut': lambda: lathe([(0, -1.0), (0.72, -0.70), (0.95, 0.0), (0.62, 0.78), (0, 1.12)], 9),
    'thrum': lambda: loft([[(0.0045 * f * math.sin(TAU * i / 5), y, 0.0040 * f * math.cos(TAU * i / 5)) for i in range(3)] for f, y in ((0.9, 0.0), (1.4, -0.030))]),
    'stain-a': lambda: sheet(lambda u, v: ((u, 0.0, v), (0, 1, 0)), lambda a: 1.0, 4, (0.8, 1.0), 18, 0.30, 0.004), 'stain-b': lambda: sheet(lambda u, v: ((u, 0.0, v), (0, 1, 0)), lambda a: 1.0, 9, (0.8, 1.0), 18, 0.36, 0.004),
    'fleck': lambda: skin_shape([(1.0, 0.1), (0.35, 0.85), (-0.75, 0.6), (-0.9, -0.45), (0.3, -0.9)], 0.0014), 'bar': lambda: lathe([(0, 0), (1, 0), (1, 1), (0, 1)], 10), 'leg': lambda: lathe([(0, 0), (0.70, 0), (1.0, 0.45), (0.82, 1), (0, 1)], 10), 'box': lambda: block(-0.5, 0.5, -0.5, 0.5, -0.5, 0.5, bevel=0), 'band': lambda: lathe([(0.994, -0.5), (1.03, -0.5), (1.03, 0.5), (0.994, 0.5)], 22), 'rim': lambda: hoop(1.0, 0, 1.0, 0.030, 26),
    'hook': lambda: bow([(0, 0, 0), (0, -0.010, 0.045), (0, 0.017, 0.065)], 0.0065, 2, 5), 'tongs': lambda: tongs(), 'head-cross': lambda: head('cross'), 'head-ball': lambda: head('ball'), 'head-sledge': lambda: head('sledge'), 'mould': lambda: mould(),
    'goblet': lambda: lathe(GOBLET, 20), 'dish': lambda: lathe([(0, 0.05), (0.42, 0.0), (0.48, 0.05), (0.93, 0.21), (1.0, 0.27), (0.94, 0.27), (0.46, 0.11), (0, 0.09)], 22), 'weave': lambda: withy(), 'stake': lambda: lathe([(1, 0), (1, 1)], 4), 'inside': lambda: lathe([(0.96, 0), (1.12, 0.5), (1.095, 1.05)], 18),
    'sack': lambda: flora.rough(lathe([(0.150, -0.015), (0.178, 0.05), (0.182, 0.15), (0.165, 0.27), (0.150, 0.330), (0.171, 0.345), (0.172, 0.366), (0.157, 0.370), (0.138, 0.318)], 24), 0.030, 5.5, 9),
    'shoe': lambda: loft([[((0.062 + a) * math.sin(t), -0.066 + (0.078 + a) * math.cos(t), z) for a, z in ((-0.011, 0), (0.011, 0), (0.011, 0.007), (-0.011, 0.007))] for t in np.linspace(-2.55, 2.55, 12)]),
    'beaker': lambda: lathe([(0, 0), (0.030, 0), (0.032, 0.012), (0.050, 0.045), (0.055, 0.108), (0.052, 0.112), (0.046, 0.045), (0, 0.024)], 20), 'weight': lambda: lathe([(0, 0), (0.0185, 0), (0.0200, 0.003), (0.0200, 0.015), (0.0185, 0.018), (0, 0.018)], 11), 'eye': lambda: ring(1.0, 0.22, 12, 5),
    'seat': lambda: lathe([(0, 0), (0.150, 0), (0.178, 0.011), (0.187, 0.027), (0.184, 0.041), (0.172, 0.045), (0, 0.034)], 18), 'square-seat': lambda: tkit.dice(block(-0.175, 0.175, 0, 0.040, -0.165, 0.165, bevel=0.010), 0.18),
    'rush': lambda: loft([[((1 + 0.055 * a) * sx, 0.012 * b, (1 + 0.055 * a) * sz) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))] for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], loop=True),
    'mug': lambda: mug(), 'grip': lambda: bow([(0.050, 0.108, 0), (0.090, 0.108, 0), (0.100, 0.070, 0), (0.086, 0.034, 0), (0.050, 0.030, 0)], [0.009, 0.0095, 0.010, 0.0095, 0.008], 2, 7), 'ear': lambda: geo_ear(),
    'bead': lambda: lathe([(0.45, -0.8), (1.0, 0), (0.45, 0.8)], 10),
}
_made = {}


def wedge(mid, wide, thick, deep):
    """A brick cut to go round an arch: thicker at its outer end."""
    g = brick_shape(wide, thick, deep)
    g.V[:, 1] *= (mid + g.V[:, 0]) / mid
    return g


def holds(g):
    """How much a closed shape holds: less than nothing when its faces look inward."""
    v, start = 0.0, 0
    for c in g.C:
        f = g.V[g.L[start:start + c]]
        start += c
        v += sum(float(np.dot(f[0], np.cross(f[k], f[k + 1]))) for k in range(1, c - 1))
    return v


def piece(name):
    if name not in _made:
        g = wedge(*map(float, name.split()[1:])) if name.startswith('wedge') else geo(PIECES[name]())
        _made[name] = g if (holds(g) >= 0) != (name == 'inside') else tkit.Geo(g.V, *tkit._flip(g.L, g.C))      # a deep fold can fool the kit into turning a shape inside out
    return _made[name]


def loaves(by, M, kind):
    """A loaf and the crumb inside it, at M."""
    crust, inside = {'8': ('loaf-8', 'crumb-8'), '4': ('loaf-4', 'crumb-4'), 'torn': ('loaf-torn', 'crumb-torn'), 'long': ('long', 'long-in')}[kind]
    by.setdefault(('stone-bread', crust), []).append(M)
    by.setdefault(('stone-cheese', inside), []).append(M @ (shift(0, 0.0025, 0) if kind == 'long' else np.eye(4)))


def crumbs(by, mat, x, y, z, wide, count, seed, big=0.006, deep=None):
    r = tkit.rng(('crumbs', seed))
    for _ in range(count):
        a, d = TAU * r.random(), wide * r.random() ** 0.7
        by.setdefault((mat, 'tuft'), []).append(place(x + d * math.sin(a), y, z + (deep or wide) / wide * d * math.cos(a), 360 * r.random(), big * (0.5 + 0.9 * r.random())))


def studs(by, pts, out, r=0.008, mat='stone-iron'):
    """Round-headed nails at pts, their heads along out."""
    M = flora.outward((0, 0, 0), out, 1.0, 0.3)
    for p in pts:
        by.setdefault((mat, 'stud'), []).append(shift(*p) @ M @ size(r))


def chain(by, a, b, step=0.034, sag=0.0, mat='stone-iron'):
    """Links from a to b, every other one turned."""
    a, b = Vector(a), Vector(b)
    n = max(2, round((b - a).length / step))
    at = [a.lerp(b, i / n) - Vector((0, sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]
    for i, (p, q) in enumerate(zip(at, at[1:])):
        d = q - p
        by.setdefault((mat, 'link'), []).append(flora.outward(tuple((p + q) / 2), d, d.length * 0.80, 1.57 * (i % 2)))


def tongs(L=0.55, open_=0.03):
    """A smith's tongs, hanging by their reins from the origin, jaws down."""
    arms = [bow([(s * 0.030, 0, 0), (s * 0.026, -L * 0.45, 0), (-s * 0.004, -L * 0.74, s * 0.004), (-s * open_, -L * 0.87, 0), (-s * 0.008, -L, 0)], [0.0055, 0.0055, 0.009, 0.007, 0.006], 2, 4) for s in (-1, 1)]
    return join(*arms, move(turn(cylinder(0.011, 0.026, (0, 0, 0), 8, 0.002), 'x', 90), 0, -L * 0.74, 0))


GOBLET = [(0, 0), (0.046, 0), (0.049, 0.006), (0.016, 0.020), (0.010, 0.045), (0.017, 0.056), (0.012, 0.070), (0.050, 0.110), (0.057, 0.185), (0.052, 0.185), (0.042, 0.116), (0, 0.098)]
LAMP = [(0, 0.0), (0.030, 0.0), (0.026, 0.008), (0.046, 0.022), (0.051, 0.034), (0.034, 0.047), (0.020, 0.044), (0, 0.042)]      # an oil lamp's bowl: a foot, a belly, the hole it is filled by


def head(kind):
    """A hammer's head about the end of its haft."""
    if kind == 'cross':
        g = loft([rounded(0.021, 0.021, 0.006, z, n=1) for z in (-0.055, 0.0)] + [rounded(0.023, 0.018, 0.006, 0.03, n=1), rounded(0.023, 0.004, 0.002, 0.068, n=1)])
    elif kind == 'ball':
        g = join(loft([rounded(0.019, 0.019, 0.007, z, n=1) for z in (-0.05, 0.022)]), ball(0.021, (0, 0.034, 0), 1))
    else:
        g = loft([rounded(0.030, 0.030, 0.008, z, n=1) for z in (-0.075, 0.075)])
    return move(turn(g, 'x', 90), 0, -0.012, 0)


def hammer(by, M, kind, L):
    """A hammer laid at M, its haft down from there."""
    by.setdefault(('stone-wood-worn', 'leg'), []).append(M @ shift(0, -L, 0) @ size(0.0125, L + 0.01, 0.0125))
    by.setdefault(('stone-iron', 'head-' + kind), []).append(M)


def mould():
    """Half a mould: a block with the upper half of a lamp sunk in its face, its nose, and the way the metal was poured in."""
    half = block(-0.076, 0.076, 0, 0.070, -0.088, 0.088, bevel=0.007)
    for sunk in (ball(0.046, (0, 0.070, 0.018), 2, (1, 0.72, 1)), tube([(0, 0.071, 0.0), (0, 0.071, -0.052)], [0.023, 0.015], 9), tube([(0, 0.071, 0.045), (0, 0.071, 0.10)], [0.007, 0.012], 7)):
        half = tkit.carve(half, sunk)                                     # one at a time: shapes that cross each other cut nothing out, or everything
    return half


def cast_lamp():
    """What comes out of it: an oil lamp of one nose toward +x, its ring behind."""
    return join(lathe(LAMP, 12), tube([(0.036, 0.030, 0), (0.072, 0.034, 0), (0.092, 0.041, 0)], [0.019, 0.013, 0.014], 7), tube([(-0.062 - 0.019 * math.cos(a), 0.036 + 0.019 * math.sin(a), 0) for a in np.linspace(-2.6, 2.6, 7)], 0.005, 4))


# -- the forge

def anvil():
    """The iron (face at 0.84, its feet at 0.55) and the bright strip worn on its face, about its own middle."""
    r = 0.022
    rings = [rounded(0.155, 0.125, 0.03, 0.55), rounded(0.155, 0.125, 0.03, 0.578), rounded(0.115, 0.085, 0.03, 0.605), rounded(0.088, 0.058, 0.025, 0.64), rounded(0.085, 0.055, 0.025, 0.675),
             rounded(0.112, 0.060, r, 0.705, 0.012), rounded(0.185, 0.066, r, 0.735, 0.028), rounded(0.238, 0.070, 0.016, 0.757, 0.036), rounded(0.240, 0.071, 0.014, 0.832, 0.036), rounded(0.235, 0.066, 0.012, 0.8385, 0.036)]
    body = loft(rings)
    step = block(-0.262, -0.19, 0.752, 0.822, -0.062, 0.062, bevel=0.006)
    horn = []
    for i in range(7):                                                  # round, thick where it leaves the block, its top level and its point a little up
        t = i / 6
        R = 0.058 * math.sqrt(max(0.0, 1 - t ** 1.7)) + 0.006
        horn.append([(-0.255 - 0.235 * t, 0.822 - R + 0.006 * t + R * math.cos(TAU * j / 12), R * 1.02 * math.sin(TAU * j / 12)) for j in range(12)])
    bright = join(loft([rounded(0.226, 0.058, 0.012, 0.8375, 0.036), rounded(0.222, 0.054, 0.010, 0.8402, 0.036)]),
                  loft([[(x, 0.8215 + 0.0035 * w, 0.020 * s * f) for s, w in ((-1, 0), (-0.5, 0.9), (0.5, 0.9), (1, 0))] for x, f in ((-0.262, 1.6), (-0.36, 1.4), (-0.44, 0.9))]))
    hole = join(block(0.205, 0.227, 0.8395, 0.8415, -0.011, 0.011, bevel=0), move(cylinder(0.008, 0.002, (0, 0, 0), 10, 0), 0.232, 0.8405, 0.036))
    return join(body, step, loft(horn)), bright, hole


# The pole over the bellows, from its tip: how far along it is, and how thick there. A hand of 140 mm goes round 36 mm and not round 52, so it is worn so far
# where the boy has it (219 mm from the tip, at both ends of the pull) and where the mouse has it after hours (101 mm).
POLE = ((2.93, 1.244, -0.4), (1.5, 1.5, -0.4))
WORN = (0.045, 0.295)
HOLD, WHOLE, TAPER = 0.018, 0.026, 0.080


def pole(sides=14):
    """The pole, and the worn part of it, darker: the two share their edge, which is no straight line but goes in and out over the taper."""
    a, b = (np.array(p) for p in POLE)
    long = float(np.linalg.norm(b - a))
    d = (b - a) / long
    n = np.cross(d, [0.0, 0.0, 1.0])
    e = np.cross(d, n)
    first, last = WORN
    steps = [(0.0, 0.019), (0.006, 0.025), (0.018, WHOLE), (0.032, 0.022), (first, HOLD), ((first + last) / 2, HOLD * 0.985)]
    steps += [(last + TAPER * t, HOLD + (WHOLE - HOLD) * t * t * (3 - 2 * t)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)] + [(long, WHOLE)]
    V = np.array([a + d * s + r * (n * math.cos(TAU * k / sides) + e * math.sin(TAU * k / sides)) for s, r in steps for k in range(sides)])
    faces = {'stone-wood-worn': [], 'stone-wood-handled': []}
    for i, ((s, _), (t, _)) in enumerate(zip(steps, steps[1:])):
        for k in range(sides):
            reach = last + TAPER * (0.45 + 0.55 * rough(4.0 * math.cos(TAU * k / sides), 4.0 * math.sin(TAU * k / sides)))      # how far up the dark goes on this side of it
            faces['stone-wood-handled' if (s + t) / 2 < reach else 'stone-wood-worn'].append([i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k])
    faces['stone-wood-handled'].append(list(range(sides))[::-1])
    faces['stone-wood-worn'].append([len(V) - sides + k for k in range(sides)])
    out = {}
    for mat, some in faces.items():
        used, at = np.unique(np.concatenate(some), return_inverse=True)
        out[mat] = tkit.Geo(V[used], at.astype(np.int64), np.array([len(f) for f in some], dtype=np.int64))
    return out


def bellows(m):
    """Two boards and a skin of leather in folds between them, its nose in the hearth's side and its handle under the pole."""
    n = 10
    outline = [(1.60 + 1.16 * t, float(np.interp(t, (0, 0.10, 0.25, 0.42, 0.60, 0.76, 0.88, 0.95, 1.0), (0.055, 0.075, 0.125, 0.195, 0.250, 0.275, 0.255, 0.200, 0.070)))) for t in (i / (n - 1) for i in range(n))]      # half of it, from the nose round to the handle's end
    edge = [(x, w) for x, w in outline] + [(x, -w) for x, w in outline[::-1]]

    def at(x, w, h):                                                    # h: 0 on the under board, 1 on the upper; they part from the nose
        t = (x - 1.60) / 1.16
        return x, 0.845 - 0.10 * t + h * (0.085 + 0.27 * t), -0.4 + w
    for h, thick in ((0.0, -0.026), (1.0, 0.026)):
        ring_ = [at(x, w, h) for x, w in edge]
        m.add('stone-wood-worn', loft([[(x, y, z) for x, y, z in ring_], [(x, y + thick * 0.75, z) for x, y, z in ring_], [(2.18 + (x - 2.18) * 0.985, y + thick, -0.4 + (z + 0.4) * 0.965) for x, y, z in ring_]]))
        m.add('stone-timber-dark', [geo(block(-0.03, 0.03, 0, 0.018, -0.225, 0.225, bevel=0.004)).xf(shift(*at(x, 0, h)) @ shift(0, thick if thick > 0 else thick - 0.018, 0) @ rot('z', 9 if h else -5)) for x in (2.02, 2.42)])
    folds = [(0.0, 0.99), (0.14, 0.80), (0.29, 1.0), (0.43, 0.78), (0.57, 1.0), (0.71, 0.80), (0.86, 1.0), (1.0, 0.985)]
    m.add('stone-leather', loft([[at(2.10 + (x - 2.10) * (0.94 + 0.055 * f), w * f, h) for x, w in edge] for h, f in folds], caps=False))
    m.add('stone-iron', bow([(1.62, 0.895, -0.4), (1.45, 0.915, -0.4), (1.25, 0.93, -0.4), (1.02, 0.94, -0.42)], [0.052, 0.040, 0.031, 0.029], 2, 10))
    by = {}
    nails = [at(x, w * 0.992, h) for h in (0.0, 1.0) for x, w in edge[1:-1:1]]
    for x, y, z in nails:
        s = 1 if z > -0.4 else -1
        by.setdefault(('stone-bronze', 'stud'), []).append(shift(x, y + (0.010 if y > 0.9 else -0.010), z) @ rot('x', 90 * s) @ size(0.0085))
    for h in (0.0, 1.0):
        p = at(2.72, 0, h)
        bar(by, 'stone-timber', p, (p[0] + 0.24, p[1] + 0.035, p[2]), 0.024)
    chain(by, (2.55, 1.306, -0.4), at(2.55, 0, 1.0), sag=0.0)
    for mat, part in pole().items():
        m.add(mat, part)
    by.setdefault(('stone-iron', 'eye'), []).extend([shift(1.64, 1.478, -0.4) @ rot('z', 80) @ size(0.034), shift(2.55, 1.311, -0.4) @ rot('z', 80) @ size(0.031)])
    lay(m, 'shell', by)
    # what it lies on, and what the pole hangs from
    m.add('stone-timber', [block(1.60, 1.68, 0, 1.53, z - 0.04, z + 0.04, bevel=0.008) for z in (-0.80, 0.0)] + [block(2.48, 2.55, 0, 0.72, z - 0.035, z + 0.035, bevel=0.008) for z in (-0.72, -0.08)]
          + [block(1.60, 2.55, 0.32, 0.38, z - 0.025, z + 0.025, bevel=0.006) for z in (-0.74, -0.06)] + [block(2.475, 2.555, 0.675, 0.735, -0.78, -0.02, bevel=0.008), block(1.61, 1.67, 0.745, 0.80, -0.80, 0.0, bevel=0.006),
             block(1.585, 1.695, 1.50, 1.575, -0.86, 0.06, bevel=0.012)])


def rack(m):
    """What hangs on the wall behind the bellows, and what stands on the shelf over it."""
    m.add('stone-timber', [block(1.42, 2.80, 1.60, 1.70, -1.30, -1.265, bevel=0.008), block(1.50, 2.72, 1.93, 1.965, -1.30, -1.10, bevel=0.008)] + [prism([(-1.29, 1.74), (-1.29, 1.93), (-1.12, 1.93)], x - 0.02, x + 0.02, 'x') for x in (1.62, 2.60)])
    by = {}
    x = 1.52
    r = tkit.rng('rack')
    for kind, L in (('tongs', 0.95), ('cross', 0.34), ('tongs', 1.20), ('chain', 0), ('ball', 0.31), ('tongs', 0.72), ('shoes', 0), ('tongs', 0.84), ('sledge', 0.55)):
        by.setdefault(('stone-iron', 'hook'), []).append(shift(x, 1.655, -1.27))
        M = shift(x, 1.655, -1.222) @ rot('z', 6 * (r.random() - 0.5))
        if kind == 'tongs':
            by.setdefault(('stone-iron', 'tongs'), []).append(M @ rot('y', 30 * (r.random() - 0.5)) @ size(0.9 + 0.5 * r.random(), L, 1))
        elif kind == 'chain':
            chain(by, (x, 1.655, -1.215), (x + 0.02, 1.08, -1.23), 0.050)
        elif kind == 'shoes':
            for k in range(3):                                          # one of them bright from the file
                by.setdefault(('stone-fish' if k == 2 else 'stone-iron', 'shoe'), []).append(M @ shift(0, 0.006, 0.006 + 0.010 * k) @ rot('z', 9 * (k - 1)))
        else:
            hammer(by, M @ shift(0, 0.02, 0.012), kind, L)
        x += 0.150
    for k in range(3):
        by.setdefault(('stone-ash', 'mould'), []).append(place(2.10 + 0.17 * k, 1.965 + (0.07 if k == 1 else 0.0), -1.20, 180 + 14 * k))
    m.add('stone-bronze', geo(cast_lamp()).at(1.70, 1.965, -1.19, 160, 1.15))
    m.add('stone-clay', geo(lathe([(0, 0), (0.045, 0), (0.072, 0.115), (0.064, 0.115), (0.060, 0.100), (0.0, 0.098)], 16)).at(1.88, 1.965, -1.19))
    lay(m, 'shell', by)


def moulds(m, by, y):
    """A mould of two halves lying open, the lamp that came out of it, and beside it the metal gone into another shape."""
    for x, z, yaw in ((-0.70, 0.13, 18), (-0.50, 0.21, -14)):
        by.setdefault(('stone-ash', 'mould'), []).append(place(x, y, z, yaw))
    m.add('stone-bronze', geo(cast_lamp()).at(-0.33, y, 0.17, 35, 1.15))
    m.add('stone-gold', geo(piece('goblet')).at(-0.20, y, 0.27, 0, 0.72))      # the same metal, a cup now


def helmet():
    """A legionary's helmet about its own rim: the skull with its neck-guard and cheek pieces, and the horsehair that stands along it. Without those two it is a bell to whoever passes."""
    n = 20
    skull = [(0.122, -0.004), (0.113, 0.03), (0.110, 0.08), (0.088, 0.132), (0.045, 0.166), (0.003, 0.176)]
    back = lambda i, k: 0.045 * max(0.0, -math.cos(TAU * i / n)) ** 2 if k == 0 else 0.0
    cap = loft([[(r * 0.90 * math.sin(TAU * i / n), y - 0.3 * back(i, k), (r * 1.08 + back(i, k)) * math.cos(TAU * i / n)) for i in range(n)] for k, (r, y) in enumerate(skull)])
    crest = loft([[(s * 0.011, r * math.sin(t) + 0.004, r * 1.02 * math.cos(t)) for s, r in ((-1, 0.10), (-1, 0.150 + 0.110 * math.sin(t) ** 2), (1, 0.150 + 0.110 * math.sin(t) ** 2), (1, 0.10))] for t in np.linspace(0.35, 2.80, 11)])
    cheeks = [prism([(0.020, 0.012), (0.088, 0.012), (0.078, -0.070), (0.050, -0.112), (0.028, -0.080)][::-1], s * 0.112 - 0.003, s * 0.112 + 0.003, 'x') for s in (-1, 1)]
    return join(cap, *cheeks), crest


def forge():
    """The smith's hearth, the fire's mouth toward +z: a brick hearth with an ash pit under it, a brick hood bound in iron, a stack to
    the eaves, the bellows and the rack of tools at its right hand, the anvil before it and the trough at its left."""
    m = tkit.Model('forge')
    by = {}
    BACK, FRONT, W = -1.20, 0.30, 1.10
    c = 0.012                                                           # how far the bricks stand off the mortar
    # the hearth, with its pit
    pit = tkit.arch_cutter(0.74, 0.30, -0.62, 0.5, 14, 0.20, -0.02, -0.1)
    m.add('stone-tufa', tkit.carve(block(-W + c, W - c, 0, 0.82, BACK, FRONT - c, bevel=0), pit))
    m.add('stone-soot', [geo(lining(0.74, 0.30, 0.20, -0.60, 0.262)).xf(shift(-0.02, 0, 0)), block(-0.38, 0.34, 0, 0.5, -0.615, -0.60, bevel=0)])
    front = facing(0, 0, FRONT)
    into = lambda y: (-0.02 - 0.488, -0.02 + 0.488) if y < 0.30 else (lambda f: (-0.02 - f, -0.02 + f))(0.495 * math.sqrt(max(0.0, 1 - ((y - 0.32) / 0.325) ** 2))) if y < 0.64 else None
    courses(by, front, lambda y: (-W, W), 0.80, 'hearth', lambda x, y: 0.55 * max(0.0, 1 - math.hypot(x + 0.02, (y - 0.62) * 1.6) / 0.55) + 0.12 * max(0.0, 1 - y / 0.2), hole=into)
    r = tkit.rng('pit-arch')
    for i in range(17):                                                 # the flat arch over the pit
        a = math.pi * (i + 0.5) / 17
        x, y = 0.43 * math.cos(a), 0.30 + 0.255 * math.sin(a)
        t = math.degrees(math.atan2(math.sin(a) / 0.255, math.cos(a) / 0.43))
        by.setdefault((fired(r, 0.42), 'wedge 0.38 0.115 0.0585 0.42'), []).append(front @ shift(x - 0.02, y, 0.004) @ rot('z', t))
    for sx in (-1, 1):
        for k in range(5):
            by.setdefault((fired(r, 0.30), 'deep-brick'), []).append(front @ shift(-0.02 + sx * 0.43, 0.034 + 0.060 * k, 0.003) @ size(0.115 / BRICK[0], 0.052 / BRICK[1], 1))
        courses(by, facing(sx * W, 0, (BACK + FRONT) / 2, 90 * sx), lambda y: (-(FRONT - BACK) / 2, (FRONT - BACK) / 2), 0.80, 'side%d' % sx, name='far-brick')
    for k, (x, w) in enumerate(((-0.95, 0.38), (-0.655, 0.19), (0.62, 0.22), (0.925, 0.37))):      # a course of stone at its foot, and what is swept against it
        by.setdefault(('stone-tufa', 'block'), []).append(shift(x, 0.047, FRONT + 0.030 + 0.006 * (k % 2)) @ size(w, 0.094 / 0.27, 1))
    for sx in (-1, 1):
        for k, (z, w) in enumerate(((0.09, 0.44), (-0.36, 0.44), (-0.80, 0.42))):
            by.setdefault(('stone-tufa', 'block'), []).append(facing(sx * (W + 0.030 + 0.006 * (k % 2)), 0.047, z, 90 * sx) @ size(w, 0.094 / 0.27, 1))
    stains(m, 'shell', 'stone-soot', ((-0.75, 0.004, 0.36, 0.42, 0.07, 41), (0.70, 0.004, 0.37, 0.45, 0.08, 42), (-1.19, 0.004, -0.25, 0.07, 0.50, 43), (0.0, 0.004, 0.42, 0.40, 0.14, 44)))
    stains(m, 'shell', 'stone-ash', ((-0.60, 0.005, 0.38, 0.34, 0.08, 45), (0.55, 0.005, 0.40, 0.36, 0.09, 46)))
    crumbs(by, 'stone-soot', -0.1, 0.0, 0.39, 0.95, 27, 'foot', 0.013, 0.09)
    # the slab along its top, in three stones, an iron strap round its edge
    for k, (x0, x1) in enumerate(((-1.20, -0.42), (-0.414, 0.35), (0.356, 1.20))):
        m.add('stone-travertine', tkit.dice(block(x0, x1, 0.80 + 0.002 * k, 0.90 - 0.002 * (k % 2), BACK, 0.40, bevel=0.014), 0.42))
    slab(by, 'stone-iron', -1.212, 1.212, 0.830, 0.866, 0.396, 0.410)
    for sx in (-1, 1):
        slab(by, 'stone-iron', sx * 1.204 - 0.007, sx * 1.204 + 0.007, 0.830, 0.866, BACK, 0.408)
    studs(by, [(-1.1 + 0.2 * k, 0.848, 0.410) for k in range(12)], (0, 0, 1), 0.012)
    # the cheeks and the back of the fire, smoked black inside
    m.add('stone-tufa', [block(sx * 0.975 - 0.112, sx * 0.975 + 0.112, 0.88, 1.92, BACK, FRONT - c, bevel=0) for sx in (-1, 1)] + [block(-1.0, 1.0, 0.88, 1.92, BACK, -0.86, bevel=0)])
    for sx in (-1, 1):
        a, b = (0.85, 1.10) if sx > 0 else (-1.10, -0.85)
        courses(by, facing(0, 0.90, FRONT), lambda y: (a, b), 1.0, 'cheek%d' % sx, lambda x, y: 0.55 * max(0.0, (1.02 - abs(x)) / 0.17) * (0.35 + 0.65 * y))
        courses(by, facing(sx * W, 0.90, (BACK + FRONT) / 2, 90 * sx), lambda y: (-(FRONT - BACK) / 2, (FRONT - BACK) / 2), 1.0, 'outer%d' % sx, skip=(lambda x, y: math.hypot(x + 0.03, y - 0.04) < 0.09) if sx > 0 else None, name='far-brick')
        courses(by, facing(sx * 0.85, 0.90, (-0.86 + FRONT) / 2, -90 * sx), lambda y: (-0.58, 0.58), 1.0, 'inner%d' % sx, lambda x, y: 0.50 + 0.3 * y, name='far-brick')
    courses(by, facing(0, 0.90, -0.85), lambda y: (-0.85, 0.85), 1.0, 'fireback', lambda x, y: 0.62 - 0.25 * max(0.0, 1 - math.hypot(x / 0.5, y / 0.35)) + 0.2 * y, name='far-brick')
    m.add('stone-soot', block(-0.86, 0.86, 1.86, 1.93, -0.86, 0.29, bevel=0))                    # the dark up under the hood
    # the bed: a lip of brick round it, embers in a heap, charcoal banked at its edges, ash raked to the front
    bed = [(0.0, 0.10), (0.20, 0.092), (0.36, 0.062), (0.47, 0.022), (0.52, 0.0)]
    m.add('lit-fire', geo(loft([[(1.08 * R * (1 + 0.1 * rough(4 * math.sin(a), 4 * math.cos(a), R * 5)) * math.sin(a), y, 0.70 * R * math.cos(a)) for a in (TAU * i / 16 for i in range(16))] for R, y in bed[::-1]] + [[(0.01 * math.sin(TAU * i / 16), 0.10, 0.01 * math.cos(TAU * i / 16)) for i in range(16)]])).xf(shift(0, 0.90, -0.34)))
    r = tkit.rng('coals')
    for k in range(230):
        a, d = TAU * r.random(), r.random() ** 0.55
        x, z = 0.60 * d * math.sin(a), -0.34 + 0.40 * d * math.cos(a)
        y = 0.90 + 0.105 * max(0.0, 1 - d * d) + 0.012
        dead = r.random() < 0.20 + 0.95 * max(0.0, d - 0.45) / 0.45
        big = (0.024 + 0.022 * r.random()) * (1.15 if dead else 1)
        by.setdefault(('stone-soot' if dead else 'lit-fire', 'coal-' + 'abc'[k % 3]), []).append(place(x, y, z, 360 * r.random(), big) @ rot('x', 60 * (r.random() - 0.5)))
    for k in range(150):                                                # charcoal banked round the fire and against the back, lowest where the smith works
        a, d = TAU * k / 150 + 0.05 * r.random(), 0.66 + 0.34 * r.random()
        x, z = 0.80 * d * math.sin(a), -0.38 + 0.44 * d * math.cos(a)
        if z > -0.06 and x < 0.45:
            continue
        up = (0.115 - 0.055 * math.cos(a)) * math.sin(math.pi * min(1.0, (1.06 - d) / 0.40)) ** 0.7
        by.setdefault(('stone-soot', 'coal-' + 'abc'[k % 3]), []).append(place(x, 0.905 + up * (0.45 + 0.55 * r.random()), z, 360 * r.random(), 0.030 + 0.024 * r.random()) @ rot('x', 80 * r.random()))
    for k in range(24):                                                 # fresh charcoal, in the corner by the bellows
        a, d = TAU * r.random(), r.random() ** 0.6
        by.setdefault(('stone-soot', 'coal-' + 'abc'[k % 3]), []).append(place(0.70 + 0.13 * d * math.sin(a), 0.912 + 0.085 * (1 - d) , -0.55 + 0.20 * d * math.cos(a), 360 * r.random(), 0.030 + 0.020 * r.random()) @ rot('x', 80 * r.random()))
    stains(m, 'shell', 'stone-ash', ((0.05, 0.9075, 0.02, 0.56, 0.13, 2), (-0.62, 0.9065, -0.28, 0.17, 0.30, 5)))
    stains(m, 'shell', 'stone-soot', ((0.30, 0.9055, 0.12, 0.50, 0.20, 9), (-0.45, 0.9050, 0.10, 0.34, 0.20, 12)))
    crumbs(by, 'stone-soot', 0.1, 0.905, 0.14, 0.75, 26, 'cinders', 0.010, 0.17)
    m.add('lit-blaze', props.flames(0.46, 0.56, 9, 'forge', 1.0, 0.055).xf(shift(0, 0.955, -0.36)))
    m.add('lit-blaze', props.smoke(1.5, 0.0, 1).xf(shift(0.06, 1.22, -0.40)))                    # up into the hood
    m.add('lit-blaze', props.smoke(1.7, 0.3, 1).xf(shift(-0.42, 1.86, 0.47)))                    # what the hood lets by, over its lip
    m.add('lit-blaze', props.smoke(6.6, 2.0).xf(shift(0, 6.52, -0.50)))
    m.light((0, 1.5, 0.0), 'lit-fire', 380.0, 0.3, 'day')
    m.light((0, 1.5, 0.0), 'lit-fire', 700.0, 0.3, 'night')
    # in the fire: a pot of melted metal, and a bar coming to its heat
    pot = place(0.30, 0.955, -0.14, 20) @ rot('z', 5)
    m.add('stone-clay', geo(lathe([(0, 0), (0.045, 0), (0.066, 0.05), (0.072, 0.115), (0.064, 0.115), (0.060, 0.100), (0.0, 0.098)], 22)).xf(pot))
    m.add('lit-ember', geo(lathe([(0, 0.099), (0.0605, 0.099), (0.056, 0.103), (0, 0.104)], 22)).xf(pot))
    m.add('stone-iron', tube([(0.12, 0.913, 0.40), (-0.01, 0.992, -0.06)], 0.011, 8))
    m.add('lit-ember', tube([(-0.01, 0.992, -0.06), (-0.055, 1.019, -0.22)], [0.0112, 0.010], 8))
    # on the slab, in reach
    moulds(m, by, 0.902)
    H = place(0.72, 0.904, 0.15, -28)                                     # a hand mirror, its face up and polished, the handle not yet on for good
    m.add('stone-bronze', geo(join(lathe([(0, 0), (0.088, 0), (0.096, 0.004), (0.096, 0.009), (0.088, 0.011), (0.084, 0.008), (0, 0.008)], 24), tube([(0, 0.006, 0.092), (0, 0.006, 0.118), (0, 0.006, 0.135), (0, 0.006, 0.200), (0, 0.006, 0.214)], [0.013, 0.006, 0.010, 0.008, 0.013], 7))).xf(H))
    hammer(by, place(0.42, 0.922, 0.30, 0) @ rot('y', 62) @ rot('x', 90) @ rot('y', 90), 'ball', 0.30)
    # the hood: four slopes of brick on a frame of iron
    y0, y1 = 1.90, 3.10
    lo = (-1.13, 1.13, BACK - 0.02, 0.43)
    hi = (-0.42, 0.42, -0.90, -0.20)
    m.add('stone-tufa', loft([[(a[0], y, a[2]), (a[1], y, a[2]), (a[1], y, a[3]), (a[0], y, a[3])] for a, y in (([v * 0.985 for v in lo], y0), ([v * 0.98 for v in hi], y1))]))
    wide, tall = lo[1] - hi[1], y1 - y0
    lean = math.degrees(math.atan2(lo[3] - hi[3], tall))
    up = math.hypot(tall, lo[3] - hi[3])
    smoke = lambda x, y: 0.95 * math.exp(-((x + 0.08 * rough(y * 3, 1)) / (0.62 - 0.30 * y)) ** 2) * max(0.0, 1 - y / 1.05) * (0.75 + 0.35 * rough(x * 5, y * 2.2))
    courses(by, facing(0, y0, lo[3] + 0.006, 0, lean), lambda y: (-lo[1] + wide * y / up + 0.028, lo[1] - wide * y / up - 0.028), up, 'hood', smoke)
    side = math.degrees(math.atan2(wide, tall))
    slope = math.hypot(tall, wide)
    for sx in (-1, 1):
        zm = (lo[2] + lo[3]) / 2
        back = lambda y: sorted((sx * (zm - (lo[2] + (hi[2] - lo[2]) * y / slope)), sx * (zm - (lo[3] + (hi[3] - lo[3]) * y / slope))))
        courses(by, facing(sx * (lo[1] + 0.006), y0, zm, 90 * sx, side), lambda y: (back(y)[0] + 0.030, back(y)[1] - 0.030), slope, 'hoodside%d' % sx, lambda x, y: 0.12, name='far-brick')
        m.add('stone-iron', loft([[(sx * (a - 0.045), y, z + 0.014), (sx * (a + 0.016), y, z + 0.016), (sx * (a + 0.014), y, z - 0.050), (sx * (a - 0.03), y, z - 0.03)] for a, y, z in ((lo[1], y0 - 0.02, lo[3]), (hi[1], y1 + 0.02, hi[3]))]))     # a strap up each corner
        studs(by, [(sx * (lo[1] + (hi[1] - lo[1]) * t - 0.012), y0 + tall * t, lo[3] + (hi[3] - lo[3]) * t + 0.018) for t in (0.08, 0.22, 0.36, 0.5, 0.64, 0.78, 0.92)], (0, 0.45, 1), 0.012)
    for t, high, out in ((0.0, 0.10, 0.030), (0.52, 0.055, 0.018), (1.0, 0.07, 0.03)):          # the lip, a band, and the collar the stack stands in
        a = [p + (q - p) * t for p, q in zip(lo, hi)]
        y = y0 + tall * t
        m.add('stone-iron', loft([[(a[0] - e, h, a[2]), (a[0] - e, h, a[3] + e), (a[1] + e, h, a[3] + e), (a[1] + e, h, a[2])] for e, h in ((out - 0.008, y - high / 2), (out, y - high / 2 + 0.008), (out, y + high / 2 - 0.008), (out - 0.008, y + high / 2), (-0.03, y + high / 2), (-0.03, y - high / 2))], loop=True, ring_closed=False))
        k = 12 if t == 0 else 6
        studs(by, [(a[0] + (a[1] - a[0]) * (i + 0.5) / k, y, a[3] + out) for i in range(k)], (0, 0, 1), 0.015 if t == 0 else 0.011)
    # a rail along the lip, and what the smith hangs there
    bar(by, 'stone-iron', (-1.02, 1.80, 0.475), (1.02, 1.80, 0.475), 0.009)
    for x in (-0.98, 0.0, 0.98):
        bar(by, 'stone-iron', (x, 1.90, 0.458), (x, 1.79, 0.478), 0.007)
    for x, L in ((0.62, 0.95), (0.93, 0.74)):
        by.setdefault(('stone-iron', 'tongs'), []).append(shift(x, 1.795, 0.487) @ rot('y', 25) @ rot('z', 3) @ size(1, L, 1))
    bar(by, 'stone-copper', (0.78, 1.795, 0.487), (0.78, 1.44, 0.487), 0.006)
    by.setdefault(('stone-copper', 'dish'), []).extend([shift(0.78, 1.418, 0.520) @ rot('x', 24) @ size(0.050, 0.11, 0.050), shift(0.78, 1.412, 0.520) @ rot('x', 24) @ size(0.047, 0.10, 0.047)])
    # the stack, tied to the house
    m.add('stone-brick', tkit.dice(block(hi[0], hi[1], y1, 6.42, hi[2], hi[3], bevel=0.006), 0.8))
    for y in (3.95, 5.25):
        slab(by, 'stone-iron', hi[0] - 0.02, hi[1] + 0.02, y - 0.03, y + 0.03, hi[3] + 0.004, hi[3] + 0.018)
        for sx in (-1, 1):
            slab(by, 'stone-iron', sx * 0.432 - 0.007, sx * 0.432 + 0.007, y - 0.03, y + 0.03, -1.32, hi[3] + 0.016)
    m.add('stone-travertine', join(block(-0.46, 0.46, 3.14, 3.20, -0.94, -0.165, bevel=0.012), block(-0.52, 0.52, 6.4, 6.5, -0.97, -0.13, bevel=0.02), block(-0.46, 0.46, 6.5, 6.6, -0.93, -0.17, bevel=0.02)))
    # in the pit: ash, a few live cinders, a rake left in it
    m.add('stone-ash', geo(loft([[(R * 1.25 * math.sin(a) * (1 + 0.12 * rough(3 * math.sin(a), 3 * math.cos(a))), y, R * math.cos(a)) for a in (TAU * i / 12 for i in range(12))] for R, y in ((0.29, 0.0), (0.22, 0.022), (0.12, 0.045), (0.01, 0.055))])).xf(shift(-0.03, 0.002, -0.16)))
    stains(m, 'shell', 'stone-ash', ((-0.05, 0.006, 0.30, 0.34, 0.16, 21),))
    for k in range(9):
        by.setdefault(('lit-ember' if k % 3 else 'stone-soot', 'coal-' + 'abc'[k % 3]), []).append(place(-0.22 + 0.05 * k, 0.030 + 0.030 * (1 - abs(k - 4) / 4), -0.02 - 0.03 * (k % 4), 70 * k, 0.016 + 0.004 * (k % 3)))
    bellows(m)
    m.anchor('bellows', 2.9, 0, 0.1, 270)
    from polish import folk, market
    market.stood_on(m, place(2.9, 0, 0.1, 270), 0.48, folk.MOUSE_BOX - 0.004, 0.36, 'bellows')      # by night a mouse has the bellows
    # the anvil on its stump
    A = shift(0.3, 0, 1.5)
    trunk = []
    for y, f in ((0.0, 1.10), (0.12, 1.02), (0.52, 0.97), (0.548, 0.94)):
        trunk.append([((0.285 * f + 0.022 * rough(2.4 * math.sin(a), y * 0.7, 2.4 * math.cos(a)) + 0.010 * rough(9 * math.sin(a), y * 2, 9 * math.cos(a))) * math.sin(a), y, (0.285 * f + 0.022 * rough(2.4 * math.sin(a), y * 0.7, 2.4 * math.cos(a)) + 0.010 * rough(9 * math.sin(a), y * 2, 9 * math.cos(a))) * math.cos(a)) for a in (TAU * i / 24 for i in range(24))])
    m.add('stone-bark', geo(loft(trunk)).xf(A))
    m.add('stone-wood-worn', geo(loft([[(x * 0.93, 0.545, z * 0.93) for x, _, z in trunk[-1]], [(x * 0.91, 0.552, z * 0.91) for x, _, z in trunk[-1]]])).xf(A))
    for y in (0.10, 0.46):
        band(by, 'stone-iron', 0.301 if y < 0.2 else 0.286, y, 0.036, A)
    body, bright, hole = anvil()
    m.add('stone-iron', geo(body).xf(A))
    m.add('stone-steel', geo(bright).xf(A))
    m.add('stone-dark', geo(hole).xf(A))
    strap = [(0.302 * math.sin(a), 0.36, 0.302 * math.cos(a)) for a in np.linspace(0.15, 1.75, 7)]      # and a strap round its near side with tools stuck through
    m.add('stone-leather', geo(loft([[(x * f, y + h, z * f) for f, h in ((0.985, -0.022), (1.05, -0.022), (1.05, 0.022), (0.985, 0.022))] for x, y, z in strap])).xf(A))
    for a, kind in ((0.42, 'chisel'), (0.80, 'cross'), (1.22, 'ball'), (1.58, 'chisel')):
        M = A @ rot('y', math.degrees(a)) @ shift(0, 0.40, 0.322)
        if kind == 'chisel':
            bar(by, 'stone-iron', tuple((M @ np.array([0, 0.075, 0, 1]))[:3]), tuple((M @ np.array([0, -0.13, 0, 1]))[:3]), 0.0095, 'leg')
        else:
            hammer(by, M @ shift(0, 0.055, 0.006) @ rot('y', 90), kind, 0.26)
    crumbs(by, 'stone-soot', 0.32, 0.0, 1.55, 0.50, 30, 'scale', 0.008)
    m.anchor('anvil', 0.3, 0.84, 1.5, 0)
    m.anchor('smith', -0.5, 0, 1.6, 90)
    # the trough: one stone hollowed out, its rim worn by what is dipped over it
    T = shift(-1.85, 0, 1.2)
    stone = block(-0.45, 0.45, 0, 0.50, -0.30, 0.30, bevel=0.022)
    m.add('stone-travertine', geo(tkit.carve(stone, loft([rounded(0.30, 0.17, 0.05, 0.16, n=2), rounded(0.335, 0.20, 0.06, 0.30, n=2), rounded(0.36, 0.215, 0.06, 0.56, n=2)]))).xf(T))
    m.add('stone-eye', geo(loft([rounded(0.342, 0.207, 0.06, 0.375), rounded(0.346, 0.209, 0.06, 0.385)])).xf(T))
    by.setdefault(('stone-iron', 'tongs'), []).append(T @ shift(-0.30, 0.565, 0.12) @ rot('z', 74) @ rot('y', 90) @ size(1, 1.13, 1))
    m.add('stone-iron', geo(loft([rounded(0.020, 0.0045, 0.002, 0.0, n=0), rounded(0.020, 0.0045, 0.002, 0.42, n=0), rounded(0.008, 0.004, 0.002, 0.46, n=0), rounded(0.008, 0.004, 0.002, 0.56, n=0)])).xf(T @ shift(0.17, 0.27, -0.06) @ rot('z', -30) @ rot('x', -16)))      # a blade left to cool
    # iron rims for the cartwright, leant against the house
    for k, (x, R, lean_) in enumerate(((-1.72, 0.44, 11), (-1.60, 0.40, 15), (-2.06, 0.30, 12))):
        by.setdefault(('stone-iron', 'rim'), []).append(shift(x, R * math.cos(lean_ * tkit.RAD), -1.27 + (R + 0.02) * 2 * math.sin(lean_ * tkit.RAD) * 0.5 + 0.035 * (k == 1) + 0.03) @ rot('x', 90 - lean_) @ size(R, 0.062, R))
    rack(m)
    lay(m, 'shell', by)
    return finished(m)


# -- the oven

def on_dome(cx, cz, R, H, y0, off=0.0):
    """at(u, v) for a stain on a dome: from its front, u metres round it and v metres up from its foot."""
    def at(u0, v0):
        def f(u, v):
            a, b = u / R, min(1.5, v / (0.5 * (R + H)))
            n = Vector((math.sin(a) * math.cos(b) / R, math.sin(b) / H, math.cos(a) * math.cos(b) / R)).normalized()
            p = (cx + R * math.sin(a) * math.cos(b), y0 + H * math.sin(b), cz + R * math.cos(a) * math.cos(b))
            return (p[0] + n.x * off, p[1] + n.y * off, p[2] + n.z * off), n
        return lambda u, v: f(u0 + u, v0 + v)
    return at


def half_ball(R, H, cx, y0, cz, n=44, k=11, lump=0.0):
    prof = [(0, y0)] + [(R * math.cos(math.pi / 2 * i / k), y0 + H * math.sin(math.pi / 2 * i / k)) for i in range(k)] + [(0, y0 + H)]
    bm = move(lathe(prof, n), cx, 0, cz)
    return flora.rough(bm, lump, 1.7, 3) if lump else bm


def outer_dome(R, H, cx, y0, cz, n=52, k=11):
    """The oven's plaster in one skin, turned once: left open where the porch of the mouth stands in it."""
    bm = half_ball(R, H, cx, y0, cz, n, k, 0.024)
    away = lambda v: abs(v.co.x) if v.co.y < 1.14 else math.hypot(v.co.x, v.co.y - 1.14)
    gone = [f for f in bm.faces if f.normal.y < -0.9 or min(v.co.z for v in f.verts) > 0.2 and min(away(v) for v in f.verts) < 0.44]
    for v in {v for f in gone if f.normal.y > -0.9 for v in f.verts}:
        if away(v) > 0.68:
            raise SystemExit('oven: the dome is open past its porch')
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    for f in bm.faces:
        f.material_index = tkit.OPEN
    return bm


def peel(by, m, M, L, round_=False):
    """A baker's peel standing on its handle: a long pole, its blade thin at the lip and burnt there."""
    blade = [(-0.022, 0.0), (0.022, 0.0), (0.135, 0.10), (0.15, 0.40), (0.14, 0.44), (-0.14, 0.44), (-0.15, 0.40), (-0.135, 0.10)]
    if round_:
        blade = [(-0.02, 0.0), (0.02, 0.0)] + [(0.125 * math.sin(a), 0.16 - 0.125 * math.cos(a)) for a in np.linspace(0.35, TAU - 0.35, 28)]
    by.setdefault(('stone-wood-worn', 'leg'), []).append(M @ size(0.0185, L + 0.03, 0.0185))
    m.add('stone-wood-worn' if round_ else 'stone-timber', geo(prism(blade, -0.008, 0.008, 'z')).xf(M @ shift(0, L, 0)))


def withy(n=36):
    """One withy woven round a basket, in and out of eighteen stakes; its outer side only."""
    return loft([[((1 + a + 0.042 * math.cos(math.pi * i / 2)) * math.sin(TAU * i / n), h, (1 + a + 0.042 * math.cos(math.pi * i / 2)) * math.cos(TAU * i / n)) for a, h in ((-0.030, -0.56), (0.026, 0.0), (-0.030, 0.56))] for i in range(n)], loop=True, ring_closed=False)


def basket(by, M, R, high):
    """A basket of woven withies, bellied, with a thicker one round its lip."""
    n = max(3, round(high / 0.025))
    for k in range(n):
        f = R * (0.86 + 0.30 * math.sin(math.pi * (0.15 + 0.6 * k / (n - 1))))
        by.setdefault(('stone-wicker', 'weave'), []).append(M @ shift(0, high * (k + 0.5) / n, 0) @ rot('y', 20 * (k % 2)) @ size(f, high / n, f))
    for k in range(18):                                                 # the stakes it is woven on
        a = TAU * k / 18
        q = [R * (0.86 + 0.30 * math.sin(math.pi * (0.15 + 0.6 * t))) for t in (0.0, 0.5, 1.0)]
        for i in (0, 1):
            bar(by, 'stone-wicker', tuple((M @ np.array([q[i] * math.sin(a), high * i / 2, q[i] * math.cos(a), 1]))[:3]), tuple((M @ np.array([q[i + 1] * math.sin(a), high * (i + 1) / 2, q[i + 1] * math.cos(a), 1]))[:3]), 0.0055, 'stake')
    by.setdefault(('stone-wicker', 'weave'), []).append(M @ shift(0, high + 0.001, 0) @ size(R * 1.09, 0.014, R * 1.09))
    band(by, 'stone-wicker', R * 1.10, high + 0.004, 0.020, M)
    by.setdefault(('stone-wicker', 'bar'), []).append(M @ size(R * 0.88, 0.008, R * 0.88))
    by.setdefault(('stone-wicker', 'inside'), []).append(M @ size(R, high, R))                       # what shows between the withies, and of the far side


def bread_table(m, T):
    """The baker's board: a trestle table with a cloth on one end of it, and the morning's bread set out."""
    top = 0.765
    r = tkit.rng('bread-table')
    for k in range(4):
        z0, z1 = -0.40 + 0.2 * k, -0.20 + 0.2 * k
        m.add('stone-wood-worn', geo(tkit.dice(block(-0.80 + 0.012 * r.random(), 0.80 - 0.012 * r.random(), top - 0.045, top - 0.002 * r.random(), z0 + 0.0015, z1 - 0.0015, bevel=0.006), 0.42)).xf(T))
    legs = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            legs.append(loft([rounded(0.034, 0.034, 0.006, 0.0, sx * 0.66, sz * 0.31, n=0), rounded(0.034, 0.034, 0.006, top - 0.045, sx * 0.61, sz * 0.24, n=0)]))
        legs += [block(sx * 0.61 - 0.035, sx * 0.61 + 0.035, top - 0.125, top - 0.045, -0.36, 0.36, bevel=0), block(sx * 0.645 - 0.018, sx * 0.645 + 0.018, 0.17, 0.235, -0.31, 0.31, bevel=0)]
    legs += [block(-0.67, 0.67, 0.185, 0.225, -0.022, 0.022, bevel=0), block(-0.62, 0.62, top - 0.105, top - 0.05, 0.25, 0.28, bevel=0)]
    m.add('stone-timber', [geo(b).xf(T) for b in legs])
    here = {}
    # a linen cloth over the end, its edge hanging in folds
    rows = []
    for j in range(13):
        z = -0.43 + 0.86 * j / 12
        over = 0.05 * math.sin(j * 1.35) + 0.03 * math.sin(j * 0.7)
        rows.append([(0.33 + 0.03 * math.sin(j * 0.8), top + 0.0015, min(0.40, max(-0.40, z))), (0.800, top + 0.003, min(0.402, max(-0.402, z))), (0.822 + 0.022 * math.sin(j * 1.9), top - 0.13, z), (0.824 + 0.030 * math.sin(j * 1.9 + 0.3), top - 0.23 + over, z)])
    skin = [[(x, y, z) for x, y, z in row] + [(x - (0.004 if k > 1 else 0.0), y - (0.004 if k <= 1 else 0.0), z) for k, (x, y, z) in reversed(list(enumerate(row)))] for row in rows]
    m.add('stone-cloth-cream', geo(loft(skin)).xf(T))
    # round loaves: on a board at the front, stacked behind, no two turned alike
    m.add('stone-wood-red', geo(block(-0.76, 0.02, top, top + 0.020, 0.02, 0.36, bevel=0.007)).xf(T))
    b = top + 0.020
    for x, y, z, yaw, s, tilt, kind in ((-0.60, b, 0.19, 10, 1.0, 0, '8'), (-0.335, b, 0.205, 47, 1.06, 0, '8'), (-0.10, b, 0.17, 25, 0.94, 0, '4'),
                                        (-0.63, top, -0.17, 33, 1.10, 0, '8'), (-0.36, top, -0.15, 5, 1.0, 0, '4'), (-0.49, top + 0.078, -0.155, 61, 1.0, 5, '8'), (-0.10, top, -0.17, 70, 1.08, 0, '8'), (-0.245, top + 0.076, -0.19, 12, 0.93, -4, '4'),
                                        (0.23, top, 0.17, 200, 1.0, 0, 'torn')):
        loaves(here, place(x, y, z, yaw) @ rot('x', tilt) @ size(s, s * (0.94 + 0.12 * r.random()), s), kind)
    loaves(here, place(0.36, top + 0.030, 0.26, 20) @ rot('z', 74) @ size(0.52, 0.9, 0.52), '4')
    # rolls on the cloth in a shallow dish
    here.setdefault(('stone-glaze-blue', 'dish'), []).append(shift(0.60, top + 0.004, 0.20) @ size(0.142))
    for x, y, z, yaw in ((0.55, 0.018, 0.17, 0), (0.64, 0.018, 0.16, 50), (0.60, 0.018, 0.25, 100), (0.595, 0.050, 0.195, 30)):
        here.setdefault(('stone-bread', 'roll'), []).append(place(x, top + y, z, yaw))
    # a basket of long loaves, standing
    B = shift(0.55, top + 0.004, -0.19)
    basket(here, B, 0.118, 0.222)
    for x, z, yaw, lean, s in ((0.045, 0.0, 0, 8, 1.0), (-0.024, -0.040, 120, 9, 0.95), (-0.030, 0.036, 230, 7, 1.05), (0.022, 0.052, 292, 11, 0.9)):
        loaves(here, B @ shift(x, 0.205, z) @ rot('y', yaw) @ rot('z', 90 - lean) @ size(s), 'long')
    # two more laid down, one of them sliced, and the knife
    loaves(here, place(0.13, top, -0.29, 12), 'long')
    m.add('stone-iron', geo(loft([rounded(0.0012, 0.014, 0.0006, 0.0, n=0), rounded(0.0012, 0.017, 0.0006, 0.17, n=0), rounded(0.0008, 0.002, 0.0004, 0.235, n=0)])).xf(T @ shift(0.02, top + 0.0055, 0.325) @ rot('y', 8) @ rot('z', 90)))
    bar(here, 'stone-timber-dark', (0.02, top + 0.012, 0.325), (0.134, top + 0.012, 0.309), 0.011, 'leg')
    stains(m, 'shell', 'stone-paper', ((-0.40, top + 0.0045, -0.02, 0.30, 0.05, 3), (0.17, top + 0.004, -0.06, 0.12, 0.10, 6), (-0.33, b + 0.0035, 0.10, 0.30, 0.05, 9)), T)
    crumbs(here, 'stone-cheese', 0.27, top, 0.24, 0.17, 18, 'loafcrumbs', 0.0055)
    crumbs(here, 'stone-bread', 0.10, top, 0.30, 0.20, 12, 'crustcrumbs', 0.005, 0.07)
    # under it, clear of its rail: three clay tubs heaped with flour, a scoop in one, and a basket of rolls
    for x, z, s in ((-0.40, 0.225, 1.0), (-0.06, -0.215, 0.92), (0.04, 0.165, 0.66)):
        here.setdefault(('stone-clay', 'sack'), []).append(place(x, 0, z, 70 * x, (s, s * 0.98, s)))
        here.setdefault(('stone-paper', 'dome'), []).append(place(x, 0.320 * s, z, 0, (0.130 * s, 0.078 * s, 0.130 * s)))
    bar(here, 'stone-wood-worn', (-0.40, 0.34, 0.225), (-0.32, 0.47, 0.285), 0.012, 'leg')
    stains(m, 'shell', 'stone-paper', ((-0.20, 0.004, 0.40, 0.13, 0.06, 8),), T)
    basket(here, shift(0.41, 0, 0.222), 0.165, 0.20)
    for k in range(7):
        here.setdefault(('stone-bread', 'roll'), []).append(place(0.41 + 0.075 * math.sin(1.05 * k) * (k > 0), 0.150 + 0.028 * (k == 0), 0.222 + 0.075 * math.cos(1.05 * k) * (k > 0), 50 * k, 1.05))
    lay(m, 'shell', {key: [T @ M for M in mats] for key, mats in here.items()})


def oven():
    """The baker's oven, its mouth toward +z: a plastered dome on a stone base with the firewood under it, a double arch of brick
    round a mouth one can look into, soot up its face, and the table of loaves."""
    m = tkit.Model('oven')
    by = {}
    W, Z0, Z1, H = 1.5, -1.6, 1.2, 0.80
    # the base: cut blocks round a core, and an arch in its front for the wood
    m.add('stone-tufa', tkit.carve(block(-W + 0.012, W - 0.012, 0, H, Z0, Z1 - 0.012, bevel=0), tkit.arch_cutter(1.06, 0.26, 0.42, 1.5, 16, 0.32, 0.0, -0.1)))
    m.add('stone-soot', [lining(1.06, 0.26, 0.32, 0.44, 1.165), block(-0.54, 0.54, 0, 0.6, 0.42, 0.44, bevel=0)])
    r = tkit.rng('oven-base')

    def blocks(face, x0, x1, hole=None):
        for k in range(3):
            y, x = H * (k + 0.5) / 3, x0
            while x < x1 - 0.05:
                w = min(x1 - x, (0.26 if k % 2 and x == x0 else 0.50) * (0.85 + 0.3 * r.random()))
                if x1 - x - w < 0.18:
                    w = x1 - x
                a, b = x, x + w
                x += w
                if hole and a < hole and b > -hole:
                    for p, q in ((a, -hole), (hole, b)):                    # cut to meet the arch
                        if q - p > 0.05:
                            by.setdefault(('stone-tufa', 'block'), []).append(face @ shift((p + q) / 2, y, 0.004 * r.random()) @ size(q - p - 0.012, (H / 3 - 0.011) / 0.27, 1))
                    continue
                by.setdefault(('stone-tufa', 'block'), []).append(face @ shift((a + b) / 2, y, 0.004 * int(3 * r.random()) - 0.004) @ size(w - 0.012, (H / 3 - 0.011) / 0.27, 1))
    blocks(facing(0, 0, Z1), -W, W, 0.665)
    for sx in (-1, 1):
        blocks(facing(sx * W, 0, (Z0 + Z1) / 2, 90 * sx), -1.4, 1.4)
    for i in range(23):                                                 # brick round the wood's arch
        a = math.pi * (i + 0.5) / 23
        t = math.degrees(math.atan2(math.sin(a) / 0.385, math.cos(a) / 0.595))
        by.setdefault((fired(r, 0.08), 'wedge 0.50 0.125 0.0625 0.42'), []).append(facing(0.595 * math.cos(a), 0.26 + 0.385 * math.sin(a), Z1 + 0.006) @ rot('z', t))
    for sx in (-1, 1):
        for k in range(4):
            by.setdefault((fired(r, 0.05), 'deep-brick'), []).append(facing(sx * 0.595, 0.034 + 0.064 * k, Z1 + 0.005) @ size(0.125 / BRICK[0], 0.056 / BRICK[1], 1))
    m.add('stone-tufa', geo(prism([(x, y) for x, y in tkit.arch_outline(1.30, 0.26, 16, 0.44)] + [(x, y) for x, y in tkit.arch_outline(1.07, 0.26, 16, 0.325)[::-1]], 0.9, Z1 - 0.010, 'z')))
    # split logs in it, ends out, no two ends in line
    n = 0
    for row, count in enumerate((7, 6, 6, 5, 3)):
        for k in range(count):
            x = (k - (count - 1) / 2) * 0.128 + 0.02 * (r.random() - 0.5)
            y = 0.035 + 0.088 * row
            kind = 'ab'[(row + k) % 2]
            M = shift(x, y + 0.012 * r.random(), 0.66 + 0.10 * r.random()) @ rot('y', 7 * (r.random() - 0.5)) @ rot('z', 180 * r.random() - 60) @ size(1.05 + 0.25 * r.random(), 1.0 + 0.25 * r.random(), 1.0)
            by.setdefault(('stone-cheese' if n % 5 == 2 else 'stone-wood-worn' if n % 2 else 'stone-wood-grey', 'wood-' + kind), []).append(M)
            by.setdefault(('stone-bark', 'bark-' + kind), []).append(M)
            n += 1
    # the slab the dome stands on, and the shelf before the mouth
    edge = 0.055
    for k, (x0, x1, z0, z1) in enumerate(((-W - edge, -0.62, Z0, Z1 + edge), (0.62, W + edge, Z0, Z1 + edge), (-0.614, 0.614, Z0, 0.94))):
        m.add('stone-travertine', tkit.dice(block(x0, x1, H, 0.90, z0, z1, bevel=0.012), 0.5))
    m.add('stone-travertine', flora.rough(tkit.dice(block(-0.70, 0.70, H + 0.012, 0.918, 0.942, 1.50, bevel=0.018), 0.36), 0.010, 5, 9))
    m.add('stone-tufa', [prism([(1.19, H + 0.02), (1.42, H + 0.02), (1.36, H - 0.05), (1.19, H - 0.16)], x - 0.06, x + 0.06, 'x') for x in (-0.56, 0.56)])
    # the dome, hollow, its mouth cut through it, and black within
    C, R, D = (0.0, -0.30), 1.22, 1.32
    y0 = 0.90
    mouth = lambda w, rise: tkit.arch_cutter(w, 1.14, -0.30, 1.6, 12, rise, 0.0, y0 - 0.02)
    m.add('stone-plaster', outer_dome(R, D, C[0], y0, C[1]))
    liner = tkit.carve(half_ball(1.16, 1.09, C[0], y0, C[1], 12, 4), half_ball(0.94, 0.86, C[0], y0 - 0.01, C[1], 16, 4))
    m.add('stone-soot', [tkit.carve(liner, mouth(0.80, 0.40)), lining(0.838, 1.14, 0.419, 0.36, 0.66), cylinder(0.95, 0.012, (C[0], y0 - 0.003, C[1]), 12, 0)])
    m.add('stone-plaster', prism(tkit.arch_outline(1.40, 1.14, 14)[1:-1] + [(0.70, y0), (0.42, y0)] + tkit.arch_outline(0.84, 1.14, 14)[1:-1][::-1] + [(-0.42, y0), (-0.70, y0)], 0.35, 0.93, 'z', 0.0))
    m.add('stone-tufa', prism(tkit.arch_outline(1.34, 1.14, 14)[1:-1] + [(0.67, y0), (0.41, y0)] + tkit.arch_outline(0.82, 1.14, 14)[1:-1][::-1] + [(-0.41, y0), (-0.67, y0)], 0.80, 1.004, 'z', 0.0))
    # the brick mouth: two rings, close set, the inner black with smoke
    face = facing(0, 0, 1.03)
    arch(by, face, 0.405, 0.125, 1.14, 23, 'in', 0.38, 0.42, crown=0.30)
    arch(by, facing(0, 0, 1.018), 0.538, 0.135, 1.14, 29, 'out', 0.02, crown=0.50)
    for sx in (-1, 1):
        for k in range(4):
            by.setdefault((fired(r, 0.40), 'deep-brick'), []).append(face @ shift(sx * 0.4675, y0 + 0.030 + 0.060 * k, 0.003) @ size(0.125 / BRICK[0], 0.052 / BRICK[1], 1))
            by.setdefault((fired(r, 0.10), 'brick'), []).append(facing(sx * 0.606, y0 + 0.030 + 0.060 * k, 1.018) @ size(0.135 / BRICK[0], 0.052 / BRICK[1], 1))
    # its floor of tiles, running in under the dome
    for i in range(7):
        for k in range(9):
            by.setdefault((fired(r, 0.30 if k < 4 else 0.12), 'far-brick'), []).append(shift(-0.36 + 0.12 * i, 0.905 + 0.0025 * r.random(), 0.98 - 0.155 * k) @ rot('x', -90) @ size(0.112 / BRICK[0], 0.146 / BRICK[1], 0.42))
    # smoke up the arch and the dome over it, in tongues, palest and widest underneath
    for k in range(48):                                                # specks, thick over the crown of the arch and thinning as they rise
        a, d = TAU * r.random(), r.random() ** 0.8
        u, v = 0.34 * d * math.sin(a), 0.42 * d * abs(math.cos(a))
        p, out = on_dome(C[0], C[1], R, D, y0, 0.004)(0.0, 1.04)(u, v)
        if k % 3 == 0:                                                  # and along the top of the porch before it
            u, v = 0.36 * d * math.sin(a), 0.78 + 0.13 * r.random()
            p, out = (0.703 * math.sin(u / 0.7), 1.14 + 0.703 * math.cos(u / 0.7), v), (math.sin(u / 0.7), math.cos(u / 0.7), 0)
        by.setdefault((('stone-soot', 'stone-feather')[k % 5 == 0], 'fleck'), []).append(flora.outward(p, out, 1.0, 6.28 * r.random()) @ size((0.018 * (1 - 0.7 * d) + 0.003) * (0.5 + r.random()), 1.0, (0.015 * (1 - 0.7 * d) + 0.003)))
    # the fire at its left, and what is in to bake
    bed = shift(0.26, 0.903, 0.02)
    for k in range(30):                                                 # raked up round the fire: dead coals and ash on the tiles
        a = TAU * (k + 0.5 * r.random()) / 30
        q = 0.265 + 0.055 * r.random()
        by.setdefault((('stone-soot', 'stone-ash', 'stone-soot')[k % 3], 'coal-' + 'abc'[k % 3]), []).append(bed @ place(q * math.sin(a), 0.010, 0.95 * q * math.cos(a), 360 * r.random(), 0.020 + 0.020 * r.random()))
    m.add('lit-fire', geo(loft([[(R_ * (1 + 0.12 * rough(3 * math.sin(a), 3 * math.cos(a), R_)) * math.sin(a), y, 0.95 * R_ * math.cos(a)) for a in (TAU * i / 12 for i in range(12))] for R_, y in ((0.27, 0.0), (0.21, 0.045), (0.11, 0.080), (0.01, 0.092))])).xf(bed))
    for k in range(74):
        a, d = TAU * r.random(), r.random() ** 0.55
        dead = r.random() < 0.08 + 0.9 * max(0.0, d - 0.6) / 0.4
        by.setdefault(('stone-soot' if dead else 'lit-fire', 'coal-' + 'abc'[k % 3]), []).append(bed @ place(0.33 * d * math.sin(a), 0.012 + 0.098 * (1 - d * d), 0.31 * d * math.cos(a), 360 * r.random(), 0.026 + 0.022 * r.random()) @ rot('x', 70 * (r.random() - 0.5)))
    by.setdefault(('stone-soot', 'wood-a'), []).extend([bed @ shift(-0.20, 0.085, -0.13) @ rot('y', 84) @ rot('x', -5), bed @ shift(0.17, 0.115, -0.04) @ rot('y', -72) @ rot('x', -9) @ size(0.9, 0.9, 0.80)])
    m.add('lit-blaze', props.flames(0.27, 0.42, 7, 'oven', 0.0, 0.03).xf(bed @ shift(0, 0.035, -0.02)))
    m.add('lit-blaze', props.smoke(2.3, 0.4).xf(shift(-0.02, 1.47, 1.06)))                     # out under the crown of the mouth and up its face
    m.add('lit-blaze', props.smoke(5.4, 1.7).xf(shift(0, 4.30, -0.50)))
    for x, z, yaw, s in ((-0.22, 0.26, 10, 0.92), (-0.34, -0.02, 60, 0.95)):
        loaves(by, place(x, 0.912, z, yaw) @ size(s), '8')
    stains(m, 'shell', 'stone-ash', ((0.12, 0.9185, 0.42, 0.26, 0.20, 4), (0.16, 0.9235, 1.10, 0.24, 0.09, 7)))
    stains(m, 'shell', 'stone-soot', ((-0.06, 0.9215, 1.07, 0.38, 0.12, 11),))
    crumbs(by, 'stone-soot', 0.0, 0.920, 1.22, 0.50, 22, 'ovencinders', 0.009, 0.20)
    for k in range(5):
        by.setdefault(('lit-ember', 'coal-' + 'abc'[k % 3]), []).append(place(-0.24 + 0.13 * k, 0.926, 0.74 + 0.05 * ((k * 3) % 4), 80 * k, 0.011 + 0.003 * (k % 3)))
    m.light((0, 1.3, 1.5), 'lit-fire', 160.0, 0.2, 'day')
    m.light((0, 1.3, 1.5), 'lit-fire', 420.0, 0.2, 'night')
    # the iron door, stood by on the slab
    door = shift(1.03, 0.902, 1.07) @ rot('y', 14) @ rot('x', -13)
    here = {}
    m.add('stone-iron', geo(prism(tkit.arch_outline(0.76, 0.24, 12)[1:-1] + [(0.38, 0.0), (-0.38, 0.0)], -0.010, 0.0, 'z')).xf(door))
    for y in (0.10, 0.40):
        slab(here, 'stone-iron', -0.36, 0.36, y - 0.022, y + 0.022, 0.0, 0.008)
    for a, b in (((-0.085, 0.27, 0.0), (-0.085, 0.27, 0.045)), ((-0.092, 0.27, 0.045), (0.092, 0.27, 0.045)), ((0.085, 0.27, 0.045), (0.085, 0.27, 0.0))):
        bar(here, 'stone-iron', a, b, 0.0085)
    studs(here, [(x, y, 0.008) for x in (-0.32, -0.16, 0.0, 0.16, 0.32) for y in (0.10, 0.40)], (0, 0, 1), 0.012)
    lay(m, 'shell', {key: [door @ M for M in mats] for key, mats in here.items()})
    # the dough trough on the other corner, its cloth thrown back
    dough = place(-1.06, 0.902, 0.93, 8)
    walls = [(0.29, 0.10, 0.0), (0.36, 0.165, 0.19), (0.335, 0.140, 0.19), (0.290, 0.100, 0.10)]
    m.add('stone-wood-worn', geo(loft([rounded(hx, hz, 0.010, y, n=0) for hx, hz, y in walls])).xf(dough))
    here = {}
    for sx in (-1, 1):
        slab(here, 'stone-timber', sx * 0.355 - 0.045, sx * 0.355 + 0.045, 0.135, 0.165, -0.05, 0.05)
    here[('stone-paper', 'dome')] = [shift(0, 0.090, 0) @ size(0.29, 0.030, 0.10)]
    for x, z, s in ((-0.17, 0.02, 1.0), (0.0, -0.02, 1.08), (0.17, 0.025, 0.96)):
        here.setdefault(('stone-wax', 'crumb-8'), []).append(place(x, 0.108, z, 40 * x, (0.60 * s, 0.85 * s, 0.60 * s)))
    lay(m, 'shell', {key: [dough @ M for M in mats] for key, mats in here.items()})
    # the peels, held upright by a ring on the corner
    for x, z, L, round_, lean_, yaw in ((-1.345, 1.200, 1.92, False, 2.0, 4), (-1.435, 1.247, 1.62, True, 4.0, 4)):
        M = shift(x, 0.0, z + 0.055) @ rot('z', -lean_ + 3.5) @ rot('y', yaw)
        peel(by, m, M, L, round_)
    m.add('stone-iron', [bow([(-1.50, 0.86, Z1 + 0.055), (-1.48, 0.87, Z1 + 0.13), (-1.39, 0.87, Z1 + 0.150), (-1.30, 0.87, Z1 + 0.12), (-1.28, 0.86, Z1 + 0.055)], 0.008, 2, 5)])
    rake = shift(1.40, 0.0, Z1 + 0.085) @ rot('z', 2.5)
    by.setdefault(('stone-iron', 'bar'), []).append(rake @ size(0.009, 1.62, 0.009))
    slab(by, 'stone-iron', -0.11, 0.11, 1.60, 1.665, -0.006, 0.006, rake)
    m.add('stone-iron', bow([(1.31, 0.86, Z1 + 0.055), (1.33, 0.87, Z1 + 0.115), (1.41, 0.87, Z1 + 0.125), (1.48, 0.86, Z1 + 0.055)], 0.007, 2, 5))
    # the stack
    m.add('stone-brick', tkit.dice(block(-0.30, 0.30, 1.95, 4.20, -0.80, -0.20, bevel=0.006), 0.6))
    m.add('stone-plaster', loft([rounded(0.36, 0.36, 0.05, 1.96, 0, -0.50, n=0), rounded(0.345, 0.345, 0.05, 2.20, 0, -0.50, n=0), rounded(0.315, 0.315, 0.03, 2.27, 0, -0.50, n=0)]))
    m.add('stone-travertine', join(block(-0.38, 0.38, 4.2, 4.28, -0.88, -0.12, bevel=0.015), block(-0.33, 0.33, 4.28, 4.36, -0.83, -0.17, bevel=0.012)))
    bread_table(m, place(2.6, 0, 1.6, 20))
    m.anchor('baker', 0.9, 0, 2.2, 200)
    lay(m, 'shell', by)
    return finished(m)


def lining(w, spring, rise, z0, z1, thick=0.012):
    """What smoke or shade has done to the inside of an arch: a skin just within it."""
    a = tkit.arch_outline(w - 0.004, spring, 9, rise - 0.002)
    b = tkit.arch_outline(w - 2 * thick, spring, 9, rise - thick)
    return prism(a + b[::-1], z0, z1, 'z')



# -- the money-changer

def turned_leg(h, r=0.045, n=16):
    """A leg off the lathe, square where it is joined."""
    k = h - 0.13
    prof = [(0, 0.0), (r * 0.62, 0.0), (r * 0.85, 0.012), (r * 0.95, 0.035), (r * 0.70, 0.060), (r * 0.55, 0.070), (r * 0.62, 0.085)]
    prof += [(r * (0.62 + 0.42 * math.sin(math.pi * t) ** 1.4), 0.085 + (k - 0.16) * t) for t in (0.2, 0.4, 0.6, 0.8)]
    prof += [(r * 0.60, k - 0.065), (r * 0.98, k - 0.050), (r * 0.98, k - 0.035), (r * 0.62, k - 0.022), (r * 0.8, k), (0, k)]
    return join(lathe(prof, n), block(-r * 0.95, r * 0.95, k, h, -r * 0.95, r * 0.95, bevel=0.005))


def lidded(sx, sz, y0, bulge, n=8):
    """A chest's lid: a barrel of boards over sx by sz, hollow, about the middle of its own hinge edge."""
    line = [(sz * (1 - math.cos(math.pi * i / n)) / 2, y0 + bulge * math.sin(math.pi * i / n) ** 0.8) for i in range(n + 1)]
    inner = [(0.022 + (z / sz) * (sz - 0.044), max(y0, y - 0.024)) for z, y in line]
    skin = prism(line + inner[::-1], -sx / 2, sx / 2, 'x', 0.0)
    ends = [prism(line, s * (sx / 2 - 0.022) - 0.012, s * (sx / 2 - 0.022) + 0.012, 'x', 0.0) for s in (-1, 1)]
    return join(skin, *ends), line


def strongbox(m):
    """The strongbox: iron-bound oak, shut by day, and after hours open on what is in it."""
    X, W, D, H = 1.6, 0.80, 0.70, 0.52
    by, night, day = {}, {}, {}
    m.add('stone-wood-red', geo(tkit.carve(block(-W / 2, W / 2, 0.035, H, -D / 2, D / 2, bevel=0.006), block(-W / 2 + 0.03, W / 2 - 0.03, 0.09, H + 0.1, -D / 2 + 0.03, D / 2 - 0.03, bevel=0))).xf(shift(X, 0, 0)))
    m.add('stone-timber-dark', [geo(block(sx * (W / 2 - 0.05) - 0.05, sx * (W / 2 - 0.05) + 0.05, 0, 0.05, sz * (D / 2 - 0.05) - 0.05, sz * (D / 2 - 0.05) + 0.05, bevel=0)).xf(shift(X, 0, 0)) for sx in (-1, 1) for sz in (-1, 1)])
    C = shift(X, 0, 0)
    for x in (-0.27, 0.0, 0.27):
        for s in (-1, 1):
            slab(by, 'stone-iron', x - 0.026, x + 0.026, 0.03, H, s * (D / 2 + 0.0035) - 0.0045, s * (D / 2 + 0.0035) + 0.0045, C)
    for s in (-1, 1):
        for z in (-0.18, 0.18):
            slab(by, 'stone-iron', s * (W / 2 + 0.0035) - 0.0045, s * (W / 2 + 0.0035) + 0.0045, 0.03, H, z - 0.026, z + 0.026, C)
        for z in (-1, 1):                                               # corners shod in iron
            slab(by, 'stone-iron', s * (W / 2 - 0.033) - 0.040, s * (W / 2 - 0.033) + 0.040, 0.03, H, z * D / 2 - 0.008, z * D / 2 + 0.008, C)
            slab(by, 'stone-iron', s * W / 2 - 0.008, s * W / 2 + 0.008, 0.03, H, z * (D / 2 - 0.033) - 0.040, z * (D / 2 - 0.033) + 0.040, C)
    for h in (0.055, H - 0.025):
        for s in (-1, 1):
            slab(by, 'stone-iron', -W / 2 - 0.011, W / 2 + 0.011, h - 0.02, h + 0.02, s * D / 2 - 0.011, s * D / 2 + 0.011, C)
            slab(by, 'stone-iron', s * W / 2 - 0.011, s * W / 2 + 0.011, h - 0.02, h + 0.02, -D / 2, D / 2, C)
    m.add('stone-bronze', [geo(prism([(-0.05, 0.0), (-0.035, -0.055), (0, -0.075), (0.035, -0.055), (0.05, 0.0), (0.05, 0.075), (-0.05, 0.075)], D / 2 + 0.006, D / 2 + 0.014, 'z', 0.002)).xf(shift(X, 0.30, 0))])
    m.add('stone-dark', geo(join(cylinder(0.008, 0.004, (0, 0, 0), 12, 0), block(-0.0035, 0.0035, -0.022, 0, -0.002, 0.002, bevel=0))).xf(shift(X, 0.292, D / 2 + 0.015)))
    for s in (-1, 1):
        m.add('stone-iron', [geo(bow([(0, 0.0, -0.075), (0.028, -0.045, -0.065), (0.030, -0.062, 0.0), (0.028, -0.045, 0.065), (0, 0.0, 0.075)], 0.0085, 2, 5)).xf(shift(X + s * (W / 2 + 0.006), 0.30, 0) @ rot('y', 0 if s > 0 else 180))])
        studs(by, [(X + s * (W / 2 + 0.008), y, z) for y in (0.10, 0.22, 0.38) for z in (-0.18, 0.18)], (s, 0, 0), 0.010)
        studs(by, [(X + s * (W / 2 + 0.008), 0.30, z) for z in (-0.075, 0.075)], (s, 0, 0), 0.016)
    studs(by, [(X + x, y, D / 2 + 0.007) for x in (-0.27, 0.27) for y in (0.10, 0.20, 0.30, 0.39)], (0, 0, 1), 0.010)
    studs(by, [(X + x, 0.30 + y, D / 2 + 0.013) for x in (-0.037, 0.037) for y in (-0.03, 0.06)], (0, 0, 1), 0.007, 'stone-gold')
    # the lid, one shape at two angles
    boards, line = lidded(W + 0.016, D + 0.02, 0.0, 0.17)
    lid = geo(boards)
    bands = []
    for x in (-0.27, 0.0, 0.27):
        bands.append(loft([[(x + e, y + h * (1 if h else -0.004), z) for e, h in ((-0.026, 0), (0.026, 0), (0.026, 0.007), (-0.026, 0.007))] for z, y in line]))
    bands.append(block(-0.028, 0.028, -0.085, 0.012, D + 0.016, D + 0.028, bevel=0.004))
    bound = tkit.merge([geo(b) for b in bands])
    for layer, turn_, put in (('day', 0, day), ('night', -106, night)):
        L = shift(X, H + 0.002, -D / 2 - 0.008) @ rot('x', turn_)
        m.add('stone-wood-red', lid.xf(L), layer)
        m.add('stone-iron', bound.xf(L), layer)
        here = {}
        for x in (-0.27, 0.0, 0.27):
            for z, y in line[1:-1:2]:
                studs(here, [(x, y + 0.006, z)], (0, 0.17 * math.cos(math.pi * z / D * 0.98), -math.cos(math.pi * z / D) * 0.35 + 1e-4), 0.010)
        for key, mats in here.items():
            put.setdefault(key, []).extend(L @ M for M in mats)
    lay(m, 'shell', by)
    lay(m, 'day', day)
    lay(m, 'night', night)
    return X, W, D, H


def hoard(m, X, W, D, H):
    """What is in the strongbox after hours: struck coin heaped to where the drake lies, cups and plate in it, and some spilt."""
    r = tkit.rng('hoard')
    top = 0.925
    away = lambda x, z: min(1.0, ((x / 0.374) ** 4 + (z / 0.320) ** 4) ** 0.25)
    high = lambda x, z: H - 0.03 + (top - H + 0.03) * (0.62 * (1 - away(x, z)) + 0.38 * (1 - away(x, z) ** 2) ** 0.8)
    square = lambda v: math.copysign(abs(v) ** 0.70, v)
    heap = lambda f, a: (0.374 * f * square(math.sin(a)), 0.320 * f * square(math.cos(a)))
    m.add('stone-gold', geo(loft([[(x, y - 0.012, z) for x, z in (heap(f, TAU * i / 22) for i in range(22)) for y in ((high(x, z),) if f < 1 else (H - 0.16,))] for f in (1.0, 0.985, 0.88, 0.72, 0.52, 0.30, 0.02)])).xf(shift(X, 0, 0)), 'night')
    by = {}
    for k in range(305):
        a, d = TAU * r.random(), r.random() ** 0.44
        x, z = heap(0.97 * d, a)
        e = 0.02
        n = (-(high(x + e, z) - high(x - e, z)) / (2 * e), 1.0, -(high(x, z + e) - high(x, z - e)) / (2 * e))
        q = 0.85
        n = (n[0] * q + 0.5 * (r.random() - 0.5), 1.0, n[2] * q + 0.5 * (r.random() - 0.5))
        by.setdefault(('stone-gold' if r.random() < 0.93 else 'stone-copper', 'heaped'), []).append(flora.outward((X + x, high(x, z) - 0.014 + 0.012 * r.random(), z), n, 1.12 + 0.16 * r.random(), 6.28 * r.random()))
    for k in range(56):                                                 # over the edge and on the ground, thickest at its foot
        a = TAU * r.random()
        d = 0.05 + 0.34 * r.random() ** 2.2
        sx, sz = math.sin(a), math.cos(a)
        f = min((W / 2 + d) / max(abs(sx), 1e-3), (D / 2 + d) / max(abs(sz), 1e-3))
        x, z = f * sx, f * sz
        if z < -0.40 or x < -0.62 and abs(z) < 0.42:
            continue
        by.setdefault(('stone-gold' if r.random() < 0.94 else 'stone-copper', 'heaped'), []).append(place(X + x, 0.001 + 0.004 * r.random(), z, 360 * r.random()) @ rot('x', 5 * (r.random() - 0.5)))
    lay(m, 'night', by)
    lay(m, 'night', {('stone-gold', 'goblet'): [shift(X - 0.27, 0.62, 0.20) @ rot('z', 24) @ rot('x', 14), shift(X + 0.62, 0.050, 0.24) @ rot('y', 35) @ rot('x', 86) @ size(0.95)]})
    crown = loft([[((0.078 + a) * math.sin(TAU * i / 24), y, (0.078 + a) * math.cos(TAU * i / 24)) for a, y in ((-0.002, 0), (0.002, 0), (0.002, 0.030 + 0.045 * (i % 4 == 0)), (-0.002, 0.030 + 0.045 * (i % 4 == 0)))] for i in range(24)], loop=True)
    C = shift(X + 0.02, 0.655, 0.258) @ rot('x', 40) @ rot('z', 8)
    m.add('stone-gold', geo(crown).xf(C), 'night')
    for k in range(5):
        a = TAU * k / 5
        m.add(('stone-petal-red', 'stone-glaze-green', 'stone-glaze-blue')[k % 3], geo(ball(0.008, (0, 0, 0), 1, (1, 1.2, 0.6))).xf(C @ rot('y', math.degrees(a)) @ shift(0, 0.016, 0.080)), 'night')
    m.add('stone-glaze-green', geo(ball(0.024, (0, 0, 0), 1, (1, 0.7, 0.8))).xf(shift(X - 0.10, 0.590, 0.275)), 'night')
    m.add('stone-petal-red', geo(ball(0.020, (0, 0, 0), 1, (1, 0.7, 0.9))).xf(shift(X - 0.17, 0.585, 0.262)), 'night')
    beads = {}
    for k in range(30):                                                 # a string of pearls over the front
        t = k / 29
        x = -0.36 + 0.24 * t
        y = max(high(x, 0.30) + 0.004, 0.0) if t < 0.45 else H + 0.02 - 0.17 * math.sin(math.pi * (t - 0.45) / 0.55) ** 0.8
        z = 0.31 + 0.055 * min(1.0, max(0.0, t - 0.35) / 0.12)
        beads.setdefault(('stone-wax', 'bead'), []).append(shift(X + x, y, z) @ size(0.0075))
    lay(m, 'night', beads)


def balance(m, x, z, y):
    """A money-changer's balance: a turned stand, a beam with a pointer, two pans on chains, one a little down."""
    m.add('stone-bronze', geo(lathe([(0, 0), (0.074, 0), (0.078, 0.006), (0.070, 0.016), (0.040, 0.026), (0.020, 0.036), (0.013, 0.060), (0.018, 0.075), (0.010, 0.095), (0.010, 0.22), (0.017, 0.235), (0.010, 0.250), (0.009, 0.41), (0.011, 0.432), (0.017, 0.444), (0, 0.464)], 14)).xf(shift(x, y, z)))
    ends = ((-1, 0.408), (1, 0.440))
    m.add('stone-bronze', bow([(x - 0.215, y + 0.408, z + 0.014), (x - 0.11, y + 0.440, z + 0.014), (x, y + 0.426, z + 0.014), (x + 0.11, y + 0.456, z + 0.014), (x + 0.215, y + 0.440, z + 0.014)], [0.0035, 0.0055, 0.0085, 0.0055, 0.0035], 3, 6))
    m.add('stone-gold', geo(prism([(-0.006, 0), (0.006, 0), (0.0, 0.085)], 0.011, 0.015, 'z')).xf(shift(x, y + 0.42, z) @ rot('z', 5)))
    by = {}
    for sx, up_ in ends:
        px, top, low = x + sx * 0.215, y + up_, y + up_ - 0.300
        by.setdefault(('stone-bronze', 'dish'), []).append(shift(px, low - 0.004, z + 0.014) @ size(0.0875))
        for a in (0.4, 0.4 + TAU / 3, 0.4 + 2 * TAU / 3):
            bar(by, 'stone-bronze', (px, top - 0.004, z + 0.014), (px + 0.082 * math.sin(a), low + 0.016, z + 0.014 + 0.082 * math.cos(a)), 0.0017)
        for k in range(6 if sx > 0 else 0):
            by.setdefault(('stone-gold', 'coin'), []).append(place(px + 0.018 * math.sin(2.2 * k), low + 0.002 + 0.0072 * k, z + 0.014 + 0.018 * math.cos(2.2 * k), 40 * k, 0.8))
    by.setdefault(('stone-bronze', 'weight'), []).append(shift(x - 0.215, y + 0.106, z + 0.014) @ size(1.15))
    lay(m, 'shell', by)


def counting_table():
    """The money-changer's table: green cloth, coin in three metals, an abacus, a balance, tablets, a ledger and a purse, and beside
    it the strongbox."""
    m = tkit.Model('mensa')
    W, D, T = 1.9, 0.9, 0.868
    by = {}
    # turned legs, a rail with a drawer in it, a top with a moulded edge
    m.add('stone-wood-red', [geo(turned_leg(0.775)).xf(shift(sx * 0.82, 0, sz * 0.34)) for sx in (-1, 1) for sz in (-1, 1)])
    m.add('stone-timber-dark', [block(-0.80, 0.80, 0.665, 0.785, sz * 0.355 - 0.012, sz * 0.355 + 0.012, bevel=0) for sz in (-1, 1)] + [block(sx * 0.835 - 0.012, sx * 0.835 + 0.012, 0.665, 0.785, -0.33, 0.33, bevel=0) for sx in (-1, 1)])
    for a, b in (((-0.82, 0.135, -0.31), (-0.82, 0.135, 0.31)), ((0.82, 0.135, -0.31), (0.82, 0.135, 0.31)), ((-0.81, 0.135, 0), (0.81, 0.135, 0))):
        bar(by, 'stone-timber-dark', a, b, 0.021)
    edge = [(-0.05, 0.785), (-0.022, 0.785), (-0.018, 0.797), (-0.004, 0.806), (0.0, 0.822), (0.0, 0.846), (-0.006, 0.856), (-0.05, 0.858)]
    m.add('stone-wood-red', [tkit.ring_moulding(edge, -W / 2, W / 2, -D / 2, D / 2), tkit.dice(block(-W / 2 + 0.03, W / 2 - 0.03, 0.80, 0.8565, -D / 2 + 0.03, D / 2 - 0.03, bevel=0), 0.32)])
    m.add('stone-wood-red', block(-0.24, 0.24, 0.680, 0.775, 0.360, 0.378, bevel=0.005))
    m.add('stone-bronze', [move(turn(lathe([(0, 0), (0.007, 0.002), (0.006, 0.010), (0.014, 0.020), (0.012, 0.028), (0, 0.031)], 16), 'x', 90), x, 0.728, 0.376) for x in (-0.14, 0.14)])
    # the cloth: over the client's side in soft folds, a border and a fringe on it
    nx = 26
    x0, x1 = -0.86, 0.86
    top = [[(x0 + (x1 - x0) * i / nx, T - 0.0015 * (i % 3 == 1), z) for z in (-0.37, 0.05, 0.36, 0.452)] for i in range(nx + 1)]
    fall = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        w = 0.010 + 0.010 * math.sin(x * 21) + 0.004 * math.sin(x * 37 + 1)
        fall.append([(x, T - 0.012, 0.462), (x, T - 0.05, 0.466 + 0.5 * w), (x, T - 0.13, 0.468 + w), (x, T - 0.175 + 0.006 * math.sin(x * 11), 0.468 + 1.25 * w)])
    line = [a + b for a, b in zip(top, fall)]
    cloth = loft([row + [(x, y - (0.007 if k < 3 else 0.002), z - (0.0 if k < 3 else 0.004)) for k, (x, y, z) in reversed(list(enumerate(row)))] for row in line])
    m.add('stone-cloth-green', cloth)

    def strip(j0, t0, t1, off, mat):
        ring_ = []
        for i in range(nx + 1):
            a, b = Vector(line[i][j0]), Vector(line[i][j0 + 1])
            p, q = a.lerp(b, t0), a.lerp(b, t1)
            ring_.append([tuple(v + Vector(o)) for v, o in ((p, (0, 0, -0.001)), (p, (0, 0, off)), (q, (0, 0, off)), (q, (0, 0, -0.001)))])
        m.add(mat, loft(ring_))
    strip(5, 0.25, 0.45, 0.0035, 'stone-cloth-ochre')
    strip(5, 0.85, 1.0, 0.004, 'stone-cloth-ochre')
    for x_, x__, z_, z__ in ((x0 + 0.045, x1 - 0.045, -0.335, -0.322), (x0 + 0.045, x1 - 0.045, 0.402, 0.415), (x0 + 0.045, x0 + 0.058, -0.322, 0.402), (x1 - 0.058, x1 - 0.045, -0.322, 0.402)):
        slab(by, 'stone-cloth-ochre', x_, x__, T - 0.002, T + 0.0022, z_, z__)
    for i in range(3 * nx):
        a, b = Vector(line[i // 3][6]), Vector(line[min(nx, i // 3 + 1)][6])
        p = a.lerp(b, (i % 3) / 3 + 0.1)
        by.setdefault(('stone-cloth-ochre', 'thrum'), []).append(shift(p.x, p.y, p.z) @ rot('z', 9 * math.sin(i * 2.7)) @ size(1, 0.9 + 0.2 * math.sin(i * 1.3), 1))
    # coin: gold nearest his hand, silver, copper; round, one by one, and none quite over the one below
    r = tkit.rng('stacks')
    heights = ((3, 6, 2, 7, 4, 3), (8, 4, 9, 5, 7, 2), (5, 10, 6, 3, 8, 4))
    for k, row in enumerate(heights):
        for i, n in enumerate(row):
            x, z = -0.72 + 0.098 * i + 0.022 * (r.random() - 0.5), -0.21 + 0.100 * k + 0.020 * (r.random() - 0.5) + 0.010 * (i % 2)
            mat = 'stone-gold' if i >= 3 else 'stone-fish' if i >= 1 else 'stone-copper'
            s = 1.0 if mat == 'stone-gold' else 1.12 if mat == 'stone-fish' else 1.22
            for j in range(n):
                by.setdefault((mat, 'coin' if j == n - 1 else 'stacked'), []).append(place(x + 0.005 * (r.random() - 0.5), T + 0.0088 * j, z + 0.005 * (r.random() - 0.5), 360 * r.random(), (s, 0.96, s)))
    for j in range(4):                                                  # the one he is adding to
        by.setdefault(('stone-gold', 'coin' if j == 3 else 'stacked'), []).append(place(-0.10 + 0.003 * math.sin(j * 3), T + 0.0088 * j, -0.205, 70 * j, (1.0, 0.96, 1.0)))
    for x, z, mat in ((-0.02, 0.05, 'gold'), (0.03, 0.15, 'gold'), (-0.05, 0.13, 'fish'), (0.02, -0.04, 'gold'), (-0.76, 0.115, 'copper'), (-0.70, 0.150, 'copper'), (-0.04, 0.21, 'copper')):
        by.setdefault(('stone-' + mat, 'coin'), []).append(place(x, T + 0.001, z, 360 * r.random()))
    by.setdefault(('stone-fish', 'coin'), []).append(shift(-0.655, T + 0.012, 0.128) @ rot('z', 26))
    by.setdefault(('stone-gold', 'coin'), []).append(shift(-0.185, T + 0.0145, 0.02) @ rot('z', -28))
    # the abacus: a wooden frame, a bar across it, beads worn round on bronze rods
    slab(by, 'stone-timber-dark', 0.10, 0.62, T + 0.001, T + 0.008, -0.20, 0.20)
    for z in (-0.19, -0.075, 0.19):
        slab(by, 'stone-timber-dark', 0.10, 0.62, T + 0.001, T + 0.031, z - 0.011, z + 0.011)
    for x in (0.11, 0.61):
        slab(by, 'stone-timber-dark', x - 0.011, x + 0.011, T + 0.001, T + 0.0325, -0.202, 0.202)
        for z in (-0.188, 0.188):
            slab(by, 'stone-bronze', x - 0.016, x + 0.016, T + 0.029, T + 0.0345, z - 0.016, z + 0.016)
    for i in range(8):
        x = 0.153 + 0.0592 * i
        by.setdefault(('stone-bronze', 'rod'), []).append(shift(x, T + 0.0205, 0) @ size(0.0022, 0.0022, 0.37))
        up_, one = (i * 5 + 2) % 4, (i * 3) % 5
        zs = [-0.092 - 0.0165 * k if k < one % 2 else -0.176 + 0.0165 * (1 - k) for k in range(2)]
        zs += [-0.056 + 0.0165 * k if k < up_ else 0.171 - 0.0165 * (4 - k) for k in range(5)]
        for z in zs:
            by.setdefault(('stone-wax' if i % 2 else 'stone-bronze', 'bead'), []).append(shift(x, T + 0.0205, z) @ rot('x', 90) @ size(0.0165, 0.0095, 0.0165))
    balance(m, 0.76, 0.10, T)
    # weights in their block
    m.add('stone-timber', block(0.66, 0.88, T, T + 0.022, -0.27, -0.20, bevel=0.005))
    for k in range(5):
        s = 0.55 + 0.17 * k
        by.setdefault(('stone-bronze', 'weight'), []).append(shift(0.683 + 0.042 * k, T + 0.018, -0.235) @ size(s))
    # tablets of wax with a reckoning scratched in them, and the pen
    for k, x in enumerate((-0.555, -0.405)):
        P = place(-0.48, T + 0.001, 0.285, 9) @ shift(x + 0.48, 0, 0)
        slab(by, 'stone-wood-worn', -0.070, 0.070, 0, 0.004, -0.095, 0.095, P)
        for s in (-1, 1):
            slab(by, 'stone-wood-worn', -0.070, 0.070, 0, 0.0105, s * 0.088 - 0.007, s * 0.088 + 0.007, P)
            slab(by, 'stone-wood-worn', s * 0.063 - 0.007, s * 0.063 + 0.007, 0, 0.0100, -0.09, 0.09, P)
        slab(by, 'stone-petal-red' if k else 'stone-soot', -0.057, 0.057, 0.002, 0.0068, -0.082, 0.082, P)
        for j in range(6 if k == 0 else 4):
            by.setdefault(('stone-wax', 'stroke'), []).append(P @ shift(-0.006 + 0.004 * (j % 2), 0.0066, -0.062 + 0.022 * j) @ size(0.080 - 0.018 * ((j * 3) % 4) / 3, 1, 1))
    bar(by, 'stone-bronze', (-0.360, T + 0.0145, 0.245), (-0.302, T + 0.0145, 0.365), 0.0032)
    # the ledger, open, its leaves risen from the spine
    from polish.south import wares
    P = place(-0.135, T + 0.001, 0.318, -7)
    m.add('stone-leather', geo(block(-0.158, 0.158, 0, 0.006, -0.112, 0.112, bevel=0.002)).xf(P))
    for s in (-1, 1):
        leaf = [(s * 0.150 * t, 0.0105 + 0.022 * math.sin(math.pi * min(1.0, t * 0.90 + 0.02)) ** 0.7 * (1 - 0.45 * t)) for t in (0.0, 0.08, 0.2, 0.4, 0.6, 0.8, 1.0)]
        m.add('stone-paper', geo(prism(leaf + [(s * 0.150, 0.005), (0.0, 0.005)], -0.104, 0.104, 'z')).xf(P))
        at = [(n, shift(s * 0.078 - 0.062, 0, 0) @ S) for n, S in wares.words(14, 0.124, 0.0135, ('bank', s), 0.40)]
        wares.write_(m, 'stone-dark', wares.written(P @ shift(0, 0, -0.096), at, lambda x, leaf=leaf: float(np.interp(abs(x), [abs(q) for q, _ in leaf], [y for _, y in leaf])), s))
    m.add('stone-petal-red', geo(block(0.004, 0.010, 0.0125, 0.0225, 0.02, 0.135, bevel=0)).xf(P))
    # ink, a purse with its string drawn, and a lamp
    m.add('stone-glaze-blue', geo(lathe([(0, 0), (0.026, 0), (0.031, 0.008), (0.029, 0.030), (0.017, 0.037), (0.019, 0.043), (0.012, 0.043), (0.011, 0.030), (0, 0.028)], 20)).xf(shift(0.085, T, 0.30)))
    m.add('stone-petal-white', geo(tube([(0, 0.020, 0), (0.018, 0.075, 0.010), (0.045, 0.150, 0.022), (0.060, 0.185, 0.028)], [0.0012, 0.004, 0.009, 0.001], 6)).xf(shift(0.085, T, 0.30)))
    purse = [(0, 0.0), (0.045, 0.0), (0.062, 0.012), (0.066, 0.034), (0.050, 0.060), (0.022, 0.077), (0.020, 0.083), (0.034, 0.102), (0.029, 0.104), (0.014, 0.088), (0, 0.086)]
    bag = loft([[(R * (1 + (0.10 if y > 0.05 else 0.03) * math.sin(6 * a)) * math.sin(a), y, R * (1 + (0.10 if y > 0.05 else 0.03) * math.sin(6 * a)) * math.cos(a)) for a in (TAU * i / 18 for i in range(18))] for R, y in [(max(R, 0.002), y) for R, y in purse]])
    m.add('stone-leather', geo(bag).xf(place(0.50, T, 0.315, 20)))
    by.setdefault(('stone-rope', 'eye'), []).extend([shift(0.50, T + 0.079, 0.315) @ size(0.0195), shift(0.50, T + 0.083, 0.315) @ size(0.0185)])
    bar(by, 'stone-rope', (0.519, T + 0.080, 0.325), (0.552, T + 0.006, 0.352), 0.0024)
    bar(by, 'stone-rope', (0.552, T + 0.006, 0.352), (0.590, T + 0.005, 0.372), 0.0024)
    for x, z in ((0.40, 0.335), (0.375, 0.300), (0.425, 0.285)):
        by.setdefault(('stone-fish', 'coin'), []).append(place(x, T + 0.001, z, 77 * x))
    L = shift(0.30, T, 0.325) @ rot('y', 205)
    m.add('stone-clay', geo(join(lathe([(0, 0), (0.034, 0), (0.038, 0.005), (0.056, 0.020), (0.052, 0.034), (0.030, 0.040), (0.026, 0.035), (0.012, 0.034), (0, 0.030)], 16), bow([(0.040, 0.016, 0), (0.070, 0.022, 0), (0.092, 0.027, 0)], [0.022, 0.016, 0.013], 2, 8), geo_ring())).xf(L))
    m.add('stone-soot', geo(ball(0.0075, (0.092, 0.036, 0), 1, (1, 0.7, 1))).xf(L))
    m.add('lit-lamp', geo(lathe([(0, 0), (0.006, 0.006), (0.0075, 0.016), (0.003, 0.034), (0, 0.045)], 10)).xf(L @ shift(0.092, 0.033, 0)), 'night')
    X, w, d, h = strongbox(m)
    hoard(m, X, w, d, h)
    m.light((1.6, 1.3, 0.6), 'lit-lamp', 60.0, 0.3, 'night')
    m.anchor('banker', -0.1, 0, -0.75, 0)
    m.anchor('client', 0.3, 0, 1.3, 180)
    m.anchor('hoard', 1.6, 0.95, 0.0, 200)
    lay(m, 'shell', by)
    return finished(m)


def geo_ring():
    """A lamp's ear."""
    return bow([(-0.050, 0.018, 0), (-0.078, 0.026, 0), (-0.080, 0.044, 0), (-0.056, 0.040, 0), (-0.044, 0.030, 0)], 0.0055, 2, 5)


# -- the tavern

def stool(by, kind, M, h=0.462):
    """Three ways to make a stool, laid at M: a dished round of elm on splayed legs, a square one with rungs, and one with a seat of
    rush wound on its frame. Its seat is at h."""
    here = {}
    if kind == 0:
        here[('stone-wood-worn', 'seat')] = [shift(0, h - 0.045, 0)]
        feet = [(math.sin(a), math.cos(a)) for a in (0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3)]
        for x, z in feet:
            bar(here, 'stone-timber', (0.186 * x, 0, 0.186 * z), (0.105 * x, h - 0.02, 0.105 * z), 0.021, 'leg')
        for (ax, az), (bx, bz) in zip(feet, feet[1:] + feet[:1]):
            bar(here, 'stone-timber', (0.157 * ax, h * 0.34, 0.157 * az), (0.157 * bx, h * 0.34, 0.157 * bz), 0.010)
    else:
        wood = 'stone-timber-dark' if kind == 1 else 'stone-wood-red'
        out = 0.172
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            bar(here, wood, (sx * out, 0, sz * out), (sx * (0.135 if kind == 1 else out), h - 0.03 if kind == 1 else h + 0.010, sz * (0.135 if kind == 1 else out)), 0.022, 'leg')
        f = 0.160 if kind == 1 else out
        for s, y in ((-1, 0.15), (1, 0.12)):
            bar(here, wood, (-f, y, s * f), (f, y, s * f), 0.011)
            bar(here, wood, (s * f, y + 0.07, -f), (s * f, y + 0.07, f), 0.011)
        if kind == 1:
            here[('stone-timber', 'square-seat')] = [shift(0, h - 0.040, 0)]
        else:
            for k in range(7):
                q = 0.166 * (1 - k / 7.4)
                here.setdefault(('stone-straw', 'rush'), []).append(shift(0, h - 0.012 - 0.0014 * k, 0) @ size(q, 1, q))
            slab(here, 'stone-straw', -0.16, 0.16, h - 0.034, h - 0.020, -0.16, 0.16)
    for key, mats in here.items():
        by.setdefault(key, []).extend(M @ A for A in mats)


def mug():
    """A mug of staves, hollow, about the middle of its foot."""
    n = 24
    out = lambda i: 0.0535 - (0.0016 if i % 4 == 0 else 0.0)
    return loft([[((out(i) * f + e) * math.sin(TAU * i / n), y, (out(i) * f + e) * math.cos(TAU * i / n)) for i in range(n)] for f, e, y in ((1.03, 0, 0.0), (0.97, 0, 0.130), (0.97, -0.008, 0.131), (0.97, -0.012, 0.030))])


def tankard(m, M, layer, full=0.115):
    """A mug held by its hoops, with what is in it."""
    by = {('stone-wood-worn', 'mug'): [M], ('stone-wood-worn', 'grip'): [M]}
    for y in (0.022, 0.104):
        band(by, 'stone-iron', 0.0545 - 0.012 * (y - 0.02), y, 0.011, M)
    if full:
        by[('stone-glaze-honey', 'bar')] = [M @ shift(0, full - 0.004, 0) @ size(0.0450, 0.004, 0.0450)]
    lay(m, layer, by)


def candle(m, x, y, z, tall, layer='night'):
    """A candle in a bronze dish with a ring to carry it by, wax run down its side."""
    M = place(x, y, z, 35)
    lay(m, layer, {('stone-bronze', 'dish'): [M @ size(0.062)], ('stone-bronze', 'ear'): [M], ('stone-bronze', 'band'): [M @ shift(0, 0.022, 0) @ size(0.0165, 0.032, 0.0165)]})
    n = 10
    m.add('stone-wax', geo(loft([[(R * (1 + e * max(0.0, math.sin(2 * a + y * 30))) * math.sin(a), y, R * (1 + e * max(0.0, math.sin(2 * a + y * 30))) * math.cos(a)) for a in (TAU * i / n for i in range(n))] for R, y, e in ((0.0128, 0.030, 0.0), (0.0126, tall * 0.4, 0.05), (0.0122, tall - 0.012, 0.10), (0.0112, tall - 0.002, 0.10), (0.0075, tall - 0.004, 0.0), (0.0005, tall - 0.005, 0.0))])).xf(M), layer)
    drips = []
    for a, top, low in ((0.4, tall - 0.004, tall * 0.42), (3.3, tall - 0.003, 0.040)):
        drips.append(tube([(0.0118 * math.sin(a), top, 0.0118 * math.cos(a)), (0.0140 * math.sin(a), low, 0.0140 * math.cos(a)), (0.0135 * math.sin(a), low - 0.004, 0.0135 * math.cos(a))], [0.0020, 0.0040, 0.0012], 5))
    stains(m, layer, 'stone-wax', ((0.026, 0.0125, -0.012, 0.017, 0.013, 2),), M)
    m.add('stone-wax', [geo(d).xf(M) for d in drips], layer)
    m.add('stone-soot', geo(tube([(0, tall - 0.006, 0), (0.001, tall + 0.008, 0)], 0.0012, 5)).xf(M), layer)
    m.add('lit-lamp', geo(lathe([(0, 0), (0.0055, 0.006), (0.0072, 0.016), (0.0035, 0.034), (0, 0.048)], 12)).xf(M @ shift(0, tall + 0.002, 0)), layer)


def geo_ear():
    return bow([(0.056, 0.012, 0), (0.080, 0.020, 0), (0.092, 0.036, 0), (0.078, 0.046, 0), (0.060, 0.030, 0), (0.057, 0.016, 0)], 0.0035, 2, 5)


def dealt(by, M, face=None):
    """A card at M, its back up, or its face with plain shapes of colour: face is (colour, how many)."""
    by.setdefault(('stone-paper', 'card'), []).append(M)
    if face is None:
        by.setdefault(('stone-petal-violet', 'back'), []).append(M @ shift(0, 0.0016, 0))
        by.setdefault(('stone-petal-gold', 'lozenge'), []).append(M @ shift(0, 0.0034, 0) @ size(0.016, 1, 0.026))
        return
    mat, n = face
    spots = {1: ((0, 0),), 2: ((0, -0.022), (0, 0.022)), 3: ((0, -0.028), (0, 0), (0, 0.028)), 4: ((-0.014, -0.024), (0.014, -0.024), (-0.014, 0.024), (0.014, 0.024)), 5: ((-0.014, -0.026), (0.014, -0.026), (0, 0), (-0.014, 0.026), (0.014, 0.026))}[n]
    for x, z in spots:
        by.setdefault((mat, 'lozenge' if mat != 'stone-soot' else 'pip'), []).append(M @ shift(x, 0.0018, z) @ (size(0.020, 1, 0.029) if n == 1 else size(0.0085, 1, 0.0115)))


def bread_board(m, M, layer, by):
    """What is left of supper: a heel of bread, a wedge of cheese and the knife."""
    m.add('stone-wood-grey', geo(join(block(-0.13, 0.13, 0, 0.014, -0.08, 0.08, bevel=0.004), block(0.12, 0.19, 0, 0.014, -0.02, 0.02, bevel=0))).xf(M), layer)
    here = {}
    loaves(here, place(-0.055, 0.014, 0.0, 130) @ size(0.72), 'torn')
    crumbs(here, 'stone-cheese', 0.02, 0.014, 0.02, 0.09, 14, layer, 0.004)
    for key, mats in here.items():
        by.setdefault(key, []).extend(M @ A for A in mats)
    m.add('stone-cheese', geo(prism([(0.0, -0.030), (0.080, -0.008), (0.078, 0.020), (0.0, 0.0)], 0.014, 0.050, 'y', 0.002)).xf(M @ shift(0.030, 0, -0.030)), layer)
    K = M @ shift(0.02, 0.019, 0.050) @ rot('y', 24)
    slab(by, 'stone-iron', 0.0, 0.105, -0.001, 0.001, -0.008, 0.008, K)
    bar(by, 'stone-horn', tuple((K @ np.array([-0.075, 0.002, 0, 1]))[:3]), tuple((K @ np.array([0, 0.002, 0, 1]))[:3]), 0.0085, 'leg')


def table_set(w=1.5, d=0.9, stools=3, seed=0):
    """A tavern table with its stools: 'tavern2' is a round top on a cask with the game over and a stool gone down, any other a long
    one of planks with the game going on. By day counters on a board; after hours cards, mugs and a candle."""
    return cask_table(w, seed) if seed == 'tavern2' else long_table(w, d, stools, seed)


def long_table(w, d, stools, seed):
    m = tkit.Model('table-%s' % (seed,))
    T = 0.765
    r = tkit.rng(('table', seed))
    inner = w / 2 - 0.085
    for k in range(4):                                                  # planks close laid between two end boards, their edges rubbed down
        z0, z1 = -d / 2 + d * k / 4, -d / 2 + d * (k + 1) / 4
        b = tkit.dice(block(-inner + 0.001, inner - 0.001, T - 0.046, T - 0.0015 * (k % 2), z0 + 0.0012, z1 - 0.0012, bevel=0.005), 0.36)
        m.add('stone-wood-worn', b)
    m.add('stone-wood-worn', [(tkit.dice(block(min(s * inner, s * (w / 2 + 0.05)), max(s * inner, s * (w / 2 + 0.05)), T - 0.050, T + 0.001, -d / 2 - 0.004, d / 2 + 0.004, bevel=0.009), 0.40)) for s in (-1, 1)])
    frame = []
    for sx in (-1, 1):
        x = sx * (w / 2 - 0.16)
        frame += [block(x - 0.045, x + 0.045, 0, 0.07, -d / 2 + 0.13, d / 2 - 0.13, bevel=0.016), block(x - 0.035, x + 0.035, T - 0.125, T - 0.048, -d / 2 + 0.05, d / 2 - 0.05, bevel=0),
                  prism([(-0.11, 0.07), (0.11, 0.07), (0.075, 0.16), (0.062, 0.36), (0.075, 0.54), (0.13, T - 0.125), (-0.13, T - 0.125), (-0.075, 0.54), (-0.062, 0.36), (-0.075, 0.16)], x - 0.024, x + 0.024, 'x')]
    frame += [block(-w / 2 + 0.07, w / 2 - 0.07, 0.255, 0.335, -0.018, 0.018, bevel=0.007)]
    m.add('stone-timber', frame)
    m.add('stone-timber-dark', [geo(prism([(-0.014, -0.055), (0.014, -0.055), (0.010, 0.055), (-0.010, 0.055)], -0.024, 0.024, 'z')).xf(shift(sx * (w / 2 - 0.112), 0.295, 0)) for sx in (-1, 1)])      # the wedges that hold it together
    legs = {}
    for k, (x, z, yaw) in enumerate([(-w / 2 - 0.42, 0.0, 90), (w / 2 + 0.42, 0.0, 270), (0.0, d / 2 + 0.09, 180), (0.0, -d / 2 - 0.4, 0)][:stools]):
        stool(legs, k % 3, place(x, 0, z, (12, 40, 24)[k % 3]))
        m.anchor('seat%d' % k, x, 0.46, d / 2 + 0.4 if k == 2 else z, yaw)      # the third is pushed in under the table: whoever watches stands where it was
    lay(m, 'shell', legs)
    # an old stain
    stains(m, 'shell', 'stone-feather', ((-0.60, T + 0.0025, -0.30, 0.075, 0.05, 31),))
    by = {}
    # by day: the game half played, on a board with its own lid
    slab(by, 'stone-timber-dark', -0.295, 0.295, T, T + 0.017, -0.200, 0.200)
    for s in (-1, 1):
        slab(by, 'stone-timber-dark', -0.300, 0.300, T, T + 0.023, s * 0.196 - 0.008, s * 0.196 + 0.008)
        slab(by, 'stone-timber-dark', s * 0.292 - 0.0085, s * 0.292 + 0.0085, T, T + 0.0225, -0.200, 0.200)
    cell = 0.0455
    for i in range(12):
        for k in range(8):
            if (i + k) % 2:
                by.setdefault(('stone-marble', 'square'), []).append(shift((i - 5.5) * cell * 1.02, T + 0.0175, (k - 3.5) * cell) @ size(cell * 0.97, 1, cell * 0.95))
    board = T + 0.0195
    white = ((1, 1), (2, 3), (3, 2), (3, 5), (4, 4), (5, 6), (6, 3), (8, 5), (5, 1), (2, 6))
    black = ((10, 2), (9, 4), (8, 3), (7, 5), (7, 1), (9, 6), (6, 4), (10, 5), (5, 3))
    for mat, men in (('stone-petal-white', white), ('stone-glaze-blue', black)):
        for i, k in men:
            by.setdefault((mat, 'counter'), []).append(place((i - 5.5) * cell * 1.02 + 0.006 * (r.random() - 0.5), board, (k - 3.5) * cell + 0.006 * (r.random() - 0.5), 90 * r.random(), 0.0165))
    for k, (x, z) in enumerate(((0.345, -0.13), (0.372, -0.10), (0.350, -0.075), (0.385, -0.145))):         # taken
        by.setdefault(('stone-petal-white', 'counter'), []).append(place(x, T, z, 40 * k, 0.0165))
    for k, (x, z) in enumerate(((-0.350, -0.12), (-0.340, -0.075), (-0.350, -0.098))):
        by.setdefault(('stone-glaze-blue', 'counter'), []).append(place(x, T + (0.011 if k == 2 else 0), z, 40 * k, 0.0165))
    lay(m, 'day', by)
    m.add('stone-glaze-honey', geo(piece('beaker')).at(0.57, T, 0.2), 'day')      # in the hand of who sits there: both go with the stool
    m.add('stone-membrane', move(lathe([(0, 0.080), (0.050, 0.080), (0.050, 0.083), (0, 0.0835)], 16), 0.57, T, 0.2), 'day')
    jug = lathe([(0, 0), (0.048, 0), (0.052, 0.006), (0.050, 0.014), (0.078, 0.060), (0.082, 0.095), (0.066, 0.140), (0.034, 0.175), (0.044, 0.212), (0.040, 0.213), (0.028, 0.170), (0, 0.150)], 18)
    m.add('stone-glaze-green', geo(join(jug, bow([(0.036, 0.196, 0), (0.078, 0.196, 0), (0.104, 0.150, 0), (0.078, 0.095, 0)], [0.008, 0.0085, 0.008, 0.007], 3, 6))).xf(place(0.10, T, -0.335, 130)), 'day')
    here = {}
    bread_board(m, place(-0.02, T, 0.325, 14), 'day', here)
    here.setdefault(('stone-glaze-honey', 'dish'), []).append(shift(0.32, T, 0.335) @ size(0.069))
    for k in range(11):
        a, q = 2.4 * k, 0.044 * math.sqrt(k / 11)
        here.setdefault(('stone-fruit-green' if k % 3 else 'stone-fruit-plum', 'bead'), []).append(place(0.32 + q * math.sin(a), T + 0.020 + 0.012 * (k < 4), 0.335 + q * math.cos(a), 70 * k) @ rot('x', 70) @ size(0.0095, 0.0115, 0.0095))
    lay(m, 'day', here)
    stains(m, 'day', 'stone-membrane', ((0.62, T + 0.0035, -0.25, 0.085, 0.050, 14), (0.52, T + 0.003, -0.31, 0.020, 0.014, 15)))      # wine
    # after hours: a hand of cards half played
    by = {}
    red, dark, gold, blue = 'stone-petal-red', 'stone-soot', 'stone-petal-gold', 'stone-glaze-blue'
    for k, (x, z, yaw, face) in enumerate(((-0.02, -0.07, 12, (red, 3)), (0.055, -0.03, -24, (dark, 5)), (-0.10, -0.01, 68, (blue, 2)), (-0.24, -0.09, 8, (gold, 4)), (-0.255, 0.02, -6, (red, 5)), (0.38, -0.13, 82, (dark, 2)), (0.16, 0.06, 30, (blue, 1)))):
        dealt(by, place(x, T + 0.0025 + 0.0045 * (k % 3), z, yaw), face)
    for k in range(8):                                                  # the pack, not quite square
        by.setdefault(('stone-paper', 'card'), []).append(place(0.02 + 0.003 * r.random(), T + 0.002 + 0.0028 * k, 0.215 + 0.003 * r.random(), 96 + 5 * r.random()))
    dealt(by, place(0.022, T + 0.026, 0.216, 101))
    for x, z, yaw in ((-0.33, 0.33, 20), (0.60, 0.06, 70), (-0.60, -0.10, -40)):
        dealt(by, place(x, T + 0.003, z, yaw))
    for k in range(9):                                                  # what is staked
        by.setdefault(('stone-gold' if k % 3 else 'stone-fish', 'coin'), []).append(place(0.17 + 0.030 * math.sin(2.1 * k) * (k > 3), T + 0.001 + 0.0086 * min(k, 3) * (k < 4), -0.19 + 0.045 * math.cos(2.1 * k) * (k > 3), 50 * k, 0.72))
    m.add('lit-violet', geo(block(-0.031, 0.031, 0, 0.003, -0.046, 0.046, bevel=0)).xf(place(0.20, T + 0.014, -0.045, -14)), 'night')           # the card in play
    m.add('stone-petal-violet', geo(piece('lozenge')).xf(place(0.20, T + 0.0172, -0.045, -14) @ size(0.019, 1, 0.029)), 'night')
    tankard(m, place(-0.57, T, 0.25, 0), 'night')
    tankard(m, place(0.52, T, -0.20, 200), 'night', 0.09)
    bread_board(m, place(-0.06, T, -0.335, -10), 'night', by)
    stains(m, 'night', 'stone-glaze-honey', ((0.44, T + 0.0035, -0.27, 0.060, 0.035, 24), (-0.40, T + 0.0035, 0.32, 0.030, 0.022, 25)))
    lay(m, 'night', by)
    candle(m, 0.3, T, 0.28, 0.165)
    m.light((0.3, 1.0, 0.28), 'lit-lamp', 18.0, 0.04, 'night')
    return finished(m)


def cask_table(w, seed):
    m = tkit.Model('table-%s' % (seed,))
    T, R = 0.765, 0.52
    # the cask: staves, hoops, a bung
    n = 30
    prof = [(0.0, 0.875), (0.03, 0.90), (0.18, 0.965), (0.35, 1.0), (0.52, 0.965), (0.66, 0.905), (0.70, 0.88)]
    skin = geo(loft([[(0.315 * f * (0.988 if i % 3 == 0 else 1.0) * math.sin(TAU * i / n), y, 0.315 * f * (0.988 if i % 3 == 0 else 1.0) * math.cos(TAU * i / n)) for i in range(n)] for y, f in prof], caps=False))
    wide = np.floor((np.degrees(np.arctan2(*skin.V[skin.L.reshape(-1, 4)].mean(axis=1)[:, [0, 2]].T)) % 360) / 36).astype(int)      # oak that has stood out: ten staves, three of them not yet silver
    brown = np.isin(wide, (1, 4, 8))
    for mat, some in (('stone-wood-grey', ~brown), ('stone-wood-worn', brown)):
        m.add(mat, tkit.Geo(skin.V, skin.L.reshape(-1, 4)[some].ravel(), skin.C[some]))
    iron = {}
    for y, f in ((0.055, 0.920), (0.20, 0.976), (0.51, 0.972), (0.645, 0.918)):
        band(iron, 'stone-iron', 0.315 * f, y, 0.036)
    bar(iron, 'stone-timber', (0.10, 0.35, 0.28), (0.10, 0.35, 0.325), 0.022)
    # its top: four boards cut to a round, battened below
    for k in range(4):
        z0, z1 = -R + 2 * R * k / 4 + 0.0015, -R + 2 * R * (k + 1) / 4 - 0.0015
        zs = np.linspace(z0, z1, 11 if k in (0, 3) else 6)
        edge = [(math.sqrt(max(0.0004, R * R - z * z)), z) for z in zs]
        b = tkit.dice(prism(edge + [(-x, z) for x, z in edge[::-1]], T - 0.042, T - 0.0012 * (k % 2), 'y', 0.005), 0.55)
        m.add('stone-wood-grey', b)
    m.add('stone-timber-dark', [block(x - 0.03, x + 0.03, T - 0.070, T - 0.040, -0.40, 0.40, bevel=0.005) for x in (-0.2, 0.2)])
    # one stool pulled out, the other knocked over by whoever lost
    m.anchor('seat0', -w / 2 - 0.35, 0.46, 0.0, 90)
    m.anchor('seat1', w / 2 + 0.35, 0.46, 0.0, 270)
    stool(iron, 2, place(-0.92, 0, 0.10, 21))
    stool(iron, 0, place(0.80, 0.183, 0.18, 35) @ rot('x', 97) @ shift(0, -0.24, 0))
    lay(m, 'shell', iron)
    by = {}
    # by day: dice, the cup they were thrown from, nuts, and the cup of wine that went over
    m.add('stone-leather', geo(lathe([(0, 0), (0.034, 0), (0.037, 0.004), (0.034, 0.05), (0.041, 0.095), (0.038, 0.095), (0.030, 0.05), (0, 0.010)], 16)).xf(shift(-0.17, T + 0.037, 0.13) @ rot('y', 50) @ rot('x', 87)), 'day')
    for x, z, yaw, up_ in ((-0.045, 0.20, 20, 3), (0.015, 0.155, 65, 5), (-0.02, 0.105, 40, 1)):
        M = place(x, T, z, yaw)
        by.setdefault(('stone-horn', 'die'), []).append(M @ size(0.017))
        for px, pz in {1: ((0, 0),), 3: ((-1, -1), (0, 0), (1, 1)), 5: ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1))}[up_]:
            by.setdefault(('stone-soot', 'pip'), []).append(M @ shift(0.0045 * px, 0.0172, 0.0045 * pz) @ size(0.0019, 0.6, 0.0019))
    m.add('stone-timber-dark', geo(block(-0.15, 0.15, 0, 0.016, -0.10, 0.10, bevel=0.004)).xf(place(0.17, T, -0.20, 28)), 'day')      # the board, pushed aside, its men swept off it
    for k in range(16):
        a, q = 2.4 * k, 0.05 + 0.125 * math.sqrt(k / 16)
        x, z = 0.17 + q * math.sin(a), -0.20 + q * math.cos(a) * 0.8
        lx, lz = (x - 0.17) * math.cos(0.489) - (z + 0.20) * math.sin(0.489), (x - 0.17) * math.sin(0.489) + (z + 0.20) * math.cos(0.489)
        if math.hypot(x, z) < 0.46:
            by.setdefault(('stone-petal-white' if k % 2 else 'stone-glaze-blue', 'counter'), []).append(place(x, T + (0.016 if abs(lx) < 0.15 and abs(lz) < 0.10 else 0.0), z, 31 * k, 0.0165))
    lay(m, 'day', {('stone-clay', 'beaker'): [shift(0.27, T + 0.054, 0.13) @ rot('y', 62) @ rot('x', 82), place(-0.36, T, 0.22)]})
    stains(m, 'day', 'stone-membrane', ((0.405, T + 0.003, 0.175, 0.085, 0.055, 41), (0.52, 0.004, 0.24, 0.055, 0.045, 42)))
    m.add('stone-membrane', bow([(0.462, T + 0.002, 0.205), (0.486, T - 0.001, 0.214), (0.4905, T - 0.02, 0.216), (0.491, T - 0.062, 0.216)], [0.006, 0.006, 0.0042, 0.0058], 2, 5), 'day')
    by.setdefault(('stone-glaze-green', 'dish'), []).append(shift(-0.27, T, -0.20) @ size(0.094))
    for k in range(13):                                                 # walnuts, and shells
        a, q = 2.4 * k, 0.060 * math.sqrt(k / 13)
        inside = k < 9
        by.setdefault(('stone-bark' if inside else 'stone-leather', 'nut'), []).append(place(-0.27 + (q if inside else 0.12 + 0.02 * (k % 3)) * math.sin(a), T + (0.012 + 0.014 * (k < 4) if inside else 0.0), -0.20 + (q if inside else 0.13) * math.cos(a), 80 * k) @ rot('x', 40 * k) @ size(0.0155 if inside else 0.011))
    crumbs(by, 'stone-bread', -0.05, T, -0.10, 0.30, 14, 'cask', 0.0045)
    lay(m, 'day', by)
    # after hours: the last hand shown, the rest thrown in, a mug on its side
    by = {}
    red, dark, gold, blue = 'stone-petal-red', 'stone-soot', 'stone-petal-gold', 'stone-glaze-blue'
    for k, face in enumerate(((gold, 1), (red, 5), (red, 4), (dark, 3), (blue, 2))):
        a = (k - 2) * 17
        dealt(by, place(-0.26, T + 0.0025 + 0.0040 * k, 0.03, 90 + a) @ shift(0, 0, -0.075), face)
    for k, (x, z, yaw, face) in enumerate(((0.05, -0.10, 40, None), (0.11, -0.04, 95, (dark, 4)), (0.02, 0.02, -20, None), (0.13, -0.17, 10, (blue, 5)), (0.0, -0.21, 70, (red, 2)), (0.09, 0.07, 150, None), (-0.06, -0.14, 125, (dark, 2)), (0.03, 0.12, 35, (gold, 3)))):
        dealt(by, place(x, T + 0.0025 + 0.0045 * (k % 4), z, yaw), face)
    m.add('lit-violet', geo(block(-0.031, 0.031, 0, 0.003, -0.046, 0.046, bevel=0)).xf(place(0.055, T + 0.023, -0.03, 65)), 'night')
    m.add('stone-petal-violet', geo(piece('lozenge')).xf(place(0.055, T + 0.0262, -0.03, 65) @ size(0.019, 1, 0.029)), 'night')
    for k in range(14):
        n_ = k % 7
        by.setdefault(('stone-gold' if k < 7 else 'stone-fish', 'coin'), []).append(place(-0.10 + (0.06 if k > 6 else 0.0) + 0.003 * math.sin(k * 5), T + 0.001 + 0.0087 * n_ * (n_ < 5), 0.285 + (0.045 * (n_ - 4) if n_ > 4 else 0) * (1 if k < 7 else -1) * 0.8, 50 * k, 0.75))
    tankard(m, place(-0.33, T, -0.22, 150), 'night', 0.05)
    tankard(m, shift(0.21, T + 0.053, -0.30) @ rot('y', 100) @ rot('x', 88) @ rot('y', 100), 'night', 0)
    stains(m, 'night', 'stone-glaze-honey', ((0.365, T + 0.003, -0.265, 0.090, 0.052, 51), (0.46, 0.004, -0.33, 0.055, 0.045, 52)))
    m.add('stone-glaze-honey', bow([(0.420, T + 0.002, -0.290), (0.436, T - 0.001, -0.300), (0.4385, T - 0.02, -0.302), (0.439, T - 0.050, -0.302)], [0.006, 0.006, 0.0042, 0.0058], 2, 5), 'night')
    lay(m, 'night', by)
    candle(m, 0.3, T, 0.28, 0.085)
    m.light((0.3, 1.0, 0.28), 'lit-lamp', 18.0, 0.04, 'night')
    return finished(m)


# -- taking the others' places

_cast = cast_place.cast


def cast():
    """The boards' cast, the money-changer's box of a stool made a stool."""
    out = _cast()
    for model, *_ in out:
        if model.name == 'stool':
            model.parts, by = {}, {}
            stool(by, 1, np.eye(4), 0.46)
            lay(model, 'shell', by)
            finished(model)
    return out


def install():
    props.forge, props.oven, props.counting_table, props.table_set = forge, oven, counting_table, table_set
    cast_place.cast = cast
