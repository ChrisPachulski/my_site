# The water side: where the aqueduct is tapped. A thread of the channel falls into a tank against its foot (the castellum), leaves
# it by four lions' mouths into a trough, and runs on in a stone gutter to the clock by the odeon's path: a sundial and a water clock
# on one base. Each function gives a Model in its own frame; all_() says where it stands.
import math

import numpy as np

import flora
import parts
import props
import tkit
from districts.east_parts import leaves, once
from polish import market, square, trades
from polish.east import kit, piers, water
from polish.east.clock import clock
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, scatter, shift, tube, turn

TANK = place(52.9, 0, 65.2, 270)                                        # its front looks west; x runs south along it
HIGH = 3.7
CLOCK = (42.2, 30.6, 283)
RILL = [(51.70, 63.4), (50.45, 63.4), (50.45, 38.4), (42.2, 38.4), (42.2, 32.2)]


def run_of(points, mats, card=None):
    """Cards laid head to tail down a line of points: how a jet is drawn. points are (x, y, z), the first where it leaves."""
    out = []
    for M in mats:
        for p, q, w in zip(points, points[1:], np.linspace(1.0, 1.10, len(points) - 1)):
            p, q = np.array(p, dtype=float), np.array(q, dtype=float)
            d = p - q
            long = float(np.linalg.norm(d))
            side = np.array([1.0, 0, 0])
            B = np.eye(4)
            B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = side * 0.10 * w, d * (1 + 0.012 / long), np.cross(side, d / long) * 0.10 * w, q
            out.append(M @ B)
    return out


US = (-2.46, -0.82, 0.82, 2.46)                                         # the four lions' middles
LEAD = 'stone-fish'                                                     # lead new from the fire, blue and dull: 'stone-lead' is a roof's, in courses
DIPS = [(-1.62, 0.016, 0.13), (0.10, 0.012, 0.16), (1.52, 0.022, 0.12), (1.95, 0.014, 0.10), (3.05, 0.012, 0.12), (-2.75, 0.010, 0.2)]      # where jars have been set down for a hundred years


def openings(y):
    """Between what and what a brick would stand in a niche or its arch at height y."""
    if y < 2.05:
        return [(u - 0.58, u + 0.58) for u in US]
    half = math.sqrt(max(0.0, 0.80 ** 2 - (y - 2.05) ** 2))
    return [(u - half, u + half) for u in US] if half > 0.03 else []


def castellum():
    """The tank: a body of cut stone against the aqueduct's foot, a brick front with four niches, in each a lion under a scallop, a trough before them."""
    m = tkit.Model('castellum')
    W, D = 3.4, 3.42
    lay, size, made = square.lay, square.size, square.made
    r = tkit.rng('castellum')
    m.add('stone-ash', block(-W + 0.05, W - 0.05, 0.0, HIGH - 0.4, -0.40, -0.335, bevel=0))      # mortar behind the niches' tiles
    m.add('stone-tufa', tkit.dice(block(-W, W, -0.1, HIGH - 0.35, -D, -0.355, bevel=0), 1.8))
    m.add('stone-travertine', tkit.ring_moulding([(0, -0.1), (0.14, -0.1), (0.14, 0.30), (0.08, 0.40), (0, 0.40)], -W, W, -D, 0))
    ops = [{'u': u, 'w': 1.16, 'y0': 0.40, 'y1': 2.05, 'arch': True} for u in US]
    m.add('stone-brick', geo(parts.wall(2 * W, 0.0, HIGH - 0.35, 0.36, ops, u0=-W)).at(0, 0, -0.004))
    by = {}
    water.bricked(by, shift(0, 0, 0.012), 0.42, HIGH - 0.62, openings, -W + 0.01, W - 0.01, 'front')
    for u in US:
        trades.arch(by, shift(u, 0, 0.030), 0.58, 0.225, 2.05, 21, ('tank', u))
    # the niches: glazed tiles, some of them gone, up to a scallop of marble; a carved slab and the lion on it
    for j, u in enumerate(US):
        for a in range(6):
            for b in range(7):
                x, y = -0.483 + 0.1933 * a, 0.70 + 0.196 * b
                if abs(x) < 0.27 and abs(y - 1.42) < 0.27 or r.random() < 0.07 + 0.10 * (b == 0):
                    continue
                by.setdefault((('stone-glaze-blue', 'stone-glaze-green', 'stone-glaze-blue', 'stone-glaze-blue')[(a + b + j) % 2 + 2 * (r.random() < 0.5)], 'tile'), []).append(shift(u + x, y, -0.318 + 0.004 * r.random()) @ rot('z', 1.6 * (r.random() - 0.5)))
    trades.PIECES.setdefault('tile', lambda: trades.brick_shape(0.186, 0.189, 0.03, 0.010))
    trades.lay(m, 'shell', by)
    trades.finished(m)
    lay(m, 'stone-marble', kit.fine(made('scallop-head', water.shell), 4.0), [shift(u, 2.055, -0.332) for u in US])
    lay(m, 'stone-marble', made('scallop-hinge', ball, 1.0, (0, 0, 0), 2), [shift(u, 2.075, -0.27) @ size(0.075, 0.055, 0.05) for u in US])
    lay(m, 'stone-travertine', made('plaque', lambda: geo(water.plaque())), [shift(u, 1.42, -0.30) @ rot('z', t) for u, t in zip(US, (0.6, -0.4, 0.0, -1.1))])
    sill = made('sill', block, -0.60, 0.60, 0.54, 0.62, -0.34, 0.045, 0.014)
    lay(m, 'stone-travertine', sill, [shift(u, 0, 0) for u in US])
    heads = [(0, 'stone-marble', place(US[0], 1.42, -0.275, 3, 1.16)), (0, 'stone-travertine', place(US[1], 1.43, -0.275, -2, 1.13)), (0, 'stone-bronze', place(US[2], 1.42, -0.275, -3, 1.17) @ rot('z', -2.5)), (0, 'stone-marble', place(US[3], 1.42, -0.275, 4, (1.16, 1.10, 1.16)))]
    for kind, mat, M in heads:
        lay(m, mat, made('lion-%d' % kind, water.lion, kind), M)
    # the third is a cast of the first, set in when that one broke; the fourth had its cheek mended with a plate
    mend = heads[3][2]
    cheek = tkit.geo(loft([[(0.075 + 0.012 * i + dx, -0.150 + 0.028 * k, 0.142 - 0.020 * i - 0.05 * abs(k - 2) ** 1.5 * 0.12) for dx in (0.0, 0.060)] for i, k in ((0, 0), (0, 1), (0, 2), (1, 3))], ring_closed=False, caps=False))
    m.add('stone-copper', cheek.xf(mend))
    lay(m, 'stone-bronze', made('spout', water.spout), [shift(u, 1.285, 0.045) for u in US])
    lay(m, 'stone-bronze', made('rivet', lathe, [(1, 0), (0.8, 0.5), (0, 0.8)], 8), [shift(u + sx * 0.315, 1.42 + sy * 0.315, -0.276) @ rot('x', 90) @ size(0.016) for u in US for sx in (-1, 1) for sy in (-1, 1)])
    # little columns between them, under the stones the arches spring from
    shaft, marble = made('tank-shaft', lambda: water.column_()[0]), made('tank-marble', lambda: water.column_()[1])
    feet = [shift(x, 0.40, 0.075) for x in (-W + 0.12, -1.64, 0.0, 1.64, W - 0.12)]
    for k, M in enumerate(feet):
        lay(m, ('stone-granite', 'stone-glaze-red', 'stone-granite', 'stone-glaze-red', 'stone-granite')[k], shaft, M @ rot('y', 71 * k))
    lay(m, 'stone-marble', marble, feet)
    lay(m, 'stone-travertine', made('impost', block, -0.5, 0.5, 0.0, 0.10, -0.38, 0.10, 0.014), [shift(x, 2.0, 0.0) @ size(0.24 + 0.24 * (abs(x) < 3), 1, 1) @ shift(0.0 if abs(x) < 3 else 0.12 * math.copysign(1, x), 0, 0) for x in (-W + 0.12, -1.64, 0.0, 1.64, W - 0.12)])
    # what is carved over them: dolphins in the corners, a wave along the frieze, eggs under the cornice
    lay(m, 'stone-marble', made('dolphin', square.dolphin), [shift(x, 2.82, 0.012) @ size(s * 0.60, 0.60, 0.60) for x, s in ((-1.64, 1), (1.64, -1))])
    prof = [(0, HIGH - 0.62), (0.08, HIGH - 0.62), (0.10, HIGH - 0.50), (0.05, HIGH - 0.46), (0.05, HIGH - 0.30), (0.14, HIGH - 0.24), (0.27, HIGH - 0.16), (0.27, HIGH - 0.05), (0.20, HIGH), (0, HIGH)]
    m.add('stone-travertine', tkit.ring_moulding(prof, -W, W, -D, 0))
    lay(m, 'stone-marble', made('wave', square.wave), [shift(-W + 0.03 + 0.171 * k, HIGH - 0.455, 0.050) @ size(1.70, 1.75, 1.6) for k in range(40)])
    m.add('stone-travertine', tkit.ring_moulding([(0.10, HIGH - 0.02), (0.10, HIGH + 0.42), (0.13, HIGH + 0.44), (0.13, HIGH + 0.54), (-0.40, HIGH + 0.54), (-0.40, HIGH + 0.44), (-0.34, HIGH + 0.42), (-0.34, HIGH - 0.02)], -W, W, -D + 0.34, 0))      # the tank's rim
    m.add('stone-tufa', block(-W + 0.1, W - 0.1, HIGH - 0.4, HIGH, -D, -0.1, bevel=0))
    m.add('lit-water', block(-W + 0.3, W - 0.3, HIGH, HIGH + 0.36, -D + 0.36, -0.3, bevel=0))
    # the trough, its water a hand below a lip worn hollow
    T0, T1, LEVEL = 0.16, 1.06, 0.465
    m.add('stone-travertine', geo(water.worn_rim([(-0.17, 0.10), (-0.17, 0.0), (0.02, 0.0), (0.06, 0.05), (0.06, 0.12), (0, 0.18), (0, 0.44), (0.035, 0.49), (0.04, 0.585), (0.022, 0.615), (-0.15, 0.62), (-0.17, 0.60)], -W, W, T0, T1, DIPS)))
    m.add('stone-travertine', block(-W + 0.1, W - 0.1, 0.0, 0.2, T0 + 0.1, T1 - 0.1, bevel=0))
    m.add('lit-water', block(-W + 0.14, W - 0.14, 0.2, LEVEL, T0 + 0.14, T1 - 0.14, bevel=0))
    slope = [1.0, 0.985, 1.015, 0.99]
    lay(m, 'lit-water', made('jet', water.jet), [shift(u, 1.283, 0.052) @ size(k) for u, k in zip(US, slope)])
    lands = [0.052 + 1.26 * 0.409 * k for k in slope]
    m.add('lit-spray', scatter(flora.card(1.0), run_of([(0, 0.98, 0.37), (0, 0.72, 0.49), (0, LEVEL + 0.02, 0.575)], [shift(u, 0, 0) for u in US]) + run_of([(0.012, 1.10, 0.29), (0.015, 0.80, 0.445), (0.02, LEVEL + 0.02, 0.545)], [shift(u, 0, 0) for u in US])))
    m.add('lit-splash', scatter(flora.card(1.0), [shift(u, LEVEL - 0.015, z) @ rot('y', 45 * k + 20 * j) @ np.diag([s, h, s, 1.0]) for j, (u, z) in enumerate(zip(US, lands)) for k, s, h in ((0, 0.40, 0.17), (1, 0.34, 0.24), (2, 0.40, 0.15), (3, 0.22, 0.30))]))
    m.add('stone-travertine', geo(join(block(-0.17, -0.09, 0.42, 0.56, 1.02, 1.30, bevel=0.018), block(0.09, 0.17, 0.42, 0.565, 1.02, 1.28, bevel=0.018), block(-0.17, 0.17, 0.36, 0.44, 1.02, 1.30, bevel=0.018))).at(-1.8, 0, 0))      # the lip it runs over by, into the gutter
    m.add('lit-water', block(-1.89, -1.71, 0.43, 0.475, 1.0, 1.295, bevel=0))
    m.add('lit-spray', scatter(flora.card(1.0), run_of([(0, 0.48, 1.28), (0, 0.38, 1.38), (0, 0.18, 1.45), (0, 0.0, 1.47)], [shift(-1.85, 0, 0), shift(-1.80, 0, 0), shift(-1.75, 0, 0.01)])))
    m.add('stone-paving-inset', tkit.slab_grid(-W - 1.3, W + 0.7, T1 + 0.04, T1 + 0.95, 0.0, 8, 1, thick=0.1, joint=0.02, jitter=0.012, seed='trough', stagger=True))
    wet_and_green(m, W, T0, T1, LEVEL)
    left_there(m, W, T0, T1)
    comes_down(m, W, D)
    plumber(m, W)
    m.light((-1.64, 0.62, 1.0), 'lit-window', 300.0, 0.6, 'day')          # what the sunlit ground and the water throw back under the arches
    m.light((1.64, 0.62, 1.0), 'lit-window', 300.0, 0.6, 'day')
    m.light((0, 1.3, 2.7), 'lit-window', 800.0, 1.2, 'day')
    m.light((0, 1.2, 1.4), 'lit-water', 230.0, 1.2, 'night')
    kit.bracket(m, shift(0, 0, 0.012), 0.0, 2.93, 0.66, 330.0)
    return m


def wet_and_green(m, W, T0, T1, LEVEL):
    """What the water has done: lime down from every mouth, green where it never dries, a dark line round the trough, wet on the paving."""
    r = tkit.rng('wet')
    wall = [shift(u + dx, 1.20 - 0.10 * k, -0.312) for u in US for k, dx in enumerate((-0.05, 0.05, 0.0))]
    water.runs(m, 'stone-plaster', [(shift(-W + 0.4 + 0.52 * k + 0.3 * r.random(), HIGH - 0.10, 0.274), 0.12 + 0.2 * r.random(), 0.10 + 0.05 * r.random()) for k in range(12)], 3)      # from the tank's rim, down its cornice
    front = [(shift(x, 0.605, T1 + 0.044), 0.16 + 0.14 * r.random(), 0.16 + 0.38 * r.random()) for x in [d[0] for d in DIPS] + [-3.2, -2.2, 0.75, 2.5]]
    water.runs(m, 'stone-plaster', front, 5)
    water.runs(m, water.WET, [(M @ shift(0.06, 0, 0.002), w * 0.8, h * 0.9) for M, w, h in front[:6]], 6)
    foot = [(-W + 6.8 * r.random(), 0.0, T1 + 0.055 + 0.03 * r.random(), 0.05 + 0.07 * r.random() ** 2, 0.05 + 0.04 * r.random()) for _ in range(34)]
    sills = [(u + 1.04 * (r.random() - 0.5), 0.622, -0.27 + 0.10 * r.random(), 0.04 + 0.06 * r.random(), 0.045) for u in US for _ in range(5)]
    waterline = [(x, LEVEL + 0.004, T1 - 0.176, 0.05 + 0.06 * r.random(), 0.035) for x in (-W + 0.25 + 0.43 * k + 0.25 * r.random() for k in range(15))]
    back = [(x, 0.615, T0 - 0.01, 0.05 + 0.04 * r.random(), 0.05) for x in (-2.95, -2.05, -1.2, -0.35, 0.5, 1.3, 2.05, 2.9)]
    lip = [(-1.8 + dx, y, z, w, 0.05) for dx, y, z, w in ((-0.16, 0.36, 1.31, 0.07), (0.15, 0.37, 1.30, 0.06), (0.0, 0.30, 1.12, 0.10), (-0.10, 0.18, 1.10, 0.10), (0.12, 0.10, 1.12, 0.09))]
    rim = [(-W + 0.3 + 6.3 * r.random(), HIGH + 0.53, 0.02 + 0.09 * r.random(), 0.06 + 0.08 * r.random(), 0.05) for _ in range(12)]
    water.moss(m, foot + sills + waterline + back + lip + rim, 1)
    water.patches(m, water.WET, [(shift(x, 0.0035, z) @ rot('y', yaw), a, b) for x, z, yaw, a, b in ((-1.45, 1.42, 10, 0.34, 0.17), (1.55, 1.42, 60, 0.24, 0.30), (0.1, 1.36, 0, 0.30, 0.13), (2.55, 1.62, 20, 0.22, 0.14), (-2.7, 1.45, 5, 0.28, 0.16))])


def left_there(m, W, T0, T1):
    """What those who draw water have left: jars by the trough and one on its lip, a bucket on its rope, a cup on a chain, and on the ledge behind what was given for the water."""
    square.set_jar(m, 'hydria', 1.52, T1 - 0.055, 0.558, 1.08, 200, mat='stone-clay')
    square.set_jar(m, 'hydria', 2.82, T1 + 0.25, -0.038, 1.2, 100, mat='stone-glaze-honey')
    square.set_jar(m, 'oil', 3.24, T1 + 0.30, -0.012, 0.80, 10, lean=(0, 6), mat='stone-clay')
    square.bucket(m, place(0.62, 0.0, T1 + 0.27, 25))
    lay, size, made = square.lay, square.size, square.made
    # the cup: bronze, on a chain from a ring in the wall
    by = {}
    trades.chain(by, (-0.72, 1.02, 0.03), (-0.60, 0.665, 0.10), 0.030, 0.0, 'stone-bronze')
    trades.chain(by, (-0.60, 0.665, 0.10), (-0.40, 0.632, 0.06), 0.030, 0.0, 'stone-bronze')
    trades.lay(m, 'shell', by)
    m.add('stone-bronze', geo(lathe([(0, 0.0), (0.030, 0.0), (0.032, 0.008), (0.018, 0.016), (0.042, 0.040), (0.049, 0.080), (0.046, 0.080), (0.036, 0.042), (0, 0.022)], 22)).xf(shift(-0.36, 0.625, 0.055)))
    m.add('stone-bronze', geo(turn(lathe([(0.018, -0.006), (0.026, 0.0), (0.018, 0.006)], 14), 'x', 90)).xf(shift(-0.72, 1.035, 0.035)))
    # given for the water: lamps, coins, a posy, a little jug, a horse of clay
    for x, z, yaw, mat in ((0.24, 0.06, 40, 'stone-clay'), (0.41, 0.02, 160, 'stone-glaze-honey'), (2.03, 0.04, -50, 'stone-clay')):
        lay(m, mat, made('oil-lamp', oil_lamp), place(x, 0.618, z, yaw))
        lay(m, 'lit-ember', made('wick', lathe, [(0, 0), (0.0085, 0.008), (0.0075, 0.020), (0, 0.040)], 8), place(x, 0.618, z, yaw) @ shift(0, 0.034, 0.083), 'night')
    lay(m, 'stone-gold', made('coin', square.coin), [shift(x, 0.622 + 0.002 * (k % 2), z) @ rot('y', 50 * k) @ size(0.014, 0.016, 0.014) for k, (x, z) in enumerate(((0.31, 0.10), (0.335, 0.075), (0.12, 0.09), (2.15, 0.09), (2.19, 0.07), (-1.9, 0.08), (-1.86, 0.10)))])
    square.wreath(m, place(1.18, 0.625, 0.055, 0) @ rot('x', 8), 0.105, 3)
    b = market.Lay(m, 'tank')
    b.put('cup', 2.24, 0.62, 0.05, 200, 1.0, 'stone-glaze-red', 'shell')
    b.put('bowl', -3.0, 0.62, 0.045, 0, 0.85, 'stone-glaze-red', 'shell')
    b.put('fig', -3.02, 0.645, 0.05, 0, 0.9, None, 'shell')
    b.put('fig', -2.97, 0.645, 0.03, 90, 0.8, None, 'shell')
    b.done()
    trades.finished(m)
    m.light((0.33, 0.80, 0.16), 'lit-window', 60.0, 0.05, 'night')


def oil_lamp():
    """A clay lamp as long as a hand: a round body dished on top, its nose along +z, a ring to hold it by."""
    g = geo(lathe([(0, 0), (0.026, 0), (0.030, 0.004), (0.041, 0.016), (0.040, 0.027), (0.032, 0.032), (0.028, 0.028), (0, 0.025)], 22))
    nose = geo(loft([[(x * w, y * h + 0.004, z) for x, y in ((-1, 0.15), (-0.7, 0), (0.7, 0), (1, 0.15), (0.8, 1), (-0.8, 1))] for z, w, h in ((0.026, 0.020, 0.024), (0.055, 0.013, 0.024), (0.080, 0.016, 0.028), (0.094, 0.010, 0.026))]))
    ring = geo(tube([(0, 0.026, -0.034), (0, 0.045, -0.046), (0, 0.044, -0.064), (0, 0.024, -0.062), (0, 0.016, -0.042)], 0.0055, 6))
    return tkit.merge([g, nose, ring])


def comes_down(m, W, D):
    """What comes down: a stone lip let into the channel's side, and the fall, broken into threads; and the fern that lives on it."""
    m.add('stone-travertine', join(block(-0.62, 0.62, 9.72, 9.94, -3.62, -2.78, bevel=0.03), block(-0.62, -0.44, 9.94, 10.24, -3.62, -2.82, bevel=0.02), block(0.44, 0.62, 9.94, 10.24, -3.62, -2.82, bevel=0.02), *[prism([(-3.52, 9.72), (-3.0, 9.72), (-3.52, 9.14)], s * 0.44 - 0.09, s * 0.44 + 0.09, 'x', 0.0) for s in (-1, 1)]))
    m.add('lit-water', block(-0.44, 0.44, 9.94, 10.06, -3.6, -2.80, bevel=0))
    r = tkit.rng('fall')
    falls = []
    y0, y1 = 10.06, HIGH + 0.36
    for layer in range(4):                                               # it leaves the lip in a sheet, comes apart as it falls, and arrives as rain
        for k in range(6):
            x = -0.38 + 0.76 * (k + r.random()) / 6
            cut = [y0 - 0.02, y0 - 1.0 - 1.1 * r.random(), y0 - 2.8 - 1.2 * r.random(), y1]
            drift = 0.55 * (r.random() - 0.5) + 0.35 * x
            stop = 3 if layer < 2 or r.random() < 0.5 else 2
            for n, (a, b) in enumerate(list(zip(cut, cut[1:]))[:stop]):
                ua, ub = [(y0 - y) / (y0 - y1) for y in (a, b)]
                za, zb = [-2.80 + (0.36 + 0.07 * layer) * math.sqrt(max(0.0, u)) + 0.04 * layer for u in (ua, ub)]
                M = np.eye(4)
                M[:3, 0] = [(0.30, 0.22, 0.15)[n] * (0.7 + 0.7 * r.random()), 0, 0.10 * (r.random() - 0.5)]
                M[:3, 1] = [drift * (ua ** 1.5 - ub ** 1.5), a - b + 0.05, za - zb]
                M[:3, 2] = [0, 0, 0.16]
                M[:3, 3] = [x + drift * ub ** 1.5, b - 0.03, zb]
                falls.append(M)
    m.add('lit-fall', scatter(flora.card(1.0), falls))
    m.add('lit-splash', scatter(flora.card(1.0), [place(-0.65 + 1.3 * r.random(), y1 - 0.03, -2.42 + 0.42 * (r.random() - 0.5), 180 * r.random()) @ np.diag([0.7, 0.30 + 0.35 * r.random(), 0.7, 1.0]) for _ in range(18)]))
    lumps = [(-0.75, 9.50, -3.1, 0.24, 0.9), (0.72, 9.42, -3.12, 0.28, 1.0), (-1.9, HIGH + 0.38, 0.02, 0.24, 0.6), (-2.5, HIGH + 0.30, 0.06, 0.32, 0.8), (1.3, HIGH + 0.36, 0.04, 0.22, 0.6), (3.2, HIGH + 0.34, -0.5, 0.34, 0.8), (3.42, 2.6, -1.1, 0.30, 1.1), (-3.42, 2.3, -0.8, 0.26, 1.0)]
    m.add('stone-sprig-box', scatter(leaves(), [place(x + dx, y - 0.10 * k, z, 130 * k + 50 * x) @ np.diag([2.1 * s, 2.1 * s * t, 1.7 * s, 1.0]) @ shift(0, -0.45, 0) for x, y, z, s, t in lumps for k, dx in enumerate((-0.12, 0.16))]))
    m.add('stone-blade-grass', scatter(flora.card(1.0), [place(x, -0.05, z, 360 * r.random()) @ np.diag([0.6, 0.22 + 0.25 * r.random(), 0.6, 1.0]) for x, z in [(-W - 0.2 - 0.3 * r.random(), -D * r.random()) for _ in range(9)] + [(W + 0.2 + 0.3 * r.random(), -D * r.random()) for _ in range(9)]]))
    import districts.east_stage as stage                                 # a dolphin from the odeon's mason on the rim
    m.add('stone-marble', scatter(once('dolphin', stage.dolphin), [place(W - 0.45, HIGH + 0.53, -0.32, 205, 0.92), place(W - 0.45, HIGH - 0.9, -1.8, 0, 0.01)]))


def plumber(m, W):
    """The plumber's place: three pipes out of the tank's side, the length being joined on its trestles, a sheet part rolled, the pot on its coals, and his tools where he put them down."""
    lay, size, made = square.lay, square.size, square.made
    r = tkit.rng('plumber')
    wiped, collar = made('wiped', water.wiped), made('collar', water.collar)
    along_x = rot('y', 90)
    for k in range(3):
        z = -0.62 - 0.42 * k
        m.add(LEAD, geo(water.lead([(W - 0.05, 0.75, z), (W + 0.24, 0.75, z), (W + 0.36, 0.73, z), (W + 0.45, 0.65, z), (W + 0.49, 0.52, z), (W + 0.52, 0.26, z), (W + 0.58, 0.14, z), (W + 0.70, 0.075, z), (W + 0.84, 0.062, z), (W + 1.9 - 0.2 * k, 0.066, z + 0.012), (W + 3.0 - 0.35 * k, 0.062, z), (W + 3.4 - 0.35 * k, 0.03, z), (W + 3.6 - 0.35 * k, -0.12, z)], 0.062, 12)))
        lay(m, LEAD, wiped, shift(W + 1.25 + 0.2 * (k == 1), 0.064, z) @ along_x)
    lengths = made('lead-length', lambda: geo(water.lead([(0, 0, z) for z in (0, 0.35, 0.9, 1.45, 2.0)], 0.062, 14)))
    lay(m, LEAD, lengths, shift(3.95, 0.86, 0.42) @ along_x @ size(1, 1, 1.05))
    lay(m, LEAD, wiped, shift(4.98, 0.86, 0.42) @ along_x @ size(1.03, 1.03, 0.78))
    lay(m, LEAD, collar, [shift(x, 0.862, 0.42) @ along_x for x in (4.32, 5.64)])
    for x, s in ((4.30, 1), (5.72, 2)):
        water.trestle(m, shift(x, 0.0, 0.42) @ rot('y', 0), 0.38, 0.80, 0.30, s)
    lay(m, LEAD, lengths, [place(6.55 + 0.15 * k + 0.07 * j, 0.034 + 0.115 * j, -2.2, 1.5 * (r.random() - 0.5)) @ rot('z', 90 * r.random() - 45) for j in range(2) for k in range(3 - j)])
    m.add('stone-timber', [block(6.42, 7.08, -0.02, -0.0, z - 0.05, z + 0.05, bevel=0.004) for z in (-1.9, -0.6)])
    # the sheet, part rolled round its rod, on two boards; shears and a mallet by it
    S = place(5.05, 0.0, 1.22, 84)
    b = market.Lay(m, 'plumber')
    b.build('stone-wood-grey', [market.stick((x, 0.012, -0.46), (x + dx, 0.012, 0.46), 0.17, 0.030) for x, dx in ((-0.22, 0.01), (-0.03, -0.01), (0.16, 0.02))], 'shell', S)
    curl = [(0.30, 0.031), (0.10, 0.031), (-0.06, 0.032)] + [(-0.10 - 0.0 + (0.052 + 0.003 * k) * math.sin(-a), 0.034 + 0.055 - (0.052 + 0.003 * k) * math.cos(a)) for k, a in enumerate(np.linspace(0.0, 5.2, 13))]
    m.add(LEAD, geo(square.ribbon([(0, y, x) for x, y in curl], 0.62, 0.006, (1, 0, 0))).xf(S @ rot('y', 90)))
    m.add('stone-timber-dark', geo(turn(lathe([(0, -0.44), (0.036, -0.43), (0.040, 0.0), (0.036, 0.43), (0, 0.44)], 14), 'x', 90)).xf(S @ shift(-0.10, 0.082, 0)))
    water.mallet(m, S @ place(0.36, 0.0, -0.20, -60))
    # the pot the lead is melted in, over its coals
    P = shift(6.5, 0, 0.75)
    B = P @ shift(0, 0.34, 0) @ size(0.74) @ shift(0, -1.03, 0)
    lay(m, 'stone-iron', made('bowl', square.fire_bowl), B)
    lay(m, 'stone-soot', made('soot', square.soot_in), B)
    legs = made('pot-leg', lambda: geo(tube([(0, -0.012, 0.262), (0, 0.004, 0.245), (0, 0.10, 0.205), (0, 0.32, 0.165), (0, 0.44, 0.205)], [0.020, 0.013, 0.012, 0.012, 0.014], 9)))
    lay(m, 'stone-iron', legs, [P @ rot('y', 20 + 120 * k) for k in range(3)])
    coal = made('coal', square.coal)

    def spot(q, lift, wide=0.165):
        a, d = r.random() * TAU, wide * math.sqrt(r.random())
        return P @ shift(d * math.sin(a), 0.505 + lift + 0.030 * (1 - d / wide), d * math.cos(a)) @ rot('y', 360 * r.random()) @ rot('x', 360 * r.random()) @ size(q * (0.7 + 0.6 * r.random()))
    m.add('stone-ash', geo(lathe([(0.195, 0.500), (0.12, 0.518), (0, 0.524)], 18)).xf(P))
    lay(m, 'lit-ember', coal, [spot(0.026, 0.012) for _ in range(26)])
    lay(m, 'stone-soot', coal, [spot(0.028, 0.016) for _ in range(20)])
    m.add('lit-blaze', props.flames(0.13, 0.17, 5, 'plumber').xf(P @ shift(0, 0.52, 0)))
    m.add('stone-iron', geo(lathe([(0.245, 0.612), (0.258, 0.612), (0.258, 0.626), (0.245, 0.626), (0.245, 0.612)], 26)).xf(P))      # a ring on three feet over the rim, the pot in it
    m.add('stone-iron', [geo(tube([(0.125 * math.sin(a), 0.655, 0.125 * math.cos(a)), (0.25 * math.sin(a), 0.62, 0.25 * math.cos(a))], 0.009, 7)).xf(P) for a in (0.2, 0.2 + TAU / 3, 0.2 + 2 * TAU / 3)])
    m.add('stone-iron', geo(join(lathe([(0, 0.610), (0.07, 0.614), (0.118, 0.640), (0.142, 0.690), (0.146, 0.745), (0.160, 0.758), (0.162, 0.770), (0.152, 0.775), (0.136, 0.762), (0.132, 0.70), (0, 0.66)], 28), *[tube([(s * 0.150, 0.735, -0.030), (s * 0.196, 0.748, -0.026), (s * 0.196, 0.748, 0.026), (s * 0.150, 0.735, 0.030)], 0.0085, 7) for s in (-1, 1)])).xf(P))
    m.add('stone-glass', geo(lathe([(0.137, 0.735), (0.10, 0.7385), (0, 0.739)], 24)).xf(P))
    m.add(LEAD, trades.sheet(lambda u, v: ((u - 0.035, 0.7400, v + 0.02), (0, 1, 0)), lambda a: 0.075, 5, (0.6, 1.0), 16, 0.5, 0.002).xf(P))      # the skin on it, drawn to one side
    m.add('stone-iron', geo(join(tube([(0.02, 0.735, 0.03), (0.10, 0.80, 0.06), (0.25, 0.905, 0.12), (0.36, 0.99, 0.165)], [0.007, 0.007, 0.0075, 0.009], 8), move(lathe([(0, 0.0), (0.030, 0.006), (0.040, 0.030), (0.036, 0.030), (0.026, 0.012), (0, 0.007)], 16), 0.005, 0.722, 0.022))).xf(P))
    m.add('stone-wood-worn', geo(tube([(0.33, 0.966, 0.153), (0.44, 1.050, 0.195)], [0.014, 0.016], 9)).xf(P))
    m.light((6.5, 0.95, 0.95), 'lit-fire', 90.0, 0.2, 'night')
    # pigs of lead, tallow in its pot, the cloth he wipes with, what has dripped
    b.put('folded', 5.72, 0.80, 0.30, 30, 0.42, 'stone-cloth-cream', 'shell')
    b.done()
    dripped = made('drip', water.drip)
    kit.footed(m, [(4.30, 0.42, 0.16, 0.28, 0), (5.72, 0.42, 0.16, 0.28, 0), (6.5, 0.75, 0.24, 0.24, 0), (6.85, -1.2, 0.28, 1.0, 0), (5.05, 1.22, 0.46, 0.34, 0), (W + 1.7, -1.04, 1.1, 0.5, 0)], y=-0.022)
    m.light((4.9, 1.75, 1.25), 'lit-window', 90.0, 0.2, 'night')


def kerb_stone(long, seed):
    """A stone of the gutter's edge along z, a quarter of a metre wide, its top at 0 and trodden, its arrises gone round, a corner off it."""
    r = tkit.rng(('gutter', seed))
    zs = [-long / 2, -long / 2 + 0.018, *[long * (k / 4 - 0.5) + 0.04 * (r.random() - 0.5) for k in (1, 2, 3)], long / 2 - 0.018, long / 2]
    rings = []
    for i, z in enumerate(zs):
        q = 0.016 if i in (0, len(zs) - 1) else 0.0
        a, b = (0.016 + 0.030 * r.random() ** 2 + (0.045 if r.random() < 0.22 else 0.0) for _ in range(2))
        h = -q - 0.010 * r.random() - 0.010 * math.cos(math.pi * z / long) ** 2
        w0, w1 = -0.125 + q + 0.012 * r.random(), 0.125 - q - 0.012 * r.random()
        rings.append([(w0, -0.17, z), (w0, h - a, z), (w0 + 0.3 * a, h - 0.3 * a, z), (w0 + a, h, z), (w1 - b, h, z), (w1 - 0.3 * b, h - 0.3 * b, z), (w1, h - b, z), (w1, -0.17, z)])
    return loft(rings)


def rill():
    """The gutter the trough runs over into, all the way to the clock: two lines of worn stones, no two of a length, moss between them, leaves and sticks
    on the water; where the flagged way goes over it, three slabs lie across."""
    m = tkit.Model('rill')
    r = tkit.rng('rill')
    lay, size, made = square.lay, square.size, square.made
    longs = (0.48, 0.64, 0.82, 1.02)
    stones, water_, tufts, grown, drift = {}, [], [], [], []
    slabs = [(43.12, 38.40, 4, 0.80, 0.98), (42.24, 38.30, -38, 0.98, 0.94), (42.22, 37.36, 92, 0.78, 0.96)]
    crossed = lambda x, z, more=0.0: any(math.hypot(x - a, z - b) < 0.52 + more for a, b, *_ in slabs)      # noqa: E731
    for i, ((ax, az), (bx, bz)) in enumerate(zip(RILL, RILL[1:])):
        long = math.hypot(bx - ax, bz - az)
        yaw = math.degrees(math.atan2(bx - ax, bz - az))
        G = place(ax, 0, az, yaw)
        bend = lambda j: math.copysign(1.0, (RILL[j + 1][0] - RILL[j][0]) * G[0, 0] + (RILL[j + 1][1] - RILL[j][1]) * G[2, 0])      # noqa: E731, B023 (which side of this length the next, or the last, lies on)
        for s in (-1, 1):                                                # outside a corner the kerb runs on, inside it stops short: the channel turns between
            z = -(-0.27 if s == -bend(i - 1) else 0.27) - 0.12 * (s != -bend(i - 1)) if i else 0.0
            end = long + ((-0.27 if s == bend(i + 1) else 0.39) if i < len(RILL) - 2 else 0.0)
            while z < end - 0.05:
                k = int(4 * r.random())
                d = min(longs[k] * (0.9 + 0.2 * r.random()), end - z)
                if end - z - d < 0.25:
                    d = end - z
                k = min(range(4), key=lambda j: abs(longs[j] - d))
                x, _, w = (G @ [s * 0.27, 0, z + d / 2, 1])[:3]
                low = 0.036 if crossed(x, w, 0.9) else 0.0
                if not crossed(x, w, -0.04):
                    A = G @ place(s * (0.268 + 0.014 * r.random()), 0.066 - 0.030 * r.random() - low, z + d / 2, 2.6 * (r.random() - 0.5) + 180 * (r.random() < 0.5)) @ rot('z', 5.0 * (r.random() - 0.5)) @ rot('x', 1.4 * (r.random() - 0.5)) @ size(1.0, 1.0, (d - 0.016) / longs[k])
                    stones.setdefault((('stone-travertine', 'stone-travertine', 'stone-tufa', 'stone-granite')[int(4 * r.random())], k), []).append(A)
                    if r.random() < 0.62:
                        grown.append((*(G @ [s * (0.165 + 0.21 * r.random()), 0.030 - low, z + 0.01, 1])[:3], 0.025 + 0.045 * r.random(), 0.05))
                    if r.random() < 0.55:
                        grown.append((*(G @ [s * 0.150, 0.012, z + d * r.random(), 1])[:3], 0.03 + 0.05 * r.random(), 0.035))
                    if r.random() < 0.30:
                        grown.append((*(G @ [s * 0.41, -0.026, z + d * r.random(), 1])[:3], 0.05 + 0.07 * r.random(), 0.05))
                z += d
        a, b = -0.15 if i else 0.0, long + (0.15 if i < len(RILL) - 2 else 0.0)
        water_.append(geo(tkit.dice(block(-0.15, 0.15, -0.09, 0.008, a, b, bevel=0), 2.0)).xf(G))
        for _ in range(int(long * 1.0)):                                 # it grows where the kerb leaks, in bunches
            z = long * r.random()
            for _ in range(1 + int(3 * r.random() ** 2)):
                x, _, w = (G @ [r.choice((-1, 1)) * (0.45 + 0.16 * r.random()), 0, z + 0.3 * r.random(), 1])[:3]
                if not crossed(x, w, 0.7):
                    tufts.append(place(x, -0.05, w, 360 * r.random()) @ np.diag([0.30, 0.10 + 0.30 * r.random() ** 2, 0.30, 1.0]))
        for _ in range(int(long * 2.4)):
            drift.append(G @ place(0.24 * (r.random() - 0.5), 0.0095, long * r.random() ** 1.0, 360 * r.random()) @ size(0.045 + 0.03 * r.random(), 0.045, 0.05 + 0.04 * r.random()))
    for (mat, k), mats in stones.items():
        lay(m, mat, made('gutter-%d' % k, kerb_stone, longs[k], k), mats)
    m.add('lit-water', water_)
    leaf = made('leaf', square.leaf)
    for j, mat in enumerate(('stone-leaf-olive', 'stone-straw', 'stone-bark')):
        lay(m, mat, leaf, drift[j::3])
    m.add('stone-bark', [geo(tube([(x, 0.012, z), (x + 0.10, 0.018, z + 0.12), (x + 0.13, 0.014, z + 0.27)], [0.006, 0.005, 0.003], 5)) for x, z in ((50.36, 58.3), (50.40, 46.9))])
    water.moss(m, grown, 1)
    m.add('stone-blade-grass', scatter(flora.card(1.0), tufts))
    # the slabs to cross by, let in level with the way
    m.add('stone-basalt', [geo(slab_(w, d, k)).xf(place(x, 0.020 - 0.004 * k, z, yaw)) for k, (x, z, yaw, w, d) in enumerate(slabs)])
    water.patches(m, water.WET, [(place(50.02, -0.024, 61.8, 0), 0.20, 0.10), (place(50.45, 0.0, 63.86, 0), 0.24, 0.10)])
    return m


def slab_(w, d, seed):
    """A flat stone w by d, its top at 0, its outline broken and its middle worn."""
    r = tkit.rng(('slab', seed))
    pts = []
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        for t in ((0.86, 1.0), (1.0, 0.82)) if sx * sz < 0 else ((1.0, 0.84), (0.84, 1.0)):
            pts.append((sx * w / 2 * t[0] * (1 - 0.05 * r.random()), sz * d / 2 * t[1] * (1 - 0.05 * r.random())))
    pts = sorted(pts, key=lambda p: math.atan2(p[1] / d, p[0] / w))
    ring = lambda k, y: [(x * k, y, z * k) for x, z in pts]              # noqa: E731
    return loft([ring(1.02, -0.10), ring(1.0, -0.016), ring(0.965, -0.003), ring(0.80, 0.0), ring(0.40, -0.006)])


def all_():
    I = np.eye(4)
    x, z, yaw = CLOCK
    return [(castellum(), TANK, None, 'east-yards'), (rill(), I, None, 'east-green'), (clock(), place(x, 0, z, yaw), None, 'east-yards'), (piers.skins(), I, None, 'east-yards')]
