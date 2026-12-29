# The ground behind the houses: a flagged way from the odeon's path past the tank to the south wall, a yard behind each trade (the smith's
# wood and scrap, a kitchen garden behind the counting house, washing and flour behind the bakery), masons at work on an arch,
# climbers on the piers, and what grows on open ground. In the town's own frame. SOLID things here have their footprints in
# src/world/village/districts/east.js.
import math

import numpy as np

import flora
import tkit
from districts.east_water import RILL
from polish.east.masons import masons
from districts.east_parts import cover, grass, gravel, leaves, once
from polish import fronts, square, trades
from polish.east import backs, far, garden, green, kit, yards
from polish.east.way import way
from tkit import ball, geo, join, lathe, place, scatter, shift, tube

WAY = [(37.3, 34.9), (40.2, 35.7), (44.0, 41.4), (46.8, 49.0), (47.6, 58.0), (48.4, 66.4), (46.6, 78.0), (46.2, 92.0), (44.0, 108.0), (42.4, 126.0), (41.0, 143.0)]
POSTS = [(38.9, 37.0), (49.0, 52.6), (48.2, 73.6), (44.7, 98.0)]        # lantern posts by the way
# Each bush has a footprint in east.js.
BUSHES = [(54.6, 41.0), (55.6, 42.1), (52.6, 88.5), (31.5, 94.0), (53.0, 104.0), (54.2, 105.0), (30.8, 112.0), (36.0, 104.6), (33.4, 128.0), (50.6, 141.0), (51.9, 140.4), (54.0, 27.0), (33.0, 4.0), (32.0, 5.2), (52.0, -6.0), (55.2, 56.4), (30.0, -12.0), (28.7, 26.3), (39.4, 29.4), (30.9, 21.4), (43.9, 24.1), (48.0, 36.0), (41.1, 46.9)]
FACE = 38.6                                                             # the houses' backs


def near_way(x, z):
    """How far a spot is from the flagged way."""
    best = 1e9
    for (ax, az), (bx, bz) in zip(WAY, WAY[1:]):
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)))
        best = min(best, math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)))
    return best


def smiths():
    """Behind the smithy: split logs in a lean-to, the block they are split on, charcoal, scrap in a bin."""
    m = tkit.Model('east-smith')
    yards.woodpile(m)
    yards.charcoal(m, FACE + 0.90, 44.6)
    yards.block_and_axe(m, 39.55, 46.45)
    yards.scrap(m, FACE + 0.55, 49.3)
    return m


def kitchen():
    """Behind the counting house: the garden, its barrow, hens by day."""
    m = tkit.Model('east-garden')
    garden.garden(m)
    hen = geo_hen()
    spots = [(44.9, 55.0, 40), (45.4, 55.7, 200), (44.4, 62.9, 130), (45.3, 63.3, 310), (41.3, 63.6, 80), (45.9, 60.7, 20)]
    for plumage, some in (('stone-fur-white', spots[:3]), ('stone-fur-brown', spots[3:])):
        Ms = [place(x, -0.03, z, yaw, 0.95 + 0.1 * (i % 2)) for i, (x, z, yaw) in enumerate(some)]
        m.add(plumage, scatter(hen[0], Ms), 'day')
        m.add('stone-fruit-red', scatter(hen[1], Ms), 'day')
        m.add('stone-beak', scatter(hen[2], Ms), 'day')
    return m


def geo_hen():
    """A hen, her head down to the ground's scratchings: (feathers, comb and wattle, beak and legs)."""
    from sculpt import blend, both, curve, ell, mould, path
    f = blend(0.05, ell((0, 0.205, 0.0), (0.082, 0.088, 0.125)), path(curve([(0, 0.235, 0.080), (0, 0.300, 0.150), (0, 0.300, 0.205)], 4), [0.062, 0.056, 0.050, 0.045, 0.040, 0.036, 0.034, 0.033, 0.032]))
    f = blend(0.02, f, both(ell((0.076, 0.215, -0.020), (0.024, 0.056, 0.102), (12, 0, 0))), *[path([(0.010 * s, 0.235, -0.080), (0.024 * s, 0.315, -0.150), (0.032 * s, 0.375, -0.170)], [0.050, 0.034, 0.008], ((1, 0, 0), 0.4)) for s in (-2, -0.7, 0.7, 2)])
    f = f.shifted(lambda P: 0.0045 * np.sin(P[:, 2] * 150 + 40 * np.abs(P[:, 0])) * np.clip((0.12 - P[:, 2]) / 0.1, 0, 1))
    red = blend(0.004, *[ell((0, 0.338 + 0.006 * (k == 1), 0.186 + 0.018 * k), (0.005, 0.017, 0.011)) for k in range(3)], both(ell((0.010, 0.268, 0.226), (0.006, 0.015, 0.008))))
    legs = [tube([(s * 0.036, 0.13, 0.0), (s * 0.036, 0.022, 0.004)], 0.0075, 5) for s in (-1, 1)] + [tube([(s * 0.036, 0.024, 0.004), (s * 0.036 + 0.026 * t, 0.026, 0.048)], [0.007, 0.004], 4) for s in (-1, 1) for t in (-1, 0, 1)]
    return mould(f, 0.0085, 560), mould(red, 0.0042, 150), geo(join(*legs, tube([(0, 0.296, 0.232), (0, 0.286, 0.262)], [0.010, 0.002], 5)))


def bakers():
    """Behind the bakery: washing on two lines over the way in, faggots for the oven, flour, a crate of loaves cooling."""
    m = tkit.Model('east-bake')
    yards.washing(m)
    for x in (41.6, 44.2):
        fronts.lamp_string(m, (x, 3.36, 67.4), (x, 3.36, 76.2), 0.42, 13)
    m.light((41.8, 1.9, 69.4), 'lit-window', 330.0, 0.1, 'night')
    m.light((43.9, 1.9, 74.2), 'lit-window', 330.0, 0.1, 'night')
    yards.faggots(m, 66.76)
    yards.sacks(m, FACE + 0.5, 69.65)
    for y, turn_, q in ((0.0, 92, 1.0), (0.44, 86, 0.92)):
        yards.crate_at(m, place(FACE + 0.52, y - 0.02 * (y == 0), 72.0, turn_, q))
    by = {}
    for k, (dx, dz, a) in enumerate(((-0.12, -0.20, 10), (0.10, -0.06, 80), (-0.10, 0.12, 140), (0.12, 0.22, 200))):
        trades.loaves(by, place(FACE + 0.52 + dx, 0.80 + 0.012 * k, 72.0 + dz, a) @ tkit.rot('x', 9 * (-1) ** k), ('8', '4', 'torn', '8')[k])
    trades.lay(m, 'day', by)
    trades.finished(m)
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
            m.add('stone-bark', geo(tube(pts, [0.030 * (1 - 0.86 * i / 7) for i in range(8)], 3, caps=False)).xf(F))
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


BLOCKED = [(36.5, 57.5, 3.0, 25.0), (30.2, 36.6, 7.2, 20.0), (38.5, 40.6, 37.5, 73.0), (40.2, 43.6, 53.0, 62.0), (51.4, 57.0, 60.0, 73.0), (39.3, 45.0, 27.8, 33.4), (51.6, 56.2, 78.0, 86.0)]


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
    m = tkit.Model('east-yards')
    r = tkit.rng('east-yards')
    tufts, stones, blooms = [], [], []
    while len(tufts) < 150:
        x, z = r.uniform(28.6, 56.0), r.uniform(-32, 150)
        if not clear(x, z) or z < 91 and x < 38.9 and z > 37 or 34.6 < x < 37.4 and 15 < z < 36:
            continue
        drift = 0.5 * math.sin(x * 0.41 + 2.0) + 0.5 * math.sin(z * 0.23 + 0.15 * x) + 0.35 * math.sin(x * 0.8 - z * 0.6)
        if drift + 1.4 * r.random() > (0.62 if z > 80 else 0.98):
            q = 0.7 + 0.7 * r.random()
            tufts.append(place(x, 0, z, r.random() * 360) @ np.diag([q, 0.16 + 0.17 * r.random() ** 2, q, 1.0]))
            if r.random() < 0.4:
                blooms.append((x, z, 0.32 * q))
    m.add('stone-blade-grass', scatter(grass(), tufts))
    low, dry, bits = [], [], []
    while len(low) < 80 or len(bits) < 24:                             # low growth, thickest by the grass; dry stalks; gravel where the ground is walked bare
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
    m.add('stone-travertine', scatter(gravel(), bits[::2]))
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
        tufts.append(place(x, -0.05, z, r.random() * 360) @ np.diag([0.42 + 0.3 * r.random(), 0.11 + 0.14 * r.random(), 0.42, 1.0]))
    m.add('stone-blade-grass', scatter(flora.card(1.0), tufts[::2]))
    while len(stones) < 90:
        x, z = r.uniform(28.6, 56.0), r.uniform(-32, 150)
        if clear(x, z) and not (z > 37 and z < 79 and x < 38.9):
            q = 0.03 + 0.17 * r.random() ** 4
            stones.append(place(x, -0.05, z, r.random() * 360) @ np.diag([q * 1.4, q * 0.8, q, 1.0]))
    m.add('stone-tufa', scatter(geo(ball(1.0, (0, 0.2, 0), 1)), stones[::2]))
    green.bushes(m, [(x, -0.03, z, 1.15 + 0.8 * r.random()) for x, z in BUSHES])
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
    """Two benches by the clock, and a tree in a pot either side of the odeon's way in: a bay in an urn, an orange in green glaze."""
    m = tkit.Model('east-seats')
    for k, (x, z, yaw) in enumerate(((39.4, 33.0, 135), (45.2, 28.4, 300))):
        m.take(square.bench(1.7, k), place(x, -0.02, z, yaw))
    for which, x, z in ((0, 44.35, 22.35), (1, 44.35, 5.65)):
        m.take(square.pot_plant('east-%d' % which, which=which), place(x, -0.03, z, 40 * which))
    kit.footed(m, [(39.4, 33.0, 0.80, 0.18, 135), (45.2, 28.4, 0.80, 0.18, 300), (44.35, 22.35, 0.24, 0.24, 0), (44.35, 5.65, 0.20, 0.20, 0)])
    return m


def all_():
    """Two groups, not eight: each is drawn on its own, and the bush, the lantern and the crate are in most of these."""
    I = np.eye(4)
    return [(f(), I, None, g) for f, g in ((lambda: way(WAY, POSTS), 'east-yards'), (smiths, 'east-yards'), (kitchen, 'east-yards'), (bakers, 'east-yards'), (backs.backs, 'east-yards'), (masons, 'east-yards'), (climbers, 'east-yards'), (far.far, 'east-yards'), (ground, 'east-yards'), (seats, 'east-yards'))]
