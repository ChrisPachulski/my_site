# The odeon's seats as an audience has left them: cushions, wine, nuts, a cloak; candles up the stairs and lanterns on the wall after hours; the masts with their
# bunting; the dolphins; and the two lamp posts, one with the play's bill on it. In the odeon's own frame, as odeon.py beside this has it.
import math
from functools import cache

import numpy as np

import tkit
from polish import fronts, market, square, trades
from polish.east import kit, store, yards
from polish.east.odeon import R0, RISE, TREAD
from tkit import TAU, ball, block, geo, join, lathe, place, prism, rot, shift, tube

lay, size, made = kit.lay, kit.size, kit.made
TOP, BACK = RISE * 5, R0 + TREAD * 5                                    # the last row, and the wall behind it
TAKEN = ((-65, 1), (-20, 1))                                            # where somebody sits: degrees round, and the row


@cache
def cushion(kind):
    """A cushion 0.42 across, sat in: 0 square, buttoned in its middle, 1 round with a pleated side. (cloth, cord)."""
    n = 36
    rows = []
    for t in (0.0, 0.012, 0.06, 0.16, 0.28, 0.40, 0.52, 0.64, 0.76, 0.88, 0.98):      # closed on top, under its button; open where it lies on the stone
        a = math.pi * t
        row = []
        for j in range(n):
            b = TAU * j / n
            c, s = math.cos(b), math.sin(b)
            p = 0.42 if kind == 0 else 1.0
            q = 0.205 * math.sin(a) ** 0.42
            x, z = q * math.copysign(abs(c) ** p, c), q * math.copysign(abs(s) ** p, s)
            pull = 0.62 * math.exp(-(x * x + z * z) / 0.0011) + 0.10 * math.exp(-((x + 0.05) ** 2 + z * z) / 0.012)
            corner = 0.016 * (abs(math.sin(2 * b)) ** 3) * math.sin(a) if kind == 0 else 0.004 * math.cos(12 * b) * math.sin(a)
            row.append((x * (1 + corner * 4), 0.047 + 0.047 * math.cos(a) * (1 - pull) - 0.012 * abs(math.sin(2 * b)) ** 3 * math.cos(a) * math.sin(a), z * (1 + corner * 4)))
        rows.append(row)
    cloth = square.soft(yards.quads(np.array(rows), closed=True))
    edge = [(0.2055 * math.copysign(abs(math.cos(b)) ** (0.42 if kind == 0 else 1.0), math.cos(b)) * 1.05, 0.046, 0.2055 * math.copysign(abs(math.sin(b)) ** (0.42 if kind == 0 else 1.0), math.sin(b)) * 1.05) for b in np.linspace(0, TAU, 33)]
    cord = [tube(edge, 0.0052, 5, caps=False), ball(0.011, (0, 0.046 + 0.024, 0), 1)]
    return cloth, geo(join(*cord))


@cache
def tealight():
    """A small cup of coloured glass with oil in it, on the stone: (glass, flame)."""
    return (geo(lathe([(0, 0), (0.022, 0), (0.026, 0.006), (0.034, 0.040), (0.036, 0.052), (0.029, 0.050), (0, 0.034)], 12)), geo(lathe([(0, 0.032), (0.009, 0.042), (0.010, 0.054), (0, 0.084)], 6)))


def at_row(deg, k, back=0.46, x=0.0, y=0.0):
    """A spot on row k (from 0), deg round, back from the row's edge, x to one side of it."""
    return place(0, RISE * (k + 1) + y, 0, deg) @ shift(x, 0, R0 + TREAD * k + back)


def left_behind(m):
    """What an audience leaves."""
    r = tkit.rng('audience')
    dyes = (('stone-cloth-red', 'stone-gold'), ('stone-cloth-ochre', 'stone-cloth-red'), ('stone-cloth-blue', 'stone-cloth-cream'), ('stone-cloth-violet', 'stone-gold'), ('stone-cloth-green', 'stone-cloth-ochre'), ('stone-cloth-teal', 'stone-cloth-cream'))
    spots = [(-79, 0), (-73, 0), (-34, 0), (-9, 0), (17, 0), (30, 0), (62, 0), (-80, 1), (-36, 1), (9, 1), (15, 1), (33, 1), (66, 1), (76, 1), (-60, 2), (-30, 2), (-12, 2), (24, 2), (55, 2), (72, 2), (-76, 3), (-33, 3), (11, 3), (37, 3), (68, 3), (-56, 4), (-14, 4), (31, 4), (77, 4)]
    sets = {}
    for i, (deg, k) in enumerate(spots):
        if i % 4 == 2:
            continue
        kind, (mat, edge) = i * 5 % 7 < 3, dyes[(i * 5 + k) % 6]
        M = at_row(deg + 2 * (r.random() - 0.5), k, 0.40 + 0.10 * r.random()) @ rot('y', (24 if kind else 14) * (r.random() - 0.5))
        if i % 9 == 4:                                                  # one stood against the next step
            M = at_row(deg, k, 0.80) @ rot('x', -72) @ shift(0, 0, -0.20)
        for g, stuff in zip(cushion(int(kind)), (mat, edge)):
            sets.setdefault((id(g), stuff), (g, stuff, []))[2].append(M)
        if i % 8 == 1:                                                  # and two in a pile
            sets.setdefault((id(cushion(0)[0]), 'stone-cloth-cream'), (cushion(0)[0], 'stone-cloth-cream', []))[2].append(M @ shift(0.02, 0.082, 0.01) @ rot('y', 24))
    for g, stuff, Ms in sets.values():
        lay(m, stuff, g, Ms)
    # a jug and cups, half drunk; nuts and their shells; a play on a roll; a basket that held a supper; a fan; a cloak
    P = at_row(12, 1, 0.42)
    lay(m, 'stone-glaze-red', market.made('cup'), [P @ shift(-0.20, 0, 0.12), P @ shift(-0.24, 0.036, -0.10) @ rot('z', 82), at_row(-31, 2, 0.32, 0.50), at_row(58, 1, 0.20, 0.10)])
    lay(m, 'stone-glaze-honey', market.made('bowl'), [at_row(-34, 0, 0.36, 0.42), at_row(20, 2, 0.40, 0.0)])
    nut = made('nut', lambda: geo(ball(1.0, (0, 0, 0), 1, (0.85, 1.0, 0.85))))
    for i, B in enumerate((at_row(-34, 0, 0.36, 0.42), at_row(20, 2, 0.40, 0.0))):
        lay(m, 'stone-leather', nut, [B @ shift(0.045 * math.sin(2.4 * k) * math.sqrt(k / 9), 0.045 + 0.006 * (k % 3), 0.045 * math.cos(2.4 * k) * math.sqrt(k / 9)) @ size(0.012) for k in range(6)])
        lay(m, 'stone-wood-worn', made('husk', lambda: geo(lathe([(0.8, 0.0), (1.0, 0.35), (0.7, 0.75), (0, 0.95)], 6))), [B @ shift(0.10 + 0.25 * r.random(), 0.0, -0.18 + 0.36 * r.random()) @ rot('y', 360 * r.random()) @ rot('x', 180 * int(2 * r.random())) @ size(0.011) for _ in range(6)])
    lay(m, 'stone-paper', market.made('scroll'), [at_row(28, 1, 0.52, 0.30) @ rot('y', 30), at_row(-58, 3, 0.50), at_row(70, 0, 0.30, 0.3) @ rot('y', -20)])
    square.basket(m, at_row(-37, 1, 0.50, -0.44) @ rot('y', 30), 0.17, 0.15)
    by = {}
    trades.lay(m, 'shell', by)
    trades.finished(m)
    lay(m, 'stone-fruit-red', market.made('apple'), [at_row(-37, 1, 0.50, -0.44) @ shift(-0.08, 0.13, 0.06), at_row(-33, 0, 0.62, 0.7) @ shift(0, 0.03, 0), at_row(40, 2, 0.30) @ shift(0, 0.03, 0)])
    # over the edge of its row: flat on the seat, round the nose, and down the front in folds; its folds lift off the stone (they went into it, and the stone came through)
    cloak = [(0.012, 0.47), (0.012, 0.31), (0.012, 0.15), (0.010, 0.045), (-0.018, -0.030), (-0.075, -0.056), (-0.20, -0.058), (-0.33, -0.050)]
    for deg, k, mat, seed in ((-13, 1, 'stone-cloth-red', 'left'), (35, 3, 'stone-cloth-blue', 'left2')):
        g = geo(square.drape([(y, -z) for y, z in cloak], 0.62, 3.4, 0.040, seed, 0.009, 19, lie=lambda t: 0.10 + 0.90 * max(0.0, (t - 0.42) / 0.58)))
        g.V[:, 2] += g.V[:, 0] ** 2 / (2 * (R0 + TREAD * k))              # and round with the row
        m.add(mat, g.xf(at_row(deg, k, 0.0) @ rot('y', 180)))
    F = at_row(22, 0, 0.42, -0.1) @ rot('y', 40)
    ribs = [(0.02 * math.sin(a), 0.004 + 0.003 * (i % 2), 0.02 * math.cos(a)) for i, a in enumerate(np.linspace(-1.0, 1.0, 19))]
    m.add('stone-petal-violet', square.soft(yards.quads(np.array([[(x * q, y, z * q) for x, y, z in ribs] for q in (1.0, 7.0, 13.0)]), out=(0, 1, 0))).xf(F))
    m.add('stone-gold', geo(tube([(0, 0.006, 0.04), (0, 0.006, -0.10)], 0.007, 8)).xf(F))


@cache
def bunting():
    """A cloth slung between two masts, 1 long along +x and 0.26 deep at its belly as it sags, folded lengthwise as slack cloth is. {cloth, border}"""
    rows = []
    for v in np.linspace(0, 1, 9):
        row = []
        for i in range(25):
            u = i / 24
            sag = 4 * u * (1 - u)
            gather = 0.10 + 0.90 * math.sin(math.pi * min(1, max(0, u))) ** 0.55
            y = -(0.030 + 0.085 * sag) - v * (0.030 + 0.125 * gather * (0.7 + 0.3 * sag))
            row.append((u, y, (0.020 * math.sin(9.5 * v + 2.2 * sag) + 0.012 * math.sin(17 * v + 9 * u)) * gather))
        rows.append(row)
    return yards.both_sides(np.array(rows), ['border' if j == 7 else 'cloth' for j in range(8) for _ in range(24)], 0.0012)


@cache
def pennant():
    """A swallow-tailed streamer, 1.05 from its mast along +x, a wave running down it. {cloth, border}"""
    rows = []
    for u in np.linspace(0, 1, 15):
        half = 0.26 * (1 - 0.45 * u)
        notch = 0.20 * max(0.0, (u - 0.72) / 0.28)
        rows.append([(1.05 * u - notch * (1 - abs(t)) * 1.0, half * t - 0.10 * u * u, 0.075 * u ** 0.6 * math.sin(7.0 * u + 0.5 * t)) for t in np.linspace(-1, 1, 9)])
    return yards.both_sides(np.array(rows), ['border' if j in (0, 7) else 'cloth' for _ in range(14) for j in range(8)], 0.006)


def masts(m):
    """Seven masts over the top row: bunting and streamers by day, lamps strung between them after hours."""
    rb, foot = BACK + 0.36, TOP + 1.38
    tips = []
    pole = made('mast', lambda: geo(tube([(0, -0.05, 0), (0, 0.9, 0), (0, 1.8, 0), (0, 2.56, 0)], [0.056, 0.051, 0.044, 0.036], 16)))
    trim = made('mast-trim', lambda: geo(join(lathe([(0.0, 0), (0.12, 0), (0.12, 0.03), (0.098, 0.045), (0.098, 0.10), (0.070, 0.125), (0.0, 0.125)], 22), lathe([(0.040, 2.545), (0.058, 2.555), (0.050, 2.580), (0.030, 2.590), (0.052, 2.625), (0.062, 2.665), (0.045, 2.705), (0.012, 2.74), (0, 2.80)], 18), *[lathe([(0.046, y), (0.056, y + 0.012), (0.046, y + 0.024)], 18) for y in (1.02, 2.38)])))
    spots = []
    for k in range(7):
        a = -78 + 26 * k
        spots.append(place(0, foot, 0, a) @ shift(0, 0, rb))
        tips.append((spots[-1] @ np.array([0, 2.42, 0, 1]))[:3])
    lay(m, 'stone-paint-red', pole, spots)
    lay(m, 'stone-gold', trim, spots)
    lay(m, 'stone-rope', made('mast-cleat', lambda: geo(join(*[tube([(0.055 * math.sin(TAU * j / 10), 1.18 + 0.016 * k + 0.0016 * j, 0.055 * math.cos(TAU * j / 10)) for j in range(11)], 0.008, 5, caps=False) for k in range(4)], tube([(0.05, 1.20, 0.02), (0.07, 1.02, 0.03), (0.055, 0.86, 0.03)], 0.007, 5)))), spots)
    for k, M in enumerate(spots):
        mat = ('stone-cloth-violet', 'stone-cloth-ochre', 'stone-cloth-teal')[k % 3]
        yards.set_down(m, pennant(), {'cloth': mat, 'border': 'stone-cloth-cream'}, M @ shift(0, 2.12, 0) @ rot('y', 8 * math.sin(4 * k)), 'day')
    slung = {0: [], 1: []}
    for k, (p, q) in enumerate(zip(tips, tips[1:])):
        d = q - p
        L = float(np.linalg.norm(d))
        out = np.array([d[2], 0, -d[0]]) / L
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d, (0, L * 0.72, 0), out * L, p - np.array([0, 0.26, 0])
        slung[k % 2].append(M)
        m.add('stone-rope', geo(tube([tuple(p + d * t - np.array([0, 0.26 + 0.105 * L * 4 * t * (1 - t) * 0.72, 0])) for t in np.linspace(0, 1, 13)], 0.010, 5)), 'day')
        fronts.lamp_string(m, p, q, 0.55, 9)
    for k, mats in ((0, {'cloth': 'stone-cloth-violet', 'border': 'stone-gold'}), (1, {'cloth': 'stone-cloth-cream', 'border': 'stone-cloth-red'})):
        yards.set_down(m, bunting(), mats, slung[k], 'day')


def stairs_lit(m):
    """After hours a cup of light at each end of every step; and in both registers three lanterns on the back wall, over the stairs' heads."""
    glass, flame = tealight()
    cups = {}
    for i, a in enumerate((-45, 0, 45)):
        for k in range(5):
            for s in (-1, 1):
                M = at_row(a, k, 0.10, s * 0.54)
                cups.setdefault(('lit-phial-amber', 'lit-phial-magenta', 'lit-phial-amber', 'lit-phial-cyan')[(i + k) % 4], []).append(M @ rot('y', 40 * k))
    for mat, Ms in cups.items():
        lay(m, mat, glass, Ms, 'night')
    lay(m, 'lit-ember', flame, [M for Ms in cups.values() for M in Ms], 'night')
    for a in (-45, 0, 45):
        W = place(0, 0, 0, a) @ shift(0, 0, BACK - 0.055) @ rot('y', 180)
        kit.bracket(m, W, 0.62, TOP + 1.12, 0.42, 200.0)
        m.light((W @ np.array([0.2, TOP - 0.55, 1.55, 1]))[:3], 'lit-window', 330.0, 0.1, 'night')


def marks(m):
    """Bronze studs let into each row's face at the wedges' edges: one for the first row, five for the last."""
    stud = made('row-mark', lathe, [(0.015, 0.0), (0, 0.009)], 8)
    at = []
    for k in range(5):
        for a in (-86, -52, -38, -7, 7, 38, 52, 86):
            at += [place(0, RISE * k + 0.375, 0, a) @ shift(0.05 * (j - k / 2), 0, R0 + TREAD * k - 0.026) @ rot('x', -90) for j in range(k + 1)]
    lay(m, 'stone-bronze', stud, at)


def dolphins(m):
    """A bronze dolphin at each end of the seats, leaping from a sea of carved waves."""
    from districts import east_stage
    d = kit.fine(east_stage.once('dolphin', east_stage.dolphin), 7.0)
    ends = [place(0, 0, 0, s * 91) @ shift(0, 1.00, 4.28) for s in (-1, 1)]
    lay(m, 'stone-bronze', d, [ends[0], ends[1] @ size(-1, 1.04, 0.97)])
    crest = made('wave', square.wave)
    for M in ends:
        m.add('stone-marble', geo(block(-0.30, 0.30, -0.02, 0.055, -0.52, 0.34, bevel=0.022)).xf(M))
        lay(m, 'stone-marble', crest, [M @ shift(x, 0.045, -0.42 + 0.16 * j) @ rot('y', 90 * s) @ size(1.5, 1.6 - 0.2 * (j % 2), 5.0) for j in range(5) for x, s in ((-0.215, -1), (0.215, 1))] + [M @ shift(-0.18 + 0.15 * j, 0.045, -0.50) @ rot('y', 180) @ size(1.5, 1.5, 4.0) for j in range(3)])


def lamp_post(m, s):
    """A post by the stage, 4.6 high: a moulded stone, a shaft of iron with leaves at its foot, a scrolled arm and a lantern; on the one by the way in, the play's bill."""
    M = place(s * 6.95, 0, -4.15)
    A = M @ rot('y', 0 if s > 0 else 180)
    lay(m, 'stone-travertine', made('post-stone', lambda: geo(join(block(-0.25, 0.25, -0.1, 0.10, -0.25, 0.25, bevel=0.022), lathe([(0, 0.10), (0.235, 0.10), (0.24, 0.13), (0.205, 0.16), (0.178, 0.20), (0.168, 0.42), (0.190, 0.45), (0.205, 0.48), (0.195, 0.51), (0.09, 0.53), (0, 0.53)], 24)))), [A])
    lay(m, 'stone-iron', made('post-iron', lambda s=1: geo(join(lathe([(0, 0.52), (0.085, 0.52), (0.080, 0.56), (0.055, 0.62), (0.048, 1.30), (0.062, 1.32), (0.066, 1.345), (0.050, 1.37), (0.040, 1.40), (0.036, 3.10), (0.050, 3.12), (0.050, 3.15), (0.034, 3.18), (0.030, 4.36), (0.050, 4.38), (0.056, 4.42), (0.030, 4.45), (0.028, 4.60), (0, 4.60)], 24),
                                 *[tube([(-s * x, y, 0) for x, y in pts], rad, 9) for pts, rad in (([(0.0, 4.02), (0.10, 4.10), (0.24, 4.34), (0.40, 4.52), (0.52, 4.55), (0.585, 4.50)], [0.018, 0.018, 0.017, 0.016, 0.014, 0.010]), ([(0.02, 4.50), (0.22, 4.60), (0.42, 4.58), (0.55, 4.50), (0.555, 4.44)], [0.013, 0.013, 0.012, 0.012, 0.010]))],
                                 *[tube([(-s * x, y, 0) for x, y in square.spiral(cx, cy, 0.012, q, a, t, 16)], 0.010, 7) for cx, cy, q, a, t in ((0.17, 4.44, 0.085, -1.0, 1.3), (0.33, 4.40, 0.060, 1.7, -1.2))]))), [A])
    lay(m, 'stone-gold', made('post-leaf', square.leaf_up, 0.034, 0.22, (0.052, 0.056, 0.058, 0.060, 0.070, 0.088, 0.094)), [M @ shift(0, y, 0) @ rot('y', 60 * k + a) @ size(1, q, 1) for y, a, q in ((0.54, 0, 1.2), (1.36, 30, 0.8)) for k in range(6)])
    m.add('stone-gold', geo(lathe([(0, 4.59), (0.035, 4.60), (0.050, 4.64), (0.030, 4.68), (0.034, 4.72), (0.015, 4.80), (0, 4.86)], 18)).xf(M))
    kit.lantern(m, shift(s * 6.40, 4.46, -4.15) @ size(1.25), 190.0, 1 if s > 0 else 3)
    if s < 0:                                                           # world z 20.95: where a visitor comes in
        B = M @ rot('y', 200) @ shift(0, 1.72, 0.062)
        m.add('stone-wood-red', geo(join(block(-0.235, 0.235, -0.31, 0.29, -0.016, 0.010, bevel=0.004), prism([(-0.27, 0.285), (0.27, 0.285), (0, 0.40)], -0.02, 0.030, 'z', 0.006))).xf(B))
        m.add('stone-gold', geo(square.frame(0.44, 0.57, 0.014)).xf(B @ shift(0, -0.01, 0.008)))
        store.bill(m, B @ shift(0, -0.01, 0.010) @ size(1.18, 1.18, 1), 'comic', 'stone-paint-red', 'stone-petal-white', 'stone-paint-red')
    else:
        lay(m, 'stone-cloth-violet', made('post-cord', lambda: square.soft(yards.quads(np.array([[(0.05 * math.sin(3 * v) + 0.045 * u, -0.95 * v, 0.055 + 0.02 * math.sin(6 * v + u)) for u in (-1, -0.3, 0.4, 1)] for v in np.linspace(0, 1, 12)]), out=(0, 0, 1)))), [M @ shift(0, 3.10, 0) @ rot('y', a) for a in (150, 215)])


def velvet(m):
    """A chair for whoever paid for the play, in the first row's middle: a cloth over the stone, and a wreath on it."""
    A = at_row(9, 0, 0.0, 0.16, 0.010)
    path = [(-0.20, -0.055), (-0.10, -0.050), (0.012, -0.015), (0.022, 0.12), (0.022, 0.30), (0.020, 0.44)]
    m.add('stone-cloth-violet', geo(square.drape([(y, -z) for y, z in path[::-1]], 0.58, 3.0, 0.010, 'patron', 0.010, 17, lie=lambda t: 0.1 if t < 0.6 else 0.7)).xf(A @ rot('y', 180)))
    store.laurel(m, A @ shift(0.03, 0.040, 0.26) @ rot('y', 25), 0.105)


def cavea():
    m = tkit.Model('odeon-cavea')
    dolphins(m)
    left_behind(m)
    masts(m)
    stairs_lit(m)
    marks(m)
    velvet(m)
    for s in (-1, 1):
        lamp_post(m, s)
    return m
