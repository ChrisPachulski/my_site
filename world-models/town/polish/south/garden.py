# The walled garden from arm's reach, in place of places.py's garden() and districts/south_garden.py's planting: the gate in the street wall and its two
# leaves, walls painted as a Pompeian court's are with two garden views among the red panels, trellis and what climbs it, four beds that are four
# gardens, the pool, the pergola and its vine, a potter's bench and a barrow at the ends of the walk, and after hours the mushrooms.
#
# Everything is about the garden's own middle (layout.py sets it at 15.7, 0, 128), y = 0 the open ground; its paving is at 0.02. Whatever stands three times
# or more is one shape laid by matrix, and a plant is one shape a material, so a bed costs a visitor little more than one of each thing in it.
import functools
import math

import bpy  # noqa: F401
import numpy as np

import flora
import parts
import places
import sculpt
import tkit
from polish import fronts, market, square, walls
from polish.south import whole
from tkit import TAU, ball, block, geo, join, lathe, loft, merge, move, place, prism, rot, scatter, shift, tube, turn

GONE = ('detail-garden-beds', 'detail-garden-vine', 'detail-garden-walls', 'detail-garden-mushrooms')
AT = (15.7, 0, 128.0)
W, D, H, T = 20.0, 19.0, 2.7, 0.5                                   # the walls, as places.py has them
BED = [(-8.4, -3.1, -7.9, -2.7), (3.1, 8.4, -7.9, -2.7), (-8.4, -3.1, 2.7, 7.9), (3.1, 8.4, 2.7, 7.9)]
POST = (3.4, 3.0)                                                   # the pergola's columns
SOIL = 0.2
STONE, WOOD, IRON = 'stone-travertine', 'stone-timber', 'stone-iron'
IN = {'n': place(0, 0, -9.0, 0), 's': place(0, 0, 9.0, 180), 'e': place(9.5, 0, 0, 270), 'w': place(-9.5, 0, 0, 90)}      # the walls' inner faces, x along each, z out of it
cache = functools.lru_cache(maxsize=None)
lay = square.lay
size = square.size


def install():
    places.garden = garden


# -- shapes

def two_sided(g):
    """An open sheet seen from both sides."""
    back, i = [], 0
    for c in g.C:
        back.extend(g.L[i:i + c][::-1])
        i += c
    return tkit.Geo(np.concatenate([g.V, g.V]), np.concatenate([g.L, np.array(back, dtype=np.int64) + len(g.V)]), np.concatenate([g.C, g.C]))


def grid(fn, nu, nv):
    """An open sheet fn(u, v), u and v from 0 to 1."""
    V = [fn(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    n = nv + 1
    L = [k for i in range(nu) for j in range(nv) for k in (i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(nu * nv, 4, dtype=np.int64))


def spot_on(n, k, power=0.5):
    """The k-th of n places spread evenly over a disc: (x, z), 1 its radius."""
    a, d = 2.39996 * k, ((k + 0.5) / n) ** power
    return d * math.sin(a), d * math.cos(a)


def sown(field, count, tall, seed, wide=0.8, up=0.35, step=0.045, sink=0.045, reach=0.14, swing=60.0, flat=False, loose=0.30):
    """Leaf cards over a solid: standing up out of it, or (flat) lying along it as a clipped face's do."""
    r = np.random.default_rng(int(tkit.rng(('sown', seed)).random() * 2 ** 31))

    def way(P, N):
        if not flat:
            return N * [0.8, 0.6, 0.8] + np.array([0, up, 0])
        any_ = r.normal(0, 1, P.shape)
        a = any_ - N * (any_ * N).sum(axis=1)[:, None]
        return a / np.linalg.norm(a, axis=1)[:, None] + N * loose + np.array([0, 0.25, 0])
    return flora.sow(field, count, lambda p: tall, way, wide=wide, seed=seed, step=step, sink=sink, reach=reach, swing=swing)


# -- the walls and the gate

def arc(r, section, y, n=26, a0=0.0, a1=math.pi):
    """A moulding [(out from r, z)] carried round an arch springing at y."""
    return loft([[((r + o) * math.cos(a), y + (r + o) * math.sin(a), z) for o, z in section] for a in np.linspace(a0, a1, n + 1)])


def masonry(m):
    F = {'left': place(0, 0, 0, 270) @ shift(-D / 2, 0, W / 2), 'right': place(0, 0, 0, 90) @ shift(-D / 2, 0, W / 2), 'front': shift(-W / 2, 0, D / 2), 'back': place(0, 0, 0, 180) @ shift(-W / 2, 0, D / 2)}
    way = {'u': D / 2, 'w': 3.6, 'y0': 0, 'y1': 1.9, 'arch': True}
    r = tkit.rng('garden stones')
    for name, G in F.items():
        ln = D if name in ('left', 'right') else W
        u0, l2 = (T, ln - 2 * T) if name in ('left', 'right') else (0, ln)
        for a, b, top, ops in ((u0, D / 2 - 2.7, H, []), (D / 2 - 2.7, D / 2 + 2.7, 4.6, [way]), (D / 2 + 2.7, u0 + l2, H, [])) if name == 'left' else ((u0, u0 + l2, H, []),):
            m.add('stone-plaster', geo(tkit.dice(tkit.to_bm(geo(parts.wall(b - a, 0.0, top, T, ops, u0=a))), 1.4)).xf(G))
            if top > H:
                continue
            m.add('stone-tile', geo(prism([(-T - 0.1, H), (0.1, H), (0.1, H + 0.08), (-T / 2, H + 0.26), (-T - 0.1, H + 0.08)], a - 0.05, b + 0.05, 'x')).xf(G))
            n = round((b - a + 0.1) / 1.8)
            step = (b - a + 0.1) / n
            m.add('stone-tile', scatter(coping(), [G @ shift(a - 0.05 + step * (i + 0.5), H, 0) @ size(step / 1.8, 1, 1) for i in range(n)]))
    # the foot of every wall seen: stones of four lengths, open jointed, inside and along the street
    kerb = {}
    runs = [(IN['n'], -9.5, 9.5), (IN['s'], -9.5, 9.5), (IN['e'], -9.0, 9.0), (IN['w'], -9.0, -2.24), (IN['w'], 2.24, 9.0), (F['left'], 0.0, D / 2 - 2.24), (F['left'], D / 2 + 2.24, D)]
    lengths = (0.66, 0.92, 1.18, 1.44)
    for G, a, b in runs:
        n = max(1, round((b - a) / 1.05))
        share = [0.6 + 0.8 * r.random() for _ in range(n)]
        at = a
        for s in share:
            long = (b - a) * s / sum(share)
            k = min(range(4), key=lambda i: abs(lengths[i] - long))
            kerb.setdefault(k, []).append(G @ place(at + long / 2, -0.02 - 0.014 * r.random() ** 2, 0.0, 0.5 * (r.random() - 0.5), ((long - 0.010 - 0.02 * r.random() ** 4) / lengths[k], 1, 1)))
            at += long
    for k, Ms in kerb.items():
        lay(m, 'stone-tufa', walls.stone(lengths[k], 0.34, 0.085, 40 + k, n=3), Ms)
    gate(m, F['left'] @ shift(D / 2, 0, 0))


@cache
def coping():
    return places.coping(T, 0.0)


def gate(m, G):
    """The way in from the street, its middle at u = 0: jambs in long and short stones, a moulded arch, a worn sill, a tiled gable with a wreath in it."""
    R, y = 1.8, 1.9
    for G_, back in ((G, 0.40), (G @ place(0, 0, -T, 180), 0.12)):      # to the street, and to the garden
        m.add(STONE, [geo(v).xf(G_) for v in tkit.voussoirs(2 * R, y, back, thick=0.34, n=13, proud=0.035, key=1.22, gap=0.005, bevel=0.012)])
        m.add(STONE, geo(arc(R + 0.34, [(0.0, -0.02), (0.0, 0.045), (0.022, 0.050), (0.030, 0.070), (0.062, 0.078), (0.074, 0.058), (0.086, 0.056), (0.092, -0.02)], y)).xf(G_))
        for s in (-1, 1):
            m.add(STONE, geo(walls.bar([(-0.02, y - 0.19), (0.036, y - 0.19), (0.040, y - 0.150), (0.052, y - 0.140), (0.058, y - 0.095), (0.086, y - 0.070), (0.098, y - 0.040), (0.098, y - 0.006), (-0.02, y - 0.006)], walls.spread(s * R - 0.05 if s > 0 else -R - 0.47, s * R + 0.47 if s > 0 else -R + 0.05, 3), 'x', 0.004, 3 + s)).xf(G_))
    long, short = [block(0, a, 0, 0.42, -T - 0.034, 0.034, bevel=0.016) for a in (0.44, 0.30)]
    long, short = geo(long), geo(short)
    for s in (-1, 1):                                                   # they go through the wall: one stone shows on both faces and in the reveal
        J = G @ shift(s * R, 0, 0) @ size(s, 1, 1)
        for k, g in ((0, long), (1, short)):
            lay(m, STONE, g, [J @ shift(0, -0.02 + 0.424 * j, 0.003 * math.sin(5 * j + s)) @ size(1, 1, 1) for j in range(k, 4, 2)])
    m.add(STONE, walls.dished(3.58, 0.10, 0.66, 0.030).xf(G @ shift(0, -0.052, -T - 0.08)))
    m.add('stone-marble', walls.dished(3.9, 0.14, 0.40, 0.040).xf(G @ shift(0.02, -0.10, 0.0)))
    # the gable
    half, top, slope = 2.9, 0.9, math.atan2(0.9, 2.9)
    m.add('stone-plaster', geo(tkit.dice(prism([(-half, 4.6), (half, 4.6), (0, 4.6 + top)], -T - 0.02, 0.02, 'z'), 1.2)).xf(G))
    for G_ in (G, G @ place(0, 0, -T, 180)):
        m.add(STONE, geo(walls.bar([(-0.02, 4.42), (0.030, 4.42), (0.036, 4.47), (0.060, 4.49), (0.066, 4.54), (0.105, 4.58), (0.118, 4.62), (0.118, 4.655), (0.030, 4.675), (-0.02, 4.675)], walls.spread(-half - 0.14, half + 0.14, 6), 'x', 0.005, 5)).xf(G_))
        for s in (-1, 1):
            m.add(STONE, geo(walls.bar([(-0.02, -0.09), (0.028, -0.09), (0.036, -0.05), (0.064, -0.035), (0.070, 0.0), (-0.02, 0.0)], walls.spread(0, math.hypot(half, top) - 0.05, 3), 'x', 0.004, 8 + s)).xf(G_ @ shift(0, 4.6 + top, 0) @ size(s, 1, 1) @ rot('z', -math.degrees(slope))))
        lay(m, 'stone-marble', square.made('laurel', square.laurel), [G_ @ shift(0, 5.02, 0.014) @ size(2.0, 2.0, 1.5)])
    ln = math.hypot(half + 0.16, top + 0.05)
    for s in (-1, 1):
        R_ = G @ shift(0, 4.6 + top - 0.02, 0) @ size(s, 1, 1) @ rot('z', -math.degrees(slope))
        m.add('stone-tile', geo(prism([(-T - 0.1, 0.0), (0.1, 0.0), (0.1, 0.05), (-T / 2, 0.23), (-T - 0.1, 0.05)], 0.0, ln, 'x')).xf(R_))
        lay(m, 'stone-tile', coping(), [R_ @ shift(ln * (k + 0.5) / 2, -0.03, 0) @ size(ln / 3.6, 1, 1) for k in range(2)])
    m.add(STONE, geo(lathe([(0, 0), (0.17, 0.0), (0.17, 0.05), (0.09, 0.09), (0.07, 0.14), (0.12, 0.19), (0.155, 0.27), (0.145, 0.38), (0.09, 0.50), (0.03, 0.58), (0, 0.59)], 22)).xf(G @ shift(0, 5.66, -T / 2)))
    scale = geo(ball(1.0, (0, 0, 0), 1))
    lay(m, STONE, scale, [G @ shift(0, 5.66 + 0.20 + 0.052 * j, -T / 2) @ rot('y', 360 * (k + 0.5 * (j % 2)) / 9) @ shift(0, 0, (0.122, 0.146, 0.150, 0.138, 0.112, 0.080)[j]) @ rot('x', -30 - 6 * j) @ size(0.040, 0.034, 0.018) for j in range(6) for k in range(9)])
    leaves(m, G)


def leaves(m, G):
    """The two leaves, folded back into the garden: seven boards each cut to the arch, on the street's side straps, nails, a ring and a wicket's lock, on the other
    three ledges and a brace; the rain has been at their feet."""
    wide, spring = 1.78, 1.9
    head = lambda x: spring + math.sqrt(max(0.0, wide ** 2 - (wide - x) ** 2))      # noqa: E731
    boards, x, r = [], 0.0, tkit.rng('garden leaf')
    cut = [0.8 + 0.4 * r.random() for _ in range(7)]
    for k, c in enumerate(cut):
        b = x + wide * c / sum(cut)
        p, q = x + 0.0025, b - 0.0025
        up = [(p + (q - p) * j / 4, head(p + (q - p) * j / 4) - 0.012) for j in range(5)]
        z = 0.003 * (k % 2)
        boards.append(prism([(q, 0.045 + 0.012 * r.random()), (p, 0.045 + 0.012 * r.random()), *up], -0.026 - z, 0.024 - z, 'z', 0.004))
        x = b
    m_boards = geo(join(*boards))
    back = [market.sawn((0.03, yy, 0.046), (wide - 0.03, yy, 0.046), 0.150, 0.048, 0.007, 1.5, 0.45, yy) for yy in (0.42, 1.36, 2.08)]
    back += [market.sawn((0.10, 0.52, 0.046), (wide - 0.16, 1.27, 0.046), 0.130, 0.044, 0.007, 1.5, 0.45, 7)]
    back = geo(join(*back))
    hem = geo(join(*[block(a, b, 0.03, 0.20, -0.036, -0.024, bevel=0.004) for a, b in ((0.02, wide - 0.02),)]))
    for s in (-1, 1):
        L = G @ shift(-s * 1.8, 0, -T - 0.04) @ rot('y', -s * 82) @ size(-s, 1, 1)
        m.add(WOOD, [m_boards.xf(L), back.xf(L)])
        m.add('stone-copper', hem.xf(L))
        S = L @ size(1, 1, -1)
        lay(m, IRON, walls.strap(1.35, 0.009), [S @ shift(0.02, yy, 0.026) for yy in (0.46, 1.38, 2.06)])
        lay(m, IRON, walls.nail(0.021, 0.018), [S @ shift(0.13 + 0.254 * k, yy + 0.004 * (-1) ** k, 0.029) for yy in (0.32, 0.92, 1.72, 2.36) for k in range(7) if yy < head(0.13 + 0.254 * k) - 0.1])
        P = S @ shift(1.50, 1.16, 0.028)
        m.add('stone-bronze', geo(join(turn(lathe([(0, 0), (0.062, 0.0), (0.066, 0.008), (0.044, 0.014), (0.030, 0.030), (0, 0.036)], 20), 'x', 90), tube([(0.058 * math.sin(a), -0.052 + 0.058 * math.cos(a), 0.030) for a in np.linspace(0, TAU, 21)], 0.0075, 8, caps=False))).xf(P))
        m.add(IRON, geo(join(block(-0.016, 0.016, -0.60, 0.10, 0.0, 0.016, bevel=0.003), block(-0.045, 0.045, -0.12, -0.08, 0.0, 0.026, bevel=0.003), block(-0.045, 0.045, -0.50, -0.46, 0.0, 0.026, bevel=0.003), tube([(0, 0.10, 0.008), (0, 0.13, 0.03), (0.0, 0.10, 0.052)], 0.008, 6))).xf(S @ shift(1.68, 0.66, 0.028)))      # the bolt that drops into the sill
        m.add(IRON, geo(join(*[tube([(0, yy - 0.09, 0), (0, yy + 0.09, 0)], 0.018, 10) for yy in (0.46, 1.38)])).xf(L @ shift(-0.012, 0, 0)))


# -- the painted walls

RED = {'e': ((-8.9, -4.62), (-1.88, -1.04), (1.04, 1.88), (2.15, 6.3)), 'w': ((-8.9, -5.95), (-5.75, -2.95), (2.95, 5.75), (5.95, 8.9)), 'n': ((-9.4, -7.8), (7.8, 9.4)), 's': ((-9.4, -7.8), (7.8, 9.4))}
VIEW = (-4.92, 1.32)                                                # where a garden view starts on the north and south walls, 3.6 m wide
SPAN = {'n': (-9.4, 9.4), 's': (-9.4, 9.4), 'e': (-9.0, 9.0), 'w': (-9.0, 9.0)}
P0, P1 = 0.80, 1.98                                                 # a panel's foot and head
Z = 0.010                                                           # how far the coat of paint stands off the plaster


def slip(x0, x1, y0, y1, z0=0.0, z1=Z):
    """A flat field of paint: its face and its edges."""
    return walls.without(geo(tkit.dice(block(x0, x1, y0, y1, z0, z1, bevel=0), 1.0)), walls.on_wall(z0))


def flat(points, z):
    """Painted shapes: convex outlines in the plane, facing out."""
    V, L, C = [], [], []
    for o in points:
        b = len(V)
        V += [(x, y, z) for x, y in o]
        a = sum(o[i][0] * o[(i + 1) % len(o)][1] - o[(i + 1) % len(o)][0] * o[i][1] for i in range(len(o)))
        L += [b + i for i in (range(len(o)) if a > 0 else reversed(range(len(o))))]
        C.append(len(o))
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.array(C, dtype=np.int64))


def stroke(x, y, a, long, wide):
    """One touch of a brush: a leaf from (x, y) along angle a."""
    c, s = math.cos(a), math.sin(a)
    return [(x, y), (x + c * long * 0.45 + s * wide / 2, y + s * long * 0.45 - c * wide / 2), (x + c * long, y + s * long), (x + c * long * 0.45 - s * wide / 2, y + s * long * 0.45 + c * wide / 2)]


def line(pts, w):
    """A painted line through points."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2
        out.append([(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)])
    return out


def dots(x, y, q, n=7):
    return [(x + q * math.cos(TAU * k / n), y + q * math.sin(TAU * k / n)) for k in range(n)]


def bird(x, y, q, way=1):
    """A bird on a twig, q its length: (body, wing, breast)."""
    at = lambda pts: [(x + way * q * a, y + q * b) for a, b in pts]      # noqa: E731
    return [at([(-0.10, 0.05), (0.08, -0.02), (0.24, 0.10), (0.22, 0.26), (0.02, 0.22)]), at([(0.18, 0.20), (0.27, 0.18), (0.34, 0.27), (0.30, 0.36), (0.21, 0.35), (0.16, 0.28)])], [at([(-0.52, -0.06), (-0.10, 0.04), (0.10, 0.16), (-0.02, 0.22), (-0.16, 0.14)])], [at([(0.20, 0.06), (0.255, 0.13), (0.245, 0.22), (0.17, 0.16)]), at([(0.33, 0.285), (0.42, 0.265), (0.335, 0.31)])]


@cache
def view(kind):
    """Half a garden view, 1.8 m by 1.18, as the empress Livia's dining room has it: trees and shrubs behind a low fence, fruit and birds in them.
    {material: Geo}, x from 0, y from 0."""
    r = tkit.rng(('view', kind))
    put = {}
    add = lambda mat, shapes, z: put.setdefault(mat, []).append(flat(shapes, Z + z))      # noqa: E731
    deep, mid, pale = 'stone-paint-green', 'stone-fruit-green', 'stone-leaf-olive'
    trees = ((0.46, 0.80, 0.32), (1.36, 0.88, 0.30)) if kind == 0 else ((0.95, 0.84, 0.36), (0.12, 0.66, 0.20), (1.68, 0.64, 0.20))
    for x, y, q in trees:
        add('stone-bark', line([(x - 0.02, 0.10), (x + 0.015, y * 0.4), (x, y)], 0.030), 0.0016)
        for n, mat, z in ((int(230 * q), deep, 0.0020), (int(190 * q), mid, 0.0030)):
            some = []
            for k in range(n):
                a, d = r.random() * TAU, q * math.sqrt(r.random())
                px, py = x + d * math.sin(a) * 0.92, y + d * math.cos(a) * 0.78
                if 0.01 < px < 1.79 and py < 1.11:
                    some.append(stroke(px, py, a * -1 + 1.57 + r.gauss(0, 0.7), min(0.085, 1.15 - py), 0.026))
            some = [o for o in some if all(0.0 <= p <= 1.8 and 0.02 <= v <= 1.17 for p, v in o)]
            add(mat, some, z)
        for k in range(int(26 * q)):
            a, d = r.random() * TAU, q * 0.85 * math.sqrt(r.random())
            px, py = x + d * math.sin(a), y + d * math.cos(a) * 0.75
            if 0.03 < px < 1.77 and py < 1.13:
                add('stone-petal-gold' if kind == 0 or x > 1 else 'stone-petal-red', [dots(px, py, 0.021 if kind == 0 else 0.026)], 0.0040)
    for n, mat, high, z in ((60, deep, 0.42, 0.0036), (54, pale, 0.36, 0.0044), (46, mid, 0.28, 0.0050)):      # what grows under them, up out of the fence
        some = []
        for k in range(n):
            px = r.uniform(0.03, 1.77)
            py = 0.10 + (high - 0.12) * r.random()
            some.append(stroke(px, py, math.pi / 2 + r.gauss(0, 0.55), 0.10 + 0.05 * r.random(), 0.024))
        add(mat, [o for o in some if all(0.0 <= p <= 1.8 for p, _ in o)], z)
    for k in range(15):
        px, py = r.uniform(0.06, 1.74), 0.24 + 0.22 * r.random()
        hue = ('stone-petal-white', 'stone-petal-red', 'stone-petal-violet')[k % 3]
        add(hue, [dots(px + 0.013 * math.cos(b), py + 0.013 * math.sin(b), 0.012, 5) for b in (0.3, 1.6, 2.8, 4.1, 5.3)], 0.0056)
        add('stone-petal-gold', [dots(px, py, 0.007, 5)], 0.0062)
    for x, y, q, way in ((0.86, 0.93, 0.20, 1), (0.30, 0.53, 0.15, -1)) if kind == 0 else ((0.42, 0.98, 0.19, -1), (1.38, 0.47, 0.17, 1)):
        body, wing, breast = bird(x, y, q, way)
        add('stone-paint-cream' if way > 0 else 'stone-paint-blue', body, 0.0060)
        add('stone-paint-blue' if way > 0 else 'stone-fresco-black', wing, 0.0066)
        add('stone-petal-red' if way < 0 else 'stone-petal-gold', breast, 0.0068)
    fence = [[(0.0, y - 0.011), (1.8, y - 0.011), (1.8, y + 0.011), (0.0, y + 0.011)] for y in (0.045, 0.215)]
    for k in range(9):
        x = 0.2 * k
        fence += line([(x, 0.055), (x + 0.2, 0.205)], 0.011) + line([(x, 0.205), (x + 0.2, 0.055)], 0.011)
    add('stone-fresco-cream', fence, 0.0072)
    return {mat: merge(gs) for mat, gs in put.items()}


@cache
def still(kind):
    """A small picture in the middle of a red panel, about its own centre: a bowl of fruit with a bird come to it, or a jar with a branch in it."""
    put = {}
    add = lambda mat, shapes, z: put.setdefault(mat, []).append(flat(shapes, Z + z))      # noqa: E731
    w, h = 0.30, 0.22
    add('stone-fresco-black', [[(-w, -h), (w, -h), (w, h), (-w, h)]], 0.0012)
    add('stone-paint-cream', [o for q in (0.012,) for o in ([(-w - q, -h - q), (w + q, -h - q), (w + q, -h), (-w - q, -h)], [(-w - q, h), (w + q, h), (w + q, h + q), (-w - q, h + q)], [(-w - q, -h), (-w, -h), (-w, h), (-w - q, h)], [(w, -h), (w + q, -h), (w + q, h), (w, h)])], 0.0016)
    add('stone-wood-worn', [[(-w, -h), (w, -h), (w, -h + 0.075), (-w, -h + 0.075)]], 0.0018)
    if kind == 0:
        for k, (x, y) in enumerate(((-0.06, -0.02), (0.0, 0.012), (0.055, -0.018), (-0.025, 0.045), (0.03, 0.052))):
            add(('stone-petal-gold', 'stone-petal-red', 'stone-fruit-rose')[k % 3], [dots(x - 0.05, y, 0.036, 9)], 0.0024 + 0.0004 * k)
        add('stone-glaze-blue', [[(-0.165, -0.045), (-0.125, -0.115), (0.025, -0.115), (0.065, -0.045)], [(-0.085, -0.145), (-0.015, -0.145), (-0.035, -0.115), (-0.065, -0.115)]], 0.0046)
        body, wing, breast = bird(0.165, -0.125, 0.20, -1)
        add('stone-petal-white', body, 0.0050), add('stone-fish', wing, 0.0056), add('stone-petal-red', breast, 0.0058)
    else:
        jar = [(0.028, -0.150), (0.062, -0.085), (0.066, -0.035), (0.044, 0.010), (0.026, 0.026), (0.032, 0.050)]
        for (xa, ya), (xb, yb) in zip(jar, jar[1:]):
            add('stone-petal-gold', [[(-xa, ya), (xa, ya), (xb, yb), (-xb, yb)]], 0.0026)
        add('stone-paint-red', [[(-0.064, -0.075), (0.064, -0.075), (0.066, -0.050), (-0.066, -0.050)]], 0.0032)
        r = tkit.rng('branch')
        for a in (1.05, 1.45, 1.95, 2.35):
            pts = [(0.0, 0.04), (0.10 * math.cos(a), 0.04 + 0.07), (0.20 * math.cos(a) * 1.2, 0.04 + 0.13 * math.sin(a))]
            add('stone-bark', line(pts, 0.005), 0.0022)
            add('stone-fruit-green', [stroke(pts[1][0] + (pts[2][0] - pts[1][0]) * t, pts[1][1] + (pts[2][1] - pts[1][1]) * t, a + s * 0.9, 0.048, 0.016) for t in (0.0, 0.35, 0.7, 1.0) for s in (-1, 1)], 0.0036)
            add('stone-petal-red', [dots(pts[2][0] + 0.02 * r.gauss(0, 1), pts[2][1], 0.012, 6)], 0.0042)
    return {mat: merge(gs) for mat, gs in put.items()}


@cache
def swag():
    """A painted garland between two nails, 1.6 m across, hanging from y = 0. {material: Geo}"""
    r, put = tkit.rng('swag'), {}
    for mat, off, z in (('stone-paint-green', 0.0, 0.002), ('stone-fruit-green', 0.6, 0.003)):
        some = []
        for k in range(44):
            t = (k + off) / 44
            x, y = 1.6 * (t - 0.5), -0.20 * (1 - (2 * t - 1) ** 2)
            a = math.atan2(0.8 * (2 * t - 1), 1.6)
            some.append(stroke(x, y, a + (-1) ** k * (0.6 + 0.3 * r.random()) + (math.pi if k % 4 > 1 else 0), 0.055, 0.020))
        put[mat] = flat(some, z)
    put['stone-petal-red'] = flat([dots(1.6 * (t - 0.5), -0.20 * (1 - (2 * t - 1) ** 2) - 0.008, 0.017, 7) for t in (0.18, 0.34, 0.5, 0.66, 0.82)] + [o for s in (-1, 1) for o in line([(s * 0.8, 0.02), (s * 0.815, -0.06), (s * 0.795, -0.13), (s * 0.825, -0.20)], 0.014)], 0.004)
    return put


@cache
def reeds():
    """What is painted on the black foot of the wall: a clump of iris leaves and a flower. {material: Geo}"""
    r = tkit.rng('reeds')
    return {'stone-fruit-green': flat([stroke(0.05 * r.gauss(0, 1), 0.0, math.pi / 2 + 0.36 * r.gauss(0, 1), 0.20 + 0.11 * r.random(), 0.018) for _ in range(11)], Z + 0.001),
            'stone-petal-white': flat([dots(x + 0.012 * math.cos(b), y + 0.012 * math.sin(b), 0.011, 5) for x, y in ((0.04, 0.30), (-0.07, 0.25)) for b in (0.5, 1.9, 3.4, 4.8)], Z + 0.002)}


def painted(m):
    """A black foot with reeds on it, red panels in two borders with a small picture in each, two garden views on the long walls, garlands over all of it."""
    foot, red, ochre, cream, sky = [], [], [], [], []
    pics, hung, grow = [{}, {}], [], []
    halves = [[], []]
    n = 0
    for name, G in IN.items():
        a, b = SPAN[name]
        for c, d in ((a, -2.3), (2.3, b)) if name == 'w' else ((a, b),):
            foot.append(slip(c, d, 0.30, 0.74).xf(G))
            cream += [slip(c, d, 0.74, 0.760, 0, Z + 0.002).xf(G), slip(c, d, P1 + 0.03, P1 + 0.048, 0, 0.007).xf(G)]
            ochre += [slip(c, d, P1 + 0.062, P1 + 0.072, 0, 0.007).xf(G)]
            k = max(1, round((d - c) / 1.75))
            grow += [G @ shift(c + (d - c) * (i + 0.5) / k, 0.35, 0) @ size(0.9 + 0.3 * math.sin(7 * i), 1, 1) for i in range(k)]
            k = max(1, round((d - c) / 2.1))
            hung += [G @ shift(c + (d - c) * (i + 0.5) / k, 2.45, 0.004) @ size((d - c) / k / 1.72, 1, 1) for i in range(k) if name != 'e' or abs(c + (d - c) * (i + 0.5) / k) > 1.6]
        for x0, x1 in RED[name]:
            red.append(slip(x0, x1, P0, P1).xf(G))
            for q, w_, some in ((0.0, 0.030, cream), (0.115, 0.012, ochre)):
                c, d, e, f = x0 + q, x1 - q, P0 + q, P1 - q
                some += [slip(*o, Z - 0.004, Z + 0.0015).xf(G) for o in ((c, d, e, e + w_), (c, d, f - w_, f), (c, c + w_, e + w_, f - w_), (d - w_, d, e + w_, f - w_))]
            if x1 - x0 > 1.2:
                for u in ((x0 + x1) / 2,) if x1 - x0 < 3.4 else ((x0 * 3 + x1) / 4 + 0.1, (x0 + 3 * x1) / 4 - 0.1):
                    pics[n % 2].setdefault('at', []).append(G @ shift(u, (P0 + P1) / 2, 0))
                    n += 1
        if name in 'ns':
            for i, x in enumerate(VIEW):
                sky.append(slip(x, x + 3.6, P0, P1).xf(G))
                first = (i + (name == 's')) % 2
                halves[first].append(G @ shift(x, P0, 0))
                halves[1 - first].append(G @ shift(x + 1.8, P0, 0))
                for o in ((x - 0.05, x + 3.65, P0 - 0.03, P0), (x - 0.05, x + 3.65, P1, P1 + 0.03), (x - 0.05, x, P0, P1), (x + 3.6, x + 3.65, P0, P1)):
                    cream.append(slip(*o, 0, Z + 0.004).xf(G))
    m.add('stone-fresco-black', foot)
    m.add('stone-dado', red)
    m.add('stone-petal-gold', ochre)
    m.add('stone-fresco-cream', cream)
    m.add('stone-fish', sky)
    for k in (0, 1):
        for mat, g in view(k).items():
            lay(m, mat, g, halves[k])
        for mat, g in still(k).items():
            lay(m, mat, g, pics[k]['at'])
    for some, at in ((swag(), hung), (reeds(), grow)):
        for mat, g in some.items():
            lay(m, mat, g, at)


# -- the trellises and what climbs them

@cache
def trellis():
    """A frame of peeled poles, 2.4 by 1.85 m, laths nailed across it one way and then the other. (poles, laths behind, laths before)"""
    w, h, r = 2.4, 1.85, tkit.rng('lath')
    frame = [tube([(x, -0.52, 0.040), (x + 0.006, h * 0.5, 0.043), (x - 0.004, h + 0.09, 0.040)], [0.024, 0.021, 0.019], 9) for x in (0.0, w / 2, w)] + [tube([(-0.09, y, 0.052), (w * 0.5, y + 0.012, 0.055), (w + 0.09, y, 0.052)], [0.019, 0.020, 0.018], 9) for y in (0.02, h - 0.03)]
    sides = []
    for s in (0, 1):
        out = []
        for k in range(-5, 9):
            u0, u1 = max(0.0, 0.30 * k), min(w, 0.30 * k + h)
            if u1 - u0 < 0.14:
                continue
            a, b = (u0, u0 - 0.30 * k), (u1, u1 - 0.30 * k)
            if s:
                a, b = (w - a[0], a[1]), (w - b[0], b[1])
            z = 0.018 + 0.010 * s
            out.append(market.sawn((a[0], a[1], z), (b[0], b[1], z + 0.004 * (r.random() - 0.5)), 0.024, 0.009, 0.002, 1.0, None, k, (0, 0, 1)))
        sides.append(geo(join(*out)))
    return geo(join(*frame)), *sides


TRELLIS = [('n', -7.6, 'jasmine'), ('n', 5.2, 'rose'), ('s', -7.6, 'vine'), ('s', 5.2, 'jasmine'), ('e', -4.4, 'rose'), ('e', 6.5, 'ivy')]


@cache
def star():
    """Three jasmine flowers and a bud on a stalk, 1 m across."""
    f = square.floret()
    return merge([f.xf(shift(x, 0, z) @ rot('y', a) @ rot('x', b) @ size(q)) for x, z, a, b, q in ((-0.45, 0.1, 10, 14, 0.52), (0.35, 0.35, 60, -16, 0.46), (0.2, -0.5, 200, 20, 0.50))])


def climbers(m):
    poles, back, front = trellis()
    at = [IN[side] @ shift(x, 0.56, 0) for side, x, _ in TRELLIS]
    lay(m, 'stone-wood-worn', poles, at)
    lay(m, WOOD, back, at)
    lay(m, WOOD, front, at)
    shoots, stars, roses, bunches, stems = {}, [], [], [], []
    for n, (G, (_, _, kind)) in enumerate(zip(at, TRELLIS)):
        r = tkit.rng(('climb', n))
        ways = []
        for k in range(4):
            x = 2.4 * (0.14 + 0.24 * k)
            ways.append([(x + 0.20 * math.sin(3.1 * t + k + n) + (k - 1.5) * 0.24 * t, -0.54 + 2.42 * t, 0.075 + 0.02 * math.sin(6 * t + k)) for t in np.linspace(0, 1, 9)])
        for k in range(4):                                              # and side shoots along the laths
            i, s = 3 + k, (-1) ** (k + n)
            a = ways[k][i]
            ways.append([(a[0] + s * 0.75 * t, a[1] + 0.34 * t + 0.10 * math.sin(3 * t), 0.075 + 0.02 * t) for t in np.linspace(0, 1, 5)])
        stems += [geo(tube(w_, sculpt.along([0.021, 0.013, 0.005] if i < 4 else [0.009, 0.004], len(w_)), 6 if i < 4 else 4)).xf(G) for i, w_ in enumerate(ways)]
        outline = {'vine': walls.VINE, 'ivy': walls.IVY}.get(kind, walls.OVAL)
        for (x, y), high in walls.clothe(r, [[(a, b + 0.54, c) for a, b, c in w_] for w_ in ways], 2.5, 0.215, 34, lambda x, y: 0.0 < x < 2.4 and y < 2.46, 0.40):
            p, q = np.array([x, y - 0.54, 0.055 + 0.05 * r.random()]), {'vine': 0.50, 'ivy': 0.42}.get(kind, 0.40) * (0.82 + 0.36 * r.random())
            shoots.setdefault((outline, r.random() < 0.4), []).append(G @ walls.facing(p, (0.25 * r.gauss(0, 1), 1.0, 0.0), (0.2 * r.gauss(0, 1), 0.15, 1.0), q))
            if kind in ('jasmine', 'rose') or kind == 'vine' and r.random() < 0.25:
                F = G @ flora.outward(p + [0.06 * r.gauss(0, 1), 0.06 * r.gauss(0, 1) - 0.04, 0.075], (r.gauss(0, 0.4), 0.3 + r.gauss(0, 0.3), 1.0), 1.0, r.random() * TAU)
                if kind == 'jasmine':
                    stars.append(F @ size(0.062))
                elif kind == 'rose':
                    roses.append(F @ size(0.10 + 0.05 * r.random()))
                else:
                    bunches.append(G @ place(p[0], p[1], 0.12, 360 * r.random()))
    m.add('stone-bark', stems)
    for (outline, k), Ms in shoots.items():
        m.add(walls.greens(outline)[k], scatter(whole(walls.patch(outline, int(k), 14, size=0.32, loose=1.6)), Ms))
    m.add('stone-petal-white', scatter(star(), stars))
    m.add('stone-petal-red', scatter(walls.rose_head(), roses[::2]))
    m.add('stone-fruit-rose', scatter(walls.rose_head(), roses[1::2]))
    m.add('stone-fruit-plum', scatter(bunch(), bunches))


# -- the pergola

@cache
def bunch():
    """Grapes, hanging from the origin, their skins round."""
    berry = berry_()
    r, at = tkit.rng('bunch'), []
    for k in range(30):
        t = k / 29
        q = 0.056 * math.sin(math.pi * min(1.0, 0.22 + 0.80 * t)) + 0.004
        at.append(place(q * math.sin(2.4 * k), -0.05 - 0.215 * t, q * math.cos(2.4 * k), 60 * k, 0.0175 + 0.002 * r.random()))
    some = [berry.xf(M) for M in at]
    return square.skins(some)


@cache
def berry_():
    from districts import south_street
    return south_street.round_()


def pergola(m):
    """Four columns with red feet, two beams on them with shaped ends, poles lashed across, a vine that has had thirty years at it."""
    px, pz = POST
    r = tkit.rng('pergola')
    C = [place(sx * px, 0, sz * pz) for sx in (-1, 1) for sz in (-1, 1)]
    plinth = geo(block(-0.215, 0.215, 0.0, 0.25, -0.215, 0.215, bevel=0.016))
    base = geo(lathe([(0, 0.25), (0.196, 0.25), (0.206, 0.268), (0.198, 0.292), (0.172, 0.300), (0.164, 0.316), (0.176, 0.334), (0.170, 0.350), (0.150, 0.356), (0, 0.356)], 28))
    foot = square.whirl([(0, 0.35), (0.147, 0.352), (0.1465, 0.70), (0.1455, 1.06), (0.149, 1.062), (0.149, 1.084), (0.140, 1.090), (0, 1.09)], 28, lambda k, a, q, y: (q * (1 - 0.006 * (1 + math.sin(3 * a + 9 * y)) * (k == 2)), y))
    n = 72
    rings = []
    for y, q in ((1.07, 0.1395), (1.20, 0.1390), (1.7, 0.1330), (2.30, 0.1225), (2.345, 0.1225)):
        rings.append([(q * (1 - (0.0 if y in (1.07, 2.345) else 0.075) * (0.0, 0.85, 0.85)[j % 3]) * math.sin(TAU * j / n), y, q * (1 - (0.0 if y in (1.07, 2.345) else 0.075) * (0.0, 0.85, 0.85)[j % 3]) * math.cos(TAU * j / n)) for j in range(n)])
    shaft = geo(loft(rings))
    head = geo(join(lathe([(0, 2.33), (0.128, 2.33), (0.134, 2.345), (0.126, 2.360), (0.124, 2.392), (0.138, 2.402), (0.172, 2.448), (0.180, 2.470), (0, 2.47)], 28), block(-0.20, 0.20, 2.468, 2.535, -0.20, 0.20, bevel=0.010)))
    for mat, g in ((STONE, plinth), (STONE, base), ('stone-dado', foot), ('stone-plaster', shaft), (STONE, head)):
        lay(m, mat, g, C)
    beams = []
    for s in (-1, 1):
        beams.append(market.sawn((-px - 0.42, 2.625, s * pz), (px + 0.42, 2.625, s * pz), 0.155, 0.185, 0.012, 1.8, 0.6, s, (0, 1, 0)))
    m.add(WOOD, [geo(b) for b in beams])
    pole = geo(tube([(0, 0, -pz - 0.62), (0.014, 0.010, -1.6), (-0.012, 0.004, 0.2), (0.010, 0.012, 1.9), (0, 0, pz + 0.62)], [0.054, 0.050, 0.047, 0.044, 0.040], 10))
    xs = [-px - 0.22 + (2 * px + 0.44) * i / 9 for i in range(10)]
    lay(m, 'stone-wood-worn', pole, [place(x, 2.764 + 0.010 * r.random(), 0.05 * (r.random() - 0.5), 180.0 * (k % 2) + 1.6 * (r.random() - 0.5)) for k, x in enumerate(xs)])
    laths = [(-2.0, 0.2), (-0.9, -0.3), (0.55, 0.25), (1.75, -0.2)]
    thin = geo(tube([(-px - 0.5, 0, 0), (-1.2, 0.012, 0.012), (1.4, -0.004, -0.010), (px + 0.5, 0.004, 0)], [0.024, 0.022, 0.021, 0.018], 7))
    lay(m, 'stone-wood-worn', thin, [place(q, 2.838, z, 0.6 * (r.random() - 0.5)) for z, q in laths])
    lash = geo(join(*[tube([(0.066 * math.cos(a) + 0.012 * j, 0.062 * math.sin(a), 0.012 * (j - 1) + 0.010 * math.sin(2 * a)) for a in np.linspace(0, TAU, 11)], 0.0070, 4, caps=False) for j in range(3)], tube([(0.055, -0.05, 0.02), (0.075, -0.10, 0.03), (0.070, -0.16, 0.034)], 0.006, 4)))
    lay(m, 'stone-rope', lash, [place(x, 2.757, s * pz, 90) for x in xs for s in (-1, 1)])
    # the vine
    leaves_, canes = [[], []], []
    for sx, sz in ((-1, -1), (1, 1), (1, -1), (-1, 1)):
        up = [(sx * px + (0.20 + 0.05 * (1 - t)) * math.sin(5.2 * t + sx + sz), SOIL - 0.03 + 2.62 * t, sz * pz + (0.20 + 0.05 * (1 - t)) * math.cos(5.2 * t + sx + sz)) for t in np.linspace(0, 1, 13)]
        m.add('stone-bark', geo(tube(up, [0.058 - 0.026 * t + 0.005 * math.sin(23 * t) for t in np.linspace(0, 1, 13)], 9)))
        canes.append(up[7:])
        for k in range(4):
            a = math.atan2(-sx, -sz) + (-0.70, -0.22, 0.24, 0.70)[k]
            some = [up[-1]] + [(sx * px + d * math.sin(a + 0.25 * math.sin(d + k)), 2.90 + 0.04 * math.sin(2.1 * d + k), sz * pz + d * math.cos(a + 0.25 * math.sin(d + k))) for d in (0.6, 1.3, 2.1, 2.9)]
            canes.append(some)
            m.add('stone-bark', geo(tube(some, [0.026, 0.022, 0.017, 0.012, 0.007], 6)))
    hang = []
    for j in range(230):
        w_ = canes[int(r.random() * len(canes))]
        t = r.random() ** 0.85 * (len(w_) - 1.01)
        i = int(t)
        p = np.array(w_[i]) + (np.array(w_[i + 1]) - np.array(w_[i])) * (t - i)
        if len(w_) == 5:
            under = True
            near_ = 0.30 if under else 0.12                              # what is over the poles is on its cane: further off it hung in the sky
            p = p + np.array([r.gauss(0, near_), 0.0, r.gauss(0, near_)])
            p[1] = 2.62 - 0.12 * r.random() if under else 2.87 + 0.05 * r.random()
            if abs(p[0]) > px + 0.6 or abs(p[2]) > pz + 0.7:
                continue
            face = (r.gauss(0, 0.5), 0.9, r.gauss(0, 0.5)) if not under else (r.gauss(0, 1.0), 0.45, r.gauss(0, 1.0))
            grow = (r.gauss(0, 1), -0.15 if not under else -1.1, r.gauss(0, 1))
        else:
            c = np.array([round(p[0] / px) * px, p[1], round(p[2] / pz) * pz])
            out = (p - c) / max(1e-6, np.linalg.norm(p - c))
            p = p + out * 0.10 + np.array([r.gauss(0, 0.06)] * 3)
            face, grow = tuple(out + [0, 0.5, 0]), (r.gauss(0, 0.6), -0.7, r.gauss(0, 0.6))
        leaves_[j % 2].append(walls.facing(p, grow, face, 0.19 + 0.09 * r.random()))
        if len(w_) == 5 and p[1] < 2.7 and j % 14 == 0:
            hang.append(place(p[0], 2.66, p[2], 360 * r.random(), 0.95 + 0.35 * r.random()))
    # its roof: leaf over leaf from beam to beam, a gap here and there for the sun, ragged at the eaves
    roof, nx, nz = [[], []], 13, 12
    for i in range(nx):
        for j in range(nz):
            x, z = (px + 0.42) * (2 * (i + 0.5) / nx - 1) + 0.12 * r.gauss(0, 1), (pz + 0.48) * (2 * (j + 0.5) / nz - 1) + 0.12 * r.gauss(0, 1)
            if r.random() < (0.30 if i in (0, nx - 1) or j in (0, nz - 1) else 0.10):
                continue
            roof[r.random() < 0.45].append(walls.facing((x, 2.90 + 0.05 * r.random(), z), (r.gauss(0, 1), -0.12, r.gauss(0, 1)), (r.gauss(0, 0.10), 1.0, r.gauss(0, 0.10)), 0.82 + 0.22 * r.random()))
    for k, green in enumerate(walls.greens(walls.VINE)):
        m.add(green, scatter(walls.patch(walls.VINE, 7 + k, 29, size=0.205, loose=2.8), roof[k]))
        m.add(green, scatter(walls.sprig(walls.VINE, k), leaves_[k]))
    m.add('stone-fruit-plum', scatter(bunch(), hang))
    m.add('stone-bark', scatter(geo(tube([(0, 0.14, 0), (0.004, 0.02, 0.0), (0, -0.06, 0)], 0.0045, 4)), hang))
    # after hours: a lantern inside each corner, on a chain
    for k, (sx, sz) in enumerate(((-1, -1), (1, 1), (1, -1), (-1, 1))):
        x, z = sx * (px - 0.75), sz * (pz - 0.15)
        fronts.lantern(m, place(x, 2.36, z, 20 * k), 'night', 130.0 if k == 3 else 0.0, size=0.78, kind=(1, 3, 1, 3)[k])      # one gives light: a district may have fifty-six, and four stand low (LOW)
        m.add(IRON, tube([(x, 2.72, z), (x, 2.36, z)], 0.0055, 5), 'night')


# -- the pool

def pool(m):
    """A basin of marble under a coping in lengths, dolphins and a running wave cut along its sides; a ribbed bowl on a stem in the middle, water over its lip."""
    r = tkit.rng('pool')
    m.add('stone-marble', geo(tkit.dice(tkit.ring_moulding([(0, 0), (0.30, 0), (0.30, 0.09), (0.275, 0.105), (0.262, 0.13), (0.262, 0.335), (0, 0.335), (-0.10, 0.30), (-0.10, 0)], -1.5, 1.5, -1.0, 1.0), 0.8)))
    side = [(-0.02, 0.0), (0.335, 0.0), (0.352, 0.012), (0.357, 0.040), (0.348, 0.066), (0.325, 0.082), (0.02, 0.078), (-0.004, 0.066), (-0.012, 0.030)]
    slab = lambda long, seed: square.creased(geo(walls.bar(side, [0, 0.008, long * 0.33, long * 0.7, long - 0.008, long], 'x', 0.004, seed)))      # noqa: E731
    long, short = slab(1.06, 1), slab(0.84, 2)
    for s in (0, 180):
        lay(m, 'stone-marble', long, [rot('y', s) @ shift(-1.815 + 1.2115 * k, 0.335, 0.965) @ size(1.205 / 1.06, 1, 1) for k in range(3)])
        lay(m, 'stone-marble', short, [rot('y', s + 90) @ shift(-0.962 + 0.964 * k, 0.335, 1.465) @ size(0.958 / 0.84, 1, 1) for k in range(2)])
    m.add('stone-glaze-blue', tkit.ring_moulding([(-0.115, 0.22), (-0.103, 0.22), (-0.103, 0.36), (-0.115, 0.36)], -1.5, 1.5, -1.0, 1.0))
    m.add('lit-water', block(-1.5, 1.5, 0.0, 0.3, -1.0, 1.0, bevel=0))
    wave = square.made('wave', square.wave)
    lay(m, 'stone-marble', wave, [rot('y', s) @ shift(-1.79 + 0.1195 * k, 0.252, 1.262) @ size(1.19, 0.9, 1) for s in (0, 180) for k in range(30)] + [rot('y', s) @ shift(-1.27 + 0.1210 * k, 0.252, 1.762) @ size(1.20, 0.9, 1) for s in (90, 270) for k in range(21)])
    lay(m, 'stone-marble', square.made('dolphin', square.dolphin), [rot('y', s) @ shift(x, 0.180, z) @ size(q * 0.42, 0.42, 0.55) for s, z, xs in ((0, 1.262, (0.42, 1.30)), (180, 1.262, (0.42, 1.30)), (90, 1.762, (0.62,)), (270, 1.762, (0.62,))) for x_ in xs for x, q in ((x_, -1), (-x_, 1))])
    # the bowl
    m.add('stone-marble', geo(lathe([(0, 0.0), (0.24, 0.0), (0.24, 0.30), (0.215, 0.33), (0.19, 0.335), (0.20, 0.36), (0.17, 0.385), (0.105, 0.40), (0.078, 0.46), (0.070, 0.56), (0.088, 0.62), (0.112, 0.64), (0.104, 0.665), (0.14, 0.70), (0.30, 0.765), (0.40, 0.84), (0.435, 0.905), (0.480, 0.925), (0.488, 0.942), (0.474, 0.952), (0.430, 0.945), (0.36, 0.865), (0, 0.80)], 32)))
    rib = square.made('pool-rib', square.ribs, [(0.150, 0.704), (0.215, 0.732), (0.300, 0.766), (0.365, 0.812), (0.408, 0.862), (0.430, 0.900)], 20, 0.84, 0.016)
    lay(m, 'stone-marble', rib, [rot('y', 18.0 * k) for k in range(20)])
    curl = square.made('leg-leaf', square.leaf_up, 0.036, 0.16, (0.010, 0.014, 0.017, 0.022, 0.032, 0.050, 0.058))
    lay(m, 'stone-marble', curl, [rot('y', 45.0 * k) @ shift(0, 0.40, 0.082) @ size(1.25, 1.1, 0.9) for k in range(8)])
    m.add('lit-water', geo(lathe([(0, 0.915), (0.424, 0.915), (0.432, 0.930), (0, 0.936)], 28)))
    m.add('stone-bronze', geo(lathe([(0, 0.90), (0.075, 0.90), (0.055, 0.945), (0.030, 0.970), (0.034, 0.990), (0.060, 1.010), (0.076, 1.050), (0.070, 1.100), (0.042, 1.150), (0.012, 1.180), (0, 1.182)], 20)))
    knob = square.made('knob', ball, 1.0, (0, 0, 0), 2)
    lay(m, 'stone-bronze', knob, [shift(0, 1.022 + 0.027 * j, 0) @ rot('y', 360 * (k + 0.5 * (j % 2)) / 9) @ shift(0, 0, (0.066, 0.074, 0.070, 0.056, 0.036)[j]) @ rot('x', -25) @ size(0.021, 0.018, 0.010) for j in range(5) for k in range(9)])
    way = [(0, 0.930, 0.440), (0, 0.950, 0.490), (0, 0.925, 0.555), (0, 0.845, 0.622), (0, 0.705, 0.683), (0, 0.515, 0.727), (0, 0.300, 0.755)]
    spout = whole(geo(tube(way, [0.017, 0.016, 0.0145, 0.013, 0.012, 0.011, 0.010], 6, caps=False)))      # a rope of water, as the finish draws one: on flat cards it was a chain of blocks
    m.add('lit-spray', scatter(spout, [place(0, 0, 0, 45 * k + 20) for k in range(8)]))
    m.add('lit-splash', scatter(flora.card(1.0), [place(0.755 * math.sin(a), 0.29, 0.755 * math.cos(a), math.degrees(a)) @ size(0.22, 0.13, 0.22) for a in [(45 * k + 20) * tkit.RAD for k in range(8)]]))
    # lilies
    pad = two_sided(grid(lambda u, v: ((0.03 + 0.97 * v) * math.sin(0.24 + u * (TAU - 0.48)), 0.10 * v ** 6 + 0.018 * math.sin(9 * u * TAU) * v * v, (0.03 + 0.97 * v) * math.cos(0.24 + u * (TAU - 0.48))), 18, 3))
    spots = [(-1.18, -0.68, 0.19), (-0.98, -0.34, 0.14), (-1.24, -0.28, 0.12), (-1.26, 0.60, 0.16), (-1.00, 0.74, 0.11), (1.14, 0.64, 0.20), (1.26, 0.24, 0.13), (0.86, 0.78, 0.13), (1.18, -0.70, 0.15), (0.94, -0.80, 0.10)]
    lay(m, 'stone-leaf-box', pad, [place(x, 0.302 + 0.0012 * k, z, 97 * k, (q, 0.3, q)) for k, (x, z, q) in enumerate(spots)])
    lily, eye = water_lily()
    at = [place(x + 0.03, 0.312, z, 30 * k, 0.095 + 0.015 * (k % 3)) for k, (x, z, q) in enumerate(spots) if k in (0, 3, 5, 8)]
    lay(m, 'stone-petal-white', lily, at)
    lay(m, 'stone-petal-gold', eye, at)
    # what is left on its edge, and lamps after hours
    lamps = [place(x, 0.413, z, 40 * k + 15) for k, (x, z) in enumerate(((-1.62, -1.10), (1.62, -1.12), (-1.60, 1.12), (1.63, 1.08)))]
    clay_lamps(m, lamps)
    lay(m, 'stone-gold', square.made('coin-left', lathe, [(0, 0), (0.012, 0), (0.012, 0.0022), (0, 0.0022)], 12), [place(x, 0.4155, z) for x, z in ((0.42, 1.16), (0.47, 1.19), (-1.62, 0.22), (0.40, 1.21))])
    wet = [rot('y', s) @ shift(x, 0.0, z) for s, z, w_ in ((0, 1.31, 1.75), (180, 1.31, 1.75), (90, 1.81, 1.25), (270, 1.81, 1.25)) for x in [r.uniform(-w_, w_) for _ in range(9)]]
    m.add('stone-blade-grass', scatter(flora.card(1.0), [M @ rot('y', 360 * r.random()) @ shift(0, 0.004, 0) @ size(q := 0.05 + 0.07 * r.random() ** 2, q * 0.8, q) for M in wet]))


@cache
def water_lily():
    """(petals, the gold in the middle), 1 m in radius, floating at y = 0."""
    out = []
    for n, long, lean, wide in ((9, 1.0, 72, 0.30), (8, 0.86, 48, 0.28), (6, 0.66, 24, 0.24)):
        p = two_sided(grid(lambda u, v: (wide * (2 * u - 1) * math.sin(math.pi * min(1.0, 0.16 + 0.84 * v)) ** 0.8, long * v, -0.10 * (1 - (2 * u - 1) ** 2) * long + 0.26 * v * v * long), 2, 4))
        out += [p.xf(rot('y', 360 * (k + 0.5 * (n == 8)) / n) @ rot('x', lean)) for k in range(n)]
    eye = merge([geo(lathe([(0, 0), (0.05, 0.0), (0.03, 0.34), (0, 0.36)], 4)).xf(rot('y', 137 * k) @ shift(0, 0.05, 0.07 + 0.012 * k) @ rot('x', 8 + 2 * k)) for k in range(12)])
    return merge(out), eye


@cache
def lamp_():
    """A clay lamp: a round body with a filling hole and a figured top, a spout at +x, a ring to hold it by."""
    body = lathe([(0, 0.004), (0.030, 0.0), (0.036, 0.004), (0.046, 0.016), (0.047, 0.024), (0.040, 0.031), (0.036, 0.031), (0.033, 0.028), (0.014, 0.027), (0.010, 0.022), (0, 0.020)], 22)
    spout = loft([[(x, y0 + (y1 - y0) * (0.5 - 0.5 * math.cos(a)), w * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]] for x, y0, y1, w in ((0.030, 0.004, 0.029, 0.020), (0.056, 0.008, 0.028, 0.014), (0.076, 0.010, 0.031, 0.018), (0.090, 0.016, 0.031, 0.012))])
    ring = tube([(-0.040 - 0.020 * (1 - math.cos(a)), 0.020 + 0.016 * math.sin(a), 0) for a in np.linspace(0.2, TAU - 0.2, 10)], 0.0055, 7)
    return geo(join(body, spout, ring))


def clay_lamps(m, at):
    at = [np.array(M) for M in at]
    lay(m, 'stone-clay', lamp_(), at)
    lay(m, 'stone-soot', square.made('wick', lathe, [(0, 0), (0.008, 0), (0.0085, 0.0035), (0, 0.0045)], 10), [M @ shift(0.078, 0.0295, 0) for M in at])
    lay(m, 'lit-ember', fronts.proto('flame', fronts.flame), [M @ shift(0.078, 0.032, 0) @ size(1.15) for M in at], 'night')


# -- the beds

def kerbs(m):
    """Cut stones round each bed, their joints open, a square one at each corner; inside them the earth, dug and heaped."""
    r, put = tkit.rng('bed kerbs'), {}
    kinds = (1.02, 1.30)
    corner = geo(block(-0.115, 0.115, -0.04, 0.205, -0.115, 0.115, bevel=0.022))
    corners = []
    for x0, x1, z0, z1 in BED:
        for G, a, b in ((place(0, 0, z0, 180), -x1, -x0), (place(0, 0, z1, 0), x0, x1), (place(x0, 0, 0, 270), z0, z1), (place(x1, 0, 0, 90), -z1, -z0)):
            n, at = 4, a + 0.11
            share = [0.8 + 0.4 * r.random() for _ in range(n)]
            for s in share:
                long = (b - a - 0.22) * s / sum(share)
                k = int(long > 1.18)
                put.setdefault((k, int(r.random() * 2)), []).append(G @ place(at + long / 2, -0.012 * r.random(), -0.055 + 0.006 * r.random(), 0.8 * (r.random() - 0.5), ((long - 0.012) / kinds[k], 1, 1)))
                at += long
        corners += [place(x, 0.004 * r.random(), z, 90 * int(4 * r.random()) + 2 * r.random()) for x in (x0, x1) for z in (z0, z1)]
    for (k, v), Ms in put.items():
        lay(m, STONE, walls.stone(kinds[k], 0.185, 0.165, 60 + v, n=4, wear=1.2), Ms)
    lay(m, STONE, corner, corners)

    def dug(u, v):
        x, z = 5.06 * (u - 0.5), 4.96 * (v - 0.5)
        lift = min(1.0, 8 * min(u, 1 - u, v, 1 - v))
        return (x, SOIL - 0.05 + lift * (0.030 + 0.026 * math.sin(x * 9.5 + 0.5 * math.sin(3 * z)) + 0.018 * math.sin(2.3 * z + x) + 0.010 * math.sin(17 * z + 5 * x)), z)
    earth = grid(dug, 40, 14)
    earth = square.facing(earth, 'y')
    lay(m, 'stone-soil', earth, [place((x0 + x1) / 2, 0, (z0 + z1) / 2, 180 * (k % 2)) for k, (x0, x1, z0, z1) in enumerate(BED)])
    lay(m, 'stone-soil', square.made('coal', square.coal), [place(r.uniform(x0 + 0.5, x1 - 0.5), SOIL - 0.012, r.uniform(z0 + 0.5, z1 - 0.5), 360 * r.random(), q := 0.014 + 0.034 * r.random() ** 2) for x0, x1, z0, z1 in BED for _ in range(9)])


@cache
def clipped(seed):
    """A metre of the hedge's face as shears leave it: nearly flat, its edges nearly straight. Its ends are true, so that any two lengths meet."""
    r = tkit.rng(('clipped', seed))
    section = [(-0.103, -0.05), (-0.107, 0.12), (-0.101, 0.258), (-0.074, 0.291), (0.0, 0.298), (0.074, 0.291), (0.101, 0.258), (0.107, 0.12), (0.103, -0.05)]
    rows = [[(x, y + (0.022 * (r.random() - 0.5) if inner and y > 0.2 else 0.0), z + (0.020 * (r.random() - 0.5) if inner else 0.0)) for z, y in section] for x, inner in ((-0.5, 0), (-0.31, 1), (-0.12, 1), (0.10, 1), (0.30, 1), (0.5, 0))]
    n = len(section)
    V = [p for row in rows for p in row]
    L = [k for i in range(5) for j in range(n - 1) for k in (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j)]      # x up the rows, z across: this way round they look out
    g = tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(5 * (n - 1), 4, dtype=np.int64))
    return whole(square.soft(g))


@cache
def clipped_ball(q, at=(0, 0, 0), seed=0, fine=2):
    """A ball of it, no rounder than a gardener's eye."""
    return square.soft(geo(flora.rough(ball(q, at, fine), 0.07 * q, 2.0 / q, seed)))


def hedges(m):
    """Box round every bed, clipped knee high, with a ball at each corner: one skin of small leaves, and new shoots standing out of the cut."""
    core = sculpt.slab((-0.52, 0.0, -0.105), (0.52, 0.31, 0.105), 0.05)
    metre = [sown(flora.ruffled(core, 0.012, 0.11, 3 + k), 60, 0.105, ('hedge', k), wide=0.98, step=0.045, sink=-0.006, reach=0.12, swing=26.0, flat=True, loose=0.40) for k in range(2)]
    laid, inside, balls = [[], []], [], []
    j = 0
    for x0, x1, z0, z1 in BED:
        for along, a, b, c in ((True, x0, x1, z0 + 0.36), (True, x0, x1, z1 - 0.36), (False, z0, z1, x0 + 0.36), (False, z0, z1, x1 - 0.36)):
            step = (b - a - 0.72) / 4
            for k in range(4):
                u = a + 0.36 + step * (k + 0.5)
                laid[j % 2].append((place(u, SOIL - 0.02, c, 180.0 * (k % 2)) if along else place(c, SOIL - 0.02, u, 90 + 180.0 * (k % 2))) @ size(step, 1, 1))
                j += 1
            inside += [block(*(x + s * 0.098 for s in (-1, 1)), SOIL - 0.05, SOIL + 0.27, *(c + s * 0.098 for s in (-1, 1)), bevel=0) for x in ((a + 0.36, b - 0.36) if along else ())]      # under the balls at its corners
        balls += [place(x, SOIL + 0.27, z, 90 * k + 40 * j) for k, (x, z) in enumerate(((x0 + 0.36, z0 + 0.36), (x1 - 0.36, z0 + 0.36), (x0 + 0.36, z1 - 0.36), (x1 - 0.36, z1 - 0.36)))]
    for k in (0, 1):
        m.add('stone-sprig-box', scatter(metre[k], laid[k]))
        m.add('stone-box', scatter(clipped(k), laid[k]))
    m.add('stone-box', geo(join(*inside)))
    m.add('stone-sprig-box', scatter(sown(flora.ruffled(sculpt.ell((0, 0, 0), 0.215), 0.012, 0.10, 4), 90, 0.080, 'box ball', wide=0.98, step=0.04, sink=-0.006, reach=0.10, swing=26.0, flat=True, loose=0.40), balls))
    m.add('stone-box', scatter(whole(clipped_ball(0.214, fine=3)), balls))


def topiary(m):
    """A bay cut to a ball over a ball in the middle of three beds, and a small one in a jar each side of the burrow's door."""
    big, small = sculpt.ell((0, 1.02, 0), 0.40), sculpt.ell((0, 1.72, 0), 0.25)
    crown = sown(flora.ruffled(sculpt.blend(0.01, big, small), 0.02, 0.12, 7), 330, 0.095, 'bay', wide=0.95, step=0.05, sink=-0.006, reach=0.12, swing=26.0, flat=True, loose=0.40)
    at = [place((x0 + x1) / 2, SOIL, (z0 + z1) / 2, 70 * k) for k, (x0, x1, z0, z1) in enumerate(BED) if k != 3]
    doors = [shift(-AT[0], 0, -AT[2]) @ place(-4.3 + 0.30, 0.14 + 0.29, 110.5 - s * 1.52, 40 * s, 0.62) for s in (-1, 1)]
    m.add('stone-sprig-box', scatter(crown, at + doors))
    m.add('stone-bark', scatter(geo(tube([(0, -0.02, 0), (0.012, 0.4, 0.008), (-0.006, 1.0, 0), (0, 1.6, 0)], [0.040, 0.028, 0.026, 0.020], 10)), at + doors))
    m.add('stone-box', scatter(whole(square.skins([clipped_ball(0.398, (0, 1.02, 0), 1, 3), clipped_ball(0.246, (0, 1.72, 0), 2, 3)])), at + doors))


@cache
def lavender():
    """A clump a hand and a half across: (grey leaves, stalks, heads)."""
    r = tkit.rng('lavender clump')
    head = geo(lathe([(0, 0), (0.0100, 0.014), (0.0060, 0.030), (0.0100, 0.050), (0, 0.082)], 4))
    stalk = geo(tube([(0, 0, 0), (0, 1, 0)], 0.0022, 3, caps=False))
    stalks, heads = [], []
    for k in range(28):
        x, z = spot_on(28, k)
        S = shift(0.13 * x, 0.06, 0.13 * z) @ rot('y', math.degrees(math.atan2(x, z))) @ rot('x', (6 + 32 * math.hypot(x, z)) * (0.75 + 0.5 * r.random()))
        tall = 0.36 + 0.13 * r.random()
        stalks.append(stalk.xf(S @ size(1, tall, 1)))
        heads.append(head.xf(S @ shift(0, tall - 0.012, 0) @ size(1.15 + 0.35 * r.random())))
    return sown(sculpt.ell((0, 0.13, 0), (0.17, 0.15, 0.17)), 70, 0.24, 'lavender', wide=0.42, up=1.1, step=0.05, sink=0.05, swing=80), merge(stalks), merge(heads)


@cache
def rose_bush():
    """(leaf cards, leaves cut to shape, canes, flowers), 0.75 m high."""
    r = tkit.rng('rose bush')
    field = sculpt.blend(0.08, sculpt.ell((0, 0.36, 0), (0.24, 0.24, 0.24)), sculpt.ell((0.12, 0.52, 0.05), 0.16), sculpt.ell((-0.10, 0.48, -0.08), 0.16))
    cards = sown(flora.ruffled(field, 0.05, 0.16, 5), 80, 0.165, 'rose', wide=0.9, up=0.9, step=0.06, sink=0.08, swing=85)
    canes, leaf, heads = [], [], []
    for k in range(9):
        a = TAU * k / 9 + 0.4 * r.random()
        lean, tall = 0.16 + 0.20 * r.random(), 0.50 + 0.24 * r.random()
        tip = np.array([lean * math.sin(a), tall, lean * math.cos(a)])
        canes.append(geo(tube([(0.03 * math.sin(a), 0, 0.03 * math.cos(a)), tuple(tip * [0.55, 0.55, 0.55]), tuple(tip)], [0.008, 0.006, 0.004], 5)))
        for t in (0.55, 0.78, 0.94):
            p = tip * [t, t, t]
            b = a + (-1) ** int(t * 9) * 1.2
            leaf.append(walls.leaves(walls.OVAL, 3, k % 2, 0.4, 0.34).xf(walls.facing(p, (math.sin(b), 0.35, math.cos(b)), (0.2 * math.sin(b), 1.0, 0.2 * math.cos(b)), 0.135)))
        heads.append(walls.rose_head().xf(flora.outward(tip, (math.sin(a) * 0.7, 0.9, math.cos(a) * 0.7), 1.0, r.random() * TAU) @ size(0.080 + 0.030 * r.random())))
    return cards, merge(leaf), merge(canes), merge(heads)


@cache
def poppies():
    """A clump of three open and two in bud: (stalks and leaves, petals, black hearts)."""
    r = tkit.rng('poppies')
    green, petals, hearts = [], [], []
    petal = two_sided(grid(lambda u, v: ((0.30 + 0.62 * v) * (2 * u - 1) * 0.86, 0.10 + 0.62 * v - 0.18 * v ** 3 + 0.045 * math.sin(8 * u) * v, 0.90 * v - 0.16 * (2 * u - 1) ** 2 * v), 4, 3))
    for k in range(5):
        a, tall = TAU * k / 5 + 0.5 * r.random(), 0.34 + 0.16 * r.random()
        top = np.array([0.13 * math.sin(a) * (0.6 + r.random()), tall, 0.13 * math.cos(a) * (0.6 + r.random())])
        if k < 3:
            green.append(geo(tube([(0.02 * math.sin(a), 0, 0.02 * math.cos(a)), tuple(top * [0.5, 0.55, 0.5] + [0.02, 0, 0]), tuple(top)], 0.0030, 4)))
            P = flora.outward(top, (math.sin(a) * 0.4 + 0.2, 1.0, math.cos(a) * 0.4), 1.0, r.random() * TAU) @ size(0.050)
            petals += [petal.xf(P @ rot('y', 90 * j + (0 if j % 2 else 6)) @ size(1.0 if j % 2 else 0.92)) for j in range(4)]
            hearts.append(geo(lathe([(0, 0.05), (0.30, 0.10), (0.34, 0.20), (0.20, 0.30), (0.16, 0.44), (0.20, 0.50), (0, 0.56)], 9)).xf(P))
        else:                                                       # a bud hangs its head till the day it opens
            hook = top + [0.03, -0.03, 0.0]
            green.append(geo(tube([(0, 0, 0), tuple(top * [0.6, 0.7, 0.6]), tuple(top + [0.012, 0.012, 0]), tuple(hook)], 0.0030, 4)))
            green.append(geo(ball(1.0, (0, 0, 0), 2)).xf(shift(*(hook - [0, 0.014, 0])) @ size(0.011, 0.019, 0.011)))
    for k in range(9):
        a = TAU * k / 9 + r.random()
        blade = [(0, 0)] + [((0.18 if j % 2 else 0.34) * (1 - j / 9), 0.1 * j) for j in range(1, 9)] + [(0, 1.0)]
        o = blade + [(-x, y) for x, y in reversed(blade[1:-1])]
        green.append(two_sided(geo_sheet(o)).xf(rot('y', math.degrees(a)) @ shift(0, 0.01, 0.01) @ rot('x', 52 + 16 * r.random()) @ size(0.17, 0.20, 0.17)))
    return merge(green), merge(petals), merge(hearts)


def geo_sheet(outline):
    """A flat outline in x and y, as strips from its left edge to its right."""
    n = len(outline)
    half = n // 2
    left = [outline[0]] + [outline[k] for k in range(1, half)] + [outline[half]]
    right = [outline[0]] + [outline[-k] for k in range(1, half)] + [outline[half]]
    V = [(x, y, 0.10 * abs(x)) for x, y in left] + [(x, y, 0.10 * abs(x)) for x, y in right]
    k, L = len(left), []
    for i in range(k - 1):
        L += [i, k + i, k + i + 1, i + 1]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(k - 1, 4, dtype=np.int64))


@cache
def daisies():
    """Nine daisies on their leaves: (green, petals, eyes)."""
    r = tkit.rng('daisies')
    ray = two_sided(grid(lambda u, v: (0.15 * (2 * u - 1) * math.sin(math.pi * (0.22 + 0.62 * v)), 0.16 * v * (1 - v), 0.22 + 0.78 * v), 1, 2))
    green, petals, eyes = [], [], []
    for k in range(9):
        x, z = spot_on(9, k)
        top = np.array([0.15 * x, 0.17 + 0.11 * r.random(), 0.15 * z])
        green.append(geo(tube([(0.09 * x, 0, 0.09 * z), tuple(top)], 0.0022, 3, caps=False)))
        P = flora.outward(top, (x * 0.5, 1.0, z * 0.5), 1.0, r.random() * TAU) @ size(0.026 + 0.006 * r.random())
        petals += [ray.xf(P @ rot('y', 360 * j / 13)) for j in range(13)]
        eyes.append(geo(lathe([(0, 0.02), (0.30, 0.02), (0.26, 0.16), (0.13, 0.24), (0, 0.26)], 9)).xf(P))
    leaf = walls.leaves(walls.OVAL, 4, 0, 0.30, 0.35)
    green += [leaf.xf(walls.facing((0.07 * math.sin(a), 0.01, 0.07 * math.cos(a)), (math.sin(a), 0.5, math.cos(a)), (0, 1, 0), 0.10)) for a in np.linspace(0, TAU, 8)[:-1]]
    return merge(green), merge(petals), merge(eyes)


@cache
def lily():
    """A white lily in flower, 0.95 m: (green, trumpets, anthers)."""
    r = tkit.rng('lily')
    green, white, gold = [geo(tube([(0, 0, 0), (0.012, 0.5, 0), (0, 0.86, 0)], [0.0075, 0.006, 0.0045], 7))], [], []
    strap = two_sided(grid(lambda u, v: (0.085 * (2 * u - 1) * math.sin(math.pi * min(1, 0.12 + 0.88 * v)) ** 0.7, 0.02 + 0.55 * v - 0.60 * v * v, v), 2, 4))
    for k in range(26):
        t = k / 26
        green.append(strap.xf(shift(0.012 * math.sin(3 * t), 0.05 + 0.66 * t, 0) @ rot('y', 137.5 * k) @ size(0.20 - 0.11 * t)))
    petal = two_sided(grid(lambda u, v: (0.30 * (2 * u - 1) * math.sin(math.pi * (0.10 + 0.86 * v)), v, 0.10 + 0.10 * v + 0.62 * v ** 3.2 - 0.08 * (2 * u - 1) ** 2), 2, 5))
    for k in range(4):
        P = shift(0, 0.80 + 0.035 * k, 0) @ rot('y', 100 * k + 20 * r.random()) @ shift(0, 0, 0.05) @ rot('x', 62 - 9 * k) @ size(0.115)
        white += [petal.xf(P @ rot('y', 60 * j)) for j in range(6)]
        green.append(geo(tube([(0, 0.79 + 0.03 * k, 0), tuple((P @ np.array([0, 0.04, 0, 1.0]))[:3])], 0.004, 4)))
        gold += [geo(tube([(0, 0.1, 0), (0.09 * math.sin(a), 0.92, 0.09 * math.cos(a))], [0.012, 0.030], 4)).xf(P) for a in (0.4, 2.5, 4.6)]
    return merge(green), merge(white), merge(gold)


@cache
def acanthus():
    """A clump of acanthus: ten leaves about a foot, each two cards, the first standing out of the earth and the second bent over from its head."""
    r, Ms, which, shade = tkit.rng('acanthus'), [], [], []
    for k in range(10):
        q, inner = 0.40 * (0.84 + 0.32 * r.random()), k > 6
        R = rot('y', 51.4 * k + 18 * r.random()) @ shift(0, 0, 0.03)
        steep, over = (72, 24) if inner else (48 + 10 * r.random(), -16 + 20 * r.random())      # degrees over the ground: from its foot to its bend, and past it
        head = np.array([0, q * math.sin(math.radians(steep)), q * math.cos(math.radians(steep))])
        n = r.randrange(32)
        for part, (at, up) in enumerate((((0, 0, 0), steep), (head, over))):
            c, s = math.cos(math.radians(up)), math.sin(math.radians(up))
            Ms.append(R @ np.array([(-0.78 * q, 0, 0, at[0]), (0, s * q, c * q, at[1]), (0, c * q, -s * q, at[2]), (0, 0, 0, 1)]))      # along the leaf, and its face up
            which.append(2 * n + part)
            shade.append(0.72 if not part else 0.96)
    return whole(walls.cards(Ms, 1.0, 'acanthus', shade, 0.95, (0, 1, 0), 0.6, which))


@cache
def acanthus_flower():
    """(stem and hoods, lips) of a spike 1.5 m tall: ten rings of four hooded bracts, each ring turned past the one below, a pale lip hanging out from under each."""
    r, V, L, lips, M = tkit.rng('acanthus flower'), [], [], [], []
    for j in range(10):
        y, q = 0.50 + 0.092 * j, 1.06 - 0.058 * j
        for k in range(4):
            a = TAU * (k + 0.5 * (j % 2)) / 4 + 0.25 * (r.random() - 0.5)
            d, s = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
            at = lambda out, up, side: tuple(d * out * q + s * side * q + np.array([0, y + up * q, 0]))
            b = len(V)
            V += [at(0.012, 0.010, -0.086), at(0.084, -0.022, 0.0), at(0.012, 0.010, 0.086), at(0.090, 0.112, 0.0)]
            L += [b, b + 3, b + 1, b + 1, b + 3, b + 2]
            b = len(lips)
            lips += [at(0.040, 0.004, 0.0), at(0.086, -0.012, 0.036), at(0.112, -0.052, 0.0), at(0.086, -0.012, -0.036)]
            M += [b, b + 3, b + 2, b, b + 2, b + 1]
    tri = lambda P, I: tkit.Geo(np.array(P, dtype=np.float64), np.array(I, dtype=np.int64), np.full(len(I) // 3, 3, dtype=np.int64))
    stem = geo(tube([(0, 0, 0), (0.012, 0.7, 0.004), (0, 1.52, 0)], [0.020, 0.017, 0.006], 5, caps=False))
    return merge([whole(stem), whole(tri(V, L))]), whole(tri(lips, M))


def cabbage():
    """A cabbage as it grows, 0.62 m across: outer leaves flat on the earth, the next cupped, the heart shut."""
    def leaf(u, v):
        s = 2 * u - 1
        w = 0.60 * math.sin(math.pi * min(1.0, 0.10 + 0.80 * v ** 0.8)) ** 0.8
        return (s * w, 0.10 + 0.30 * v * v + 0.08 * s * s + 0.045 * math.sin(11 * u + 3) * v, v * (1 - 0.10 * s * s))
    g = two_sided(grid(leaf, 6, 4))
    out = [g.xf(rot('y', 51.4 * k + 8 * (k % 2)) @ rot('x', 8) @ size(0.31, 0.26, 0.31)) for k in range(7)]
    out += [g.xf(rot('y', 72 * k + 20) @ shift(0, 0.02, 0.01) @ rot('x', -34) @ size(0.21, 0.24, 0.21)) for k in range(5)]
    out += [geo(ball(0.092, (0, 0.115, 0), 2, (1, 0.92, 1)))]
    out += [g.xf(rot('y', 120 * k) @ shift(0, 0.03, -0.015) @ rot('x', -72) @ size(0.13, 0.13, 0.17)) for k in range(3)]
    return merge(out)


@cache
def beans():
    """Beans up three canes tied at the top, 1.7 m: (canes, twine, vines, leaves, flowers)."""
    r = tkit.rng('beans')
    foot = [(0.26 * math.sin(a), 0.0, 0.26 * math.cos(a)) for a in (0.2, 0.2 + TAU / 3, 0.2 + 2 * TAU / 3)]
    top = np.array([0, 1.55, 0])
    canes = [geo(tube([p, tuple(top + (top - np.array(p)) * 0.13)], [0.011, 0.007], 6)) for p in foot]
    twine = [geo(tube([(0.028 * math.sin(a), 1.535 + 0.0045 * a, 0.028 * math.cos(a)) for a in np.linspace(0, 4 * TAU, 25)], 0.0035, 3))]
    vines, leaf, bloom = [], [], []
    for k, p in enumerate(foot):
        way = [np.array(p) + (top - np.array(p)) * t + 0.026 * np.array([math.sin(30 * t + k), 0, math.cos(30 * t + k)]) for t in np.linspace(0, 0.98, 25)]
        vines.append(geo(tube([tuple(q) for q in way], 0.0040, 3)))
        for j in range(10):
            q, a = way[2 + 2 * j + (k % 2)], 2.1 * j + k
            out = np.array([math.sin(a), 0.1, math.cos(a)])
            leaf.append(walls.leaves(walls.OVAL, 3, j % 2, 0.35, 0.40).xf(walls.facing(q + out * 0.02, out + [0, -0.2, 0], (0.3 * out[0], 1.0, 0.3 * out[2]), 0.15 - 0.004 * j)))
            if j % 2:
                bloom += [square.floret().xf(flora.outward(q + out * (0.07 + 0.02 * i) + [0, 0.03 * i, 0], out, 1.0, i) @ size(0.015)) for i in range(3)]
    return merge(canes), merge(twine), merge(vines), merge(leaf), merge(bloom)


@cache
def leek():
    """A leek in its row: (white, green shank, straps)."""
    return tuple(market.made(k).xf(shift(0, -0.055, 0) @ size(1.45)) for k in ('leek', 'shank', 'leektop'))


PLANTS = {
    'lavender': (lavender, (('stone-sprig-olive', None), ('stone-leaf-olive', None), ('stone-petal-violet', None))),
    'poppy': (poppies, (('stone-leaf-box', None), ('stone-petal-red', 'day'), ('stone-soot', 'day'))),
    'daisy': (daisies, (('stone-leaf-box', None), ('stone-petal-white', 'day'), ('stone-petal-gold', 'day'))),
    'lily': (lily, (('stone-leaf-box', None), ('stone-petal-white', None), ('stone-petal-gold', None))),
    'beans': (beans, (('stone-wood-worn', None), ('stone-rope', None), ('stone-bark', None), ('stone-leaf-box', None), ('stone-petal-red', None))),
    'leek': (leek, (('stone-petal-white', None), ('stone-fruit-green', None), ('stone-leaf-box', None))),
}


def planting(m):
    """Four beds, four minds: herbs by the gate, flowers across from them, the kitchen's rows, roses."""
    r = tkit.rng('planting')
    put = {}
    mid = [((x0 + x1) / 2, (z0 + z1) / 2) for x0, x1, z0, z1 in BED]

    def set_(kind, bed, x, z, q=1.0, spread=0.12):
        put.setdefault(kind, []).append(place(mid[bed][0] + x, SOIL - 0.02, mid[bed][1] + z, 360 * r.random(), q * (1 - spread + 2 * spread * r.random())))
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                 # herbs: lavender in a square about the bay, sage and thyme before it, acanthus in the corners
        set_('acanthus', 0, sx * 1.62, sz * 1.55, 0.62)
        for k in range(4):
            set_('lavender', 0, sx * (0.62 + 0.24 * (k % 2)) if k < 2 else sx * 0.95, sz * (0.95 if k < 2 else 0.25 + 0.36 * (k - 2)), 0.95)
    for k in range(9):
        set_('sage', 0, -1.45 + 0.36 * k, 1.72 if k % 2 else 1.50, 0.80)
        set_('sage', 0, -1.45 + 0.36 * k, -1.72 if k % 2 else -1.50, 0.80)
        set_('thyme', 0, 1.62 - 0.10 * (k % 2), -1.1 + 0.28 * k, 0.72)
        set_('thyme', 0, -1.62 + 0.10 * (k % 2), -1.1 + 0.28 * k, 0.72)
    for bed, n, far in ((0, 14, 1.30), (1, 7, 1.70), (3, 9, 1.70)):    # and grey herbs in what was bare, close enough to touch
        for k in range(n):
            a = TAU * (k + 0.4 * r.random()) / n
            q = far / max(abs(math.sin(a)), abs(math.cos(a)))
            set_('sage', bed, q * math.sin(a), q * math.cos(a), 0.62)
    for k in range(13):                                                 # flowers: lilies at the back, poppies and daisies through each other in drifts
        a = TAU * k / 13
        set_('lily', 1, 0.72 * math.sin(a), 0.72 * math.cos(a), 0.92) if k % 2 == 0 else set_('sage', 1, 0.80 * math.sin(a), 0.80 * math.cos(a), 0.7)
    for bed, n in ((1, 30), (3, 10)):
        for k in range(n):
            x, z = spot_on(n, k, 0.42)
            set_('poppy' if (k * 7) % 5 < 2 else 'daisy', bed, 1.78 * x, 1.74 * z, 1.05)
    for bed, n in ((1, 18), (0, 8), (3, 10)):
        for k in range(n):
            x, z = spot_on(n, k, 0.40)
            set_('thyme', bed, 1.80 * x, 1.76 * z, 0.66)
    for row in range(3):                                                # the kitchen's: rows of cabbages, of leeks, and beans at both ends
        for k in range(5):
            if not (row == 1 and k == 2):
                set_('cabbage', 2, -1.42 + 0.71 * k, -0.42 + 0.72 * row - (0.0 if row else 0.05), 0.95)
    for k in range(17):
        put.setdefault('leek', []).append(place(mid[2][0] - 1.62 + 0.20 * k, SOIL - 0.02, mid[2][1] + 1.66 + 0.03 * math.sin(4 * k), 360 * r.random(), 0.95 + 0.2 * r.random()))
        put['leek'].append(place(mid[2][0] - 1.62 + 0.20 * k, SOIL - 0.02, mid[2][1] - 1.10 + 0.03 * math.sin(3 * k), 360 * r.random(), 0.8 + 0.2 * r.random()))
    for x in (-1.45, -0.5, 0.5, 1.45):
        set_('beans', 2, x, -1.60, 0.98, 0.04)
    for k in range(12):                                                 # roses, thick, with lavender at their feet toward the walk
        a = TAU * (k + 0.5) / 12
        set_('rose%d' % (k % 3), 3, 1.30 * math.sin(a), 1.28 * math.cos(a), 1.0)
    for k in range(7):
        set_('lavender', 3, -1.62, -1.35 + 0.45 * k, 0.85)
        set_('lavender', 3, -1.30 + 0.45 * k, -1.62, 0.85) if k else None
    for s in (-1, 1):
        for sx in (-1, 1):
            set_('acanthus', 1, 1.62 * sx, 1.58 * s, 0.58)
    # laid
    for kind, Ms in put.items():
        if kind in PLANTS:
            made, mats = PLANTS[kind]
            for g, (mat, layer) in zip(made(), mats):
                lay(m, mat, g, Ms, layer or 'shell')
    sage = sown(flora.ruffled(sculpt.ell((0, 0.13, 0), (0.24, 0.17, 0.24)), 0.04, 0.14, 5), 90, 0.135, 'sage', wide=0.8, up=0.8, step=0.05, sink=0.05, swing=80)
    thyme = sown(sculpt.ell((0, 0.02, 0), (0.36, 0.10, 0.36)), 90, 0.110, 'thyme', wide=0.95, step=0.05, sink=0.012, flat=True, loose=0.6)
    m.add('stone-sprig-olive', scatter(sage, put['sage']))
    m.add('stone-sprig-box', scatter(thyme, put['thyme']))
    m.add('stone-sprig-acanthus', scatter(acanthus(), put['acanthus']))
    spikes = [M @ place(0.13 * math.sin(2.4 * k + 2 * j), 0, 0.13 * math.cos(2.4 * k + 2 * j), 70 * k + 120 * j, 1.0 - 0.17 * j) @ rot('x', 3 + 3 * j) for k, M in enumerate(put['acanthus'][4:]) for j in range(2 if k % 3 else 1)]      # in the flowers' bed alone: by the gate one stands over them, and close to they are hoods of two sides
    for mat, g in zip(('stone-petal-mauve', 'stone-petal-lip'), acanthus_flower()):
        lay(m, mat, g, spikes)
    lay(m, 'stone-fruit-green', cabbage(), put['cabbage'])
    cards, leaf, canes, heads = rose_bush()
    every = put['rose0'] + put['rose1'] + put['rose2']
    m.add('stone-sprig-box', scatter(cards, every))
    lay(m, 'stone-leaf-box', leaf, every)
    lay(m, 'stone-bark', canes, every)
    for k, hue in enumerate(('stone-petal-red', 'stone-petal-white', 'stone-fruit-rose')):
        lay(m, hue, heads, put['rose%d' % k])
    # after hours what opened by day is shut, and what waits for the dark hangs lit among it
    shut = geo(lathe([(0, 0), (0.0065, 0.004), (0.0095, 0.016), (0.0060, 0.032), (0, 0.038)], 8))
    lay(m, 'stone-petal-red', shut, [M @ shift(0.13 * math.sin(a) * 0.9, 0.40 + 0.03 * k, 0.13 * math.cos(a) * 0.9) @ rot('x', 20) @ size(1.35) for M in put['poppy'] for k, a in enumerate((0.4, 1.7, 2.9))], 'night')
    lay(m, 'stone-petal-white', shut, [M @ shift(0.14 * x, 0.21, 0.14 * z) @ size(0.9) for M in put['daisy'] for x, z in (spot_on(5, k) for k in range(5))], 'night')
    star = walls.dusk_star()
    for k, hue in enumerate(('lit-cyan', 'lit-magenta')):
        at = [M @ shift(0.05, 0.0, 0) for M in put['lavender'][k::4]] + [M @ shift(0.10, 0.0, 0.05) for M in every[k::3]]
        lay(m, hue, star, [M @ shift(0.055, 0.512, 0) @ rot('y', 90) @ rot('x', -58) @ size(0.080) for M in at], 'night')
        lay(m, 'stone-leaf-box', square.made('star stalk', lambda: tube([(0, 0, 0), (0.004, 0.32, 0), (0.026, 0.505, 0), (0.055, 0.505, 0)], 0.0028, 4)), at, 'night')


# -- what stands about

def pots(m):
    """Four corners, four plants; a lemon each side of the bench, and one the gardener is at."""
    ped = geo(join(block(-0.29, 0.29, 0.0, 0.09, -0.29, 0.29, bevel=0.014), tkit.ring_moulding([(0, 0.09), (0.030, 0.09), (0.034, 0.110), (0.010, 0.140), (0, 0.140)], -0.235, 0.235, -0.235, 0.235), block(-0.235, 0.235, 0.09, 0.42, -0.235, 0.235, bevel=0.010), tkit.ring_moulding([(0, 0.40), (0.012, 0.40), (0.040, 0.440), (0.044, 0.470), (0, 0.470)], -0.235, 0.235, -0.235, 0.235), block(-0.24, 0.24, 0.40, 0.472, -0.24, 0.24, bevel=0.006)))
    corners = [((-9.0, -8.5), 0, 1.10), ((9.0, -8.5), 3, 1.30), ((-9.0, 8.5), 3, 1.30), ((9.0, 8.5), 0, 1.10)]
    lay(m, 'stone-marble', ped, [place(x, 0.015, z, 90 * k) for k, ((x, z), _, _) in enumerate(corners)])
    for k, ((x, z), which, q) in enumerate(corners):
        m.take(square.pot_plant(k, which=which), place(x, 0.487, z, 45 + 90 * k, q))
    r = tkit.rng('lemons')
    at = [place(9.02, 0, s * 1.62, 100 * s) for s in (-1, 1)] + [place(5.35, 0, 2.05, 30, 0.74)]
    crown = [[], []]                                                   # broad leaves, all round and close
    for k in range(46):
        y = 1 - 2 * (k + 0.5) / 46
        a, q = 2.39996 * k, math.sqrt(1 - y * y)
        n = np.array([q * math.sin(a), y, q * math.cos(a)])
        if y > -0.80:
            lump = r.uniform(0.74, 1.10)                                # in lumps, as it grew; no wider than the pot's own room: people stand beside it
            crown[r.random() < 0.36].append(walls.facing(np.array([0, 1.54, 0]) + n * [0.31, 0.44, 0.31] * lump, (n[0] * 0.3 + r.gauss(0, 0.4), 1.0, n[2] * 0.3 + r.gauss(0, 0.4)), n + [r.gauss(0, 0.3), 0.25, r.gauss(0, 0.3)], 0.31 + 0.12 * r.random()))
    shoots = [place(0.22 * math.sin(a), 1.72 + 0.16 * math.cos(1.7 * a), 0.22 * math.cos(a)) @ rot('y', math.degrees(a)) @ rot('x', r.uniform(6, 40)) @ size(r.uniform(0.20, 0.32)) for a in (0.3, 1.1, 1.9, 2.8, 3.6, 4.5, 5.2, 5.9)]      # and this year's shoots out of the top
    for k, green in enumerate(walls.greens(walls.OVAL)):
        m.add(green, scatter(walls.patch(walls.OVAL, 11 + k, 24, size=0.195, loose=2.4), [M @ C for M in at for C in crown[k]]))
    m.add(walls.greens(walls.OVAL)[1], scatter(walls.sprig(walls.OVAL, 3, 5, 0.9, 0.52), [M @ S for M in at for S in shoots]))
    boughs = [tube([(0, 0.40, 0), (0.02, 0.8, 0.01), (0, 1.16, 0)], [0.036, 0.029, 0.027], 11)] + [tube([(0, 1.10, 0), (0.12 * math.sin(a), 1.30, 0.12 * math.cos(a)), (0.26 * math.sin(a), 1.55, 0.26 * math.cos(a))], [0.020, 0.014, 0.007], 7) for a in (0.4, 1.9, 3.3, 4.9)]
    lay(m, 'stone-bark', geo(join(*boughs)), at)
    pot = geo(join(lathe([(0, 0.02), (0.185, 0.02), (0.195, 0.03), (0.258, 0.335), (0.268, 0.345), (0.268, 0.362), (0.300, 0.372), (0.308, 0.392), (0.306, 0.442), (0.294, 0.452), (0.262, 0.450), (0.246, 0.400), (0, 0.392)], 30), lathe([(0, 0.0), (0.225, 0.0), (0.270, 0.036), (0.262, 0.042), (0.232, 0.018), (0, 0.018)], 26)))
    lay(m, 'stone-clay', pot, at)
    leaf = square.made('leaf', square.leaf)
    swags = []
    for k in range(4):
        for j in range(9):
            t = (j - 4) / 4
            a, y = TAU * k / 4 + t * 0.70, 0.290 - 0.085 * (1 - t * t)
            swags.append(rot('y', math.degrees(a)) @ shift(0, y, 0.195 + (y - 0.03) * 0.2066 + 0.002) @ rot('x', 78) @ rot('y', -90 * (1 if t > 0 else -1) - 40 * t) @ size(0.080, 0.05, 0.058))
    lay(m, 'stone-clay', merge([leaf.xf(S) for S in swags]), at)
    lay(m, 'stone-leather', square.made('soil', square.heaped), [M @ shift(0, 0.415, 0) @ size(0.252, 1, 0.252) for M in at])
    lemon = market.made('lemon')
    hung = [M @ place(math.sin(a) * 0.425 * c, 1.53 + 0.50 * u, math.cos(a) * 0.425 * c, 360 * r.random(), 0.72 + 0.16 * r.random()) @ rot('x', 16 * r.random()) for M in at for a, u in [(TAU * r.random(), r.uniform(-0.80, 0.75)) for _ in range(17)] for c in [math.sqrt(1 - u * u)]]
    hung += [place(5.16, 0.055, 2.44, 40) @ rot('x', 80), place(8.62, 0.055, 1.30, 200) @ rot('x', 84)]
    lay(m, 'stone-petal-gold', lemon, hung)


def bench(m):
    """The seat at the end of the walk: a slab on lions' feet, a cushion's print worn in it, a book somebody has laid face down."""
    B = place(9.0, 0.02, 0, 270)
    m.add(STONE, square.seat([(1, -1, 0.052, 0.8), (-1, 1, 0.012, 0.7)]).xf(B @ shift(0, -0.02, 0)))
    leg = square.made('lion-leg', square.lion_leg)
    lay(m, STONE, leg, [B @ place(sx * 0.62, -0.012, sz * 0.045, 0 if sz > 0 else 180) for sx in (-1, 1) for sz in (-1, 1)])
    m.add(STONE, [geo(block(sx * 0.62 - 0.050, sx * 0.62 + 0.050, 0.03, 0.40, -0.055, 0.055, bevel=0.006)).xf(B) for sx in (-1, 1)] + [geo(tkit.dice(block(-0.571, 0.571, 0.13, 0.205, -0.026, 0.026, bevel=0.010), 0.3)).xf(B)])
    G = B @ place(0.66, 0.512, 0.03, 24)
    for s in (-1, 1):
        m.add('stone-leather', geo(block(0.004, 0.105, -0.0025, 0.0025, -0.075, 0.075, bevel=0.001)).xf(G @ size(s, 1, 1) @ shift(0, 0.030, 0) @ rot('z', -16)))
        m.add('stone-paper', geo(block(0.004, 0.100, -0.012, -0.003, -0.071, 0.071, bevel=0)).xf(G @ size(s, 1, 1) @ shift(0, 0.030, 0) @ rot('z', -16)))


def niche_more(m):
    """What has been brought to the niche: a garland on two nails over the shelf, fruit in a dish, a sprig, a taper."""
    G = IN['e'] @ shift(0, 0, 0.04)
    r = tkit.rng('niche garland')
    way = [(-0.78 + 1.56 * t, 2.30 - 0.30 * (1 - (2 * t - 1) ** 2), 0.40) for t in np.linspace(0, 1, 27)]
    laid = [[], []]
    for k in range(60):
        p = np.array(way[int(r.random() * 27)]) + np.array([r.gauss(0, 0.02), r.gauss(0, 0.018), 0.01 * r.random()])
        laid[k % 2].append(G @ walls.facing(p, (r.gauss(0, 1), r.gauss(-0.2, 0.7), 0.3), (r.gauss(0, 0.4), 0.3, 1.0), 0.085 + 0.03 * r.random()))
    m.add('stone-bark', geo(tube(way[::2], 0.010, 5)).xf(G))
    for k in (0, 1):
        m.add('stone-leaf-box', scatter(walls.leaves(walls.OVAL, 3, k, 0.62, 0.38, under=False), laid[k]))
    m.add('stone-petal-red', scatter(walls.rose_head(), [G @ flora.outward(np.array(way[3 + 5 * k]) + [0, 0.0, 0.03], (0.2 * (k - 2), 0.1, 1.0), 1.0, k) @ size(0.085) for k in range(5)]))
    m.add('stone-rope', geo(join(*[tube([(s * 0.78, 2.42, 0.36), (s * 0.79, 2.32, 0.40), (s * 0.80, 2.10, 0.385), (s * 0.785, 1.98, 0.39)], 0.007, 5) for s in (-1, 1)])).xf(G))
    D = G @ shift(-0.40, 0.84, 0.20)
    m.add('stone-glaze-green', geo(lathe([(0, 0), (0.05, 0), (0.054, 0.010), (0.095, 0.026), (0.098, 0.032), (0.088, 0.030), (0, 0.014)], 22)).xf(D))
    lay(m, 'stone-fruit-plum', square.made('fig', square.fig_), [D @ shift(0.045 * math.sin(2.1 * k), 0.022 + (0.030 if k == 4 else 0), 0.045 * math.cos(2.1 * k) * (k < 4)) @ rot('y', 70 * k) @ rot('z', 60) @ size(0.026) for k in range(5)])


def work(m):
    """Where the gardener works, at the north end of the walk: a bench of old boards, pots in stacks, a trug of cut roses, shears, a ball of twine, a shelf of
    seedlings on the wall with a lantern over it. And at the south end a barrow with a load of plants, a spade and a rake by it."""
    r = tkit.rng('potting')
    G = place(0.0, 0.02, -8.62, 0)
    top = 0.86
    m.add('stone-wood-grey', geo(market.boards(-0.78, 0.78, -0.30, 0.30, top, 4, 0.040, 'potting')).xf(G))
    legs = [market.sawn((sx * 0.66, 0, sz * 0.22), (sx * 0.66, top - 0.04, sz * 0.22), 0.070, 0.070, 0.008, 1.5, 0.4, sx + 3 * sz) for sx in (-1, 1) for sz in (-1, 1)]
    legs += [market.sawn((-0.66, y, z), (0.66, y, z), w_, 0.030, 0.005, 1.4, 0.5, y, (0, 0, 1)) for y, z, w_ in ((0.74, 0.262, 0.10), (0.74, -0.262, 0.10), (0.20, -0.262, 0.08))] + [market.sawn((sx * 0.66, 0.20, -0.26), (sx * 0.66, 0.20, 0.26), 0.08, 0.030, 0.005, 1.4, 0.4, sx, (1, 0, 0)) for sx in (-1, 1)]
    m.add('stone-wood-worn', geo(join(*legs)).xf(G))
    m.add('stone-wood-grey', geo(market.boards(-0.70, 0.70, -0.25, 0.25, 0.262, 3, 0.022, 'under')).xf(G))
    pot, plain = walls.flower_pot(0), []
    for x, z, n in ((-0.60, -0.12, 4), (-0.40, -0.17, 3), (-0.52, 0.10, 2)):
        plain += [G @ place(x + 0.004 * math.sin(3 * k), top + 0.036 * k + 0.001, z, 50 * k) @ rot('z', 1.5 * math.sin(5 * k)) for k in range(n)]
    plain += [G @ place(-0.20, top + 0.100, 0.13, 25) @ rot('z', 90) @ size(0.95), G @ place(0.42, 0.264, -0.02, 0, 1.5), G @ place(0.42, 0.312, -0.02, 40, 1.5), G @ place(0.42, 0.360, -0.02, 80, 1.5), G @ place(-0.05, 0.264, 0.04, 0, 1.4)]
    plain += [G @ place(x, 1.535, -0.245, 0, 0.72) for x in (-0.50, -0.30, -0.10, 0.12, 0.34)]
    lay(m, 'stone-clay', pot, plain)
    sprout = [M @ shift(0, 0.128, 0) for M in plain[-5:]]
    lay(m, 'stone-soot', walls.soil(), sprout)
    m.add('stone-sprig-box', scatter(flora.card(1.0), [M @ rot('y', 60 * k) @ size(0.13, 0.15 + 0.05 * (j % 3), 0.13) for j, M in enumerate(sprout) for k in range(3)]))
    # the shelf
    m.add('stone-wood-worn', geo(join(market.sawn((-0.66, 1.522, -0.235), (0.56, 1.522, -0.235), 0.21, 0.026, 0.005, 1.6, 0.4, 5, (0, 1, 0)), *[market.sawn((x, 1.30, -0.355), (x, 1.505, -0.17), 0.030, 0.030, 0.004, 1, None, x) for x in (-0.52, 0.42)], *[market.sawn((x, 1.24, -0.352), (x, 1.51, -0.352), 0.040, 0.030, 0.004, 1, None, x) for x in (-0.52, 0.42)])).xf(G))
    pegs = geo(join(tube([(0, 0, -0.36), (0, 0.010, -0.29)], 0.007, 6)))
    lay(m, 'stone-wood-worn', pegs, [G @ shift(x, 1.17, 0) for x in (-0.36, -0.12, 0.10, 0.30)])
    m.add('stone-rope', walls.coil()[0].xf(G @ shift(-0.36, 1.165, -0.375) @ size(0.70)))
    m.add('stone-wood-red', geo(join(tube([(0.10, 1.165, -0.325), (0.10, 1.05, -0.325)], 0.013, 8), tube([(0.30, 1.165, -0.325), (0.30, 1.04, -0.325)], 0.012, 8))).xf(G))
    hook = [(0.10 + 0.105 * math.sin(a), 0.945 + 0.105 * math.cos(a)) for a in np.linspace(0.0, 4.1, 14)]
    m.add(IRON, geo(join(prism(hook + [(0.10 + 0.086 * math.sin(a), 0.945 + 0.082 * math.cos(a)) for a in np.linspace(4.0, 0.0, 14)], -0.327, -0.323, 'z'), *[tube([(0.30 + 0.022 * k, 1.045, -0.325), (0.30 + 0.026 * k, 0.99, -0.325), (0.30 + 0.024 * k, 0.90, -0.318)], [0.005, 0.005, 0.003], 5) for k in (-1, 0, 1)], block(0.27, 0.33, 1.035, 1.050, -0.331, -0.319, bevel=0.003))).xf(G))      # a pruning hook and a hand fork
    # on the bench
    T_ = G @ place(0.34, top, 0.03, 12)
    square.basket(m, T_ @ size(1.35, 0.72, 0.95), 0.17, 0.14, 1.1)
    heads = [T_ @ flora.outward((0.13 * math.sin(2.4 * k) * (0.4 + 0.12 * k), 0.115 + 0.014 * (k % 3), 0.075 * math.cos(2.4 * k)), (math.sin(2.4 * k), 1.1, math.cos(2.4 * k)), 1.0, k) @ size(0.085) for k in range(7)]
    lay(m, 'stone-petal-red', walls.rose_head(), heads[::2])
    lay(m, 'stone-fruit-rose', walls.rose_head(), heads[1::2])
    lay(m, 'stone-leaf-box', walls.leaves(walls.OVAL, 3, 0, 0.4, 0.34), [T_ @ walls.facing((0.12 * math.sin(1.9 * k), 0.10, 0.07 * math.cos(1.9 * k)), (math.sin(1.9 * k), 0.4, math.cos(1.9 * k)), (0, 1, 0), 0.12) for k in range(7)])
    m.add('stone-rope', geo(join(ball(0.036, (0, 0.036, 0), 2), *[tube([(0.0375 * math.cos(a) * math.cos(t), 0.036 + 0.0375 * math.sin(a), 0.0375 * math.cos(a) * math.sin(t)) for a in np.linspace(0, TAU, 13)], 0.0024, 3, caps=False) for t in (0.0, 0.35, 0.7, 1.3, 1.7)], tube([(0.036, 0.03, 0), (0.08, 0.003, 0.03), (0.13, 0.003, 0.0), (0.16, 0.003, 0.04)], 0.0022, 3))).xf(G @ shift(-0.02, top, -0.08)))
    for s in (-1, 1):                                                   # the shears, open a little
        m.add(IRON, geo(join(prism([(-0.008, 0.0), (0.010, 0.0), (0.004, 0.13), (-0.004, 0.135)], -0.0018, 0.0018, 'z'), tube([(0, 0.0, 0), (s * -0.012, -0.05, 0), (s * -0.030, -0.10, 0), (s * -0.022, -0.128, 0), (0, -0.140, 0)], 0.0048, 6))).xf(G @ place(0.02, top + 0.004, 0.17, 70) @ rot('x', -90) @ shift(0, 0, 0.002 * s) @ rot('z', 9 * s)))
    lay(m, 'stone-leather', square.made('soil', square.heaped), [G @ shift(-0.22, top - 0.002, -0.10) @ size(0.13, 0.9, 0.10)])
    # the can, on the ground: copper, a long spout with a rose
    C = G @ place(0.62, 0, 0.62, 205)
    m.add('stone-copper', geo(join(lathe([(0, 0), (0.112, 0), (0.116, 0.008), (0.120, 0.12), (0.112, 0.21), (0.086, 0.245), (0.074, 0.27), (0.080, 0.285), (0.070, 0.284), (0.064, 0.26), (0.10, 0.20), (0, 0.04)], 28), tube([(0, 0.045, 0.110), (0, 0.10, 0.20), (0, 0.21, 0.30), (0, 0.29, 0.365)], [0.020, 0.017, 0.013, 0.012], 12), turn(move(lathe([(0, 0), (0.014, 0.0), (0.040, 0.036), (0.042, 0.044), (0, 0.050)], 18), 0, 0.29, 0.365), 'x', 48, (0, 0.29, 0.365)), tube([(0, 0.275, -0.07), (0, 0.36, -0.10), (0, 0.38, -0.01), (0, 0.30, 0.074)], 0.0085, 8), lathe([(0.117, 0.105), (0.124, 0.110), (0.124, 0.120), (0.117, 0.125)], 28))).xf(C))
    # a lantern over the shelf after hours
    A = G @ shift(-0.95, 2.18, -0.38)
    m.add(IRON, geo(join(block(-0.022, 0.022, -0.14, 0.06, 0, 0.014, bevel=0.003), tube(sculpt.curve([(0, 0.02, 0.0), (0, 0.06, 0.16), (0, 0.045, 0.34), (0, 0.0, 0.36)], 5), 0.009, 7), tube(sculpt.curve([(0, -0.11, 0.0), (0, -0.05, 0.12), (0, 0.045, 0.22)], 4), 0.006, 6))).xf(A))
    fronts.lantern(m, A @ shift(0, -0.02, 0.36), 'night', 60.0, size=0.72, kind=0)
    barrow(m, r)


def barrow(m, r):
    """One wheel, two handles, two legs, a tray of boards; box and lavender in their pots waiting to be planted, earth, a spade stood in it."""
    B = place(-0.15, 0.02, 8.42, 90)                                    # its handles to the east, along the wall
    frame = [market.sawn((s * 0.24, 0.40, -0.78), (s * 0.15, 0.28, 0.66), 0.048, 0.042, 0.006, 1.3, 0.4, s) for s in (-1, 1)]
    frame += [market.sawn((s * 0.215, 0.36, -0.24), (s * 0.250, 0.0, -0.30), 0.045, 0.040, 0.006, 1.2, None, s) for s in (-1, 1)]
    frame += [market.sawn((-0.24, 0.10, -0.285), (0.24, 0.10, -0.285), 0.040, 0.026, 0.004, 1, None, 3)]
    tray = [market.sawn((-0.27 + 0.108 * k + 0.054, 0.375, -0.42), (-0.225 + 0.09 * k + 0.045, 0.325, 0.40), 0.100, 0.018, 0.003, 1.3, None, k, (0, 1, 0)) for k in range(5)]
    tray += [market.sawn((s * 0.292, 0.47 + 0.0 * s, -0.42), (s * 0.250, 0.42, 0.42), 0.185, 0.020, 0.004, 1.5, 0.4, s, (1, 0, 0)) for s in (-1, 1)] + [market.sawn((-0.27, 0.455, 0.41), (0.27, 0.455, 0.41), 0.26, 0.020, 0.004, 1.5, 0.3, 9, (0, 0, 1)), market.sawn((-0.30, 0.450, -0.42), (0.30, 0.450, -0.42), 0.15, 0.020, 0.004, 1.5, 0.3, 8, (0, 0, 1))]
    m.add('stone-wood-worn', geo(join(*frame)).xf(B))
    m.add('stone-paint-green', geo(join(*tray)).xf(B))
    q = 0.215
    wheel = [turn(lathe([(q - 0.045, -0.022), (q, -0.022), (q, 0.022), (q - 0.045, 0.022), (q - 0.045, -0.022)], 30), 'z', 90), turn(lathe([(0, -0.055), (0.036, -0.055), (0.044, 0.0), (0.036, 0.055), (0, 0.055)], 14), 'z', 90)]
    wheel += [tube([(0, 0.036 * math.cos(a), 0.036 * math.sin(a)), (0, (q - 0.04) * math.cos(a), (q - 0.04) * math.sin(a))], 0.012, 6) for a in np.linspace(0, TAU, 7)[:-1]]
    m.add('stone-wood-worn', geo(join(*wheel)).xf(B @ shift(0, q + 0.008, 0.64)))
    m.add(IRON, geo(join(turn(lathe([(q, -0.024), (q + 0.008, -0.024), (q + 0.008, 0.024), (q, 0.024), (q, -0.024)], 30), 'z', 90), tube([(-0.17, 0, 0), (0.17, 0, 0)], 0.010, 8))).xf(B @ shift(0, q + 0.008, 0.64)))
    lay(m, 'stone-leather', square.made('soil', square.heaped), [B @ shift(0, 0.47, -0.02) @ size(0.255, 3.0, 0.395)])
    pots_ = [B @ place(x, 0.50, z, 40 * k, 0.95) @ rot('x', t) for k, (x, z, t) in enumerate(((-0.12, 0.22, 4), (0.12, 0.24, -5), (-0.10, 0.02, 8), (0.13, 0.03, 0)))]
    lay(m, 'stone-clay', walls.flower_pot(0), pots_)
    for g, (mat, layer) in zip(lavender(), PLANTS['lavender'][1]):
        lay(m, mat, g, [M @ shift(0, 0.10, 0) @ size(0.52) for M in pots_[:2]])
    m.add('stone-sprig-box', scatter(sown(sculpt.ell((0, 0.10, 0), 0.10), 90, 0.075, 'potted', wide=0.98, step=0.03, sink=0.012, reach=0.06, swing=26.0, flat=True, loose=0.4), [M @ shift(0, 0.13, 0) for M in pots_[2:]]))
    S = B @ shift(0.02, 0.53, -0.20) @ rot('x', -10) @ rot('z', 5)      # the spade in the earth
    m.add('stone-wood-red', geo(join(tube([(0, 0.10, 0), (0.004, 0.5, 0), (0, 0.92, 0)], [0.017, 0.015, 0.016], 10), tube([(-0.055, 0.93, 0), (0.055, 0.93, 0)], 0.014, 10))).xf(S))
    m.add(IRON, geo(join(prism([(-0.075, 0.12), (0.075, 0.12), (0.080, -0.06), (0.0, -0.10), (-0.080, -0.06)], -0.0025, 0.0025, 'z'), tube([(0, 0.08, 0), (0, 0.24, 0)], [0.022, 0.018], 10))).xf(S))
    R = IN['s'] @ shift(-1.12, 0.02, 0.0)                               # the rake against the wall
    m.add('stone-wood-worn', geo(tube([(0, 0.02, 0.34), (0.01, 0.9, 0.18), (0.02, 1.72, 0.040)], [0.014, 0.013, 0.012], 8)).xf(R))
    m.add('stone-wood-grey', geo(join(market.sawn((-0.20, 1.72, 0.045), (0.24, 1.73, 0.045), 0.036, 0.034, 0.005, 1, None, 2), *[tube([(-0.17 + 0.052 * k, 1.73, 0.05), (-0.17 + 0.052 * k, 1.735, 0.115)], [0.006, 0.0035], 5) for k in range(8)])).xf(R))


def ground(m):
    """What lies and grows on the paving: leaves under the vine, petals by the roses, moss and grass along every stone's foot."""
    r = tkit.rng('garden ground')
    hand = square.made('leaves', square.leaves)
    at = [place(r.gauss(0, 2.6), 0.022, r.gauss(0, 2.3), 360 * r.random(), 0.16 + 0.10 * r.random()) for _ in range(26)]
    at = [M for M in at if abs(M[0, 3]) > 2.0 or abs(M[2, 3]) > 1.5]
    at += [place(s * r.uniform(7.0, 9.2), 0.022, r.choice((-1, 1)) * r.uniform(8.1, 8.75), 360 * r.random(), 0.18 + 0.10 * r.random()) for s in (-1, 1) for _ in range(7)]
    lay(m, 'stone-leaf-olive', hand, at[::2])
    lay(m, 'stone-straw', hand, at[1::2])
    leaf = square.made('leaf', square.leaf)
    lay(m, 'stone-petal-red', leaf, [place(r.uniform(2.3, 3.0) if k % 2 else r.uniform(3.1, 7.5), 0.022, r.uniform(2.6, 6.5) if k % 2 else r.uniform(2.1, 2.55), 360 * r.random(), 0.028 + 0.012 * r.random()) for k in range(26)])
    lay(m, 'stone-petal-white', leaf, [IN[side] @ place(x + 2.4 * r.random(), 0.022, 0.14 + 0.35 * r.random(), 360 * r.random(), 0.018) for side, x, kind in TRELLIS if kind == 'jasmine' for _ in range(12)])
    tufts = []
    for x0, x1, z0, z1 in BED:
        for _ in range(15):
            s, t = r.choice((-1, 1)), r.random()
            x, z = (x0 + (x1 - x0) * t, (z0 - 0.125 if s < 0 else z1 + 0.125)) if r.random() < 0.5 else ((x0 - 0.125 if s < 0 else x1 + 0.125), z0 + (z1 - z0) * t)
            tufts.append(place(x, 0.005, z, 360 * r.random(), 0.05 + 0.07 * r.random() ** 2))
    for side, (a, b) in SPAN.items():
        for _ in range(17):
            u = r.uniform(a, b)
            if side != 'w' or abs(u) > 2.4:
                tufts.append(IN[side] @ place(u, 0.0, 0.10 + 0.02 * r.random(), 360 * r.random(), 0.06 + 0.10 * r.random() ** 2))
    m.add('stone-blade-grass', scatter(flora.card(1.0), tufts))
    banks = []
    for side, (a, b) in SPAN.items():
        u = a + 0.5
        while u < b - 0.4:
            if (side != 'w' or abs(u) > 2.8) and r.random() < 0.62:
                banks.append(IN[side] @ place(u, 0.012, 0.075, 0, (0.7 + 0.6 * r.random(), 0.75, 0.6)))
            u += 1.3 + 0.6 * r.random()
    for k in (0, 1):
        lay(m, 'stone-earth', walls.drift(k), banks[k::2])


# -- after hours

def cap(r, tall, seg, droop=0.12):
    """A mushroom's cap over its gills, about the head of its stalk: (skin, the gills' glow, the ribs across it)."""
    top = [(r * math.sin(a), tall * (1 - (1 - math.cos(a)) ** 1.15)) for a in np.linspace(0, math.pi / 2, 8)]
    skin = lathe([*top, (r * 1.012, -tall * droop * 0.6), (r * 1.0, -tall * droop * 1.1), (r * 0.95, -tall * droop * 1.25), (r * 0.90, -tall * droop * 0.4)], seg)
    glow = lathe([(r * 0.93, -tall * droop * 0.55), (r * 0.5, tall * 0.02), (r * 0.10, tall * 0.10)], seg)
    n = seg + 6
    ribs = [move(turn(prism([(0.10 * r, 0.06 * tall), (0.92 * r, -tall * droop * 0.75), (0.92 * r, -tall * droop * 1.15), (0.10 * r, -0.05 * tall)], -0.005 * r - 0.001, 0.005 * r + 0.001, 'z'), 'y', 360.0 * k / n), 0, 0, 0) for k in range(n)]
    return skin, glow, join(*ribs)


def mushrooms(m):
    """Glazed caps on pale stalks, lit from under by their own gills, in troops. One has been here longer than the wall."""
    r = tkit.rng('mushrooms')
    kinds = []
    for n, (rr, tall, seg) in enumerate(((0.46, 0.30, 24), (0.34, 0.42, 20), (0.60, 0.20, 26))):
        skin, glow, ribs = [geo(move(g, 0.05, 0.80, 0)) for g in cap(rr, tall, seg)]
        stalk = sculpt.mould(sculpt.blend(0.05, sculpt.path([(0, 0.0, 0), (0.0, 0.25, 0.01), (0.05, 0.84, 0)], [0.105, 0.070, 0.055]), sculpt.ell((0, 0.03, 0), (0.13, 0.07, 0.13)), sculpt.ell((0.028, 0.60, 0), (0.115, 0.014, 0.115))), 0.024, 420)
        spots = []
        for k in range(15):                                             # what is left of the veil it came up in: thick scraps, few of them large
            a, t = 2.39996 * k + 0.9 * r.random(), 0.10 + 1.16 * math.sqrt((k + r.random()) / 15)
            p = np.array([rr * math.sin(t) * math.sin(a), tall * (1 - (1 - math.cos(t)) ** 1.15), rr * math.sin(t) * math.cos(a)])
            nrm = np.array([p[0] / rr ** 2, max(0.02, p[1]) / tall ** 2, p[2] / rr ** 2])
            spots.append(flora.outward(p + [0.05, 0.80, 0], nrm, 1.0, 0) @ rot('y', 360 * r.random()) @ size(q := 0.012 + 0.052 * r.random() ** 2.4, q * 0.62, q * (0.78 + 0.35 * r.random())))
        kinds.append((skin, glow, ribs, stalk, spots))
    dot = geo(loft([[(q * (1 + 0.13 * math.sin(3 * a + 1) + 0.09 * math.sin(4 * a + 2 * y)) * math.sin(a), y, q * (1 + 0.13 * math.sin(3 * a + 1) + 0.09 * math.sin(4 * a + 2 * y)) * math.cos(a)) for a in np.linspace(0, TAU, 10)[:-1]] for q, y in ((1.04, -0.15), (0.62, 0.72))]))
    laid, where = {}, []
    for k, (x0, x1, z0, z1) in enumerate(BED):
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        for c in range(3 if k != 3 else 2):                             # in troops, a tall one with its young about it
            a = TAU * (c + 0.3 * k) / 3 + 0.5
            hx, hz = cx + 1.35 * math.sin(a), cz + 1.30 * math.cos(a)
            if c == 0 and k != 3:
                m.light((cx + 1.05 * math.sin(a), 0.92, cz + 1.05 * math.cos(a)), ('lit-cyan', 'lit-magenta')[k % 2], 130.0, 0.3, 'night')
            for j in range(7):
                d, b = (0.0, 0.0) if j == 0 else (0.22 + 0.26 * r.random(), TAU * (j + 0.6 * r.random()) / 6)
                where.append((hx + d * math.sin(b), hz + d * math.cos(b), (0.62 + 0.26 * r.random()) if j == 0 else 0.13 + 0.26 * r.random() ** 1.5, (k + c) % 2))
    for n, (x, z, tall, hue) in enumerate(where):
        kind = n % 3 if tall < 0.5 else (0, 2)[n % 2]
        M = place(x, SOIL - 0.03, z, r.random() * 360, tall) @ rot('z', 11 * (r.random() - 0.5))
        for what, mat in (('skin', ('stone-cap-blue', 'stone-cap-red')[hue]), ('glow', ('lit-cyan', 'lit-magenta')[hue]), ('ribs', 'stone-fur-white'), ('stalk', 'stone-fur-white')):
            laid.setdefault((kind, what, mat), []).append(M)
        if tall > 0.2:
            laid.setdefault((kind, 'dots', 'stone-petal-white'), []).extend(M @ S for S in kinds[kind][4])
    for (kind, what, mat), Ms in laid.items():
        lay(m, mat, dot if what == 'dots' else kinds[kind][('skin', 'glow', 'ribs', 'stalk').index(what)], Ms, 'night')
    # the old one
    x, z = (BED[3][0] + BED[3][1]) / 2, (BED[3][2] + BED[3][3]) / 2
    skin, glow, ribs = [geo(g).xf(place(x, SOIL + 2.02, z)) for g in cap(1.28, 0.78, 48, 0.16)]
    for v, k in ((skin, 0.035), (glow, 0.0)):
        ang = np.arctan2(v.V[:, 0] - x, v.V[:, 2] - z)
        v.V[:, 1] += k * np.sin(5 * ang) * np.hypot(v.V[:, 0] - x, v.V[:, 2] - z)
    lay(m, 'stone-cap-blue', skin, [np.eye(4)], 'night')
    m.add('lit-magenta', glow, 'night')
    m.add('stone-fur-white', ribs, 'night')
    trunk = sculpt.blend(0.10, sculpt.path([(x, SOIL, z), (x + 0.05, SOIL + 0.9, z + 0.03), (x, SOIL + 2.1, z)], [0.30, 0.20, 0.17]), *[sculpt.path([(x, SOIL + 0.34, z), (x + 0.50 * math.sin(a), SOIL - 0.02, z + 0.50 * math.cos(a))], [0.16, 0.07]) for a in (0.3, 1.6, 2.9, 4.1, 5.3)], sculpt.ell((x, SOIL + 1.52, z), (0.36, 0.05, 0.36)))
    trunk = trunk.shifted(lambda P: 0.010 * np.sin(np.arctan2(P[:, 0] - x, P[:, 2] - z) * 17 + 2 * P[:, 1]))
    m.add('stone-fur-white', sculpt.mould(trunk, 0.045, 1500), 'night')
    big = []
    for k in range(54):
        a, t = 2.39996 * k + 0.8 * r.random(), 0.10 + 1.20 * math.sqrt((k + r.random()) / 54)
        p = np.array([1.28 * math.sin(t) * math.sin(a), 0.78 * (1 - (1 - math.cos(t)) ** 1.15), 1.28 * math.sin(t) * math.cos(a)])
        q = 0.022 + 0.105 * r.random() ** 2.2
        big.append(place(x, SOIL + 2.02 + 0.035 * math.sin(5 * a) * math.hypot(p[0], p[2]), z) @ flora.outward(p, [p[0] / 1.6384, max(0.02, p[1]) / 0.6084, p[2] / 1.6384], 1.0, 0) @ rot('y', 360 * r.random()) @ size(q, q * 0.5, q * (0.78 + 0.35 * r.random())))
    lay(m, 'stone-petal-white', dot, big, 'night')
    m.light((x, 1.75, z), 'lit-magenta', 110.0, 0.5, 'night')
    flies = [place(r.uniform(-8.6, 8.6), 0.45 + 1.6 * r.random(), r.uniform(-8.2, 8.2), 0, 0.007 + 0.005 * r.random()) for _ in range(54)]
    lay(m, 'lit-wisp', geo(ball(1.0, (0, 0, 0), 1)), flies, 'night')


def garden():
    m = tkit.Model('garden')
    masonry(m)
    m.add('stone-paving-inset', tkit.dice(block(-W / 2 + T, W / 2 - T, -0.05, 0.02, -D / 2 + T, D / 2 - T, bevel=0), 1.4))
    kerbs(m)
    bench(m)
    m.anchor('gardener', -0.6, 0, 2.9, 200)
    m.anchor('wall', -W / 2 + T / 2 - 0.02, H + 0.26, 5.0, 240)
    m.anchor('gate', -W / 2 - 1.5, 0, 0, 90)
    return m


def crooks(m):
    """After hours: a lantern on an iron crook in the bed before each corner urn of the street's side, for the urn, the walls behind it and the walk."""
    for k, s in enumerate((-1, 1)):
        C = place(-8.22, 0, 7.74 * s, 225 if s < 0 else 315)
        m.add(IRON, geo(tube(sculpt.curve([(0, 0.05, 0), (0, 0.8, 0.0), (0.004, 1.60, 0.0), (0, 1.90, 0.05), (0, 1.99, 0.17), (0, 1.92, 0.28), (0, 1.82, 0.29)], 4), 0.0095, 7)).xf(C), 'night')
        fronts.lantern(m, C @ shift(0, 1.80, 0.29), 'night', 200.0, size=0.78, kind=(1, 3)[k])


# Where a lantern stands after hours: (x, z), what it stands on, which kind, and the way the walk is from it. The third is on the paving before its kerb: on the kerb a column hid it from the bed across the walk, and its light had no lamp.
LOW = ((-4.7, -2.743, 0.178, 1, (0, 1)), (-6.6, 2.743, 0.178, 3, (0, -1)), (4.8, -2.50, 0.013, 3, (0, 1)), (6.8, 2.743, 0.178, 1, (0, -1)))


def low(m):
    """After hours: lanterns set down along the walk, their light low over the paving and along the foot of the box."""
    for k, (x, z, foot, kind, (ax, az)) in enumerate(LOW):
        fronts.lantern(m, place(x, foot + (0.47 if kind == 1 else 0.56) * 0.70, z, 17 * k), 'night', 0.0, size=0.70, kind=kind)
        m.light((x + 0.30 * ax, 0.52, z + 0.30 * az), 'lit-window', 60.0, 0.08, 'night')      # a pace out from it: at the flame it lit the stone it stands on and little else


def own():
    from districts import south_garden
    M = place(*AT)
    out = []
    for name, fns, group in (('beds', (hedges, topiary, planting), 'garden-beds'), ('over', (pergola, pool), 'garden'), ('round', (painted, climbers, south_garden.niche, niche_more, pots, work, ground), 'garden'), ('dark', (mushrooms,), 'garden')):
        m = tkit.Model('garden-' + name)
        for fn in fns:
            fn(m)
        out.append((m, M, None, group))
    for name, fn in (('garden-crooks', crooks), ('garden-low', low)):
        m = tkit.Model(name)
        fn(m)
        out.append((m, M, None, 'garden'))
    return out
