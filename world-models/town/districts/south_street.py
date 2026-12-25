# The street's own dressing: what the shops along it have put out, what its walls carry, the gate's and the dovecote's gear.
#
# Everything is in the town's frame, y = 0 the open ground; the footways are FOOT over it. What a visitor would walk into has its solid in
# src/world/village/districts/south.js. The photographs each thing is after are in the lane's board (Pompeii's street fronts and painted
# notices, a columbarium, Rome's gates).
import math

import bpy  # noqa: F401
import numpy as np

import detail
import flora
import layout
import parts
import props
import sculpt
import tkit
from tkit import TAU, ball, block, cylinder, geo, join, lathe, move, place, prism, scatter, shift, tube, turn

FOOT = 0.14
WALL = 5.7                                                          # the garden's wall, its street face
QUAD = tkit.Geo(np.array([[-0.5, -0.5, 0], [0.5, -0.5, 0], [0.5, 0.5, 0], [-0.5, 0.5, 0]], dtype=float), np.array([0, 1, 2, 0, 2, 3]), np.array([3, 3]))


def tufts(leaf, mats, k=5, spread=1.35, seed=0):
    """Leaves meant one at a time (mats) laid k together, so a climber costs a visitor a fifth: every k-th place takes a tuft the size of its leaf."""
    r = tkit.rng(('tufts', seed))
    out = []
    for v in range(2):
        some = []
        for i in range(k):
            a, d = TAU * (i + r.random()) / k, spread * math.sqrt((i + 0.4) / k)
            p = np.array([d * math.sin(a), r.uniform(-0.1, 0.45), d * math.cos(a)])
            some.append(leaf.xf(flora.outward(p, (0.45 * p[0] + r.gauss(0, 0.45), 1.0, 0.45 * p[2] + r.gauss(0, 0.45)), 0.75 + 0.55 * r.random(), r.random() * TAU)))
        out.append((tkit.merge(some), mats[v * k::2 * k]))
    return [scatter(g, Ms) for g, Ms in out if Ms]


def sprigs(mats, size=0.34, every=3, seed=0, wide=0.95):
    """What climbs, for the same places tufts() takes: a card at every few of them, lying across the wall or the slats, that the site cuts round leaves out of.
    Each card is laid alone: the shader finds its way over a card by the piece's own size, so two in one piece come out as smears."""
    r = tkit.rng(('sprigs', seed))
    out = []
    for M in mats[::every]:
        n = M[:3, 1] / np.linalg.norm(M[:3, 1])
        d = np.array([r.gauss(0, 1), r.gauss(-0.35, 1), r.gauss(0, 1)])
        d = d - n * (d @ n)
        d /= np.linalg.norm(d)
        s = size * (0.70 + 0.60 * r.random())
        T = np.eye(4)
        T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = np.cross(d, n) * s, d * s, n * s, M[:3, 3] - d * s * 0.45 + n * 0.05 * r.random()
        out.append(T)
    return scatter(flora.card(wide, 1), out)


def climber(m, name, u0, u1, height, count, seed, lean=0.0):
    """detail.py's ivy, in cards."""
    F, _, _ = detail.front_of(name)
    r = tkit.rng(('ivy', name, seed))
    stems = []
    for k in range(3):
        x = u0 + (u1 - u0) * (0.2 + 0.3 * k)
        stems.append([(x + lean * j / 7 + 0.14 * math.sin(4.0 * j / 7 + 1.7 * k), height * j / 7 * (0.74 + 0.12 * k), 0.05) for j in range(8)])
        m.add('stone-bark', geo(tube(stems[-1], [0.035 * (1 - 0.8 * i / 7) for i in range(8)], 5)).xf(F))
    mats = []
    for _ in range(count):
        t, pts = r.random() ** 0.62 * 6.99, stems[int(r.random() * 3)]
        a, b = np.array(pts[int(t)]), np.array(pts[int(t) + 1])
        p = a + (b - a) * (t % 1) + np.array([r.gauss(0, 0.10 + 0.02 * t), r.gauss(0, 0.13), 0.02 + 0.04 * r.random()])
        if p[1] > 0.1:
            mats.append(F @ flora.outward(p, (r.gauss(0, 0.35), -0.25 + r.gauss(0, 0.35), 1.0), 0.085 + 0.05 * r.random(), r.random() * TAU))
    m.add('stone-sprig-box', sprigs(mats, 0.36, 2, (name, seed)))


def dress(name, sills, shrine=None, ivies=()):
    """A house as the forecourt's are: goods hung in its arches, drains, lamps strung under the jetty, pots on its sills, climbers."""
    m = tkit.Model('detail-' + name)
    detail.shops(m, name)
    detail.drains(m, name)
    detail.strings(m, name)
    for k, y in enumerate(sills):
        detail.sill_pots(m, name, y, k + 1)
    if shrine is not None:
        detail.street_shrine(m, name, shrine)
    for k, (u0, u1, tall, count, lean) in enumerate(ivies):
        climber(m, name, u0, u1, tall, count, 20 + k, lean)
    return m


def strokes(rows, wide, line, seed, share=(0.10, 0.34)):
    """Where the strokes of a page of writing go, in its own frame: rows of short marks, [4x4]. No letter is drawn."""
    r = tkit.rng(('strokes', seed))
    out = []
    for k in range(rows):
        x, end = 0.0, wide * (1.0 if (k + 1) % 5 else 0.45 + 0.4 * r.random())
        while x < end - 0.03:
            w = min(end - x, wide * r.uniform(*share))
            out.append(shift(x + w / 2, -line * (k + 0.5), 0) @ np.diag([w, line * 0.42, 1.0, 1.0]))
            x += w + line * 0.55
    return out


def news(m):
    """The day's news: a whitewashed board on the garden's wall under a little tiled hood, set in columns, with later sheets pinned over it."""
    F = place(WALL - 0.04, 0, 122.4, 270)
    w, y0, y1 = 3.3, 0.80, 2.24
    m.add('stone-timber-dark', geo(join(*[block(s * w / 2 - 0.05, s * w / 2 + 0.05, 0.0, y1 + 0.12, 0.0, 0.10, bevel=0.012) for s in (-1, 1)], block(-w / 2, w / 2, y1, y1 + 0.09, 0, 0.10, bevel=0.012), block(-w / 2, w / 2, y0 - 0.09, y0, 0, 0.12, bevel=0.012))).xf(F))
    m.add('stone-plaster', geo(tkit.dice(block(-w / 2 + 0.05, w / 2 - 0.05, y0, y1, 0.0, 0.05, bevel=0), 0.8)).xf(F))
    hood = [prism([(0.0, y1 + 0.42), (0.46, y1 + 0.16), (0.46, y1 + 0.12), (0.0, y1 + 0.36)], -w / 2 - 0.16, w / 2 + 0.16, 'x')]
    m.add('stone-timber', geo(join(*hood, *[tube([(s * w / 2, y1 - 0.12, 0.10), (s * w / 2, y1 + 0.13, 0.40)], 0.022, 5) for s in (-1, 1)])).xf(F))
    tile = geo(turn(tkit.cylinder(0.062, 0.50, (0, 0, 0), 7), 'x', 90 + 29.5))
    m.add('stone-tile', scatter(tile, [F @ shift(-w / 2 - 0.1 + 0.135 * k, y1 + 0.31, 0.235) for k in range(26)]))
    marks = []
    for k in range(4):
        x = -w / 2 + 0.16 + 0.78 * k
        marks += [F @ shift(x, y1 - 0.30 - (0.36 if k == 1 else 0), 0.052) @ S for S in strokes(16 if k != 1 else 11, 0.64, 0.066, ('news', k))]
    m.add('stone-dark', scatter(QUAD, marks))
    heads = [F @ shift(-w / 2 + 0.16, y1 - 0.05, 0.053) @ S for S in strokes(1, 2.98, 0.21, 'headline', (0.10, 0.22))]
    m.add('stone-dado', scatter(QUAD, heads))
    r = tkit.rng('sheets')
    sheets, ink, wax = [], [], []
    for k, (x, y, tall) in enumerate(((-0.62, 1.72, 0.30), (0.98, 1.30, 0.46), (1.34, 1.70, 0.36), (-1.36, 1.10, 0.34))):
        G = F @ place(x, y, 0.075) @ tkit.rot('z', 7 * (r.random() - 0.5))
        roll = [(-tall / 2 - 0.02, 0.020), (-tall / 2, 0.004), (0, 0.0), (tall / 2, 0.002)]
        sheets.append(geo(prism([(d, y_) for y_, d in roll] + [(d - 0.004, y_) for y_, d in reversed(roll)], -0.13, 0.13, 'x')).xf(G))
        ink += [G @ shift(-0.10, tall / 2 - 0.05, 0.006) @ S for S in strokes(int(tall / 0.05) - 1, 0.20, 0.045, ('sheet', k))]
        wax.append(geo(ball(0.018, (0, tall / 2 - 0.02, 0.006), 1, (1, 1, 0.5))).xf(G))
    m.add('stone-bread', sheets)
    m.add('stone-dark', scatter(QUAD, ink))
    m.add('stone-cloth-red', wax)
    # a bench under it, and a pot of paint with its brush
    m.add('stone-timber', geo(join(block(-1.2, 1.2, 0.40, 0.45, 0.16, 0.46, bevel=0.012), *[block(x - 0.04, x + 0.04, 0, 0.40, 0.19, 0.43, bevel=0.01) for x in (-0.95, 0.95)])).xf(F))
    m.add('stone-clay', geo(move(lathe([(0, 0), (0.07, 0), (0.095, 0.09), (0.085, 0.13), (0.07, 0.12), (0, 0.10)], 12), 0.9, 0.45, 0.3)).xf(F))
    m.add('stone-timber-dark', geo(tube([(0.9, 0.52, 0.3), (0.99, 0.74, 0.26)], 0.008, 4)).xf(F))
    parts.bracket_lantern(m, F, 1.95, 2.95, 'night', watts=120.0, out=0.9)


def notices(m):
    """Who sells what, painted along the garden's wall by the trades that paid for it: a wine seller's jars and cups, a baker's scored loaves. No word is spelled."""
    F = place(WALL - 0.03, 0, 133.9, 270)
    w, tall = 2.55, 1.62
    put = {}

    def paint(mat, shape, G, deep=0.036):
        put.setdefault(mat, []).append(geo(prism(shape, deep - 0.006, deep, 'z')).xf(G))
    round__ = lambda rx, ry, n=22, x=0.0, y=0.0: [(x + rx * math.sin(TAU * k / n), y + ry * math.cos(TAU * k / n)) for k in range(n)]      # noqa: E731
    box_ = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]      # noqa: E731
    both_ = lambda half: half + [(-x, y) for x, y in reversed(half) if x > 1e-6]      # noqa: E731
    jar = both_([(0.0, -0.50), (0.035, -0.49), (0.06, -0.38), (0.15, -0.18), (0.215, 0.04), (0.20, 0.17), (0.12, 0.27), (0.065, 0.32), (0.06, 0.46), (0.095, 0.49), (0.095, 0.53)])
    cup = both_([(0.0, -0.02), (0.075, -0.02), (0.07, 0.0), (0.018, 0.02), (0.018, 0.08), (0.09, 0.115), (0.13, 0.20), (0.135, 0.235)])
    for k, ground in enumerate(('stone-plaster-ochre', 'stone-plaster')):
        G = F @ shift(-1.42 + 2.84 * k, 1.50, 0)
        m.add(ground, geo(tkit.dice(block(-w / 2, w / 2, -tall / 2, tall / 2, 0.0, 0.028, bevel=0), 0.9)).xf(G))
        for a, b, mat, d in ((0.0, 0.065, 'stone-cloth-red', 0.034), (0.10, 0.115, 'stone-cloth-brown', 0.033)):      # a broad band and a fine line inside it
            x, y = w / 2 - a, tall / 2 - a
            for s in (-1, 1):
                paint(mat, box_(-x, x, min(s * y, s * (y - b + a)), max(s * y, s * (y - b + a))), G, d)
                paint(mat, box_(min(s * x, s * (x - b + a)), max(s * x, s * (x - b + a)), -y, y), G, d)
        paint('stone-cloth-brown', box_(-w / 2 + 0.24, w / 2 - 0.24, -0.475, -0.445), G)      # the shelf it all stands on
        if k == 0:
            for n, x in enumerate((-0.78, -0.26, 0.26)):
                J = G @ shift(x, 0.065, 0)
                paint(('stone-cloth-red', 'stone-clay', 'stone-cloth-red')[n], jar, J, 0.038)
                for s in (-1, 1):
                    put.setdefault('stone-cloth-brown', []).append(geo(tube([(s * 0.065, 0.43, 0.036), (s * 0.155, 0.42, 0.036), (s * 0.175, 0.30, 0.036), (s * 0.155, 0.23, 0.036)], 0.012, 4)).xf(J))
                paint('stone-plaster-ochre', box_(-0.205, 0.205, 0.05, 0.085), J, 0.041)
                paint('stone-plaster-ochre', box_(-0.19, 0.19, -0.05, -0.035), J, 0.041)
            for x, y in ((0.70, -0.425), (0.98, -0.425), (0.84, -0.16)):
                paint('stone-cloth-brown', cup, G @ shift(x, y, 0))
                paint('stone-fruit-plum', box_(-0.118, 0.118, 0.196, 0.222), G @ shift(x, y, 0), 0.040)
        else:
            for x, y in ((-0.80, -0.27), (-0.27, -0.27), (-0.535, 0.09)):      # round loaves, scored in eight as Pompeii's are
                L = G @ shift(x, y, 0)
                paint('stone-clay', round__(0.255, 0.175), L, 0.036)
                paint('stone-bread', round__(0.232, 0.152), L, 0.040)
                for j in range(4):
                    put.setdefault('stone-cloth-brown', []).append(geo(block(-0.225, 0.225, -0.006, 0.006, 0.036, 0.0415, bevel=0)).xf(L @ np.diag([1.0, 0.655, 1.0, 1.0]) @ tkit.rot('z', 45 * j + 10)))
            for j in range(9):                                          # and a sheaf of wheat standing by them
                A = G @ shift(0.70 + 0.022 * (j - 4), -0.17, 0) @ tkit.rot('z', 24 - 6 * j)
                paint('stone-cloth-ochre', box_(-0.006, 0.006, -0.28 / math.cos(math.radians(24 - 6 * j)), 0.42), A, 0.036)
                paint('stone-cloth-ochre', both_([(0.0, 0.40), (0.022, 0.45), (0.024, 0.56), (0.010, 0.65), (0.0, 0.70)]), A, 0.039)
                for i in range(4):
                    paint('stone-cloth-brown', [(0.0, 0.44 + 0.055 * i), (0.021, 0.475 + 0.055 * i), (0.0, 0.452 + 0.055 * i), (-0.021, 0.475 + 0.055 * i)], A, 0.0415)
            paint('stone-cloth-brown', box_(0.60, 0.80, -0.20, -0.14), G, 0.042)
        put.setdefault('stone-cloth-brown', []).extend(QUAD.xf(G @ shift(-0.92, -0.52, 0.034) @ S) for S in strokes(3, 1.84, 0.062, ('notice', k), (0.05, 0.16)))
    for mat, geos in put.items():
        m.add(mat, tkit.merge(geos))
    # the painter's trestle and pots
    m.add('stone-timber', geo(join(block(1.5, 2.7, 0.62, 0.66, 0.14, 0.42, bevel=0.01), *[tube([(x, 0, 0.12 + 0.32 * s), (x, 0.62, 0.28)], 0.022, 5) for x in (1.62, 2.58) for s in (0, 1)])).xf(F))
    for k, mat in enumerate(('stone-cloth-red', 'stone-cloth-blue', 'stone-cloth-ochre')):
        m.add('stone-clay', geo(move(lathe([(0, 0), (0.055, 0), (0.075, 0.08), (0.065, 0.11), (0.055, 0.10), (0, 0.085)], 11), 1.75 + 0.27 * k, 0.66, 0.28)).xf(F))
        m.add(mat, geo(move(cylinder(0.052, 0.012, (0, 0, 0), 10, 0), 1.75 + 0.27 * k, 0.755, 0.28)).xf(F))
    parts.bracket_lantern(m, F, 0.0, 3.05, 'night', watts=130.0, out=0.95)


def cards(m):
    """The card seller's tray before the domus: painted cards in rows on a sloping board, and a slate of what each has done of late."""
    F = place(-3.62, FOOT, 104.1, 90)
    m.add('stone-timber', geo(join(*[tube([(sx * 0.62, 0, sz * 0.26), (sx * 0.56, 0.86, -sz * 0.18)], 0.022, 5) for sx in (-1, 1) for sz in (-1, 1)], block(-0.6, 0.6, 0.50, 0.53, -0.03, 0.03, bevel=0))).xf(F))
    T = F @ shift(0, 0.90, 0) @ tkit.rot('x', 24)
    m.add('stone-timber', geo(join(block(-0.80, 0.80, -0.025, 0.0, -0.40, 0.40, bevel=0), *[block(-0.80, 0.80, 0.0, 0.028, z - 0.012, z + 0.012, bevel=0) for z in (-0.39, -0.13, 0.13, 0.39)], *[block(s * 0.79 - 0.012, s * 0.79 + 0.012, 0.0, 0.028, -0.40, 0.40, bevel=0) for s in (-1, 1)])).xf(T))
    r = tkit.rng('cards')
    laid = {}
    face = geo(turn(block(-0.5, 0.5, -0.5, 0.5, -0.5, 0.5, bevel=0), 'x', 0))
    for row in range(3):
        for k in range(9):
            if r.random() < 0.08:
                continue
            G = T @ place(-0.68 + 0.17 * k, 0.012 + 0.004 * r.random(), -0.26 + 0.26 * row, 8 * (r.random() - 0.5))
            laid.setdefault('stone-cloth-cream', []).append(G @ np.diag([0.128, 0.006, 0.180, 1.0]))
            back = r.choice(('stone-cloth-red', 'stone-cloth-blue', 'stone-cloth-green', 'stone-cloth-violet', 'stone-cloth-ochre', 'stone-cloth-teal'))
            laid.setdefault(back, []).append(G @ shift(0, 0.004, 0.0) @ np.diag([0.108, 0.004, 0.158, 1.0]))
            laid.setdefault('stone-gold', []).append(G @ shift(0, 0.0055, -0.018) @ tkit.rot('y', 45 * (k % 2)) @ np.diag([0.052, 0.004, 0.052, 1.0]))
    for mat, Ms in laid.items():
        m.add(mat, scatter(face, Ms))
    # the slate: three weeks of each, up, level or down
    S = F @ place(1.18, 0.0, -0.18, -14) @ tkit.rot('x', -9)
    m.add('stone-timber', geo(join(*[block(s * 0.30 - 0.022, s * 0.30 + 0.022, 0, 1.26, -0.02, 0.02, bevel=0) for s in (-1, 1)], block(-0.30, 0.30, 1.22, 1.26, -0.02, 0.02, bevel=0), block(-0.30, 0.30, 0.34, 0.38, -0.02, 0.02, bevel=0), tube([(0, 1.1, -0.02), (0, 0.0, -0.42)], 0.018, 5))).xf(S))
    m.add('stone-slate', geo(block(-0.28, 0.28, 0.38, 1.22, -0.012, 0.008, bevel=0)).xf(S))
    arrows = {'stone-cloth-green': (0, []), 'stone-cloth-cream': (90, []), 'stone-cloth-red': (180, [])}
    tri = tkit.Geo(np.array([[-0.5, -0.4, 0], [0.5, -0.4, 0], [0, 0.5, 0]], dtype=float), np.array([0, 1, 2]), np.array([3]))
    for row in range(8):
        m.add('stone-cloth-cream', geo(block(-0.25, -0.11 + 0.03 * (row % 3), 1.145 - 0.098 * row, 1.163 - 0.098 * row, 0.008, 0.0095, bevel=0)).xf(S))
        for k in range(3):
            turn_, Ms = arrows[r.choice(tuple(arrows))]
            Ms.append(S @ shift(0.03 + 0.10 * k, 1.155 - 0.098 * row, 0.0095) @ tkit.rot('z', turn_) @ np.diag([0.056, 0.056, 1.0, 1.0]))
    for mat, (_, Ms) in arrows.items():
        m.add(mat, scatter(tri, Ms))
    lamp = lathe([(0, 0), (0.05, 0), (0.085, 0.03), (0.06, 0.06), (0, 0.06)], 10)
    m.add('stone-clay', geo(lamp).xf(F @ shift(-0.72, 1.07, -0.36)))
    m.add('lit-fire', geo(tkit.cone(0.022, 0.09, (0.06, 0.05, 0), 6)).xf(F @ shift(-0.72, 1.07, -0.36)), 'night')


def bids(m):
    """The auction's urn: an offer goes in through the lid, sealed, and nobody sees another's."""
    F = place(-3.55, 0.0, 120.05, 90)
    m.add('stone-marble', geo(join(block(-0.34, 0.34, 0, 0.12, -0.34, 0.34, bevel=0.02), block(-0.26, 0.26, 0.12, 0.80, -0.26, 0.26, bevel=0.012), block(-0.33, 0.33, 0.80, 0.90, -0.33, 0.33, bevel=0.02))).xf(F))
    urn = join(lathe([(0, 0.90), (0.13, 0.90), (0.14, 0.93), (0.07, 0.97), (0.07, 1.00), (0.19, 1.14), (0.235, 1.30), (0.21, 1.44), (0.13, 1.52), (0.12, 1.57), (0.155, 1.60), (0.155, 1.62), (0, 1.62)], 22),
               *[tube([(s * 0.13, 1.55, 0), (s * 0.27, 1.54, 0), (s * 0.29, 1.40, 0), (s * 0.215, 1.31, 0)], 0.017, 6) for s in (-1, 1)])
    m.add('stone-bronze', geo(urn).xf(F))
    m.add('stone-gold', geo(join(lathe([(0.236, 1.27), (0.244, 1.285), (0.236, 1.30)], 22), lathe([(0, 1.62), (0.13, 1.62), (0.10, 1.66), (0, 1.67)], 18))).xf(F))
    m.add('stone-dark', geo(block(-0.075, 0.075, 1.660, 1.674, -0.013, 0.013, bevel=0)).xf(F))
    r = tkit.rng('bids')
    tab, wax = geo(block(-0.07, 0.07, 0, 0.020, -0.045, 0.045, bevel=0)), geo(lathe([(0, 0.02), (0.017, 0.02), (0.013, 0.029), (0, 0.030)], 9))
    at = [F @ place(0.03, 1.690, 0.0, 0) @ tkit.rot('x', 74) @ tkit.rot('y', 90)]
    m.add('stone-rope', geo(move(props.basket_shape(0.25, 0.24), 0.62, 0, 0.12)).xf(F))
    for k in range(11):
        a, d = r.random() * TAU, 0.15 * r.random()
        at.append(F @ place(0.62 + d * math.sin(a), 0.13 + 0.022 * k, 0.12 + d * math.cos(a), r.random() * 360) @ tkit.rot('x', 24 * (r.random() - 0.5)))
    at += [F @ place(0.20, 0.90, 0.22, 25), F @ place(-0.22, 0.90, 0.23, -40), F @ place(-0.21, 0.92, 0.22, 12)]
    m.add('stone-timber', scatter(tab, at))
    m.add('stone-cloth-red', scatter(wax, at))
    parts.bracket_lantern(m, place(-4.3, 0, 119.0, 90) @ shift(0, 0, 0), -0.45, 3.1, 'night', watts=110.0, out=0.55)


def draper(m):
    """The draper's front, the last arch before the dovecote: lengths of cloth over a rail and bolts on a trestle, every one with its tag."""
    F = place(-4.30, FOOT, 134.1, 90)
    m.add('stone-timber', geo(join(block(-1.45, 1.45, 0.70, 0.75, 0.10, 0.66, bevel=0.01), *[tube([(sx * 1.28, 0, 0.14 + 0.46 * sz), (sx * 1.20, 0.70, 0.38)], 0.026, 5) for sx in (-1, 1) for sz in (0, 1)])).xf(F))
    rail = 2.28
    m.add('stone-timber-dark', geo(join(tube([(-1.72, rail, 0.34), (1.72, rail, 0.34)], 0.024, 6), *[tube([(s * 1.62, rail, 0.34), (s * 1.62, rail + 0.10, 0.02)], 0.014, 5) for s in (-1, 1)])).xf(F))
    r = tkit.rng('draper')
    hues = ('stone-cloth-teal', 'stone-cloth-red', 'stone-cloth-ochre', 'stone-cloth-violet', 'stone-cloth-green', 'stone-cloth-blue')
    tags = []
    for k, x in enumerate((-1.40, -1.02, 1.00, 1.38)):                  # hung either side of the arch, a hand's breadth of folds
        w, drop = 0.33, 1.02 + 0.22 * r.random()
        pts = [(x - w / 2 + w * j / 12, 0.34 + 0.034 * math.sin(j * 1.9 + k) + 0.012 * math.sin(j * 4.1)) for j in range(13)]
        for side, long in ((0.030, drop), (-0.030, drop * 0.62)):
            m.add(hues[k], geo(prism([(a, b + side) for a, b in pts] + [(a, b + side - 0.010) for a, b in reversed(pts)], rail - long, rail + 0.022, 'y')).xf(F))
        tags.append(F @ place(x + 0.10, rail - drop + 0.10, 0.405, 0) @ tkit.rot('z', 12 * (r.random() - 0.5)))
    bolt = geo(turn(lathe([(0, -0.30), (0.062, -0.30), (0.066, -0.29), (0.068, 0.0), (0.066, 0.29), (0.062, 0.30), (0, 0.30)], 14), 'x', 90))
    rolls = {}
    for k in range(13):
        row = 0 if k < 8 else 1
        x = -1.26 + 0.155 * k if row == 0 else -1.18 + 0.155 * (k - 8)
        G = F @ place(x, 0.818 + 0.118 * row, 0.38, 3 * (r.random() - 0.5))
        rolls.setdefault(hues[(k * 5 + row) % 6], []).append(G)
        if k % 2 == 0:
            tags.append(G @ shift(0, -0.03, 0.315))
    for mat, Ms in rolls.items():
        m.add(mat, scatter(bolt, Ms))
    for k in range(4):                                                   # and folded, in two piles
        for j in range(2):
            m.add(hues[(k + 3 * j) % 6], geo(tkit.box(0.40, 0.062, 0.34, (0.52 + 0.50 * j, 0.782 + 0.066 * k, 0.38), bevel=0.022)).xf(F))
    tag = geo(block(-0.034, 0.034, -0.075, 0.0, -0.003, 0.003, bevel=0))
    m.add('stone-cloth-cream', scatter(tag, tags))
    m.add('stone-dark', scatter(QUAD, [T @ shift(0, -0.024 - 0.018 * j, 0.004) @ np.diag([0.046 - 0.012 * (j % 2), 0.007, 1.0, 1.0]) for T in tags for j in range(3)]))


def round_():
    """Something round to pile: few faces, the shading of a ball."""
    rows, seg, V, T = 3, 7, [], []
    for i in range(rows + 1):
        a = math.pi * i / rows
        V += [(math.sin(a) * math.sin(TAU * k / seg), math.cos(a), math.sin(a) * math.cos(TAU * k / seg)) for k in range(seg)]
    for i in range(rows):
        for k in range(seg):
            a, b, c, d = i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k
            T += ([(a, d, c)] if i < rows - 1 else []) + ([(a, c, b)] if i else [])
    V, T = np.array(V), np.array(T)
    return sculpt.Skin(V, T, V[T].reshape(-1, 3), None, None, None)


def woven(r, h):
    """A basket whose rods show: a rib a course, a rolled rim, two ears."""
    n = 4
    side = [(r * (0.70 + 0.30 * k / n) + (0.010 if k % 2 else 0.0), h * k / n) for k in range(n + 1)]
    body = lathe([(0, 0), *side, (r * 1.09, h + 0.012), (r * 1.05, h + 0.032), (r * 0.94, h + 0.018), (r * 0.70, 0.05), (0, 0.05)], 12)
    ears = [tube([(s * r * 1.0, h + 0.01, -0.06), (s * r * 1.12, h + 0.075, -0.035), (s * r * 1.12, h + 0.075, 0.035), (s * r * 1.0, h + 0.01, 0.06)], 0.012, 5) for s in (-1, 1)]
    return geo(join(body, *ears))


def wares(m):
    """What stands out along the walls: baskets of fruit and bread, crates, a barrel, a scraper's bench. All within reach of the wall."""
    r = tkit.rng('wares')
    fill = {'fruit': (('stone-fruit-red', 'stone-fruit-gold'), 0.052), 'plum': (('stone-fruit-plum', 'stone-fruit-plum'), 0.040), 'bread': (('stone-bread', 'stone-bread'), 0.085), 'nuts': (('stone-cloth-brown', 'stone-bread'), 0.030), 'greens': (('stone-leaf-box', 'stone-leaf-olive'), 0.070)}
    basket, balls, fills = woven(0.25, 0.24), round_(), {}
    baskets, crates = [], []

    def put(x, y, z, what, tilt=0.0):
        G = place(x, y, z, r.random() * 360) @ tkit.rot('x', tilt)
        baskets.append(G)
        mats, size = fill[what]
        n = int(0.090 / size ** 1.85)
        for k in range(n):
            a, d = k * 2.39996, 0.215 * math.sqrt((k + 0.5) / n)
            q = size * (0.85 + 0.3 * r.random())
            fills.setdefault(mats[r.random() < 0.35], []).append(G @ place(d * math.sin(a), 0.200 + 0.070 * (1 - (d / 0.215) ** 2), d * math.cos(a), r.random() * 360) @ np.diag([q, q * (0.62 if what == 'bread' else 0.92), q, 1.0]))
    # east, under the violet awnings: the fruiterer's step and the oil seller's
    for k, what in enumerate(('fruit', 'greens', 'plum')):
        crates.append(place(3.93, FOOT, 107.55 + 0.72 * k - 0.0, 90) @ np.diag([0.9, 0.72, 0.9, 1.0]))
        put(3.93, FOOT + 0.32, 107.55 + 0.72 * k, what, 0)
    put(3.98, FOOT, 112.05, 'nuts')
    put(3.95, FOOT, 112.62, 'fruit')
    # west: the domus's far arch, bread in the morning
    for k, what in enumerate(('bread', 'bread', 'nuts')):
        put(-3.96, FOOT, 118.75 - 0.60 * k, what)
    put(-3.98, FOOT, 128.5, 'greens')
    put(-3.96, FOOT, 132.0, 'plum')
    m.add('stone-rope', scatter(basket, baskets))
    box_ = geo(join(*[block(-0.40, 0.40, y, y + 0.085, s * 0.29 - 0.012, s * 0.29 + 0.012, bevel=0) for y in (0.03, 0.16, 0.29) for s in (-1, 1)], *[block(s * 0.40 - 0.012, s * 0.40 + 0.012, y, y + 0.085, -0.29, 0.29, bevel=0) for y in (0.03, 0.16, 0.29) for s in (-1, 1)], *[block(sx * 0.37 - 0.022, sx * 0.37 + 0.022, 0, 0.40, sz * 0.26 - 0.022, sz * 0.26 + 0.022, bevel=0) for sx in (-1, 1) for sz in (-1, 1)], block(-0.39, 0.39, 0.03, 0.05, -0.28, 0.28, bevel=0)))
    m.add('stone-timber', scatter(box_, crates + [place(-3.95, FOOT, 121.55, 88), place(-3.97, FOOT + 0.45, 121.6, 96, 0.8), place(4.72, 0, 137.9, 12), place(-5.35, 0, 119.35, 8)]))
    for mat, Ms in fills.items():
        m.add(mat, scatter(balls, Ms))
    b, hoops = props.barrel_shape(0.86, 0.29)
    B, H = geo(b), geo(hoops)
    for x, z in ((-5.0, 120.3), (4.86, 117.95), (-5.15, 138.35)):
        m.add('stone-timber', B.at(x, 0, z, 40 * z))
        m.add('stone-iron', H.at(x, 0, z))
    broom = join(tube([(0, 0.32, 0), (0, 1.45, 0)], 0.013, 5), lathe([(0, 0.0), (0.085, 0.0), (0.045, 0.30), (0.02, 0.38), (0, 0.38)], 9))
    m.add('stone-timber', geo(turn(broom, 'x', -11)).at(4.12, FOOT, 104.35, 270))
    guard = geo(lathe([(0, 0), (0.17, 0), (0.175, 0.30), (0.145, 0.50), (0.08, 0.60), (0, 0.62)], 12))      # guard stones where a cart would clip a corner
    m.add('stone-travertine', scatter(guard, [place(s * 4.22, FOOT, z, 50 * z) for s, z in ((-1, 102.05), (-1, 118.95), (-1, 121.05), (-1, 135.95), (1, 100.95), (1, 115.85), (1, 139.15))]))


def household(m):
    """Round the burrow's door: a garland over it, a laurel in a jar each side, a cradle set ready."""
    F, _, _ = detail.front_of('domus')
    u = 17.0 / 5 * 2.5
    leaf = [(u - 1.35 + 2.7 * k / 40, 3.02 - 0.24 * math.sin(math.pi * k / 40), 0.09) for k in range(41)]
    m.add('stone-bark', geo(tube(leaf[::4], 0.022, 5)).xf(F))
    for s in (-1, 1):                                                   # hung by a loop of cord from a nail each side
        x, y = u + s * 1.35, 3.02
        m.add('stone-rope', geo(join(tube([(x - 0.045, y - 0.02, 0.09), (x, y + 0.24, 0.05), (x + 0.045, y - 0.02, 0.09)], 0.011, 4), tube([(x - s * 0.02, y, 0.09), (x + s * 0.05, y - 0.30, 0.07)], 0.013, 4))).xf(F))
        m.add('stone-iron', geo(tube([(x, y + 0.235, -0.02), (x, y + 0.25, 0.085)], 0.014, 5)).xf(F))
    r = tkit.rng('garland')
    m.add('stone-sprig-box', sprigs([F @ flora.outward(np.array(leaf[int(r.random() * 41)]) + np.array([0, r.gauss(0, 0.04), 0.03]), (r.gauss(0, 0.6), r.gauss(-0.2, 0.6), 1.0), 1.0, 0) for _ in range(110)], 0.24, 1, 'garland'))
    for s in (-1, 1):
        J = F @ place(u + s * 1.52, FOOT, 0.30, 40 * s)
        m.add('stone-clay', geo(lathe([(0, 0), (0.13, 0), (0.15, 0.04), (0.20, 0.26), (0.215, 0.30), (0.215, 0.35), (0.175, 0.35), (0.15, 0.30), (0, 0.29)], 18)).xf(J))
    # the cradle, on rockers: a place kept for somebody who has not come yet
    C = F @ place(u + 2.25, FOOT, 0.48, 6)
    side = prism([(-0.40, 0.20), (0.40, 0.20), (0.45, 0.48), (-0.45, 0.60)], -0.012, 0.012, 'z')
    boards = [turn(side.copy(), 'x', s * 9, (0, 0.2, 0)) for s in (-1, 1)]
    boards = [move(b, 0, 0, s * 0.185) for b, s in zip(boards, (1, -1))]
    boards += [block(-0.41, -0.385, 0.20, 0.70, -0.21, 0.21, bevel=0.02), block(0.385, 0.41, 0.20, 0.50, -0.21, 0.21, bevel=0.02), block(-0.40, 0.40, 0.19, 0.215, -0.18, 0.18, bevel=0)]
    for x in (-0.33, 0.33):
        boards.append(tube([(x, 0.115, -0.30), (x, 0.045, -0.17), (x, 0.02, 0), (x, 0.045, 0.17), (x, 0.115, 0.30)], 0.019, 6))
        boards += [block(x - 0.016, x + 0.016, 0.04, 0.22, s * 0.15 - 0.016, s * 0.15 + 0.016, bevel=0) for s in (-1, 1)]
    m.add('stone-timber', geo(join(*boards)).xf(C))
    quilt = tkit.box(0.70, 0.15, 0.31, (0.04, 0.35, 0), bevel=0.055)
    tkit.dice(quilt, 0.17)
    flora.rough(quilt, 0.022, 9.0, 2)
    m.add('stone-cloth-cream', geo(quilt).xf(C))
    fold = tkit.box(0.40, 0.05, 0.31, (0.16, 0.43, 0), bevel=0.02)
    tkit.dice(fold, 0.17)
    flora.rough(fold, 0.014, 9.0, 5)
    m.add('stone-cloth-violet', geo(fold).xf(C))
    m.add('stone-cloth-cream', geo(ball(0.115, (-0.25, 0.45, 0), 2, (0.75, 0.5, 1.15))).xf(C))


def bed_and_verge(road, green):
    """Under the road's stones a dark bed, where the bare earth shone through every joint; and what grows and lies along the kerbs."""
    for s in (-1, 1):                                                   # the kerbs' own faces: the slabs are laid as tops alone (export_site.py, top_faces)
        for a, b, y in ((2.195, 2.23, 0.156),):
            road.add('stone-travertine', tkit.dice(block(min(s * a, s * b), max(s * a, s * b), -0.10, y, 91.0, 151.5, bevel=0), 1.6))
        road.add('stone-basalt', tkit.dice(block(min(s * 2.5, s * 4.3), max(s * 2.5, s * 4.3), 0.0, 0.1335, 91.0, 151.5, bevel=0), 3.0))      # under the footways' joints
    road.add('stone-basalt', tkit.dice(block(-2.21, 2.21, -0.12, -0.012, 91.0, 151.6, bevel=0), 3.0))
    for x, z, q in ((-5.0, 97.0, 0.56), (5.0, 99.6, 0.62), (4.9, 117.2, 0.36), (-5.0, 137.0, 0.56)):      # the jars that wait beside the road stand on a slab, where they hung over the earth
        road.add('stone-travertine', geo(block(x - q, x + q, -0.12, 0.128, z - q, z + q, bevel=0.03)))
    r = tkit.rng('verge')
    tufts = []
    for _ in range(170):
        z, s = r.uniform(91.5, 151), r.choice((-1, 1))
        where = r.random()
        if where < 0.45:                                                  # in the gutter
            x, y, q = s * r.uniform(2.05, 2.19), -0.02, 0.05 + 0.08 * r.random()
        else:                                                             # at the foot of the walls, where nobody treads
            x, y, q = s * (4.28 if not (s > 0 and 116.2 < z < 138.8 or s < 0 and (z > 136.2 or 119.2 < z < 120.8)) else r.uniform(4.45, 5.5)), 0.13 if where < 0.9 else 0.0, 0.07 + 0.13 * r.random()
            if abs(x) > 4.3:
                y = -0.03
            if s > 0 and 125.8 < z < 130.2:
                continue
        tufts.append(place(x, y - 0.30 * q, z, r.random() * 360, q))
    for _ in range(90):                                                  # and thick by the garden's outer wall and round the dovecote
        a = r.random()
        x, z = (r.uniform(4.6, 5.6), r.choice((r.uniform(118.8, 125.2), r.uniform(130.8, 137.4)))) if a < 0.5 else (r.uniform(-13.0, -4.5), r.choice((139.75, 146.2)) + 0.12 * r.random())
        q = 0.12 + 0.16 * r.random()
        tufts.append(place(x, -0.03 - 0.30 * q, z, r.random() * 360, q))
    green.add('stone-blade-grass', scatter(flora.card(1.0), tufts))
    straw, stones = [], []
    for _ in range(36):
        x, z = r.gauss(-1.1, 0.8), r.gauss(118.6, 2.4)
        if abs(x) < 2.1:
            straw.append(place(x, 0.052, z, r.random() * 360) @ np.diag([0.006, 0.006, 0.05 + 0.07 * r.random(), 1.0]))
    for _ in range(64):
        s = r.choice((-1, 1))
        q = 0.012 + 0.03 * r.random() ** 2
        stones.append(place(s * r.uniform(2.02, 2.19), 0.0, r.uniform(91.5, 151), r.random() * 360) @ np.diag([q * 1.4, q, q, 1.0]))
    green.add('stone-thatch', scatter(geo(tube([(0, 0, -1.0), (0, 0, 1.0)], 1.0, 3, caps=False)), straw))
    green.add('stone-tufa', scatter(geo(ball(1.0, (0, 0.3, 0), 1)), stones))


# -- the dovecote and the gate

def dove(asleep):
    """A white dove on a ledge, facing +z, its feet at the origin: (body, bill and feet)."""
    e, p, b = sculpt.ell, sculpt.path, sculpt.blend
    body = b(0.05, e((0, 0.105, 0.0), (0.062, 0.066, 0.115), (-18, 0, 0)), e((0, 0.125, 0.062), (0.052, 0.058, 0.052)))
    if asleep:
        body = b(0.03, body, e((0, 0.180, 0.050), (0.036, 0.033, 0.042)))
        bill = p([(0, 0.170, 0.088), (0, 0.158, 0.104)], [0.009, 0.004])
    else:
        body = b(0.03, body, p([(0, 0.150, 0.070), (0, 0.205, 0.090)], [0.040, 0.027]), e((0, 0.225, 0.100), (0.029, 0.029, 0.034)))
        bill = p([(0, 0.220, 0.128), (0, 0.212, 0.152)], [0.009, 0.003])
    tail = p([(0, 0.085, -0.080), (0, 0.055, -0.185)], [0.040, 0.046], ((0, 1, 0.3), 0.22))
    wings = sculpt.both(e((0.054, 0.112, -0.030), (0.017, 0.048, 0.112), (-20, 6, 0)))
    whole = b(0.012, b(0.03, body, tail), wings)
    feet = sculpt.both(p([(0.022, 0.05, 0.012), (0.024, 0.006, 0.018), (0.026, 0.005, 0.044)], [0.007, 0.006, 0.005]))
    return sculpt.mould(whole, 0.0085, 540, eps=0.006), sculpt.mould(b(0.0, bill, feet), 0.0045, 190)


def doves(m):
    """The town's post at home: on the ledges, on the sill of the counter, on the ridge, a few about the ground by day."""
    M = layout.place(-9.6, 0, 143.0, 90)
    r = tkit.rng('doves')
    hx = 3.1
    up, down = [], []
    for name, yaw in (('front', 0), ('left', 270), ('right', 90)):
        G = M @ place(0, 0, 0, yaw)
        for j in range(5):
            for i in range(5):
                if r.random() < (0.30 if name == 'front' else 0.15):
                    u = -hx + 6.2 * (i + 0.5) / 5 + 0.25 * (j % 2) + r.choice((-0.34, 0.34))
                    (down if r.random() < 0.4 else up).append(G @ place(max(-2.6, min(2.6, u)), 4.4 + 0.95 * j, hx + 0.17, r.uniform(-75, 75)))
    up += [M @ place(1.02, 1.03, hx + 0.10, 35), M @ place(-1.52, 4.40, hx + 0.17, -20)]
    white, bill = dove(False)
    white2, bill2 = dove(True)
    ground = [place(-4.9 + 0.5 * math.sin(2.4 * k), -0.01, 142.6 + 0.62 * math.cos(2.4 * k) + 0.3 * k, 137 * k) for k in range(5)]
    m.add('stone-fur-white', scatter(white, up))
    m.add('stone-beak', scatter(bill, up))
    m.add('stone-fur-white', scatter(white2, down))
    m.add('stone-beak', scatter(bill2, down))
    m.add('stone-fur-white', scatter(white, ground), 'day')
    m.add('stone-beak', scatter(bill, ground), 'day')
    # letters waiting: a second, fuller set in the rack, tied rolls in a basket on the counter; a ladder to the ledges; travelling cages
    F0 = M @ shift(-hx, 0, hx)
    roll = geo(turn(lathe([(0, -0.13), (0.026, -0.13), (0.026, 0.13), (0, 0.13)], 6), 'x', 90))
    tie = geo(turn(lathe([(0.0265, -0.012), (0.030, 0), (0.0265, 0.012)], 6), 'x', 90))
    rolls = [F0 @ place(3.1 - 1.12 + 0.3 * i + 0.055 * j, 1.262 + 0.3 * k + 0.045 * (j == 1), -1.90 + 0.05 * r.random(), 6 * (r.random() - 0.5)) for k in range(5) for i in range(8) for j in range(3) if r.random() < 0.52]
    B = F0 @ place(3.1 - 0.72, 1.03, -0.08, 0)
    m.add('stone-rope', geo(props.basket_shape(0.19, 0.15)).xf(B))
    rolls += [B @ place(0.10 * math.sin(2.4 * k), 0.155 + 0.02 * (k % 3), 0.07 * math.cos(2.4 * k), 60 * k) @ tkit.rot('x', -24 - 30 * (k % 2)) for k in range(9)]
    m.add('stone-cloth-cream', scatter(roll, rolls))
    m.add('stone-cloth-red', scatter(tie, rolls))
    m.light((F0 @ np.array([3.1, 1.95, -1.0, 1.0]))[:3], 'lit-window', 60.0, 0.1, 'night')
    m.light((F0 @ np.array([3.1, 1.95, -1.0, 1.0]))[:3], 'lit-window', 60.0, 0.1, 'day')
    L = M @ place(-1.90, 0, hx + 0.62, 0) @ tkit.rot('x', -7.5)
    m.add('stone-timber', geo(join(*[tube([(s * 0.21, 0, 0), (s * 0.17, 4.65, 0)], 0.024, 6) for s in (-1, 1)], *[tube([(-0.205 + 0.0008 * k, 0.32 + 0.33 * k, 0), (0.205 - 0.0008 * k, 0.32 + 0.33 * k, 0)], 0.015, 5) for k in range(13)])).xf(L))
    cage = [block(-0.30, 0.30, y, y + 0.02, -0.21, 0.21, bevel=0) for y in (0.0, 0.34)] + [tube([(x, 0.01, z), (x, 0.35, z)], 0.007, 4) for x in np.linspace(-0.29, 0.29, 9) for z in (-0.20, 0.20)] + [tube([(x, 0.01, z), (x, 0.35, z)], 0.007, 4) for z in np.linspace(-0.13, 0.13, 4) for x in (-0.29, 0.29)]
    cage = geo(join(*cage))
    homes = [place(-6.16, 0.02, 145.30, 84), place(-6.18, 0.385, 145.28, 97), place(-6.14, 0.02, 144.62, 92)]
    m.add('stone-rope', scatter(cage, homes))
    m.add('stone-fur-white', scatter(white2, [H @ place(0.10 * s, 0.02, 0, 70 * s) for H, s in zip(homes, (1, -1, 1))]))
    m.add('stone-beak', scatter(bill2, [H @ place(0.10 * s, 0.02, 0, 70 * s) for H, s in zip(homes, (1, -1, 1))]))


def toll(m):
    """The toll at the gate: a table against the guard house with its ledger, its dishes of coin and its chest, and the bar, up for now."""
    F = place(3.36, FOOT, 144.75, 270)
    m.add('stone-timber', geo(join(block(-0.72, 0.72, 0.74, 0.80, -0.34, 0.34, bevel=0.012), *[block(sx * 0.62 - 0.035, sx * 0.62 + 0.035, 0, 0.74, sz * 0.26 - 0.035, sz * 0.26 + 0.035, bevel=0) for sx in (-1, 1) for sz in (-1, 1)], block(-0.62, 0.62, 0.62, 0.72, 0.27, 0.30, bevel=0), block(-0.62, 0.62, 0.16, 0.20, -0.02, 0.02, bevel=0))).xf(F))
    cloth = block(-0.46, 0.46, 0.800, 0.806, -0.345, 0.345, bevel=0)
    m.add('stone-cloth-cream', geo(cloth).xf(F))
    m.add('stone-cloth-cream', geo(prism([(-0.46, 0.80), (0.46, 0.80), (0.46, 0.44), (0.23, 0.36), (0, 0.44), (-0.23, 0.36), (-0.46, 0.44)], 0.342, 0.352, 'z')).xf(F))
    book = [prism([(-0.21, 0.812), (-0.02, 0.832), (0.0, 0.822), (0.02, 0.832), (0.21, 0.812), (0.21, 0.806), (-0.21, 0.806)], -0.30, -0.02, 'z')]
    m.add('stone-cloth-cream', geo(join(*book)).xf(F))
    m.add('stone-cloth-brown', geo(block(-0.225, 0.225, 0.800, 0.808, -0.315, -0.005, bevel=0)).xf(F))
    Q = F @ shift(0, 0.8335, 0) @ tkit.rot('x', -90)
    m.add('stone-dark', scatter(QUAD, [Q @ shift(s * 0.115 - 0.075, 0.285 - 0.0, -0.006) @ S for s in (-1, 1) for S in strokes(9, 0.15, 0.027, ('ledger', s))]))
    r = tkit.rng('toll')
    dish = lathe([(0, 0.806), (0.05, 0.806), (0.10, 0.835), (0.105, 0.842), (0.09, 0.838), (0, 0.816)], 16)
    m.add('stone-bronze', [geo(move(dish.copy(), x, 0, z)).xf(F) for x, z in ((0.34, 0.12), (0.56, -0.02), (0.35, -0.16))])
    coin = geo(cylinder(0.019, 0.004, (0, 0, 0), 12, 0))
    coins = [F @ place(x + 0.06 * math.sin(2.4 * k) * (k / 9) ** 0.5, 0.826 + 0.0022 * k, z + 0.06 * math.cos(2.4 * k) * (k / 9) ** 0.5, 0) @ tkit.rot('x', 26 * (r.random() - 0.5)) for x, z in ((0.34, 0.12), (0.56, -0.02), (0.35, -0.16)) for k in range(10)]
    coins += [F @ place(-0.36 + 0.055 * k, 0.809 + 0.0045 * j, 0.20, 0) for k in range(4) for j in range(3 + 2 * k)]
    m.add('stone-gold', scatter(coin, coins))
    m.add('stone-timber', geo(join(block(-0.18, 0.18, 0, 0.44, -0.93, -0.60, bevel=0.015))).xf(F))      # his stool
    # the chest, iron-bound
    C = place(3.62, FOOT, 143.35, 270)
    m.add('stone-timber', geo(join(block(-0.40, 0.40, 0.04, 0.40, -0.25, 0.25, bevel=0.012), prism([(-0.25, 0.41)] + [(-0.25 * math.cos(a), 0.41 + 0.17 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 9)] + [(0.25, 0.41)], -0.40, 0.40, 'x'))).xf(C))
    m.add('stone-iron', geo(join(*[prism([(-0.262, 0.03), (-0.262, 0.42)] + [(-0.262 * math.cos(a), 0.42 + 0.178 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 9)] + [(0.262, 0.42), (0.262, 0.03)], x - 0.022, x + 0.022, 'x') for x in (-0.27, 0.27)], block(-0.06, 0.06, 0.32, 0.48, 0.25, 0.275, bevel=0))).xf(C))
    # the bar on its post, shod in bronze
    m.add('stone-timber', geo(join(block(2.52, 2.74, 0.1, 1.18, 146.29, 146.51, bevel=0.02), block(2.50, 2.76, 1.18, 1.24, 146.27, 146.53, bevel=0.01))))
    P = place(2.63, 1.02, 146.22, 0) @ tkit.rot('z', -64) @ shift(0, 0, 0)
    m.add('stone-timber', geo(tube([(0.17, 0, 0), (-1.4, 0, 0), (-3.07, 0, 0)], [0.046, 0.040, 0.030], 8)).xf(P))
    for x, r_ in ((-0.30, 0.047), (-1.55, 0.043), (-2.98, 0.035)):
        m.add('stone-bronze', geo(tube([(x, 0, 0), (x - 0.13, 0, 0)], r_, 8)).xf(P))
    m.add('stone-tufa', geo(block(0.16, 0.50, -0.14, 0.14, -0.13, 0.13, bevel=0.02)).xf(P))
    lamp = F @ place(-0.55, 0.806, 0.10, 0)
    m.add('stone-clay', geo(lathe([(0, 0), (0.05, 0), (0.085, 0.03), (0.06, 0.06), (0, 0.06)], 10)).xf(lamp))
    m.add('lit-fire', geo(tkit.cone(0.016, 0.07, (0.065, 0.05, 0), 7)).xf(lamp), 'night')
    m.light((3.0, 1.75, 144.6), 'lit-window', 60.0, 0.1, 'night')
    m.add('stone-tufa', geo(block(2.70, 3.40, 0.10, FOOT + 0.30, 102.95, 103.65, bevel=0.03)))          # the crier's block


def guardroom(m):
    """Outside the gate's towers: spears and shields racked against the west one, a brazier for the watch, a stack of cut wood."""
    F = place(-4.75, 0, 147.55, 180)
    m.add('stone-timber', geo(join(*[block(x - 0.035, x + 0.035, 0, 1.25, -0.10, 0.0, bevel=0) for x in (-0.80, 0.80)], block(-0.86, 0.86, 1.10, 1.17, -0.06, 0.06, bevel=0), block(-0.86, 0.86, 0.10, 0.17, -0.02, 0.16, bevel=0))).xf(F))
    spear = geo(tube([(0, 0.12, 0.13), (0, 2.12, -0.02)], 0.0145, 6))
    tip = geo(move(turn(lathe([(0, 0), (0.017, 0.0), (0.028, 0.06), (0.0, 0.25)], 6), 'x', -4.2), 0, 2.10, -0.02))
    at = [F @ shift(-0.62 + 0.25 * k, 0, 0) for k in range(4)]
    m.add('stone-timber', scatter(spear, at))
    m.add('stone-iron', scatter(tip, at))
    arc = np.linspace(-0.95, 0.95, 9)
    board = prism([(0.36 * math.sin(a), 0.36 * math.cos(a) - 0.24) for a in arc] + [(0.345 * math.sin(a), 0.345 * math.cos(a) - 0.24) for a in reversed(arc)], 0.10, 1.10, 'y', 0.004)
    boss = join(lathe([(0, 0), (0.105, 0), (0.09, 0.03), (0.05, 0.055), (0, 0.062)], 14))
    turn(boss, 'x', 90)
    for k, x in enumerate((0.42, 0.98)):
        G = F @ place(x, 0.02, 0.16 + 0.10 * k, 0) @ tkit.rot('x', -8)
        m.add('stone-cloth-red', geo(board.copy()).xf(G))
        m.add('stone-bronze', geo(join(move(boss.copy(), 0, 0.6, 0.12), *[block(s * 0.10 - 0.016, s * 0.10 + 0.016, 0.18, 1.02, 0.104, 0.112, bevel=0) for s in (-1, 1)], block(-0.20, 0.20, 0.585, 0.615, 0.108, 0.118, bevel=0))).xf(G))


NAMES = {'detail-' + n for n in ('domus', 'insula-w', 'insula-e', 'house-se', 'news', 'notices', 'cards', 'household', 'bids', 'draper', 'doves', 'toll', 'guardroom', 'goods', 'road', 'verge')}


def own():
    """[(Model, 4x4, layer or None, group)] for south.py."""
    here = np.eye(4)
    sill, sill2 = 4.3 + 0.18 + 0.95, 4.3 + 0.18 + 0.95 + 3.1
    out = [(dress('domus', (sill, sill2), 4.12, ((16.42, 16.95, 7.4, 390, -0.25),)), here, None, 'domus'),
           (dress('insula-w', (sill, sill2), 7.5, ((14.62, 14.95, 6.4, 300, -0.3),)), here, None, 'insula-w'),
           (dress('insula-e', (sill, sill2), 3.75, ((0.08, 0.62, 7.2, 390, 0.1),)), here, None, 'insula-e')]
    for (house, *_), z, u in zip((out[0], out[2]), (102.0, 100.9), (8.2, -11.2)):      # a lantern on the end each house turns to the crossing
        parts.bracket_lantern(house, place(0, 0, z, 180), u, 3.45, 'night', watts=170.0)
    house = tkit.Model('detail-house-se')
    detail.drains(house, 'house-se')
    detail.strings(house, 'house-se')
    detail.sill_pots(house, 'house-se', sill, 1)
    out.append((house, here, None, 'house-se'))
    for name, fn, group in (('news', news, 'garden-front'), ('notices', notices, 'garden-front'), ('cards', cards, 'wares-north'), ('household', household, 'wares-north'), ('bids', bids, 'wares-mid'), ('draper', draper, 'wares-mid'),
                            ('doves', doves, 'dovecote'), ('toll', toll, 'gate-gear'), ('guardroom', guardroom, 'gate-gear')):
        m = tkit.Model('detail-' + name)
        fn(m)
        out.append((m, here, None, group))
    goods, road, green = tkit.Model('detail-goods'), tkit.Model('detail-road'), tkit.Model('detail-verge')
    wares(goods)
    bed_and_verge(road, green)
    return out + [(goods, here, None, 'wares'), (road, here, None, 'ground'), (green, here, None, 'verge')]
