# What use and time have put on the forecourt: the site's own dressing, over the town's plan. Nothing here stands
# where a visitor walks (src/world/village/plan.js does not know of it): it hangs, climbs, is carved in relief, or
# is a tuft of grass. Each function gives a Model in the town's frame; export_site.py takes them all.
#
# What each is after is in the board of photographs this pass was built to: Pompeii's shop fronts and street shrines,
# Ostia's drainpipes, the Pantheon's frieze and porch, strings of lamps on a timbered front.
import math

import bpy  # noqa: F401
import numpy as np

import buildings
import civic
import flora
import layout
import parts
import props
import sculpt
import tkit
from tkit import TAU, ball, block, geo, join, lathe, move, place, prism, scatter, shift, tube, turn

FRONTS = ('row-west', 'smithy', 'counting', 'bakery', 'schola')


# -- the forecourt's own: what stands in its shops, on the money-changer's table and over its fountain's lips. The boards' generators
# build plainer ones; layout.py takes these in their place, and every other house and district keeps the boards'.

_counter, _mensa, _fountain = buildings.shop_counter, props.counting_table, civic.fountain
DYED = ('stone-cloth-red', 'stone-cloth-blue', 'stone-cloth-ochre', 'stone-cloth-green', 'stone-cloth-cream', 'stone-cloth-teal', 'stone-cloth-violet')


def turned(profile, seg=14, *more):
    """A pot: a profile turned, and whatever is fixed to it."""
    return geo(join(lathe(profile, seg), *more))


def seen(g, keep):
    """g less its triangles that a wall or the ground hides. keep(corners of each, n x 3 x 3) tells which stay."""
    skin = isinstance(g, sculpt.Skin)
    if not skin:
        i, L = 0, []
        for c in g.C:                                                   # a fan each: every face here is convex
            for k in range(1, c - 1):
                L.append((g.L[i], g.L[i + k], g.L[i + k + 1]))
            i += c
        F = np.array(L, dtype=np.int64)
    else:
        F = g.L.reshape(-1, 3)
    on = keep(g.V[F])
    used, at = np.unique(F[on], return_inverse=True)
    F = at.reshape(-1, 3)
    if skin:
        return sculpt.Skin(g.V[used], F, g.N.reshape(-1, 3, 3)[on].reshape(-1, 3), g.K.reshape(-1, 3)[on].ravel(), g.ramp, g.finish)
    return tkit.Geo(g.V[used], F.ravel(), np.full(len(F), 3, dtype=np.int64))


def fronts(P):
    """Which triangles look out from the wall at z = 0, or along it: the rest are the backs of things that hang on it."""
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    return n[:, 2] > -0.35 * np.maximum(np.linalg.norm(n, axis=1), 1e-12)


def goods(made={}):
    """{what: (material, its shape at true size, standing on y = 0)}: each is modelled once and laid many times."""
    if made:
        return made
    ear = lambda pts, r=0.010: tube(pts, r, 4, caps=False)
    loaf = []
    for r_, y in ((0.126, 0.004), (0.122, 0.040), (0.112, 0.070), (0.052, 0.096), (0.0, 0.100)):      # a loaf of eight parts, tied round its waist
        loaf.append([(r_ * (1 - 0.13 * (k % 2 == 0) * (y > 0.03)) * math.sin(TAU * k / 12), y - 0.014 * (k % 2 == 0) * (y > 0.05), r_ * (1 - 0.13 * (k % 2 == 0) * (y > 0.03)) * math.cos(TAU * k / 12)) for k in range(12)])
    fold = [(0.13, 0.004), (0.142, 0.020), (0.130, 0.036), (0.139, 0.052), (0.120, 0.068), (-0.120, 0.070), (-0.135, 0.050), (-0.130, 0.0)]
    weave = [(0.10, 0.0), (0.128, 0.030), (0.126, 0.040), (0.160, 0.095), (0.156, 0.105), (0.172, 0.140)]
    made.update({
        'jug': ('stone-clay', turned([(0.048, 0), (0.052, 0.012), (0.086, 0.070), (0.098, 0.130), (0.082, 0.195), (0.040, 0.240), (0.034, 0.290), (0.056, 0.318), (0.048, 0.320), (0.026, 0.285), (0, 0.270)], 10, ear([(0.034, 0.288, 0), (0.085, 0.300, 0), (0.112, 0.240, 0), (0.088, 0.172, 0)]))),
        'olla': ('stone-clay', turned([(0.055, 0), (0.105, 0.060), (0.120, 0.120), (0.100, 0.180), (0.072, 0.200), (0.092, 0.225), (0.080, 0.226), (0.060, 0.200), (0, 0.185)], 10)),
        'tied': ('stone-cloth-cream', turned([(0.112, 0.176), (0.100, 0.205), (0.078, 0.206), (0.094, 0.226), (0.080, 0.244), (0.030, 0.252), (0, 0.252)], 10)),
        'amphora': ('stone-clay', turned([(0.020, 0.0), (0.028, 0.050), (0.070, 0.150), (0.098, 0.300), (0.092, 0.400), (0.045, 0.470), (0.034, 0.500), (0.034, 0.590), (0.050, 0.600), (0.048, 0.628), (0.030, 0.628), (0, 0.560)], 10, *[ear([(s * 0.034, 0.585, 0), (s * 0.085, 0.575, 0), (s * 0.098, 0.500, 0), (s * 0.080, 0.420, 0)]) for s in (-1, 1)])),
        'flask': ('stone-clay', turned([(0.028, 0), (0.050, 0.050), (0.040, 0.095), (0.014, 0.120), (0.013, 0.180), (0.026, 0.192), (0, 0.186)], 10)),
        'bowl': ('stone-clay', turned([(0.040, 0), (0.042, 0.010), (0.096, 0.056), (0.100, 0.064), (0.092, 0.064), (0.040, 0.022), (0, 0.018)], 10)),
        'loaf': ('stone-bread', geo(tkit.loft(loaf, caps=False))),
        'basket': ('stone-rope', turned([*weave, (0.186, 0.150), (0.178, 0.160), (0.150, 0.110), (0, 0.090)], 12)),
        'fruit': ('stone-fruit-red', geo(lathe([(0.026, 0.0), (0.046, 0.034), (0.030, 0.070), (0, 0.066)], 8))),
        'folded': ('stone-cloth-cream', geo(prism(fold, -0.20, 0.20, 'x', 0.004))),
        'bolt': ('stone-cloth-cream', geo(turn(lathe([(0, -0.262), (0.020, -0.262), (0.022, -0.300), (0.045, -0.300), (0.048, -0.290), (0.074, -0.290), (0.078, -0.270), (0.078, 0.270), (0.074, 0.290), (0.048, 0.290), (0.045, 0.300), (0.022, 0.300), (0.020, 0.262), (0, 0.262)], 14), 'x', 90))),
        'ewer': ('stone-bronze', turned([(0.050, 0), (0.044, 0.014), (0.090, 0.090), (0.094, 0.135), (0.062, 0.190), (0.030, 0.225), (0.032, 0.280), (0.060, 0.305), (0.050, 0.306), (0.024, 0.270), (0, 0.262)], 10, ear([(0.034, 0.290, 0), (0.090, 0.330, 0), (0.118, 0.250, 0), (0.092, 0.150, 0)], 0.008))),
        'pail': ('stone-bronze', turned([(0.070, 0), (0.092, 0.150), (0.104, 0.166), (0.096, 0.168), (0.084, 0.150), (0.062, 0.030), (0, 0.030)], 10, ear([(0.092, 0.160, 0), (0.080, 0.230, 0), (0, 0.262, 0), (-0.080, 0.230, 0), (-0.092, 0.160, 0)], 0.006))),
        'dish': ('stone-bronze', turned([(0.060, 0), (0.130, 0.024), (0.136, 0.032), (0.126, 0.032), (0.058, 0.010), (0.022, 0.010), (0.014, 0.022), (0, 0.024)], 14)),
        'lamp': ('stone-clay', geo(join(lathe([(0, 0), (0.040, 0), (0.058, 0.020), (0.046, 0.036), (0.018, 0.030), (0, 0.024)], 12), tube([(0.045, 0.018, 0), (0.090, 0.024, 0)], [0.022, 0.015], 7), ear([(-0.050, 0.014, 0), (-0.085, 0.034, 0), (-0.050, 0.036, 0)], 0.006)))),
        'sack': ('stone-rope', geo(flora.rough(lathe([(0, 0), (0.17, 0), (0.215, 0.07), (0.205, 0.24), (0.165, 0.36), (0.185, 0.42), (0.200, 0.41), (0.180, 0.36), (0.158, 0.33), (0, 0.31)], 12), 0.022, 5.0, 3))),
        'grain': ('stone-cloth-ochre', geo(lathe([(0.166, 0.332), (0.110, 0.372), (0.040, 0.398), (0, 0.400)], 10))),
    })
    return made


def shop_counter(m, M, o, layer='shell', seed=0):
    """A forecourt shop's inside: a counter of masonry with storage jars sunk in it, two shelves behind it, and one trade's goods
    on all of them, some within reach of the street."""
    if m.name not in FRONTS:
        return _counter(m, M, o, layer, seed)
    u, w = o['u'], o['w']
    r = tkit.rng(('goods', seed))
    kind = buildings.STOCK[(o.get('bay', 0) + len(str(seed[0]))) % len(buildings.STOCK)]
    x0, x1, top = u - w / 2, u + w / 2, 0.985
    m.add('stone-counter', geo(join(block(x0 + 0.05, x1 - 0.9, 0, 0.92, -0.75, -0.25, bevel=0.02), block(x0 + 0.05, x0 + 0.6, 0, 0.92, -1.9, -0.75, bevel=0.02))).xf(M), layer)
    m.add('stone-counter', geo(join(block(x0 + 0.02, x1 - 0.86, 0.915, top, -0.79, -0.2, bevel=0.012), block(x0 + 0.02, x0 + 0.64, 0.915, top, -1.94, -0.79, bevel=0.012))).xf(M), layer)
    shelves = [block(x0 + 0.3, x1 - 0.3, y, y + 0.045, -2.38, -2.02, bevel=0.008) for y in (1.505, 2.055)] + [prism([(-2.5, y - 0.20), (-2.5, y), (-2.08, y)], x - 0.022, x + 0.022, 'x') for y in (1.505, 2.055) for x in (x0 + 0.55, x1 - 0.55)]
    m.add('stone-timber', geo(join(*shelves)).xf(M), layer)
    n = 3 if kind in ('oil', 'jars') else 2
    sunk = lathe([(0.152, top - 0.004), (0.168, top + 0.020), (0.158, top + 0.040), (0.128, top + 0.036), (0.112, top - 0.010), (0.120, top - 0.10), (0, top - 0.12)], 16)
    lid = join(lathe([(0, top + 0.036), (0.150, top + 0.036), (0.152, top + 0.054), (0, top + 0.060)], 16), move(ball(0.022, (0, 0, 0), 1), 0, top + 0.072, 0))
    mouths = [x0 + 0.34 + 0.50 * k for k in range(n)]
    m.add('stone-clay', scatter(geo(sunk), [np.array(M) @ shift(x, 0, -0.50) for x in mouths]), layer)
    m.add('stone-timber', geo(move(lid, mouths[n - 2], 0, -0.50)).xf(M), layer)
    at = {}

    def lay(what, x, y, z, yaw=None, size=1.0, mat=None, tilt=None):
        L = place(x, y, z, r.random() * 360 if yaw is None else yaw, size)
        at.setdefault((what, mat), []).append(np.array(M) @ (L if tilt is None else L @ tkit.rot(*tilt)))

    def heap(x, y, z, mats, size=1.0):
        """A basket heaped with fruit."""
        lay('basket', x, y, z, size=size)
        for k in range(9):
            a, d = 2.4 * k, (0.105 if k < 6 else 0.050 if k < 8 else 0.0)
            lay('fruit', x + size * d * math.sin(a), y + size * (0.105 + 0.052 * (k > 5) + 0.040 * (k > 7)), z + size * d * math.cos(a), size=size * (0.9 + 0.25 * r.random()), mat=mats[k % len(mats)], tilt=('z', 40 * (r.random() - 0.5)))

    def pile(x, y, z, high, yaw=0.0):
        """Folded lengths of cloth, one on another."""
        for k in range(high):
            lay('folded', x + 0.02 * (r.random() - 0.5), y + 0.068 * k, z + 0.02 * (r.random() - 0.5), yaw + 6 * (r.random() - 0.5), 0.94 + 0.08 * r.random(), r.choice(DYED))
    fruits = [('stone-fruit-red', 'stone-fruit-red', 'stone-fruit-gold'), ('stone-fruit-gold',), ('stone-fruit-plum', 'stone-fruit-plum', 'stone-leaf-olive'), ('stone-leaf-box', 'stone-fruit-gold')]
    for level, y in enumerate((1.55, 2.10)):
        x, k = x0 + 0.46, 0
        while x < x1 - 0.42:
            s = 0.74 + 0.50 * r.random()
            z = -2.20 + 0.09 * (r.random() - 0.5)
            if k and r.random() < 0.16:                                 # sold
                x += 0.16 + 0.14 * r.random()
            if kind == 'jars':
                what = ('jug', 'olla', 'bowl', 'jug', 'olla', 'flask')[(k + 2 * level) % 6]
                lay(what, x, y, z, size=s)
                if what == 'olla':
                    lay('tied', x, y, z, size=s)
                elif what == 'bowl':
                    [lay('bowl', x, y + 0.022 * s * j, z, size=s * 1.04) for j in range(1, 4)]
                elif what == 'flask':
                    lay('flask', x + 0.10, y, z + 0.05, size=s * 1.1)
                x += 0.11 + 0.16 * s
            elif kind == 'loaves':
                if (k + level) % 4 == 3:
                    lay('basket', x + 0.05, y, z, size=1.05)
                    [lay('loaf', x + 0.05 + 0.05 * (j - 1), y + 0.09 + 0.045 * j, z + 0.02 * j, size=0.92, tilt=('x', 24 - 14 * j)) for j in range(3)]
                    x += 0.44
                else:
                    [lay('loaf', x + 0.015 * j, y + 0.092 * j, z, size=0.96 + 0.1 * r.random()) for j in range(1 + int(2.6 * r.random()))]
                    x += 0.29
            elif kind == 'cloth':
                if (k + level) % 3 == 2:
                    [lay('bolt', x + dx, y + 0.079 + dy, z, 3 * (r.random() - 0.5), 0.62, r.choice(DYED)) for dx, dy in ((0, -0.03), (0.10, -0.03), (0.05, 0.055))]
                    x += 0.36
                else:
                    pile(x + 0.10, y, z, 2 + int(3 * r.random()))
                    x += 0.47
            elif kind == 'bronze':
                what = r.choice(('ewer', 'ewer', 'dish', 'pail'))
                if what == 'dish':                                      # a stack of them, or two leaning on the wall, one before the other
                    if r.random() < 0.5:
                        [lay(what, x + 0.03, y + 0.016 * j, z, size=0.98 - 0.03 * j) for j in range(4)]
                    else:
                        [lay(what, x + 0.02 + 0.10 * j, y + 0.128 - 0.02 * j, -2.315 + 0.045 * j, 0, 1.0 - 0.16 * j, tilt=('x', 72 - 4 * j)) for j in range(2)]
                    x += 0.33
                else:
                    lay(what, x, y, z, size=s)
                    x += 0.13 + 0.15 * s
            elif kind == 'fruit':
                heap(x + 0.05, y, z, fruits[(k + 2 * level) % 4], 0.94)
                x += 0.42
            else:
                lay('flask' if level else 'amphora', x, y, z + (0.0 if level else 0.02), size=1.25 if level else 0.74 + 0.06 * r.random())
                x += 0.15 if level else 0.205
            k += 1
    # on the counter, the near end toward the street
    a = mouths[-1] + 0.34
    if kind == 'jars':
        lay('jug', a, top, -0.40, 200, 0.95)
        [lay('bowl', a + 0.24, top + 0.02 * j, -0.52) for j in range(5)]
        lay('jug', x0 + 0.33, top, -1.10, size=1.15)
        lay('olla', x0 + 0.30, top, -1.45, size=1.2)
        lay('tied', x0 + 0.30, top, -1.45, size=1.2)
    elif kind == 'loaves':
        [lay('loaf', a + 0.02 + 0.27 * (j % 2), top + 0.092 * (j // 4), -0.38 - 0.26 * (j % 4 // 2), size=1.0) for j in range(6)]
        [lay('loaf', x0 + 0.33 + 0.02 * (j % 2), top + 0.092 * (j // 3), -1.0 - 0.27 * (j % 3), size=1.02) for j in range(5)]
    elif kind == 'cloth':
        pile(a + 0.16, top, -0.48, 3, 4)
        pile(x0 + 0.33, top, -1.10, 4, 88)
        [lay('bolt', x0 + 0.24 + 0.16 * j, top + 0.078, -1.62, 2, 0.95, DYED[(2 * j + 5) % 7]) for j in range(2)]
    elif kind == 'bronze':
        lay('ewer', a, top, -0.42, 150)
        lay('dish', a + 0.26, top, -0.48, 0)
        lay('pail', x0 + 0.33, top, -1.15, size=1.1)
        lay('ewer', x0 + 0.33, top, -1.5, 60, 1.1)
    elif kind == 'fruit':
        heap(a + 0.06, top, -0.48, fruits[0])
        heap(x0 + 0.33, top, -1.08, fruits[1])
        heap(x0 + 0.33, top, -1.50, fruits[2])
    else:
        [lay('lamp', a + 0.14 * (j % 2), top, -0.36 - 0.14 * (j // 2), 100 + 30 * j) for j in range(4)]
        lay('flask', x0 + 0.26, top, -1.0, size=1.2)
        lay('jug', x0 + 0.36, top, -1.3, size=1.1)
    # and on the floor by the passage, what is sold by weight
    if kind in ('oil', 'jars'):
        [lay('amphora', x1 - 0.12 - 0.03 * j, 0.03, -1.05 - 0.27 * j, 90, 1.30, tilt=('z', -9)) for j in range(4)]
    else:
        for j in range(2):
            lay('sack', x1 - 0.22, 0.03, -1.10 - 0.46 * j, 50 * j, 1.0)
            lay('grain', x1 - 0.22, 0.03, -1.10 - 0.46 * j, 50 * j, 1.0, ('stone-cloth-ochre', 'stone-bread')[j])
    made = goods()
    for (what, mat), mats in at.items():
        m.add(mat or made[what][0], scatter(made[what][1], mats), layer)
    return None


def counting_table():
    """The money-changer's table with struck coins on it: round, one by one, and none quite over the one below."""
    m = _mensa()
    coin = geo(lathe([(0.038, 0), (0.038, 0.0078), (0, 0.0098)], 14))
    r, lean, stacks = tkit.rng('coins'), tkit.rng('stacks'), []
    for i in range(6):
        for k in range(3):
            for j in range(2 + int(r.random() * 7)):
                stacks.append(place(-0.7 + 0.11 * i + 0.004 * (lean.random() - 0.5), 0.868 + 0.0098 * j, -0.2 + 0.11 * k + 0.004 * (lean.random() - 0.5), lean.random() * 360, (0.80, 1.0, 0.80)))
    for x, z in ((-0.02, 0.05), (0.03, 0.16), (-0.05, 0.20), (0.02, -0.03), (-0.62, 0.18), (-0.50, 0.23), (-0.33, 0.19)):      # and a few counted out
        stacks.append(place(x, 0.868, z, lean.random() * 360, (0.80, 1.0, 0.80)))
    m.parts[('shell', 'stone-gold')] = [scatter(coin, stacks)]
    heap = [M @ np.diag([0.70, 0.80, 0.70, 1.0]) for g in m.parts[('night', 'stone-gold')] if isinstance(g, tkit.Scattered) for M in g.mats]
    for M in heap[:]:                                                   # as many again, slid down between them
        if lean.random() < 0.55:
            heap.append(shift(0.05 * (lean.random() - 0.5), -0.004 if M[1, 3] < 0.2 else -0.012, 0.05 * (lean.random() - 0.5)) @ M @ tkit.rot('y', 360 * lean.random()) @ tkit.rot('x', 16 * (lean.random() - 0.5)))
    m.parts[('night', 'stone-gold')] = [scatter(coin, heap), *[g for g in m.parts[('night', 'stone-gold')] if not isinstance(g, tkit.Scattered)]]
    return m


def fountain():
    """The fountain without its water, which is basin()'s, and with its wall standing square on the step: its foot was cut under, a black gap."""
    m = _fountain()
    m.parts.pop(('shell', 'lit-fall'))
    edge = [(0, -0.09), (0.05, -0.02), (0.045, 0.05), (0, 0.10), (-0.045, 0.05), (-0.05, -0.02)]      # the bronze cone's scales, raised to a ridge and with no backs: ninety-nine of them
    V = np.array([(x, y, -0.012) for x, y in edge] + [(x * 0.72, y * 0.80, 0.024) for x, y in edge] + [(0, 0.012, 0.034)], dtype=np.float64)
    scale = tkit.Geo(V, np.array([i for k in range(6) for i in (k, (k + 1) % 6, 6 + (k + 1) % 6, k, 6 + (k + 1) % 6, 6 + k, 6 + k, 6 + (k + 1) % 6, 12)], dtype=np.int64), np.full(18, 3, dtype=np.int64))
    m.parts[('shell', 'stone-bronze')] = [scatter(scale, g.mats) if isinstance(g, tkit.Scattered) else g for g in m.parts[('shell', 'stone-bronze')]]
    for g in m.parts[('shell', 'stone-marble')]:
        away = np.hypot(g.V[:, 0], g.V[:, 2])
        low = (np.abs(g.V[:, 1] - 0.34) < 1e-4) & (away > 3.6)
        g.V[low, 0] *= 1 + 0.075 / away[low]
        g.V[low, 2] *= 1 + 0.075 / away[low]
    return m


buildings.shop_counter, props.counting_table, civic.fountain = shop_counter, counting_table, fountain


def front_of(name):
    """(facade frame, width, bays): u from the front's left end as one faces it, y up, w out of the wall."""
    w, d, cx, cz, yaw, bays, _ = layout.HOUSES[name]
    return place(cx, 0, cz, yaw) @ shift(-w / 2, 0, d / 2), w, bays


def shops(m, name):
    """What hangs in a shop's arch, and its lamp after hours."""
    F, w, bays = front_of(name)
    bw = w / len(bays)
    r = tkit.rng(('shop', name))
    ham = geo(lathe([(0, -0.52), (0.07, -0.5), (0.115, -0.38), (0.09, -0.22), (0.035, -0.1), (0.02, 0.0), (0, 0.0)], 12))
    string = geo(join(*[move(lathe([(0, -0.036), (0.030, -0.022), (0.032, 0.006), (0, 0.044)], 8), 0.030 * math.sin(k * 2.2), -0.05 - 0.04 * k, 0.030 * math.cos(k * 2.2)) for k in range(10)]))
    hams, strings, herbs, pans, baskets = [], [], [], [], []
    pan = geo(join(lathe([(0, -0.1), (0.1, -0.1), (0.14, -0.05), (0.145, -0.045), (0.1, -0.085), (0, -0.085)], 14), tube([(0.14, -0.05, 0), (0.05, 0.12, 0), (0, 0.18, 0)], 0.009, 4), tube([(-0.14, -0.05, 0), (-0.05, 0.12, 0), (0, 0.18, 0)], 0.009, 4)))
    basket = geo(join(lathe([(0, -0.34), (0.1, -0.34), (0.14, -0.18), (0.15, -0.17), (0.125, -0.18), (0, -0.3)], 12), tube([(-0.14, -0.18, 0), (-0.08, -0.04, 0), (0, 0, 0), (0.08, -0.04, 0), (0.14, -0.18, 0)], 0.009, 4)))
    for i, bay in enumerate(bays):
        if bay['kind'] != 'arch':
            continue
        u, ow = bw * (i + 0.5), bay.get('w', min(bw - 1.1, 3.0))
        top = bay.get('spring', 2.15) + ow / 2
        shop = bay.get('shop', True)
        y = top - 0.42
        m.add('stone-timber-dark', geo(tube([(u - ow * 0.36, y, -0.62), (u + ow * 0.36, y, -0.62)], 0.025, 5)).xf(F))
        for k in range(6 if shop else 3):
            x = u - ow * 0.3 + ow * 0.6 * (k + 0.3 * r.random()) / (5 if shop else 2)
            hung = {'jars': (strings, herbs), 'loaves': (herbs, baskets), 'cloth': (), 'bronze': (pans,), 'fruit': (baskets, strings), 'oil': (hams, strings)}[buildings.STOCK[(i + len(name)) % 6]] if shop else (hams, strings)
            if hung:
                hung[k % len(hung)].append(F @ place(x, y - 0.02, -0.62, r.random() * 360, 0.8 + 0.4 * r.random()))
            elif k % 2 == 0:                                                # a draper hangs his cloth
                fold = [(x - 0.2 + 0.4 * j / 10, -0.62 + 0.03 * (j % 2)) for j in range(11)]
                m.add(r.choice(('stone-cloth-red', 'stone-cloth-ochre', 'stone-cloth-blue', 'stone-cloth-teal')), geo(prism(fold + [(a, b - 0.012) for a, b in reversed(fold)], y - 0.75 - 0.3 * r.random(), y, 'y')).xf(F))
        m.light((F @ np.array([u, 1.75, -1.25, 1.0]))[:3], 'lit-window', 60.0, 0.1, 'night')
        m.light((F @ np.array([u, 1.75, -1.25, 1.0]))[:3], 'lit-window', 60.0, 0.1, 'day')
        lamp = lathe([(0, 0), (0.05, 0), (0.085, 0.03), (0.06, 0.06), (0, 0.06)], 8)
        m.add('stone-clay', geo(move(lamp, u + ow * 0.2, 0.98, -0.5)).xf(F))
        m.add('lit-fire', geo(tkit.cone(0.022, 0.09, (u + ow * 0.2 + 0.07, 1.03, -0.5), 5)).xf(F), 'night')
        if not shop:                                                    # a workroom: sacks and a bench at the back
            m.add('stone-timber', geo(join(block(u - ow / 2 + 0.1, u + ow / 2 - 1.3, 0.8, 0.88, -2.5, -1.95, bevel=0.01), *[block(x - 0.05, x + 0.05, 0, 0.8, -2.3, -2.15, bevel=0) for x in (u - ow / 2 + 0.25, u + ow / 2 - 1.5)])).xf(F))
            sack = lathe([(0, 0), (0.24, 0.0), (0.31, 0.12), (0.29, 0.34), (0.17, 0.5), (0.06, 0.56), (0.075, 0.6), (0.13, 0.68), (0, 0.64)], 20)
            flora.rough(sack, 0.035, 4.0, i)
            sack = geo(sack)
            m.add('stone-rope', [sack.at(u - ow / 2 + 0.42 + 0.56 * k, 0, -1.45 + 0.25 * k, 70 * k, 1 - 0.12 * k).xf(F) for k in range(2)])
            wall = lambda x, y, z=-2.555: (u - ow / 2 + x, y, z)
            if name == 'smithy':                                        # tongs, hammers and blades on the wall, bars on the bench
                iron = [tube([wall(0.25 + 0.16 * k, 2.0), wall(0.25 + 0.16 * k + 0.02 * (-1) ** k, 1.2 + 0.1 * (k % 3))], 0.014, 5) for k in range(12)]
                iron += [block(*(v for p, d in zip(wall(0.25 + 0.16 * k, 1.98 - 0.72 * (k % 3 == 1)), (0.055, 0.035, 0.03)) for v in (p - d, p + d)), bevel=0.006) for k in range(0, 12, 2)]
                iron += [block(u - ow / 2 + 0.35 + 0.11 * k, u - ow / 2 + 0.42 + 0.11 * k, 0.88, 0.93, -2.4, -2.0, bevel=0.006) for k in range(6)]
                m.add('stone-iron', geo(join(*iron, block(u - ow / 2 + 0.15, u + ow / 2 - 0.9, 1.98, 2.02, -2.60, -2.565, bevel=0))).xf(F))
                m.add('stone-timber-dark', geo(join(*[move(b, u - ow / 2 + 1.75, 0, -1.9) for b in props.barrel_shape(0.8, 0.28)[:1]])).xf(F))
                made = goods()
                for what, spots in (('pail', ((0.45, 0.88, -2.15), (0.72, 0.88, -2.30), (2.30, 0.03, -1.35))), ('dish', ((1.05, 0.90, -2.20), (1.32, 0.90, -2.25))), ('ewer', ((1.62, 0.88, -2.22),)), ('basket', ((2.62, 0.03, -1.70), (2.55, 0.03, -1.05)))):
                    m.add(made[what][0], scatter(made[what][1], [F @ place(u - ow / 2 + x, y, z, 70 * x, 1.25 if what == 'basket' else 1.15) for x, y, z in spots]))
                m.add('stone-fur-black', scatter(made['fruit'][1], [F @ place(u - ow / 2 + x + 0.10 * math.sin(2.4 * k), 0.17 + 0.05 * (k > 5), z + 0.10 * math.cos(2.4 * k), 50 * k, 1.5) for x, z in ((2.62, -1.70), (2.55, -1.05)) for k in range(8)]))
            elif name == 'counting':                                    # scrolls in their pigeonholes, a chest under them
                rack = [block(u - ow / 2 + 0.3, u - ow / 2 + 1.75, y, y + 0.03, -2.6, -2.25, bevel=0) for y in (0.95, 1.25, 1.55, 1.85, 2.15)] + [block(u - ow / 2 + 0.3 + 0.29 * k, u - ow / 2 + 0.32 + 0.29 * k, 0.95, 2.18, -2.6, -2.25, bevel=0) for k in range(6)]
                m.add('stone-timber', geo(join(*rack)).xf(F))
                rolls = [place(u - ow / 2 + 0.38 + 0.29 * (k % 5) + 0.09 * j, 1.02 + 0.3 * (k // 5) + 0.055 * (j % 2), -2.42 + 0.06 * r.random()) for k in range(20) for j in range(3) if r.random() < 0.8]
                m.add('stone-cloth-cream', scatter(geo(turn(tkit.cylinder(0.034, 0.36, (0, 0, 0), 8), 'x', 90)), rolls))
            else:
                m.add('stone-clay', [geo(move(props.amphora_shape(0.62), u - ow / 2 + 0.4 + 0.34 * k, 0.88, -2.25)).xf(F) for k in range(3)])
    for mat, g, at in (('stone-cloth-brown', ham, hams), ('stone-rope', string, strings), ('stone-bronze', pan, pans), ('stone-rope', basket, baskets)):
        if at:
            m.add(mat, scatter(g, at))
    if herbs:                                                       # bunches of herbs, heads down
        m.add('stone-sprig-olive', scatter(flora.card(), [H @ tkit.rot('x', 180 + 12 * math.sin(5 * j)) @ np.diag([0.42, 0.42, 0.42, 1.0]) @ tkit.rot('y', 60 * j) for H in herbs for j in range(3)]))


def drains(m, name):
    """Terracotta drainpipes down a front, in socketed lengths, held by iron straps."""
    F, w, bays = front_of(name)
    ground, bw = 4.3, w / len(bays)
    length = geo(lathe([(0.058, 0), (0.052, 0.62), (0.078, 0.62), (0.078, 0.72), (0.058, 0.72)], 8))
    strap = geo(block(-0.1, 0.1, 0, 0.035, 0.0, 0.17, bevel=0))
    at = [0.42, w - 0.42] + ([bw * 2, bw * 4] if len(bays) > 4 and name != 'schola' else [])
    m.add('stone-clay', scatter(length, [F @ place(u, 0.42 + 0.72 * k, 0.1) for u in at for k in range(int((ground - 0.5) / 0.72))]))
    m.add('stone-iron', scatter(strap, [F @ place(u, y, 0) for u in at for y in (1.2, 2.6, 3.7)]))


def street_shrine(m, name, u, y=1.75):
    """A painted niche to the street's own gods: a little temple front, two painted figures' worth of colour, a lamp on its sill."""
    F, _, _ = front_of(name)
    G = F @ shift(u, y, 0)
    m.add('stone-marble', geo(join(block(-0.46, 0.46, -0.1, 0, -0.02, 0.2, bevel=0.012), block(-0.4, -0.29, 0, 0.78, -0.02, 0.1, bevel=0.01), block(0.29, 0.4, 0, 0.78, -0.02, 0.1, bevel=0.01),
                                   block(-0.45, 0.45, 0.78, 0.88, -0.02, 0.14, bevel=0.01), prism([(-0.5, 0.88), (0.5, 0.88), (0, 1.14)], -0.02, 0.15, 'z', 0.01))).xf(G))
    m.add('stone-cloth-ochre', geo(block(-0.29, 0.29, 0, 0.78, -0.01, 0.015, bevel=0)).xf(G))
    m.add('stone-cloth-red', geo(join(block(-0.2, -0.09, 0.1, 0.5, 0.01, 0.025, bevel=0), block(0.09, 0.2, 0.1, 0.5, 0.01, 0.025, bevel=0), block(-0.29, 0.29, 0.62, 0.66, 0.01, 0.022, bevel=0))).xf(G))
    m.add('stone-leaf-box', geo(tube([(-0.26, 0.72, 0.03), (-0.12, 0.64, 0.05), (0, 0.7, 0.05), (0.12, 0.64, 0.05), (0.26, 0.72, 0.03)], 0.02, 4)).xf(G))
    m.add('stone-clay', geo(move(lathe([(0, 0), (0.05, 0), (0.08, 0.03), (0.05, 0.06), (0, 0.06)], 8), 0, 0, 0.12)).xf(G))
    m.add('lit-fire', geo(tkit.cone(0.02, 0.08, (0.05, 0.05, 0.12), 5)).xf(G), 'night')


def ivy(m, name, u0, u1, height, count, seed, mat='stone-leaf-box', lean=0.0):
    """A climber on a front between u0 and u1: a stem that forks, and leaves thickest along it."""
    F, _, _ = front_of(name)
    r = tkit.rng(('ivy', name, seed))
    stems = []
    for k in range(4):
        x, pts = u0 + (u1 - u0) * (0.2 + 0.2 * k), []
        for j in range(8):
            t = j / 7
            pts.append((x + lean * t + 0.22 * math.sin(4.0 * t + 1.7 * k) + (k - 1.5) * (u1 - u0) * 0.2 * t, height * t * (0.72 + 0.09 * k), 0.05))
        stems.append(pts)
        m.add('stone-bark', geo(tube(pts, [0.035 * (1 - 0.8 * i / 7) for i in range(8)], 5)).xf(F))
    mats = []
    for _ in range(int(count * 0.78)):
        pts = stems[int(r.random() * 4)]
        t = r.random() ** 0.62 * 6.99
        i = int(t)
        a, b = np.array(pts[i]), np.array(pts[i + 1])
        p = a + (b - a) * (t - i) + np.array([r.gauss(0, 0.17 + 0.03 * t), r.gauss(0, 0.13), 0.03 + 0.09 * r.random()])
        if p[1] > 0.1:
            mats.append(F @ flora.outward(p, (r.gauss(0, 0.5), -0.25 + r.gauss(0, 0.5), 1.0), 0.135 + 0.10 * r.random(), r.random() * TAU))
    m.add(mat, scatter(flora.spray(3, 0.42, 1.2, 'ivy'), mats))


def sill_pots(m, name, ys, seed):
    """Pots on some of a Roman front's window sills."""
    F, w, bays = front_of(name)
    r = tkit.rng(('sills', name, seed))
    pot = geo(lathe([(0, 0), (0.07, 0), (0.1, 0.14), (0.11, 0.17), (0.085, 0.17), (0, 0.13)], 9))
    pots, leaves = [], []
    for i in range(len(bays)):
        for s in (-0.28, 0.02, 0.3):
            if r.random() < 0.45:
                p = F @ place(w * (i + 0.5) / len(bays) + s, ys, 0.02, r.random() * 360, 0.85 + 0.3 * r.random())
                pots.append(p)
                leaves += [p @ place(0, 0.13, 0, 120 * k, 0.24) for k in range(3)]
    if pots:
        m.add('stone-clay', scatter(pot, pots), 'day')
        m.add('stone-leaf-box', scatter(flora.spray(4, 0.36, 1.2, 'ivy'), leaves), 'day')


def lamp_string(m, a, b, sag, count):
    """A rope of small lamps between two points: they glow and light nothing (the lanterns do that)."""
    a, b = np.array(a), np.array(b)

    def at(t):
        return a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0])
    m.add('stone-rope', tube([tuple(at(i / 12)) for i in range(13)], 0.011, 3), 'night')
    bulb = geo(lathe([(0, -0.07), (0.022, -0.06), (0.03, -0.038), (0.014, 0.0), (0, 0.004)], 7))
    m.add('lit-lamp', scatter(bulb, [shift(*(at((i + 0.5) / count) - np.array([0, 0.02, 0]))) for i in range(count)]), 'night')


def strings(m, name, y=3.95, out=0.62):
    """Lamps strung bay to bay under a jetty."""
    F, w, bays = front_of(name)
    n = len(bays)
    for i in range(n):
        p, q = F @ np.array([w * i / n + 0.12, y, out, 1.0]), F @ np.array([w * (i + 1) / n - 0.12, y, out, 1.0])
        lamp_string(m, p[:3], q[:3], 0.34, max(6, int(w / n / 0.42)))
        for e in (w * i / n + 0.12, w * (i + 1) / n - 0.12):            # each end on a hook under the jetty
            m.add('stone-iron', geo(tube([(e, y - 0.02, out), (e, y + 0.42, out)], 0.012, 4)).xf(F), 'night')


def porch():
    """The portico's carving: swags and rosettes along the frieze, and a relief of a hero in a frame on the wall each side of the door."""
    m = tkit.Model('detail-porch')
    base, px = 0.45 + 9.6, 12.0
    swag = geo(join(tube([(-0.62, 0.2, 0.03), (-0.36, 0.02, 0.08), (0, -0.07, 0.1), (0.36, 0.02, 0.08), (0.62, 0.2, 0.03)], [0.035, 0.07, 0.09, 0.07, 0.035], 6),
                    tube([(-0.62, 0.2, 0.03), (-0.66, -0.12, 0.03)], [0.03, 0.045], 5)))
    rose = geo(join(turn(lathe([(0, 0), (0.17, 0), (0.15, 0.05), (0.07, 0.03), (0.05, 0.09), (0, 0.1)], 12), 'x', 90)))
    rose = seen(rose, lambda P: P[:, :, 2].max(axis=1) > 0.001)
    swag = seen(swag, fronts)
    y, zf = base + 1.42, 30.8
    n = 15
    xs = [-px + 1.2 + (2 * px - 2.4) * i / n for i in range(n + 1)]
    m.add('stone-marble', scatter(swag, [place(x + (px - 1.2) / n, y, zf) for x in xs[:-1]]))
    m.add('stone-bronze', scatter(rose, [place(x, y + 0.2, zf) for x in xs]))
    for s in (-1, 1):
        side = [place(s * (px - 0.45), y, 19.8 + 1.45 * k, 90 * s) for k in range(8)]
        m.add('stone-marble', scatter(swag, side))
        m.add('stone-bronze', scatter(rose, [M @ shift(0.725, 0.2, 0) for M in side]))
    mod = seen(geo(block(-0.09, 0.09, -0.12, 0.03, 0, 0.38, bevel=0)), lambda P: (P[:, :, 2].max(axis=1) > 0.001) & (P[:, :, 1].min(axis=1) < 0.029))
    m.add('stone-marble', scatter(mod, [place(-px + 0.7 + (2 * px - 1.4) * i / 34, base + 2.37, 30.95) for i in range(35)]))
    for s in (-1, 1):
        G = place(s * 7.7, 0.45, 19.0)
        m.add('stone-marble', geo(join(block(-1.05, 1.05, 0.85, 1.05, 0, 0.24, bevel=0.02), block(-0.95, -0.72, 1.05, 4.1, 0, 0.17, bevel=0.02), block(0.72, 0.95, 1.05, 4.1, 0, 0.17, bevel=0.02),
                                       block(-1.05, 1.05, 4.1, 4.36, 0, 0.22, bevel=0.02), prism([(-1.12, 4.36), (1.12, 4.36), (0, 4.95)], 0, 0.24, 'z', 0.02))).xf(G))
        m.add('stone-dado', geo(block(-0.72, 0.72, 1.05, 4.1, 0, 0.03, bevel=0)).xf(G))
        body = join(tube([(0, 1.12, 0.03), (0.03, 1.9, 0.05), (0, 2.5, 0.06), (0, 2.95, 0.05), (0, 3.12, 0.05)], [0.34, 0.27, 0.27, 0.32, 0.12], 12), ball(0.15, (0, 3.36, 0.09), 2, (0.86, 1.15, 0.95)), ball(0.165, (0, 3.43, 0.045), 1, (1.0, 0.95, 1.0)), ball(0.085, (0, 3.24, 0.165), 1, (0.95, 1.15, 0.8)), block(-0.02, 0.02, 3.33, 3.42, 0.2, 0.262, bevel=0.008), block(-0.075, 0.075, 3.42, 3.445, 0.19, 0.235, bevel=0.008),
                    tube([(-0.3, 2.95, 0.07), (-0.44, 2.5, 0.12), (-0.3, 2.12, 0.2)], [0.09, 0.075, 0.055], 7), tube([(0.3, 2.95, 0.07), (0.5, 2.75, 0.12), (0.52, 3.25, 0.12)], [0.09, 0.075, 0.055], 7),
                    *[tube([(0.27 - 0.03 * k, 2.98 - 0.02 * k, 0.17 + 0.02 * k), (0.08 - 0.05 * k, 2.55 - 0.07 * k, 0.33), (-0.26, 2.24 - 0.10 * k, 0.24)], 0.028, 5) for k in range(4)],             # the cloak, over one shoulder and round to the other hip
                    *[tube([(-0.24 + 0.08 * k, 2.1 - 0.03 * (k % 3), 0.27 - 0.012 * (k - 3) ** 2), (-0.27 + 0.09 * k, 1.6, 0.31 - 0.014 * (k - 3) ** 2), (-0.32 + 0.107 * k, 1.13, 0.33 - 0.016 * (k - 3) ** 2)], [0.02, 0.03, 0.036], 5) for k in range(7)])
        m.add('stone-marble', seen(geo(body), fronts).xf(G))
        m.add('stone-bronze', geo(tube([(0.52, 1.15, 0.16), (0.52, 3.95, 0.16)], 0.02, 6)).xf(G))
    for s in (-1, 1):                                                   # a bronze lamp on chains between the inner columns
        G = place(s * 3.1, 0.45 + 5.2, 23.6)
        m.add('stone-bronze', geo(join(lathe([(0, 0.0), (0.1, 0.0), (0.34, 0.1), (0.42, 0.2), (0.38, 0.22), (0.12, 0.12), (0, 0.12)], 14), tube([(0, 0.12, 0), (0, 4.0, 0)], 0.018, 4),
                                        *[tube([(0.38 * math.sin(a), 0.2, 0.38 * math.cos(a)), (0, 1.0, 0)], 0.01, 3) for a in (0, TAU / 3, 2 * TAU / 3)])).xf(G))
        m.add('lit-lamp', scatter(geo(lathe([(0, 0), (0.026, 0.02), (0.022, 0.06), (0, 0.12)], 6)), [G @ place(0.38 * math.sin(TAU * k / 6 + 0.5), 0.2, 0.38 * math.cos(TAU * k / 6 + 0.5)) for k in range(6)]), 'night')
        m.light((G @ np.array([0, 0.1, 0, 1.0]))[:3], 'lit-lamp', 143.0, 0.2, 'night')
    return m


def lion():
    """A lion's mask as a Roman fountain wears it: a heavy brow drawn together over deep eyes, a broad nose, full lips
    round an open mouth the water leaves, and a mane of flame-shaped locks in two rows, combed back. It looks toward +z off
    a wall at z = 0, 0.47 m high. Its forms are cut large: it is seen from two metres, and from above."""
    ell, path, both, carve, blend = sculpt.ell, sculpt.path, sculpt.both, sculpt.carve, sculpt.blend
    face = blend(0.05, ell((0, 0.030, 0.050), (0.138, 0.142, 0.092)),                                              # the skull
                 both(ell((0.082, -0.030, 0.088), (0.052, 0.062, 0.054))),                                         # cheeks
                 ell((0, -0.140, 0.108), (0.060, 0.040, 0.062)))                                                   # the jaw
    face = blend(0.020, face,
                 both(path([(0.016, 0.088, 0.156), (0.054, 0.100, 0.166), (0.104, 0.072, 0.124)], [0.022, 0.029, 0.017])),      # brows
                 path([(0, 0.088, 0.132), (0, 0.040, 0.168), (0, 0.000, 0.212)], [0.026, 0.029, 0.034]),            # the bridge of the nose
                 both(ell((0.043, -0.044, 0.180), (0.049, 0.036, 0.052), (0, 14, -16))))                          # the lips' two cushions
    face = blend(0.008, face, ell((0, -0.004, 0.234), (0.044, 0.023, 0.020)), both(ell((0.034, -0.010, 0.220), (0.019, 0.016, 0.020))))      # the nose's tip and wings
    face = carve(face, both(ell((0.062, 0.043, 0.168), (0.040, 0.026, 0.034), (0, 0, -14))), 0.010)                  # sockets
    face = blend(0.003, face, both(ell((0.060, 0.041, 0.130), (0.028, 0.0205, 0.023))),                            # eyes, and their lids
                 both(path([(0.030, 0.032, 0.146), (0.046, 0.060, 0.156), (0.070, 0.062, 0.150), (0.093, 0.038, 0.124)], [0.0055, 0.0085, 0.0085, 0.005])),
                 both(path([(0.033, 0.029, 0.146), (0.057, 0.018, 0.150), (0.088, 0.033, 0.126)], [0.0045, 0.0065, 0.0045])))
    face = carve(face, both(ell((0.056, 0.041, 0.156), (0.0095, 0.0095, 0.014))), 0.002)                            # drilled pupils
    face = carve(face, both(ell((0.021, -0.016, 0.246), (0.0105, 0.0080, 0.020), (0, 0, 24))), 0.003)               # nostrils
    face = carve(face, path([(0, -0.028, 0.242), (0, -0.070, 0.226)], [0.0060, 0.0080]), 0.006)                     # the cleft of the lip
    face = carve(face, path([(0, 0.128, 0.166), (0, 0.086, 0.178)], [0.009, 0.0065]), 0.014)                        # the frown
    face = carve(face, blend(0.012, ell((0, -0.098, 0.190), (0.052, 0.026, 0.085)), both(path([(0.036, -0.092, 0.186), (0.074, -0.112, 0.136)], [0.016, 0.008]))), 0.006)      # the mouth
    face = blend(0.006, face, path([(-0.052, -0.122, 0.142), (0, -0.133, 0.174), (0.052, -0.122, 0.142)], [0.010, 0.015, 0.010]))      # its lower lip
    face = face.through(np.diag([1.13, 1.13, 1.13, 1.0]))
    ears = both(carve(ell((0.142, 0.146, 0.072), (0.040, 0.042, 0.028), (0, 18, -28)), ell((0.142, 0.143, 0.100), (0.024, 0.027, 0.022), (0, 18, -28)), 0.006))
    r = tkit.rng('lion')
    locks = []
    for row, (n, r0, r1, z0, z1, thick) in enumerate(((17, 0.152, 0.212, 0.070, 0.050, 0.0235), (19, 0.176, 0.244, 0.026, 0.008, 0.0260))):
        for k in range(n):
            a = TAU * (k + 0.5 * (row % 2)) / n
            s = 1.0 if math.sin(a) >= 0 else -1.0                      # combed away from the parting, either side, and down
            long = 0.92 + 0.16 * r.random() + 0.10 * max(0.0, -math.cos(a))
            line = []
            for j in range(6):
                u = j / 5
                b = a + s * (0.34 * u * u - 0.12 * math.sin(math.pi * u)) * (0.4 + 0.6 * abs(math.sin(a)))
                q = r0 + (r1 - r0) * u * long
                line.append((q * math.sin(b) * 0.98, 0.004 + q * math.cos(b), z0 + (z1 - z0) * u + 0.022 * math.sin(math.pi * u)))
            locks.append(path(line, [thick * k_ for k_ in (0.70, 0.95, 1.0, 0.82, 0.52, 0.14)]))
    mane = blend(0.0035, *locks)                                        # a sharp valley between lock and lock
    head = blend(0.006, blend(0.012, face, ears), mane, ell((0, 0.0, 0.0), (0.205, 0.210, 0.045)))
    head = sculpt.within(head, sculpt.slab((-0.4, -0.4, -0.02), (0.4, 0.4, 0.4)))
    return seen(sculpt.mould(head, 0.0060, 8600, eps=0.0045), lambda P: P[:, :, 2].max(axis=1) > -0.012)      # its back is inside the wall


def basin():
    """The fountain's masks: a lion's head on each face of the basin, spouting."""
    m = tkit.Model('detail-basin')
    d = 3.55 * math.cos(TAU / 16) + 0.12
    at = [place(0, 0, 55.0, 360.0 * k / 8) @ shift(0, 0.765, d + 0.020) @ np.diag([0.90, 0.90, 0.90, 1.0]) for k in range(8)]
    m.add('stone-marble', scatter(lion(), [place(0, 0, 55.0, 360.0 * k / 8) @ shift(0, 0.76, d) for k in range(8)]))
    # What each spouts: one rope of water, thrown out and falling faster as it goes, drawn thin by its own fall.
    rope, n = [], 12
    for k in range(n + 1):
        t = k / n
        rope.append((0.004 * math.sin(7 * t), -0.105 - 0.365 * t * t, 0.172 + 0.36 * t))
    m.add('lit-spray', scatter(geo(tube(rope, [0.0165 * (1 + 1.36 * math.sqrt(k / n)) ** -0.5 * (1 + 0.10 * math.sin(9.0 * k / n)) for k in range(n + 1)], 6, caps=False)), at))
    # Over the bowls' lips: sheets that part into threads as they drop, in a curve, broad ones and narrow, bunched and with gaps.
    drop = [(-0.55, 1.004)] + [(math.sqrt(1 - y), y) for y in (1.0, 0.97, 0.88, 0.72, 0.50, 0.25, 0.0)]
    V = [(x, y, z) for z, y in drop for x in (-0.5, 0.5)]
    L = [i for k in range(len(drop) - 1) for i in (2 * k, 2 * k + 2, 2 * k + 3, 2 * k, 2 * k + 3, 2 * k + 1)]
    ribbon = tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))
    r = tkit.rng('falls-site')
    falls, drops = [], [M @ place(0, -0.47, 0.532, 40 * k) @ np.diag([0.34, 0.20, 0.34, 1.0]) for M in at for k in range(2)]
    for rr, y0, y1, n in ((2.088, 3.128, 0.98, 21), (1.188, 4.418, 3.02, 13)):
        for k in range(n):
            a = TAU * (k + 0.85 * r.random()) / n
            wide = (0.16 + 0.52 * r.random() ** 1.8) * (0.72 if rr < 2 else 1.0)
            out = 0.09 + 0.08 * r.random()
            B = np.eye(4)
            B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = np.array((math.cos(a), 0, -math.sin(a))) * wide, (0, y0 - y1, 0), np.array((math.sin(a), 0, math.cos(a))) * out, (rr * math.sin(a), y1, 55.0 + rr * math.cos(a))
            falls.append(B)
            for j in range(1 + int(wide / 0.30)):
                b = a + (wide * (r.random() - 0.5)) / rr
                drops.append(place((rr + out) * math.sin(b), y1 - 0.015, 55.0 + (rr + out) * math.cos(b), 180 * r.random()) @ np.diag([0.36, 0.20, 0.36, 1.0]))
    m.add('lit-fall', scatter(ribbon, falls))
    m.add('lit-splash', scatter(flora.card(1.0), drops))
    return m


def open_ground(x, z):
    """Off the paving, the houses and the Workshop: where grass may grow."""
    return not (abs(x) < 27.3 and z > 32.3 or abs(x) < 13.4 or abs(abs(x) - 32.4) < 5.6 and z > 32.3 or abs(abs(x) - 36) < 1.2 and z < 33.2)


def shrine_lamp():
    """A lamp in the little temple's porch: after hours its front was a black shape."""
    m = tkit.Model('detail-shrine')
    G = place(16.0, 0, 89.0, 180) @ shift(0, 5.0, 1.9)
    m.add('stone-bronze', geo(join(lathe([(0, 0.0), (0.1, 0.0), (0.26, 0.08), (0.3, 0.16), (0.1, 0.1), (0, 0.1)], 12), tube([(0, 0.1, 0), (0, 2.2, 0)], 0.016, 4))).xf(G))
    m.add('lit-lamp', scatter(geo(lathe([(0, 0), (0.026, 0.02), (0.022, 0.06), (0, 0.12)], 6)), [G @ place(0.27 * math.sin(TAU * k / 5), 0.16, 0.27 * math.cos(TAU * k / 5)) for k in range(5)]), 'night')
    m.light((G @ np.array([0, 0.1, 0, 1.0]))[:3], 'lit-lamp', 143.0, 0.2, 'night')
    return m


def foot_growth(big):
    """Low tussocks with a stone or two among them, along the drum's foot, along the west wall's and in a few places between: what a visitor sees who comes out round
    the drum. Adds the grass to big; gives the stones, [(size, 4x4)]. Its numbers are its own, so what else stands here stays where it is."""
    r, spots, stones = tkit.rng('foot-growth'), [], []
    while len(spots) < 24:                                              # the drum's foot, west and east of it
        a, d = r.random() * TAU, 17.7 + 1.0 * r.random()
        spots.append((d * math.sin(a), d * math.cos(a)))
        if not open_ground(*spots[-1]):
            spots.pop()
    spots += [(-61.4 + 0.7 * r.random(), r.uniform(-24, 30)) for _ in range(16)]
    while len(spots) < 56:                                              # and between, clear of where feet go
        x, z = r.uniform(-46, -15), r.uniform(-24, 20)
        if math.hypot(x, z) > 23.6 and open_ground(x, z) and abs(abs(x) - 40.0) > 1.6 and min(math.hypot(x - tx, z - tz) for ts in layout.TREES.values() for tx, tz in ts) > 1.2:
            spots.append((x, z))
    for k, (x, z) in enumerate(spots):
        for n in range(3):
            wide, high = ((0.46, 0.34), (0.55, 0.42), (0.65, 0.19))[n]
            q = 0.10 if n < 2 else 0.30
            big.append(place(x + q * r.gauss(0, 1), -0.05, z + q * r.gauss(0, 1), 30 * int(12 * r.random())) @ np.diag([wide, high * (0.8 + 0.4 * r.random()), wide, 1.0]))
        if k % 3 == 0:
            q = 0.09 + 0.06 * r.random()
            stones.append((q, place(x + 0.35 * r.gauss(0, 1), -0.05, z + 0.35 * r.gauss(0, 1), 360 * r.random()) @ np.diag([q * 1.4, q * 0.8, q, 1.0])))
    return stones


def clods(r, spots):
    """Lumps of earth or small stones at spots of (x, z, half across, height): broken, four sided, each its own, their feet under the ground."""
    V, L = [], []
    for x, z, q, high in spots:
        a, b, n = TAU * r.random(), len(V), 4
        V += [(x + q * (0.80 + 0.45 * r.random()) * math.sin(a + TAU * i / n), -0.012, z + q * (0.80 + 0.45 * r.random()) * math.cos(a + TAU * i / n)) for i in range(n)]
        V += [(x + q * s * math.sin(a + TAU / 4), high * (0.70 + 0.45 * r.random()), z + q * s * math.cos(a + TAU / 4)) for s in (0.40, -0.46)]
        L += [b + i for i in (4, 0, 1, 4, 1, 2, 5, 2, 3, 5, 3, 0, 4, 2, 5, 5, 0, 4)]
    return tkit.Geo(np.array(V), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))


def fallen(k):
    """A pace and a half of open ground as a summer leaves it: (clods, dry stalks, dry leaves), on y = 0."""
    r = tkit.rng(('fallen', k))
    spot = lambda q: (q * r.gauss(0, 1), q * r.gauss(0, 1))
    earth = clods(r, [(*spot(0.42), q, q * (0.24 + 0.20 * r.random())) for q in (0.110, 0.095, 0.075, 0.060, 0.050, 0.042, 0.036, 0.030, 0.026)])
    out = []
    for count, wide_ in ((9, None), (7, 0.014)):
        V, L = [], []
        for _ in range(count):
            x, z = spot(0.38)
            a, long, wide = TAU * r.random(), 0.026 + 0.016 * r.random() if wide_ else 0.07 + 0.10 * r.random(), wide_ or 0.0036
            up, curl = (0.012 + 0.016 * r.random(), 0.014 * r.random()) if wide_ else (0.012 + 0.012 * r.random(), 0.0)
            d_, s, b, p = np.array([math.sin(a), 0, math.cos(a)]) * long, np.array([math.cos(a), 0, -math.sin(a)]) * wide, len(V), np.array([x, up, z])
            V += [p - d_, p + s + [0, curl, 0], p + d_ + [0, 0.02 * r.random(), 0], p - s + [0, curl, 0]]      # a stalk, or a leaf curled along its rib
            L += [b, b + 1, b + 2, b, b + 2, b + 3]
        out.append(tkit.Geo(np.array(V), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64)))
    return (earth, *out)


def strew(m, spots, seed):
    """The open ground's own small relief at spots of (x, z): clods the earth is broken into, and what lies among them."""
    r = tkit.rng(('strew', seed))
    for k in range(2):
        at = [place(x, -0.03, z, 360 * r.random()) @ np.diag([q, 0.75 + 0.5 * r.random(), q, 1.0]) for x, z in spots[k::2] for q in (0.85 + 0.40 * r.random(),)]
        for mat, g in zip(('stone-earth', 'stone-straw', 'stone-leaf-dry'), fallen(k)):
            m.add(mat, scatter(g, at))


def swell(k):
    """A low swell of the open earth, its edge under it: a metre out from its middle and a metre high, before it is sized."""
    r = tkit.rng(('swell', k))
    ring = lambda n, q, y, a: [(q * (1 + 0.16 * r.gauss(0, 1)) * math.sin(TAU * i / n + a), y * (0.80 + 0.4 * r.random()), q * (1 + 0.16 * r.gauss(0, 1)) * math.cos(TAU * i / n + a)) for i in range(n)]
    V = [(0.08, 1.0, 0.05), *ring(5, 0.46, 0.74, 0.4), *ring(10, 1.0, -0.30, 0.1)]
    L = [i for a in range(5) for i in (0, 1 + a, 1 + (a + 1) % 5)]
    for a in range(5):
        b, o, o1, o2 = 1 + (a + 1) % 5, 6 + 2 * a, 6 + (2 * a + 1) % 10, 6 + (2 * a + 2) % 10
        L += [1 + a, o, o1, 1 + a, o1, b, b, o1, o2]
    return tkit.Geo(np.array(V), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))


BEHIND = [(-35.6, 11.5), (-31.5, 5.0), (-26.5, -3.5), (-21.5, -13.0), (-12.5, -18.9), (-2.0, -20.6), (7.0, -19.6), (15.0, -17.5), (21.5, -9.0), (26.0, 1.0)]      # the way behind the drum (districts/west.py)


def from_way(x, z):
    """How far a spot is from the nearest way that feet have worn over the open ground (finish.js, earth)."""
    near = min(abs(math.hypot(x, z) - 21.5), abs(z - 30.8) if abs(x) > 13 else 9.0, abs(abs(x) - 40.0))
    for (ax, az), (bx, bz) in zip(BEHIND, BEHIND[1:]):
        u = min(1.0, max(0.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)))
        near = min(near, math.hypot(x - ax - u * (bx - ax), z - az - u * (bz - az)))
    return near


def companies(big):
    """Tussocks as they stand, in companies, tallest in the middle, on a low swell that their roots have held together: beside the ways and along the west wall's
    foot, where they are seen. Adds the grass to big; gives the swells, [4x4], and stones for their edges, [(size, 4x4)]."""
    r, at, swells, stones = tkit.rng('companies'), [], [], []
    trees = [p for ts in layout.TREES.values() for p in ts]
    for _ in range(9000):                                               # what finds no room is left out
        k = len(at)
        if k == 68:
            break
        if k < 38:                                                      # by the way round the drum, most of them on its west
            a, e = r.uniform(-2.9, -0.7) if k % 4 else r.uniform(0.8, 2.6), 21.5 + (-1) ** k * r.uniform(1.7, 2.9)
            x, z = e * math.sin(a), e * math.cos(a)
        elif k < 56:                                                    # by the way behind it, and the one to the side gate
            x, z = r.uniform(-46, -14), r.uniform(-20, 26)
            if not 1.7 < from_way(x, z) < 3.2:
                continue
        else:
            x, z = -60.8 + 1.4 * r.random(), r.uniform(-22, 32)
        if open_ground(x, z) and math.hypot(x, z) > 18.4 and from_way(x, z) > 1.6 and min(math.hypot(x - tx, z - tz) for tx, tz in trees) > 1.6 and all(math.hypot(x - a, z - b) > (2.4 if k < 56 else 1.9) for a, b in at):
            at.append((x, z))
    for k, (x, z) in enumerate(at):
        long, wide, high, yaw = 0.85 + 0.45 * r.random(), 0.60 + 0.25 * r.random(), 0.125 + 0.060 * r.random(), 360 * r.random()
        S = place(x, -0.03, z, yaw) @ np.diag([long, high, wide, 1.0])
        swells.append(S)
        for n in range(6 + int(3 * r.random())):
            q = 0.0 if n == 0 else 0.30 + 0.62 * r.random() ** 0.7
            a = 2.4 * n + r.random()
            p = S @ np.array([q * math.sin(a), 1.0, q * math.cos(a), 1.0])
            size = (1.0 - 0.45 * q) * (0.85 + 0.3 * r.random())
            big.append(place(round(p[0] * 32) / 32, -0.055 + high * max(0.0, 1.0 - 1.1 * q * q), round(p[2] * 32) / 32, 30 * int(12 * r.random())) @ np.diag([0.40 + 0.24 * size, 0.24 + 0.34 * size, 0.40 + 0.24 * size, 1.0]))
        for n in range(1 + k % 2):
            a, q = TAU * r.random(), 0.05 + 0.07 * r.random()
            p = S @ np.array([1.02 * math.sin(a), 0.0, 1.02 * math.cos(a), 1.0])
            stones.append((q, place(p[0], -0.05, p[2], 360 * r.random()) @ np.diag([q * 1.4, q * 0.8, q, 1.0])))
    return swells, stones


def weeds():
    """What grows and lies where nobody treads: along the feet of the walls, round the fountain's lowest step, and over the open
    ground, where it is grass in drifts, low scrub, stones, and a kerb where the paving stops."""
    m = tkit.Model('detail-green')
    r = tkit.rng('weeds')
    small, big = [], []
    for name in FRONTS:
        F, w, bays = front_of(name)
        for _ in range(int(w * 2.0)):
            u = r.random() * w
            if bays[int(u / w * len(bays))]['kind'] == 'arch' and r.random() < 0.8:
                continue
            small.append(F @ place(u, 0.0, 0.13 + 0.09 * r.random(), r.random() * 360, 0.12 + 0.17 * r.random()))
    for _ in range(46):
        a = r.random() * TAU
        small.append(place(5.02 * math.sin(a), 0, 55 + 5.02 * math.cos(a), r.random() * 360, 0.09 + 0.1 * r.random()))
    while len(big) < 455:
        x, z = r.uniform(-56, 54), r.uniform(-4, 80)
        if not open_ground(x, z) or math.hypot(x, z) < 17.5:
            continue
        trail = min(abs(math.hypot(x, z) - 21.5), abs(z - 30.8) if abs(x) > 13 else 9.0, abs(abs(x) - 40.0))      # where feet go (finish.js, earth): nothing on it, little beside it
        if trail < 1.3 or r.random() > trail / 3.2 or trail > 9.0 and r.random() < 0.55:
            continue
        drift = 0.5 * math.sin(x * 0.31 + 1.0) + 0.5 * math.sin(z * 0.27 + 0.12 * x) + 0.35 * math.sin(x * 0.9 - z * 0.7)
        edge = min(abs(z - 32.3), 9.0 if abs(x) < 27 else abs(abs(x) - 27.0), abs(x + 62), abs(x - 56)) < 1.0
        if drift + 1.0 * r.random() > (0.36 if edge else 0.74) and (abs(x) < 44 or r.random() < 0.5):
            for n in range(2 + int(3 * r.random())):                    # a tussock and the low cover about it, no tuft by itself
                wide = 0.45 + 0.10 * int(3 * r.random()) if n < 2 else 0.60 + 0.10 * int(3 * r.random())
                big.append(place(round((x + 0.30 * r.gauss(0, 1)) * 32) / 32, -0.05, round((z + 0.30 * r.gauss(0, 1)) * 32) / 32, 30 * int(12 * r.random())) @ np.diag([wide, ((0.30, 0.38, 0.47) if n < 2 else (0.16, 0.19, 0.24))[int(3 * r.random())], wide, 1.0]))
    for _ in range(230):                                                # and thick along the foot of the town's walls, which stood on a ruled line
        if r.random() < 0.6:
            x, z = -62.6 + 0.8 * r.random(), r.uniform(-20, 80)
        else:
            x, z = 56.4 - 0.9 * r.random(), r.uniform(5, 82)
        big += [place(x + 0.2 * r.gauss(0, 1), -0.05, z + 0.2 * r.gauss(0, 1), r.random() * 360) @ np.diag([0.6 + 0.4 * r.random(), 0.25 + 0.45 * r.random(), 0.8, 1.0]) for _ in range(2)]
    litter = []
    for kind, spots in layout.TREES.items():                            # what gathers under a tree: grass nobody treads, twigs and cones, thickest at its foot
        for x, z in spots:
            if not (abs(x) < 60 and -10 < z < 60):
                continue
            wide = {'pine': 3.4, 'olive': 2.2}.get(kind, 1.1)
            for _ in range(8):
                a, d = r.random() * TAU, 0.35 + wide * 0.5 * r.random() ** 1.4
                big.append(place(x + d * math.sin(a), -0.05, z + d * math.cos(a), r.random() * 360) @ np.diag([0.30 + 0.3 * r.random(), 0.14 + 0.24 * r.random() ** 2, 0.30, 1.0]))
            for _ in range(16 if kind == 'pine' else 11):
                a, d = r.random() * TAU, 0.3 + wide * r.random() ** 1.5
                q = 0.05 + 0.11 * r.random() ** 2
                litter.append(place(x + d * math.sin(a), 0.0, z + d * math.cos(a), r.random() * 360) @ np.diag([q * 0.22, q * 0.20, q * (0.5 + 1.6 * r.random()), 1.0]))
    m.add('stone-bark', scatter(geo(tube([(0, 0.1, -1.0), (0, 0.1, 1.0)], 1.0, 3, caps=False)), litter))
    m.add('stone-blade-grass', scatter(flora.card(1.0), small))
    more = foot_growth(big)
    swells, edges = companies(big)
    more += edges
    for k in range(2):
        m.add('stone-earth', scatter(swell(k), swells[k::2]))
    m.add('stone-blade-grass', scatter(flora.card(1.0, 1), big))      # one card each: the site lays it twice more, turned (batch.js, AGAIN)
    stones = []
    while len(stones) < 95:                                          # the ground has small ones of its own (finish.js, earth)
        x, z = r.uniform(-50, 50), r.uniform(4, 78)
        if open_ground(x, z) and math.hypot(x, z) > 16.6:
            q = 0.03 + 0.15 * r.random() ** 4
            stones.append((q, place(x, -0.05, z, r.random() * 360) @ np.diag([q * 1.4, q * 0.8, q, 1.0])))
    stones += more
    m.add('stone-tufa', scatter(seen(geo(ball(1.0, (0, 0.2, 0), 1)), lambda P: P[:, :, 1].max(axis=1) > 0.14), [M for q, M in stones if q > 0.07]))
    m.add('stone-tufa', scatter(clods(tkit.rng('pebble'), [(0, 0, 1.15, 1.15)]), [M for q, M in stones if q <= 0.07]))      # the ground is so far up a small one that it is little more than its top
    shrubs = []
    for k, (x, z) in enumerate(((-17.2, 28.6), (-30.4, 25.8), (-40.5, 30.2), (-33, 19.5), (17.6, 29.4), (28.6, 26.2), (39.6, 29.6), (33.2, 19.0), (-44, 21), (44, 24), (-19.0, 19.5), (18.6, 20.6), (-48, 34), (48, 36), (41, 47), (-42, 44))):
        s = 0.42 + 0.34 * r.random()
        lumps = [(x + s * 0.8 * math.sin(2.1 * j + k), s * (0.5 + 0.15 * j), z + s * 0.8 * math.cos(2.1 * j + k), s * (0.75 + 0.2 * r.random()), 0.85) for j in range(3)]
        shrubs += flora.foliage(lumps, 72, 0.44, ('scrub', k), n=1).mats
    m.add('stone-sprig-box', scatter(flora.card(n=1), shrubs))
    kerb = []
    for s in (-1, 1):
        x = 13.35
        while x < 26.7:
            L = 0.7 + 0.6 * r.random()
            if not 23.8 < x + L / 2 < 24.9:                             # the inlaid line crosses here on neither side, but the footpath's gate does
                kerb.append(place(s * (x + L / 2), 0.02 - 0.03 * r.random(), 32.52 + 0.03 * r.random(), 2.0 * (r.random() - 0.5)) @ np.diag([L - 0.02, 1.0, 1.0, 1.0]))
            x += L
    m.add('stone-travertine', scatter(seen(geo(block(-0.5, 0.5, -0.25, 0.05, -0.15, 0.15, bevel=0.02)), lambda P: P[:, :, 1].max(axis=1) > -0.05), kerb))
    return m


def country(x, z):
    """How high the open country lies at x, z in the site's own frame: flat to well past the walls, then in low swells, then up the near hills' slope. As it is
    built, by its triangles: world-models/village/arch/backdrop.py has the same numbers, and a tree set by the curve they are cut from hung in the air."""
    d, k = math.hypot(x, z - 50), math.atan2(x, z - 50) / TAU % 1.0
    smooth = lambda q, a, b: min(1.0, max(0.0, (q - a) / (b - a))) ** 2 * (3 - 2 * min(1.0, max(0.0, (q - a) / (b - a))))      # noqa: E731
    foot = lambda w: 205 * (1 + 0.05 * math.sin(5 * w + 2.1))            # noqa: E731

    def hill(k_, t):
        w = TAU * k_
        crest = 12.5 + 22 * (0.5 + 0.3 * math.sin(3 * w + 2.1) + 0.2 * math.sin(7 * w + 4.2)) + 1.9 * math.sin(17 * w + 1.0) + 1.1 * math.sin(31 * w + 4.0 * t)
        fold = 0.62 * math.sin(19 * w + 1.3 + 2.2 * t + math.sin(6 * w)) + 0.38 * math.sin(43 * w + 3.1 * t + 2.0 * math.sin(5 * w))
        return -0.5 + crest * t * (1.42 - 0.42 * t) * (1 + 0.30 * fold * (1 - 0.72 * t))

    def plain(k_, q):
        px, pz = q * math.sin(TAU * k_), 50 + q * math.cos(TAU * k_)
        return -0.62 + smooth(q, 124, 150) * (1 - smooth(q, 176, 200)) * (1.3 + 1.3 * math.sin(0.050 * px + 1.4 * math.sin(0.022 * pz)) * math.sin(0.043 * pz + 0.7))

    def on(fn, n, rows, q):
        i, j = int(k * n), max(m for m in range(len(rows) - 1) if rows[m] <= q or m == 0)
        u, v = k * n - i, min(1.0, max(0.0, (q - rows[j]) / (rows[j + 1] - rows[j])))
        a, b, c, e = fn(i / n, rows[j]), fn((i + 1) / n, rows[j]), fn((i + 1) / n, rows[j + 1]), fn(i / n, rows[j + 1])
        return a + u * (b - a) + v * (e - a) if u + v <= 1 else c + (1 - u) * (e - c) + (1 - v) * (b - c)
    t = (d - foot(TAU * k)) / (285 - foot(TAU * k))
    low = on(plain, 54, (60, 124, 141, 156, 171, 189, 236), d)
    return max(low, on(hill, 126, (0.0, 0.12, 0.27, 0.44, 0.62, 0.81, 1.0), t)) if t > 0 else low


def off_road(x, z):
    """Metres to the nearest of the country's roads: the shader draws them by the same lines (finish.js, 'hill')."""
    ways = [abs(x - 67.0 - 4.0 * math.sin(z * 0.031))]
    if z > 140:
        ways.append(abs(x - 17.0 * math.sin((z - 150) * 0.024)))
    if x < -60:
        ways.append(abs(z - 74.0 + 0.24 * (x + 64) - 13.0 * math.sin((x + 64) * 0.027)))
    return min(ways)


def villa(sort):
    """A farm of the campagna, seen from a hundred metres and more, its door side to +z: 0 has a loggia before the house, a tower, a barn and a court wall; 1 is
    two wings round a yard with a dovecote's turret at the corner; 2 a small house and its shed. [(material, geometry)]."""
    gable = lambda c, w, y, h, a, b, axis='x': prism([(c - w, y), (c + w, y), (c, y + h)], a, b, axis)      # noqa: E731
    hole = lambda x, y, w, h, z: block(x - w / 2, x + w / 2, y, y + h, z, z + 0.06, bevel=0)      # noqa: E731
    body = lambda x0, x1, y1, z0, z1: block(x0, x1, -2.5, y1, z0, z1, bevel=0)      # noqa: E731
    if sort == 0:
        walls = [body(-6.4, 6.4, 5.4, -3.4, 3.4), body(6.2, 10.6, 9.0, -2.1, 2.3), body(-17.4, -10.8, 3.7, -2.6, 2.6), body(-10.8, -6.4, 1.7, 2.1, 2.5), *(body(x - 0.2, x + 0.2, 2.6, 5.6, 6.0) for x in (-5.8, -3.5, -1.2, 1.2, 3.5, 5.8))]
        tops = [gable(0, 3.9, 5.3, 1.6, -6.9, 6.7), gable(0, 3.1, 3.6, 1.4, -17.9, -10.4), prism([(3.4, 3.5), (6.4, 2.6), (6.4, 2.75), (3.4, 3.7)], -6.3, 6.3, 'x'), gable(0, 2.6, 8.9, 1.3, 5.8, 11.0)]
        dark, lit = [hole(-2.6, 3.7, 0.7, 1.1, 3.4), hole(5.2, 3.7, 0.7, 1.1, 3.4), hole(0, -2, 1.0, 4.2, 3.4), hole(8.4, 3.4, 0.7, 1.1, 2.3), hole(-14.1, -2, 2.2, 4.9, 2.6)], [hole(-5.2, 3.7, 0.7, 1.1, 3.4), hole(2.6, 3.7, 0.7, 1.1, 3.4), hole(8.4, 6.9, 0.7, 1.1, 2.3)]
    elif sort == 1:
        walls = [body(-8, 5, 6.0, -3.2, 3.0), body(5, 10.6, 4.4, -3.2, 10.5), body(-12.5, -8, 3.2, -2.6, 2.4), body(-12.5, 5, 1.5, 10.1, 10.5), body(3.6, 6.8, 8.6, -4.6, -1.4)]
        tops = [gable(-0.1, 3.7, 5.9, 1.7, -8.4, 5.2), gable(7.8, 3.3, 4.3, 1.4, -3.6, 10.9, 'z'), prism([(-3.0, 4.2), (2.9, 3.1), (2.9, 3.25), (-3.0, 4.35)], -13.0, -8.0, 'x'), gable(-3.0, 2.1, 8.5, 1.2, 3.2, 7.2)]
        dark, lit = [hole(-6.4, 3.8, 0.7, 1.1, 3.0), hole(3.2, 3.8, 0.7, 1.1, 3.0), hole(-4.0, -2, 1.1, 4.0, 3.0), hole(-10.2, -2, 2.4, 4.4, 2.4)], [hole(-1.0, 3.8, 0.7, 1.1, 3.0), hole(7.8, 1.6, 0.8, 1.1, 10.5), hole(1.2, 0.4, 0.8, 1.1, 3.0)]
    else:
        walls = [body(-4.2, 4.2, 3.9, -2.8, 2.8), body(4.2, 8.0, 2.5, -2.4, 1.6), body(-8.5, -8.1, 1.2, -4, 7), body(-8.5, 3.0, 1.2, 6.6, 7.0)]
        tops = [gable(0, 3.3, 3.8, 1.5, -4.6, 4.5), prism([(-2.8, 3.5), (2.1, 2.4), (2.1, 2.55), (-2.8, 3.65)], 4.2, 8.4, 'x')]
        dark, lit = [hole(-2.4, 1.3, 0.7, 1.0, 2.8), hole(0.2, -2, 1.0, 4.0, 2.8), hole(6.2, -2, 2.0, 3.6, 1.6)], [hole(2.6, 1.3, 0.7, 1.0, 2.8)]
    return [('stone-plaster', geo(join(*walls))), ('stone-clay', geo(join(*tops))), ('stone-timber-dark', geo(join(*dark))), ('lit-window', geo(join(*lit)))]


def lamps(m, farms):
    """After hours: the windows that are lit, and a lantern on a post here and there by the roads. Each is a point of light in the air and no more
    (src/world/village/index.js afar()); its number is how wide it glows, in tenths of a metre."""
    windows = (((-5.2, 4.2, 3.7), (2.6, 4.2, 3.7), (8.4, 7.4, 2.6)), ((-1.0, 4.3, 3.3), (7.8, 2.1, 10.8), (1.2, 0.9, 3.3)), ((2.6, 1.8, 3.1),))
    n = 0
    for sort, at in enumerate(farms):
        for M in at:
            for p in windows[sort]:
                n += 1
                if n % 5:                                                # not everybody is up
                    m.light((M @ np.array([*p, 1.0]))[:3], 'lit-far', (26, 38, 22, 32, 44)[n * 3 % 5], 0.1, 'night')
    posts = []
    for x, z in ((-92, 74 - 0.24 * -28 + 13 * math.sin(-28 * 0.027) + 2.8), (-146, 74 - 0.24 * -82 + 13 * math.sin(-82 * 0.027) - 2.8), (17 * math.sin(38 * 0.024) - 3.0, 188), (17 * math.sin(84 * 0.024) + 3.0, 234),
                 (67 + 4 * math.sin(-74 * 0.031) + 2.8, -74), (67 + 4 * math.sin(-139 * 0.031) - 2.8, -139), (16, -98), (-31, -127)):
        y = country(x, z)
        posts.append(place(x, y, z))
        m.light((x + 0.36, y + 2.2, z), 'lit-far', 19, 0.1, 'night')
    m.add('stone-timber-dark', scatter(geo(join(block(-0.06, 0.06, -0.4, 2.5, -0.06, 0.06, bevel=0), block(-0.05, 0.42, 2.38, 2.46, -0.04, 0.04, bevel=0))), posts))
    m.add('lit-lamp', scatter(geo(block(0.27, 0.45, 2.07, 2.34, -0.09, 0.09, bevel=0)), posts))


def far_aqueduct(m):
    """The aqueduct goes on past the walls, bay for bay in the line of the town's own (civic.aqueduct, at 57.4): whole to the north, where its water comes
    from, until the hill is as high as the channel; to the south an older length nobody has kept up, in pieces."""
    X, SPAN, R, SPRING, T = 57.4, 6.2, 2.2, 6.6, 1.1
    arc = [(-R * math.cos(math.pi * i / 8), SPRING + R * math.sin(math.pi * i / 8)) for i in range(9)]
    head = geo(prism([(-SPAN / 2, 10.9), (-SPAN / 2, SPRING), *arc, (SPAN / 2, SPRING), (SPAN / 2, 10.9)], -T, T, 'z'))
    pier, band_ = geo(block(-0.9, 0.9, -1.2, SPRING, -T, T, bevel=0)), geo(join(block(-1.05, 1.05, SPRING - 0.3, SPRING, -T - 0.14, T + 0.14, bevel=0)))
    lip = geo(block(-SPAN / 2, SPAN / 2, 9.65, 9.95, -T - 0.26, T + 0.26, bevel=0))
    at = lambda z: place(X, 0, z, 90)                             # noqa: E731
    heads, piers = [], []
    z = -34.0
    while country(X, z - SPAN) < 8.6:
        z -= SPAN
        heads.append(at(z + SPAN / 2))
        piers.append(at(z))
    keep = [152.0 + SPAN * k for k in (3, 4, 5, 6, 9, 10, 14)]
    heads += [at(v + SPAN / 2) for v in keep]
    piers += [at(v) for v in sorted({w for v in keep for w in (v, v + SPAN)})]
    stumps = [(152.0 + SPAN * k, h) for k, h in ((1, 0.42), (2, 0.86), (8, 0.55), (12, 0.93), (13, 0.30), (17, 0.7))]
    m.add('stone-tufa', scatter(head, heads))
    m.add('stone-tufa', scatter(pier, piers + [at(v) @ np.diag([1.0, h, 1.0, 1.0]) for v, h in stumps]))
    m.add('stone-travertine', scatter(band_, piers))
    m.add('stone-travertine', scatter(lip, heads))


def hillside():
    """What stands in the open country: woods in the folds of the near hills, hedgerows, cypresses along the roads and the farms' drives, olive yards, eleven
    farms, and the aqueduct's run. The trees are cards, seen from sixty metres and more. What sort of tree a card is, its width tells (finish.js CUTOUT)."""
    m = tkit.Model('detail-hills')
    r = tkit.rng('hills')
    trees, farms = [], [[], [], []]
    COTS = [(math.sin(TAU * a) * d, 50 + math.cos(TAU * a) * d) for a, d in ((0.462, 216), (0.415, 226), (0.530, 208), (0.598, 214), (0.622, 258), (0.700, 226), (0.300, 212), (0.018, 206), (0.880, 220), (0.494, 208), (0.479, 238), (0.512, 186), (0.386, 204))]

    def polar(a, d):
        return d * math.sin(TAU * a), 50 + d * math.cos(TAU * a)
    FARMS = [(*polar(a, d), s, sort) for a, d, s, sort in ((0.052, 244, 1.0, 0), (0.147, 232, 0.9, 2), (0.262, 246, 1.05, 1), (0.352, 226, 0.9, 2), (0.436, 252, 1.0, 0), (0.547, 236, 0.95, 1), (0.655, 222, 1.0, 1),
                                                          (0.742, 186, 0.95, 2), (0.79, 250, 1.0, 0), (0.905, 238, 0.9, 1), (0.957, 180, 0.9, 2))]

    def tree(x, z, size, slim=1.0, sink=0.10):
        d = math.hypot(x, z - 50)
        if -104 < x < 108 and -76 < z < 194 or d > 279 or off_road(x, z) < 3.2 or abs(x - 57.4) < 5 or any(math.hypot(x - f[0], z - f[1]) < 14 for f in FARMS) or any(math.hypot(x - f[0], z - f[1]) < 7 for f in COTS):
            return
        size = round(2.5 * size) / 2.5                                     # a few sizes and one way round: each number the file need not hold is a byte
        # The shader knows what a card is by half its width: under 1.55 a cypress, to 2.3 a hedge's scrub, to 3.25 an olive, and over that a tree (finish.js CUTOUT).
        least, most = (1.0, 1.5) if slim < 0.5 else (1.62, 2.25) if slim > 1.4 and size < 2.9 else (2.35, 3.2) if slim > 1.4 else (3.3, 9.0)
        wide = min(most, max(least, round(4 * 0.575 * size * slim) / 4)) / (0.575 * size)
        trees.append(place(x, country(x, z) - sink * size, z, 6 * round(math.degrees(math.atan2(-x, 50 - z)) / 6)) @ np.diag([size * 1.15 * wide, size, size * 1.15 * wide, 1.0]))

    for k, (x, z, s, sort) in enumerate(FARMS):
        out = math.atan2(x, z - 50)                                      # away from the town
        farms[sort].append(place(x, country(x, z) + 0.3, z, math.degrees(math.atan2(-x, 50 - z)) + (38, -30, 12, -52)[k % 4], s))
        for j in range(3 + k % 4):                                       # its windbreak, behind it and to one side
            b = out + (0.5 + 0.34 * j) * (1 if k % 2 else -1)
            tree(x + 17 * math.sin(b), z + 17 * math.cos(b), 7.0 + 4.5 * r.random(), 0.25)
        for j in range(5 if k % 3 == 0 else 0):                          # its drive
            for side in (-2.6, 2.6):
                b = out + math.pi + 0.5
                tree(x + (17 + 8 * j) * math.sin(b) + side * math.cos(b), z + (17 + 8 * j) * math.cos(b) - side * math.sin(b), 6.4 + 2.4 * r.random(), 0.25)
        for j in range(4):
            b = out - (1.1 + 0.25 * j) * (1 if k % 2 else -1)
            tree(x + (16 + 2 * r.random()) * math.sin(b), z + (16 + 2 * r.random()) * math.cos(b), 5.5 + 5 * r.random(), 1.1, 0.08)
    for z in range(196, 262, 8):                                         # the road from the south gate
        for s in (-1, 1):
            tree(17.0 * math.sin((z - 150) * 0.024) + 5.4 * s, z, 8.0 + 3.0 * r.random(), 0.25)
    stood = []
    wood = lambda a, t: math.sin(TAU * a * 5 + 1.0) + math.sin(TAU * a * 13 + 4.0 * t) + 0.8 * math.sin(TAU * a * 31 + 9 * t) + 0.5 * t      # noqa: E731
    for _ in range(9000):                                                # woods: crown against crown, tall in their midst, low and ragged at the rim
        a, t = r.random(), r.random() ** 0.8
        deep = wood(a, t) - 0.98
        x, z = polar(a, 206 + 72 * t)
        size = 3.4 + 3.6 * min(1.0, deep) + 4.0 * r.random() ** 2.4
        if deep > 0.62 * r.random() and all(math.hypot(x - p[0], z - p[1]) > 0.40 * (size + p[2]) for p in stood):
            stood.append((x, z, size))
            tree(x, z, max(size, 4.4), 1.05 + 0.32 * r.random(), 0.20)
    for k in range(38):                                                  # hedgerows: scrub shoulder to shoulder with a tree here and there, along the slope or out across the plain
        a, d, size = r.random(), 118 + 135 * r.random(), 1.6 + 1.2 * r.random()
        turn_, far_ = (r.random() - 0.5) * 0.7 + (0 if k % 3 else math.pi / 2), 0.0
        x0, z0 = polar(a, d)
        while far_ < 42 + 30 * (k % 4):
            tall = 1.0 if r.random() < 0.82 else 2.2 + 1.2 * r.random()
            b = TAU * a + math.pi / 2 + turn_
            tree(x0 + far_ * math.sin(b) + 0.8 * r.random(), z0 + far_ * math.cos(b) + 0.8 * r.random(), size * tall * (0.8 + 0.5 * r.random()), 1.5 if tall == 1.0 else 1.1, 0.22 if tall == 1.0 else 0.06)
            far_ += size * (0.95 + 0.5 * r.random())
    for k in range(8):                                                  # olive yards: small grey crowns in rows
        a, d = r.random(), 138 + 105 * r.random()
        x0, z0 = polar(a, d)
        c, s = math.cos(k), math.sin(k)
        for i in range(5):
            for j in range(7):
                tree(x0 + 7.0 * (c * i - s * j) + r.random(), z0 + 7.0 * (s * i + c * j) + r.random(), 3.0 + 0.8 * r.random(), 1.45, 0.05)
    for _ in range(46):                                                  # and a few great ones by themselves on the plain
        a, d = r.random(), 116 + 92 * r.random()
        tree(*polar(a, d), 6.0 + 4.5 * r.random(), 1.15, 0.03)
    m.add('stone-crown-far', scatter(flora.card(1.0, 1), trees))  # one card each, turned to the town: nobody gets round to its edge
    for k, (x, z) in enumerate(COTS):                             # small ones among the trees
        farms[2].append(place(x, country(x, z) + 0.25, z, math.degrees(math.atan2(-x, 50 - z)) + (24, -36, 8, 44, -15, 20, -28)[k % 7], 0.72))
    lamps(m, farms)
    for sort, at in enumerate(farms):
        for mat, g in villa(sort):
            m.add(mat, scatter(g, at))
    far_aqueduct(m)
    return m


def street(name, group):
    """One front's dressing."""
    m = tkit.Model('detail-' + group + '-' + name)
    shops(m, name)
    drains(m, name)
    if name != 'schola':
        strings(m, name)
        sill_pots(m, name, 4.3 + 0.18 + 0.95, 1)
    return m


def forecourt():
    """[(Model, group it is drawn with)]."""
    out = []
    for name in FRONTS:
        group = {'row-west': 'west', 'schola': 'south'}.get(name, 'east')
        m = street(name, group)
        if name == 'row-west':
            for u in (37.0 / 6 * 1, 37.0 / 6 * 3, 37.0 / 6 * 5):
                street_shrine(m, name, u)
            ivy(m, name, 34.9, 36.5, 6.6, 420, 1, lean=-0.5)
            ivy(m, name, 11.7, 13.0, 3.7, 240, 2)
        elif name == 'counting':
            ivy(m, name, 11.7, 13.0, 6.8, 400, 3, lean=-0.6)
        elif name == 'bakery':
            ivy(m, name, 13.0, 13.5, 5.6, 180, 4)                     # beside the arch that is walked through (interiors/rooms.py), up the pipe
        elif name == 'schola':
            ivy(m, name, 0.7, 2.2, 3.6, 140, 5)
        out.append((m, group))
    out += [(porch(), 'porch'), (basin(), 'middle'), (weeds(), 'green'), (hillside(), 'hills'), (shrine_lamp(), 'south')]
    return out
