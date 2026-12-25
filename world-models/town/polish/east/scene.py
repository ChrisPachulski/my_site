# In the odeon's painted wall: the muses, the doors' leaves, the curtain and the set hung behind it, garlands, what the players left on the stage, and by night its fires.
# In the odeon's own frame, as odeon.py beside this has it.
import math
from functools import cache

import numpy as np

import tkit
from polish import fronts, market, square, walls
from polish.east import kit, store, yards
from polish.east.odeon import E1, FRONT, SH, WALL, fire
from tkit import TAU, ball, block, cylinder, geo, join, lathe, move, place, prism, rot, shift, tube, turn

lay, size, made = kit.lay, kit.size, kit.made


@cache
def leaf():
    """One leaf of a side door, 0.73 by 2.45, hung at x = 0 and thick either side of z = 0: stiles and rails with three sunk panels, a moulding in each: (wood, moulding)."""
    w, h, t = 0.73, 2.45, 0.028
    wood = [block(0, 0.10, 0, h, -t, t, bevel=0.006), block(w - 0.10, w, 0, h, -t, t, bevel=0.006)]
    wood += [block(0.10, w - 0.10, a, b, -t, t, bevel=0.005) for a, b in ((0, 0.14), (0.80, 0.92), (1.60, 1.72), (h - 0.12, h))]
    fields, rims = [], []
    for a, b in ((0.14, 0.80), (0.92, 1.60), (1.72, h - 0.12)):
        fields.append(block(0.10, w - 0.10, a, b, -0.010, 0.010, bevel=0))
        for s in (1, -1):
            g = geo(square.frame(w - 0.20, b - a, 0.012)).xf(shift(w / 2, (a + b) / 2, 0.010 * s) @ (np.eye(4) if s > 0 else rot('y', 180)))
            rims.append(tkit.to_bm(g))
            wood.append(move(prism([(-0.17, -0.20), (0.17, -0.20), (0.17, 0.20), (-0.17, 0.20)], 0.004 if s > 0 else -0.018, 0.018 if s > 0 else -0.004, 'z', 0.008), w / 2, (a + b) / 2, 0))
    return geo(join(*wood)), geo(join(*fields)), geo(join(*rims))


@cache
def curtain():
    """Half a curtain, hung from its rings at y = 0 and held back by a cord at -1.42, in the folds a heavy cloth falls in: x from the jamb at 0 toward the middle. {cloth, border}"""
    rows, n = [], 34
    for v in (0, 0.05, 0.14, 0.26, 0.38, 0.47, 0.54, 0.60, 0.69, 0.80, 0.90, 0.955, 1.0):
        y = -2.60 * v
        k = v / 0.545
        wide = 0.95 - 0.66 * k ** 1.7 if k < 1 else 0.29 + 0.17 * math.sin(math.pi / 2 * min(1.0, (k - 1) / 0.5))
        deep = 0.028 + 0.020 * math.sin(math.pi * min(1, v * 1.2)) - 0.012 * math.exp(-((k - 1) / 0.10) ** 2)
        row = []
        for i in range(n):
            u = i / (n - 1)
            f = math.sin(u * 5.5 * TAU + 0.9 * math.sin(3.1 * v)) + 0.28 * math.sin(u * 11 * TAU + 2 * v)
            row.append((0.02 + wide * u ** (1 + 0.25 * math.sin(math.pi * min(1, k))), y - 0.05 * u * (1 - v) * math.sin(math.pi * v), deep * f + 0.045 * math.exp(-((k - 1) / 0.22) ** 2)))
        rows.append(row)
    lab = ['border' if j == 10 else 'cloth' for j in range(12) for _ in range(n - 1)]
    return yards.stuffs(yards.quads(np.array(rows), out=(0, 0, 1)), lab)


@cache
def tassel():
    """A cord's end: a bound head and a skirt of threads, 0.16 long, hanging from y = 0."""
    return square.creased(square.whirl([(0, 0.0), (0.006, -0.002), (0.016, -0.014), (0.017, -0.030), (0.010, -0.042), (0.014, -0.048), (0.024, -0.150), (0, -0.146)], 16, lambda k, a, r, y: (r * (1 + 0.10 * math.cos(8 * a) * (k > 5)), y)))


@cache
def cypress():
    """A cypress of painted canvas on lath, for a set: round, 1 high."""
    return square.soft(square.whirl([(0, 0.0), (0.02, 0.0), (0.02, 0.06), (0.11, 0.10), (0.145, 0.24), (0.130, 0.45), (0.095, 0.68), (0.045, 0.88), (0, 1.0)], 14, lambda k, a, r, y: (r * (1 + 0.10 * math.sin(3 * a + 7 * y) + 0.06 * math.sin(5 * a - 9 * y)), y + 0.02 * math.sin(4 * a))))


def painted_set(m):
    """What is behind the curtain: a sky in five colours going down to evening, hills cut from board, and a little round temple built out before them, a path to its steps."""
    P = shift(0, SH, -8.86)
    r = tkit.rng('sky')
    tops = (2.70, 2.16, 1.86, 1.62, 1.40, 1.18)
    for k, mat in enumerate(('stone-paint-blue', 'stone-cloth-teal', 'stone-fish', 'stone-fruit-rose', 'stone-cheese', 'stone-paper')):
        line = [(x, tops[k] + (0.05 * math.sin(3.7 * x + 2.1 * k) + 0.03 * (r.random() - 0.5)) * (k > 0)) for x in np.linspace(-0.98, 0.98, 9)]
        m.add(mat, geo(prism([(-0.98, 0.2), (0.98, 0.2), *line[::-1]], 0.004 * k, 0.004 * k + 0.006, 'z')).xf(P))
    m.add('stone-petal-gold', geo(turn(lathe([(0, 0), (0.115, 0), (0.115, 0.008), (0, 0.012)], 32), 'x', 90)).xf(P @ shift(-0.44, 1.52, 0.026)))
    for mat, z, base, amp, q, s in (('stone-petal-violet', 0.05, 1.24, 0.14, 2.6, 0.4), ('stone-paint-green', 0.09, 1.02, 0.09, 3.4, 2.0), ('stone-cloth-green', 0.14, 0.84, 0.06, 4.6, 4.0)):
        line = [(x, base + amp * math.sin(q * x + s) + 0.3 * amp * math.sin(2.7 * q * x)) for x in np.linspace(-0.98, 0.98, 11)]
        m.add(mat, geo(prism([(-0.98, 0.1), (0.98, 0.1), *line[::-1]], z, z + 0.022, 'z')).xf(P))
    T = P @ shift(0.0, 0.0, 0.30)
    m.add('stone-fruit-green', geo(block(-0.98, 0.98, 0.02, 0.44, -0.12, 0.02, bevel=0)).xf(T))
    m.add('stone-cheese', geo(prism([(-0.36, 0.02), (0.30, 0.02), (0.15, 0.26), (0.20, 0.46), (-0.16, 0.46), (-0.08, 0.24)], 0.012, 0.030, 'z')).xf(T))
    m.add('stone-petal-white', geo(join(lathe([(0, 0.44), (0.43, 0.44), (0.43, 0.49), (0.39, 0.49), (0.39, 0.54), (0.35, 0.54), (0.35, 0.59), (0, 0.59)], 36), lathe([(0, 1.24), (0.32, 1.24), (0.32, 1.28), (0.345, 1.29), (0.345, 1.33), (0.37, 1.35), (0.37, 1.38), (0, 1.38)], 36))).xf(T))
    lay(m, 'stone-petal-white', made('set-column', lambda: geo(lathe([(0, 0.0), (0.040, 0.0), (0.040, 0.02), (0.026, 0.035), (0.023, 0.58), (0.032, 0.60), (0.042, 0.63), (0.042, 0.65), (0, 0.65)], 14))), [T @ place(0, 0.59, 0, a) @ shift(0, 0, 0.285) for a in range(0, 360, 45)])
    m.add('stone-paint-red', geo(cylinder(0.17, 0.64, (0, 0.92, 0), 20)).xf(T))
    m.add('stone-paint-red', square.soft(geo(lathe([(0.35, 1.37), (0.33, 1.47), (0.25, 1.58), (0.13, 1.655), (0, 1.68)], 32))).xf(T))
    m.add('stone-gold', geo(join(lathe([(0, 1.67), (0.04, 1.67), (0.025, 1.70), (0.045, 1.74), (0.03, 1.78), (0, 1.84)], 16), lathe([(0.355, 1.365), (0.378, 1.372), (0.378, 1.388), (0.355, 1.394)], 36))).xf(T))
    lay(m, 'stone-leaf-box', cypress(), [P @ place(x, 0.36, z, 60 * k) @ size(q * 1.1, q, q * 1.1) for k, (x, z, q) in enumerate(((-0.74, 0.34, 1.16), (-0.56, 0.24, 0.92), (0.72, 0.32, 1.28), (0.53, 0.22, 0.88)))])


def garland(m, a, b, drop, seed):
    """Laurel bound on a rope from a to b, with fruit in it, a ribbon at each end."""
    r = tkit.rng(('garland', seed))
    a, b = np.array(a), np.array(b)
    at = lambda t: a + (b - a) * t - np.array([0, drop * 4 * t * (1 - t), -0.03 * math.sin(math.pi * t)])      # noqa: E731
    n = 17
    m.add('stone-leaf-box', geo(tube([tuple(at(t)) for t in np.linspace(0, 1, 13)], [0.016 + 0.030 * math.sin(math.pi * t) for t in np.linspace(0, 1, 13)], 7)))
    shoots = [[], []]
    for k in range(n):
        t = (k + 0.5) / n
        way = (at(min(1, t + 0.02)) - at(max(0, t - 0.02))) * (1 if t < 0.5 else -1)
        for q in range(3):
            c = -0.9 + 0.9 * q + 0.3 * (r.random() - 0.5)
            out = (0.0, math.sin(c), math.cos(c))
            shoots[(k + q) % 2].append(walls.facing(at(t) + 0.035 * np.array(out) * (0.6 + math.sin(math.pi * t)), way / np.linalg.norm(way) + 0.45 * np.array(out), out, 0.135 + 0.065 * math.sin(math.pi * t)))
    for k in (0, 1):
        lay(m, 'stone-leaf-box', garland_leaf(k), shoots[k])
    fruit = {}
    for k in range(9):
        t = 0.10 + 0.8 * (k + 0.5 * r.random()) / 9
        what, mat, q = (('apple', 'stone-fruit-red', 0.80), ('lemon', 'stone-petal-gold', 0.80), ('fig', 'stone-fruit-plum', 0.95), ('apple', 'stone-fruit-gold', 0.72))[k % 4]
        p = at(t) + [0, 0.02 * (r.random() - 0.7), 0.055 + 0.02 * r.random()]
        fruit.setdefault((what, mat), []).append(shift(*p) @ rot('x', 70 + 40 * r.random()) @ rot('y', 360 * r.random()) @ size(q))
    for (what, mat), Ms in fruit.items():
        lay(m, mat, market.made(what), Ms)
    for p, s in ((at(0), 1), (at(1), -1)):
        K = shift(*p)
        m.add('stone-cloth-violet', [geo(join(move(ball(0.030, (0, 0, 0), 2, (1.0, 1.1, 0.8)), 0, 0, 0.035), *[tube([(0, 0, 0.03), (d * 0.055, 0.035, 0.05), (d * 0.085, 0.0, 0.045), (d * 0.045, -0.025, 0.04), (0, 0, 0.035)], [0.012, 0.016, 0.017, 0.013, 0.010], 7) for d in (-1, 1)])).xf(K),
                                    *[g for d in (-1, 1) for g in [square.soft(yards.quads(np.array([[(d * 0.025 + 0.030 * u + 0.03 * d * v + 0.010 * math.sin(6 * v + d), -0.46 * v * (1 - 0.12 * d), 0.035 + 0.018 * math.sin(7 * v + 1.3 * u + d)) for u in (-1, -0.3, 0.3, 1)] for v in np.linspace(0, 1, 9)]), out=(0, 0, 1))).xf(K)]]])


@cache
def garland_leaf(k):
    """Three laurel leaves on a shoot, long and pointed."""
    return walls.leaves(((0.0, 0.0), (0.085, 0.24), (0.115, 0.50), (0.075, 0.78), (0.0, 1.0)), 3, 40 + k, 0.45, 0.25, under=False)


@cache
def hanging():
    """The long cloth at the wall's end: 0.84 wide, 2.42 down from its rod, box pleats that open downward. {cloth, border}"""
    rows = [[(-0.42 + 0.84 * i / 40 * (1 + 0.02 * v), -2.42 * v + 0.012 * math.sin(9 * i / 40 + 1) * v, (0.030 + 0.020 * v) * math.sin(i * TAU / 6.67 + 0.4 * math.sin(4 * v)) + 0.02 * v * v) for i in range(41)] for v in (0, 0.03, 0.12, 0.25, 0.4, 0.55, 0.70, 0.82, 0.88, 0.93, 1.0)]
    return yards.stuffs(yards.quads(np.array(rows), out=(0, 0, 1)), ['border' if j == 7 else 'cloth' for j in range(10) for _ in range(40)])


def left_on_stage(m):
    """A bronze tripod at each end of the wall; a folding stool by the player with a script, a cup and the other mask on it."""
    for k, s in enumerate((-1, 1)):
        M = place(s * 6.08, SH + 0.031, WALL + 0.52, 30 * k) @ size(0.86)
        t = square.torch(2 * k)
        for (layer, mat), geos in t.parts.items():
            for g in geos:
                if mat != 'lit-blaze':
                    m.parts.setdefault((layer, mat), []).append(g.xf(M))
        fire(m, M @ shift(0, 1.29, 0), 0.22, 0.46, ('night',), k)
        m.light((M @ np.array([0, 1.75, 0.15, 1.0]))[:3], 'lit-window', 330.0, 0.1, 'night')
    S = place(2.92, SH + 0.031, FRONT - 0.52, 24)
    leg = made('stool-leg', lambda: geo(tube([tuple(p) for p in walls.sculpt.curve([(-0.21, 0.0, 0), (-0.13, 0.13, 0), (0.0, 0.215, 0), (0.13, 0.30, 0), (0.205, 0.435, 0)], 3)], [0.017, 0.014, 0.014, 0.016, 0.017, 0.016, 0.014, 0.014, 0.014, 0.014, 0.015, 0.016, 0.017], 10)))
    lay(m, 'stone-bronze', leg, [S @ shift(0, 0, z) @ size(s, 1, 1) for z in (-0.17, 0.17) for s in (-1, 1)])
    yards.rods(m, 'stone-bronze', [((S @ np.array([x, y, -0.19, 1]))[:3], (S @ np.array([x, y, 0.19, 1]))[:3], 0.011) for x, y in ((-0.205, 0.44), (0.205, 0.44), (0, 0.215), (-0.21, 0.012), (0.21, 0.012))])
    seat = square.soft(yards.quads(np.array([[(-0.215 + 0.43 * u, 0.452 - 0.030 * math.sin(math.pi * u), -0.165 + 0.33 * v) for v in np.linspace(0, 1, 5)] for u in np.linspace(0, 1, 13)]), out=(0, 1, 0)))
    m.add('stone-leather', seat.xf(S))
    store.masks(m, [('tragic', S @ shift(0.02, 0.485, 0.03) @ rot('y', 200) @ rot('x', -68) @ size(0.92), 'stone-petal-white', 'stone-hair')])
    lay(m, 'stone-paper', market.made('scroll'), [S @ shift(-0.32, 0.028, 0.12) @ rot('y', 35), S @ shift(-0.36, 0.028, -0.02) @ rot('y', 62)])
    lay(m, 'stone-glaze-green', market.made('cup'), [S @ shift(0.34, 0.0, 0.10)])


def frons():
    """In the painted wall: a muse in each upper niche, the side doors' leaves half open, the curtain drawn back from its set, costumes in the passage."""
    from districts import east_stage
    m = tkit.Model('odeon-frons')
    m.add('stone-marble', tkit.scatter(kit.fine(east_stage.once('muse', east_stage.muse), 4.0), [place(x, E1 + 0.86, WALL - 0.24, yaw) for x, yaw in ((-4.0, 16), (0.0, -6), (4.0, -28))]))
    wood, field_, rim = leaf()
    hung = [shift(x + side * 0.75, SH + 0.03, WALL - 0.30) @ rot('y', side * (64 if side * x > 0 else 74)) @ size(-side, 1.0, 1.0) for x in (-4.0, 4.0) for side in (-1, 1)]
    lay(m, 'stone-wood-red', wood, hung)
    lay(m, 'stone-timber-dark', field_, hung)
    lay(m, 'stone-gold', rim, hung)
    boss = made('door-boss', lathe, [(0.026, -0.002), (0.024, 0.006), (0.014, 0.018), (0, 0.022)], 14)
    lay(m, 'stone-bronze', boss, [M @ shift(px, py, 0.028) @ rot('x', 90) for M in hung for px in (0.05, 0.68) for py in (0.07, 0.86, 1.66, 2.39)] + [M @ shift(px, py, -0.028) @ rot('x', -90) for M in hung for px in (0.05, 0.68) for py in (0.86, 1.66)])
    ring = made('door-ring', lambda: tkit.merge([geo(market.torus(0.052, 0.0075, 22, 8)).xf(shift(0, -0.045, 0.030) @ rot('x', 82)), geo(turn(lathe([(0, 0), (0.040, 0), (0.038, 0.008), (0.020, 0.016), (0.014, 0.034), (0, 0.040)], 20), 'x', 90))]))
    lay(m, 'stone-bronze', ring, [M @ shift(0.655, 1.26, s * 0.028) @ (np.eye(4) if s > 0 else rot('y', 180)) for M in hung for s in (1, -1)])
    halves = [shift(s * 0.99, SH + 2.64, WALL - 0.33) @ size(-s, 1, 1) for s in (-1, 1)]
    yards.set_down(m, curtain(), {'cloth': 'stone-cloth-violet', 'border': 'stone-gold'}, halves)
    m.add('stone-gold', geo(tube([(-1.02, SH + 2.685, WALL - 0.33), (1.02, SH + 2.685, WALL - 0.33)], 0.020, 12)))
    lay(m, 'stone-gold', made('rod-ring', market.torus, 0.030, 0.0055, 16, 6), [shift(s * (0.09 + 0.10 * k), SH + 2.676, WALL - 0.33) @ rot('z', 90) @ rot('x', 8 * (-1) ** k) for s in (-1, 1) for k in range(10)])
    lay(m, 'stone-gold', made('rod-end', lathe, [(0, -0.05), (0.030, -0.045), (0.040, -0.020), (0.026, 0.0), (0.040, 0.030), (0.030, 0.065), (0, 0.085)], 18), [shift(s * 1.03, SH + 2.685, WALL - 0.33) @ rot('z', -90 * s) for s in (-1, 1)])
    for M in halves:
        m.add('stone-gold', geo(tube([(-0.02, -1.33, -0.02), (0.06, -1.40, 0.085), (0.18, -1.445, 0.105), (0.30, -1.41, 0.075), (0.33, -1.36, -0.01)], 0.015, 10)).xf(M))
        lay(m, 'stone-gold', tassel(), [M @ shift(0.10 + 0.05 * k, -1.44, 0.108) @ rot('z', 6 - 10 * k) @ size(1.3 + 0.2 * k) for k in (0, 1)])
    painted_set(m)
    m.add('stone-gold', geo(join(block(-1.0, 1.0, 2.70, 2.76, -0.02, 0.05, bevel=0.01), block(-1.0, 1.0, 0.0, 0.06, -0.02, 0.05, bevel=0.01))).xf(shift(0, SH, -8.86)))
    for x in (-3.55, 0.0, 3.55):                                         # a lamp on a chain in each length of the passage
        G = shift(x, SH + 2.92, -8.36)
        kit.lantern(m, G, 0.0, 2 if x else 1, 0.0, 0.85)
        m.add('stone-bronze', geo(tube([(0, 0.0, 0), (0, 0.36, 0)], 0.006, 5)).xf(G))
        for layer in ('day', 'night'):
            m.light((x, SH + 1.95, -8.40), 'lit-window', 60.0, 0.1, layer)
    for x, cut, cloth, trim, sash in ((-4.62, 1, 'stone-cloth-ochre', 'stone-cloth-red', 'stone-cloth-red'), (-4.02, 0, 'stone-cloth-red', 'stone-gold', 'stone-cloth-cream'), (3.46, 0, 'stone-cloth-blue', 'stone-cloth-cream', 'stone-gold'), (4.50, 1, 'stone-cloth-cream', 'stone-cloth-violet', 'stone-cloth-violet')):
        store.costume(m, shift(x, SH + 1.92, -8.74), cut, cloth, trim, sash)
    store.masks(m, [(kind, shift(x, SH + 1.72, -8.88) @ size(0.86), face, hair) for x, kind, face, hair in ((-3.45, 'comic', 'stone-cheese', 'stone-paint-red'), (4.02, 'tragic', 'stone-petal-white', 'stone-hair'))])
    for k, (a, b) in enumerate(((-5.28, -2.74), (-1.16, 1.16), (2.74, 5.28))):
        p, q = (a, E1 + 0.42, WALL + 0.80), (b, E1 + 0.42, WALL + 0.80)
        garland(m, p, q, 0.50, k)
        fronts.lamp_string(m, (a, E1 + 0.34, WALL + 0.86), (b, E1 + 0.34, WALL + 0.86), 0.66, 8)
    cloths = [shift(x, 7.75 - 0.95, WALL + 0.12) for x in (-6.0, 6.0)]
    yards.set_down(m, hanging(), {'cloth': 'stone-cloth-violet', 'border': 'stone-gold'}, cloths)
    lay(m, 'stone-gold', tassel(), [M @ shift(-0.36 + 0.12 * k, -2.40, 0.03) @ size(1.0) for M in cloths for k in range(7)])
    m.add('stone-gold', [geo(tube([(-0.48, 0.022, 0), (0.48, 0.022, 0)], 0.022, 10)).xf(M) for M in cloths])
    left_on_stage(m)
    return m
