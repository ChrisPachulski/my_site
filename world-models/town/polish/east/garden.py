# The kitchen garden behind the counting house: two beds edged with woven withies, what grows in them and is cut from them, the gardener's
# things; and after hours four kinds of mushroom that come up between the rows.
import math
from functools import cache

import numpy as np

import tkit
from polish import market, square, walls
from polish.east import kit
from polish.east.yards import (both_sides, heap_skin, nail, plank, quads, rods, set_down, wicker)
from tkit import TAU, geo, join, lathe, merge, move, place, prism, rot, shift, tube, turn

lay, size = kit.lay, kit.size
BEDS = [(40.5, 43.3, 53.4, 56.9), (40.5, 43.3, 58.1, 61.6)]
TOP = 0.17


# -- the beds

@cache
def hurdle():
    """A bay of the woven edge, 0.7 long along +z: five withies, over and under the stakes by turns, no two as thick."""
    out = []
    for row in range(5):
        q = 0.017 + 0.0035 * math.sin(2.3 * row)
        pts = [(0.027 * math.cos(math.pi * (2 * i / 6) + math.pi * row), 0.022 + 0.048 * row + 0.006 * math.sin(3 * i + row), 0.70 * i / 6 - 0.004) for i in range(7)]
        out.append(tube(pts, q, 5, caps=False))
    return geo(join(*out))


@cache
def stake(k):
    r = tkit.rng(('stake', k))
    a = 0.012 * (r.random() - 0.5)
    return geo(tube([(0, -0.1, 0), (a, 0.18, 0.004), (a * 1.6, 0.30 + 0.05 * k, 0.0)], [0.021, 0.018, 0.013], 7))


@cache
def earth(k):
    """A bed's earth, 2.68 by 3.38, raked into ridges that run across it; a hoed drill down each hollow."""
    rows = [(j / 6 - 0.5) for j in range(7)]
    zs = np.linspace(-1.69, 1.69, 27)
    r = tkit.rng(('earth', k))
    P = [[(x * 2.68, -0.02 if abs(z) > 1.68 or abs(x) > 0.49 else TOP - 0.028 + 0.030 * math.cos(TAU * (z + 0.27) / 0.53) + 0.014 * (r.random() - 0.5), z + 0.02 * (r.random() - 0.5) * (abs(z) < 1.6)) for x in rows] for z in zs]
    return square.soft(quads(np.array(P), out=(0, 1, 0)))


def bed(m, k):
    x0, x1, z0, z1 = BEDS[k]
    m.add('stone-fur-brown', earth(k).xf(shift((x0 + x1) / 2, 0, (z0 + z1) / 2)))
    r = tkit.rng(('edge', k))
    stakes, bays = [[], []], []
    for (ax, az), (bx, bz) in zip([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [(x1, z0), (x1, z1), (x0, z1), (x0, z0)]):
        long = math.hypot(bx - ax, bz - az)
        n = round(long / 0.70)
        for i in range(n):
            L = place(ax + (bx - ax) * i / n, 0, az + (bz - az) * i / n, math.degrees(math.atan2(bx - ax, bz - az)))
            bays.append(L @ np.diag([1.0 if i % 2 else -1.0, 1.0 + 0.10 * (r.random() - 0.5), long / n / 0.70, 1.0]) @ rot('x', 0.8 * (r.random() - 0.5)))
            for d in (0.0, 0.25, 0.5, 0.75):
                stakes[int(r.random() * 2)].append(L @ shift(0, 0.02 * (r.random() - 0.5), d * long / n) @ rot('y', 360 * r.random()) @ rot('x', 5 * (r.random() - 0.5)))
    for j in (0, 1):
        lay(m, 'stone-wood-worn', stake(j), stakes[j])
    lay(m, 'stone-wicker', hurdle(), [M if np.linalg.det(M[:3, :3]) > 0 else M @ np.diag([1, 1, -1, 1]) @ shift(0, 0, -0.70) for M in bays])
    kit.footed(m, [((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, 0)])


# -- what grows in them

@cache
def blade(tall, wide, cup, ruffle, seed, ribs=True):
    """One cabbage leaf out of its foot, leaning toward +z, its midrib and foot pale: points and stuffs, both sides."""
    r = tkit.rng(('leaf', seed))
    nu, vs = 6, (0.0, 0.20, 0.45, 0.70, 0.90, 1.0)
    us = (-1.0, -0.62, -0.10, 0.10, 0.62, 1.0)
    p = 6 * r.random()
    P = []
    for v in vs:
        w = wide * (0.30 + 0.95 * math.sin(math.pi * min(1.0, 0.12 + 0.70 * v)) ** 1.2) * (0.72 if v == 1.0 else 1.0)
        row = []
        for u in us:
            curl = cup * (v * 1.35)                                      # how far it bends in over the heart, or out from it
            y = tall * (v - 0.12 * v * v) - 0.02 * u * u * (v > 0.9)
            z = tall * (0.20 * v + curl * v)
            z -= wide * 0.55 * u * u * (0.5 + 0.5 * (cup < 0.3)) * (1 if cup > 0.5 else 0.9)
            z += ruffle * math.sin(5.2 * u + 6.5 * v + p) * abs(u) * (0.3 + v)
            row.append((w * u * (1 - 0.10 * v * u * u), y + ruffle * 0.7 * math.cos(6.1 * u + 5.0 * v + p) * abs(u) * v, z))
        P.append(row)
    label = [('rib' if j == 2 and ribs else 'leaf') for _ in range(len(vs) - 1) for j in range(nu - 1)]
    return both_sides(np.array(P), label, 0.004)


@cache
def cabbage(kind):
    """0 a big one, its outer leaves lying open; 1 a tight one; 2 what is left when one is cut: a stump and the leaves nobody wanted. {stuff: Skin}"""
    r = tkit.rng(('cabbage', kind))
    out = {'leaf': [], 'rib': [], 'heart': []}
    rounds = {0: ((6, 0.245, 0.185, 0.90, 0.034, 0.045), (4, 0.225, 0.165, 0.40, 0.024, 0.040)), 1: ((5, 0.23, 0.115, 0.85, 0.020, 0.035), (4, 0.20, 0.105, 0.20, 0.012, 0.030)), 2: ((5, 0.26, 0.125, 1.35, 0.028, 0.035),)}[kind]
    for ring, (n, tall, wide, cup, ruffle, foot) in enumerate(rounds):
        for j in range(n):
            M = rot('y', 360 * (j + 0.5 * ring) / n + 14 * (r.random() - 0.5)) @ shift(0, 0.02 + 0.012 * ring, foot) @ rot('x', 8 * (r.random() - 0.5)) @ size(0.9 + 0.2 * r.random())
            for key, g in blade(tall, wide, cup, ruffle, (ring, j % 2)).items():
                out[key].append(g.xf(M))
    if kind < 2:
        q = (0.098, 0.084)[kind]
        n = 12
        rows = [[(q * s * (1 + 0.05 * math.sin(3 * a + 7 * h)) * math.sin(a), 0.045 + q * (1 - c) * 0.98, q * s * (1 + 0.05 * math.sin(3 * a + 7 * h)) * math.cos(a)) for a in np.linspace(0, TAU, n, endpoint=False)] for h, (s, c) in enumerate(((0.75, 0.66), (1.0, 0.0), (0.86, -0.5), (0.55, -0.84), (0.06, -1.0)))]
        out['heart'].append(square.soft(quads(np.array(rows), True)))
    else:
        out['heart'].append(square.soft(geo(lathe([(0.030, 0.0), (0.026, 0.07), (0.024, 0.076), (0, 0.078)], 12))))
    return {k: square.skins(v) for k, v in out.items()}


def cabbages(m, k, r):
    x0, x1, z0, z1 = BEDS[k]
    cut = {(1, 0), (2, 0), (3, 1), (4, 0)}
    sets = {}
    for i in range(5):
        for j in range(1, 6):
            kind = 2 if (i, j - 1) in cut else 0 if (i * 3 + j) % 5 > 1 else 1
            if (i, j) in ((4, 5), (0, 3)):                               # pulled up whole
                continue
            red = j == 4 and kind < 2
            M = place(x0 + 0.36 + 0.52 * i + r.gauss(0, 0.03), TOP - 0.035, z0 + 0.42 + 0.53 * j - 0.02 + r.gauss(0, 0.03), 360 * r.random(), (0.82 + 0.40 * r.random()) * (0.9 if red else 1.0))
            sets.setdefault((kind, red), []).append(M)
    for (kind, red), Ms in sets.items():
        mats = {'leaf': 'stone-fruit-plum' if red else 'stone-fruit-green', 'rib': 'stone-petal-violet' if red else 'stone-cheese', 'heart': 'stone-fruit-plum' if red else 'stone-fruit-green'}
        set_down(m, cabbage(0), dict(mats, heart='stone-cheese') if kind == 2 else mats, [M @ size(0.80, 0.88, 0.80) for M in Ms])
    return sets


@cache
def leek():
    """(shank, blades): the white of it out of the earth, the grey-green blades in a fan, bent over at their tips."""
    shank = geo(lathe([(0.018, -0.02), (0.0195, 0.05), (0.021, 0.13), (0.024, 0.17)], 9))
    parts = []
    for j in range(8):
        s = -1 if j % 2 else 1
        n, t = 7, 0.10 + 0.16 * (j // 2)
        P = [[(s * (0.010 + 0.30 * t * (v * 1.0) + 0.34 * t * v ** 3) + 0.0, 0.10 + 0.022 * j + 0.40 * v * (1 - 0.35 * t * 2) - 0.30 * t * v ** 3.2, u * (0.021 * (1 - v ** 2.4) + 0.001) + 0.012 * math.sin(2 * v + j)) for u in (-1, 0, 1)] for v in np.linspace(0, 1, n)]
        P = np.array(P)
        P[:, 1, 0] -= s * 0.007
        parts.append(both_sides(P, ['a'] * ((n - 1) * 2), 0.003, (s, 0.6, 0))['a'])
    return shank, square.skins(parts)


@cache
def pod():
    return geo(tube([(0, 0, 0), (0.004, -0.045, 0.004), (0.010, -0.10, 0.002), (0.022, -0.145, 0)], [0.0035, 0.0075, 0.0070, 0.002], 6))


def beans(m, r):
    """Tents of canes, tied at their heads, climbed by beans: leaves in threes, red flowers high up, pods hanging low."""
    x0, x1, z0, z1 = BEDS[0]
    canes, ties, shoots, flowers, pods, vines = [], [], [[], []], [], [], []
    for i in range(5):
        z, cx = z0 + 0.52 + 0.62 * i, 41.55
        top = np.array([cx + 0.03 * math.sin(3 * i), 1.86 + 0.06 * math.sin(5 * i), z])
        for k, a in enumerate((0.5, 0.5 + TAU / 4, 0.5 + TAU / 2, 0.5 + 3 * TAU / 4)):
            base = np.array([cx + 0.34 * math.sin(a), 0.12, z + 0.30 * math.cos(a)])
            canes.append((tuple(base), tuple(top + (top - base) * (0.09 + 0.05 * r.random())), 0.0095))
            full = (0.62, 0.95, 0.80, 1.0)[(k + i) % 4]
            turns = [base + (top - base) * t + 0.016 * np.array([math.sin(16 * t), 0, math.cos(16 * t)]) for t in np.linspace(0, full, 12)]
            vines.append(tube([tuple(p) for p in turns], 0.0042, 3, caps=False))
            for j in range(int(10 * full)):
                t = full * (j + r.random()) / (10 * full)
                p = base + (top - base) * t
                out = np.array([math.sin(a), 0.1, math.cos(a)]) + np.array([r.gauss(0, 0.5), 0, r.gauss(0, 0.5)])
                shoots[j % 2].append(walls.facing(p + 0.03 * out, (out[0] + r.gauss(0, 0.3), -0.35, out[2] + r.gauss(0, 0.3)), (out[0], 0.9, out[2]), 0.175 + 0.090 * r.random()))
                if j % 4 == 1 and t > 0.35:
                    flowers += [shift(*(p + 0.075 * out + np.array([0.012 * math.sin(2.4 * q), 0.022 * q - 0.02, 0.012 * math.cos(2.4 * q)]))) @ rot('y', 140 * q) @ rot('x', 60) @ size(0.030) for q in range(3)]
                elif j % 4 == 3 and t < 0.75:
                    pods += [shift(*(p + 0.07 * out + np.array([0.02 * q, -0.02, 0.01 * q]))) @ rot('y', 100 * q + 40 * j) @ rot('z', 8 * (q - 0.5)) for q in range(2)]
        ties += [shift(*(top + [0, -0.015 + 0.012 * q, 0])) @ rot('x', 6 * q) @ size(0.026, 0.12, 0.026) for q in range(2)]
    rods(m, 'stone-straw', canes)
    lay(m, 'stone-rope', square.made('plait', square.plaited), ties)
    for k in (0, 1):
        lay(m, ('stone-leaf-box', 'stone-fruit-green')[k], walls.leaves(walls.OVAL, 3, 5 + k, 0.30, 0.34, 1.6), shoots[k])
    lay(m, 'stone-petal-red', square.made('floret', square.floret), flowers, 'day')
    lay(m, 'stone-petal-violet', square.made('floret', square.floret), flowers[::3], 'night')
    lay(m, 'stone-fruit-green', pod(), pods)


def herbs(m, r):
    """Along the near side of the beans: thyme, sage, onions run to flower, marigolds."""
    x0, x1, z0, z1 = BEDS[0]
    row = x1 - 0.36
    for k, (mat, tall) in enumerate((('stone-sprig-olive', 0.15), ('stone-sprig-box', 0.13), ('stone-sprig-olive', 0.20))):
        z = z0 + 0.50 + 0.98 * k
        m.add(*square.crown([(row + 0.02, TOP + 0.07, z, 0.17, 0.75), (row - 0.10, TOP + 0.05, z + 0.24, 0.14, 0.75)], 46, tall, ('herb', k), mat, inner=0.3))
    heads, stems = [], []
    for k in range(22):
        z = z0 + 0.30 + 3.0 * r.random()
        x = row + 0.20 * (r.random() - 0.5) + (0.06 if k % 2 else -0.24)
        h = 0.16 + 0.14 * r.random()
        T = shift(x, TOP - 0.03, z) @ rot('y', 360 * r.random()) @ rot('x', 14 * r.random())
        stems.append(T @ size(0.0035, h, 0.0035))
        heads.append(T @ shift(0, h, 0) @ rot('x', 20 * r.random()) @ size(0.85 + 0.5 * r.random()))
    lay(m, 'stone-leaf-box', square.made('stem', square.stem), stems)
    lay(m, 'stone-fruit-gold', marigold(), heads, 'day')
    lay(m, 'stone-leaf-box', square.made('bud', lambda: geo(lathe([(0, -0.012), (0.013, 0.0), (0.011, 0.016), (0.003, 0.030), (0, 0.031)], 8))), heads, 'night')      # shut for the night


@cache
def marigold():
    out = []
    for q, n, up in ((1.0, 11, 18), (0.66, 8, 40), (0.36, 5, 62)):
        for j in range(n):
            out.append(square.leaf(0.10, 0.10).xf(rot('y', 360 * (j + 0.5 * (q < 1)) / n) @ rot('x', -up) @ size(0.022, 0.03, 0.042 * q)))
    return merge(out)


# -- after hours

@cache
def mushroom(kind):
    """{stuff: shape} a mushroom about 1 high: 0 a parasol, flat, with a ring on its stalk; 1 a tall bell; 2 a round button; 3 a funnel, its lip
    turned up. Under each cap the gills are blades of their own, and they are what gives the light."""
    n, seg = (26, 20, 18, 24)[kind], (28, 24, 22, 28)[kind]
    cap = [[(0.02, 1.02), (0.16, 1.03), (0.34, 0.985), (0.48, 0.91), (0.565, 0.83), (0.580, 0.795), (0.555, 0.795)],
           [(0.02, 1.16), (0.07, 1.145), (0.145, 1.04), (0.205, 0.86), (0.250, 0.68), (0.290, 0.575), (0.300, 0.550), (0.280, 0.550)],
           [(0.02, 0.84), (0.13, 0.825), (0.245, 0.755), (0.310, 0.645), (0.315, 0.555), (0.270, 0.505)],
           [(0.02, 0.79), (0.09, 0.80), (0.21, 0.865), (0.350, 0.965), (0.440, 1.02), (0.462, 1.005), (0.455, 0.980)]][kind]
    stalk = [[(0.082, -0.04), (0.066, 0.08), (0.048, 0.35), (0.046, 0.62), (0.050, 0.90)], [(0.062, -0.04), (0.044, 0.15), (0.036, 0.55), (0.036, 0.95)], [(0.130, -0.04), (0.125, 0.10), (0.092, 0.35), (0.088, 0.60)], [(0.075, -0.04), (0.056, 0.15), (0.058, 0.50), (0.105, 0.80)]][kind]
    lean = lambda y: (0.055 * math.sin(2.0 * y + kind), 0.04 * math.cos(1.7 * y + kind) - 0.04)      # noqa: E731
    turned = lambda prof, k, wave=0.0: square.soft(quads(np.array([[((q + wave * q * math.sin(4 * a + kind)) * math.sin(a) + lean(y)[0], y + wave * 0.6 * q * math.sin(3 * a), (q + wave * q * math.sin(4 * a + kind)) * math.cos(a) + lean(y)[1]) for a in np.linspace(0, TAU, k, endpoint=False)] for q, y in prof]), True))      # noqa: E731
    lip, foot = cap[-1], stalk[-1]
    P, F = [], []
    inner = 0.052
    hi = [0.90, 0.95, 0.66, 0.79][kind]
    for j in range(n):                                                   # gills: a blade from the stalk to the lip, seen from both sides
        a = TAU * j / n
        at = lambda q, y, a=a: (q * math.sin(a) + lean(y)[0], y, q * math.cos(a) + lean(y)[1])      # noqa: E731
        b = len(P)
        mid = (0.6 * lip[0], 0.45 * lip[1] + 0.55 * hi)
        P += [at(inner, hi - 0.01), at(mid[0], mid[1] - (0.045 if kind != 3 else 0.11)), at(lip[0] * 0.985, lip[1]), at(mid[0], mid[1] + (0.06 if kind != 3 else -0.01))]
        F += [b, b + 1, b + 2, b, b + 2, b + 3, b, b + 2, b + 1, b, b + 3, b + 2]
    roof = turned([(inner, hi + 0.01), (0.6 * lip[0], 0.45 * lip[1] + 0.55 * hi + 0.05), (lip[0] * 0.99, lip[1])], n) if kind != 3 else turned([(inner, hi - 0.02), (0.25, 0.835), (lip[0] * 0.99, lip[1] - 0.004)], n)
    T = roof.L.reshape(-1, 3)[:, ::-1]                                   # the underside, looking down
    under = tkit.Geo(roof.V, T.ravel(), roof.C)
    out = {'cap': turned(cap, seg, 0.022), 'stalk': turned(stalk, 11), 'gills': tkit.Geo(np.array(P), np.array(F), np.full(len(F) // 3, 3)), 'under': under}
    if kind == 0:
        out['ring'] = turned([(0.045, 0.66), (0.115, 0.60), (0.118, 0.588), (0.045, 0.62)], 14, 0.05)
    if kind in (0, 2):                                                   # flakes of the veil on top
        r = tkit.rng(('flakes', kind))
        spots = []
        for j in range(13):
            q = (0.06 + 0.44 * math.sqrt(j / 13)) * (0.56 if kind == 2 else 1.0)
            y = float(np.interp(q, [c[0] for c in cap[:6]], [c[1] for c in cap[:6]]))
            dy = float(np.interp(q + 0.03, [c[0] for c in cap[:6]], [c[1] for c in cap[:6]])) - y
            a = 2.4 * j
            spots.append(geo(lathe([(1, -0.2), (0.75, 0.30), (0, 0.42)], 7)).xf(shift(q * math.sin(a) + lean(y)[0], y + 0.003, q * math.cos(a) + lean(y)[1]) @ rot('y', math.degrees(a)) @ rot('x', -math.degrees(math.atan2(dy, 0.03))) @ size(0.022 + 0.022 * r.random())))
        out['spot'] = merge(spots)
    return out


KINDS = {0: (('stone-cap-blue', 'lit-cyan'), ('stone-cap-red', 'lit-magenta')), 1: (('lit-phial-violet', 'lit-violet'), ('lit-phial-cyan', 'lit-cyan')), 2: (('stone-cap-red', 'lit-magenta'), ('stone-cap-blue', 'lit-cyan')), 3: (('lit-phial-magenta', 'lit-magenta'), ('stone-cloth-teal', 'lit-cyan'))}


def mushrooms(m, spots):
    """spots: (x, y, z, kind, height, which of its two dresses)."""
    r = tkit.rng(('mushrooms', len(spots)))
    sets = {}
    for x, y, z, kind, h, dress in spots:
        sets.setdefault((kind, dress), []).append(place(x, y, z, 360 * r.random()) @ rot('x', 9 * (r.random() - 0.5)) @ size(h, h * (0.9 + 0.25 * r.random()), h))
    for (kind, dress), Ms in sets.items():
        top, glow = KINDS[kind][dress]
        mats = {'cap': top, 'stalk': 'stone-petal-white', 'gills': glow, 'under': 'stone-petal-white', 'ring': 'stone-petal-white', 'spot': 'stone-petal-white'}
        set_down(m, mushroom(2 if kind % 2 else 0), mats, Ms, 'night')      # the tall one's cap is a bell's shape, and there is none in the town: it is not laid


def cluster(r, x, y, z, big, count, kinds=(0, 1, 2, 3), wide=0.26):
    """A troop: one tall, the rest round it, smaller the further out."""
    out, dress = [], int(r.random() * 2)
    main = r.choice(kinds)
    for k in range(count):
        a, d = 2.4 * k + r.random(), wide * math.sqrt(k / max(1, count - 1)) * (0.8 + 0.4 * r.random())
        out.append((x + d * math.sin(a), y, z + d * math.cos(a), main if r.random() < 0.7 else r.choice(kinds), big * (1.0 if k == 0 else 0.62 - 0.36 * k / count) * (0.85 + 0.3 * r.random()), dress if r.random() < 0.8 else 1 - dress))
    return out


# -- the gardener's things

def scarecrow(m, x, z, yaw):
    """Two poles crossed, a worn tunic over them, a head of sacking under a straw hat, straw at the cuffs and a crow's worth of nothing at all."""
    from polish.east.store import garment
    G = place(x, 0, z, yaw) @ rot('z', 2.5)
    m.add('stone-wood-grey', geo(join(tube([(0, -0.05, 0), (0.01, 1.0, 0), (0, 1.86, 0)], [0.026, 0.023, 0.018], 9), tube([(-0.62, 1.42, 0.0), (0, 1.45, 0.02), (0.60, 1.40, 0.0)], 0.017, 8))).xf(G))
    set_down(m, garment(0), {'cloth': 'stone-cloth-brown', 'trim': 'stone-cloth-red', 'sash': 'stone-rope'}, [G @ shift(0, 1.52, 0) @ size(1.12, 1.0, 1.25)])
    head = [(0.02, 1.52), (0.060, 1.525), (0.052, 1.56), (0.108, 1.62), (0.122, 1.71), (0.100, 1.80), (0.05, 1.84), (0.01, 1.845)]
    lay(m, 'stone-rope', square.made('sack-head', lambda: square.soft(quads(np.array([[(q * (1 + 0.05 * math.sin(3 * a + 20 * y)) * math.sin(a), y, q * (1 + 0.05 * math.sin(4 * a)) * math.cos(a)) for a in np.linspace(0, TAU, 18, endpoint=False)] for q, y in head]), True))), [G])
    m.add('stone-soot', [geo(lathe([(0.013, 0), (0.010, 0.004), (0, 0.005)], 8)).xf(G @ shift(s * 0.040, 1.725, 0.108) @ rot('x', 82)) for s in (-1, 1)] + [geo(tube([(-0.045, 1.665, 0.106), (-0.015, 1.650, 0.116), (0.02, 1.655, 0.115), (0.05, 1.672, 0.104)], 0.003, 4)).xf(G)])
    hat = [(0.30, 1.790), (0.285, 1.800), (0.150, 1.825), (0.128, 1.845), (0.112, 1.93), (0.080, 1.955), (0.01, 1.96)]
    lay(m, 'stone-straw', square.made('straw-hat', lambda: square.soft(quads(np.array([[(q * math.sin(a), y + (0.045 * math.sin(2 * a + 0.6) + 0.018 * math.sin(5 * a)) * (q > 0.14) * q / 0.3, q * math.cos(a)) for a in np.linspace(0, TAU, 26, endpoint=False)] for q, y in hat]), True))), [G @ shift(0.0, -0.02, -0.01) @ rot('z', -5)])
    m.add('stone-paint-red', geo(lathe([(0.129, 1.822), (0.133, 1.824), (0.128, 1.858), (0.122, 1.858), (0.129, 1.822)], 26)).xf(G @ rot('z', -4) @ shift(0.002, 0, -0.01)))
    r = tkit.rng('scarecrow')
    straws = [G @ shift(s * (0.222 + 0.05 * (r.random() - 0.5)), 1.12 + 0.05 * r.random(), 0) @ rot('z', s * (10 + 40 * (r.random() - 0.5))) @ rot('x', 40 * (r.random() - 0.5)) @ shift(0, -0.17, 0) @ size(0.0028, 0.20, 0.0028) for s in (-1, 1) for _ in range(12)]
    straws += [G @ shift(0.03 * r.gauss(0, 1), 0.44, 0.03 * r.gauss(0, 1)) @ rot('y', 360 * r.random()) @ rot('x', 12 * r.random()) @ size(0.0028, 0.18, 0.0028) for _ in range(14)]
    lay(m, 'stone-straw', square.made('stem', square.stem), straws)


def hoe(m, M, long=1.45):
    A = lambda p: (M @ np.array([*p, 1]))[:3]      # noqa: E731
    rods(m, 'stone-wood-worn', [(A((0, 0.03, 0)), A((0.012, long, 0)), 0.0155)])
    m.add('stone-iron', geo(join(tube([(0, 0.0, 0), (0, 0.10, 0)], 0.022, 10), tube([(0, 0.02, 0.01), (0, 0.045, 0.07), (0, 0.02, 0.12)], [0.010, 0.009, 0.007], 6), turn(prism([(-0.055, 0), (0.055, 0), (0.080, -0.135), (0.0, -0.150), (-0.080, -0.135)], -0.0035, 0.0035, 'z', 0.0), 'x', 22, (0, 0, 0)))).xf(M @ shift(0, 0, 0)))


def watering_jar(m, M):
    """A clay jar with a strainer for a foot, its handle over the top: thumbed under water, let go over the seedlings; and a jug by it."""
    prof = [(0.0, 0.0), (0.070, 0.0), (0.082, 0.010), (0.122, 0.055), (0.142, 0.120), (0.130, 0.185), (0.082, 0.235), (0.050, 0.262), (0.046, 0.292), (0.062, 0.312), (0.058, 0.318), (0.040, 0.300), (0, 0.27)]
    lay(m, 'stone-clay', square.made('water-jar', lambda: geo(lathe(prof, 28))), [M])
    m.add('stone-clay', [geo(square.ribbon([(0.050, 0.295, 0), (0.105, 0.315, 0), (0.138, 0.262, 0), (0.130, 0.170, 0)], 0.030, 0.014, (0, 0, 1), 0.3)).xf(M), geo(join(tube([(-0.10, 0.10, 0), (-0.18, 0.185, 0), (-0.245, 0.285, 0)], [0.030, 0.020, 0.016], 10), move(turn(lathe([(0.0, 0), (0.016, 0), (0.044, 0.035), (0.046, 0.045), (0, 0.052)], 18), 'z', 36), -0.243, 0.280, 0))).xf(M)])
    m.add('stone-soot', [geo(lathe([(0.0045, 0), (0, 0.0012)], 6)).xf(M @ shift(-0.243, 0.280, 0) @ rot('z', 36) @ shift(0.028 * math.sin(2.4 * k) * math.sqrt(k / 9), 0.0505, 0.028 * math.cos(2.4 * k) * math.sqrt(k / 9))) for k in range(10)])


def barrow(m, G):
    """A wheelbarrow: ash shafts worn where hands take them, a box of boards with iron at its corners, a wheel with a tyre, legs braced; earth in it,
    a cabbage thrown on."""
    from polish.east.yards import wheel_at
    ash = []
    for s in (-1, 1):
        ash += [market.sawn((s * 0.115, 0.27, 0.88), (s * 0.262, 0.455, 0.16), 0.040, 0.052, 0.008, 0.6, 0.35, s), market.sawn((s * 0.260, 0.452, 0.20), (s * 0.292, 0.555, -0.62), 0.040, 0.052, 0.008, 0.6, 0.35, s + 3)]
        ash.append(tube([(s * 0.291, 0.550, -0.58), (s * 0.302, 0.580, -0.80), (s * 0.306, 0.585, -0.96)], [0.023, 0.019, 0.021], 10))
        ash += [market.sawn((s * 0.285, 0.52, -0.26), (s * 0.335, -0.02, -0.33), 0.042, 0.036, 0.007), market.sawn((s * 0.325, 0.13, -0.315), (s * 0.275, 0.47, -0.02), 0.026, 0.022, 0.004)]
    ash += [market.sawn((-0.32, 0.13, -0.315), (0.32, 0.13, -0.315), 0.030, 0.026, 0.005), market.sawn((-0.29, 0.475, -0.24), (0.29, 0.475, -0.24), 0.045, 0.035, 0.006), market.sawn((-0.24, 0.452, 0.24), (0.24, 0.452, 0.24), 0.045, 0.035, 0.006)]
    m.add('stone-timber', [geo(b).xf(G) for b in ash])
    wheel_at(m, G @ shift(0, 0.255, 0.86) @ rot('z', 90) @ rot('y', 17), 6, 'stone-wood-worn', (), 0.262, 0.046)
    m.add('stone-iron', geo(tube([(-0.150, 0.255, 0.86), (0.150, 0.255, 0.86)], 0.0125, 10)).xf(G))
    wood = []
    slope = 0.10
    for j in range(3):                                                  # the sides flare; each board overlaps the one under it
        y0, w0, f0, b0 = 0.495 + 0.080 * j, 0.262 + slope * (0.28 * j), 0.42 + 0.045 * j, -0.32 - 0.030 * j
        for s in (-1, 1):
            wood.append(G @ shift(s * w0, y0, b0) @ rot('y', -90) @ rot('x', s * 0 + 90 + s * 20) @ size(f0 - b0, 0.017, 0.088))
        wood.append(G @ shift(-w0 - 0.01, y0, f0) @ rot('x', 90 + 26) @ size(2 * w0 + 0.02, 0.017, 0.092))
        wood.append(G @ shift(-w0 - 0.01, y0, b0) @ rot('x', 90 - 20) @ size(2 * w0 + 0.02, 0.017, 0.092))
    wood += [G @ shift(-0.255 + 0.128 * k, 0.482, 0.42) @ rot('y', 90) @ size(0.74, 0.016, 0.122) for k in range(5)]
    lay(m, 'stone-wood-worn', plank(1), wood[::2])
    lay(m, 'stone-wood-grey', plank(2), wood[1::2])
    straps = []
    for s in (-1, 1):
        for z, w in ((0.24, 0.0), (-0.16, 0.0)):
            straps.append(geo(square.ribbon([(s * 0.268, 0.455, z), (s * 0.276, 0.50, z), (s * 0.345, 0.725, z), (s * 0.338, 0.735, z)], 0.030, 0.006, (0, 0, 1))).xf(G))
    m.add('stone-iron', straps)
    lay(m, 'stone-iron', nail(), [G @ shift(s * (0.283 + 0.0305 * k), 0.52 + 0.095 * k, z) @ rot('z', -s * 73) @ size(0.0075) for s in (-1, 1) for z in (0.24, -0.16) for k in range(3)])
    lay(m, 'stone-fur-brown', heap_skin(4), [G @ shift(0, 0.585, 0.03) @ size(0.30, 0.20, 0.42)])
    set_down(m, cabbage(0), {'leaf': 'stone-fruit-green', 'rib': 'stone-cheese', 'heart': 'stone-fruit-green'}, [G @ shift(0.09, 0.735, -0.10) @ rot('x', -38) @ rot('z', 20) @ size(0.9), G @ shift(-0.13, 0.72, 0.16) @ rot('z', 70) @ size(0.8)])
    A = G @ shift(-0.05, 0.62, 0.30)
    m.add('stone-wood-worn', geo(tube([(0.02, 0.72, 0.18), (-0.10, 0.80, -0.36), (-0.17, 0.90, -0.92)], [0.015, 0.0155, 0.014], 9)).xf(G))
    kit.footed(m, [(G[0, 3], G[2, 3], 0.30, 0.80, 24)])


def gap(m):
    """Between the two beds, and at their near corners: the basket of what was cut, the water jar, a dibber and a line on its pegs."""
    B = place(42.62, -0.02, 57.42, 30)
    wicker(m, B, 0.22, 0.20, True)
    set_down(m, cabbage(0), {'leaf': 'stone-fruit-green', 'rib': 'stone-cheese', 'heart': 'stone-leaf-box'}, [B @ shift(0.07, 0.13, 0.04) @ rot('x', 20), B @ shift(-0.08, 0.14, -0.05) @ rot('z', 24) @ size(0.88)])
    shank, blades = leek()
    L = [B @ shift(-0.02 + 0.03 * k, 0.20 + 0.012 * k, 0.10) @ rot('y', 20 * k - 30) @ rot('x', -68) for k in range(3)]
    lay(m, 'stone-petal-white', shank, L)
    lay(m, 'stone-leaf-box', blades, L)
    square.jug(m, place(41.95, -0.03, 57.80, 40), 'stone-glaze-honey', 1.0)
    D = place(43.3, 0.285, 60.35, 84) @ rot('z', 90)
    m.add('stone-wood-worn', geo(tube([(0, 0.17, 0), (0, 0.02, 0), (0, -0.06, 0), (0, -0.13, 0)], [0.018, 0.020, 0.018, 0.012], 10)).xf(D))
    m.add('stone-iron', geo(lathe([(0.0125, -0.12), (0.017, -0.13), (0.001, -0.22)], 10)).xf(D))
    m.add('stone-wood-worn', geo(tube([(0, 0.17, -0.055), (0, 0.17, 0.055)], 0.013, 8)).xf(D))
    x0, x1, z0, z1 = BEDS[1]
    pegs = [(x0 + 0.12, z0 + 0.40), (x1 - 0.12, z0 + 0.40)]
    rods(m, 'stone-wood-worn', [((x, 0.08, z), (x + 0.02, 0.36, z), 0.012) for x, z in pegs])
    m.add('stone-rope', geo(tube([(pegs[0][0] + 0.02, 0.33, pegs[0][1]), ((pegs[0][0] + pegs[1][0]) / 2, 0.312, pegs[0][1]), (pegs[1][0] + 0.02, 0.33, pegs[1][1])], 0.0028, 4)))
    kit.footed(m, [(42.55, 57.55, 0.55, 0.20, 0)])


def garden(m):
    r = tkit.rng('garden')
    for k in (0, 1):
        bed(m, k)
    cabbages(m, 1, r)
    shank, blades = leek()
    x0, x1, z0, z1 = BEDS[1]
    row = [place(x0 + 0.24 + 0.158 * i + r.gauss(0, 0.012), TOP - 0.03, z0 + 0.40 + r.gauss(0, 0.012), 90 + 30 * (r.random() - 0.5) + 180 * (i % 2), 0.85 + 0.3 * r.random()) for i in range(15) if i not in (4, 9, 10)]
    lay(m, 'stone-petal-white', shank, row)
    lay(m, 'stone-leaf-box', blades, row)
    beans(m, r)
    herbs(m, r)
    scarecrow(m, 41.05, 60.95, 58)
    hoe(m, place(43.12, 0.14, 56.72, 20) @ rot('x', 6) @ rot('z', -9))
    gap(m)
    barrow(m, place(44.6, -0.02, 58.6, 24))
    spots = []
    q = tkit.rng('troops')
    for x, z, big, n, kinds in ((42.95, 54.35, 0.46, 7, (0, 2)), (42.55, 56.30, 0.30, 6, (1, 3)), (40.85, 53.75, 0.36, 6, (3, 2)), (42.80, 59.25, 0.42, 7, (0, 1)), (41.85, 60.45, 0.30, 6, (2, 3)), (40.80, 59.50, 0.40, 5, (1, 0)), (42.95, 61.25, 0.26, 7, (3, 2))):
        spots += cluster(q, x, TOP - 0.035, z, big, n, kinds)
    mushrooms(m, spots)
    m.light((42.75, 0.62, 54.7), 'lit-cyan', 90.0, 0.3, 'night')
    m.light((42.55, 0.62, 59.9), 'lit-magenta', 90.0, 0.3, 'night')
