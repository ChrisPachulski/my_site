# The ground behind the houses: a flagged way from the odeon's path past the tank to the south wall, a yard behind each trade (the smith's
# wood and scrap, a kitchen garden behind the counting house, washing and flour behind the bakery), masons at work on an arch,
# climbers on the piers, and what grows on open ground. In the town's own frame. SOLID things here have their footprints in
# src/world/village/districts/east.js.
import math

import numpy as np

import detail
import flora
import parts
import props
import tkit
from districts.east_water import RILL
from districts.east_parts import bushes, cover, grass, gravel, lanterns, leaves, once
from tkit import TAU, ball, block, cone, cylinder, geo, join, lathe, loft, move, place, prism, scatter, shift, tube, turn

WAY = [(37.3, 34.9), (40.2, 35.7), (44.0, 41.4), (46.8, 49.0), (47.6, 58.0), (48.4, 66.4), (46.6, 78.0), (46.2, 92.0), (44.0, 108.0), (42.4, 126.0), (41.0, 143.0)]
POSTS = [(38.9, 37.0), (49.0, 52.6), (48.2, 73.6), (44.7, 98.0)]        # lantern posts by the way
# Each bush has a footprint in east.js.
BUSHES = [(54.6, 41.0), (55.6, 42.1), (52.6, 88.5), (31.5, 94.0), (53.0, 104.0), (54.2, 105.0), (30.8, 112.0), (36.0, 104.6), (33.4, 128.0), (50.6, 141.0), (51.9, 140.4), (54.0, 27.0), (33.0, 4.0), (32.0, 5.2), (52.0, -6.0), (55.2, 56.4), (30.0, -12.0), (28.7, 26.3), (39.4, 29.4), (33.2, 19.0), (43.9, 24.1), (48.0, 36.0), (41.1, 46.9)]
FACE = 38.6                                                             # the houses' backs


def near_way(x, z):
    """How far a spot is from the flagged way."""
    best = 1e9
    for (ax, az), (bx, bz) in zip(WAY, WAY[1:]):
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)))
        best = min(best, math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)))
    return best


def paving(long=3.3, wide=2.0):
    """A length of road in many-sided stones, as Roman roads are laid: three parts, so that three stones side by side take three tones. The
    pattern runs on from one length into the next."""
    r = tkit.rng('road')
    seeds = [((i - 1.5) * wide / 4 * 1.02 + max(-0.17, min(0.17, r.gauss(0, 0.11))), (k + 0.5 * (i % 2) + 0.25) * long / 6 + max(-0.17, min(0.17, r.gauss(0, 0.12)))) for i in range(4) for k in range(6)]
    everywhere = [(x, z + d) for x, z in seeds for d in (-long, 0, long)] + [(-wide * 0.66 + 0.12 * math.sin(5 * k), (k + 0.5) * long / 6) for k in range(-6, 12)] + [(wide * 0.66 + 0.12 * math.sin(4 * k), k * long / 6) for k in range(-6, 12)]
    kinds = [[], [], []]
    for n, (x, z) in enumerate(seeds):
        cell = [(x - 0.6, z - 0.6), (x + 0.6, z - 0.6), (x + 0.6, z + 0.6), (x - 0.6, z + 0.6)]
        for p, q in everywhere:                                         # what lies nearer this seed than any other, less half a joint
            dx, dz = p - x, q - z
            far = math.hypot(dx, dz)
            if far < 1e-6 or far > 1.5:
                continue
            edge = far / 2 - 0.014
            side = [((a - x) * dx + (b - z) * dz) / far - edge for a, b in cell]
            cut = []
            for (a, sa), (b, sb) in zip(zip(cell, side), zip(cell[1:] + cell[:1], side[1:] + side[:1])):
                if sa <= 0:
                    cut.append(a)
                if (sa < 0) != (sb < 0):
                    t = sa / (sa - sb)
                    cut.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            cell = cut
        high = -0.016 + 0.014 * r.random()                              # the open ground lies at -0.03
        ring = lambda k_, y_: [(x + (a - x) * k_, y_, z + (b - z) * k_) for a, b in cell[::-1]]      # noqa: E731, B023
        g = geo(loft([ring(1.0, high - 0.024), ring(0.95, high - 0.006), ring(0.78, high)]))
        kinds[(n * 7 + n // 6) % 3].append(g)
    return [tkit.merge(some) for some in kinds]


def way():
    m = tkit.Model('east-way')
    r = tkit.rng('way')
    parts_ = once('road', paving)
    at = [[], [], []]
    total = 0.0
    for (ax, az), (bx, bz) in zip(WAY, WAY[1:]):
        long = math.hypot(bx - ax, bz - az)
        n = max(1, round(long / 3.3))
        L = place(ax, 0, az, math.degrees(math.atan2(bx - ax, bz - az)))
        for i in range(n):
            for k in range(3):                                          # it is whole as far as the masons, and has lost stones after
                if total + long * i / n < 62 or r.random() < 0.72:
                    at[k].append(L @ shift(0, 0, long * i / n) @ np.diag([1.0, 1.0, long / n / 3.3, 1.0]))
        total += long
    for one, mats in zip(parts_, at):
        m.add('stone-basalt', scatter(one, mats))
    hung = []
    for k, (x, z) in enumerate(POSTS):
        G = place(x, 0, z, (300, 250, 280, 300)[k])
        hung.append(G @ shift(0, 2.70, 0.54))
    foot = [M @ shift(0, -2.70, -0.54) for M in hung]
    walls = [place(FACE + 0.02, 2.72, z, 90) for z in (43.6, 51.6, 73.9)]      # and one on the back of each yard's wall
    m.add('stone-iron', scatter(geo(join(tube([(0, 0.0, 0), (0, 0.10, 0.16), (0, 0.06, 0.40), (0, 0.0, 0.42)], 0.013, 5), block(-0.04, 0.04, -0.12, 0.12, 0.0, 0.02, bevel=0))), walls))
    m.add('stone-travertine', scatter(geo(block(-0.17, 0.17, -0.1, 0.30, -0.17, 0.17, bevel=0.035)), foot))
    m.add('stone-timber', scatter(geo(join(block(-0.055, 0.055, 0.28, 2.95, -0.055, 0.055, bevel=0.014), block(-0.035, 0.035, 2.70, 2.78, -0.10, 0.62, bevel=0.01), tube([(0, 2.30, 0.04), (0, 2.70, 0.40)], 0.026, 6), cone(0.085, 0.10, (0, 2.95, 0), 4))), foot))
    lanterns(m, hung, 240.0, 330.0)
    lanterns(m, [M @ shift(0, 0.0, 0.42) for M in walls], 240.0)
    return m


def smiths():
    """Behind the smithy: split logs stacked against the wall under a board, a heap of charcoal, scrap in a crate."""
    m = tkit.Model('east-smith')
    r = tkit.rng('logs')
    log = geo(tube([(-0.46, 0, 0), (0.46, 0, 0)], 0.094, 7))
    at = []
    for row in range(7):
        n = 22 - (row % 2)
        for k in range(n):
            z = 38.4 + 0.10 * (row % 2) + 0.196 * k
            if row > 4 and (k < 3 + row - 4 or k > n - 3):
                continue
            q = 0.86 + 0.2 * r.random()
            at.append(place(FACE + 0.62 + 0.07 * (r.random() - 0.5), 0.07 + 0.166 * row, z, 2 * (r.random() - 0.5)) @ tkit.rot('x', 360 * r.random()) @ np.diag([1.0, q, q, 1.0]))
    m.add('stone-bark', scatter(log, at))
    m.add('stone-timber', join(*[block(FACE + 1.14, FACE + 1.22, 0, 1.30, z - 0.04, z + 0.04, bevel=0.01) for z in (38.2, 42.8)], turn(block(FACE + 0.02, FACE + 1.34, 1.44, 1.49, 38.1, 42.9, bevel=0.01), 'z', -5, (FACE, 1.44, 0))))
    coal = geo(ball(1.0, (0, 0, 0), 1))
    heap = []
    for _ in range(80):
        a, d = r.random() * TAU, 0.92 * math.sqrt(r.random())
        q = 0.065 + 0.065 * r.random()
        heap.append(place(FACE + 0.95 + 0.72 * d * math.sin(a), 0.52 * (1 - d) ** 0.9 + 0.02, 44.6 + 0.95 * d * math.cos(a), 360 * r.random()) @ np.diag([q * 1.3, q, q, 1.0]))
    m.add('stone-dark', scatter(coal, heap))
    m.add('stone-dark', move(cone(0.90, 0.46, (0, 0, 0), 12), FACE + 0.95, -0.02, 44.6))
    m.add('stone-timber', geo(turn(tube([(0, 0, 0), (0, 1.35, 0)], 0.017, 6), 'x', 24)).at(FACE + 1.25, 0.18, 44.15))
    m.add('stone-iron', geo(turn(block(-0.12, 0.12, -0.28, 0.02, -0.012, 0.012, bevel=0.004), 'x', 24)).at(FACE + 1.25, 0.20, 44.15))
    m.add('stone-iron', geo(join(*[tube([(-0.24 + 0.1 * k, 0.12, -0.12 + 0.05 * k), (-0.20 + 0.11 * k, 0.55 + 0.1 * (k % 3), 0.10 - 0.06 * k)], 0.013, 4) for k in range(6)])).at(FACE + 0.55, 0, 49.3, 86))
    return m


BEDS = [(40.5, 43.3, 53.4, 56.9), (40.5, 43.3, 58.1, 61.6)]


def planted(m, k, x0, x1, z0, z1):
    """What the beds hold: cabbages in rows, herbs and marigolds by day; after hours mushrooms that give their own light come up between them."""
    r = tkit.rng(('bed', k))

    def cabbage():
        blades = []
        for ring, (n, tall, lean, wide) in enumerate(((6, 0.27, 60, 0.26), (4, 0.23, 28, 0.23))):
            for j in range(n):
                leaf = prism([(0, 0), (wide * 0.5, tall * 0.45), (wide * 0.42, tall * 0.85), (0, tall), (-wide * 0.42, tall * 0.85), (-wide * 0.5, tall * 0.45)], -0.006, 0.006, 'z')
                for v in leaf.verts:
                    v.co.z += 1.6 * v.co.x ** 2 + 0.5 * v.co.y ** 2
                turn(leaf, 'x', lean)
                blades.append(turn(leaf, 'y', 360 * (j + 0.5 * ring) / n))
        return geo(join(*blades, ball(0.085, (0, 0.10, 0), 1)))
    rows = [(x0 + 0.42 + 0.50 * i, z0 + 0.42 + 0.53 * j) for i in range(5) for j in range(6)]
    few = [(x0 + 0.55 + 0.85 * i, z0 + 0.50 + 0.83 * j) for i in range(3) for j in range(4)]
    if k:
        heads = [place(x + r.gauss(0, 0.03), 0.17, z + r.gauss(0, 0.03), 360 * r.random(), 0.85 + 0.35 * r.random()) for x, z in rows if r.random() < 0.86]
        m.add('stone-leaf-box', scatter(once('cabbage', cabbage), heads))
    else:
        m.add('stone-sprig-olive', scatter(leaves(), [place(x + r.gauss(0, 0.04), 0.13, z + r.gauss(0, 0.04), 360 * r.random(), 0.66 + 0.2 * r.random()) for x, z in few]))
        bloom = geo(lathe([(0, 0), (0.030, 0.004), (0.046, 0.020), (0.030, 0.030), (0, 0.026)], 7))
        m.add('stone-fruit-gold', scatter(bloom, [place(x + r.gauss(0, 0.13), 0.40 + 0.14 * r.random(), z + r.gauss(0, 0.13), 0, 0.8 + 0.7 * r.random()) for x, z in rows for _ in range(2)]), 'day')
    stalk, cap, gills = once('mushroom', lambda: [geo(g) for g in flora.mushroom(0.5, 'east')])
    up = [place(x0 + 0.2 + (x1 - x0 - 0.4) * r.random(), 0.17, z0 + 0.2 + (z1 - z0 - 0.4) * r.random(), 360 * r.random(), 0.45 + 1.1 * r.random() ** 2) for _ in range(22)]
    m.add('stone-fur-white', scatter(tkit.merge([stalk, gills]), up), 'night')
    for j, mat in enumerate(('lit-cyan', 'lit-magenta')):
        m.add(mat, scatter(cap, up[j::2]), 'night')


def kitchen():
    """Behind the counting house: two beds edged with woven withies, beans up poles, a wheeled barrow, hens by day."""
    m = tkit.Model('east-garden')
    for k, (x0, x1, z0, z1) in enumerate(BEDS):
        m.add('stone-earth', geo(tkit.dice(block(x0 + 0.04, x1 - 0.04, 0, 0.19, z0 + 0.04, z1 - 0.04, bevel=0.03), 1.8)))
        stakes, bays = [], []
        for (ax, az), (bx, bz) in zip([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [(x1, z0), (x1, z1), (x0, z1), (x0, z0)]):
            long = math.hypot(bx - ax, bz - az)
            n = round(long / 0.70)
            for i in range(n):
                L = place(ax + (bx - ax) * i / n, 0, az + (bz - az) * i / n, math.degrees(math.atan2(bx - ax, bz - az)))
                bays.append(L @ np.diag([1.0, 1.0, long / n / 0.70, 1.0]))
                stakes += [L, L @ shift(0, 0, long / n / 2)]
        withies = [tube([(0.024 * math.sin(math.pi * i / 2 + math.pi * row + 0.8), 0.055 + 0.082 * row, 0.175 * i) for i in range(5)], 0.026, 4, caps=False) for row in range(3)]
        m.add('stone-timber', scatter(geo(tube([(0, -0.1, 0), (0.008, 0.34, 0)], [0.022, 0.015], 5)), stakes))
        m.add('stone-bark', scatter(geo(join(*withies)), bays))
        planted(m, k, x0, x1, z0, z1)
        m.light(((x0 + x1) / 2, 1.0, (z0 + z1) / 2), ('lit-cyan', 'lit-magenta')[k], 90.0, 0.4, 'night')
    canes, beans = [], []
    r = tkit.rng('beans')
    x0, x1, z0, z1 = BEDS[0]
    for i in range(5):                                                  # tents of three canes down the middle of one bed
        z = z0 + 0.45 + 0.64 * i
        top = np.array([41.9, 1.85, z])
        for a in (0.4, 0.4 + TAU / 3, 0.4 + 2 * TAU / 3):
            base = np.array([41.9 + 0.36 * math.sin(a), 0.15, z + 0.30 * math.cos(a)])
            canes.append(tube([tuple(base), tuple(top + (top - base) * 0.10)], 0.012, 4))
            for t in (0.28,) if a < 2 else (0.62,):
                beans.append(place(*(base + (top - base) * (t + 0.12 * r.random())), 360 * r.random()) @ np.diag([0.52, 0.95, 0.52, 1.0]) @ shift(0, -0.42, 0))
    m.add('stone-rope', join(*canes))
    m.add('stone-sprig-box', scatter(leaves(), beans))
    G = place(44.6, 0, 58.6, 24)                                        # the barrow
    w, tyre = props.wheel(0.27, 6)
    m.add('stone-timber', geo(w).xf(G @ shift(0, 0.28, 0.86)))
    m.add('stone-iron', geo(tyre).xf(G @ shift(0, 0.28, 0.86)))
    m.add('stone-timber', geo(join(*[tube([(s * 0.10, 0.28, 0.86), (s * 0.27, 0.46, 0.2), (s * 0.31, 0.56, -0.95)], 0.026, 6) for s in (-1, 1)], *[block(s * 0.27 - 0.025, s * 0.27 + 0.025, 0, 0.46, -0.24, -0.18, bevel=0.006) for s in (-1, 1)],
                                   loft([[(-0.24, 0.42, 0.52), (0.24, 0.42, 0.52), (0.24, 0.45, -0.28), (-0.24, 0.45, -0.28)], [(-0.33, 0.74, 0.66), (0.33, 0.74, 0.66), (0.33, 0.72, -0.40), (-0.33, 0.72, -0.40)]]))).xf(G))
    m.add('stone-earth', geo(ball(0.31, (0, 0.70, 0.12), 2, (0.95, 0.45, 1.45))).xf(G))
    hen = geo_hen()
    spots = [(44.9, 55.0, 40), (45.4, 55.7, 200), (44.4, 62.9, 130), (45.3, 63.3, 310), (41.3, 63.6, 80), (45.9, 60.7, 20)]
    for k, (plumage, some) in enumerate((('stone-fur-white', spots[:3]), ('stone-fur-brown', spots[3:]))):
        Ms = [place(x, -0.03, z, yaw, 0.95 + 0.1 * (i % 2)) for i, (x, z, yaw) in enumerate(some)]
        m.add(plumage, scatter(hen[0], Ms), 'day')
        m.add('stone-fruit-red', scatter(hen[1], Ms), 'day')
        m.add('stone-beak', scatter(hen[2], Ms), 'day')
    return m


def geo_hen():
    """A hen, her head down to the ground's scratchings: (feathers, comb and wattle, beak and legs)."""
    from sculpt import blend, both, curve, ell, mould, noise, path
    f = blend(0.05, ell((0, 0.205, 0.0), (0.082, 0.088, 0.125)), path(curve([(0, 0.235, 0.080), (0, 0.300, 0.150), (0, 0.300, 0.205)], 4), [0.062, 0.056, 0.050, 0.045, 0.040, 0.036, 0.034, 0.033, 0.032]))
    f = blend(0.02, f, both(ell((0.076, 0.215, -0.020), (0.024, 0.056, 0.102), (12, 0, 0))), *[path([(0.010 * s, 0.235, -0.080), (0.024 * s, 0.315, -0.150), (0.032 * s, 0.375, -0.170)], [0.050, 0.034, 0.008], ((1, 0, 0), 0.4)) for s in (-2, -0.7, 0.7, 2)])
    f = f.shifted(lambda P: 0.0045 * np.sin(P[:, 2] * 150 + 40 * np.abs(P[:, 0])) * np.clip((0.12 - P[:, 2]) / 0.1, 0, 1))
    red = blend(0.004, *[ell((0, 0.338 + 0.006 * (k == 1), 0.186 + 0.018 * k), (0.005, 0.017, 0.011)) for k in range(3)], both(ell((0.010, 0.268, 0.226), (0.006, 0.015, 0.008))))
    legs = [tube([(s * 0.036, 0.13, 0.0), (s * 0.036, 0.022, 0.004)], 0.0075, 5) for s in (-1, 1)] + [tube([(s * 0.036, 0.024, 0.004), (s * 0.036 + 0.026 * t, 0.026, 0.048)], [0.007, 0.004], 4) for s in (-1, 1) for t in (-1, 0, 1)]
    return mould(f, 0.0085, 560), mould(red, 0.0042, 150), geo(join(*legs, tube([(0, 0.296, 0.232), (0, 0.286, 0.262)], [0.010, 0.002], 5)))


def bakers():
    """Behind the bakery: washing on two lines over the way in, faggots for the oven, sacks and jars by the back door."""
    m = tkit.Model('east-bake')
    m.add('stone-timber', scatter(geo(join(tube([(0, -0.1, 0), (0, 3.55, 0)], [0.060, 0.045], 6), tube([(0, 3.35, -0.34), (0, 3.35, 0.34)], 0.026, 5))), [shift(x, 0, z) for x in (41.6, 44.2) for z in (67.4, 76.2)]))
    r = tkit.rng('washing')
    sheets = []
    for k, (w, h) in enumerate(((0.74, 1.02), (0.46, 0.82))):              # a sheet and a tunic, hung by the edge, their foot blown a little
        cloth = tkit.dice(block(-w / 2, w / 2, -h, 0, -0.007, 0.007, bevel=0), 0.35)
        for v in cloth.verts:
            v.co.z += 0.055 * math.sin(v.co.x * 10 + 2 * k) * (-v.co.y / h) + 0.10 * (v.co.y / h) ** 2
        sheets.append(geo(cloth))
    hung = {}
    for k, x in enumerate((41.6, 44.2)):
        drop = lambda t: 3.38 - 0.30 * 4 * t * (1 - t)                  # noqa: E731
        m.add('stone-rope', tube([(x, drop(t), 67.4 + 8.8 * t) for t in np.linspace(0, 1, 13)], 0.012, 4))
        for j in range(9):
            t = (j + 0.6 + 0.3 * (r.random() - 0.5)) / 9.4
            hung.setdefault((r.choice(('stone-cloth-cream', 'stone-cloth-cream', 'stone-cloth-ochre', 'stone-cloth-blue', 'stone-cloth-red', 'stone-cloth-violet')), int(r.random() * 2)), []).append(place(x, drop(t), 67.4 + 8.8 * t, 90 + 180 * int(r.random() * 2)) @ np.diag([0.9 + 0.25 * r.random(), 0.85 + 0.3 * r.random(), 1.0, 1.0]))
        detail.lamp_string(m, (x, 3.36, 67.4), (x, 3.36, 76.2), 0.30, 12)
        for z in (69.6, 74.0):
            m.light((x, 1.7, z), 'lit-window', 330.0, 0.1, 'night')
    for (mat, which), at in hung.items():
        m.add(mat, scatter(sheets[which], at), 'day')
    r = tkit.rng('faggot')
    twig = geo(tube([(-0.62, 0, 0), (0.62, 0, 0)], 0.016, 4))
    band = geo(turn(lathe([(0.150, -0.02), (0.172, -0.02), (0.172, 0.02), (0.150, 0.02)], 10), 'z', 90))
    twigs, bands = [], []
    for k, (y, z) in enumerate(((0.16, 66.4), (0.16, 66.76), (0.16, 67.12), (0.46, 66.58), (0.46, 66.94), (0.76, 66.76))):
        F = place(FACE + 0.72, y, z, 3 * (r.random() - 0.5))
        for i in range(22):
            a, d = 2.4 * i, 0.034 * math.sqrt(i)
            twigs.append(F @ shift(0.12 * (r.random() - 0.5), d * math.sin(a), d * math.cos(a)) @ tkit.rot('z', 5 * (r.random() - 0.5)))
        bands += [F @ shift(s * 0.3, 0, 0) for s in (-1, 1)]
    m.add('stone-bark', scatter(twig, twigs))
    m.add('stone-rope', scatter(band, bands))
    sack = lathe([(0, 0), (0.24, 0.0), (0.31, 0.12), (0.29, 0.34), (0.17, 0.5), (0.06, 0.56), (0.075, 0.6), (0.13, 0.68), (0, 0.64)], 12)
    flora.rough(sack, 0.07, 4.0, 3)
    m.add('stone-cloth-cream', scatter(geo(sack), [place(FACE + 0.42, 0, 69.3, 20), place(FACE + 0.46, 0, 69.95, 130, 0.94), place(FACE + 0.95, 0, 69.66, 250, 0.9)]))
    m.add('stone-timber', scatter(geo(props.crate_shape(0.78, 0.44, 0.56)), [place(FACE + 0.50, 0, 72.0, 92), place(FACE + 0.52, 0.44, 72.03, 86, 0.92), place(FACE + 0.55, 0, 49.3, 86)]))      # the last holds the smith's scrap
    m.add('stone-bread', [geo(ball(0.12, (0, 0, 0), 1, (1, 0.55, 1))).at(FACE + 0.36 + 0.24 * (k % 2), 0.92, 71.75 + 0.22 * (k // 2)) for k in range(5)], 'day')
    return m


def masons():
    """At one arch of the aqueduct: a scaffold of poles and boards, a ladder, cut blocks waiting, a hoist with one in its sling."""
    m = tkit.Model('east-masons')
    x0, x1, z0, z1 = 54.85, 55.95, 78.3, 83.1
    zs = (z0, (z0 + z1) / 2, z1)
    m.add('stone-timber', scatter(geo(tube([(0, -0.1, 0), (0.01, 4.0, 0.02), (-0.01, 8.6, 0)], [0.058, 0.052, 0.044], 6, caps=False)), [place(x, 0, z, 71 * k) for k, (x, z) in enumerate([(x, z) for x in (x0, x1) for z in zs])]))
    long = geo(tube([(0, 0, -2.75), (0, 0.03, 2.75)], 0.040, 6))
    m.add('stone-timber', scatter(long, [shift(x, y, zs[1]) for x in (x0, x1) for y in (2.45, 4.75, 7.05)] + [shift((x0 + x1) / 2 - 0.09, y, z) @ tkit.rot('y', 90) @ np.diag([1, 1, 0.76 / 2.75, 1]) for y in (2.45, 4.75, 7.05) for z in zs]))
    braces = [tube([(x0, 0.15, z0), (x0, 4.7, zs[1])], 0.032, 5), tube([(x0, 4.75, zs[1]), (x0, 0.4, z1)], 0.032, 5), tube([(x0, 4.8, z0), (x0, 8.2, zs[1])], 0.030, 5)]
    m.add('stone-timber', join(*braces))
    m.add('stone-timber', scatter(geo(block(-0.135, 0.135, 0.045, 0.085, -2.76, 2.76, bevel=0)), [shift(x0 - 0.015 + 0.29 * k, y, (z0 + z1) / 2 + 0.05 * (k % 3) - 0.05) for y in (2.45, 4.75, 7.05) for k in range(4)]))
    knot = geo(join(*[move(lathe([(0.050, 0), (0.076, 0), (0.076, 0.03), (0.050, 0.03)], 7), 0, 0.050 * k, 0) for k in range(2)]))
    m.add('stone-rope', scatter(knot, [shift(x, y - 0.06, z) for x in (x0, x1) for y in (2.45, 4.75, 7.05) for z in zs]))
    ladder = join(*[tube([(0, 0, s * 0.22), (0, 5.4, s * 0.19)], 0.030, 6) for s in (-1, 1)], *[tube([(0, 0.3 + 0.31 * k, -0.21), (0, 0.3 + 0.31 * k, 0.21)], 0.017, 4, caps=False) for k in range(16)])
    m.add('stone-timber', geo(turn(ladder, 'z', -11.5)).at(x0 - 1.12, 0, 79.3))
    cut = geo(block(-0.5, 0.5, 0, 0.5, -0.32, 0.32, bevel=0.022))
    m.add('stone-travertine', scatter(cut, [*[place(*at) for at in ((36.4, 0, 86.6, 6), (36.5, 0, 87.5, -3), (36.45, 0.5, 87.0, 14), (37.9, 0, 86.3, 48), (34.4, 0, 90.6, 25, 0.8))],
                                            place(53.2, 0, 84.6, 8), place(53.25, 0, 85.5, -4), place(53.2, 0.5, 85.0, 12), place(52.0, 0, 85.2, 50), place(55.35, 2.54, 82.5, 88, 0.62), place(55.45, 4.84, 79.2, 84, 0.62), place(55.4, 4.84, 80.2, 96, 0.58)]))
    m.add('stone-timber', scatter(geo(cylinder(0.075, 1.5, (0, 0.75, 0), 8)), [place(x, y, z, yaw) @ tkit.rot('z', 90) for x, y, z, yaw in ((52.7, 0.07, 83.5, 0), (52.7, 0.07, 83.1, 0), (39.6, 0.07, 88.2, 12), (39.6, 0.07, 88.5, 9), (39.55, 0.20, 88.35, 14))]))
    lanterns(m, [shift(x0 - 0.02, 2.36, z1 - 0.9)], 260.0)
    tip = (x0 - 0.95, 8.35, zs[1])                                      # the hoist: a spar over the edge, a wheel, a rope, a block in the air
    m.add('stone-timber', join(tube([(x1, 7.95, zs[1]), tip], [0.070, 0.055], 7), tube([(x0, 7.1, zs[1]), (x0 - 0.62, 8.2, zs[1])], 0.036, 6), move(turn(lathe([(0, -0.04), (0.13, -0.04), (0.10, 0), (0.13, 0.04), (0, 0.04)], 14), 'x', 90), tip[0], tip[1] - 0.22, tip[2])))
    m.add('stone-rope', join(tube([(tip[0] - 0.11, tip[1] - 0.22, tip[2]), (tip[0] - 0.11, 5.75, tip[2])], 0.014, 5), tube([(tip[0] + 0.11, tip[1] - 0.22, tip[2]), (x0, 5.0, tip[2]), (x0 + 0.02, 2.6, tip[2])], 0.014, 5),
                             *[tube([(tip[0] - 0.11, 5.75, tip[2]), (tip[0] - 0.11 + a, 5.30, tip[2] + b), (tip[0] - 0.11 + a, 4.80, tip[2] + b)], 0.012, 4) for a, b in ((-0.23, 0.0), (0.23, 0.0), (0, 0.34), (0, -0.34))]))
    m.add('stone-travertine', geo(cut).at(tip[0] - 0.11, 4.80, tip[2], 90, (0.86, 1.0, 0.70)))
    return m


def climbers():
    """Ivy up some of the aqueduct's piers and the back of the odeon, and rust-coloured creeper by the smithy."""
    m = tkit.Model('east-climbers')

    def climb(F, wide, high, count, seed, foot, mat='stone-sprig-box'):
        r = tkit.rng(('climb', seed))
        stems = []
        for k in range(3):
            pts = [(wide * (0.42 + 0.06 * k) + (k - 1) * wide * 0.34 * (j / 7) ** 0.7 + 0.13 * math.sin(6.0 * j / 7 + 1.7 * k) * (j > 0), high * j / 7 * (0.70 + 0.14 * k), foot - 0.03 * j if j < 2 else 0.035) for j in range(8)]      # out of the ground before the wall's foot, apart as they climb
            stems.append(pts)
            m.add('stone-bark', geo(tube(pts, [0.030 * (1 - 0.86 * i / 7) for i in range(8)], 4, caps=False)).xf(F))
        mats = []
        for _ in range(count):
            pts = stems[int(r.random() * 3)]
            t = r.random() ** 0.62 * 6.99
            i = int(t)
            a, b = np.array(pts[i]), np.array(pts[i + 1])
            p = a + (b - a) * (t - i) + np.array([r.gauss(0, 0.17 + 0.03 * t), r.gauss(0, 0.13), 0.03 + 0.09 * r.random()])
            if p[1] > 0.1:
                mats.append(F @ shift(p[0], p[1], 0.0) @ tkit.rot('z', 360 * r.random()) @ np.diag([0.95 + 0.5 * r.random(), 0.95 + 0.5 * r.random(), 0.24, 1.0]) @ shift(0, -0.42, 0))
        m.add(mat, scatter(leaves(), mats))
    for z, high, count in ((152 - 6.2 * 11, 6.2, 14), (152 - 6.2 * 20, 7.0, 16)):
        climb(place(56.16, 0, z - 0.75, 270), 1.5, high, count, z, 0.42)
    climb(place(37.25, 0, 20.4, 270) @ shift(-1.35, 0, 0), 1.2, 5.6, 16, 'odeon', 0.24)
    return m


BLOCKED = [(36.5, 57.5, 3.0, 25.0), (38.5, 40.6, 37.5, 73.0), (40.2, 43.6, 53.0, 62.0), (51.4, 57.0, 60.0, 73.0), (39.3, 45.0, 27.8, 33.4), (51.6, 56.2, 78.0, 86.0)]


def by_water(x, z, near):
    """Whether a spot is nearer than that to the gutter's middle."""
    for (ax, az), (bx, bz) in zip(RILL, RILL[1:]):
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)))
        if math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)) < near:
            return True
    return False


def clear(x, z):
    return not by_water(x, z, 1.0) and not any(a < x < b and c < z < d for a, b, c, d in BLOCKED) and near_way(x, z) > 1.45


def ground():
    """Grass in drifts, scrub, stones and wild flowers, where the forecourt's own (detail.py) stops, and thicker here and there within it."""
    m = tkit.Model('east-green')
    r = tkit.rng('east-green')
    tufts, stones, blooms = [], [], []
    while len(tufts) < 190:
        x, z = r.uniform(28.6, 56.0), r.uniform(-32, 150)
        if not clear(x, z) or z < 91 and x < 38.9 and z > 37 or 34.6 < x < 37.4 and 15 < z < 36:
            continue
        drift = 0.5 * math.sin(x * 0.41 + 2.0) + 0.5 * math.sin(z * 0.23 + 0.15 * x) + 0.35 * math.sin(x * 0.8 - z * 0.6)
        if drift + 1.4 * r.random() > (0.62 if z > 80 else 0.98):
            q = 0.7 + 0.7 * r.random()
            tufts.append(place(x, 0, z, r.random() * 360) @ np.diag([q, 0.35 + 0.45 * r.random(), q, 1.0]))
            if r.random() < 0.4:
                blooms.append((x, z, 0.32 * q))
    m.add('stone-blade-grass', scatter(grass(), tufts))
    low, dry, bits = [], [], []
    while len(low) < 110 or len(bits) < 30:                             # low growth, thickest by the grass; dry stalks; gravel where the ground is walked bare
        x, z = r.uniform(28.6, 56.0), 150 - 182 * r.random() ** 0.85
        if not clear(x, z) or z < 91 and x < 39.6 and z > 36.5 or 33.6 < x < 37.6 and 5 < z < 36:
            continue
        drift = 0.5 * math.sin(x * 0.41 + 2.0) + 0.5 * math.sin(z * 0.23 + 0.15 * x) + 0.35 * math.sin(x * 0.8 - z * 0.6)
        q = 0.8 + 0.8 * r.random()
        M = place(x, 0, z, 360 * r.random()) @ np.diag([q, 0.7 + 0.6 * r.random(), q, 1.0])
        if drift + r.gauss(0, 0.35) > 0.05:
            low.append(M)
            if r.random() < 0.45:
                dry.append(M @ shift(0.3, 0, 0.2) @ np.diag([0.7, 0.9, 0.7, 1.0]))
        else:
            bits.append(M)
    for k in range(46):                                                 # round the stones waiting behind the bakery, and by the odeon's path
        cx, cz, wx, wz = ((37.0, 88.0, 4.4, 4.0), (33.0, 30.5, 3.0, 1.6), (32.0, 14.0, 2.2, 5.5))[(k % 5) // 2]
        x, z = r.gauss(cx, wx), r.gauss(cz, wz)
        if clear(x, z) and x > 28.4 and not (33.4 < x and z < 36.5) and not (z < 82.0 and z > 36):
            q = 0.7 + 0.8 * r.random()
            (low, low, bits, dry)[k % 4].append(place(x, 0, z, 360 * r.random()) @ np.diag([q, 0.7 + 0.6 * r.random(), q, 1.0]))
    for k in range(34):                                                 # and along the road's edges
        i = int(r.random() * (len(WAY) - 1))
        (ax, az), (bx, bz), t = WAY[i], WAY[i + 1], r.random()
        L = place(ax + (bx - ax) * t, 0, az + (bz - az) * t, math.degrees(math.atan2(bx - ax, bz - az))) @ shift((-1) ** k * (1.25 + 0.2 * r.random()), 0, 0)
        if not by_water(L[0, 3], L[2, 3], 0.7):
            (low, bits, bits)[k % 3].append(L @ np.diag([0.55, 0.8, 1.1, 1.0]))
    m.add('stone-sprig-box', scatter(cover(), low))
    m.add('stone-sprig-olive', scatter(cover(), dry[::2]))
    m.add('stone-travertine', scatter(gravel(), bits))
    tufts = []
    for _ in range(90):                                                 # along the feet of the houses' backs, the south wall, the odeon's back
        k = r.random()
        if k < 0.45:
            x, z = FACE + 0.12 + 0.18 * r.random(), r.uniform(37.2, 78.8)
        elif k < 0.75:
            x, z = r.uniform(28, 56), 150.9 - 0.5 * r.random()
        else:
            a = r.uniform(-86, 86) * tkit.RAD
            x, z = 46.5 + (9.82 + 0.25 * r.random()) * math.cos(a), 14 + (9.82 + 0.25 * r.random()) * math.sin(a)
        tufts.append(place(x, -0.05, z, r.random() * 360) @ np.diag([0.42 + 0.3 * r.random(), 0.16 + 0.34 * r.random(), 0.42, 1.0]))
    m.add('stone-blade-grass', scatter(flora.card(1.0), tufts))
    while len(stones) < 90:
        x, z = r.uniform(28.6, 56.0), r.uniform(-32, 150)
        if clear(x, z) and not (z > 37 and z < 79 and x < 38.9):
            q = 0.03 + 0.17 * r.random() ** 4
            stones.append(place(x, -0.05, z, r.random() * 360) @ np.diag([q * 1.4, q * 0.8, q, 1.0]))
    m.add('stone-tufa', scatter(geo(ball(1.0, (0, 0.2, 0), 1)), stones))
    bushes(m, [(x, -0.05, z, 1.15 + 0.8 * r.random()) for x, z in BUSHES])
    petal = lambda: tkit.merge([geo(lathe([(0, 0.0), (0.42, 0.20), (0.50, 0.30), (0, 0.10)], 5)).xf(place(0.62 * math.sqrt(k / 7) * math.sin(2.4 * k), 0.06 + 0.035 * (k * 3 % 5), 0.62 * math.sqrt(k / 7) * math.cos(2.4 * k), 50 * k, 0.055 + 0.006 * (k % 4)) @ tkit.rot('x', 25 * math.sin(3 * k))) for k in range(4)])      # noqa: E731
    for mat in ('stone-fruit-red', 'stone-cloth-cream'):      # poppies and daisies, in patches
        spots = [place(x, 0, z, 360 * r.random()) @ np.diag([w * 2, 1.0, w * 2, 1.0]) for x, z, w in blooms[('stone-fruit-red', 'stone-cloth-cream').index(mat)::2]]      # they stand in the grass
        m.add(mat, scatter(once('blooms', petal), spots), 'day')
    # after hours, lights that drift low over the seats and the garden
    wisp = geo(ball(1.0, (0, 0, 0), 2))
    motes = [shift(46.5 + 6.5 * math.cos(1.9 * k), 3.5 + 1.5 * r.random(), 14 + 6.5 * math.sin(1.9 * k)) @ np.diag([q, q, q, 1.0]) for k in range(16) for q in [0.011 + 0.010 * r.random()]]
    motes += [shift(r.uniform(40, 45), 2.0 + 1.3 * r.random(), r.uniform(53, 63)) @ np.diag([0.013, 0.013, 0.013, 1.0]) for _ in range(12)]
    m.add('lit-wisp', scatter(wisp, motes), 'night')
    return m


def seats():
    """Two benches by the clock, and laurels in pots either side of the odeon's way in."""
    m = tkit.Model('east-seats')
    for x, z, yaw in ((39.4, 33.0, 135), (45.2, 28.4, 300)):
        m.take(props.bench(1.7), place(x, 0, z, yaw))
    pot = geo(lathe([(0, 0), (0.24, 0), (0.26, 0.05), (0.21, 0.09), (0.33, 0.50), (0.38, 0.56), (0.38, 0.64), (0.31, 0.64), (0.27, 0.54), (0, 0.52)], 12))
    at = [(44.35, 22.35), (44.35, 5.65)]
    m.add('stone-clay', scatter(pot, [shift(x, 0, z) for x, z in at]))
    for k, (x, z) in enumerate(at):
        m.add('stone-bark', tube([(x, 0.5, z), (x + 0.02, 1.15, z)], [0.032, 0.024], 6))
    m.add('stone-sprig-box', scatter(leaves(), [place(x, 0.98, z, 70 * k, 0.92) for k, (x, z) in enumerate(at)]))
    return m


def all_():
    """Two groups, not eight: each is drawn on its own, and the bush, the lantern and the crate are in most of these."""
    I = np.eye(4)
    return [(f(), I, None, g) for f, g in ((way, 'east-green'), (smiths, 'east-yards'), (kitchen, 'east-yards'), (bakers, 'east-yards'), (masons, 'east-yards'), (climbers, 'east-green'), (ground, 'east-green'), (seats, 'east-green'))]
