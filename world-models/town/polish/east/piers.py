# What weather and people have put on the aqueduct's piers: moss and ferns at their feet, lime from the channel, repairs, a shrine, a crack, a nest, a notice.
# A pier's frame: +z out of its west face (1.10 the wall, 1.23 the strip up it, 1.32 its foot), +x to the south along the aqueduct.
import math

import numpy as np

import tkit
from polish.east import kit, water
from tkit import TAU, ball, block, geo, join, lathe, place, prism, rot, shift, tube, turn

lay, size, made = kit.lay, kit.size, kit.made
WALL, STRIP, FOOT = 1.104, 1.234, 1.324


def pier(z):
    return place(57.4, 0, z, -90)


def flank(P, s, y, w):
    """On a pier's side, s 1 the south one, -1 the north: w metres out from its middle toward the west; +z looks out of the stone."""
    return P @ shift(s * 0.904, y, w) @ rot('y', 90 * s)


def flat(M):
    """A frame on a wall turned so that +y looks out of it: how stains are laid."""
    return M @ rot('x', 90)


def ragged(w, h, seed, n=7, rough=0.03):
    """A rectangle's outline from its middle, its edges broken: [(x, y)]."""
    r = tkit.rng(('ragged', seed))
    side = lambda a, b: [(a[0] + (b[0] - a[0]) * k / n + rough * (r.random() - 0.5), a[1] + (b[1] - a[1]) * k / n + rough * (r.random() - 0.5)) for k in range(n)]      # noqa: E731
    c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return [p for a, b in zip(c, c[1:] + c[:1]) for p in side(a, b)]


def ribbon(path, wide):
    """A crack's outline: a path [(x, y)] widened by wide(0 to 1)."""
    n = len(path) - 1
    left, right = [], []
    for k, (x, y) in enumerate(path):
        w = max(0.0015, wide(k / n))
        left.append((x - w, y))
        right.append((x + w * 0.8, y + 0.004))
    return left + right[::-1]


def fern(seed):
    """A fern a metre high: eight fronds arching out, leaflets in pairs that shorten to the tip. Seen from both sides."""
    r = tkit.rng(('fern', seed))
    V, L = [], []
    for f in range(8):
        a, lean, long = TAU * (f + 0.6 * r.random()) / 8, 0.45 + 0.5 * r.random(), 0.75 + 0.35 * r.random()
        c, s = math.cos(a), math.sin(a)
        rib = [(long * lean * t ** 1.4, long * (t * 1.05 - 0.55 * lean * t ** 2.6)) for t in np.linspace(0, 1, 11)]
        for k in range(1, 10):
            (o, y), (o2, y2) = rib[k], rib[k + 1]
            w = long * 0.21 * math.sin(math.pi * (0.16 + 0.80 * k / 10)) ** 0.8
            for q in (-1, 1):
                at = len(V)
                for along, high, side in ((o, y, 0.0), (o2, y2, 0.0), ((o + o2) / 2 + 0.35 * w, (y + y2) / 2 - 0.22 * w, q * w)):
                    V.append((along * s + side * c, high, along * c - side * s))
                L += [at, at + 1, at + 2, at, at + 2, at + 1]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))


def ferns(m, spots, layer='shell'):
    """Ferns at each (4x4, how high)."""
    for k in range(2):
        some = [M @ rot('y', 77 * i) @ size(h) for i, (M, h) in enumerate(spots) if k == 0]
        if some:
            lay(m, ('stone-leaf-box', 'stone-grass')[k], made('pier-fern-%d' % k, fern, k), some, layer)


def cramp():
    """An iron cramp let into two stones, 0.26 long, its lead round either end."""
    return geo(join(block(-0.13, 0.13, -0.016, 0.016, 0, 0.014, bevel=0.004), block(-0.13, -0.095, -0.036, 0.036, 0, 0.012, bevel=0.004), block(0.095, 0.13, -0.036, 0.036, 0, 0.012, bevel=0.004)))


def cramps(m, mats):
    lay(m, 'stone-lead', made('cramp-lead', lambda: geo(prism(ragged(0.32, 0.10, 'lead', 4, 0.02), 0, 0.006, 'z'))), mats)
    lay(m, 'stone-iron', made('cramp', cramp), mats)
    water.runs(m, 'stone-paint-red', [(M @ shift(0.02, -0.03, 0.002), 0.05, 0.22 + 0.07 * k) for k, M in enumerate(mats)], 'rust')


def bricks(m, M, wide, high, seed):
    """A repair in brick let into a wall, its middle at M: a bed of mortar with a broken edge, courses in bond that end where the stone was sound."""
    r = tkit.rng(('repair', seed))
    m.add('stone-plaster', geo(prism(ragged(wide + 0.05, high + 0.05, seed, 8, 0.05), -0.02, 0.008, 'z')).xf(M))
    brick = made('repair-brick', lambda: geo(block(-0.5, 0.5, -0.5, 0.5, -0.5, 0.5, bevel=0.03)))
    by, rows = {}, round(high / 0.068)
    for row in range(rows):
        y, x = -high / 2 + (row + 0.5) * high / rows, -wide / 2 + 0.05 * r.random()
        end = wide / 2 - 0.05 * r.random()
        first = 0.13 if row % 2 else 0.26
        while x < end - 0.05:
            w = min(first, end - x)
            first = 0.26
            by.setdefault(('stone-brick', 'stone-brick', 'stone-clay')[int(3 * r.random())], []).append(M @ shift(x + w / 2, y, 0.004 + 0.007 * r.random()) @ rot('z', 1.6 * (r.random() - 0.5)) @ size(w - 0.012, high / rows - 0.013, 0.036))
            x += w
    for mat, mats in by.items():
        lay(m, mat, brick, mats)


def shrine(m, P):
    """A shrine a hand deep on the pier's strip, at eye height: a shelf on brackets, two little columns, a gable, red within, a bronze guardian,
    an oil lamp and what people bring: a garland, flowers in a cup, bread, coins."""
    S = P @ shift(0, 1.30, STRIP - 0.004)
    m.add('stone-travertine', [g.xf(S) for g in (
        geo(block(-0.33, 0.33, -0.055, 0.0, 0, 0.215, bevel=0.010)), geo(block(-0.29, 0.29, -0.085, -0.055, 0, 0.180, bevel=0.008)),
        geo(block(-0.29, -0.235, 0.0, 0.60, 0, 0.050, bevel=0.006)), geo(block(0.235, 0.29, 0.0, 0.60, 0, 0.050, bevel=0.006)),
        geo(block(-0.33, 0.33, 0.585, 0.635, 0, 0.205, bevel=0.008)), geo(prism([(-0.35, 0.635), (0.35, 0.635), (0.0, 0.835)], 0, 0.165, 'z', 0.004)))])
    for s in (-1, 1):                                                    # the gable's raking edges, and the brackets under the shelf
        m.add('stone-travertine', geo(block(-0.02, 0.415, 0, 0.034, 0, 0.215, bevel=0.007)).xf(S @ shift(s * 0.365, 0.632, 0) @ rot('y', 0 if s < 0 else 180) @ shift(0, 0, 0 if s < 0 else -0.215) @ rot('z', 29.6)))
        m.add('stone-travertine', geo(prism([(0, -0.085), (0.17, -0.085), (0.165, -0.12), (0.10, -0.14), (0.06, -0.20), (0.05, -0.27), (0, -0.29)], s * 0.20 - 0.032, s * 0.20 + 0.032, 'x', 0.005)).xf(S))
    lay(m, 'stone-marble', made('shrine-col', lambda: geo(lathe([(0, 0), (0.034, 0), (0.036, 0.014), (0.027, 0.026), (0.030, 0.036), (0.0225, 0.05), (0.0235, 0.20), (0.019, 0.525), (0.026, 0.535), (0.024, 0.545), (0.036, 0.570), (0.036, 0.586), (0, 0.586)], 20))), [S @ shift(s * 0.255, 0, 0.155) for s in (-1, 1)])
    m.add('stone-dado', geo(block(-0.236, 0.236, 0, 0.586, 0.0, 0.010, bevel=0)).xf(S))
    m.add('stone-paint-cream', [geo(block(x0, x1, y0, y1, 0.009, 0.013, bevel=0)).xf(S) for x0, x1, y0, y1 in ((-0.215, 0.215, 0.035, 0.043), (-0.215, 0.215, 0.545, 0.553), (-0.215, -0.207, 0.043, 0.545), (0.207, 0.215, 0.043, 0.545))])
    lay(m, 'stone-gold', made('shrine-disc', lambda: geo(turn(lathe([(0, 0), (0.042, 0), (0.042, 0.008), (0.034, 0.012), (0.028, 0.008), (0.018, 0.016), (0, 0.018)], 20), 'x', 90))), [S @ shift(0, 0.700, 0.164)])
    G = S @ shift(0.0, 0.0, 0.085)                                       # the guardian: a dancer in a short tunic, a horn of plenty held up
    m.add('stone-bronze', [g.xf(G) for g in (
        geo(lathe([(0, 0), (0.052, 0), (0.055, 0.010), (0.044, 0.018), (0.046, 0.034), (0.050, 0.040), (0, 0.042)], 20)),
        geo(tube([(-0.016, 0.04, 0.012), (-0.020, 0.09, 0.012), (-0.014, 0.145, 0.004)], [0.0085, 0.012, 0.016], 8)), geo(tube([(0.022, 0.04, -0.010), (0.024, 0.09, -0.006), (0.014, 0.145, 0.0)], [0.0085, 0.012, 0.016], 8)),
        geo(lathe([(0, 0.125), (0.052, 0.120), (0.047, 0.145), (0.032, 0.180), (0.024, 0.205), (0.031, 0.240), (0.034, 0.262), (0.022, 0.280), (0.010, 0.286), (0.010, 0.298), (0, 0.300)], 16)),
        geo(ball(0.021, (0, 0.314, 0.002), 2, (0.92, 1.15, 1.0))), geo(ball(0.024, (0, 0.321, -0.005), 2, (0.98, 0.9, 0.95))),
        geo(tube([(0.028, 0.262, 0), (0.062, 0.272, 0.010), (0.076, 0.325, 0.018)], [0.010, 0.0085, 0.006], 8)), geo(tube([(-0.028, 0.262, 0), (-0.060, 0.230, 0.010), (-0.058, 0.190, 0.040)], [0.010, 0.0085, 0.006], 8)),
        geo(tube([(0.074, 0.300, 0.020), (0.080, 0.340, 0.018), (0.096, 0.372, 0.014)], [0.004, 0.010, 0.018], 10)), geo(lathe([(0, 0.186), (0.022, 0.188), (0.026, 0.196), (0, 0.192)], 14)).at(-0.058, 0, 0.044))])
    lamp = S @ shift(-0.135, 0.0, 0.150)
    m.add('stone-clay', [geo(lathe([(0, 0), (0.030, 0), (0.048, 0.014), (0.050, 0.024), (0.040, 0.033), (0.026, 0.031), (0.012, 0.027), (0, 0.027)], 20)).xf(lamp), geo(tube([(0, 0.018, 0.036), (0, 0.021, 0.060), (0, 0.026, 0.074)], [0.017, 0.014, 0.012], 10)).xf(lamp), geo(tube([(0, 0.018, -0.045), (0, 0.040, -0.068), (0, 0.034, -0.040)], 0.006, 7)).xf(lamp)])
    m.add('lit-fire', geo(lathe([(0, 0.028), (0.008, 0.036), (0.0095, 0.048), (0.005, 0.066), (0, 0.084)], 10)).at(0, 0, 0.076).xf(lamp), 'night')
    m.light((lamp @ np.array([0, 0.09, 0.09, 1.0]))[:3], 'lit-fire', 60.0, 0.03, 'night')
    m.add('stone-soot', geo(prism(ragged(0.07, 0.24, 'soot', 5, 0.03), 0.010, 0.0145, 'z')).xf(S @ shift(-0.150, 0.33, 0)))
    m.add('stone-glaze-blue', geo(lathe([(0, 0), (0.024, 0), (0.022, 0.008), (0.034, 0.040), (0.036, 0.070), (0.031, 0.070), (0.028, 0.045), (0, 0.040)], 18)).xf(S @ shift(0.150, 0, 0.140)))
    r = tkit.rng('shrine')
    petal = made('shrine-petal', lambda: geo(prism([(0, 0), (0.30, 0.45), (0.22, 0.85), (0, 1.0), (-0.22, 0.85), (-0.30, 0.45)], 0, 0.10, 'z')))
    blooms = [(S @ shift(0.150 + 0.030 * (r.random() - 0.5) * 2, 0.095 + 0.045 * r.random(), 0.145 + 0.025 * r.random()), 0.026, k % 3) for k in range(7)]
    swag = [(-0.27 + 0.54 * t, 0.560 - 0.17 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 7)]
    blooms += [(S @ shift(x, y, 0.196 + 0.010 * r.random()), 0.024, k % 3) for k, (x, y) in enumerate(swag)]
    blooms += [(S @ shift(-0.02 + 0.10 * k, 0.012, 0.195) @ rot('x', -80), 0.022, k) for k in range(2)]
    by, hearts = {}, []
    for M, k, c in blooms:
        T = M @ rot('y', 50 * (r.random() - 0.5)) @ rot('x', 40 * (r.random() - 0.5))
        hearts.append(T @ shift(0, 0, 0.003) @ size(k * 0.30))
        by.setdefault(('stone-petal-red', 'stone-petal-gold', 'stone-petal-white')[c], []).extend(T @ rot('z', 72 * i + 30 * c) @ rot('x', 24) @ size(k) for i in range(5))
    for mat, mats in by.items():
        lay(m, mat, petal, mats)
    m.add('stone-leaf-box', geo(tube([(x, y, 0.190) for x, y in swag], 0.010, 6)).xf(S))
    lay(m, 'stone-leaf-box', petal, [S @ shift(x, y, 0.188) @ rot('z', 360 * r.random()) @ rot('x', 20) @ size(0.050) for x, y in swag for _ in range(1)])
    m.add('stone-leaf-box', [geo(tube([(0.150, 0.03, 0.14), (0.150 + 0.03 * s, 0.10, 0.145)], 0.0025, 4)).xf(S) for s in (-1, 0, 1)])
    m.add('stone-bread', geo(ball(0.040, (0.045, 0.018, 0.178), 2, (1.0, 0.5, 0.8))).xf(S))
    lay(m, 'stone-copper', made('shrine-coin', lambda: geo(lathe([(0, 0), (0.011, 0), (0.011, 0.0025), (0, 0.003)], 14))), [S @ shift(x, y, z) for x, y, z in ((-0.060, 0, 0.190), (-0.040, 0, 0.200), (-0.052, 0.0025, 0.194), (0.215, 0, 0.190), (0.095, 0, 0.205))])
    lay(m, 'stone-wax', made('shrine-stub', lambda: geo(lathe([(0, 0), (0.016, 0), (0.012, 0.006), (0.010, 0.030), (0.011, 0.034), (0, 0.031)], 12))), [S @ shift(-0.215, 0, 0.115), S @ shift(-0.200, 0, 0.190) @ size(1, 0.5, 1)])
    water.runs(m, 'stone-wax', [(S @ shift(-0.195, -0.004, 0.217), 0.03, 0.05)], 'wax')


def nest(m, M):
    """A swallows' nest: a cup of mud pellets stuck under a ledge, M where its rim meets wall and ledge; straw in it, white below."""
    r = tkit.rng('nest')
    m.add('stone-earth', geo(ball(0.100, (0, -0.075, 0.015), 2, (1.05, 0.80, 0.95))).xf(M))
    spots = []
    for k in range(110):
        a, e = math.pi * r.random(), -1.45 + 1.75 * r.random()
        spots.append(M @ shift(0.104 * math.cos(a) * math.cos(e), -0.075 + 0.080 * math.sin(e), 0.015 + 0.096 * math.sin(a) * math.cos(e)) @ rot('y', 360 * r.random()) @ size(0.011 + 0.005 * r.random()))
    pellet = made('nest-pellet', lambda: geo(ball(1.0, (0, 0, 0), 1, (1.1, 0.8, 1.0))))
    lay(m, 'stone-earth', pellet, spots[::2])
    lay(m, 'stone-tufa', pellet, spots[1::2])
    m.add('stone-straw', [geo(tube([(0.03 * k - 0.05, -0.03, 0.06), (0.04 * k - 0.07, -0.045 - 0.012 * k, 0.125), (0.05 * k - 0.08, -0.12 - 0.02 * k, 0.140)], 0.0022, 4)).xf(M) for k in range(4)])
    water.runs(m, 'stone-paint-cream', [(M @ shift(0.02, -0.17, 0.003), 0.10, 0.7), (M @ shift(-0.05, -0.17, 0.003), 0.05, 0.4)], 'nest')


def notice(m, M, k):
    """A painter's notice on a coat of whitewash: bands of red, a wreath, strokes that are no letters; half weathered off. M its middle."""
    r = tkit.rng(('notice', k))
    w, h = (1.30, 0.80) if k == 0 else (0.62, 0.92)
    m.add('stone-paint-cream', geo(prism(ragged(w, h, ('wash', k), 5, 0.05), -0.004, 0.004, 'z')).xf(M))
    for row, (y, a, b, t) in enumerate(((0.40, 0.0, 1.0, 0.030), (0.20, 0.10, 0.95, 0.075), (0.02, 0.0, 0.70, 0.050), (-0.13, 0.14, 0.88, 0.050), (-0.40, 0.0, 0.82, 0.030))):
        x, end = w * (a - 0.5) * 0.92, w * (b - 0.5) * 0.92
        while x < end:                                                  # a band in lengths, flaked between
            long = min(end - x, 0.24 + 0.30 * r.random()) if row not in (0, 4) else min(end - x, 0.4 + 0.2 * r.random())
            m.add('stone-paint-red', geo(prism([(p + x + long / 2, q + y * h) for p, q in ragged(long, t, ('band', k, row, round(x, 3)), 1, 0.008)], 0.003, 0.0062, 'z')).xf(M))
            x += long + 0.012 + 0.03 * r.random()
    at = M @ shift(w * 0.33, 0.0, 0.004) if k == 0 else M @ shift(0.12, -0.24, 0.004)
    lay(m, 'stone-paint-green', made('notice-leaf', lambda: geo(prism([(0, 0), (0.013, 0.02), (0, 0.055), (-0.013, 0.02)], 0, 0.0025, 'z'))), [at @ rot('z', 24 * i) @ shift(0.085, 0, 0) @ rot('z', s * 28) for i in range(15) if i not in (4, 11) for s in (-1, 1)])
    water.runs(m, 'stone-tufa', [(M @ shift(w * d, h * 0.5, 0.008), 0.10, h * q) for d, q in ((-0.22, 0.9), (0.12, 0.6), (0.38, 1.0))], ('notice', k))


def crack(m, M):
    """A crack that was mended: dark where it still gapes, mortar where it was filled, three cramps over it. M its foot; it climbs 2.6 m."""
    r = tkit.rng('crack')
    path = [(0.0, 0.0)]
    for k in range(17):
        x, y = path[-1]
        path.append((x + (0.055 if k % 3 else -0.075) * (0.5 + r.random()), y + 0.10 + 0.10 * r.random()))
    m.add('stone-plaster', geo(prism(ribbon(path[:12], lambda t: 0.030 + 0.012 * math.sin(9 * t)), -0.01, 0.005, 'z')).xf(M))
    m.add('stone-dark', geo(prism(ribbon(path[9:], lambda t: 0.013 * (1 - t) + 0.003 * math.sin(20 * t) ** 2), -0.01, 0.0075, 'z')).xf(M))
    m.add('stone-dark', geo(prism(ribbon([(x + 0.012, y) for x, y in path[1:9]], lambda t: 0.0035 * math.sin(math.pi * t)), -0.01, 0.0078, 'z')).xf(M))
    cramps(m, [M @ shift(path[k][0], path[k][1], 0.004) @ rot('z', tilt) for k, tilt in ((3, 8), (8, -12), (12, 5))])


def blocks(m, P, spots):
    """New stones let into the old face, paler and with their edges still sharp: each (x, y, wide, high, depth)."""
    m.add('stone-travertine', [geo(block(x - w / 2, x + w / 2, y - h / 2, y + h / 2, d - 0.05, d + 0.014, bevel=0.007)).xf(P) for x, y, w, h, d in spots])
    m.add('stone-plaster', [geo(prism([(p + x, q + y) for p, q in ragged(w + 0.035, h + 0.035, ('joint', round(x * 9 + y * 7, 2)), 5, 0.014)], d - 0.05, d + 0.004, 'z')).xf(P) for x, y, w, h, d in spots])


def dressing():
    """All of it, on the piers from z 34 to 96 (152 - 6.2 i): no two alike."""
    m = tkit.Model('east-piers')
    zs = [152 - 6.2 * i for i in range(9, 20)]                           # 96.2, 90, 83.8, 77.6, 71.4, 65.2, 59, 52.8, 46.6, 40.4, 34.2
    P = {i: pier(z) for i, z in enumerate(zs)}
    lime, wet = [], []
    for i, M in P.items():                                              # what the channel sheds: down the strip, down the wall beside it, under the impost
        r = tkit.rng(('lime', i))
        for k in range(1 + int(3 * r.random())):
            lime.append((M @ shift(0.24 * (r.random() - 0.5) * 2, 9.36, STRIP + 0.002 * k), 0.10 + 0.16 * r.random(), 0.8 + 3.4 * r.random() ** 2))
        for s in (-1, 1):
            if r.random() < 0.75:
                lime.append((M @ shift(s * (0.50 + 0.34 * r.random()), 9.58, WALL), 0.14 + 0.20 * r.random(), 0.7 + 1.5 * r.random()))
            if r.random() < 0.6:
                wet.append((M @ shift(s * (0.52 + 0.26 * r.random()), 6.25, WALL), 0.12 + 0.14 * r.random(), 0.6 + 2.2 * r.random()))
            if r.random() < 0.5:
                wet.append((flank(M, s, 6.25, 0.9 - 1.3 * r.random()), 0.16 + 0.2 * r.random(), 0.8 + 2.0 * r.random()))
    water.runs(m, 'stone-granite', wet[::2], 'wet')
    green, soft, tall = [], [], []
    for i, thick in ((0, 0.6), (2, 0.5), (4, 1.0), (5, 0.9), (6, 1.0), (8, 0.5), (10, 0.8)):      # the foot: moss on its ledges, damp above, ferns before it
        M, r = P[i], tkit.rng(('foot', i))
        for k in range(int(7 * thick)):
            a = 2.0 * (r.random() - 0.5)
            if k % 3 == 0:
                green.append((M @ shift(a, 0.342, 1.27), 0.05 + 0.07 * r.random(), 0.035 + 0.02 * r.random()))
            elif k % 3 == 1:
                green.append((M @ shift(a, -0.03, FOOT + 0.02), 0.07 + 0.09 * r.random(), 0.06 + 0.04 * r.random()))
            else:
                green.append((M @ shift(a * 0.9, 0.05 + 0.28 * r.random(), FOOT - 0.012) @ rot('x', 90), 0.06 + 0.07 * r.random(), 0.028))
        soft += [(flat(M @ shift(0.62 * s, 0.72 + 0.25 * r.random(), WALL)), 0.24, 0.16 + 0.22 * r.random()) for s in (-1, 1)]
        tall += [(M @ shift((-1.02, 0.72, 0.98)[k] + 0.1 * r.random(), -0.03, FOOT + 0.05), 0.26 + 0.20 * r.random()) for k in range(int(3.2 * thick))]
    tall += [(P[4] @ shift(0.52, 0.62, 1.16), 0.20), (P[6] @ shift(-0.60, 0.62, 1.16), 0.24), (P[10] @ shift(-0.40, 3.10, STRIP - 0.05) @ rot('x', 40), 0.20)]
    water.moss(m, green, 'piers')
    water.patches(m, 'stone-leaf-box', soft)
    new = [(0.05, 1.02, 0.60, 0.44, STRIP), (0.63, 1.30, 0.50, 0.52, WALL), (-0.62, 2.35, 0.50, 0.46, WALL)]
    blocks(m, P[3], new)                                                # z 77.6
    cramps(m, [P[3] @ shift(0.63, 1.565, WALL + 0.012) @ rot('z', 90), P[3] @ shift(0.05, 1.245, STRIP + 0.012) @ rot('z', 90)])
    blocks(m, P[9], [(-0.04, 2.60, 0.62, 0.48, STRIP)])               # z 40.4
    shrine(m, P[7])                                                   # z 52.8
    crack(m, P[6] @ shift(0.52, 0.95, WALL))                          # z 59
    nest(m, P[8] @ shift(0.60, 6.262, WALL - 0.004))                  # z 46.6
    nest_two = P[2] @ shift(-0.66, 6.262, WALL - 0.004) @ size(0.92)  # z 83.8, an old one: only where it was
    water.patches(m, 'stone-earth', [(flat(nest_two @ shift(0, -0.09, 0.004)), 0.12, 0.10)])
    notice(m, flank(P[9], -1, 1.62, 0.32), 0)                            # z 40.4, its north side, as one comes down the way
    ring = made('pier-ring', lambda: geo(join(tube([(0.060 * math.sin(TAU * k / 20), -0.066 - 0.060 * math.cos(TAU * k / 20), 0.034 + 0.004 * math.cos(TAU * k / 20)) for k in range(21)], 0.0085, 8), lathe([(0, 0), (0.030, 0), (0.026, 0.008), (0, 0.010)], 12), tube([(0, 0, 0.0), (0, 0.004, 0.036), (0, -0.018, 0.040)], 0.008, 7))))
    lay(m, 'stone-iron', ring, [P[4] @ shift(0.10, 1.25, STRIP), P[10] @ shift(-0.12, 1.32, STRIP), P[2] @ shift(0.08, 1.18, STRIP)])
    return m



def skins():
    """The name east_water.all_() calls it by."""
    return dressing()
