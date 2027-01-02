# What stands along the street from the piazza to the gate: the card seller's table and slate, the auction's urn, the draper's trestle, the day's
# news, the two notices on the garden's wall, baskets and crates before the shops, the cart, what hangs across, what lies in the gutters, and what
# is left at the ancestors' wall and under the old olive, where the street begins.
#
# In the town's frame, y = 0 the open ground, the footways FOOT over it. A thing a visitor would walk into has its solid in
# src/world/village/districts/south.js. A hundred cards, eighty figs and forty pegs are a card, a fig and a peg laid by matrix (lay()).
import itertools
import math

import bpy  # noqa: F401
import numpy as np

import detail
import flora
import parts
import props
import sculpt
import tkit
from polish import fresco, fronts, market, square, trades, walls
from polish.fronts import GLAZE, lay, proto, sized, torus
from polish.south import whole
from polish.south.houses import FOOT, HUES, card, carton
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, move, place, prism, rot, scatter, shift, tube, turn

kit = tkit.kit
WALL = 5.7                                                          # the garden's wall, its street face
GONE = ('detail-news', 'detail-notices', 'detail-cards', 'detail-bids', 'detail-draper', 'detail-goods', 'detail-road', 'detail-verge')
STONE, IRON = 'stone-travertine', 'stone-iron'


def cloth(at, nu, nv, thick):
    """walls.sheet(), as arrays."""
    return geo(walls.sheet(at, nu, nv, thick))


def put(m, what, M, mat=None, layer='shell'):
    """One of the shops' goods (fronts.goods()) set down by M."""
    made = fronts.goods()[what]
    lay(m, mat or made[0], made[1], M if isinstance(M, list) else [M], layer)


def lamp(m, M, size=1.0, watts=60.0):
    """A clay lamp; after hours it burns, and what is by it is lit."""
    put(m, 'lamp', M @ sized(size, size, size))
    lay(m, 'lit-ember', proto('flame', fronts.flame), [M @ sized(size, size, size) @ shift(0.094, 0.034, 0)], 'night')
    if watts:
        m.light((M @ np.array([0.10, 0.30, 0.0, 1.0]))[:3], 'lit-window', watts, 0.06, 'night')


def trestle(m, F, x0, x1, z0, z1, top, mat='stone-wood-worn', boards=4, seed=0):
    """Loose boards on two trestles, each its own length, their ends worn."""
    r = tkit.rng(('trestle', seed))
    wide = (z1 - z0) / boards
    made = []
    for k in range(boards):
        a, b = x0 - 0.04 * r.random(), x1 + 0.04 * r.random()
        made.append(walls.bar([(z0 + wide * k + 0.003, top - 0.036), (z0 + wide * (k + 1) - 0.003, top - 0.036), (z0 + wide * (k + 1) - 0.003, top - 0.006), (z0 + wide * (k + 1) - 0.009, top), (z0 + wide * k + 0.009, top), (z0 + wide * k + 0.003, top - 0.006)], walls.spread(a, b, 5), 'x', 0.003, (seed, k)))
    m.add(mat, geo(join(*made)).xf(F))
    legs = []
    for x in (x0 + 0.22, x1 - 0.22):
        legs.append(block(x - 0.035, x + 0.035, top - 0.105, top - 0.036, z0 + 0.02, z1 - 0.02, bevel=0.006))
        for sz, z in ((-1, z0), (1, z1)):
            for sx in (-1, 1):
                legs.append(tube([(x + sx * 0.015, top - 0.08, z - sz * 0.07), (x + sx * 0.11, 0.0, z + sz * 0.03)], [0.021, 0.018], 8))
        legs.append(block(x - 0.012, x + 0.012, top * 0.40, top * 0.40 + 0.045, z0 + 0.0, z1 - 0.0, bevel=0.004))
    m.add('stone-timber', geo(join(*legs)).xf(F))


def words(rows, wide, line, seed, high=0.50):
    """A page of writing in its own frame, as south_street.strokes() has it but that a word is letters: [(which word, 4x4)]. None can be read."""
    r = tkit.rng(('words', seed))
    out = []
    for k in range(rows):
        x, end = 0.0, wide * (1.0 if (k + 1) % 6 else 0.45 + 0.4 * r.random())
        while x < end - 1.2 * line:
            n = int(5 * r.random())
            long = min(end - x, line * (0.9, 1.5, 2.1, 2.8, 3.5)[n] * r.uniform(0.9, 1.1))
            out.append((n, shift(x, -line * (k + 0.72), 0) @ np.diag([long, line * high, 1.0, 1.0])))
            x += long + line * 0.42
    return out


def written(M, spots, lie, seed=0):
    """words() set down on a page that is not flat. M: the page's frame, x across it, y up, z toward who reads; lie(x): how high the page is there. A hand
    does not keep quite to the line."""
    r, out = tkit.rng(('written', seed)), []
    for n, S in spots:
        a, b = S[0, 3], S[0, 3] + S[0, 0]
        h, k = lie(a), lie(b)
        over = max(0.0, *[lie(a + (b - a) * t) - h - (k - h) * t for t in (0.25, 0.5, 0.75)])
        out.append((n, M @ shift(a, h + over + 0.0006, -S[1, 3] + 0.10 * S[1, 1] * r.gauss(0, 1)) @ rot('z', math.degrees(math.atan2(k - h, b - a))) @ rot('x', -90) @ rot('z', 1.2 * r.gauss(0, 1)) @ np.diag([S[0, 0], S[1, 1], 1.0, 1.0])))
    return out


def word(n):
    """A word 1 long and 1 to the head of its small letters: a stem or two a letter, some joined over or under, some rising, some hanging."""
    r, V = tkit.rng(('word', n)), []
    count = (2, 4, 5, 7, 9)[n]
    w = 1.0 / count
    thin = 0.26 * w

    def bar_(x0, x1, y0, y1):
        V.append([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)])
    for k in range(count):
        x, kind = k * w, int(5 * r.random())
        bar_(x, x + thin, (0.0, 0.0, -0.45, 0.0, 0.0)[kind], (1.0, 1.55, 1.0, 1.0, 1.0)[kind])
        if kind != 4:
            bar_(x + 0.46 * w, x + 0.46 * w + thin, 0.0, 1.0)
        if kind in (0, 2, 3):
            bar_(x + thin, x + 0.46 * w, 0.80, 1.0)
        if kind in (1, 2, 4):
            bar_(x + thin, x + (0.46 if kind != 4 else 0.70) * w, 0.0, 0.20)
    P = np.array(V, dtype=float).reshape(-1, 3)
    return tkit.Geo(P, np.array([(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(V))]).ravel(), np.full(len(V), 4))


def write_(m, mat, spots):
    """[(which word, 4x4)] set down in ink."""
    for n in range(5):
        at = [M for k, M in spots if k == n]
        if at:
            lay(m, mat, proto(('word', n), lambda: word(n)), at)


# -- the card seller

def cards(m):
    """The card seller's table: a hundred painted cards in racks on a sloping board, cartons to go through, packets in a bowl, and a slate of what each has done of late."""
    F = place(-3.62, FOOT, 104.1, 90)
    r = tkit.rng('cards')
    legs = [tube([(sx * 0.70, 0, sz * 0.32), (sx * 0.66, 0.80, sz * 0.27)], [0.020, 0.026], 10) for sx in (-1, 1) for sz in (-1, 1)]
    legs += [block(-0.70, 0.70, 0.20, 0.226, -0.27, 0.27, bevel=0.006), *[block(s * 0.68 - 0.014, s * 0.68 + 0.014, 0.17, 0.205, -0.30, 0.30, bevel=0.004) for s in (-1, 1)], *[block(-0.70, 0.70, 0.66, 0.735, s * 0.27 - 0.012, s * 0.27 + 0.012, bevel=0.004) for s in (-1, 1)]]
    m.add('stone-timber', geo(join(*legs)).xf(F))
    T = F @ shift(0, 0.90, 0) @ rot('x', 22)
    tray = [block(-0.80, 0.80, -0.024, 0.0, -0.40, 0.40, bevel=0.004), *[block(s * 0.80 - 0.013, s * 0.80 + 0.013, -0.030, 0.052, -0.415, 0.415, bevel=0.005) for s in (-1, 1)], *[block(-0.80, 0.80, -0.030, y, z - 0.012, z + 0.012, bevel=0.005) for z, y in ((-0.405, 0.055), (0.405, 0.040))]]
    tray += [block(-0.785, 0.785, 0.0, 0.017, z - 0.007, z + 0.007, bevel=0.003) for z in (-0.240, -0.080, 0.080, 0.240)]
    m.add('stone-wood-red', geo(join(*tray)).xf(T))
    m.add('stone-cloth-blue', geo(block(-0.788, 0.788, -0.001, 0.0035, -0.395, 0.395, bevel=0)).xf(T))
    n = 0
    for row in range(5):                                                # propped against the slats, so each row tips a little more than the board
        for k in range(12):
            if r.random() < 0.07:
                continue
            n += 1
            G = T @ place(-0.717 + 0.1305 * k + 0.006 * (r.random() - 0.5), 0.010 + 0.004 * r.random(), -0.322 + 0.160 * row, 5 * (r.random() - 0.5)) @ rot('x', 4.5 + 3 * r.random()) @ sized(1.42, 1.3, 1.42)
            card(m, G, HUES[(n * 5 + row) % 8], ('tray', n))
    for k, (x, z, hue) in enumerate(((-0.46, 0.02, 0), (-0.46, -0.13, 4), (-0.46, 0.15, 2), (0.02, 0.04, 1), (0.02, -0.12, 6))):      # and under it, what nobody has sorted
        carton(m, F @ place(x, 0.226, z, 3 * (r.random() - 0.5), 1.15), HUES[hue])
    B = F @ shift(0.48, 0.226, 0.02)
    square.basket(m, B, 0.15, 0.13, handle=False)
    lay(m, 'stone-paint-red', proto('packet', lambda: join(block(-0.034, 0.034, 0, 0.007, -0.052, 0.052, bevel=0.003), block(-0.036, 0.036, 0.001, 0.006, -0.060, -0.052, bevel=0), block(-0.036, 0.036, 0.001, 0.006, 0.052, 0.060, bevel=0))), [B @ place(0.055 * math.sin(2.4 * k), 0.095 + 0.009 * k, 0.055 * math.cos(2.4 * k), 70 * k) @ rot('x', 20 * math.sin(3 * k)) for k in range(0, 9, 2)])
    lay(m, 'stone-glaze-blue', proto('packet', None), [B @ place(0.055 * math.sin(2.4 * k), 0.095 + 0.009 * k, 0.055 * math.cos(2.4 * k), 70 * k) @ rot('x', 20 * math.sin(3 * k)) for k in range(1, 9, 2)])
    # a dish for the coins, on a bracket at the table's end; a cloth over the corner
    D = F @ shift(-0.90, 0.80, -0.16)
    m.add('stone-timber', geo(join(block(-0.10, 0.09, -0.020, 0.0, -0.12, 0.12, bevel=0.005), prism([(0.09, -0.020), (0.09, -0.16), (0.075, -0.16), (-0.06, -0.020)], -0.012, 0.012, 'z'))).xf(D))
    put(m, 'bowl', D @ sized(0.9, 0.7, 0.9), 'stone-bronze')
    lay(m, 'stone-gold', proto('small-coin', lambda: turn(lathe([(0, -0.003), (0.026, -0.003), (0.026, 0.003), (0, 0.003)], 9), 'x', 90)), [D @ shift(0.045 * math.sin(2.4 * k), 0.022 + 0.004 * k, 0.045 * math.cos(2.4 * k)) @ rot('x', 80 + 18 * math.sin(k)) @ sized(0.72, 0.72, 0.8) for k in range(9)])
    lamp(m, F @ place(-0.66, 1.055, -0.375, 60) @ sized(0.9, 0.9, 0.9), 1.0, 0)
    # the slate: a name a line and how it stood three weeks running, up, level or down, in chalk
    S = F @ place(1.18, 0.0, -0.18, -14) @ rot('x', -9)
    m.add('stone-wood-worn', geo(join(*[walls.bar([(s * 0.30 - 0.024, -0.019), (s * 0.30 + 0.024, -0.019), (s * 0.30 + 0.024, 0.012), (s * 0.30 + 0.017, 0.021), (s * 0.30 - 0.017, 0.021), (s * 0.30 - 0.024, 0.012)], [0, 0.4, 0.8, 1.32], 'y', 0.003, s) for s in (-1, 1)], *[block(-0.30, 0.30, y, y + 0.046, -0.018, 0.018, bevel=0.005) for y in (0.34, 1.225)], tube([(0, 1.16, -0.02), (0, 0.0, -0.42)], [0.014, 0.018], 8), move(turn(tkit.to_bm(torus(0.030, 0.005, 12, 4)), 'x', 0), 0, 1.30, 0))).xf(S))
    edge = [(-0.28, 0.38), (-0.11, 0.38), (-0.085, 0.392), (-0.05, 0.384), (-0.02, 0.38), (0.28, 0.38), (0.28, 1.168), (0.262, 1.176), (0.247, 1.203), (0.216, 1.212), (0.200, 1.23), (-0.14, 1.23), (-0.155, 1.221), (-0.185, 1.219), (-0.20, 1.23), (-0.28, 1.23)]      # its corner and its rim chipped
    m.add('stone-slate', geo(prism(edge, -0.012, 0.006, 'z')).xf(S))
    rubbed = tkit.rng('rubbed')
    chalk, mark = {}, geo(block(-0.5, 0.5, -0.5, 0.5, 0, 1, bevel=0))

    def line(x0, y0, x1, y1, mat='stone-paper', w=0.0062):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 0.06 and rubbed.random() < (0.45 if x0 < -0.16 and 0.55 < y0 < 0.80 else 0.10):      # a sleeve has been over it
            return
        chalk.setdefault(mat, []).append(S @ shift((x0 + x1) / 2, (y0 + y1) / 2, 0.0058) @ rot('z', math.degrees(math.atan2(y1 - y0, x1 - x0))) @ np.diag([L, w * r.uniform(0.75, 1.2), 0.0010, 1.0]))
    line(-0.25, 1.172, 0.25, 1.176, w=0.004)
    line(0.005, 1.20, 0.0, 0.41, w=0.0035)
    for row in range(8):
        y, x = 1.128 - 0.094 * row, -0.250
        while x < -0.06 - 0.03 * (row % 3):                             # a name, a stroke a letter and none of them one
            w = 0.010 + 0.012 * r.random()
            h = r.choice((0.016, 0.018, 0.030))
            line(x, y - 0.012, x + w * r.random(), y - 0.012 + h)
            if r.random() < 0.7:
                line(x, y - 0.012 + h * r.random(), x + w, y - 0.010 + h * r.random())
            x += w + 0.007
        for k in range(3):
            way = r.choice((-1, 0, 1, 1))
            c, mat = 0.055 + 0.085 * k, {1: 'stone-petal-gold', 0: 'stone-paper', -1: 'stone-petal-red'}[way]
            if way:
                line(c, y - 0.022, c, y + 0.022, mat)
                for s in (-1, 1):
                    line(c + s * 0.016, y + way * 0.006, c, y + way * 0.023, mat)
            else:
                line(c - 0.020, y, c + 0.020, y, mat)
    m.add('stone-paper', scatter(mark, chalk.pop('stone-paper')))
    for mat, Ms in chalk.items():
        m.add(mat, scatter(mark, Ms))
    m.add('stone-ash', geo(flora.rough(tkit.box(0.075, 0.04, 0.045, (-0.17, 0.405, 0.036), bevel=0.014), 0.004, 30.0, 2)).xf(S))      # the rag, and the chalk on the ledge
    m.add('stone-wood-worn', geo(block(-0.26, 0.26, 0.372, 0.384, 0.008, 0.055, bevel=0.003)).xf(S))
    m.add('stone-paper', geo(turn(cylinder(0.0065, 0.06, (0, 0, 0), 8), 'z', 86)).xf(S @ shift(0.06, 0.391, 0.03)))


# -- the auction's urn

def bids(m):
    """The auction's urn: an offer goes in through the lid, sealed, and nobody sees another's. The tablets to write one on hang ready in a basket."""
    F = place(-3.55, 0.0, 120.05, 90)
    foot = lambda half, prof: tkit.ring_moulding(prof, -half, half, -half, half)       # noqa: E731
    m.add('stone-marble', geo(join(block(-0.26, 0.26, 0.0, 0.88, -0.26, 0.26, bevel=0.006), foot(0.26, [(0, 0), (0.080, 0), (0.080, 0.100), (0.068, 0.112), (0.056, 0.116), (0.056, 0.132), (0.030, 0.150), (0.016, 0.166), (0, 0.170)]),
                                   foot(0.26, [(0, 0.770), (0.012, 0.774), (0.024, 0.792), (0.044, 0.806), (0.050, 0.822), (0.072, 0.828), (0.078, 0.838), (0.078, 0.884), (0.070, 0.900), (-0.27, 0.900), (-0.27, 0.77)]))).xf(F))
    for yaw in (0, 90, 270):                                            # a sunk panel a side, a wreath in it with a balance under
        P = F @ rot('y', yaw) @ shift(0, 0, 0.26)
        lay(m, 'stone-marble', proto('panel-edge', lambda: fronts.rim([(-0.19, 0.225), (0.19, 0.225), (0.19, 0.715), (-0.19, 0.715)], 0.018, 0.026)), [P])
        lay(m, 'stone-marble', proto('wreath-leaf', lambda: fronts.leaf_relief()), [P @ shift(0.105 * math.sin(a), 0.47 + 0.105 * math.cos(a), 0.0) @ rot('z', -math.degrees(a) - 90 * s + 24 * s * (-1) ** k) @ sized(0.068, 0.068, 0.16) for s in (-1, 1) for k, a in enumerate(np.linspace(0.20, 2.75, 9) * s)])
        lay(m, 'stone-marble', proto('ribbon-end', lambda: tube([(0, 0, 0.004), (0.02, -0.03, 0.006), (0.012, -0.065, 0.004), (0.036, -0.10, 0.004)], [0.007, 0.009, 0.009, 0.004], 5)), [P @ shift(0, 0.365, 0) @ sized(s, 1, 1) for s in (-1, 1)])
    body = [(0, 0.900), (0.128, 0.900), (0.136, 0.910), (0.136, 0.924), (0.118, 0.934), (0.082, 0.950), (0.064, 0.968), (0.060, 0.985), (0.078, 0.992), (0.082, 1.002), (0.074, 1.012), (0.110, 1.050)]
    m.add('stone-bronze', geo(lathe([*body, (0.182, 1.138), (0.224, 1.236), (0.236, 1.300), (0.230, 1.350), (0.206, 1.412), (0.166, 1.462), (0.132, 1.492), (0.118, 1.522), (0.118, 1.556), (0.134, 1.584), (0.160, 1.596), (0.166, 1.606), (0.160, 1.618), (0, 1.618)], 44)).xf(F))
    flute = [(0.112, 1.052, 0.30), (0.148, 1.092, 0.62), (0.183, 1.140, 0.85), (0.209, 1.196, 1.0), (0.221, 1.226, 0.72), (0.2245, 1.238, 0.2)]
    lay(m, 'stone-bronze', proto('gadroon', lambda: loft([[(0.0195 * w * r_ / 0.2 * math.cos(a), y, r_ + 0.013 * w * math.sin(a)) for a in np.linspace(-0.35, math.pi + 0.35, 6)] for r_, y, w in flute])), [F @ rot('y', 360 * k / 26) for k in range(26)])
    # the band round its middle, with coins and olive leaves between two beads
    m.add('stone-gold', geo(join(*[lathe([(q, y - 0.007), (q + 0.008, y), (q, y + 0.007)], 44) for q, y in ((0.2345, 1.258), (0.2325, 1.342))], lathe([(0.116, 1.530), (0.126, 1.538), (0.116, 1.546)], 32), lathe([(0.134, 0.908), (0.143, 0.917), (0.134, 0.926)], 32))).xf(F))
    lay(m, 'stone-gold', proto('band-coin', lambda: turn(lathe([(0.026, 0), (0.026, 0.005), (0.020, 0.007), (0.018, 0.005), (0, 0.008)], 14), 'x', 90)), [F @ rot('y', 45 * k) @ shift(0, 1.300, 0.2345) for k in range(8)])
    lay(m, 'stone-gold', proto('wreath-leaf', None), [F @ rot('y', 45 * k + s * a) @ shift(0, 1.300, 0.2355) @ rot('z', -90 * s + 26 * q * s) @ sized(0.034, 0.034, 0.10) for k in range(8) for s in (-1, 1) for a, q in ((8.5, 1), (10.5, -1))])
    for s in (-1, 1):                                                   # handles that spring from a leaf and end in a curl
        path = kit.spline([(s * 0.122, 1.520, 0), (s * 0.190, 1.560, 0), (s * 0.268, 1.535, 0), (s * 0.292, 1.450, 0), (s * 0.268, 1.372, 0), (s * 0.228, 1.330, 0)], 5)
        m.add('stone-bronze', geo(join(tube(path, [0.017 - 0.004 * math.sin(math.pi * k / (len(path) - 1)) for k in range(len(path))], 12), tube(fronts.spiral(0.0, 0.0, 0.026, 0.008, 0, 1.3, 11), 0.008, 6))).xf(F if s > 0 else F))
        lay(m, 'stone-gold', proto('handle-leaf', lambda: fronts.leaf_relief()), [F @ rot('y', 90 * s) @ shift(0, 1.318, 0.232) @ rot('x', -10) @ rot('z', 180) @ sized(0.085, 0.085, 0.16)])
    m.add('stone-gold', geo(lathe([(0.150, 1.618), (0.152, 1.630), (0.128, 1.650), (0.096, 1.662), (0, 1.668)], 36)).xf(F))
    m.add('stone-dark', geo(block(-0.080, 0.080, 1.655, 1.6715, -0.012, 0.012, bevel=0)).xf(F))
    m.add('stone-gold', kit_rim().xf(F))
    # offers: two leaves of wood tied and sealed; one half in, some in the basket, some written on the pedestal
    r = tkit.rng('bids')
    leafs = proto('offer', lambda: join(block(-0.070, 0.070, 0.0, 0.0085, -0.045, 0.045, bevel=0.0025), block(-0.070, 0.070, 0.0100, 0.0185, -0.045, 0.045, bevel=0.0025)))
    cord = proto('offer-cord', lambda: join(*[block(x - 0.0022, x + 0.0022, -0.0012, 0.0198, -0.0465, 0.0465, bevel=0) for x in (-0.020, 0.020)]))
    wax = proto('offer-wax', lambda: lathe([(0.0175, 0.0180), (0.0190, 0.0215), (0.0150, 0.0250), (0.0110, 0.0230), (0, 0.0235)], 14))
    at = [F @ place(0.0, 1.640, 0.0, 0) @ rot('z', 9) @ rot('y', 0) @ rot('x', 90) @ shift(0, -0.009, -0.03)]
    B = F @ place(0.62, FOOT, 0.12, 20)
    square.basket(m, B, 0.215, 0.22, handle=True)
    for k in range(13):
        a, d = r.random() * TAU, 0.11 * math.sqrt(r.random())
        at.append(B @ place(d * math.sin(a), 0.085 + 0.0135 * k, d * math.cos(a), r.random() * 360) @ rot('x', 22 * (r.random() - 0.5)))
    at += [F @ place(0.205, 0.90, 0.185, 25), F @ place(0.200, 0.9195, 0.180, 40)]
    lay(m, 'stone-wood-worn', leafs, at)
    lay(m, 'stone-rope', cord, at)
    lay(m, 'stone-paint-red', wax, at)
    m.add('stone-wood-red', geo(block(-0.285, -0.140, 0.90, 0.9085, 0.140, 0.240, bevel=0.0025)).xf(F))      # one being written, with its stylus
    m.add('stone-wax', geo(block(-0.274, -0.151, 0.9085, 0.9095, 0.151, 0.229, bevel=0)).xf(F))
    m.add('stone-bronze', geo(tube([(-0.27, 0.914, 0.215), (-0.17, 0.914, 0.165), (-0.155, 0.914, 0.158)], [0.0015, 0.0036, 0.0050], 7)).xf(F))
    put(m, 'lamp', F @ place(-0.215, 0.90, -0.17, 40))
    lay(m, 'lit-ember', proto('flame', fronts.flame), [F @ place(-0.215, 0.90, -0.17, 40) @ shift(0.094, 0.034, 0)], 'night')
    parts.bracket_lantern(m, place(-4.3, 0, 119.0, 90), -0.45, 3.1, 'night', watts=110.0, out=0.55)


def kit_rim():
    """The lip of the slot in the urn's lid."""
    return geo(turn(fronts.rim([(-0.088, -0.020), (0.088, -0.020), (0.088, 0.020), (-0.088, 0.020)], 0.008, 0.012), 'x', 90)).xf(shift(0, 1.669, 0))


# -- the draper

def draper(m):
    """The draper's front: lengths hung either side of the arch, bolts and folded cloth on a trestle, every one with its tag, and what is used to measure and cut."""
    F = place(-4.30, FOOT, 134.1, 90)
    trestle(m, F, -1.42, 1.42, 0.12, 0.70, 0.76, seed='draper')
    b = market.Lay(m, 'draper')
    hues = ('stone-cloth-teal', 'stone-cloth-red', 'stone-cloth-ochre', 'stone-cloth-violet', 'stone-cloth-green', 'stone-cloth-blue')
    piles = ('stone-cloth-dun', 'stone-cloth-slate', 'stone-cloth-madder', 'stone-cloth-cream', 'stone-cloth-sage', 'stone-cloth-brown', 'stone-cloth-teal', 'stone-cloth-ochre')
    rail = 2.28
    m.add('stone-wood-worn', geo(join(tube([(-1.76, rail, 0.34), (0, rail - 0.006, 0.34), (1.76, rail, 0.34)], [0.020, 0.024, 0.020], 12), *[ball(0.034, (s * 1.79, rail, 0.34), 2) for s in (-1, 1)])).xf(F))
    m.add(IRON, geo(join(*[tube([(s * 1.64, rail + 0.03, 0.34), (s * 1.64, rail - 0.028, 0.34), (s * 1.64, rail - 0.028, 0.30), (s * 1.64, rail - 0.01, 0.01)], 0.010, 7) for s in (-1, 1)], *[block(s * 1.64 - 0.03, s * 1.64 + 0.03, rail - 0.09, rail + 0.06, -0.01, 0.012, bevel=0.004) for s in (-1, 1)])).xf(F))
    r = tkit.rng('draper')
    tags = []
    for k, x in enumerate((-1.44, -1.08, 1.04, 1.42)):
        long = (1.18, 0.96, 1.06, 1.24)[k]
        b.put('hanging', x, rail + 0.022, 0.34, 180 * (k % 2), (0.68, long, 1.0), hues[k], 'shell', M=F)
        if k in (0, 2):
            b.put('hanging', x + 0.03, rail + 0.026, 0.34, 180, (0.42, long * 0.62, 1.15), ('stone-cloth-cream', 'stone-cloth-ochre')[k // 2], 'shell', M=F)
        tags.append(F @ place(x + 0.08, rail - long * 0.55, 0.415, 0) @ rot('z', 12 * (r.random() - 0.5)))
    lies = [(-1.215, 0, 'stone-cloth-madder'), (-1.085, 1, 'stone-cloth-slate'), (-0.95, 0, 'stone-cloth-ochre'), (-0.815, 1, 'stone-cloth-sage'), (-0.68, 0, 'stone-cloth-brown'), (-0.545, 1, 'stone-cloth-dun'), (-0.41, 0, 'stone-cloth-violet')]      # rolls with their windings to the street, more on them
    for j, (x, turned, hue) in enumerate(lies):
        q = 0.92 + 0.10 * r.random()
        b.put('wound', x, 0.76 + 0.061 * q, 0.42 + 0.03 * r.random(), 270 + 4 * (r.random() - 0.5), (1.0, q, q), hue, 'shell', M=F @ shift(x, 0.76 + 0.061 * q, 0) @ rot('z', 50 * j) @ shift(-x, -0.76 - 0.061 * q, 0))
    for j, (x, y, hue) in enumerate(((-1.15, 1, 'stone-cloth-cream'), (-1.017, 1, 'stone-cloth-teal'), (-0.747, 1, 'stone-cloth-madder'), (-0.613, 1, 'stone-cloth-cream'), (-1.083, 2, 'stone-cloth-brown'))):
        up = 0.76 + 0.061 + 0.109 * y
        b.put('wound', x, up, 0.42 + 0.04 * r.random(), 270 + 6 * (r.random() - 0.5), (0.96, 0.94, 0.94), hue, 'shell', M=F @ shift(x, up, 0) @ rot('z', 70 * j + 30) @ shift(-x, -up, 0))
    for x, _, _ in lies[::2]:
        tags.append(F @ place(x, 0.835, 0.735, 0))
    for j, (x, high) in enumerate(((0.10, 5), (0.56, 4), (1.02, 3))):      # folded, in piles somebody has pulled from
        y = 0.76
        for k in range(high):
            b.put('folded', x + 0.02 * (r.random() - 0.5), y, 0.42, 4 * (r.random() - 0.5) + (9 if k == high - 1 else 0), (1.0, 1.0, 1.0), piles[(k * 3 + j * 2) % 8], 'shell', M=F)
            y += 0.072
        tags.append(F @ place(x + 0.09, 0.90, 0.605, 0) @ rot('z', 5))
    b.done()
    tag = proto('price', lambda: cloth(lambda s, t: ((s - 0.5) * 0.072, -0.012 - 0.118 * t, 0.006 + 0.010 * t * t), 3, 4, 0.002))
    lay(m, 'stone-paper', tag, tags)
    lay(m, 'stone-rope', proto('price-string', lambda: tube([(0, -0.016, 0.006), (-0.004, 0.010, 0.010), (0, 0.040, -0.006)], 0.0018, 4)), tags)
    lay(m, 'stone-dark', proto('price-ink', lambda: join(*[block(-0.024, x, -0.040 - 0.020 * j, -0.034 - 0.020 * j, 0.0088 + 0.0020 * j, 0.0100 + 0.0022 * j, bevel=0) for j, x in enumerate((0.022, 0.010, 0.024))])), tags)
    # a yard of box wood with its marks in brass, shears, chalk, a pincushion
    Y = F @ place(0.50, 0.762, 0.655, 2)
    m.add('stone-wood-red', geo(block(-0.44, 0.44, 0, 0.012, -0.013, 0.013, bevel=0.003)).xf(Y))
    lay(m, 'stone-bronze', proto('yard-mark', lambda: block(-0.0018, 0.0018, 0.0118, 0.0130, -0.013, 0.013, bevel=0)), [Y @ shift(-0.40 + 0.10 * k, 0, 0) for k in range(9)])
    C = F @ place(1.27, 0.762, 0.52, 118)
    m.add(IRON, geo(join(*[turn(join(prism([(-0.004, 0.0), (0.014, 0.0), (0.004, 0.165), (0.0, 0.168)], 0.001 + 0.004 * (s > 0), 0.005 + 0.004 * (s > 0), 'y'), tube([(0.004, 0.005, 0.0), (0.014, 0.006, -0.05), (0.024, 0.006, -0.09)], 0.005, 6), move(turn(tkit.to_bm(torus(0.021, 0.005, 12, 5)), 'x', 90), 0.030, 0.006, -0.112)), 'y', s * 11) for s in (-1, 1)])).xf(C))
    m.add('stone-paint-red', geo(lathe([(0, 0), (0.034, 0.003), (0.042, 0.018), (0.034, 0.034), (0, 0.040)], 16)).xf(F @ shift(1.27, 0.76, 0.24)))
    lamp(m, F @ place(0.36, 0.762, 0.26, 200) @ sized(1.1, 1.1, 1.1), 1.0, 0)
    m.light((F @ np.array([0.34, 1.45, 0.75, 1.0]))[:3], 'lit-window', 120.0, 0.1, 'night')      # on the cloth, where a lantern of its own hung in the house's


# -- the garden's wall: the news, and two notices

def wood_engraving(m, G, w, h, seed):
    """A picture in the news: a frame, and a view cut in three depths (hills and a sun, or a ship)."""
    m.add('stone-dark', geo(fronts.rim([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.010, 0.008)).xf(G))
    rows = []
    if seed == 0:
        for k in range(3):
            y = -h * (0.40 - 0.20 * k)
            line = [(w * (j / 14 - 0.5) * 0.97, y + h * (0.13 + 0.05 * k) * abs(math.sin(1.1 * j + 2.1 * k)) ** 1.4) for j in range(15)]
            rows.append(prism([(w * 0.485, -h * 0.48), *line[::-1], (-w * 0.485, -h * 0.48)], 0.0, 0.0068 - 0.0018 * k, 'z'))
        rows.append(turn(lathe([(0.030, 0.0), (0.030, 0.003), (0, 0.003)], 16), 'x', 90, (0, 0, 0)))
        move(rows[-1], w * 0.24, h * 0.26, 0)
        rows += [move(turn(block(0.038, 0.058 + 0.008 * (k % 2), -0.0018, 0.0018, 0, 0.003, bevel=0), 'z', 30 * k), w * 0.24, h * 0.26, 0) for k in range(12)]
    else:
        hull = [(-w * 0.34, -h * 0.10), (-w * 0.24, -h * 0.30), (w * 0.22, -h * 0.30), (w * 0.38, -h * 0.02), (w * 0.24, -h * 0.13)]
        rows = [prism(hull, 0, 0.007, 'z'), block(-0.004, 0.004, -h * 0.12, h * 0.42, 0, 0.005, bevel=0), prism([(-w * 0.20, -h * 0.02), (w * 0.17, -h * 0.02), (w * 0.22, h * 0.16), (w * 0.16, h * 0.32), (-w * 0.18, h * 0.32), (-w * 0.13, h * 0.14)], 0.001, 0.004, 'z')]
        rows += [tube([(w * (j / 16 - 0.5) * 0.95, -h * (0.35 + 0.05 * k) + 0.005 * math.sin(2.2 * j + k), 0.002) for j in range(17)], 0.0016, 3) for k in range(3)]
    m.add('stone-dark', geo(join(*rows)).xf(G))


def news(m):
    """The day's news: a whitewashed board on the garden's wall under a tiled hood, set in columns round two cuts, with later sheets nailed over it and curling."""
    F = place(WALL - 0.04, 0, 122.4, 270)
    w, y0, y1 = 3.3, 0.80, 2.24
    post = lambda x, seed: walls.bar([(x - 0.055, 0.0), (x + 0.055, 0.0), (x + 0.055, 0.090), (x + 0.040, 0.105), (x - 0.040, 0.105), (x - 0.055, 0.090)], [0.0, 0.05, 0.7, 1.5, y1 + 0.16], 'y', 0.004, seed)       # noqa: E731
    frame = [post(s * w / 2, s) for s in (-1, 1)]
    frame += [walls.bar([(0.0, y1), (0.075, y1), (0.090, y1 + 0.012), (0.098, y1 + 0.040), (0.098, y1 + 0.080), (0.0, y1 + 0.090)], walls.spread(-w / 2, w / 2, 4), 'x', 0.003, 5), walls.bar([(0.0, y0 - 0.09), (0.110, y0 - 0.085), (0.122, y0 - 0.060), (0.122, y0 - 0.020), (0.100, y0), (0.0, y0 + 0.004)], walls.spread(-w / 2, w / 2, 4), 'x', 0.004, 6)]
    m.add('stone-wood-red', geo(join(*frame)).xf(F))
    lay(m, IRON, walls.nail(0.014, 0.010, 8), [F @ shift(s * w / 2 + q, y, 0.105) for s in (-1, 1) for y, q in ((y0 - 0.05, -0.02), (y0 - 0.02, 0.02), (y1 + 0.03, -0.02), (y1 + 0.06, 0.02))])
    n = 7                                                              # its boards show through the wash
    m.add('stone-petal-white', geo(join(*[walls.bar([(0.0, y0 + (y1 - y0) * k / n + 0.002), (0.040 + 0.003 * (k % 2), y0 + (y1 - y0) * k / n + 0.002), (0.044 + 0.003 * (k % 2), y0 + (y1 - y0) * k / n + 0.007), (0.044 + 0.003 * (k % 2), y0 + (y1 - y0) * (k + 1) / n - 0.007), (0.040 + 0.003 * (k % 2), y0 + (y1 - y0) * (k + 1) / n - 0.002), (0.0, y0 + (y1 - y0) * (k + 1) / n - 0.002)], walls.spread(-w / 2 + 0.05, w / 2 - 0.05, 5), 'x', 0.002, (k, 'news')) for k in range(n)])).xf(F))
    # the hood: rafters, boards, and tiles as a roof has them
    hood = [prism([(0.0, y1 + 0.40), (0.47, y1 + 0.140), (0.47, y1 + 0.115), (0.0, y1 + 0.375)], -w / 2 - 0.18, w / 2 + 0.18, 'x', 0.004)]
    hood += [prism([(0.0, y1 + 0.375), (0.44, y1 + 0.130), (0.44, y1 + 0.095), (0.40, y1 + 0.085), (0.0, y1 + 0.305)], x - 0.030, x + 0.030, 'x', 0.004) for x in np.linspace(-w / 2, w / 2, 6)]
    hood += [tube([(s * w / 2, y1 - 0.20, 0.10), (s * w / 2, y1 - 0.02, 0.20), (s * w / 2, y1 + 0.10, 0.40)], [0.020, 0.024, 0.020], 8) for s in (-1, 1)]
    m.add('stone-timber', geo(join(*hood)).xf(F))
    slope = math.degrees(math.atan2(0.26, 0.47))
    R = F @ shift(0, y1 + 0.405, 0.0) @ rot('x', slope)
    pan = proto('hood-pan', lambda: detail.seen(geo(block(-0.105, 0.105, 0.0, 0.016, 0.0, 0.285, bevel=0)), lambda P: np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1] > -1e-9))
    cover = proto('hood-cover', lambda: loft([[(q * math.cos(a), 0.016 + q * math.sin(a), z) for a in np.linspace(0, math.pi, 7)] + [((q - 0.010) * math.cos(a), 0.016 + (q - 0.010) * math.sin(a), z) for a in np.linspace(math.pi, 0, 4)] for z, q in ((0.0, 0.040), (0.290, 0.050))]))
    r = tkit.rng('hood')
    cols = 17
    step = (w + 0.36) / cols
    lay(m, 'stone-tile', pan, [R @ shift(-w / 2 - 0.18 + step * (i + 0.5), 0.004 * r.random() + 0.012 * (1 - j), 0.262 * j) for i in range(cols) for j in range(2)])
    lay(m, 'stone-tile', cover, [R @ shift(-w / 2 - 0.18 + step * i, 0.012 + 0.004 * r.random() + 0.012 * (1 - j), 0.262 * j) @ rot('y', 3 * (r.random() - 0.5)) for i in range(cols + 1) for j in range(2)])
    m.add('stone-lead', geo(walls.bar([(-0.01, y1 + 0.40), (0.10, y1 + 0.385), (0.105, y1 + 0.400), (0.01, y1 + 0.47), (-0.01, y1 + 0.47)], walls.spread(-w / 2 - 0.2, w / 2 + 0.2, 5), 'x', 0.006, 2)).xf(F))
    # what is written: a head, four columns, two pictures
    marks, face = [], 0.0482
    for k in range(4):
        x, skip = -w / 2 + 0.17 + 0.78 * k, {1: 8, 2: 7}.get(k, 0)
        marks += [(n, F @ shift(x, y1 - 0.315 - 0.046 * skip, face) @ S) for n, S in words(24 - skip, 0.64, 0.046, ('news', k))]
    write_(m, 'stone-dark', marks)
    write_(m, 'stone-paint-red', [(n, F @ shift(-w / 2 + 0.17, y1 - 0.060, face + 0.0006) @ S) for n, S in words(1, 2.98, 0.165, 'headline', 0.62)])
    m.add('stone-dark', geo(join(*[block(-w / 2 + 0.17, w / 2 - 0.15, y, y + h, face - 0.002, face + 0.0012, bevel=0) for y, h in ((y1 - 0.245, 0.010), (y1 - 0.262, 0.004), (y1 - 0.030, 0.004))], *[block(-w / 2 + 0.12 + 0.78 * k + 0.01, -w / 2 + 0.12 + 0.78 * k + 0.013, y0 + 0.06, y1 - 0.29, face - 0.002, face + 0.0010, bevel=0) for k in (1, 2, 3)])).xf(F))
    wood_engraving(m, F @ shift(-w / 2 + 0.17 + 0.78 + 0.32, y1 - 0.465, face), 0.60, 0.30, 0)
    wood_engraving(m, F @ shift(-w / 2 + 0.17 + 1.56 + 0.32, y1 - 0.445, face), 0.60, 0.26, 1)
    r = tkit.rng('sheets')
    for k, (x, y, tall, wide) in enumerate(((-0.60, 1.40, 0.34, 0.26), (1.01, 1.28, 0.46, 0.31), (1.36, 1.72, 0.32, 0.24), (-1.38, 1.09, 0.36, 0.27))):
        G = F @ place(x, y, 0.052) @ rot('z', 8 * (r.random() - 0.5))
        c, d = 0.05 + 0.04 * r.random(), 0.03 + 0.05 * r.random()
        curl = lambda s, t, c=c, d=d, k=k: ((s - 0.5) * wide, (0.5 - t) * tall + c * 0.35 * max(0.0, t - 0.72) ** 2 * 6, 0.004 + c * (max(0.0, t - 0.55) / 0.45) ** 2 * (0.35 + 0.65 * (s if k % 2 else 1 - s)) + d * 0.35 * max(0.0, abs(s - 0.5) - 0.34) * 2 * t)       # noqa: E731
        m.add('stone-paper', cloth(curl, 7, 9, 0.0016).xf(G))
        ink = []
        for n, S in words(int(tall / 0.030) - 2, wide - 0.07, 0.030, ('sheet', k)):
            px, py = S[0, 3] - (wide - 0.07) / 2, S[1, 3] + tall / 2 - 0.045
            t = 0.5 - py / tall
            ink.append((n, G @ shift(px, py, max(curl((px + q * S[0, 0]) / wide + 0.5, t)[2] for q in (0, 1)) + 0.0024) @ np.diag([S[0, 0], S[1, 1], 1.0, 1.0])))
        write_(m, 'stone-paint-red' if k == 1 else 'stone-dark', ink)
        lay(m, IRON, walls.nail(0.008, 0.009, 7), [G @ shift(q * wide * 0.40, tall * 0.46, 0.005) for q in (-1, 1)])
    # a bench under it, worn in two places, with what was left on it; the painter's pot on the ground
    seat = walls.bar([(0.17, 0.405), (0.45, 0.405), (0.46, 0.415), (0.46, 0.442), (0.448, 0.452), (0.18, 0.452), (0.168, 0.440)], walls.spread(-1.25, 1.25, 7), 'x', 0.007, 'bench')
    m.add('stone-wood-worn', geo(join(seat, *[prism([(0.20, 0), (0.23, 0), (0.315, 0.12), (0.40, 0), (0.43, 0), (0.42, 0.405), (0.21, 0.405)], x - 0.022, x + 0.022, 'x', 0.005) for x in (-0.95, 0.95)], block(-0.97, 0.97, 0.20, 0.265, 0.300, 0.328, bevel=0.005))).xf(F))
    P = F @ place(1.02, 0.0, 0.62, 0)
    pot = lathe([(0, 0), (0.085, 0), (0.090, 0.008), (0.112, 0.120), (0.118, 0.150), (0.126, 0.156), (0.126, 0.168), (0.108, 0.168), (0.100, 0.130), (0, 0.128)], 24)
    m.add(STONE, geo(block(0.82, 1.22, -0.10, 0.004, 0.46, 0.82, bevel=0.012)).xf(F))
    m.add('stone-clay', geo(pot).xf(P))
    m.add('stone-paper', geo(join(cylinder(0.102, 0.010, (0, 0.135, 0), 20, 0), tube([(0.10, 0.166, 0.05), (0.121, 0.15, 0.062), (0.119, 0.09, 0.064), (0.113, 0.045, 0.060)], [0.010, 0.011, 0.009, 0.005], 6))).xf(P))
    m.add('stone-wood-worn', geo(tube([(0.02, 0.10, -0.01), (0.10, 0.34, -0.07), (0.115, 0.40, -0.08)], [0.007, 0.0095, 0.007], 8)).xf(P))
    b = market.Lay(m, 'bench')
    b.put('scroll', -0.62, 0.478, 0.31, 14, 1.0, layer='shell', M=F)
    b.put('cup', 0.50, 0.452, 0.30, 40, 1.0, 'stone-glaze-green', 'shell', M=F)
    b.put('apple', 0.62, 0.452, 0.36, 0, 1.0, layer='shell', M=F)
    b.done()
    parts.bracket_lantern(m, F, 1.95, 2.95, 'night', watts=130.0, out=0.9)


# -- what is painted on the wall

def wine_seller(P):
    """Three jars on a shelf, four cups in a pile, a bunch of grapes: a ground coat, a shaded side, the light down the other, and a line where the brush went back."""
    P.stroke(fresco.BROWN, [(-1.06, -0.332), (-0.3, -0.326), (0.4, -0.331), (1.08, -0.325)], (0.040, 0.050, 0.046, 0.036), 1, 1)
    P.stroke(fresco.WINE, [(-1.05, -0.352), (0.2, -0.350), (1.07, -0.348)], (0.010, 0.014, 0.008), 2, 1)
    jar = [(0.030, 0.0), (0.040, 0.05), (0.058, 0.115), (0.105, 0.20), (0.158, 0.30), (0.196, 0.42), (0.212, 0.53), (0.207, 0.61), (0.178, 0.69), (0.122, 0.755), (0.074, 0.80), (0.057, 0.85), (0.055, 0.935), (0.084, 0.950), (0.090, 0.975), (0.082, 0.995)]
    ear = [(0.055, 0.915), (0.120, 0.928), (0.168, 0.880), (0.172, 0.790), (0.150, 0.715)]
    for x, coat, shade, light in ((-0.80, fresco.RED, fresco.WINE, fresco.CLAY), (-0.26, fresco.CLAY, fresco.BROWN, fresco.OCHRE), (0.28, fresco.BLACK, fresco.BLACK, fresco.GREY)):
        y, k = -0.310, 0.94
        P.stroke(fresco.OCHRE, [(x + 0.02, -0.312), (x + 0.16, -0.306), (x + 0.30, -0.309)], (0.018, 0.030, 0.006), 2, 1)      # its shadow along the shelf
        for s in (-1, 1):
            P.stroke(coat, [(x + s * k * a, y + k * b) for a, b in ear], (0.034, 0.030, 0.028, 0.028, 0.036), 2)
            P.stroke(shade if s > 0 else light, [(x + s * k * (a - 0.006 * s), y + k * b) for a, b in ear[1:]], (0.004, 0.010, 0.011, 0.005), 4)
        P.turned(coat, jar, x, y, 3, k=k)
        P.turned(shade, jar[2:13], x, y, 4, 0.42, 0.985, k)
        P.turned(coat, jar[3:11], x, y, 5, 0.40, 0.60, k)               # where the two were worked together
        P.stroke(light, [(x - 0.58 * k * r, y + k * h) for r, h in jar[3:11]], (0.006, 0.026, 0.040, 0.046, 0.042, 0.030, 0.016, 0.006), 5, 1)
        P.stroke(fresco.CREAM, [(x - 0.66 * k * r, y + k * h) for r, h in jar[6:9]], (0.004, 0.015, 0.005), 6)
        P.stroke(light, [(x - 0.026, y + 0.86 * k), (x - 0.028, y + 0.93 * k)], (0.010, 0.013), 5, 1)
        for h, b in ((0.555, 0.044), (0.470, 0.012)):                   # two bands round it, bent as the belly is
            r = float(np.interp(h, [q for _, q in jar], [q for q, _ in jar])) * k
            P.stroke(fresco.CREAM, [(x + r * math.sin(a), y + k * h - 0.030 * math.cos(a)) for a in np.linspace(-1.5, 1.5, 7)], (b * 0.8, b, b * 1.06, b), 7, 1)
        P.turned(fresco.OCHRE, [(0.052, 0.992), (0.058, 1.012), (0.050, 1.030), (0.026, 1.040)], x, y, 4, k=k)
        P.stroke(shade, [(x - 0.075, y + 0.972 * k), (x, y + 0.964 * k), (x + 0.078, y + 0.972 * k)], (0.005, 0.010, 0.012), 5, 1)
    cup = [(0.066, 0.0), (0.064, 0.012), (0.020, 0.026), (0.013, 0.050), (0.018, 0.082), (0.056, 0.100), (0.098, 0.132), (0.122, 0.180), (0.128, 0.226)]
    for x, y in ((0.715, -0.310), (0.985, -0.310), (0.850, -0.082)):
        P.turned(fresco.OCHRE, cup, x, y, 3)
        P.turned(fresco.BROWN, cup[1:], x, y, 4, 0.40, 0.98)
        P.stroke(fresco.CREAM, [(x - 0.066, y + 0.128), (x - 0.090, y + 0.168), (x - 0.096, y + 0.205)], (0.004, 0.013, 0.006), 5)
        P.disc(fresco.BROWN, x, y + 0.226, 0.129, 0.026, 5, 14)
        P.disc(fresco.WINE, x + 0.004, y + 0.222, 0.112, 0.018, 6, 12)
    P.stroke(fresco.BROWN, [(0.90, 0.60), (0.866, 0.565), (0.850, 0.515)], (0.012, 0.009, 0.010), 2)
    for s, a, long in ((-1, 0.35, 0.17), (1, 0.10, 0.18)):                # two leaves of the vine, each three strokes and a rib
        for j, t in enumerate((-0.75, 0.0, 0.75)):
            b = math.pi / 2 - s * 1.45 + a * s + t
            P.stroke(fresco.GREEN, [(0.850, 0.520), (0.850 + 0.5 * long * math.cos(b), 0.520 + 0.5 * long * math.sin(b)), (0.850 + long * (1 - 0.2 * abs(t)) * math.cos(b), 0.520 + long * (1 - 0.2 * abs(t)) * math.sin(b))], (0.020, 0.075, 0.006), 3 + j % 2)
        b = math.pi / 2 - s * 1.45 + a * s
        P.stroke(fresco.OCHRE, [(0.850 + 0.02 * math.cos(b), 0.520 + 0.02 * math.sin(b)), (0.850 + 0.85 * long * math.cos(b), 0.520 + 0.85 * long * math.sin(b))], (0.007, 0.003), 5, 1)
    for j in range(6):
        for i in range(6 - j):
            x, y = 0.850 + 0.040 * (i - (5 - j) / 2) + 0.004 * math.sin(7 * i + 3 * j), 0.462 - 0.036 * j + 0.004 * math.cos(5 * i + j)
            P.disc(fresco.VIOLET, x, y, 0.0225, 0.0225, 5 + (i + j) % 2, 8)
            P.disc((fresco.GREY, fresco.BLUE)[(i + j) % 2], x - 0.007, y + 0.007, 0.0065, 0.0065, 7, 6)


def baker(P):
    """Three round loaves cut in eight, as the baker's own are, and a sheaf tied with a red band."""
    P.stroke(fresco.BROWN, [(-1.06, -0.330), (-0.2, -0.325), (0.5, -0.331), (1.06, -0.326)], (0.034, 0.044, 0.040, 0.030), 1, 1)
    for x, y, a0 in ((-0.80, -0.125, 0.1), (-0.32, -0.120, 0.5), (-0.56, 0.255, 0.3)):
        R_ = 0.225
        P.stroke(fresco.GREY, [(x - 0.13, y - 0.200), (x + 0.03, y - 0.212), (x + 0.22, y - 0.180), (x + 0.262, y - 0.06)], (0.006, 0.034, 0.040, 0.006), 2)
        P.disc(fresco.CLAY, x, y - 0.006, R_ * 1.02, R_ * 0.97, 3, 32, 8, 0.14, a0)
        P.disc(fresco.OCHRE, x - 0.006, y + 0.006, R_ * 0.96, R_ * 0.90, 4, 32, 8, 0.16, a0)
        for j in range(8):
            a = a0 + math.tau * (j + 0.5) / 8                            # a part of it: its light, its far side, and the cut beside it
            at = lambda q, t, up=0.0: (x + q * R_ * math.cos(t), y + q * R_ * 0.94 * math.sin(t) + up)      # noqa: B023, E731
            if math.sin(a - 0.4) > -0.55:
                P.stroke(fresco.GOLD, [at(0.24, a), at(0.58, a), at(0.87, a)], (0.010, 0.092 + 0.020 * math.sin(a), 0.030), 5)
            if math.sin(a - 0.6) > 0.35:
                P.stroke(fresco.CREAM, [at(0.58, a + 0.08), at(0.76, a + 0.06)], (0.022, 0.010), 6, 1)
            if math.sin(a - 0.4) < -0.2:
                P.stroke(fresco.CLAY, [at(0.60, a - 0.22), at(0.80, a), at(0.66, a + 0.24)], (0.008, 0.030, 0.008), 6)
            c = a0 + math.tau * j / 8
            P.stroke(fresco.BROWN, [at(0.06, c), at(0.45, c + 0.03), at(0.93, c)], (0.014, 0.009, 0.015), 7, 1)
    feet, ears = [], []
    for j in range(13):                                                 # the sheaf: straws that cross at the band, each with its ear
        t = (j - 6) / 6
        top = (0.72 + 0.36 * t + 0.012 * math.sin(5 * j), 0.345 + 0.075 * math.sin(2.7 * j) - 0.10 * t * t)
        P.stroke((fresco.OCHRE, fresco.BROWN, fresco.OCHRE)[j % 3], [(0.72 - 0.17 * t, -0.300 + 0.012 * math.sin(4 * j)), (0.72 - 0.015 * t, -0.060), (0.72 + 0.17 * t, 0.150), top], (0.012, 0.014, 0.011, 0.009), 3 + j % 3)
        d = np.array([0.50 * t, 1.0]) / math.hypot(0.50 * t, 1.0)
        side = np.array([d[1], -d[0]])
        for i in range(5):
            for s in (-1, 1):
                p = np.array(top) + d * 0.034 * i + side * s * 0.005
                q = p + d * 0.040 + side * s * 0.019 * (1 - 0.12 * i)
                P.stroke((fresco.BROWN, fresco.OCHRE)[s < 0], [tuple(p), tuple((p + q) / 2 + side * s * 0.004), tuple(q)], (0.008, 0.024, 0.005), 6 + (i + j) % 2, 1)
        for s in (-1, 0, 1):
            p = np.array(top) + d * 0.15
            P.stroke(fresco.BROWN, [tuple(p), tuple(p + d * 0.085 + side * s * 0.032)], (0.0045, 0.0020), 5, 1)
    P.stroke(fresco.RED, [(0.655, -0.066), (0.72, -0.078), (0.788, -0.064)], (0.040, 0.050, 0.040), 8)
    P.stroke(fresco.WINE, [(0.655, -0.084), (0.72, -0.097), (0.788, -0.082)], (0.006, 0.012, 0.008), 9)
    for s in (-1, 1):
        P.stroke(fresco.RED, [(0.72, -0.078), (0.72 + 0.075 * s, -0.125), (0.72 + 0.050 * s, -0.185), (0.72 + 0.100 * s, -0.240)], (0.012, 0.024, 0.018, 0.026), 8)


def notices(m):
    """Who sells what, by the trades that paid for it: two fields of paint on the garden's wall, a wine seller's jars and cups and a baker's loaves with their
    wheat. Flat, brushed in coats, and gone wherever the wall has lost its plaster. What is written over them opens when they are chosen: the title of the
    owner's own post on advertising (src/lib/catalog.js, 'advertising-analytics-with-r'), word for word."""
    F = place(WALL - 0.03, 0, 133.9, 270)
    w, tall = 2.55, 1.62
    said = (('ADVANCED ADVERTISING', 'ANALYTICS WITH R'), ('UNLOCKING', 'DATA-DRIVEN INSIGHTS'))
    for k, (ground, border, ink) in enumerate(((fresco.GOLD, fresco.RED, fresco.RED), (fresco.CREAM, fresco.GREEN, fresco.BLACK))):
        P = fresco.Paint(('notice', k))
        P.field(ground, -w / 2 + 0.02, w / 2 - 0.02, -tall / 2 + 0.02, tall / 2 - 0.02, 0, 0.012, 8)
        for s in (-1, 1):                                              # the border, a broad brush once round, and the ruled line inside it
            for mat, q, b, n in ((border, 0.040, 0.078, 1), (ink if k else fresco.CREAM, 0.112, 0.011, 1)):
                P.stroke(mat, [(x, s * (tall / 2 - q) + 0.003 * math.sin(5 * x + s)) for x in np.linspace(-w / 2 + q - b / 2, w / 2 - q + b / 2, 7)], [b * (1 + 0.10 * math.sin(3 * j + k + s)) for j in range(7)], n, 1)
                P.stroke(mat, [(s * (w / 2 - q) + 0.003 * math.sin(6 * y + s), y) for y in np.linspace(-tall / 2 + q, tall / 2 - q, 5)], [b * (1 + 0.10 * math.sin(4 * j + s)) for j in range(5)], n, 1)
        (wine_seller if k == 0 else baker)(P)
        P.letters(ink, said[k][0], 0, -0.500, 0.128, 2, 2.08 if k == 0 else None)
        P.letters(ink, said[k][1], 0, -0.685, 0.128, 2, 1.62 if k == 0 else 2.08)
        for mat, g in P.shapes(F @ shift(-1.42 + 2.84 * k, 1.50, -0.024)).items():
            m.add(mat, whole(g))
    # the painter's trestle: three pots with their colour run down them, brushes in a jar, a rag, a ball of string
    B = F @ shift(2.10, 0, 0.28)
    trestle(m, B, -0.62, 0.62, -0.17, 0.17, 0.66, boards=2, seed='paints')
    for n, (x, mat) in enumerate(((-0.38, 'stone-paint-red'), (-0.10, 'stone-paint-blue'), (0.17, 'stone-cloth-ochre'))):
        P = B @ place(x, 0.66, 0.02 * (-1) ** n, 70 * n, 0.86 + 0.08 * n)
        put(m, 'crock', P @ sized(0.72, 0.62, 0.72))
        lay(m, mat, proto('paint', lambda: join(cylinder(0.060, 0.008, (0, 0.128, 0), 18, 0), tube([(0.052, 0.140, 0.02), (0.071, 0.137, 0.026), (0.073, 0.10, 0.027), (0.077, 0.055, 0.028)], [0.008, 0.009, 0.007, 0.004], 6), tube([(0.02, 0.140, 0.052), (0.024, 0.137, 0.070), (0.024, 0.108, 0.073)], [0.006, 0.007, 0.004], 6), lathe([(0.0665, 0.137), (0.0675, 0.1415), (0.058, 0.1425), (0.056, 0.136)], 18))), [P])
    V = B @ place(0.43, 0.66, -0.03, 20)
    put(m, 'cup', V @ sized(1.1, 1.35, 1.1), 'stone-clay')
    brush = proto('brush', lambda: join(tube([(0, 0.0, 0), (0, 0.16, 0), (0, 0.23, 0)], [0.004, 0.0062, 0.0045], 7), lathe([(0.0068, 0.222), (0.0074, 0.250), (0.0062, 0.254)], 9)))
    hair = proto('bristle', lambda: lathe([(0.0062, 0.250), (0.0094, 0.272), (0.0060, 0.300), (0, 0.312)], 9))
    tilts = [V @ shift(0.008 * math.sin(2 * j), 0.012, 0.008 * math.cos(2 * j)) @ rot('y', 72 * j) @ rot('x', 11 + 3 * (j % 2)) @ sized(1, 0.9 + 0.08 * (j % 3), 1) for j in range(5)]
    lay(m, 'stone-wood-worn', brush, tilts)
    lay(m, 'stone-paint-red', hair, tilts[:2])
    lay(m, 'stone-paint-blue', hair, tilts[2:3])
    lay(m, 'stone-hair', hair, tilts[3:])
    m.add('stone-cloth-cream', cloth(lambda s, t: (0.30 + 0.16 * (s - 0.5) + 0.01 * math.sin(9 * t), 0.662 + 0.006 * abs(math.sin(8 * s + 3 * t)) - max(0.0, t - 0.45) * 0.36, 0.11 + 0.17 * min(t, 0.45) + 0.012 * math.sin(11 * s)), 9, 7, 0.004).xf(B))
    parts.bracket_lantern(m, F, 0.0, 3.05, 'night', watts=130.0, out=0.95)


# -- what stands out along the walls

def heap_of(m, G, what, mats, R, y, size, seed, deep=0.05):
    """Fruit heaped in a basket: round by round, each its own turn and size."""
    r = tkit.rng(('heap', seed))
    n, by = int(0.80 * (R / size) ** 2), {}
    for k in range(n):
        a, d = k * 2.39996, R * 0.90 * math.sqrt((k + 0.5) / n)
        q = 0.88 + 0.24 * r.random()
        by.setdefault(mats[int(r.random() * len(mats))], []).append(G @ place(d * math.sin(a), y + deep * (1 - (d / R) ** 2) + 0.4 * size * r.random(), d * math.cos(a), r.random() * 360) @ rot('x', 50 * (r.random() - 0.5)) @ sized(q, q, q))
    for mat, Ms in by.items():
        if what in market.THINGS:
            lay(m, mat, market.made(what), Ms)
        else:
            put(m, what, Ms, mat)


def slatted(m, M):
    """A market crate: slats nailed to four posts, a gap between each, one sprung."""
    lay(m, 'stone-wood-worn', proto('big-crate', lambda: join(*[block(-0.36, 0.36, y, y + 0.088, s * 0.255 - 0.009, s * 0.255 + 0.009, bevel=0.003) for y in (0.012, 0.112, 0.212) for s in (-1, 1)], *[block(s * 0.352 - 0.009, s * 0.352 + 0.009, y, y + 0.088, -0.250, 0.250, bevel=0.003) for y in (0.012, 0.112, 0.212) for s in (-1, 1)],
                                                              *[block(sx * 0.325 - 0.020, sx * 0.325 + 0.020, 0, 0.312, sz * 0.226 - 0.020, sz * 0.226 + 0.020, bevel=0.004) for sx in (-1, 1) for sz in (-1, 1)], *[block(-0.345, 0.345, 0.012, 0.026, -0.245 + 0.123 * k + 0.004, -0.245 + 0.123 * (k + 1) - 0.004, bevel=0) for k in range(4)])), M)


def barrel(m, M, high=0.86, r=0.29, open_=False):
    """A cooper's barrel: twenty staves swelling to the middle, each with its own edge, five hoops, a head let in below the chime."""
    n = 20

    at = lambda t: r * (0.80 + 0.20 * math.sin(math.pi * (0.12 + 0.76 * t)))       # noqa: E731

    def runs():
        """What the hoops have let down the wood: a black line under each, and from it a run on this stave and that."""
        V, L, q = [], [], tkit.rng(('runs', high, r))
        for t in (0.24, 0.72, 0.90):
            top = high * t - 0.012
            for k in range(n):
                a, long = TAU * k / n, 0.010 + 0.075 * q.random() ** 4
                b, w = (q.random() - 0.5) * 0.16, 0.010 + 0.016 * q.random()
                for (e0, e1), y0, y1 in (((-math.pi / n + 0.008, math.pi / n - 0.008), top, top - 0.006), ((b - w, b + w), top - 0.006, top - 0.006 - long)):
                    i, thin = len(V), 0.25 if y1 < top - 0.010 else 1.0
                    V += [((at(y / high) + 0.0022) * math.sin(a + e), y, (at(y / high) + 0.0022) * math.cos(a + e)) for y, e in ((y0, e0), (y0, e1), (y1, b * (1 - thin) + e1 * thin), (y1, b * (1 - thin) + e0 * thin))]
                    L += [i, i + 3, i + 2, i + 1]
        return tkit.Geo(np.array(V), np.array(L), np.full(len(L) // 4, 4))

    def staves(which):
        out = []
        for k in which:
            a, half = TAU * k / n, math.pi / n - 0.006
            rings = []
            for t in (0.0, 0.03, 0.25, 0.5, 0.75, 0.97, 1.0):
                q = r * (0.80 + 0.20 * math.sin(math.pi * (0.12 + 0.76 * t))) - (0.006 if t in (0.0, 1.0) else 0.0) + 0.002 * math.sin(5.1 * k)
                rings.append([((q - d) * math.sin(a + e), high * t, (q - d) * math.cos(a + e)) for d, e in ((0, -half), (-0.002, 0), (0, half), (0.024, half), (0.024, -half))])
            out.append(loft(rings))
        return join(*out)
    Ms = M if isinstance(M, list) else [M]                              # oak that has stood out: silver, a stave here and there still brown, and dark in every joint
    lay(m, 'stone-dark', proto(('barrel-dark', high, r), lambda: whole(geo(lathe([(at(t) - 0.013, high * t) for t in (0.02, 0.25, 0.5, 0.75, 0.98)], n)))), Ms)
    for mat, some in (('stone-wood-grey', [k for k in range(n) if k % 7 not in (2, 5)]), ('stone-wood-worn', [k for k in range(n) if k % 7 in (2, 5)])):
        lay(m, mat, proto(('staves', mat, high, r), lambda: whole(geo(staves(some)))), Ms)      # noqa: B023
    lay(m, 'stone-timber-dark', proto(('barrel-runs', high, r), lambda: whole(runs())), Ms)
    lay(m, IRON, proto(('barrel-hoops', high, r), lambda: whole(geo(join(*[lathe([(at(t - 0.02) - 0.002, high * t - 0.018), (at(t - 0.02) + 0.0095, high * t - 0.016), (at(t + 0.02) + 0.0095, high * t + 0.016), (at(t + 0.02) - 0.002, high * t + 0.018)], 40) for t in (0.06, 0.24, 0.72, 0.90)])))), Ms)
    if open_:
        lay(m, 'stone-soot', proto(('barrel-in', r), lambda: cylinder(r * 0.83, 0.01, (0, high * 0.55, 0), 24, 0)), M)
    else:
        lay(m, 'stone-wood-worn', proto(('barrel-head', r), lambda: join(*[prism([(x, -math.sqrt(max(0.0, (r * 0.80) ** 2 - x * x))) for x in np.linspace(a, b, 4)] + [(x, math.sqrt(max(0.0, (r * 0.80) ** 2 - x * x))) for x in np.linspace(b, a, 4)], high - 0.040, high - 0.022 - 0.002 * j, 'y') for j, (a, b) in enumerate(((-0.80 * r, -0.30 * r), (-0.29 * r, 0.24 * r), (0.25 * r, 0.80 * r)))])), M)


def guard():
    """A stone where a cart would clip a corner: round-headed, scraped on the side the wheels come from, and not quite upright."""
    bm = lathe([(0, -0.10), (0.170, -0.10), (0.176, 0.02), (0.172, 0.20), (0.160, 0.36), (0.140, 0.48), (0.108, 0.560), (0.062, 0.604), (0, 0.618)], 24)
    for v in bm.verts:
        p = v.co
        cut = math.exp(-((p.y - 0.24) / 0.07) ** 2) * max(0.0, p.z / 0.17) ** 2
        p.z -= 0.026 * cut
        p.x += 0.006 * math.sin(9 * p.y + 2.0 * math.atan2(p.x, p.z))
    return flora.rough(bm, 0.007, 7.0, 4)


def wares(m):
    """Before the shops: the fruiterer's crates and baskets, the baker's morning, a measure, sacks, barrels, brooms, the guard stones."""
    r = tkit.rng('wares')
    red, gold, plum, green = ('stone-fruit-red', 'stone-fruit-red', 'stone-fruit-rose', 'stone-fruit-gold'), ('stone-petal-gold', 'stone-fruit-gold'), ('stone-fruit-plum', 'stone-fruit-plum', 'stone-petal-violet'), ('stone-fruit-green', 'stone-leaf-olive')
    # the fruiterer: three crates on their sides toward the street, each with its lining of straw, and one spare under
    for k, (what, mats, size) in enumerate((('pippin', red, 0.040), ('cabbage', ('stone-fruit-green', 'stone-leaf-box'), 0.085), ('pippin', ('stone-fruit-plum', 'stone-fruit-plum', 'stone-petal-violet'), 0.032))):
        C = place(3.95, FOOT, 107.05 + 0.72 * k, 90 + 3 * (r.random() - 0.5))
        slatted(m, [C, C @ shift(0, 0.315, 0.0) @ rot('y', 2 * (r.random() - 0.5))])
        T = C @ shift(0, 0.315, 0)
        m.add('stone-straw', geo(flora.rough(tkit.dice(block(-0.335, 0.335, 0.16, 0.205, -0.236, 0.236, bevel=0), 0.12), 0.022, 16.0, k)).xf(T))
        by, nx = {}, int(0.62 / (2.02 * size))
        nz = max(2, int(0.44 / (1.9 * size)))
        for i in range(nx):
            for j in range(nz):
                for up in range(2 if (i + j) % 3 == 0 and size < 0.07 else 1):
                    q = 0.9 + 0.2 * r.random()
                    by.setdefault(mats[int(r.random() * len(mats))], []).append(T @ place(-0.30 + 0.62 * (i + 0.5 * (j % 2) * 0.8 + 0.3) / nx, 0.205 + size * (0.55 if what != 'cabbage' else -0.2) + 1.2 * size * up - (0.6 * size if what == 'pippin' else 0.0), -0.205 + 0.43 * (j + 0.4) / nz, r.random() * 360) @ rot('x', 40 * (r.random() - 0.5)) @ sized(q, q, q))
        for mat, Ms in by.items():
            lay(m, mat, market.made(what), Ms)
        put(m, 'tablet', C @ place(0.10, 0.640, 0.262, 0) @ rot('x', -12) @ sized(1.25, 1.25, 1.25))
        put(m, 'wax', C @ place(0.10, 0.640, 0.262, 0) @ rot('x', -12) @ sized(1.25, 1.25, 1.25))
    for (x, z), what, mats, size, k in (((3.97, 112.02), 'lemon', gold, 0.036, 0), ((3.95, 112.64), 'shallot', ('stone-fruit-gold', 'stone-fruit-rose'), 0.036, 1)):
        B = place(x, FOOT, z, 40 + 90 * k)
        square.basket(m, B, 0.235, 0.23, handle=k == 0)
        heap_of(m, B, what, mats, 0.205, 0.180, size, ('e', k))
    # the baker's far arch: round loaves in one, long ones stood in another, rolls in a third, a cloth over the corner
    loaves = [place(-3.96, FOOT, 118.75 - 0.60 * k, 20 + 70 * k) for k in range(3)]
    for k, B in enumerate(loaves):
        square.basket(m, B, 0.235, 0.24 if k != 1 else 0.30, handle=False)
    bread = {}                                                          # the bakery's own (trades.py): scored rounds, long ones with their slashes, quartered rolls
    for a, d, y, t in ((0.3, 0.112, 0.160, 8), (2.4, 0.112, 0.160, 8), (4.5, 0.112, 0.160, 8), (3.45, 0.085, 0.222, 13), (5.6, 0.085, 0.226, 13)):
        trades.loaves(bread, loaves[0] @ rot('y', math.degrees(a)) @ shift(0, y, d) @ rot('x', t) @ rot('y', 100 * a) @ sized(0.80, 0.84, 0.80), '8')
    trades.loaves(bread, loaves[0] @ place(-0.055, 0.283, -0.055, 200) @ rot('x', 16) @ sized(0.80, 0.84, 0.80), 'torn')
    for j in range(8):
        G = loaves[1] @ rot('y', 51 * j + 9 * (j % 2)) @ shift(0.125 * (j > 0), 0.235 + 0.018 * (j % 3), 0) @ rot('z', 76 - 3 * (j % 2) if j else 88) @ rot('x', 180 + 14 * (j % 3 - 1))
        trades.loaves(bread, G @ sized(0.98, 1.05, 1.05), 'long')
    for j in range(11):
        a, d = 2.39996 * j, (0.0 if j == 0 else 0.128) if j < 7 else 0.066
        y = 0.178 if j < 7 else 0.226
        q = 0.52 + 0.05 * math.sin(3 * j)
        trades.loaves(bread, loaves[2] @ rot('y', 60.0 * j if j < 7 else 90.0 * j + 25) @ shift(0, y + 0.012 * (j == 0), d) @ rot('x', 0 if j == 0 else 12) @ rot('y', 100 * a) @ sized(q, q, q), '4')
    for (mat, what), Ms in bread.items():
        lay(m, mat, whole(trades.piece(what)), Ms)
    m.add('stone-cloth-cream', cloth(lambda s, t: (0.17 * (s - 0.5) * 2 * (1 - 0.12 * t), 0.252 + 0.012 * math.sin(5 * s) * (1 - t) - 0.17 * max(0.0, t - 0.45) * 1.8, 0.150 + 0.112 * min(1.0, 1.8 * t) - 0.030 * (2 * s - 1) ** 2 + 0.012 * math.sin(14 * s) * t), 12, 8, 0.004).xf(loaves[0]))
    # west, beyond the auction: a sack open for its meal, a basket of leeks, plums
    square.basket(m, place(-3.98, FOOT, 128.5, 10), 0.235, 0.25, handle=True)
    b = market.Lay(m, 'leeks')
    L = place(-3.98, FOOT, 128.5, 10)
    for j in range(9):
        a = 2.4 * j
        G = L @ shift(0.10 * math.sin(a), 0.05, 0.10 * math.cos(a)) @ rot('y', math.degrees(a)) @ rot('x', 16)
        for what in ('leek', 'shank', 'leektop'):
            b.put(what, 0, 0, 0, 0, 0.95, layer='shell', M=G)
    b.done()
    P = place(-3.96, FOOT, 132.0, 60)
    square.basket(m, P, 0.235, 0.23, handle=False)
    heap_of(m, P, 'pippin', ('stone-fruit-plum', 'stone-fruit-plum', 'stone-petal-violet'), 0.205, 0.180, 0.033, 'plums')
    # crates that are done with, barrels, brooms
    slatted(m, [place(-3.95, FOOT, 121.55, 88), place(-3.97, FOOT + 0.315, 121.6, 97), place(4.72, 0, 137.9, 12), place(-5.35, 0, 119.35, 8)])
    for x, z, a in ((-5.0, 120.3, 10), (4.86, 117.95, 120), (-5.15, 138.35, 230)):
        barrel(m, [place(x, 0, z, a)])
    S = place(4.86, 0.82, 117.95, 30)
    put(m, 'jug', S @ shift(0.05, 0.018, 0.02), 'stone-glaze-green')
    put(m, 'cup', S @ shift(-0.10, 0.018, 0.06))
    for x, z, yaw, lean in ((4.14, 104.35, 270, -10), (-4.16, 131.30, 90, -10)):
        G = place(x, FOOT, z, yaw) @ shift(0, 0, 0.30) @ rot('x', lean)
        put(m, 'stick', G)
        put(m, 'broom', G)
    lay(m, STONE, proto('guard', guard), [place(s * 4.22, FOOT, z, yaw) @ rot('x', 2.5 * math.sin(z)) for s, z, yaw in ((-1, 102.05, 150), (-1, 118.95, 60), (-1, 121.05, 120), (-1, 135.95, 60), (1, 100.95, 210), (1, 115.85, 300), (1, 139.15, 240))])


# -- the road

def gutter_leaf():
    """A fallen leaf, curled."""
    V = [(0, 0, -0.5), (-0.24, 0.10, -0.12), (0.24, 0.12, -0.14), (-0.20, 0.13, 0.20), (0.20, 0.11, 0.18), (0, 0.16, 0.5), (0, 0.02, 0.02)]
    T = [(0, 6, 1), (0, 2, 6), (1, 6, 3), (6, 2, 4), (3, 6, 5), (6, 4, 5)]
    return tkit.Geo(np.array(V, dtype=float), np.array(T).ravel(), np.full(6, 3))


def road_and_verge(road, green):
    """Under the road's stones and the kerbs' a dark bed (the kerbs are civic.py's, faces and all); what grows, blows and is dropped along them."""
    for s in (-1, 1):
        road.add('stone-basalt', tkit.dice(block(min(s * 2.4, s * 4.3), max(s * 2.4, s * 4.3), 0.0, 0.1335, 91.0, 151.5, bevel=0), 3.0))
    road.add('stone-basalt', tkit.dice(block(-2.42, 2.42, -0.12, -0.012, 91.0, 151.6, bevel=0), 3.0))
    r = tkit.rng('verge')
    for x, z, q in ((-5.0, 97.0, 0.56), (5.0, 99.6, 0.62), (4.9, 117.2, 0.40), (-5.0, 137.0, 0.56)):      # a flag laid for the jars that wait beside the road
        slab = tkit.dice(block(x - q, x + q, -0.12, 0.128, z - q, z + q, bevel=0.028), 0.35)
        road.add(STONE, geo(flora.rough(slab, 0.010, 3.0, z)))
    tufts, clover = [], []
    for _ in range(230):
        z, s = r.uniform(91.5, 151), r.choice((-1, 1))
        where = r.random()
        if where < 0.45:
            x, y, q = s * r.uniform(2.07, 2.19), -0.02, 0.05 + 0.08 * r.random()
        else:
            open_ = s > 0 and 116.2 < z < 138.8 or s < 0 and (z > 136.2 or 119.2 < z < 120.8)
            x, y, q = s * (r.uniform(4.45, 5.5) if open_ else 4.28), -0.03 if open_ else FOOT - 0.01, 0.07 + 0.13 * r.random()
            if s > 0 and 125.8 < z < 130.2 or not open_ and r.random() < 0.4:
                continue
        tufts.append(place(x, y - 0.30 * q, z, r.random() * 360, q))
    for _ in range(150):
        a = r.random()
        x, z = (r.uniform(4.5, 5.6), r.choice((r.uniform(118.8, 125.2), r.uniform(130.8, 137.4)))) if a < 0.6 else (r.uniform(-13.0, -4.5), r.choice((139.75, 146.2)) + 0.12 * r.random())
        q = 0.10 + 0.17 * r.random() ** 1.5
        tufts.append(place(x, -0.03 - 0.30 * q, z, r.random() * 360, q))
    green.add('stone-blade-grass', scatter(flora.card(1.0), tufts))
    leaves, stones, straw = {}, [], []
    for k in range(110):                                                # leaves lie where the wind leaves them: along the kerbs, in corners, under the climbers
        s = r.choice((-1, 1))
        z = r.choice((r.gauss(103, 2.0), r.gauss(116, 2.5), r.gauss(127, 5), r.uniform(92, 150)))
        x, y = (s * (2.17 - abs(r.gauss(0, 0.10))), 0.034) if r.random() < 0.55 else (s * (4.18 - abs(r.gauss(0, 0.20))), FOOT + 0.016)
        leaves.setdefault(('stone-petal-gold', 'stone-wood-worn', 'stone-leaf-olive', 'stone-paint-red')[int(r.random() * 3.4)], []).append(place(x, y, z, r.random() * 360, 0.035 + 0.035 * r.random()) @ rot('x', 14 * (r.random() - 0.5)))
    for mat, Ms in leaves.items():
        lay(green, mat, proto('gutter-leaf', gutter_leaf), Ms)
    for _ in range(48):
        x, z = r.gauss(-1.1, 0.8), r.gauss(118.6, 2.4)
        if abs(x) < 2.1:
            straw.append(place(x, 0.052, z, r.random() * 360) @ np.diag([0.0026, 0.0026, 0.05 + 0.08 * r.random(), 1.0]))
    for _ in range(90):
        s, q = r.choice((-1, 1)), 0.010 + 0.028 * r.random() ** 2
        stones.append(place(s * r.uniform(2.04, 2.19), 0.0, r.uniform(91.5, 151), r.random() * 360) @ np.diag([q * 1.4, q, q, 1.0]))
    green.add('stone-straw', scatter(geo(tube([(0, 0, -1.0), (0, 0, 1.0)], 1.0, 4, caps=False)), straw))
    green.add('stone-tufa', scatter(geo(flora.rough(ball(1.0, (0, 0.3, 0), 1), 0.18, 1.4, 1)), stones))
    # by the garden's wall: a bed of low things that seed themselves, where there was bare earth
    heads = {}
    for k in range(64):
        z = r.choice((r.uniform(119.0, 124.8), r.uniform(131.2, 137.4)))
        x = r.uniform(4.85, 5.55)
        if 121.0 < z < 124.2 and x > 4.95 or 134.8 < z < 136.8 and x > 5.0:
            continue
        M = place(x, -0.02, z, r.random() * 360, 0.55 + 0.35 * r.random())
        heads.setdefault(('stone-petal-white', 'stone-petal-gold', 'stone-petal-violet')[k % 3], []).append(M)
    from polish import beds
    for n, (mat, Ms) in enumerate(heads.items()):
        stalk, bloom, eye = beds.flower(*((7, 0.034, 0.0, 0.22), (6, 0.030, 0.014, 0.26), (5, 0.026, 0.022, 0.24))[n])
        green.add('stone-leaf-olive', scatter(stalk, Ms))
        green.add(mat, scatter(bloom, Ms))
        green.add('stone-fruit-gold', scatter(eye, Ms))


# -- what hangs across

# What each line's things are dyed, one after another: a third of them undyed at most, never two large ones of those together, and no large one on the first line, which is what the piazza sees.
DYED = (
    'red cream teal violet ochre red cream blue raw green ochre',
    'violet ochre cream red cream teal raw ochre blue red',
    'blue cream ochre teal red raw violet green cream',
    'red cream violet ochre blue red raw teal',
    'cream ochre blue cream red violet teal raw ochre red',
)


def line_across(span, kind='laundry', seed=0, sag=0.5):
    """What hangs over the street from wall to wall, on one rope: a wash by day, pegged; after hours glass bulbs in sockets."""
    m = tkit.Model('line-%s-%s' % (kind, (seed,)))
    r = tkit.rng(('line', seed))
    at = lambda t: (-span / 2 + span * t, -sag * 4 * t * (1 - t), 0.0)       # noqa: E731
    lay(m, IRON, proto('line-ring', lambda: torus(0.030, 0.006, 10, 5).xf(rot('y', 90))), [shift(*at(t)) for t in (0.0, 1.0)])
    load = [(*it[:4], 'stone-wash-' + hue, *it[5:]) for it, hue in zip(walls.pegged(r, span - 1.0), itertools.cycle(DYED[seed].split()))]
    down = walls.laden(span, sag, [(kind_, x + 0.5, *more) for kind_, x, *more in load])      # after hours the lamps' own cord hangs in its stead
    far = seed > 0                                                                            # the first is what one sees coming from the piazza; the others are seen past it, or from the paving five metres under them
    n = 20 if far else 32
    m.add('stone-rope', geo(tube([(-span / 2 + span * i / n, down(span * i / n), 0) for i in range(n + 1)], 0.0085, 3 if far else 5)), 'day')
    walls.hang(load, lambda x: down(x + 0.5), shift(0.5 - span / 2, 0, 0), lambda hue, g, M: lay(m, hue, whole(g), [M], 'day'), lambda M: lay(m, 'stone-wood-worn', walls.peg(far), [M], 'day'), far)
    n = int(span / 0.62)
    a, b = np.array(at(0.0)), np.array(at(1.0))
    detail.lamp_string(m, a, b, sag, n)
    x, y, _ = at(0.5)
    if seed:                                                             # the first string is over the crossing, by the fingerpost's lantern
        m.light((x, y - 0.2, 0), 'lit-lamp', 70.0, 0.08, 'night')            # one for the string: a district may have fifty-six lamps in all
    return m


POSTS = ((12.6, 97.7, 205), (-8.6, 97.4, 170))                        # districts/south.js 'lamp-post'

# -- where the street begins

def flank(m, F, long, climbers, lamps, seed):
    """The side a house turns to the piazza: what climbs it, and lanterns on brackets."""
    was, detail.front_of = detail.front_of, lambda name: (F, long, [])
    try:
        for n, (u0, u1, tall, count, kind, lean) in enumerate(climbers):
            walls.KIND['%s-%d' % (seed, n)] = kind
            walls.ivy(m, seed, u0, u1, tall, count, n, lean=lean)
    finally:
        detail.front_of = was
    for k, (u, y) in enumerate(lamps):
        parts.bracket_lantern(m, F, u, y, 'night', watts=170.0 if not k else 0.0, out=0.75)


def mouth(m):
    """Between the piazza and the first house: a fingerpost, box and herbs along the shrine's plinth, stepping stones to the ancestors' wall, what has been left before
    them, and after hours lanterns in the grass."""
    r = tkit.rng('mouth')
    # the fingerpost: a turned oak post in a stone, four boards that say by a cut shape where each way goes
    P = place(3.05, FOOT, 90.6, 0)
    m.add(STONE, geo(flora.rough(tkit.dice(block(-0.20, 0.20, -0.04, 0.16, -0.20, 0.20, bevel=0.03), 0.12), 0.012, 6.0, 1)).xf(P))
    m.add('stone-timber', geo(join(walls.bar([(-0.055, -0.040), (-0.040, -0.055), (0.040, -0.055), (0.055, -0.040), (0.055, 0.040), (0.040, 0.055), (-0.040, 0.055), (-0.055, 0.040)], [0.14, 0.6, 1.2, 1.9, 2.62], 'y', 0.006, 'post'), lathe([(0, 2.62), (0.075, 2.62), (0.080, 2.65), (0.045, 2.68), (0.060, 2.73), (0.045, 2.78), (0, 2.81)], 16))).xf(P))
    for y, yaw, paint, thing in ((2.44, 180 + 8, 'stone-paint-blue', 'fountain'), (2.20, -4, 'stone-paint-red', 'gate'), (1.96, 14, 'stone-paint-green', 'leaf')):
        B = P @ shift(0, y, 0) @ rot('y', yaw - 90)
        o = [(0.03, -0.085), (0.68, -0.085), (0.80, 0.0), (0.68, 0.085), (0.03, 0.085)]
        lay(m, 'stone-paint-cream', geo(prism(o, -0.014, 0.014, 'z', 0.004)), [B @ shift(0, 0, 0.060)])
        lay(m, paint, geo(fronts.rim([(x * 0.94 + 0.02, v * 0.80) for x, v in o], 0.008, 0.034)), [B @ shift(0, 0, 0.060)])
        for f in (-1, 1):
            Q = B @ shift(0.36, 0, 0.060) @ rot('y', 0 if f > 0 else 180) @ shift(0, 0, 0.014)
            shapes = {'gate': [prism([(-0.13, -0.05), (-0.07, -0.05), (-0.07, 0.0), *[(0.035 * math.cos(a) - 0.035, 0.0 + 0.045 * math.sin(a)) for a in np.linspace(math.pi, 0, 7)], (0.0, -0.05), (0.06, -0.05), (0.06, 0.055), (0.03, 0.055), (0.03, 0.040), (0.0, 0.040), (0.0, 0.055), (-0.07, 0.055), (-0.07, 0.040), (-0.10, 0.040), (-0.10, 0.055), (-0.13, 0.055)], 0, 0.006, 'z')],
                      'fountain': [prism([(-0.075, -0.052), (0.075, -0.052), (0.060, -0.030), (0.012, -0.022), (0.010, 0.0), (0.055, 0.012), (-0.055, 0.012), (-0.010, 0.0), (-0.012, -0.022), (-0.060, -0.030)], 0, 0.006, 'z'), *[tube([(0, 0.012, 0.004), (s * 0.02, 0.055, 0.004), (s * 0.050, 0.050, 0.004), (s * 0.062, 0.020, 0.004)], 0.004, 5) for s in (-1, 1)]],
                      'leaf': [prism([(-0.10, -0.01), (-0.04, 0.040), (0.03, 0.042), (0.09, 0.0), (0.03, -0.042), (-0.04, -0.040)], 0, 0.005, 'z'), tube([(-0.13, -0.012, 0.004), (0.07, 0.0, 0.007)], 0.004, 5)]}[thing]
            m.add(paint, geo(join(*shapes)).xf(Q))
        lay(m, IRON, walls.nail(0.012, 0.010, 7), [B @ shift(0.0, v, 0.074) for v in (-0.045, 0.045)])
    parts.lantern(m, P @ rot('y', 200) @ shift(0, 2.52, 0.30), 'night', 120.0, size=0.9)
    m.add(IRON, geo(tube([(0, 2.60, 0.0), (0, 2.66, 0.14), (0, 2.62, 0.28), (0, 2.53, 0.30)], 0.010, 7)).xf(P @ rot('y', 200)))
    # box along the shrine's plinth and round the olive's foot; herbs among it
    shrub = [flora.sow(flora.ruffled(sculpt.ell((0, 0.17, 0), (0.30, 0.21, 0.26)), 0.05, 0.13, 5 + k), 210, lambda p: 0.145, lambda P_, N: N * [0.8, 0.6, 0.8] + np.array([0, 0.45, 0]), wide=0.85, seed=('mouth', k), step=0.05, sink=0.05, reach=0.14, swing=55.0) for k in range(2)]
    stems = geo(join(*[tube([(0.02 * math.sin(a), -0.03, 0.02 * math.cos(a)), (0.07 * math.sin(a + 0.3), 0.11, 0.06 * math.cos(a + 0.3)), (q * math.sin(a), 0.25, 0.85 * q * math.cos(a))], [0.010, 0.007, 0.0025], 4, caps=False)
                       for k in range(8) for a, q in [(TAU * (k + 0.3 * math.sin(5 * k)) / 8, 0.12 + 0.05 * (k % 3))]]))      # seen between the leaves; a solid block there was a dark stone
    spots = [(9.35 + 0.05 * math.sin(3 * k), 86.2 + 0.62 * k, 1.0 + 0.25 * math.sin(2.1 * k)) for k in range(10)] + [(5.4, 90.2, 0.8), (5.95, 90.45, 1.05), (6.6, 90.3, 0.85), (6.5, 80.7, 0.8), (9.4, 80.9, 0.95), (9.6, 82.6, 0.8)]
    bush = [[], []]
    for k, (x, z, q) in enumerate(spots):
        bush[k % 2].append(place(x, -0.03, z, 77 * k, q))
    for k in range(2):
        m.add('stone-sprig-box', scatter(shrub[k], bush[k]))
    m.add('stone-bark', scatter(stems, [M for Ms in bush for M in Ms]))
    # steps of flat stone across the grass from the kerb to the ancestors
    way = [(4.75, 88.9), (5.35, 88.45), (5.95, 88.2), (6.6, 87.75), (7.25, 87.55)]
    for k, (x, z) in enumerate(way):
        n = 9
        ring = [(0.27 * (1 + 0.16 * math.sin(2.2 * j + k)) * math.sin(TAU * j / n), 0.21 * (1 + 0.14 * math.cos(1.7 * j + 2 * k)) * math.cos(TAU * j / n)) for j in range(n)]
        m.add('stone-paving', geo(prism(ring, -0.08, 0.022 + 0.006 * (k % 2), 'y', 0.014)).xf(place(x, 0, z, 40 * k)))
    # the library's long side, and the tenement's that looks back at the piazza: climbers, lanterns, a bench
    L = place(-5.4, 0, 94.6, 90)
    flank(m, L, 14.0, ((9.4, 11.0, 5.6, 150, 'bougainvillea', 0.4), (1.2, 2.4, 4.6, 110, 'ivy', -0.2)), ((4.6, 3.35), (12.4, 3.35)), 'library')
    flank(m, place(18.3, 0, 100.9, 180), 14.0, ((3.2, 4.6, 5.2, 130, 'vine', 0.3),), (), 'tenement')
    flank(m, place(-4.3, 0, 102.0, 180), 16.0, ((5.4, 6.8, 5.0, 120, 'ivy', 0.3),), (), 'domus-north')
    # after hours: lamps set down in the grass, lit mushrooms in a ring by the root
    from polish import beds
    for x, z, k in ((5.3, 90.0, 1),):                                    # nothing solid nearer the piazza: a district's solids end at its bounds
        G = place(x, 0.0, z, 40 * k)
        m.add('stone-tufa', geo(flora.rough(tkit.box(0.24, 0.10, 0.22, (0, 0.03, 0), bevel=0.03), 0.012, 9.0, k)).xf(G))
        parts.lantern(m, G @ shift(0, 0.08 + 0.56 * 0.82, 0), 'night', 170.0 if k == 1 else 0.0, size=0.82)
    m.light((6.9, 0.55, 83.6), 'lit-violet', 130.0, 0.4, 'night')
    stalk, hat = beds.mushroom()
    ring = [place(6.9 + 1.05 * math.sin(a), -0.02, 83.6 + 0.85 * math.cos(a), 50 * k, 1.1 + 1.1 * r.random()) for k, a in enumerate(np.linspace(0.2, 5.9, 19))]
    m.add('stone-petal-white', scatter(stalk, ring), 'night')
    for k, mat in enumerate(('lit-cap-cyan', 'lit-cap-violet', 'lit-cap-magenta')):
        m.add(mat, scatter(hat, ring[k::3]), 'night')
    flowers = [place(5.0 + 4.2 * r.random(), -0.02, 85.0 + 5.4 * r.random(), 360 * r.random(), 0.7 + 0.5 * r.random()) for _ in range(46)]
    for n, mat in enumerate(('stone-petal-white', 'stone-petal-red', 'stone-petal-gold')):
        some = [M for k, M in enumerate(flowers) if k % 3 == n and not any(math.hypot(M[0, 3] - x, M[2, 3] - z) < 0.36 for x, z in way)]
        stem, bloom, eye = beds.flower(*((7, 0.034, 0.0, 0.18), (5, 0.030, 0.024, 0.24), (6, 0.030, 0.014, 0.20))[n])
        m.add('stone-leaf-box', scatter(stem, some))
        m.add(mat, scatter(bloom, some))
        m.add('stone-fruit-gold', scatter(eye, some))
    m.add('stone-blade-grass', scatter(flora.card(1.0), [place(4.6 + 5.0 * r.random(), -0.06, 80.6 + 9.8 * r.random(), 360 * r.random(), 0.10 + 0.16 * r.random()) for _ in range(90)]))


def backs(m):
    """What lights the shrine's back and the library's after hours: a lantern on a post before each, two metres off the wall."""
    for x, z, yaw in POSTS:
        Q = place(x, 0, z, yaw)
        lay(m, 'stone-tufa', proto('post-stone', lambda: flora.rough(tkit.box(0.36, 0.22, 0.36, (0, 0.05, 0), bevel=0.04), 0.014, 8.0, 5)), [Q])
        post = lambda: join(walls.bar([(-0.050, -0.036), (-0.036, -0.050), (0.036, -0.050), (0.050, -0.036), (0.050, 0.036), (0.036, 0.050), (-0.036, 0.050), (-0.050, 0.036)], [0.12, 0.7, 1.3, 1.9, 2.42], 'y', 0.006, 'lamp post'), lathe([(0, 2.42), (0.066, 2.42), (0.070, 2.45), (0.030, 2.50), (0, 2.51)], 12))      # noqa: E731
        lay(m, 'stone-timber', proto('lamp-post', post), [Q])
        lay(m, IRON, proto('post-arm', lambda: tube([(0, 2.34, 0.0), (0, 2.42, 0.16), (0, 2.38, 0.32), (0, 2.27, 0.34)], 0.010, 6)), [Q])
        parts.lantern(m, Q @ shift(0, 2.27, 0.34), 'night', 230.0, size=0.95)
    # and an ivy on the library's wall for it to fall on: the piazza takes no lamp from south of z 92 (index.js FORECOURT), so its walls stay as the moon leaves them
    flank(m, place(-26.6, 0, 94.6, 0), 21.2, ((16.3, 18.1, 4.4, 120, 'ivy', 0.35),), (), 'library-south')


def own():
    here = np.eye(4)
    out = []
    for name, fn, group in (('backs', backs, 'mouth'), ('cards', cards, 'wares-north'), ('bids', bids, 'wares-mid'), ('draper', draper, 'wares-mid'), ('news', news, 'garden-front'), ('notices', notices, 'garden-front'), ('wares', wares, 'wares'), ('mouth', mouth, 'mouth')):
        m = tkit.Model('south-' + name)
        fn(m)
        out.append((m, here, None, group))
    road, green = tkit.Model('south-road'), tkit.Model('south-verge')
    road_and_verge(road, green)
    return out + [(road, here, None, 'ground'), (green, here, None, 'verge')]


# -- what lies at arm's reach on the tables, with as many sides as it takes to look round and no more: whole() keeps thrifty() off it

def apple():
    return lathe([(0.010, 0.003), (0.034, 0.018), (0.036, 0.042), (0.023, 0.062), (0, 0.055)], 8)


def cabbage():
    """A head with its outer leaves about it, their rims turned out and ruffled: one skin."""
    rings = []
    for q, y, ruffle in ((0.030, 0.004, 0.0), (0.078, 0.034, 0.05), (0.118, 0.092, 0.13), (0.084, 0.080, 0.05), (0.074, 0.118, 0.02), (0.042, 0.150, 0.0)):
        rings.append([(q * (1 + ruffle * math.sin(5 * a)) * math.sin(a), y + 0.16 * ruffle * math.cos(5 * a + 1), q * (1 + ruffle * math.sin(5 * a)) * math.cos(a)) for a in [TAU * j / 14 for j in range(14)]])
    return loft(rings)


def roll():
    """A roll of cloth about the x axis, its windings at the +x end."""
    return join(turn(lathe([(0, -0.300), (0.058, -0.300), (0.061, -0.10), (0.060, 0.300), (0.049, 0.301), (0.046, 0.288), (0.034, 0.300), (0.031, 0.288), (0.018, 0.299), (0, 0.290)], 14), 'z', -90), prism([(0.052, 0.026), (0.030, 0.056), (0.044, 0.062), (0.066, 0.034)], -0.297, 0.297, 'x'))


def folded():
    """A length of cloth folded twice and laid down: four layers, each soft at its edges, no two quite over one another."""
    out = []
    for k in range(4):
        a, b, dx, dz = 0.186 - 0.003 * (k % 2), 0.130 - 0.003 * ((k + 1) % 2), 0.003 * math.sin(2.1 * k), 0.003 * math.cos(1.7 * k)
        rim = [(sx * (a - i), sz * (b - j)) for sx, sz, turned in ((1, 1, 0), (1, -1, 1), (-1, -1, 0), (-1, 1, 1)) for i, j in (((0.012, 0.0), (0.0, 0.012)) if not turned else ((0.0, 0.012), (0.012, 0.0)))]
        rim = [p for n, p in enumerate(rim) for p in ((p, ((p[0] + rim[(n + 1) % 8][0]) / 2, (p[1] + rim[(n + 1) % 8][1]) / 2)) if n % 2 else (p,))]
        sag = lambda x, z: -0.004 * (abs(x) / a) ** 3 - 0.002 * (abs(z) / b) ** 3 + 0.0012 * math.sin(23 * x + 11 * z + k)      # noqa: B023, E731
        out.append(loft([[(x * w + dx, 0.0165 * k + 0.005 + h + sag(x, z), z * w + dz) for x, z in rim] for w, h in ((0.965, 0.0), (1.0, 0.0075), (0.965, 0.0150))]))
    return join(*out)


def rounder():
    goods = fronts.goods()
    goods['wheel'] = (goods['wheel'][0], geo(lathe([(0.150, 0), (0.166, 0.010), (0.172, 0.045), (0.165, 0.080), (0.148, 0.092), (0, 0.094)], 26)))
    goods['cut'] = (goods['cut'][0], geo(prism([(0, 0)] + [(0.150 * math.sin(a), 0.150 * math.cos(a)) for a in [0.9 * j / 7 for j in range(8)]], 0.0, 0.085, 'y', 0.007)))
    market.THINGS['wound'] = market.THINGS['roll']                       # the market's, with its turns to be seen: for the draper alone
    whole(market.made('wound'))
    for what, fn in (('pippin', apple), ('cabbage', cabbage), ('roll', roll), ('folded', folded)):
        market.THINGS[what] = (market.THINGS[what][0], fn)
        market.MADE.pop(what, None)
        whole(market.made(what))
    for what in ('truckle', 'cheese', 'rind', 'lemon'):
        whole(market.made(what))
    for what in ('wheel', 'cut', 'bolt'):
        whole(goods[what][1])


def install():
    square.install()
    market.install()
    rounder()
    props.line_across = line_across
