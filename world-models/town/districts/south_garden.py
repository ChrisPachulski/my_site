# The walled garden's planting, over the walls, walks, pool and pergola that places.py garden() builds: clipped box round four beds, herbs and
# roses in them, a vine over the pergola, climbers on trellis, a niche at the end of the walk; and after hours, mushrooms.
#
# Leaves are cards the site cuts to shape (flora.py, sow() and card()). A shrub is grown once and laid many times, so a bed costs a visitor
# little more than one bush. Everything here is about the garden's own middle; own() sets it in the town.
import math

import bpy  # noqa: F401
import numpy as np

import flora
import heads
import parts
import sculpt
import tkit
from .south_street import round_, tufts
from tkit import TAU, ball, block, geo, join, lathe, move, place, prism, scatter, shift, tube, turn

AT = (15.7, 0, 128.0)                                               # layout.py's
BED = [(-8.4, -3.1, -7.9, -2.7), (3.1, 8.4, -7.9, -2.7), (-8.4, -3.1, 2.7, 7.9), (3.1, 8.4, 2.7, 7.9)]      # places.py's beds
POST = (3.4, 3.0)                                                   # the pergola's columns
SOIL = 0.2


def grown(field, count, size, seed, wide=0.8, up=0.35, step=0.045, sink=0.045, reach=0.14, swing=60.0, keep=None):
    """A small shrub's leaves over a solid."""
    return flora.sow(field, count, size if callable(size) else (lambda p: size), lambda P, N: N * [0.8, 0.6, 0.8] + np.array([0, up, 0]), wide=wide, seed=seed, step=step, sink=sink, reach=reach, swing=swing, keep=keep)


def clipped(field, count, size, seed, wide=0.95, step=0.045, sink=0.030, reach=0.12, loose=0.30):
    """Leaves over a clipped face: they lie along it every way, or from in front it would be seen through."""
    r = np.random.default_rng(int(tkit.rng(('clip', seed)).random() * 2 ** 31))

    def way(P, N):
        any_ = r.normal(0, 1, P.shape)
        flat = any_ - N * (any_ * N).sum(axis=1)[:, None]
        return flat / np.linalg.norm(flat, axis=1)[:, None] + N * loose + np.array([0, 0.25, 0])
    return flora.sow(field, count, lambda p: size, way, wide=wide, seed=seed, step=step, sink=sink, reach=reach, swing=26.0)


def rosette(petals, r, cup, rows=1):
    """A flower's head, open toward +y: petals creased down the middle, a second row stood up inside the first."""
    V, L = [], []
    for row in range(rows):
        q, up = r * (1.0 - 0.38 * row), cup * (1.0 + 1.1 * row)
        for k in range(petals):
            a = TAU * (k + 0.5 * row) / petals
            w = 0.9 * math.pi / petals
            b = len(V)
            V += [(0, 0.004 * row, 0), (q * 0.72 * math.sin(a - w), up * 0.75, q * 0.72 * math.cos(a - w)), (q * math.sin(a), up * 0.95, q * math.cos(a)), (q * 0.72 * math.sin(a + w), up * 0.75, q * 0.72 * math.cos(a + w)), (q * 0.55 * math.sin(a), up * 0.30, q * 0.55 * math.cos(a))]
            L += [b, b + 1, b + 4, b + 1, b + 2, b + 4, b + 4, b + 2, b + 3, b, b + 4, b + 3]
    return tkit.Geo(np.array(V, dtype=float), np.array(L), np.full(len(L) // 3, 3))


def hedges(m):
    """Box, clipped knee high round every bed: a dark core, and leaves over it a metre at a time."""
    core = sculpt.slab((-0.52, 0.0, -0.115), (0.52, 0.36, 0.115), 0.05)
    metre = clipped(flora.ruffled(core, 0.018, 0.11, 3), 134, 0.195, 'hedge')
    laid, cores = [], []
    for x0, x1, z0, z1 in BED:
        for along, a, b, c in ((True, x0, x1, z0), (True, x0, x1, z1), (False, z0, z1, x0), (False, z0, z1, x1)):
            c = c + 0.36 if c in (x0, z0) and c in ((z0,) if along else (x0,)) else c - 0.36
            n = 4
            step = (b - a - 0.72) / n
            for k in range(n):
                u = a + 0.36 + step * (k + 0.5)
                laid.append((place(u, SOIL - 0.02, c, 180.0 * (k % 2)) if along else place(c, SOIL - 0.02, u, 90 + 180.0 * (k % 2))) @ np.diag([step / 1.0, 1.0, 1.0, 1.0]))
            cores.append(block(a + 0.28, b - 0.28, SOIL - 0.05, SOIL + 0.29, c - 0.085, c + 0.085, bevel=0.03) if along else block(c - 0.085, c + 0.085, SOIL - 0.05, SOIL + 0.29, a + 0.28, b - 0.28, bevel=0.03))
    m.add('stone-sprig-box', scatter(metre, laid))
    m.add('stone-leaf-box', geo(join(*cores)))


def topiary(m):
    """In each bed's middle a bay on a bare stem, cut to a ball over a ball; and one in a jar each side of the burrow's door."""
    big, small = sculpt.ell((0, 1.02, 0), 0.40), sculpt.ell((0, 1.72, 0), 0.25)
    crown = clipped(flora.ruffled(sculpt.blend(0.01, big, small), 0.02, 0.12, 7), 250, 0.200, 'bay', step=0.06, sink=0.035)
    at = [place((x0 + x1) / 2, SOIL, (z0 + z1) / 2, 70 * k) for k, (x0, x1, z0, z1) in enumerate(BED) if k != 3]
    doors = [shift(-AT[0], 0, -AT[2]) @ place(-4.3 + 0.30, 0.14 + 0.29, 110.5 - s * 1.52, 40 * s, 0.62) for s in (-1, 1)]
    m.add('stone-sprig-box', scatter(crown, at + doors))
    m.add('stone-bark', scatter(geo(tube([(0, -0.02, 0), (0.012, 0.4, 0.008), (0, 1.5, 0)], [0.036, 0.026, 0.020], 7)), at + doors))
    m.add('stone-leaf-box', scatter(geo(join(ball(0.33, (0, 1.02, 0), 2), ball(0.19, (0, 1.72, 0), 1))), at + doors))


def beds(m):
    """What is grown: lavender in lines, roses, sage, cabbages for the kitchen, thyme between; each bed its own mind."""
    r = tkit.rng('beds')
    e, b = sculpt.ell, sculpt.blend
    rose = grown(flora.ruffled(b(0.08, e((0, 0.30, 0), (0.27, 0.27, 0.27)), e((0.12, 0.44, 0.05), 0.17), e((-0.10, 0.42, -0.08), 0.17)), 0.05, 0.16, 5), 95, 0.178, 'rose', wide=0.9, up=0.9, step=0.06, sink=0.08, swing=85)
    thyme = clipped(e((0, 0.02, 0), (0.40, 0.09, 0.40)), 56, 0.170, 'thyme', step=0.06, sink=0.012, loose=0.6)
    lav = grown(e((0, 0.13, 0), (0.17, 0.15, 0.17)), 44, 0.30, 'lavender', wide=0.42, up=1.1, step=0.05, sink=0.05, swing=80)
    V = np.array([[w * s, y - (0.0 if s else 0.022), z] for w, y, z in ((0.03, 0.02, 0.02), (0.110, 0.080, 0.130), (0.085, 0.20, 0.205)) for s in (-1, 0, 1)])
    F = [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(2) for k in range(2)]
    one = tkit.Geo(V, np.array(F).ravel(), np.full(4, 4))
    cabbage = tkit.merge([one.xf(place(0, 0.0, 0, 51.4 * k)) for k in range(7)] + [one.xf(place(0, 0.05, 0, 25 + 72 * k, (0.7, 0.9, 0.55))) for k in range(5)] + [geo(ball(0.075, (0, 0.13, 0), 1, (1, 0.9, 1)))])
    spike = geo(lathe([(0, 0), (0.012, 0.018), (0.007, 0.040), (0.013, 0.062), (0, 0.118)], 4))
    stem = geo(tube([(0, 0, 0), (0, 1.0, 0)], 0.0055, 3, caps=False))
    put = {k: [] for k in ('rose', 'sage', 'thyme', 'lav', 'cabbage')}
    blooms, spikes, stems = {}, [], []

    def bloom(mat, G, size):
        blooms.setdefault(mat, []).append(G @ np.diag([size, size, size, 1.0]))
    for k, (x0, x1, z0, z1) in enumerate(BED):
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        inner = 0.95
        for i in range(5):                                              # round the middle, inside the hedge: lavender on two sides, roses on two
            t = -1.45 + 2.9 * i / 4
            for s in (-1, 1):
                a = (cx + t + 0.06 * r.gauss(0, 1), cz + s * (2.6 - inner) + 0.05 * r.gauss(0, 1))
                c = (cx + s * (2.65 - inner), cz + t + 0.06 * r.gauss(0, 1))
                put['lav' if (k + (s > 0)) % 2 else 'sage'].append(place(a[0], SOIL, a[1], r.random() * 360, 0.95 + 0.25 * r.random()))
                if 0 < i < 4:
                    put['rose' if k % 3 else 'cabbage'].append(place(c[0], SOIL, c[1], r.random() * 360, 0.9 + 0.3 * r.random()))
        for i in range(9):                                              # and nearer in
            a, d = TAU * (i + 0.4 * r.random()) / 9, 0.72 + 0.35 * r.random()
            kind = ('cabbage', 'sage', 'rose', 'lav')[(k + i) % 4] if i % 2 else ('cabbage' if k in (0, 3) else 'sage')
            put[kind].append(place(cx + d * math.sin(a), SOIL, cz + d * math.cos(a), r.random() * 360, 0.8 + 0.3 * r.random()))
        for i in range(17):
            put['thyme'].append(place(r.uniform(x0 + 0.75, x1 - 0.75), SOIL - 0.02, r.uniform(z0 + 0.75, z1 - 0.75), r.random() * 360, 0.8 + 0.5 * r.random()))
    head = rosette(6, 1.0, 0.42, 2)
    some = []
    for j in range(7):                                                  # a rose's flowers and a lavender's spikes are fetched with their bush
        a, u = TAU * (j + r.random()) / 7, 0.15 + 0.7 * r.random()
        nrm = np.array([math.sin(a) * math.sqrt(1 - u * u), u, math.cos(a) * math.sqrt(1 - u * u)])
        some.append(head.xf(flora.outward(np.array([0, 0.33, 0]) + nrm * [0.30, 0.31, 0.30], nrm + [0, 0.5, 0], 1.0, r.random() * TAU) @ np.diag([q := 0.062 + 0.02 * r.random(), q, q, 1.0])))
    for hue, k in (('stone-cloth-red', 0), ('stone-cloth-cream', 1), ('stone-fruit-red', 2)):
        m.add(hue, scatter(tkit.merge(some), put['rose'][k::3]))
    for j in range(13):
        a, d, tall = r.random() * TAU, 0.13 * math.sqrt(r.random()), 0.40 + 0.14 * r.random()
        top = np.array([d * 1.9 * math.sin(a), tall, d * 1.9 * math.cos(a)])
        spikes.append(spike.xf(flora.outward(top, top - [0, 0.1, 0] + [0, 0.35, 0], 1.0, a)))
        stems.append(stem.xf(flora.outward((d * math.sin(a), 0.12, d * math.cos(a)), top - [d * math.sin(a), 0.12, d * math.cos(a)], 1.0, 0) @ np.diag([1, tall - 0.10, 1, 1.0])))
    m.add('stone-fruit-plum', scatter(tkit.merge(spikes), put['lav']))
    m.add('stone-leaf-pine', scatter(tkit.merge(stems), put['lav']))
    stems = []
    m.add('stone-bark', geo(join(*[block(x0 + 0.40, x1 - 0.40, SOIL - 0.06, SOIL + 0.012, z0 + 0.40, z1 - 0.40, bevel=0) for x0, x1, z0, z1 in BED])))      # dug earth
    for n in range(46):                                                 # poppies and marigolds where they please
        x0, x1, z0, z1 = BED[n % 4]
        x, z, tall = r.uniform(x0 + 0.7, x1 - 0.7), r.uniform(z0 + 0.7, z1 - 0.7), 0.30 + 0.24 * r.random()
        stems.append(place(x, SOIL, z, 0, (1, tall, 1)))
        bloom('stone-fruit-gold' if n % 3 else 'stone-fruit-red', place(x, SOIL + tall - 0.004, z, r.random() * 360) @ tkit.rot('x', 24 * r.random()), 0.066 + 0.022 * r.random())
    urns = [place(sx * 9.0, 0.86, sz * 8.5, 80 * k, 1.1) for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    m.add('stone-sprig-box', [scatter(rose, put['rose'] + urns), scatter(thyme, put['thyme'])])
    m.add('stone-sprig-olive', [scatter(rose, [M @ np.diag([0.88, 0.62, 0.88, 1.0]) for M in put['sage']]), scatter(lav, put['lav'])])
    m.add('stone-leaf-box', scatter(cabbage, put['cabbage']))
    m.add('stone-leaf-pine', scatter(stem, stems))
    for mat, Ms in blooms.items():
        m.add(mat, scatter(head, Ms))


def vine(m):
    """The pergola's: a stem up every column, canes along the beams, leaves over all of it, grapes under it."""
    r = tkit.rng('vine')
    leaf = flora.spray(3, 0.40, 1.2, 'ivy')
    px, pz = POST
    leaves, canes = [], []
    for sx, sz in ((-1, -1), (1, 1), (1, -1), (-1, 1)):
        up = [(sx * px + 0.165 * math.sin(6.2 * t + sx), 0.05 + 2.75 * t, sz * pz + 0.165 * math.cos(6.2 * t + sx)) for t in np.linspace(0, 1, 11)]
        m.add('stone-bark', geo(tube(up, [0.042 - 0.016 * t for t in np.linspace(0, 1, 11)], 6)))
        for _ in range(46):
            t = r.random() ** 0.8 * 9.99
            p = np.array(up[int(t)]) + (np.array(up[int(t) + 1]) - np.array(up[int(t)])) * (t % 1)
            out = p - [sx * px, p[1], sz * pz]
            leaves.append(flora.outward(p + out * r.uniform(0.1, 0.5), out * 4 + [r.gauss(0, 0.3), r.gauss(-0.1, 0.3), r.gauss(0, 0.3)], 0.10 + 0.05 * r.random(), r.random() * TAU))
        for k in range(3):                                              # canes out over the slats from each column's head
            a = math.atan2(-sx, -sz) + (-0.62, 0.0, 0.62)[k]
            line = [(sx * px, 2.78, sz * pz)] + [(sx * px + d * math.sin(a + 0.25 * math.sin(d + k)), 2.93 + 0.05 * math.sin(2.1 * d + k), sz * pz + d * math.cos(a + 0.25 * math.sin(d + k))) for d in (0.6, 1.3, 2.1, 2.9)]
            canes.append(line)
            m.add('stone-bark', geo(tube(line, [0.026, 0.022, 0.017, 0.012, 0.007], 5)))
    while len(leaves) < 900:
        line = canes[int(r.random() * len(canes))]
        t = r.random() * 3.99
        p = np.array(line[int(t)]) + (np.array(line[int(t) + 1]) - np.array(line[int(t)])) * (t % 1) + np.array([r.gauss(0, 0.34), 0, r.gauss(0, 0.34)])
        if abs(p[0]) > px + 0.55 or abs(p[2]) > pz + 0.6:
            continue
        p[1] = 2.92 + 0.14 * r.random() if r.random() < 0.72 else 2.66 - 0.16 * r.random()      # most lie on the slats, some hang through
        leaves.append(flora.outward(p, (r.gauss(0, 0.6), r.gauss(0.5, 0.5) if p[1] > 2.8 else -0.6, r.gauss(0, 0.6)), 0.13 + 0.08 * r.random(), r.random() * TAU))
    m.add('stone-leaf-box', tufts(leaf, leaves, seed='vine'))
    berry, at = round_(), []
    for k in range(12):
        x, z = r.uniform(-px + 0.3, px - 0.3), r.choice((-pz, pz, r.uniform(-pz, pz))) + 0.05
        at.append(place(x, 2.52, z, 50 * k, 0.9 + 0.3 * r.random()))
    bunch = [((d := 0.062 * (1 - (j / 17) ** 1.4) + 0.008) * math.sin(2.4 * j), -0.021 * j, d * math.cos(2.4 * j)) for j in range(17)]
    m.add('stone-fruit-plum', scatter(tkit.merge([berry.xf(place(*p, 0, 0.025)) for p in bunch]), at))


def climbers(m):
    """On the walls between the coping and the walk: trellis, with jasmine up it."""
    r = tkit.rng('climbers')
    lath, W, H = [], 2.4, 1.85
    for k in range(-5, 9):
        for s in (-1, 1):
            u0, u1 = max(0.0, 0.30 * k), min(W, 0.30 * k + H)
            if u1 - u0 > 0.12:
                a, b = (u0, u0 - 0.30 * k), (u1, u1 - 0.30 * k)
                if s < 0:
                    a, b = (W - a[0], a[1]), (W - b[0], b[1])
                n = np.array([b[1] - a[1], a[0] - b[0]]) / math.hypot(b[0] - a[0], b[1] - a[1]) * 0.011
                lath.append(prism([(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])], 0.020 + 0.008 * (s > 0), 0.028 + 0.008 * (s > 0), 'z'))
    lath += [block(-0.03, W + 0.03, y - 0.02, y + 0.02, 0.015, 0.045, bevel=0) for y in (0.0, H)] + [block(x - 0.02, x + 0.02, 0, H, 0.015, 0.045, bevel=0) for x in (0.0, W)]
    panel = geo(join(*lath))
    spots = [place(x, 0.55, -9.0, 0) for x in (-7.6, -1.2, 5.2)] + [place(x + 2.4, 0.55, 9.0, 180) for x in (-7.6, -1.2, 5.2)] + [place(9.42, 0.55, -4.4, 270), place(9.42, 0.55, 6.8, 270)]
    m.add('stone-timber', scatter(panel, spots))
    leaf, star = flora.spray(3, 0.34, 1.2, 'ivy'), rosette(5, 1.0, 0.25)
    leaves, stars = [], []
    for n, G in enumerate(spots):
        for k in range(3):
            x = W * (0.2 + 0.3 * k)
            path = [(x + 0.25 * math.sin(2.6 * t + k + n) + (k - 1) * 0.5 * t, -0.52 + 2.5 * t, 0.055) for t in np.linspace(0, 1, 9)]
            m.add('stone-bark', geo(tube(path, [0.022 * (1 - 0.75 * t) for t in np.linspace(0, 1, 9)], 4)).xf(G))
            for _ in range(40):
                t = 1.4 + r.random() ** 0.8 * 6.5
                p = np.array(path[int(t)]) + (np.array(path[int(t) + 1]) - np.array(path[int(t)])) * (t % 1) + np.array([r.gauss(0, 0.20), r.gauss(0, 0.14), 0.02 + 0.08 * r.random()])
                leaves.append(G @ flora.outward(p, (r.gauss(0, 0.6), r.gauss(-0.2, 0.5), 1.0), 0.10 + 0.07 * r.random(), r.random() * TAU))
                if r.random() < 0.14:
                    stars.append(G @ flora.outward(p + [0.03, 0.02, 0.07], (r.gauss(0, 0.4), 0.2, 1.0), 0.036 + 0.012 * r.random(), r.random() * TAU))
    m.add('stone-leaf-box', tufts(leaf, leaves, 6, seed='climb'))
    m.add('stone-cloth-cream', tufts(star, stars, 3, 2.2, seed='jasmine'))


def painted(m):
    """The walls between the trellises, painted as a Pompeian court's are: a dark foot, red panels with a thin yellow line inside each."""
    red, dark, line = [], [], []
    for G, spans in ((place(0, 0, -9.0, 0), ((-9.4, -7.8), (-5.0, -1.4), (1.4, 5.0), (7.8, 9.4))), (place(0, 0, 9.0, 180), ((-9.4, -7.8), (-5.0, -1.4), (1.4, 5.0), (7.8, 9.4))), (place(9.42, 0, 0, 270), ((-8.9, -7.0), (-4.2, -1.1), (1.1, 1.9), (4.6, 8.9)))):
        dark.append(geo(block(-9.4, 9.4, 0.30, 0.56, 0.0, 0.014, bevel=0)).xf(G))
        for a, b in spans:
            red.append(geo(block(a, b, 0.62, 1.98, 0.0, 0.012, bevel=0)).xf(G))
            if b - a > 1.0:
                a, b = a + 0.14, b - 0.14
                line += [geo(join(block(a, b, 0.76, 0.785, 0.012, 0.016, bevel=0), block(a, b, 1.815, 1.84, 0.012, 0.016, bevel=0), block(a, a + 0.025, 0.785, 1.815, 0.012, 0.016, bevel=0), block(b - 0.025, b, 0.785, 1.815, 0.012, 0.016, bevel=0))).xf(G)]
        dark.append(geo(block(-9.4, 9.4, 1.98, 2.02, 0.0, 0.015, bevel=0)).xf(G))
    m.add('stone-dado', red)
    m.add('stone-cloth-brown', dark)
    m.add('stone-plaster-ochre', line)


def niche(m):
    """At the end of the walk, over the bench: a little temple front with a shell in its head, and the garden's guardian under it."""
    G = place(9.46, 0, 0, 270)
    m.add('stone-marble', geo(join(block(-0.86, 0.86, 0.72, 0.84, -0.02, 0.36, bevel=0), *[block(s * 0.62 - 0.13, s * 0.62 + 0.13, 0.84, 0.92, 0.0, 0.32, bevel=0.01) for s in (-1, 1)], *[block(s * 0.62 - 0.12, s * 0.62 + 0.12, 2.16, 2.25, 0.0, 0.31, bevel=0.01) for s in (-1, 1)],
                                   block(-0.86, 0.86, 2.25, 2.42, -0.02, 0.33, bevel=0), prism([(-0.94, 2.42), (0.94, 2.42), (0.94, 2.47), (0, 2.90), (-0.94, 2.47)], -0.02, 0.38, 'z'), block(-0.40, 0.40, 0.84, 0.90, 0.0, 0.30, bevel=0.01))).xf(G))
    col = join(*[lathe([(0, 0.92), (0.088, 0.92), (0.080, 1.0), (0.070, 2.10), (0.088, 2.16), (0, 2.16)], 14)])
    m.add('stone-marble', [geo(col.copy()).xf(G @ shift(s * 0.62, 0, 0.19)) for s in (-1, 1)])
    m.add('stone-cloth-blue', geo(block(-0.50, 0.50, 0.86, 2.25, -0.01, 0.012, bevel=0)).xf(G))
    ribs = [tube([(0.02 * math.sin(a), 1.80 + 0.02 * math.cos(a), 0.05), (0.22 * math.sin(a), 1.80 + 0.22 * math.cos(a), 0.10), (0.40 * math.sin(a), 1.80 + 0.40 * math.cos(a), 0.035)], [0.014, 0.040, 0.054], 5) for a in np.linspace(-1.45, 1.45, 11)]
    m.add('stone-marble', geo(join(*ribs)).xf(G))
    tess = []
    r = tkit.rng('tesserae')
    for k in range(64):
        x, y = -0.46 + 0.92 * r.random(), 0.92 + 0.86 * r.random()
        tess.append(G @ shift(x, y, 0.013) @ tkit.rot('z', 45 * (k % 2)) @ np.diag([0.030, 0.030, 0.004, 1.0]))
    chip = geo(block(-0.5, 0.5, -0.5, 0.5, 0, 1, bevel=0))
    m.add('stone-gold', scatter(chip, tess[::3]))
    m.add('stone-cloth-teal', scatter(chip, tess[1::3]))
    m.add('stone-cloth-cream', scatter(chip, tess[2::3]))
    was, sculpt.LEVEL = sculpt.LEVEL, 0.19                               # weathered marble, seen past a bench
    head = [g for _, g in heads.human(skin='a', hair='white', cut='none', years=58, nose=1.1, brow=1.15) if isinstance(g, sculpt.Skin)]
    curls = sculpt.within(sculpt.blend(0.03, sculpt.ell((0, 0.119, -0.016), (0.091, 0.094, 0.110)), sculpt.ell((0, 0.070, -0.045), (0.080, 0.070, 0.072))).shifted(lambda P: 0.010 * (np.abs(sculpt.noise(P, 0.030, 1)) - 0.4)), heads.GROWS, 0.006)
    locks = sculpt.blend(0.004, *[sculpt.ell((0.046 * math.sin(a), 0.004 - 0.030 * math.cos(a) * (1 + 0.4 * (k % 2)), 0.074 - 0.030 * abs(math.sin(a)) + 0.004 * (k % 2)), (0.017, 0.022, 0.018)) for k, a in enumerate(np.linspace(-1.75, 1.75, 11))])
    head += [sculpt.mould(curls, 0.0062, 1500), sculpt.mould(locks, 0.0046, 900)]
    B = G @ place(0, 1.42, 0.17, 0) @ np.diag([1.45, 1.45, 1.45, 1.0])
    m.add('stone-marble', [g.xf(B) for g in head if g.tris > 60])
    chest = sculpt.within(sculpt.blend(0.03, sculpt.path([(0, -0.09, -0.012), (0, 0.03, -0.004)], [0.062, 0.050]), sculpt.ell((0, -0.155, -0.008), (0.150, 0.085, 0.078)), sculpt.path([(-0.10, -0.10, 0.055), (0.02, -0.15, 0.085), (0.11, -0.22, 0.060)], [0.020, 0.024, 0.018])), sculpt.slab((-0.135, -0.235, -0.2), (0.135, 0.1, 0.2), 0.01), 0.01)
    m.add('stone-marble', sculpt.mould(chest, 0.007, 1100).xf(B))
    sculpt.LEVEL = was
    m.add('stone-marble', geo(lathe([(0, 0.90), (0.14, 0.90), (0.14, 0.94), (0.07, 0.98), (0.07, 1.04), (0.115, 1.08), (0, 1.09)], 16)).xf(G @ shift(0, 0, 0.17)))
    lamp = lathe([(0, 0), (0.05, 0), (0.085, 0.03), (0.06, 0.06), (0, 0.06)], 10)
    for s in (-1, 1):
        m.add('stone-clay', geo(lamp.copy()).xf(G @ shift(s * 0.33, 0.90, 0.24)))
        m.add('lit-fire', geo(tkit.cone(0.024, 0.10, (0.06, 0.05, 0), 6)).xf(G @ shift(s * 0.33, 0.90, 0.24)), 'night')
    m.light((G @ np.array([0, 2.0, 0.75, 1.0]))[:3], 'lit-window', 30.0, 0.1, 'night')


def pool(m):
    """A bowl on a stem in the pool's middle, a thread of water over each side of it, lilies on the water."""
    m.add('stone-marble', geo(lathe([(0, 0.0), (0.20, 0.0), (0.20, 0.10), (0.10, 0.18), (0.075, 0.50), (0.10, 0.62), (0.34, 0.74), (0.47, 0.86), (0.49, 0.90), (0.45, 0.90), (0.30, 0.80), (0, 0.78)], 18)))
    m.add('lit-water', geo(lathe([(0, 0.845), (0.40, 0.845), (0.41, 0.86), (0, 0.868)], 20)))
    m.add('stone-bronze', geo(lathe([(0, 0.80), (0.05, 0.80), (0.035, 0.92), (0.055, 1.0), (0.02, 1.08), (0, 1.09)], 12)))
    arc = [(0.89, 0.475), (0.82, 0.60), (0.62, 0.70), (0.33, 0.755)]
    runs = []
    for k in range(8):
        M = place(0, 0, 0, 45 * k + 20)
        for (ya, za), (yb, zb) in zip(arc, arc[1:]):
            d = np.array([0.0, ya - yb, za - zb])
            L = float(np.linalg.norm(d))
            Q = np.eye(4)
            Q[:3, 0], Q[:3, 1], Q[:3, 2], Q[:3, 3] = (0.075, 0, 0), d * (1 + 0.012 / L), np.cross((1.0, 0, 0), d / L) * 0.075, (0, yb, zb)
            runs.append(M @ Q)
    m.add('lit-spray', scatter(flora.card(1.0), runs))
    m.add('lit-splash', scatter(flora.card(1.0), [place(0.755 * math.sin(a), 0.29, 0.755 * math.cos(a), math.degrees(a)) @ np.diag([0.22, 0.13, 0.22, 1.0]) for a in [(45 * k + 20) * tkit.RAD for k in range(8)]]))
    pad = geo(prism([(0.02, 0.0)] + [(math.sin(a), math.cos(a)) for a in np.linspace(0.22, TAU - 0.22, 15)], 0.0, 0.05, 'y'))
    spots = [(-1.22, -0.70, 0.17), (-1.02, -0.38, 0.13), (-1.30, 0.62, 0.15), (1.18, 0.66, 0.18), (1.30, 0.28, 0.12), (1.22, -0.72, 0.14), (0.86, 0.80, 0.11)]
    m.add('stone-leaf-box', scatter(pad, [place(x, 0.300, z, 97 * k, (q, 0.2, q)) for k, (x, z, q) in enumerate(spots)]))
    lily = rosette(8, 1.0, 0.7, 2)
    m.add('stone-cloth-cream', scatter(lily, [place(x + 0.03, 0.312, z, 30 * k, 0.085) for k, (x, z, q) in enumerate(spots) if k % 2 == 0]))
    m.add('stone-cloth-blue', tkit.ring_moulding([(-0.125, 0.29), (-0.105, 0.29), (-0.105, 0.34), (-0.125, 0.34)], -1.5, 1.5, -1.0, 1.0))
    lamp = [place(x, 0.42, z, 40 * k) for k, (x, z) in enumerate(((-1.62, -1.12), (1.62, -1.12), (-1.62, 1.12), (1.62, 1.12)))]
    m.add('stone-clay', scatter(geo(lathe([(0, 0), (0.05, 0), (0.085, 0.03), (0.06, 0.06), (0, 0.06)], 10)), lamp))
    m.add('lit-fire', scatter(geo(tkit.cone(0.024, 0.10, (0.06, 0.05, 0), 6)), lamp), 'night')


def lanterns(m):
    """Four lanterns under the pergola's corners, after hours."""
    for sx, sz in ((-1, -1), (1, 1), (1, -1), (-1, 1)):
        x, z = sx * (POST[0] - 0.75), sz * (POST[1] - 0.15)
        parts.lantern(m, place(x, 2.32, z), 'night', 70.0, size=0.72)
        m.add('stone-iron', tube([(x, 2.62, z), (x, 2.30, z)], 0.007, 4), 'night')


def cap(r, tall, seg, droop=0.12):
    """A mushroom's cap over its gills, about the head of its stalk: (skin, gills' glow, the ribs across it)."""
    top = [(r * math.sin(a), tall * (1 - (1 - math.cos(a)) ** 1.15)) for a in np.linspace(0, math.pi / 2, 7)]
    skin = lathe([*top, (r * 1.01, -tall * droop), (r * 0.95, -tall * droop * 1.25), (r * 0.90, -tall * droop * 0.4)], seg)
    glow = lathe([(r * 0.93, -tall * droop * 0.55), (r * 0.5, tall * 0.02), (r * 0.10, tall * 0.10)], seg)
    ribs = [move(turn(prism([(0.10 * r, 0.06 * tall), (0.92 * r, -tall * droop * 0.75), (0.92 * r, -tall * droop * 1.15), (0.10 * r, -0.05 * tall)], -0.006 * r - 0.0015, 0.006 * r + 0.0015, 'z'), 'y', 360.0 * k / seg), 0, 0, 0) for k in range(seg)]
    return skin, glow, join(*ribs)


def mushrooms(m):
    """After hours: dark caps on pale stalks, lit from under by their own gills, spotted with light. One has been here longer than the wall."""
    r = tkit.rng('mushrooms')
    kinds = []
    for n, (rr, tall, seg) in enumerate(((0.46, 0.30, 14), (0.34, 0.42, 12), (0.60, 0.20, 16))):     # each a metre high, sized where it stands
        skin, glow, ribs = [geo(move(g, 0.05, 0.80 - 0.0 * n, 0)) for g in cap(rr, tall, seg)]
        stalk = sculpt.mould(sculpt.blend(0.05, sculpt.path([(0, 0.0, 0), (0.0, 0.25, 0.01), (0.05, 0.84, 0)], [0.105, 0.070, 0.055]), sculpt.ell((0, 0.03, 0), (0.13, 0.07, 0.13))), 0.030, 260)
        spots = []
        for k in range(13):
            a, t = 2.39996 * k, 0.16 + 1.12 * math.sqrt((k + 0.5) / 13)
            p = np.array([rr * math.sin(t) * math.sin(a), tall * (1 - (1 - math.cos(t)) ** 1.15), rr * math.sin(t) * math.cos(a)])
            nrm = np.array([p[0] / rr ** 2, max(0.02, p[1]) / tall ** 2, p[2] / rr ** 2])
            spots.append(flora.outward(p + [0.05, 0.80, 0], nrm, 1.0, 0) @ np.diag([q := 0.030 + 0.030 * r.random(), q * 0.35, q, 1.0]))
        kinds.append((skin, glow, ribs, stalk, spots))
    dot = geo(lathe([(1.0, 0.0), (0.72, 0.62), (0, 0.9)], 7))
    laid = {}
    lay = lambda key, M: laid.setdefault(key, []).append(M)       # noqa: E731
    where = []
    for k, (x0, x1, z0, z1) in enumerate(BED):
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        for c in range(3 if k != 3 else 2):                             # in troops, a tall one with its young about it
            a = TAU * (c + 0.3 * k) / 3 + 0.5
            hx, hz = cx + 1.35 * math.sin(a), cz + 1.30 * math.cos(a)
            for j in range(5):
                d, b = (0.0, 0.0) if j == 0 else (0.24 + 0.20 * r.random(), TAU * (j + 0.6 * r.random()) / 4)
                where.append((hx + d * math.sin(b), hz + d * math.cos(b), (0.62 + 0.26 * r.random()) if j == 0 else 0.20 + 0.22 * r.random(), (k + c) % 3))
    for n, (x, z, tall, hue) in enumerate(where):
        kind = n % 3 if tall < 0.5 else (0, 2)[n % 2]
        M = place(x, SOIL - 0.03, z, r.random() * 360, tall) @ tkit.rot('z', 9 * (r.random() - 0.5))
        lay((kind, 'skin', ('stone-cloth-violet', 'stone-cloth-teal', 'stone-cloth-red')[hue]), M)
        lay((kind, 'glow', ('lit-magenta', 'lit-cyan', 'lit-magenta')[hue]), M)
        lay((kind, 'ribs', 'stone-fur-white'), M)
        lay((kind, 'stalk', 'stone-fur-white'), M)
        if tall > 0.3:
            laid.setdefault((kind, 'dots', ('lit-magenta', 'lit-cyan', 'lit-wisp')[hue]), []).extend(M @ S for S in kinds[kind][4])
    for (kind, what, mat), Ms in laid.items():
        m.add(mat, scatter(dot if what == 'dots' else kinds[kind][('skin', 'glow', 'ribs', 'stalk').index(what)], Ms), 'night')
    # the old one, in the south-east bed
    x, z = (BED[3][0] + BED[3][1]) / 2, (BED[3][2] + BED[3][3]) / 2
    skin, glow, ribs = [geo(g).xf(place(x, SOIL + 2.02, z)) for g in cap(1.28, 0.78, 32, 0.16)]
    for v, k in ((skin, 0.035), (glow, 0.0)):
        ang = np.arctan2(v.V[:, 0] - x, v.V[:, 2] - z)
        v.V[:, 1] += k * np.sin(5 * ang) * np.hypot(v.V[:, 0] - x, v.V[:, 2] - z)
    m.add('stone-cloth-violet', skin, 'night')
    m.add('lit-magenta', glow, 'night')
    m.add('stone-fur-white', ribs, 'night')
    trunk = sculpt.blend(0.10, sculpt.path([(x, SOIL, z), (x + 0.05, SOIL + 0.9, z + 0.03), (x, SOIL + 2.1, z)], [0.30, 0.20, 0.17]), *[sculpt.path([(x, SOIL + 0.34, z), (x + 0.50 * math.sin(a), SOIL - 0.02, z + 0.50 * math.cos(a))], [0.16, 0.07]) for a in (0.3, 1.6, 2.9, 4.1, 5.3)], sculpt.ell((x, SOIL + 1.52, z), (0.36, 0.05, 0.36)))
    trunk = trunk.shifted(lambda P: 0.010 * np.sin(np.arctan2(P[:, 0] - x, P[:, 2] - z) * 17 + 2 * P[:, 1]))
    m.add('stone-fur-white', sculpt.mould(trunk, 0.055, 1000), 'night')
    big = []
    for k in range(30):
        a, t = 2.39996 * k, 0.16 + 1.15 * math.sqrt((k + 0.5) / 30)
        p = np.array([1.28 * math.sin(t) * math.sin(a), 0.78 * (1 - (1 - math.cos(t)) ** 1.15), 1.28 * math.sin(t) * math.cos(a)])
        q = 0.05 + 0.075 * r.random()
        big.append(place(x, SOIL + 2.02 + 0.035 * math.sin(5 * a) * math.hypot(p[0], p[2]), z) @ flora.outward(p, [p[0] / 1.6384, max(0.02, p[1]) / 0.6084, p[2] / 1.6384], 1.0, 0) @ np.diag([q, q * 0.30, q, 1.0]))
    m.add('lit-wisp', scatter(dot, big), 'night')
    flies = [place(r.uniform(-8.6, 8.6), 0.55 + 1.7 * r.random(), r.uniform(-8.2, 8.2), 0, 0.016 + 0.012 * r.random()) for _ in range(46)]
    m.add('lit-wisp', scatter(geo(ball(1.0, (0, 0, 0), 1)), flies), 'night')


def pots(m):
    """A lemon in a pot each side of the bench, and one the gardener is at."""
    r = tkit.rng('lemons')
    solid = flora.ruffled(sculpt.blend(0.10, sculpt.ell((0, 1.42, 0), (0.42, 0.38, 0.42)), sculpt.ell((0.16, 1.66, 0.05), 0.24), sculpt.ell((-0.15, 1.60, -0.10), 0.25)), 0.06, 0.22, 8)
    tree = grown(solid, 250, 0.185, 'lemon', wide=0.90, up=0.7, step=0.08, sink=0.10, swing=88)
    at = [place(9.02, 0, s * 1.62, 100 * s) for s in (-1, 1)] + [place(5.35, 0, 2.05, 30, 0.74)]
    m.add('stone-sprig-box', scatter(tree, at))
    m.add('stone-bark', scatter(geo(join(tube([(0, 0.40, 0), (0.02, 0.8, 0.01), (0, 1.16, 0)], [0.034, 0.028, 0.026], 7), *[tube([(0, 1.10, 0), (0.20 * math.sin(a), 1.42, 0.20 * math.cos(a))], [0.020, 0.010], 5) for a in (0.4, 2.5, 4.4)])), at))
    m.add('stone-clay', scatter(geo(lathe([(0, 0), (0.19, 0), (0.21, 0.03), (0.27, 0.36), (0.30, 0.385), (0.30, 0.45), (0.25, 0.45), (0.23, 0.40), (0, 0.39)], 20)), at))
    fruit = [M @ flora.outward(np.array([0, 1.46, 0]) + np.array([math.sin(a) * 0.40 * c, 0.34 * u, math.cos(a) * 0.40 * c]), (0, -1, 0), 1.0, 0) @ np.diag([0.030, 0.041, 0.030, 1.0]) for M in at for a, u in [(TAU * r.random(), r.uniform(-0.8, 0.5)) for _ in range(9)] for c in [math.sqrt(1 - u * u)]]
    m.add('stone-fruit-gold', scatter(round_(), fruit))


def own():
    M = place(*AT)
    out = []
    for name, fns, group in (('beds', (hedges, beds, topiary), 'garden-beds'), ('vine', (vine, pool, lanterns), 'garden'), ('walls', (painted, climbers, niche, pots), 'garden'), ('mushrooms', (mushrooms,), 'garden')):
        m = tkit.Model('detail-garden-' + name)
        for fn in fns:
            fn(m)
        out.append((m, M, None, group))
    return out
