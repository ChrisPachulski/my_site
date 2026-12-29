# The library's porch and the shrine, on the piazza's south side: the porch's steps, the cupboard of scrolls and its lamp, the two reading
# desks; the shrine's altar and what is laid on it, its doors, and the ancestors beside it. The buildings they stand before are places.py's.
import math

import bpy  # noqa: F401
import numpy as np

import detail
import heads
import places
import props
import tkit
from polish.square import lay, made
from tkit import TAU, ball, block, box, geo, join, lathe, loft, merge, move, place, prism, scatter, shift, tube, turn

_porch, _shrine = places.schola_porch, places.shrine
FLOOR = 0.36                                                       # the porch's floor over the piazza


def take_out(m, layer, material, gone):
    """The pieces of one material that gone(lowest corner, highest corner) picks are left out of a model."""
    kept = [g for g in m.parts.get((layer, material), []) if not gone(g.V.min(axis=0), g.V.max(axis=0))]
    m.parts[(layer, material)] = kept
    if not kept:
        del m.parts[(layer, material)]


def rolls():
    """Three scrolls along z, their near end at z = 0, where the turns of the paper stand a hair in front of one another: one with a hollow heart, one on a
    turned rod, a fat one on a rod with a knob. [paper, rod or None]"""
    def roll(r, long, knob):
        heart = 0.30 * r
        rings = [(heart, 0.012), (heart + 0.0015, 0.0)] if not knob else [(knob * 0.6, 0.004)]
        rings += [(0.66 * r, 0.0025), (0.67 * r, -0.0030), (r, 0.0), (r * 0.99, -long)]
        rod = lathe([(0, 0.030), (knob, 0.022), (knob * 0.8, 0.010), (knob * 0.55, -0.01)], 6) if knob else None
        return turn(lathe(rings, 12), 'x', 90), rod and turn(rod, 'x', 90)
    return [[p and geo(p) for p in roll(*size)] for size in ((0.0430, 0.27, 0), (0.0450, 0.29, 0.011), (0.0465, 0.28, 0.014))]


def packed(corners, floor, gap=0.0940, off=0.049):
    """Where scrolls lie in a three-cornered hole, end by end like cells in a comb: rows along its side number floor, each row in the hollows of the one under it."""
    P = [np.array(c, dtype=float) for c in corners]
    a, b, c = P[floor], P[(floor + 1) % 3], P[(floor + 2) % 3]
    along = (b - a) / np.linalg.norm(b - a)
    up = np.array([-along[1], along[0]])
    up = up if np.dot(c - a, up) > 0 else -up
    inside = lambda p: all(abs(np.cross(q - p_, p - p_)) / np.linalg.norm(q - p_) > off - 0.0015 and np.sign(np.cross(q - p_, p - p_)) == np.sign(np.cross(q - p_, s - p_)) for p_, q, s in ((P[0], P[1], P[2]), (P[1], P[2], P[0]), (P[2], P[0], P[1])))
    best = []
    for start in np.linspace(0, gap, 9)[:-1]:                          # shoved along until most go in
        at = [a + along * (start + gap * (i + 0.5 * (row % 2))) + up * (off + 0.866 * gap * row) for row in range(5) for i in range(-2, 11)]
        at = [p for p in at if inside(p)]
        best = at if len(at) > len(best) else best
    return best


def cupboard(m, x, z):
    """An armarium: a moulded case, its shelves crossed into pigeonholes, scrolls with tags at their ends, a shelf of bound books behind a
    brass rail, two drawers, and on top a tub of scrolls somebody means to put back."""
    G = place(x, FLOOR, z)
    W, D, H = 1.62, 0.42, 1.98
    red, dark, brass = 'stone-wood-red', 'stone-timber-dark', 'stone-bronze'
    r = tkit.rng('armarium')
    case = [block(s * W / 2 - 0.035, s * W / 2 + 0.035, 0.08, H, -D / 2, D / 2, bevel=0.006) for s in (-1, 1)]
    case += [block(-0.02, 0.02, 0.42, 1.50, -D / 2, D / 2 - 0.02, bevel=0.004)]
    case += [block(-W / 2, W / 2, y - 0.016, y + 0.016, -D / 2, D / 2 - 0.01, bevel=0.005) for y in (0.42, 1.50, 1.94)]
    m.add(red, geo(join(*case)).xf(G))
    m.add(dark, geo(block(-W / 2, W / 2, 0.1, H - 0.02, -D / 2, -D / 2 + 0.02, bevel=0)).xf(G))
    foot = [(0, 0), (0.05, 0), (0.05, 0.07), (0.035, 0.09), (0.02, 0.12), (0, 0.13)]
    head = [(0, H - 0.03), (0.025, H - 0.03), (0.03, H + 0.01), (0.06, H + 0.035), (0.075, H + 0.06), (0.085, H + 0.06), (0.085, H + 0.085), (0, H + 0.085)]
    for prof in (foot, head):
        m.add(red, geo(tkit.ring_moulding(prof, -W / 2 - 0.035, W / 2 + 0.035, -D / 2, D / 2)).xf(G))
    m.add(red, geo(block(-W / 2 - 0.08, W / 2 + 0.08, H + 0.06, H + 0.085, -D / 2, D / 2 + 0.08, bevel=0.004)).xf(G))
    for s in (-1, 1):                                               # the drawers, one not quite shut
        out = 0.05 if s > 0 else 0.0
        a, b = (0.03, W / 2 - 0.045) if s > 0 else (-W / 2 + 0.045, -0.03)
        m.add(red, geo(join(block(a, b, 0.14, 0.40, 0.0 + out, D / 2 + out, bevel=0.006), block(a + 0.05, b - 0.05, 0.19, 0.35, D / 2 + out - 0.002, D / 2 + out + 0.010, bevel=0.008))).xf(G))
        pull = [ball(0.016, ((a + b) / 2 + d, 0.285, D / 2 + out + 0.016), 1) for d in (-0.05, 0.05)] + [tube([((a + b) / 2 + 0.05 * math.cos(t), 0.285 - 0.035 * math.sin(t), D / 2 + out + 0.024) for t in [math.pi * k / 8 for k in range(9)]], 0.005, 6)]
        m.add(brass, geo(join(*pull)).xf(G))
    cross = geo(block(-0.5, 0.5, -0.008, 0.008, -D / 2 + 0.03, D / 2 - 0.03, bevel=0.003))
    half, up = W / 2 - 0.06, 1.05                                   # pigeonholes: each half of the case crossed twice
    lay = []
    for s in (-1, 1):
        for y0 in (0.44, 0.965):
            for d in (-1, 1):
                w, h = half, up / 2 - 0.01
                lay.append(G @ place(s * (half / 2 + 0.03), y0 + h / 2, 0) @ tkit.rot('z', d * math.degrees(math.atan2(h, w))) @ np.diag([math.hypot(w, h), 1.0, 1.0, 1.0]))
    m.add(red, scatter(cross, lay))
    kinds, at, tags = rolls(), {}, []
    for s in (-1, 1):
        for y0 in (0.44, 0.965):
            cx, cy, w, h = s * (half / 2 + 0.03), y0 + up / 4, half, up / 2 - 0.01
            A, B, C, E, O = (-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (0, 0)
            for hole, floor in (((A, B, O), 0), ((A, O, E), 0), ((B, C, O), 2), ((O, C, E), 2 if s > 0 else 0)):      # the four holes round a crossing, each piled on the board that bears it
                spots = packed(hole, floor)
                for px, py in spots:
                    if r.random() < 0.09 and py > np.mean([q for _, q in spots]):      # one that is out on loan
                        continue
                    n = 0 if r.random() < 0.5 else 1 + int(r.random() * 2)
                    front = D / 2 - 0.036 - 0.012 * r.random() - (0.05 if r.random() < 0.07 else 0.0)
                    M = G @ place(cx + px, cy + py, front) @ tkit.rot('z', 360 * r.random())
                    at.setdefault(n, []).append(M)
                    if r.random() < 0.30:
                        tags.append(G @ place(cx + px, cy + py - 0.004, front + (0.006 if n == 0 else 0.026), 12 * (r.random() - 0.5)) @ tkit.rot('z', 24 * (r.random() - 0.5)))
    for n, Ms in at.items():
        for j, paper in enumerate(('stone-paper', 'stone-paper-old')):       # handled, and brown with age
            some = [M for i, M in enumerate(Ms) if (0, 1, 0, 1, 0)[(i * 7 + n) % 5] == j]
            if some:
                m.add(paper, scatter(kinds[n][0], some))
        if n:
            m.add((None, dark, 'stone-wood-worn')[n], scatter(kinds[n][1], Ms))
    m.add('stone-petal-red', scatter(geo(block(-0.009, 0.009, -0.052, 0.0, 0.0, 0.002, bevel=0)), tags))
    # bound books on the top shelf, some leaning, one lying down, a rail before them
    x_ = -W / 2 + 0.07
    book, pages = geo(join(block(-0.5, -0.38, 0, 1, -0.5, 0.5, bevel=0), block(0.38, 0.5, 0, 1, -0.5, 0.5, bevel=0), block(-0.5, 0.5, 0, 1, 0.36, 0.5, bevel=0.06))), geo(block(-0.4, 0.4, 0.03, 0.97, -0.46, 0.4, bevel=0))
    bands = geo(join(*[block(-0.53, 0.53, y, y + 0.03, 0.44, 0.54, bevel=0) for y in (0.18, 0.42, 0.66, 0.86)], block(-0.32, 0.32, 0.50, 0.61, 0.49, 0.525, bevel=0)))
    covers, leaves, ribs = {}, [], []
    while x_ < W / 2 - 0.10:
        t, h, d = 0.026 + 0.034 * r.random(), 0.27 + 0.11 * r.random(), 0.19 + 0.06 * r.random()
        lean = 0 if r.random() < 0.8 else 9
        M = G @ place(x_ + t / 2, 1.517, D / 2 - 0.07 - d / 2) @ tkit.rot('z', lean) @ np.diag([t, h, d, 1.0])
        covers.setdefault(r.choice(('stone-leather', 'stone-cloth-red', 'stone-cloth-green', 'stone-cloth-blue', 'stone-leather', 'stone-cloth-brown', 'stone-cloth-ochre')), []).append(M)
        leaves.append(M)
        if r.random() < 0.6:
            ribs.append(M)
        x_ += t + 0.003 + (0.05 if lean else 0) + (0.09 if r.random() < 0.08 else 0)
    for mat, Ms in covers.items():
        m.add(mat, scatter(book, Ms))
    m.add('stone-paper', scatter(pages, leaves))
    m.add('stone-gold', scatter(bands, ribs))
    rail = [tube([(-W / 2 + 0.03, 1.60, D / 2 - 0.02), (W / 2 - 0.03, 1.60, D / 2 - 0.02)], 0.005, 6)] + [tube([(q, 1.515, D / 2 - 0.02), (q, 1.60, D / 2 - 0.02)], 0.004, 6) for q in np.linspace(-W / 2 + 0.05, W / 2 - 0.05, 6)]
    m.add(brass, geo(join(*rail)).xf(G))
    # on top
    T = G @ shift(-0.42, H + 0.085, 0)
    m.add('stone-leather', geo(lathe([(0.115, 0), (0.12, 0.01), (0.12, 0.22), (0.126, 0.235), (0.112, 0.235), (0.108, 0.05), (0, 0.05)], 24)).xf(T))
    m.add(brass, geo(join(*[lathe([(0.119, y), (0.124, y), (0.124, y + 0.014), (0.119, y + 0.014)], 24) for y in (0.03, 0.18)])).xf(T))
    up_ = [T @ place(0.055 * math.sin(2.4 * k) * (k > 0), 0.30 + 0.05 * r.random(), 0.055 * math.cos(2.4 * k) * (k > 0)) @ tkit.rot('z', 8 * (r.random() - 0.5)) @ tkit.rot('x', -90) for k in range(6)]
    m.add('stone-paper', scatter(kinds[1][0], up_))
    m.add(dark, scatter(kinds[1][1], up_))
    m.add('stone-marble', geo(join(lathe([(0, 0), (0.07, 0), (0.07, 0.03), (0.04, 0.05), (0.035, 0.09), (0, 0.09)], 20), ball(0.062, (0, 0.21, 0), 2, (0.88, 1.15, 1.0)), lathe([(0.036, 0.08), (0.032, 0.15), (0, 0.16)], 14), ball(0.066, (0, 0.235, -0.012), 2, (0.92, 0.92, 0.98)), prism([(-0.010, 0), (0.010, 0), (0, 0.03)], 0.055, 0.074, 'z'))).xf(G @ place(0.46, H + 0.085, 0, 14)))


def desk(m, x, z, scroll):
    """A reading desk: a turned stem on three paws, a sloped board with a lip, a book lying open on it or a scroll half read, and a candle on
    an arm."""
    G = place(x, FLOOR, z, 6 if scroll else -5)
    wood = 'stone-wood-red' if scroll else 'stone-timber-dark'
    stem = lathe([(0, 0.13), (0.060, 0.13), (0.066, 0.16), (0.040, 0.19), (0.036, 0.25), (0.058, 0.36), (0.062, 0.44), (0.040, 0.56), (0.030, 0.72), (0.034, 0.84), (0.050, 0.88), (0.050, 0.91), (0.034, 0.94), (0.034, 1.00), (0, 1.00)], 24)
    legs = []
    for k in range(3):
        leg = tube([(0, 0.17, 0.03), (0, 0.15, 0.10), (0, 0.09, 0.17), (0, 0.035, 0.225), (0, 0.022, 0.27)], [0.030, 0.027, 0.022, 0.021, 0.027], 8)
        legs.append(turn(join(leg, *[ball(0.012, (0.013 * j, 0.014, 0.292), 1) for j in (-1, 0, 1)]), 'y', 120 * k + 60))
    m.add(wood, geo(join(stem, *legs)).xf(G))
    S = G @ shift(0, 1.06, 0.0) @ tkit.rot('x', 27)
    m.add(wood, geo(join(block(-0.33, 0.33, -0.012, 0.014, -0.235, 0.235, bevel=0.005), block(-0.33, 0.33, 0.010, 0.040, 0.215, 0.237, bevel=0.005), block(-0.05, 0.05, -0.09, -0.01, -0.10, 0.10, bevel=0.01))).xf(S))
    if scroll:
        line = [(0.205 * t, 0.016 + 0.006 * math.sin(3.1 * t * t + 0.4), 0) for t in np.linspace(-1, 1, 13)]
        sheet = loft([[(px, py, -0.135), (px, py + 0.003, -0.135), (px, py + 0.003, 0.135), (px, py, 0.135)] for px, py, _ in line])
        m.add('stone-paper', geo(sheet).xf(S))
        m.add('stone-paper', geo(join(*[move(turn(lathe([(0.012, -0.135), (0.026, -0.135), (0.026, 0.135), (0.012, 0.135)], 16), 'x', 90), s * 0.215, 0.042, 0) for s in (-1, 1)])).xf(S))
        m.add('stone-timber', geo(join(*[move(turn(lathe([(0, -0.18), (0.013, -0.176), (0.013, -0.160), (0.008, -0.150), (0.008, 0.150), (0.013, 0.160), (0.013, 0.176), (0, 0.18)], 10), 'x', 90), s * 0.215, 0.042, 0) for s in (-1, 1)])).xf(S))
        lines = [S @ place(px, 0.0235, -0.105 + 0.0125 * k) @ np.diag([0.085 - 0.03 * ((3 * k + j) % 4 == 0), 1.0, 1.0, 1.0]) for j, px in enumerate((-0.105, 0.0, 0.105)) for k in range(18)]
    else:
        for s in (-1, 1):                                             # two leaves of pages, falling from the spine to the edge
            prof = [(0.0, 0.016), (0.0, 0.044), (0.035, 0.060), (0.085, 0.062), (0.140, 0.052), (0.182, 0.036), (0.186, 0.016)]
            m.add('stone-paper', geo(prism([(s * a, b) for a, b in prof], -0.130, 0.130, 'z', 0.002)).xf(S))
        m.add('stone-leather', geo(block(-0.200, 0.200, 0.012, 0.018, -0.142, 0.142, bevel=0.002)).xf(S))
        m.add('stone-petal-red', geo(tube([(0.004, 0.050, -0.13), (0.006, 0.066, 0.0), (0.004, 0.056, 0.132), (0.010, 0.030, 0.215), (0.012, 0.024, 0.250), (0.014, -0.05, 0.256)], 0.005, 4)).xf(S))
        lines = [S @ place(s * 0.088, 0.0635, -0.100 + 0.0125 * k) @ np.diag([0.105 - 0.04 * ((k + s) % 5 == 0), 1.0, 1.0, 1.0]) for s in (-1, 1) for k in range(17)]
    m.add('stone-soot', scatter(geo(block(-0.5, 0.5, 0, 0.0012, -0.0015, 0.0015, bevel=0)), lines))
    arm = tube([(0.32, 1.02, -0.02), (0.38, 1.00, -0.02), (0.405, 1.05, -0.02), (0.405, 1.13, -0.02)], 0.009, 8)
    pan = lathe([(0, 1.13), (0.035, 1.13), (0.052, 1.145), (0.055, 1.152), (0.046, 1.150), (0.030, 1.140), (0.016, 1.140), (0.016, 1.165), (0, 1.165)], 20)
    C = G @ shift(0.405, 0, -0.02)
    m.add('stone-bronze', geo(arm).xf(G))
    m.add('stone-bronze', geo(pan).xf(C))
    tall = 0.13 if scroll else 0.08
    wax = [lathe([(0, 1.15), (0.0135, 1.15), (0.0135, 1.15 + tall - 0.008), (0.010, 1.15 + tall), (0.004, 1.147 + tall), (0, 1.147 + tall)], 12)]
    wax += [tube([(0.0135 * math.sin(a), 1.15 + tall - 0.006, 0.0135 * math.cos(a)), (0.0155 * math.sin(a), 1.15 + tall - long, 0.0155 * math.cos(a))], [0.002, 0.0038], 5) for a, long in ((0.4, 0.05), (2.2, 0.03), (4.0, 0.065))]
    m.add('stone-wax', geo(join(*wax)).xf(C))
    m.add('stone-soot', geo(tube([(0, 1.147 + tall, 0), (0.002, 1.158 + tall, 0)], 0.0012, 4)).xf(C))
    m.add('lit-lamp', geo(lathe([(0, 1.152 + tall), (0.0065, 1.160 + tall), (0.0075, 1.168 + tall), (0.004, 1.182 + tall), (0, 1.196 + tall)], 10)).xf(C), 'night')


def tread(m, hx, edge):
    """The porch's two steps and its floor's edge, in stones of their own length, no two quite level, where each was one sawn bar."""
    r = tkit.rng('porch-steps')
    for mat, z0, z1, y0, top in (('stone-marble', edge + 0.32, edge + 0.68, -0.12, 0.12), ('stone-marble', edge - 0.02, edge + 0.34, -0.12, 0.24), ('stone-travertine', edge - 0.46, edge + 0.02, 0.10, 0.366)):
        x, stones = -hx, []
        while x < hx - 0.05:
            long = min(1.0 + 1.1 * r.random(), hx - x)
            long = hx - x if hx - x - long < 0.7 else long
            lift, out = 0.006 * (r.random() - 0.7), 0.012 * (r.random() - 0.5)
            cut = [x + 0.003, x + long * 0.33, x + long * 0.67, x + long - 0.003]
            worn = 0.007 * r.random()                                    # feet have dished it
            nose = [(z0, y0), (z1 + out, y0), (z1 + out, top - 0.105), (z1 + out, top - 0.06), (z1 + out, top + lift - 0.022), (z1 + out - 0.007, top + lift - 0.006), (z1 + out - 0.024, top + lift), (z0, top + lift)]
            stones.append(loft([[(q, y - (worn if 0 < i < 3 and y > top - 0.03 else 0), z) for z, y in nose] for i, q in enumerate(cut)]))
            x += long
        m.add(mat, stones)


def lamp(m, x, z):
    """An oil lamp on a bracket over the cupboard, burning at any hour: the porch is deep, and what the cupboard holds is there to be read."""
    G = place(x, FLOOR + 2.62, z)
    m.add('stone-bronze', geo(join(tube([(0, 0.16, -0.30), (0, 0.20, -0.12), (0, 0.12, 0.04), (0, 0.03, 0.10)], 0.012, 7), move(turn(lathe([(0, 0), (0.05, 0), (0.05, 0.014), (0, 0.02)], 14), 'x', 90), 0, 0.16, -0.31),
                                   move(lathe([(0, -0.075), (0.03, -0.07), (0.075, -0.035), (0.082, 0.0), (0.06, 0.022), (0.02, 0.03), (0.012, 0.05), (0, 0.05)], 20), 0, 0, 0.10), move(turn(lathe([(0.022, 0), (0.026, 0.07), (0.020, 0.074), (0.012, 0.06)], 10), 'x', 62), 0, -0.02, 0.155))).xf(G))
    m.add('lit-lamp', geo(move(lathe([(0, 0), (0.012, 0.014), (0.013, 0.028), (0.006, 0.052), (0, 0.074)], 9), 0, 0.012, 0.218)).xf(G))
    for key, hours in (('lit-window', 'day'), ('lit-lamp', 'night')):                 # by day the site lights only what is lit like a shop's inside
        m.light((G @ np.array([0, 0.0, 0.42, 1.0]))[:3], key, 110.0, 0.08, hours)


def schola_porch(w, d, ground):
    """places.schola_porch() with its steps, rack and desks made again, and a lamp by the books."""
    m = _porch(w, d, ground)
    hx, zf = w / 2, d / 2
    take_out(m, 'shell', 'stone-marble', lambda lo, hi: hi[1] < 0.3 and hi[0] - lo[0] > 8)
    tread(m, hx, zf + 3.7)
    lamp(m, hx - 4.2, zf + 0.33)
    take_out(m, 'shell', 'stone-timber', lambda lo, hi: lo[1] < 0.5)
    take_out(m, 'shell', 'stone-timber-dark', lambda lo, hi: True)
    take_out(m, 'shell', 'stone-cloth-cream', lambda lo, hi: True)
    cupboard(m, hx - 4.2, zf + 0.24)
    desk(m, -hx + 2.2, zf + 1.05, False)
    desk(m, hx - 2.2, zf + 1.05, True)
    return m


def rosette():
    """The flower cut in the end of an altar's roll: eight petals round a boss, facing +z."""
    out = [lathe([(0.022, 0.0), (0.018, 0.016), (0, 0.022)], 8)]
    turn(out[0], 'x', 90)
    for k in range(8):
        a = TAU * k / 8
        at = lambda q, b, z: (q * math.sin(a + b), q * math.cos(a + b), z)
        out.append(tkit.Geo(np.array([at(0.020, 0, 0.004), at(0.062, -0.30, 0.010), at(0.090, 0, 0.004), at(0.062, 0.30, 0.010), at(0.058, 0, 0.018)]), np.array([0, 4, 1, 1, 4, 2, 2, 4, 3, 3, 4, 0]), np.full(4, 3)))
    return merge([geo(out[0]), *out[1:]])


def garland(m, faces):
    """What is carved on an altar's long sides, whose planes are z = 0 in the frames faces: a swag of laurel as thick as an arm, its leaves lying over one another
    both ways from the middle with fruit among them, bunches of grapes under it, hung by ribbons from two rams' heads. All in pieces laid by matrix."""
    where = lambda t: np.array([0.47 * t, 0.49 + 0.27 * t * t, 0.010])
    thick = lambda t: 0.030 + 0.046 * max(0.0, 1 - t * t) ** 0.8
    marble = lambda g, mats: m.add('stone-marble', scatter(geo(g), [F @ M for F in faces for M in mats]))
    ts = np.linspace(-1, 1, 15)
    marble(tube([tuple(where(t)) for t in ts], [0.86 * thick(t) for t in ts], 6), [np.eye(4)])

    V, F_ = [], []
    for a in (math.radians(b) for b in (-72, -36, 0, 36, 72)):        # a ring of leaves about x, on a stem 1 thick, pointing along it: each folded on its rib, so that the light breaks there
        up, side = np.array([0.0, math.sin(a), math.cos(a)]), np.array([0.0, math.cos(a), -math.sin(a)])
        root, tip = 0.82 * up, np.array([1.22, 0, 0]) + 1.10 * up + 0.26 * math.sin(a) * side
        half = root + 0.48 * (tip - root)
        n = len(V)
        V.extend([root, half + 0.36 * side, tip, half - 0.36 * side, half + 0.26 * up])
        F_.extend([(n, n + 4, n + 1), (n + 1, n + 4, n + 2), (n + 2, n + 4, n + 3), (n + 3, n + 4, n)])
    ring = tkit.Geo(np.array(V), np.array(F_).ravel(), np.full(len(F_), 3))
    rows = []
    for s in (-1, 1):
        for row in reversed(range(12)):                               # each row lies over the roots of the next one out
            t = s * (0.03 + 0.080 * row)
            d = where(t + 0.01 * s) - where(t)
            d /= np.linalg.norm(d)
            M = np.eye(4)
            M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d, (-d[1], d[0], 0.0), (0, 0, 1), where(t)
            rows.append(M @ tkit.rot('x', 9 if row % 2 else -9) @ np.diag([0.064, thick(t), thick(t), 1.0]))
    marble(ring, rows)
    berry = lathe([(0, -1.0), (0.80, -0.55), (1.0, 0.10), (0.62, 0.78), (0, 1.0)], 7)
    fruit = []
    for k in range(11):                                               # figs, apples, a poppy head, half sunk among the leaves
        t, a = -0.80 + 0.16 * k, math.radians((38, -30, 8, 46, -12)[k % 5])
        fruit.append(shift(*(where(t) + (thick(t) + 0.004) * np.array([0, math.sin(a), math.cos(a)]))) @ np.diag([0.021, 0.021, 0.021, 1.0]))
    marble(berry, fruit)
    grapes = []
    for k in range(11):
        q = 0.030 * (1 - k / 11) + 0.004
        grapes.append(move(lathe([(0, -0.0135), (0.0115, -0.006), (0.0125, 0.004), (0, 0.0135)], 6), q * math.sin(2.4 * k), -0.0105 * k, 0.020 + 0.5 * q * (1 + math.cos(2.4 * k))))
    marble(join(*grapes), [shift(0, 0.412, 0), *[shift(s * 0.525, 0.660, 0) @ np.diag([0.86, 0.86, 0.86, 1.0]) for s in (-1, 1)]])
    path = [(0.045 * (v + 0.22 * math.sin(6.5 * v)), -0.27 * v, 0.012 + 0.010 * math.sin(7 * v + 4)) for v in np.linspace(0, 1, 7)]
    ribbon = loft([[(x - w, y, 0.0), (x - w, y, z + 0.004), (x, y, z + 0.010), (x + w, y, z + 0.004), (x + w, y, 0.0)] for (x, y, z), w in zip(path, (0.007, 0.011, 0.014, 0.016, 0.018, 0.020, 0.021))])
    marble(ribbon, [shift(x, 0.78, 0) @ tkit.rot('z', lean) @ np.diag([1, long, 1, 1.0]) for x, lean, long in ((0.605, 0, 1.05), (0.440, -14, 0.92), (-0.615, -10, 1.05), (-0.455, 5, 0.92))])      # its ends, blown out below the horns

    skull = [(0.072, 0.026, 0.024), (0.062, 0.046, 0.056), (0.030, 0.053, 0.078), (-0.005, 0.049, 0.086), (-0.050, 0.036, 0.086), (-0.095, 0.029, 0.082), (-0.125, 0.033, 0.074), (-0.146, 0.026, 0.055), (-0.154, 0.012, 0.030)]      # brow, eyes, the long bent nose, the muzzle
    head = [loft([[(w * math.sin(a), y, max(0.0, d * (0.35 + 0.65 * math.cos(a)))) for a in np.linspace(-1.9, 1.9, 9)] for y, w, d in skull])]
    for q in (-1, 1):
        curl = []
        for v in np.linspace(0, 1, 13):                               # a ram's horn: out from the brow, back and down, and forward under the ear
            a, reach = math.radians(75 - 370 * v), 0.052 * (1 - 0.62 * v)
            curl.append((q * (0.080 - 0.010 * v - reach * math.cos(a) * 0.95), 0.016 + reach * math.sin(a), 0.026 + 0.046 * v))
        head += [tube(curl, [0.026 * (1 - 0.80 * v) * (1.0 if j % 2 else 0.86) for j, v in enumerate(np.linspace(0, 1, 13))], 6), move(lathe([(0, -0.012), (0.012, -0.004), (0.010, 0.006), (0, 0.010)], 6), q * 0.038, 0.022, 0.062)]      # and the eye under it
    marble(join(*head), [shift(s * 0.52, 0.84, 0) @ np.diag([1.08, 1.08, 1.0, 1.0]) for s in (-1, 1)])


def altar(m, z):
    """The shrine's altar: a moulded block with a garland carved between two rams' heads, rolled ends, a fire in its bronze pan, and what has been
    brought today."""
    G = shift(0, 0, z)
    base = [(0, 0), (0.16, 0), (0.16, 0.10), (0.14, 0.13), (0.09, 0.15), (0.075, 0.19), (0.03, 0.22), (0, 0.23)]
    cap = [(0, 0.98), (0.02, 0.98), (0.035, 1.02), (0.09, 1.05), (0.10, 1.08), (0.13, 1.09), (0.13, 1.17), (0.11, 1.19), (0, 1.19)]
    side = [(-0.70 + 0.10 * k, 0.42) for k in range(14)] + [(0.70, 0.42 - 0.21 * k) for k in range(4)]        # rows enough that the shade of its mouldings stays by them
    round_ = side + [(-x, -z) for x, z in side]
    m.add('stone-marble', geo(loft([[(x, y, z) for x, z in round_] for y in (0.10, 0.24, 0.29, 0.36, 0.44, 0.52, 0.60, 0.68, 0.76, 0.84, 0.92, 0.97, 1.10)])).xf(G))
    m.add('stone-marble', geo(block(-0.70, 0.70, 1.10, 1.19, -0.42, 0.42, bevel=0.01)).xf(G))
    for prof in (base, cap):
        m.add('stone-marble', geo(tkit.ring_moulding(prof, -0.70, 0.70, -0.42, 0.42)).xf(G))
    for s in (-1, 1):
        roll = lathe([(0, -0.50), (0.05, -0.50), (0.06, -0.485), (0.10, -0.485), (0.115, -0.47), (0.115, -0.30), (0.095, -0.24), (0.095, -0.06), (0.110, -0.03), (0.110, 0.03), (0.095, 0.06), (0.095, 0.24), (0.115, 0.30), (0.115, 0.47), (0.10, 0.485), (0.06, 0.485), (0.05, 0.50), (0, 0.50)], 28)
        m.add('stone-marble', geo(move(turn(roll, 'x', 90), s * 0.70, 1.28, 0)).xf(G))
    garland(m, [G @ tkit.rot('y', face) @ shift(0, 0, 0.42) for face in (0, 180)])
    m.add('stone-marble', scatter(geo(rosette()), [G @ tkit.rot('y', face) @ shift(s * 0.70, 1.28, 0.485) for face in (0, 180) for s in (-1, 1)]))
    m.add('stone-bronze', geo(lathe([(0, 1.20), (0.12, 1.20), (0.14, 1.215), (0.24, 1.275), (0.27, 1.325), (0.285, 1.33), (0.283, 1.345), (0.262, 1.342), (0.22, 1.285), (0, 1.27)], 32)).xf(G))
    m.add('stone-soot', geo(lathe([(0, 1.300), (0.10, 1.305), (0.235, 1.300), (0, 1.26)], 20)).xf(G))
    r = tkit.rng('altar')
    lump = geo(ball(0.030, (0, 0, 0), 1, (1.2, 0.8, 1.0)))
    coals = [G @ place(0.19 * math.sqrt(r.random()) * math.sin(a), 1.312, 0.19 * math.sqrt(r.random()) * math.cos(a), 360 * r.random(), 0.8 + 0.6 * r.random()) for a in [r.random() * TAU for _ in range(26)]]
    m.add('lit-ember', scatter(lump, coals[:16]))
    m.add('stone-soot', scatter(lump, coals[16:]))
    m.add('stone-wood-worn', scatter(geo(tube([(0, 0, -0.5), (0.02, 0.03, 0), (0, 0, 0.5)], [0.07, 0.08, 0.06], 7)), [G @ place(0.02 * k, 1.345 + 0.02 * k, 0, 40 + 66 * k, 0.30) for k in range(3)]))
    fig, pear = geo(lathe([(0, 0), (0.024, 0.004), (0.033, 0.022), (0.026, 0.042), (0.009, 0.058), (0.005, 0.068), (0, 0.068)], 14)), geo(ball(0.034, (0, 0.033, 0), 2, (1, 0.95, 1)))
    for x, zz, one_, mat, n in ((-0.44, 0.24, fig, 'stone-fruit-plum', 5), (0.46, 0.22, pear, 'stone-fruit-rose', 4)):
        m.add(mat, scatter(one_, [G @ place(x + 0.05 * math.sin(2.4 * k) * (k > 0) * 1.1, 1.19 + 0.045 * (k == n - 1), zz + 0.05 * math.cos(2.4 * k) * (k > 0) * 1.1, 80 * k) @ tkit.rot('z', 8 * (k - 2)) for k in range(n)]))
    m.add('stone-glaze-green', geo(lathe([(0.032, 0), (0.036, 0.006), (0.058, 0.05), (0.062, 0.085), (0.045, 0.125), (0.020, 0.150), (0.018, 0.180), (0.030, 0.196), (0.026, 0.197), (0.012, 0.176), (0, 0.170)], 24)).xf(G @ shift(0.40, 1.19, -0.24)))
    m.add('stone-petal-red', scatter(geo(ball(0.016, (0, 0.003, 0), 1, (1.0, 0.25, 0.7))), [G @ place(0.62 * (r.random() - 0.5) * 1.6, 1.192, 0.30 + 0.14 * r.random() * (1 if k % 2 else -4.4), 360 * r.random()) for k in range(22)]))


FACES = (dict(hair='grey', cut='fringe', beard='full', years=70, nose=1.15), dict(hair='black', cut='curls', years=34, jaw=1.1), dict(hair='black', cut='crop', beard='short', years=48, wide=1.05))


def ancestor(seed=0):
    """One of the row by the shrine: a portrait in marble, cut from the same heads the townspeople have, on a chest in folds and a herm with
    a panel, a wreath hung on one of them."""
    m = tkit.Model('bust-%s' % (seed,))
    m.add('stone-travertine', geo(join(block(-0.24, 0.24, 0, 0.09, -0.2, 0.2, bevel=0.012), block(-0.20, 0.20, 0.09, 0.14, -0.165, 0.165, bevel=0.012),
                                       prism([(-0.165, 0.14), (0.165, 0.14), (0.205, 1.18), (-0.205, 1.18)], -0.14, 0.14, 'z', 0.008),
                                       prism([(-0.115, 0.28), (0.115, 0.28), (0.140, 0.86), (-0.140, 0.86)], 0.135, 0.150, 'z', 0.005),
                                       block(-0.235, 0.235, 1.18, 1.215, -0.175, 0.175, bevel=0.01), block(-0.255, 0.255, 1.215, 1.265, -0.195, 0.195, bevel=0.01))))
    look = FACES[seed % 3]
    parts_ = [g if isinstance(g, tkit.Geo) else geo(g) for _, g in heads.human(skin='a', **look)]
    V = np.concatenate([g.V for g in parts_])
    T, base = [], 0
    for g in parts_:
        at = 0
        for c in g.C:
            face = g.L[at:at + c] + base
            T += [(face[0], face[k], face[k + 1]) for k in range(1, c - 1)]
            at += c
        base += len(g.V)
    P, first = np.unique(np.round(V, 4), axis=0, return_inverse=True)
    Q = first.ravel()[np.array(T)]
    Q = Q[(Q[:, 0] != Q[:, 1]) & (Q[:, 1] != Q[:, 2]) & (Q[:, 0] != Q[:, 2])]
    mesh = bpy.data.meshes.new('ancestor')
    mesh.from_pydata(P.tolist(), [], Q.tolist())
    o = bpy.data.objects.new('ancestor', mesh)
    bpy.context.scene.collection.objects.link(o)
    thin = o.modifiers.new('thin', 'DECIMATE')
    thin.ratio = min(1.0, 1500 / len(Q))
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    V = np.array([v.co for v in done.vertices])
    F = [list(p.vertices) for p in done.polygons]
    bpy.data.objects.remove(o)
    head = tkit.Geo(V, np.array([i for f in F for i in f], dtype=np.int64), np.array([len(f) for f in F], dtype=np.int64))
    m.add('stone-marble', head.xf(shift(0, 1.60, 0.02) @ tkit.rot('y', (8, -10, 4, -6, 12, -3)[seed % 6]) @ np.diag([1.28, 1.28, 1.28, 1.0])))
    chest = lathe([(0, 1.265), (0.115, 1.265), (0.125, 1.285), (0.075, 1.31), (0.080, 1.33), (0.225, 1.40), (0.262, 1.46), (0.235, 1.52), (0.135, 1.565), (0.082, 1.59), (0.070, 1.66), (0, 1.66)], 28)
    folds = [tube([(-0.235 * math.cos(a) * k, 1.47 - 0.034 * j - 0.10 * math.sin(a), 0.150 * math.sin(a) * k + 0.012) for a in [math.pi * i / 12 for i in range(13)] for k in (1.0 - 0.10 * j,)], [0.016 + 0.004 * math.sin(3 * i + j) for i in range(13)], 6) for j in range(4)]
    m.add('stone-marble', geo(tkit.join(chest)).xf(np.diag([1.0, 1.0, 0.66, 1.0])))
    m.add('stone-marble', geo(join(*folds)))
    if seed == 3:
        r = tkit.rng('hung-wreath')
        one = geo(prism([(0, 0), (0.016, 0.035), (0, 0.085), (-0.016, 0.035)], -0.002, 0.002, 'z'))
        m.add('stone-leaf-box', scatter(one, [shift(0.13 * math.sin(a), 1.02 + 0.13 * math.cos(a), 0.175) @ tkit.rot('z', -math.degrees(a) - 70 + 50 * r.random()) @ tkit.rot('x', 30 * r.random() - 8) for a in [TAU * k / 34 for k in range(34)]]))
    return m


def leaves(m):
    """The shrine's two bronze doors: cast leaves in frames of moulding, bosses where they cross, a ring in a boss at the hand; shut, for nobody goes in."""
    W, H, y0, z0 = 1.06, 3.62, 1.72, -0.12
    boss = geo(lathe([(0.040, 0), (0.040, 0.008), (0.024, 0.014), (0.022, 0.026), (0.010, 0.036), (0, 0.038)], 12))
    for s in (-1, 1):
        L = shift(s * 1.08, y0, z0) @ np.diag([-s, 1.0, 1.0, 1.0])     # the leaf's own frame: hung at x = 0, its free edge toward +x
        solid = [block(0, W, 0, H, -0.045, 0.02, bevel=0.006)]
        rails = [0.0, 0.62, 1.42, 2.42, H - 0.16]
        for y in rails:
            solid.append(block(0.0, W, y, y + 0.16, 0.0, 0.052, bevel=0.012))
        for x in (0.0, W - 0.14):
            solid.append(block(x, x + 0.14, 0, H, 0.0, 0.050, bevel=0.012))
        for a, b in zip(rails, rails[1:]):                              # a raised field in each panel, stepped
            solid += [block(0.19, W - 0.19, a + 0.21, b - 0.05, 0.0, 0.034, bevel=0.012), block(0.25, W - 0.25, a + 0.27, b - 0.11, 0.02, 0.050, bevel=0.014)]
        g = geo(join(*solid))
        m.add('stone-bronze', g.xf(L))
        at = [L @ place(x, y + 0.08, 0.050) @ tkit.rot('x', 90) for y in rails for x in (0.07, W / 2, W - 0.07)]
        m.add('stone-gold', scatter(boss, at))
        ring = [tube([(0.085 * math.sin(a), -0.085 + 0.085 * math.cos(a), 0.018 * (1 - math.cos(a)) / 2) for a in [TAU * k / 20 for k in range(21)]], 0.011, 7), ball(0.036, (0, 0, 0.004), 2, (1, 1, 0.8))]
        m.add('stone-gold', geo(join(*ring)).xf(L @ shift(W - 0.30, 1.24, 0.075)))


class Outer(tkit.Geo):
    """A shape that stands before the walls. interiors/hollow.py takes one of a type of its own whole or not at all: from the columns it took what looks toward
    the room, though it is out of doors, and each was then a shape of its own to fetch."""
    __slots__ = ()


def turned(profile, half, n, flute=None):
    """The part of a turned piece within half degrees either side of +z, n strips of it: profile is (radius, y) from the foot up. flute: the share of its radius by strip."""
    V, L = [], []
    for k, (q, y) in enumerate(profile):
        for j in range(n + 1):
            a, f = math.radians(half) * (2 * j / n - 1), flute[j % len(flute)] if flute and 0 < k < len(profile) - 1 else 1.0
            V.append((q * f * math.sin(a), y, q * f * math.cos(a)))
    for k in range(len(profile) - 1):
        for j in range(n):
            a, b = k * (n + 1) + j, (k + 1) * (n + 1) + j
            L += [a, a + 1, b + 1, b]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64))


def frond(w, high, out):
    """A leaf of the shrine's outer capitals: tkit.acanthus() in fewer folds, one side of it."""
    V, L = [], []
    for y, z, k in ((0.0, 0.10, 0.84), (0.30, 0.14, 1.02), (0.62, 0.27, 1.08), (0.90, 0.64, 0.86), (0.99, 0.96, 0.42)):
        V += [(w * k * x, high * y, out * z + 0.36 * f) for x, f in ((-1.0, 0.0), (0.0, 0.085), (1.0, 0.0))]
    for k in range(4):
        for j in (0, 1):
            L += [3 * k + j, 3 * k + j + 1, 3 * k + j + 4, 3 * k + j + 3]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64))


def engaged():
    """A column of the porch's order that stands in a wall, or at the corner of two: three quarters of it, the quarter it lacks behind it to the left, so the one
    shape serves for both. Its foot at y = 0, 5.4 m high; made looking out from a corner, its square lies at half a right angle."""
    r, high, flutes = 0.36, 5.4, 16
    half = 9.0 * flutes
    top, neck = high - 2.3 * r, r * 0.86
    out = [turned([(r, 0.9 * r), (r, 0.9 * r + 0.05), (neck, top - 0.05), (neck, top)], half, 3 * flutes, (1.0, 0.934, 0.934)),
           turned([(r * 0.93, 0.9 * r), (neck * 0.93, top)], half, 12),                                         # and a plain core: from far off some of the narrow strips of its flutes are not drawn
           turned([(r * q, r * y) for q, y in ((1.34, 0.30), (1.42, 0.40), (1.34, 0.52), (1.14, 0.60), (1.25, 0.74), (1.18, 0.88), (1.0, 0.92))], half, 14),
           turned([(neck * q, top + r * y) for q, y in ((1.0, -0.02), (1.12, 0.06), (1.0, 0.14), (0.98, 0.5), (1.08, 1.3), (1.42, 1.95))], half, 12),
           geo(block(-1.45 * r, 1.45 * r, 0, 0.30 * r, -1.45 * r, 1.45 * r, bevel=0)).xf(tkit.rot('y', 45))]
    out += [frond(r * 0.33, r * 0.86, r * 0.32).xf(tkit.rot('y', a) @ shift(0, top + r * 0.12, neck)) for a in (-135, -90, -45, 0, 45, 90, 135)]
    out += [frond(r * 0.33, r * 1.40, r * 0.46).xf(tkit.rot('y', a) @ shift(0, top + r * 0.12, neck * 1.08)) for a in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5)]
    out += [geo(prism([(0.30 * r * math.cos(TAU * k / 7), 0.30 * r * math.sin(TAU * k / 7)) for k in range(7)], -0.10 * r, 0.10 * r, 'z')).xf(tkit.rot('y', a) @ shift(0, top + 1.66 * r, 1.74 * neck) @ tkit.rot('y', 90)) for a in (-90, 0, 90)]
    ab, poly = r * 1.62, []
    for k in range(4):
        a, b = TAU * k / 4, TAU * (k + 0.5) / 4
        poly += [(ab * 1.24 * math.sin(a) + s * 0.13 * r * math.cos(a), ab * 1.24 * math.cos(a) - s * 0.13 * r * math.sin(a)) for s in (-1, 1)] + [(ab * 0.82 * math.sin(b), ab * 0.82 * math.cos(b))]
    g = tkit.merge([*out, geo(prism(poly, top + 1.95 * r, high, 'y'))])
    return Outer(g.V, g.L, g.C)


def ashlar(wide, high):
    """The face of one squared stone, its arrises taken off: what shows of it in a wall. Its middle at the origin."""
    a, b, c = wide / 2 - 0.002, high / 2 - 0.002, 0.009
    V = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (c - a, c - b, 0.016), (a - c, c - b, 0.016), (a - c, b - c, 0.016), (c - a, b - c, 0.016)]
    F = (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)
    return Outer(np.array(V, dtype=np.float64), np.array(F, dtype=np.int64).ravel(), np.full(5, 4, dtype=np.int64))


def coursed(face, long, rows, wide, seed):
    """Stones in courses over a face long metres wide, a frame each: rows is ((y0, y1), ...). None quite level with the next, and no two courses' joints in one line."""
    r, out = tkit.rng(('shrine', seed)), []
    for k, (y0, y1) in enumerate(rows):
        n = max(1, round(long / wide))
        cuts = [0.0] + [round(long * (i + (0.5 if k % 2 else 0.0) + 0.16 * (r.random() - 0.5)) / n / 0.05) * 0.05 for i in range(0 if k % 2 else 1, n)] + [long]
        for a, b in zip(cuts, cuts[1:]):
            out.append(face @ place((a + b) / 2, (y0 + y1) / 2, 0.004 * int(3 * r.random()) - 0.004) @ np.diag([(b - a) / 1.2, (y1 - y0) / 0.5, 1.0, 1.0]))
    return out


def dressed(m):
    """What the temple wears behind its porch: half columns of the porch's own order down its sides and across its back, a wall of squared stones between
    them, and the podium's great blocks. In the shrine's frame: the walls' faces lie 3.90 either side and 5.72 behind, the columns' middles where the porch's are,
    so the beam lies on them as it does there (places.shrine())."""
    foot = 1.7
    sides = [(place(3.90, foot, -0.10, 90), 5.62), (place(-3.90, foot, -5.72, 270), 5.62), (place(3.90, foot, -5.72, 180), 7.80)]
    rows = [(0.0, 0.92)] + [(0.92 + 0.498 * k, 0.92 + 0.498 * (k + 1)) for k in range(9)]                    # tall stones on edge at the foot, nine courses over them
    stones = [T for k, (face, long) in enumerate(sides) for T in coursed(face, long, rows, 1.2, k)]
    pod = [(place(4.7, 0, 3.9, 90), 10.4), (place(-4.7, 0, -6.5, 270), 10.4), (place(4.7, 0, -6.5, 180), 9.4)]
    stones += [T for k, (face, long) in enumerate(pod) for T in coursed(face, long, ((0.42, 0.91), (0.91, 1.38)), 1.74, 10 + k)]
    cheek = [(place(4.7, 0, 6.5, 90), 2.6), (place(-4.7, 0, 3.9, 270), 2.6), (place(3.5, 0, 6.5, 0), 1.2), (place(-4.7, 0, 6.5, 0), 1.2)]
    stones += [T for k, (face, long) in enumerate(cheek) for T in coursed(face, long, ((-0.08, 0.42), (0.42, 0.91), (0.91, 1.69)), 1.3, 20 + k)]
    lay(m, 'stone-marble', made('shrine-ashlar', ashlar, 1.2, 0.5), stones)
    at = [(s * 3.95, z, 90 * s) for s in (-1, 1) for z in (-0.62, -2.34, -4.06)] + [(s * 1.32, -5.78, 180) for s in (-1, 1)]
    lay(m, 'stone-marble', made('shrine-engaged', engaged), [place(x, foot, z, yaw + 45) for x, z, yaw in at] + [place(s * 3.95, foot, -5.78, 180 - 45 * s) for s in (-1, 1)])


def shrine():
    """places.shrine() with its altar, its doors and its ancestors made again; the fire and its light are the old one's."""
    plain, props.bust = props.bust, ancestor
    m = _shrine()
    props.bust = plain
    z = 6.5 + 3.4
    take_out(m, 'shell', 'stone-marble', lambda lo, hi: lo[2] > 9.0)
    take_out(m, 'shell', 'stone-bronze', lambda lo, hi: lo[2] > 9.0)
    altar(m, z)
    take_out(m, 'shell', 'stone-bronze', lambda lo, hi: hi[2] < 3.0 and lo[1] < 5.0)
    leaves(m)
    dressed(m)
    return m


def install():
    places.schola_porch, places.shrine = schola_porch, shrine
    # The lobby that fronts.py's shops made behind this porch is the room itself now (interiors/library.py).
    shops = detail.shops
    detail.shops = lambda m, name: None if name == 'schola' else shops(m, name)
