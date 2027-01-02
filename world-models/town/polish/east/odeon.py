# The odeon itself as one stands in it: places.odeon() less what was flat in it, with a floor of cut marble, boards that have been played on, a front of
# coloured stone, and pictures painted on the wall in relief. In its own frame (places.py): the orchestra's middle is the origin, the seats rise toward +z, the
# stage is across -z.
import math
from functools import cache

import numpy as np

import parts
import places
import tkit
from polish import market, square, temple
from polish.east import kit, store, water
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

lay, size, made = kit.lay, kit.size, kit.made
R0, TREAD, RISE = 4.2, 0.95, 0.42                                       # the rows
SH, FRONT, WALL, SW = 1.15, -4.5, -7.4, 13.0                            # the stage's floor, its front, the painted wall, its width
E1 = SH + 3.4                                                           # the foot of the upper order


def without(m, mat, hit, layer='shell'):
    """Takes out of a model the pieces of a stuff whose box hit(lo, hi, piece) knows."""
    m.parts[layer, mat] = [g for g in m.parts.get((layer, mat), []) if not hit(g.V.min(axis=0), g.V.max(axis=0), g)]


# -- the orchestra's floor

@cache
def scale_(q, half):
    """One dart of the floor, its foot on a circle 1 m in radius and its point on the next, q as wide: laid larger ring by ring."""
    foot = [(math.sin(a), math.cos(a)) for a in np.linspace(-half, half, 4)]
    side = [(q ** t * math.sin(half * (1 - t) ** 0.8), q ** t * math.cos(half * (1 - t) ** 0.8)) for t in (0.35, 0.7)]
    poly = [(0, q)] + side[::-1] + foot[::-1] + [(-x, z) for x, z in side]                    # from the point on: its foot is hollow, and a fan begun there folds over
    P = np.array([(x, 0.0, z) for x, z in poly], dtype=np.float64)
    up = sum(np.cross(P[i] - P[0], P[i + 1] - P[0])[1] for i in range(1, len(P) - 1)) > 0       # square.facing() goes by three corners, and was wrong here
    return tkit.Geo(P, np.arange(len(P)) if up else np.arange(len(P))[::-1], np.array([len(P)]))


def floor(m):
    """A round of darts that grow from the middle, in four marbles, in a border of lozenges: what the Romans called cut work."""
    m.add('stone-marble', lathe([(0, 0.0), (3.84, 0.0), (3.84, 0.030), (3.83, 0.034), (0, 0.034)], 96))
    n, q, r0 = 32, 1.1545, 0.66
    by = {}
    for k in range(11):
        mat = ('stone-dark', 'stone-glaze-red', 'stone-dark', 'stone-glaze-green', 'stone-dark', 'stone-glaze-honey')[k % 6]
        for i in range(n):
            by.setdefault(mat, []).append(place(0, 0.043, 0, 360 * (i + 0.5 * (k % 2)) / n) @ size(r0 * q ** k, 1, r0 * q ** k))
    for mat, at in by.items():
        lay(m, mat, scale_(q, math.pi / n * 0.97), at)
    ring = lambda a, b, y, mat: lay(m, mat, kit.fine(geo(lathe([(b, y - 0.012), (b - 0.004, y), (a + 0.004, y), (a, y - 0.012)], 72)), 9.0), [np.eye(4)])      # noqa: E731
    ring(3.25, 3.29, 0.050, 'stone-dark')
    ring(3.72, 3.80, 0.043, 'stone-glaze-green')
    loz = made('floor-lozenge', lambda: geo(prism([(0, -0.175), (0.105, 0), (0, 0.175), (-0.105, 0)], 0, 0.043, 'y')))
    small = made('floor-diamond', lambda: geo(prism([(0, -0.05), (0.05, 0), (0, 0.05), (-0.05, 0)], 0, 0.043, 'y')))
    lay(m, 'stone-glaze-red', loz, [place(0, 0, 0, 7.5 * k) @ shift(0, 0, 3.505) for k in range(0, 48, 2)])
    lay(m, 'stone-glaze-honey', loz, [place(0, 0, 0, 7.5 * k) @ shift(0, 0, 3.505) for k in range(1, 48, 2)])
    lay(m, 'stone-dark', small, [place(0, 0, 0, 7.5 * (k + 0.5)) @ shift(0, 0, 3.505 + s * 0.13) for k in range(48) for s in (-1, 1)])
    ring(0.58, 0.64, 0.046, 'stone-glaze-red')
    m.add('stone-dark', lathe([(0, 0.0), (0.575, 0.0), (0.575, 0.042), (0, 0.042)], 64))
    petal = made('floor-petal', lambda: geo(prism([(0, 0.12), (0.06, 0.24), (0.075, 0.36), (0.045, 0.47), (0, 0.545), (-0.045, 0.47), (-0.075, 0.36), (-0.06, 0.24)], 0, 0.048, 'y')))
    lay(m, 'stone-gold', petal, [place(0, 0, 0, 45 * k) for k in range(8)])
    lay(m, 'stone-marble', petal, [place(0, 0, 0, 45 * k + 22.5) @ size(0.72, 0.97, 0.98) for k in range(8)])
    m.add('stone-bronze', lathe([(0, 0.0), (0.15, 0.0), (0.15, 0.048), (0.142, 0.054), (0.10, 0.056), (0.085, 0.066), (0, 0.072)], 32))
    r = tkit.rng('parodos')                                             # flags from the stage's foot out to the ways in, about the round
    for i in range(12):
        for k in range(5):
            x0, z0 = -7.74 + 1.29 * i, -4.40 + 0.80 * k
            cx, cz = max(abs(x0), abs(x0 + 1.29)), max(abs(z0), abs(z0 + 0.80))
            if math.hypot(cx, cz) < 4.22 or z0 > -0.6 and min(abs(x0), abs(x0 + 1.29)) > 3.0:
                continue
            m.add('stone-paving-inset', block(x0 + 0.008, x0 + 1.282, -0.12, -0.006 + 0.008 * r.random(), z0 + 0.008, z0 + 0.792, bevel=0.012))


# -- the stage

def boards_(m):
    """Its floor: boards of three woods cut to unequal lengths, each nailed twice at its ends, and a trap with its rings let in."""
    r = tkit.rng('played')
    z, by, nails = WALL + 0.02 - 0.48, {}, []
    trap = (-3.45, -2.50, -6.28, -5.34)
    n = 13
    wide = (FRONT - 0.13 - z) / n
    for k in range(n):
        x = -SW / 2 + 0.06
        a, b = z + wide * k, z + wide * (k + 1) - 0.006
        while x < SW / 2 - 0.1:
            w = 1.5 + 1.9 * r.random()
            end = SW / 2 - 0.06 if SW / 2 - 0.06 - x - w < 0.9 else x + w
            runs = [(x, end)]
            if a < trap[3] and b > trap[2]:
                runs = [(p, q) for p, q in ((x, min(end, trap[0])), (max(x, trap[1]), end)) if q - p > 0.05]
            for p, q in runs:
                h = 0.0035 * (r.random() - 0.5)
                mat = ('stone-wood-worn', 'stone-wood-worn', 'stone-timber', 'stone-timber', 'stone-timber', 'stone-wood-grey')[int(6 * r.random())]
                by.setdefault(mat, []).append(geo(block(p + 0.002, q - 0.003, SH - 0.02, SH + 0.031 + h, a, b, bevel=0.004)))
                nails += [shift(u, SH + 0.031 + h, v) for u in (p + 0.05, q - 0.05) for v in ((a + b) / 2 + 0.05 * (-1) ** len(nails),)]
            x = end
    for mat, some in by.items():
        m.add(mat, some)
    lay(m, 'stone-iron', made('floor-nail', lathe, [(0.009, 0.0), (0, 0.0024)], 7), nails)
    x0, x1, z0, z1 = trap
    m.add('stone-iron', [geo(block(*b, bevel=0.002)) for b in ((x0, x1, SH, SH + 0.034, z0, z0 + 0.022), (x0, x1, SH, SH + 0.034, z1 - 0.022, z1), (x0, x0 + 0.022, SH, SH + 0.034, z0, z1), (x1 - 0.022, x1, SH, SH + 0.034, z0, z1))])
    for k in range(6):
        w = (x1 - x0 - 0.05) / 6
        m.add('stone-timber-dark', geo(block(x0 + 0.026 + w * k, x0 + 0.021 + w * (k + 1), SH - 0.02, SH + 0.029, z0 + 0.026, z1 - 0.026, bevel=0.003)))
    m.add('stone-iron', [geo(block(x0 + 0.03, x1 - 0.03, SH + 0.028, SH + 0.036, c - 0.024, c + 0.024, bevel=0.002)) for c in (z0 + 0.18, z1 - 0.18)])
    m.add('stone-iron', [geo(market.torus(0.045, 0.007, 20, 6)).xf(shift((x0 + x1) / 2, SH + 0.040, c)) for c in (z1 - 0.10,)])


@cache
def archivolt():
    """The moulded band round a niche's arch, 0.84 across and 0.40 high: what the wedge stones are dressed to."""
    prof = [(0.0, -0.10), (0.0, 0.030), (0.012, 0.040), (0.050, 0.040), (0.058, 0.052), (0.092, 0.056), (0.104, 0.046), (0.108, -0.02)]
    rings = []
    for i in range(23):
        a = math.pi * i / 22
        rings.append([((0.42 + o) * math.cos(a), 0.50 + (0.40 + o) * math.sin(a), z) for o, z in prof])
    foot = [[((0.42 + o) * s, y, z) for o, z in prof] for s, y in ((1, 0.16),)]
    end = [[(-(0.42 + o), 0.16, z) for o, z in prof]]
    return geo(loft(foot + rings + end))


@cache
def altar():
    """A round altar 0.44 high: a moulded foot and head, ox-skulls no, a garland in three swags with ribbons: (stone, garland, bowl)."""
    stone = lathe([(0, 0), (0.172, 0), (0.175, 0.028), (0.160, 0.036), (0.150, 0.056), (0.124, 0.074), (0.116, 0.100), (0.110, 0.330), (0.118, 0.350), (0.140, 0.372), (0.164, 0.384), (0.168, 0.420), (0.158, 0.436), (0.110, 0.440), (0, 0.440)], 36)
    swags, knots = [], []
    for k in range(3):
        pts = [(0.119 * math.sin(a), 0.300 - 0.075 * math.cos((a - TAU * k / 3) * 1.55), 0.119 * math.cos(a)) for a in np.linspace(TAU * k / 3 - 0.98, TAU * k / 3 + 0.98, 13)]
        swags.append(tube(pts, [0.008 + 0.016 * math.sin(math.pi * i / 12) + 0.004 * (i % 2) for i in range(13)], 9))
        a = TAU * (k + 0.5) / 3
        knots += [move(ball(0.020, (0, 0, 0), 2, (1, 1.1, 0.8)), 0.120 * math.sin(a), 0.268, 0.120 * math.cos(a)), tube([(0.121 * math.sin(a), 0.26, 0.121 * math.cos(a)), (0.121 * math.sin(a + 0.05), 0.21, 0.121 * math.cos(a + 0.05)), (0.119 * math.sin(a - 0.04), 0.155, 0.119 * math.cos(a - 0.04))], [0.010, 0.007, 0.012], 6)]
    bowl = lathe([(0, 0.440), (0.055, 0.440), (0.040, 0.456), (0.090, 0.486), (0.124, 0.500), (0.130, 0.516), (0.118, 0.518), (0.080, 0.500), (0, 0.490)], 30)
    return geo(stone), geo(join(*swags)), geo(join(*knots)), geo(bowl)


@cache
def tongue():
    """A flame a metre high, leaning a little, drawn to a thread."""
    return square.soft(geo(loft([[(q * math.sin(TAU * j / 10) + 0.10 * math.sin(3.2 * y), y, q * math.cos(TAU * j / 10)) for j in range(10)] for y, q in ((0, 0.05), (0.10, 0.17), (0.25, 0.215), (0.42, 0.175), (0.62, 0.105), (0.82, 0.045), (1.0, 0.004))])))


def fire(m, M, r, h, layers=('day', 'night'), seed=0):
    """Small flames over embers, for a bowl r across half its width."""
    rr = tkit.rng(('fire', seed))
    for layer in layers:
        lay(m, 'lit-ember', tongue(), [M @ shift(0, 0, 0) @ size(h * 0.42, h, h * 0.42)] + [M @ shift(r * 0.55 * math.sin(a), 0, r * 0.55 * math.cos(a)) @ rot('y', 90 * k) @ size(h * 0.30, h * q, h * 0.30) for k, (a, q) in enumerate(((0.5, 0.66), (2.4, 0.52), (3.9, 0.74), (5.4, 0.45)))], layer)
    lay(m, 'stone-soot', made('ember-lump', lambda: geo(ball(1.0, (0, 0, 0), 1))), [M @ shift(r * 0.8 * math.sqrt(rr.random()) * math.sin(a), 0.004, r * 0.8 * math.cos(a)) @ rot('y', 50 * k) @ size(0.022, 0.014, 0.018) for k, a in enumerate(np.linspace(0, TAU, 12))])


@cache
def footlight(kind):
    """What stands along the stage's lip, its light toward the wall (+z): a bronze scallop on a foot, or a masked screen with ears; a lamp of oil before it. (bronze, clay lamp)."""
    base = lathe([(0, 0), (0.070, 0), (0.072, 0.010), (0.048, 0.018), (0.030, 0.030), (0.022, 0.050), (0, 0.052)], 22)
    return geo(base), geo(join(lathe([(0, 0.052), (0.040, 0.054), (0.058, 0.066), (0.054, 0.082), (0.020, 0.088), (0.016, 0.082), (0, 0.082)], 22), tube([(0, 0.068, 0.045), (0, 0.072, 0.085), (0, 0.084, 0.100)], [0.018, 0.015, 0.013], 9), tube([(0, 0.070, -0.050), (0, 0.095, -0.078), (0, 0.075, -0.088), (0, 0.060, -0.060)], 0.006, 6)))


def front(sculpted=None):
    """The stage's front: seven niches between strips of green stone, four painted masks and three altars in them, beads under the coping, a row of lamps at its lip."""
    m = tkit.Model('odeon-front')
    F = shift(0, 0, FRONT)
    deep = 0.34
    niches = [{'u': 1.33 * (k - 3), 'w': 0.84, 'y0': 0.16, 'y1': 0.50 if k % 2 else 0.90, 'arch': bool(k % 2), 'rise': 0.40} for k in range(7)]
    m.add('stone-travertine', geo(parts.wall(SW, -0.1, SH - 0.02, deep + 0.02, niches, u0=-SW / 2)).xf(F))
    arched, plain = [F @ shift(o['u'], 0, 0) for o in niches if o['arch']], [F @ shift(o['u'], 0, 0) for o in niches if not o['arch']]
    m.add('stone-fresco-red', [geo(block(-0.42, 0.42, 0.155, 0.92, -deep - 0.03, -deep + 0.012, bevel=0)).xf(M) for M in arched])
    m.add('stone-fresco-blue', [geo(tkit.dice(block(-0.42, 0.42, 0.155, 0.92, -deep - 0.03, -deep + 0.012, bevel=0), 0.3)).xf(M) for M in plain])
    lay(m, 'stone-marble', kit.fine(archivolt(), 5.0), arched)
    lay(m, 'stone-gold', kit.fine(made('scallop-head', water.shell), 4.0), [M @ shift(0, 0.50, -0.325) @ size(0.735, 0.70, 0.9) for M in arched])
    lay(m, 'stone-marble', made('front-key', lambda: geo(join(prism([(-0.038, 0.885), (0.038, 0.885), (0.058, 1.03), (-0.058, 1.03)], -0.02, 0.072, 'z', 0.008), move(ball(0.022, (0, 0, 0), 2, (1, 1.3, 0.6)), 0, 0.965, 0.075)))), arched)
    lay(m, 'stone-marble', made('front-frame', square.frame, 0.84, 0.75, 0.045), [M @ shift(0, 0.530, 0.0) for M in plain])
    lay(m, 'stone-gold', made('front-bead', square.frame, 0.885, 0.795, 0.016), [M @ shift(0, 0.530, 0.0) for M in plain])
    strips = [F @ shift(1.33 * (k + 0.5) - 3.99, 0, 0) for k in range(6)]
    lay(m, 'stone-glaze-green', made('front-strip', lambda: geo(block(-0.062, 0.062, 0.24, 0.92, -0.01, 0.010, bevel=0.003))), strips)
    lay(m, 'stone-marble', made('front-strip-frame', square.frame, 0.150, 0.715, 0.020), [M @ shift(0, 0.580, 0) for M in strips])
    rose = made('front-rose', lambda: geo(join(*[turn(move(ball(0.020, (0, 0, 0), 1, (0.8, 1.3, 0.55)), 0, 0.030, 0), 'z', 60 * k) for k in range(6)], ball(0.014, (0, 0, 0.006), 1))))
    lay(m, 'stone-gold', rose, [M @ shift(0, y, 0.016) for M in strips for y in (0.34, 0.58, 0.82)])
    m.add('stone-marble', [geo(block(s * 4.62 - 0.09, s * 4.62 + 0.09, 0.14, SH - 0.1, -0.05, 0.045, bevel=0.01)).xf(F) for s in (-1, 1)])
    m.add('stone-gold', geo(block(-4.52, 4.52, SH - 0.168, SH - 0.150, -0.01, 0.012, bevel=0.004)).xf(F))
    store.masks(m, [(('comic', 'tragic')[k % 2], M @ shift(0, 0.545, -0.235) @ rot('x', -3) @ size(1.38, 1.38, 1.55), face, hair) for k, (M, face, hair) in enumerate(zip(plain, ('stone-petal-white', 'stone-cheese', 'stone-fruit-rose', 'stone-petal-white'), ('stone-paint-red', 'stone-hair', 'stone-gold', 'stone-leather')))])
    ribbon = made('front-ribbon', lambda: geo(tube([(-0.36, 0.335, 0), (-0.22, 0.290, 0.015), (0, 0.27, 0.02), (0.22, 0.290, 0.015), (0.36, 0.335, 0)], [0.010, 0.016, 0.018, 0.016, 0.010], 7)))
    lay(m, 'stone-leaf-box', ribbon, [M @ shift(0, 0.525, -0.31) for M in plain])
    at = [M @ shift(0, 0.158, -0.145) for M in arched]
    for g, mat in zip(altar(), ('stone-marble', 'stone-leaf-box', 'stone-paint-red', 'stone-bronze')):
        lay(m, mat, kit.fine(g, 3.5), at)
    for k, M in enumerate(at):
        fire(m, M @ shift(0, 0.496, 0) @ rot('y', 70 * k), 0.11, 0.21, seed=k)
        x, y, z = (M @ np.array([0, 0.62, 0.40, 1.0]))[:3]
        m.light((x, y, z), 'lit-window', 60.0, 0.1, 'night')
        m.light((x, y, z), 'lit-window', 330.0, 0.1, 'day')
    spots = [place(-5.9 + 11.8 * k / 8 + 0.03 * math.sin(5 * k), SH + 0.031, FRONT - 0.20, 180 + 7 * math.sin(3 * k)) for k in range(9)]
    base, lamp = footlight(0)
    lay(m, 'stone-bronze', base, spots)
    lay(m, 'stone-copper', kit.fine(lamp, 3.0), [M @ shift(0, 0, 0.025) for M in spots])
    lay(m, 'stone-bronze', made('scallop-head', water.shell), [M @ shift(0, 0.030, -0.070) @ rot('x', -10) @ size(0.215, 0.27, 0.22) for M in spots[::2]])
    lay(m, 'stone-gold', kit.fine(made('scallop-head', water.shell), 4.0), [M @ shift(0, 0.030, -0.070) @ rot('x', -10) @ size(0.175, 0.30, 0.20) for M in spots[1::2]])
    lay(m, 'lit-ember', tongue(), [M @ shift(0, 0.086, 0.128) @ rot('y', 40 * k) @ size(0.040, 0.088 + 0.02 * (k % 3), 0.040) for k, M in enumerate(spots)], 'night')
    for x in (-4.4, 0.0, 4.4):
        m.light((x, SH + 0.55, FRONT - 0.42), 'lit-window', 330.0, 0.1, 'night')
    m.light((-1.4, SH + 1.7, FRONT - 0.15), 'lit-window', 420.0, 0.1, 'night')      # the player's own
    return m


def trod(a, b, seed):
    """A thin smear of ash or dust a by b about the origin."""
    from polish import trades
    return trades.sheet(lambda u, v: ((u * a, 0.0, v * b), (0, 1, 0)), lambda t: 1.0, seed, (0.5, 0.85, 1.0), 22, 0.4)


# -- the wall behind it

def field(m, G, a, b, y0, y1, ground, what):
    """A painted panel in a moulded frame on the wall, what is painted on it standing a finger proud."""
    w, h = b - a, y1 - y0
    M = G @ shift((a + b) / 2, (y0 + y1) / 2, 0.0)
    m.add(ground, geo(tkit.dice(block(-w / 2 + 0.05, w / 2 - 0.05, -h / 2 + 0.05, h / 2 - 0.05, -0.02, 0.012, bevel=0), 0.5)).xf(M))
    m.add('stone-marble', geo(square.frame(w - 0.06, h - 0.06, 0.045)).xf(M @ size(1, 1, 1.25)))
    m.add('stone-gold', geo(square.frame(w - 0.20, h - 0.20, 0.010)).xf(M @ shift(0, 0, 0.012)))
    k = min(w, h) / 1.45
    curl = kit.fine(made('wall-scroll', temple.scroll), 4.0)
    if what == 'mask':
        store.masks(m, [('tragic' if a < 0 else 'comic', M @ shift(0, 0.10 * h, 0.02) @ size(1.15, 1.15, 0.8), 'stone-petal-white', 'stone-paint-red' if a < 0 else 'stone-leather')])
        lay(m, 'stone-gold', curl, [M @ shift(s * 0.235 * k, -0.255 * h, 0.012) @ size(s * 0.19 * k, 0.19 * k, 0.10) for s in (-1, 1)] + [M @ shift(s * 0.235 * k, 0.375 * h, 0.012) @ size(s * 0.13 * k, -0.13 * k, 0.08) for s in (-1, 1)])
    else:
        store.lyre(m, M @ shift(0, -0.30 * k, 0.022) @ size(1.2 * k, 1.2 * k, 0.7))
        lay(m, 'stone-gold', curl, [M @ shift(s * 0.40 * w, 0, 0.012) @ size(s * 0.17, 0.30 * k, 0.09) for s in (-1, 1)])


@cache
def sleeve():
    """The lower part of a column's shaft, stuccoed smooth and painted, with a gilt fillet over it: (paint, gilt)."""
    # the shaft in it is 0.201 m in radius at its arrises. Thinned to few sides the paint cut into it, and the marble stood out of the red in spikes
    return (kit.fine(square.soft(geo(lathe([(0.196, 0.17), (0.2140, 0.18), (0.2140, 1.08), (0.2175, 1.088), (0.196, 1.09)], 24))), 12.0), kit.fine(geo(lathe([(0.196, 1.085), (0.223, 1.090), (0.227, 1.104), (0.223, 1.118), (0.196, 1.124)], 24)), 5.0))


def odeon():
    m = places.odeon()
    for (_, mat), geos in m.parts.items():
        for g in geos:
            if mat == 'stone-marble' and isinstance(g, tkit.Scattered) and g.proto.tris > 1100:
                kit.fine(g.proto, 8.0)                                  # the columns: their feet are at arm's reach
    flat = lambda lo, hi, g: hi[1] < 0.05 and lo[1] > -0.02 and abs(lo[0]) < 4.4 and abs(hi[2]) < 4.4      # noqa: E731
    for mat in ('stone-marble', 'stone-counter', 'stone-basalt', 'stone-bronze'):
        without(m, mat, flat)
    without(m, 'stone-timber', lambda lo, hi, g: hi[1] < SH + 0.05 and lo[1] > 1.1 and lo[2] > -8.0)
    front_ = lambda lo, hi, g: lo[2] > FRONT - 0.45 and hi[2] < FRONT + 0.2 and hi[1] < SH + 0.01 and hi[2] > FRONT - 0.45      # noqa: E731
    without(m, 'stone-plaster-ochre', front_)
    without(m, 'stone-marble', lambda lo, hi, g: front_(lo, hi, g) and hi[1] < SH - 0.05 and hi[0] - lo[0] < 9.6)
    without(m, 'stone-travertine', lambda lo, hi, g: lo[2] > FRONT - 0.40 and hi[2] < FRONT + 0.05 and hi[1] < SH and hi[0] - lo[0] > 12)
    without(m, 'stone-counter', lambda lo, hi, g: True)
    without(m, 'stone-marble', lambda lo, hi, g: isinstance(g, tkit.Scattered) and len(g.mats) == 16)
    for layer in ('day', 'night'):
        for mat in ('stone-cloth-violet', 'stone-gold'):
            without(m, mat, lambda lo, hi, g: True, layer)
    floor(m)
    boards_(m)
    G = shift(0, 0, WALL)
    field(m, G, -2.88, -1.40, SH + 1.06, SH + 2.97, 'stone-fresco-black', 'mask')
    field(m, G, 1.40, 2.88, SH + 1.06, SH + 2.97, 'stone-fresco-black', 'mask')
    field(m, G, -2.97, -1.13, E1 + 0.93, E1 + 2.12, 'stone-fresco-green', 'lyre')
    field(m, G, 1.13, 2.97, E1 + 0.93, E1 + 2.12, 'stone-fresco-green', 'lyre')
    paint, gilt = sleeve()
    at = [place(x, SH, WALL + 0.55) for x in (-5.6, -2.4, -1.5, 1.5, 2.4, 5.6)]
    lay(m, 'stone-fresco-red', paint, at)
    lay(m, 'stone-gold', gilt, at)
    lay(m, 'stone-gold', kit.fine(made('scallop-head', water.shell), 4.0), [shift(x, E1 + 1.86, WALL - 0.46) @ size(0.86, 0.86, 1.2) for x in (-4.0, 0.0, 4.0)])
    ante = made('eave-leaf', temple.antefix)
    lay(m, 'stone-clay', ante, [shift(-6.55 + 13.1 * k / 16, 7.80, WALL + 1.02) @ size(0.30, 0.30, 0.30) for k in range(17)])
    lay(m, 'stone-marble', made('corner-leaf', temple.palmette), [shift(s * 6.72, 7.86, WALL + 0.98) @ size(0.62, 0.62, 0.5) for s in (-1, 1)] + [shift(0, 7.86, WALL + 0.98) @ size(0.78, 0.78, 0.5)])
    return m
