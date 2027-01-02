# The field along the wall: the hay barn, the vines and their dry stone wall, the olives coming in, the kitchen beds. Each function gives a tkit.Model in its
# own frame, front toward +z, or (where it says so) in the town's; what they are made with is in backs_kit.py.
import math

import numpy as np

import sculpt
import tkit
from polish import fronts, market, square, walls
from polish.west import backs_kit as kit
from polish.west.kit import whole
from polish.west.backs_kit import DARK, GREY, IRON, ROPE, WORN, bar, curve, lay, near, once, poles, size
from tkit import TAU, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

BARK, SOIL, HAY = 'stone-bark', 'stone-soil', 'stone-hay'


# -- the hay barn

def fork(m, M):
    """A hay fork split from one ash pole: 1.75 m from its three tines' points at the origin, up y."""
    for s in (-1, 0, 1):
        kit.rope(m, kit.through(M, [(s * 0.115, 0.0, 0.055), (s * 0.118, 0.18, 0.004), (s * 0.010, 0.44, 0.0)]), 0.010, 'shell', WORN)
    poles(m, WORN, [kit.through(M, [(0, 0.42, 0), (0.004, 1.75, 0)])], 0.0175)


def rake(m, b, M):
    """A wooden hay rake standing on its head at the origin: nine teeth, a brace either side, a pole 1.8 m long."""
    b.build(GREY, [bar((-0.36, 0.016, 0), (0.36, 0.016, 0), 0.034, 0.040)], 'shell', M)
    poles(m, GREY, [kit.through(M, q) for q in ([(0, 0.01, 0), (0, 1.82, 0)], [(-0.20, 0.03, 0), (0, 0.27, 0)], [(0.20, 0.03, 0), (0, 0.27, 0)], *[[(x, 0.016, 0.0), (x, 0.010, 0.085)] for x in np.linspace(-0.32, 0.32, 9)])], [0.0155, 0.008, 0.008] + [0.009] * 9)


def hay_barn(bays=4, bay=1.75, d=2.4):
    """An open barn in bays, thatched, each day's hay to a bay of its own and today's still lying before it; the tools hung where they are used."""
    m = tkit.Model('hay-barn')
    b = kit.Lay(m, 'hay-barn')
    r = b.r
    W = bays * bay
    for k in range(bays + 1):
        x = -W / 2 + bay * k
        for z in (-d / 2, d / 2):
            b.build((WORN, GREY, WORN, WORN, GREY)[k], [bar((x, -0.1, z), (x + 0.02 * (-1) ** k, 2.34, z), 0.15, 0.15)])
            lay(m, 'stone-tufa', once('field-stone-0', kit.field_stone, 0), place(x, 0.0, z, 50 * k, (0.40, 0.14, 0.38)))
            for s in (-1, 1):
                if abs(x + s * 0.4) < W / 2:
                    b.build(WORN, [bar((x + s * 0.05, 1.86, z), (x + s * 0.46, 2.30, z), 0.055, 0.075)])
        b.build(WORN, [bar((x, 2.31, -d / 2 - 0.42), (x, 2.31, d / 2 + 0.42), 0.085, 0.10), bar((x, 2.34, 0), (x, 3.94, 0), 0.08, 0.08)] + [bar((x, 2.36, s * (d / 2 + 0.44)), (x, 3.93, 0), 0.075, 0.075) for s in (-1, 1)])
        for j in range(4):                                             # the sides of the bays: rough boards, one gone or slipped here and there
            if (k, j) in ((2, 3), (3, 2)):
                continue
            tip = 0.10 if (k, j) == (1, 3) else 0.02 * (r.random() - 0.5)
            b.build((GREY, WORN)[(j + k) % 2], [bar((x + 0.082, 0.20 + 0.285 * j - tip, -d / 2 - 0.02), (x + 0.082, 0.20 + 0.285 * j + tip, d / 2 + 0.05), 0.022, near(r, 0.17, 0.215), about=(0, 1, 0))])
    b.build(WORN, [bar((-W / 2 - 0.34, 2.40, z), (W / 2 + 0.34, 2.40, z), 0.11, 0.11) for z in (-d / 2, d / 2)] + [bar((-W / 2 - 0.36, 3.20, s * 0.86), (W / 2 + 0.36, 3.20, s * 0.86), 0.07, 0.07) for s in (-1, 1)])
    run, high = d / 2 + 0.55, 1.62
    pitch, slope = math.degrees(math.atan2(high, run)), math.hypot(high, run)
    for a in (0, 180):
        R = shift(0, 4.03, 0) @ rot('y', a) @ rot('x', pitch)
        kit.thatched(m, R, -W / 2 - 0.44, W / 2 + 0.44, slope, 5, ('barn', a), thick=1.15, eave=0.04)
        m.add(DARK, geo(block(-W / 2 - 0.40, W / 2 + 0.40, -0.03, 0.0, 0.0, slope - 0.06, bevel=0)).xf(R))
        kit.lots(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), [R @ shift(near(r, -3.6, 3.6), 0.10, near(r, 1.0, 2.2)) @ rot('y', 360 * r.random()) @ size(near(r, 0.10, 0.22), 0.10, near(r, 0.07, 0.13)) for _ in range(5)])
    for s in (-1, 1):                                                   # its two gables, boarded upright
        for k in range(15):
            z = -1.40 + 0.20 * k
            top = 2.40 + 1.52 * (1 - abs(z) / 1.62)
            if top > 2.5:
                b.build((GREY, WORN)[int(r.random() * 2)], [bar((s * (W / 2 + 0.10 + 0.008 * (k % 2)), 2.40 - 0.05 * r.random(), z), (s * (W / 2 + 0.10 + 0.008 * (k % 2)), top - 0.08, z), 0.022, 0.190, about=(0, 0, 1))])
    ridge(m, W / 2 + 0.46, 4.10, 0.125, 11)
    bale, cords = once('hay-bale', kit.hay_bale), once('hay-cords', kit.bale_cords)
    at = [place(-W / 2 + bay * (k + 0.5) + 0.05 * (j % 2) + 0.03 * (r.random() - 0.5), 0.44 * (j // 2) - 0.025, -0.60 + 0.64 * (j % 2) + 0.05 * (r.random() - 0.5), 180 * (j % 2) + near(r, -2.5, 2.5), (1.34 * near(r, 0.96, 1.02), 1, 1.02)) for k, n in enumerate((8, 7, 6, 2)) for j in range(n) if j % 2 or j >= n - 2]
    at += [place(1.0, 0, 2.3, 24, (1.2, 1, 1)), place(2.4, 0, 2.7, -38, (1.2, 1, 1))]      # today's: left where it fell
    lay(m, HAY, bale, at)
    lay(m, ROPE, cords, at)
    # the last bay is still being filled, loose
    heap = square.whirl([(0, -0.05), (0.80, -0.05), (0.78, 0.12), (0.62, 0.38), (0, 0.70)], 13, lambda k, a, q, y: (q * (1 + 0.10 * math.sin(3 * a) + 0.07 * math.sin(8 * a + 4 * y)), y * (1 + 0.10 * math.sin(4 * a + 1))))
    m.add(HAY, heap.xf(shift(2.66, 0.0, 0.42) @ size(1.0, 1.0, 0.92)))
    loose = []
    for _ in range(9):
        a, t = TAU * r.random(), r.random()
        loose.append((2.66 + 0.72 * math.sin(a) * t, 0.64 * (1 - t * t) + 0.02, 0.42 + 0.66 * math.cos(a) * t, near(r, 1.0, 1.7)))
    for k in (4, 8, 12, -1, -2):
        p = at[k] @ np.array([near(r, -0.3, 0.3), 0.44, near(r, -0.15, 0.2), 1])
        loose.append((*p[:3], near(r, 0.9, 1.3)))
    loose += [(near(r, -3.4, 3.4), 0.0, near(r, 1.0, 2.6), near(r, 1.1, 1.9)) for _ in range(9)]
    kit.strewn(m, loose)
    m.light((0.0, 1.2, 2.4), 'lit-lamp', 60.0, 0.1, 'day')             # what the ground outside throws back in
    # each bay's own mark, one notch more than the last, on a slice of a bough hung from the beam
    slice_ = once('barn-tag', lambda: lathe([(0.120, 0.0), (0.120, 0.024), (0, 0.024)], 12))
    for k in range(bays):
        x = -W / 2 + bay * (k + 0.5)
        G = shift(x, 2.10, d / 2 + 0.06) @ rot('z', 3 * (-1) ** k)
        lay(m, WORN, slice_, [G @ rot('x', 90)])
        kit.rope(m, kit.through(G, [(-0.05, 0.10, 0.012), (0, 0.24, -0.02), (0.05, 0.10, 0.012)]), 0.006)
        b.build('stone-soot', [bar((-0.021 * k + 0.042 * j, -0.056, 0.025), (-0.021 * k + 0.042 * j + 0.003, 0.058, 0.025), 0.015, 0.005) for j in range(k + 1)], 'shell', G)
    # what the work is done with
    fork(m, shift(0.22, 0.0, 2.02) @ rot('x', -26) @ rot('y', 8))
    rake(m, b, shift(W / 2 - 0.42, 0.0, d / 2 + 0.38) @ rot('x', -9.5) @ rot('z', -4))
    A, tip = np.array([-0.95, 0.0, 1.16]), np.array([-0.88, 2.35, 0.18])      # a ladder up the second bay's stack
    b.build(WORN, [bar(tuple(A + [s * 0.20, 0, 0]), tuple(tip + [s * 0.17, 0, 0]), 0.040, 0.055, about=(0, 0, 1)) for s in (-1, 1)])
    poles(m, GREY, [(tuple(A + (tip - A) * t + [-0.22, 0, 0]), tuple(A + (tip - A) * t + [0.22, 0.005, 0])) for t in np.linspace(0.10, 0.93, 8)], 0.0135)
    H = shift(-W / 2 + bay, 1.72, d / 2 + 0.085)                      # a flail on the second post, a coil of rope on the fourth
    poles(m, WORN, [kit.through(H, [(0.0, 0.05, 0.03), (0.02, -1.10, 0.03)])], 0.0155)
    poles(m, DARK, [kit.through(H, [(-0.05, -0.08, 0.035), (-0.055, -0.62, 0.035)])], 0.022)
    kit.rope(m, kit.through(H, [(0.0, 0.02, 0.03), (-0.025, 0.050, 0.047), (-0.05, -0.09, 0.035)]))
    K = shift(W / 2 - bay, 1.62, d / 2 + 0.085)
    lay(m, ROPE, once('w-coil', lambda: turn(market.torus(0.122, 0.0170, 12, 3), 'z', 86)), [K @ shift(0.01 * k, -0.12 - 0.012 * k, 0.012 + 0.020 * k) @ rot('y', 90 + 4 * k) for k in range(3)])
    b.build(IRON, [bar((q, y, 0.02), (q, y, 0.075), 0.012, 0.012) for q, y in ((-W / 2 + bay, 1.745), (W / 2 - bay, 1.625))])
    fronts.lantern(m, place(-bay, 2.23, d / 2 + 0.62, 25), 'night', 143.0, size=0.95, kind=1)
    b.build(WORN, [bar((-bay, 2.31, d / 2 - 0.1), (-bay, 2.31, d / 2 + 0.70), 0.05, 0.06)])
    kit.rope(m, [(-bay, 2.29, d / 2 + 0.62), (-bay, 2.225, d / 2 + 0.62)], 0.006, 'night', IRON)
    b.done()
    return m


def ridge(m, half, y, r0, count):
    """What closes the barn's ridge: a roll of straw bound down under hazel spars that cross over it."""
    n = 11
    m.add(HAY, loft([[(x, y + 0.03 * math.sin(1.4 * x) + r0 * (1.0 if math.sin(a) > 0 else 0.6) * math.sin(a) * (1 + 0.08 * (-1) ** (i + k)), 1.6 * r0 * math.cos(a)) for k, a in enumerate([TAU * j / 8 for j in range(8)])] for i, x in enumerate(np.linspace(-half, half, n))]))
    spar = []
    for k in range(count):
        x = -half + 0.25 + (2 * half - 0.5) * k / (count - 1)
        for s in (-1, 1):
            spar += [((x - 0.13 * s, y + r0 + 0.02, 0), (x + 0.16 * s, y - 0.18, e * 2.3 * r0)) for e in (-1, 1)]
    poles(m, BARK, spar, 0.012)


# -- the vines

def vine_bole(k):
    """An old vine: a twisted trunk with a knuckle where it was cut, an arm let out along the wire each way, this year's canes up from them."""
    r = tkit.rng(('vine-bole', k))
    rings = []
    for y, x, z, q in ((-0.08, 0, 0, 0.085), (0.18, 0.055, 0.03, 0.058), (0.42, -0.045, -0.035, 0.054), (0.66, 0.035, 0.02, 0.046), (0.83, 0.0, 0.0, 0.066), (0.90, -0.01, 0.0, 0.040)):
        rings.append([(x + q * (1 + 0.24 * math.cos(3 * a)) * math.cos(a + 4 * y), y, z + q * (1 + 0.24 * math.cos(3 * a)) * math.sin(a + 4 * y)) for a in [TAU * j / 5 for j in range(5)]])
    out = [loft(rings)]
    for e in (-1, 1):
        out.append(tube([(0, 0.83, 0.02 * e), (0.03, 0.90, 0.30 * e), (-0.02, 0.86, 0.75 * e), (0, 0.89, 1.24 * e)], [0.034, 0.026, 0.020, 0.010], 4, caps=False))
        for z in (0.35, 0.85):
            x = near(r, -0.05, 0.05)
            out.append(tube([(0, 0.88, z * e), (x * 2.0, 1.44, (z + near(r, -0.10, 0.10)) * e)], [0.0090, 0.0040], 3, caps=False))
    return square.creased(geo(join(*out)), 70)


def bunch_of_grapes():
    """A bunch hanging from the origin, 0.22 m long: forty berries run together, broad at its shoulders, drawn in to a tail."""
    berry = tkit.Geo(*kit.ico())
    out = []
    for i in range(40):
        t = i / 39
        q = 0.050 * (1 - 0.80 * t) * (0.55 + 0.45 * min(1.0, 5 * t))
        out.append(square.soft(berry.xf(shift(q * math.sin(2.4 * i), -0.012 - 0.19 * t, q * math.cos(2.4 * i)) @ rot('y', 50 * i) @ size(0.0165 - 0.003 * t))))
    return square.skins(out)


def vine_shoot():
    """Five leaves on a metre of shoot, small ones, each side of it by turns and none of them lying as the next does."""
    r, face, out = tkit.rng('vine-shoot'), walls.leaves(kit.VINE, 1, 11, 0.40, 0.55, 1.0, under=False), []
    one = tkit.merge([face, tkit.Geo(face.V, face.L.reshape(-1, 3)[:, ::-1].ravel(), face.C)])      # seen from below as often as from above
    for k in range(5):
        out.append(one.xf(shift(0.10 * (-1) ** k, 0.16 * k - 0.08, 0.10 * math.sin(2.1 * k)) @ rot('z', -(-1) ** k * near(r, 45, 80)) @ rot('y', near(r, -45, 45)) @ rot('x', near(r, -30, 25)) @ size(0.52 + 0.10 * r.random())))
    return whole(tkit.merge(out))


def vineyard(rows, long, gap, seed='vines'):
    """rows of vines along z about the origin, each trained on two cords between stakes. Grapes by Office hours; after them lamps among the leaves."""
    m = tkit.Model('vineyard')
    b = kit.Lay(m, seed)
    r = tkit.rng(seed)
    xs = [gap * (k - (rows - 1) / 2) for k in range(rows)]
    n = int(long / 2.6)
    zs = [-long / 2 + long * k / n for k in range(n + 1)]
    stakes = {}
    for x in xs:
        for k, z in enumerate(zs):
            stakes.setdefault((WORN, GREY, GREY)[int(3 * r.random())], []).append(((x + near(r, -0.02, 0.02), -0.15, z), (x + near(r, -0.06, 0.06), near(r, 1.66, 1.86), z + near(r, -0.04, 0.04))))
        for e in (-1, 1):                                               # the end stakes are stayed
            stakes.setdefault(GREY, []).append(((x, -0.1, e * (long / 2 - 0.62)), (x, 1.30, e * (long / 2 - 0.03))))
    for mat, pairs in stakes.items():
        poles(m, mat, pairs, 0.036)
    cord = once('vine-cord', lambda: tube([(0, -0.035 * 4 * t * (1 - t), t) for t in (0, 0.5, 1.0)], 0.0060, 3, caps=False))
    lay(m, ROPE, cord, [place(x, y, a, 0, (1, 1, c - a)) for x in xs for y in (0.90, 1.38) for a, c in zip(zs, zs[1:])])
    vines = [(place(x + 0.05 * (r.random() - 0.5), 0, z + 1.3 + 0.12 * (r.random() - 0.5), 180 * int(2 * r.random()), (1, near(r, 0.97, 1.05), 1)), int(2 * r.random())) for x in xs for z in zs[:-1]]
    kit.lots(m, BARK, once('vine-bole', vine_bole, 1), [V for V, _ in vines])
    shoots, fruit = [], []
    for i, (V, _) in enumerate(vines):
        x, z = V[0, 3], V[2, 3]
        for k in range(9):
            y = 0.80 + 0.74 * r.random() ** 0.8
            s = 1 if r.random() < 0.5 else -1
            p = (x + s * near(r, 0.02, 0.13), y, z - 1.25 + 2.5 * (k + r.random()) / 9)
            shoots.append(walls.facing(p, (0.55 * s + r.gauss(0, 0.35), near(r, -0.75, 0.25), r.gauss(0, 0.6)), (s * 0.8, 0.75 + r.gauss(0, 0.3), r.gauss(0, 0.4)), 0.215 * near(r, 0.7, 1.35)))
        for k in range(1 if i % 3 else 0):
            side = 1 if (i + k) % 2 else -1
            fruit.append(place(x + 0.055 * side, near(r, 0.76, 0.83), z + (-0.62, 0.55)[k] + near(r, -0.25, 0.25), 360 * r.random(), near(r, 0.92, 1.2)))
    kit.lots(m, 'stone-leaf-box', once('vine-shoot', vine_shoot), shoots, 'shell', 16, 64)
    g = once('grapes', bunch_of_grapes)
    kit.lots(m, 'stone-fruit-plum', g, fruit)
    lay(m, 'lit-magenta', g, [F @ shift(0.10 * (-1) ** j, 0.02, 0.16) for j, F in enumerate(fruit) if j % 4 == 1], 'night')      # some that were not there by day
    lamps = [(xs[j % rows] + 0.02, zs[int(near(r, 0.1, n - 0.1))] + near(r, 0.4, 2.0)) for j in range(13)] + [(xs[2], zs[1] + 0.9), (xs[3], zs[1] + 1.7)]
    for x, z in lamps:
        s, y = near(r, 0.62, 0.85), 1.35
        kit.rope(m, [(x, y, z), (x, y - 0.06, z)], 0.004, 'night')
        b.put('globelet', x, y - 0.06 - 0.225 * s, z, None, s, None, 'night')
        b.put('cagelet', x, y - 0.06 - 0.225 * s, z, None, s, None, 'night')
    m.light((xs[2], 1.22, zs[1] + 0.9), 'lit-lamp', 110.0, 0.2, 'night')
    m.light((xs[1], 1.2, zs[-3]), 'lit-magenta', 110.0, 0.4, 'night')
    T = place(xs[3] + 0.42, 0, -long / 2 + 0.55, 25)                  # the picker's basket and hooked knife, where the row begins
    kit.basket(m, T, 0.23, 0.25)
    lay(m, 'stone-fruit-plum', g, [T @ shift(0.10 * math.sin(1.05 * j), 0.21 + 0.03 * (j % 2), 0.10 * math.cos(1.05 * j)) @ rot('y', 70 * j) @ rot('x', 78) @ size(1.1) for j in range(6)])
    b.done()
    return m


# -- the wall of field stones

def field_wall(runs, seed='field'):
    """A wall of field stones laid dry, knee high, in the town's frame: runs of (x, z) to (x, z). Three courses, the biggest lowest, a cope of flat stones on edge that
    lean on each other; moss on the shaded side, and here and there one that has come down."""
    m = tkit.Model('field-wall')
    r = tkit.rng(seed)
    protos = [once('field-stone-%d' % k, kit.field_stone, k) for k in range(2)]
    laid, moss, core = {}, [], []
    kind = lambda: ('stone-tufa', 'stone-tufa', 'stone-earth')[int(3 * r.random())]
    for (ax, az), (bx, bz) in runs:
        L = math.hypot(bx - ax, bz - az)
        yaw = math.degrees(math.atan2(bx - ax, bz - az)) - 90
        F = place(ax, 0, az, yaw)                                       # x along the run, z across it
        core.append(geo(block(0.12, L - 0.12, -0.05, 0.52, -0.16, 0.16, bevel=0)).xf(F))
        y = -0.05
        for j, (high, wide) in enumerate(((0.345, 0.56), (0.280, 0.48))):
            u = 0.0
            while u < L - 0.05:
                w = min((0.40, 0.50, 0.60, 0.72)[int(4 * r.random())], L - u)
                w = L - u if L - u - w < 0.14 else w
                h = high * (0.96, 1.10)[int(2 * r.random())]
                M = F @ shift(u + w / 2, y + h / 2, near(r, -0.03, 0.03)) @ rot('y', (-6, 5, 176, 184)[int(4 * r.random())]) @ size(w * 1.20, h * 1.24, wide * 1.04)
                laid.setdefault((kind(), int(2 * r.random())), []).append(M)
                if r.random() < 0.09:
                    s = 1 if r.random() < 0.6 else -1
                    moss.append(F @ shift(u + w * r.random(), y + h * near(r, 0.6, 1.0), s * wide * 0.47) @ rot('x', 62 * s) @ size(near(r, 0.07, 0.15), 0.06, near(r, 0.05, 0.09)))
                u += w
            y += high * 0.965
        u = 0.03
        while u < L - 0.05:                                             # the cope
            t = near(r, 0.21, 0.36)
            if r.random() > 0.03:
                laid.setdefault((kind(), int(2 * r.random())), []).append(F @ shift(u + t / 2, y + 0.075, near(r, -0.025, 0.025)) @ rot('z', near(r, -20, -8)) @ rot('y', near(r, -5, 5)) @ size(t * 1.16, near(r, 0.19, 0.27), near(r, 0.38, 0.48)))
            if r.random() < 0.08:
                moss.append(F @ shift(u, y + 0.165, near(r, -0.12, 0.12)) @ rot('y', 360 * r.random()) @ size(near(r, 0.05, 0.11), 0.07, near(r, 0.04, 0.09)))
            u += t
        for _ in range(int(L / 3.0)):                                    # come down, and grass has taken them
            s, u = (1 if r.random() < 0.5 else -1), L * r.random()
            laid.setdefault((kind(), int(2 * r.random())), []).append(F @ shift(u, near(r, 0.0, 0.03), s * near(r, 0.36, 0.52)) @ rot('y', 360 * r.random()) @ rot('x', near(r, -20, 20)) @ size(near(r, 0.16, 0.30), near(r, 0.12, 0.18), near(r, 0.14, 0.22)))
    for (mat, k), Ms in laid.items():
        kit.lots(m, mat, protos[k], Ms, 'shell', 18, 64)
    kit.lots(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), moss)
    m.add('stone-earth', core)
    return m


# -- the olives

def harvest():
    """Olives coming in: a cloth spread under the tree, patched and rucked where feet have dragged it, a ladder up into the boughs, baskets part full, a pole and a rake to
    bring down what a hand cannot reach. The tree's foot is at the origin."""
    m = tkit.Model('harvest')
    b = kit.Lay(m, 'harvest')
    r = b.r
    Q = rot('y', 14)

    def ground(x, z):
        """How the cloth lies: flat where it is trodden, in long rucks that run in to the bole, lifted a little at its hem."""
        a, d = math.atan2(x, z), math.hypot(x, z)
        ruck = max(0.0, math.sin(7 * a + 1.8 * math.sin(2 * a) + 0.9 * d)) ** 3 * math.exp(-((d - 0.95) / 0.65) ** 2)
        wave = max(0.0, math.sin(2.1 * x + 3.3 * z + 1.6 * math.sin(1.9 * x))) ** 4
        return 0.014 + 0.075 * ruck + 0.030 * wave + 0.006 * math.sin(9 * x + 2 * z) * math.sin(7 * z)

    def cloth(u, v):
        x, z = -2.25 + 4.1 * u, -1.85 + 3.9 * v
        x += 0.09 * math.sin(2.2 * z + 1) + 0.03 * math.sin(9 * z)
        z += 0.10 * math.sin(2.6 * x) + 0.03 * math.sin(8 * x)
        return x, ground(x, z), z
    m.add(ROPE, square.facing(tkit.Geo(*kit.skin([[cloth(i / 14, j / 13) for j in range(14)] for i in range(15)])), 'y').xf(Q))
    for u0, v0, w, h in ((0.12, 0.62, 0.11, 0.12), (0.70, 0.80, 0.13, 0.09)):      # patches
        m.add('stone-cloth-brown', square.facing(tkit.Geo(*kit.skin([[tuple(np.array(cloth(u0 + w * i / 2, v0 + h * j / 2)) + (0, 0.010, 0)) for j in range(3)] for i in range(3)])), 'y').xf(Q))
    foot, tip = np.array([1.15, 0.0, 1.75]), np.array([0.42, 3.15, 0.50])
    ends = [(foot + [e, 0, 0.5 * e], tip + [0.62 * e, 0, 0.31 * e]) for e in (-0.27, 0.27)]
    poles(m, WORN, [(tuple(p), tuple(q)) for p, q in ends], 0.030)
    rungs = [(ends[0][0] + (ends[0][1] - ends[0][0]) * t, ends[1][0] + (ends[1][1] - ends[1][0]) * t) for t in np.linspace(0.075, 0.95, 11)]
    poles(m, GREY, [(tuple(p + (p - q) * 0.10), tuple(q + (q - p) * 0.10)) for p, q in rungs], 0.0155)
    olive = once('w-olive', kit.balls, [(0, 0, 0, 1.0)], 1.3)
    fruit = {'stone-fruit-plum': [], 'stone-fruit-green': []}
    paint = lambda: ('stone-fruit-plum', 'stone-fruit-plum', 'stone-fruit-green')[int(3 * r.random())]
    roll = lambda: rot('y', 360 * r.random()) @ rot('x', 90 + near(r, -25, 25)) @ size(near(r, 0.0150, 0.0185))
    for _ in range(70):
        x, z = 1.55 * r.gauss(0, 0.45), 1.5 * r.gauss(0, 0.45)
        if math.hypot(x, z) < 0.42 or abs(x) > 1.9 or abs(z) > 1.7:
            continue
        p = Q @ np.array([x, 0, z, 1])
        fruit[paint()].append(shift(p[0], ground(x, z) + 0.017, p[2]) @ roll())
    for x, z, s in ((-1.35, 1.5, 1.0), (-2.0, 0.9, 0.85), (1.75, 0.6, 1.0)):
        kit.basket(m, place(x, 0.0, z, 40 * x), 0.30 * s, 0.31 * s, s == 1.0)
        level = 0.70 if x < -1.5 else 0.93
        lay(m, 'stone-fruit-plum', once('w-bed-of-olives', lathe, [(0.278, -0.045), (0.262, -0.030), (0.12, 0.030), (0, 0.045)], 9), shift(x, 0.29 * s * level - 0.030, z) @ size(s, 1, s))
        lay(m, 'stone-fruit-plum', once('w-olives', kit.heap_of, 42, 0.262, 0.030, 0.030, 1.2), shift(x, 0.29 * s * level - 0.016, z) @ rot('y', 70 * x) @ size(s, 1, s))
        for k in range(6):
            d = 0.22 * s * math.sqrt((k + 0.5) / 6)
            fruit['stone-fruit-green'].append(shift(x + d * math.sin(2.4 * k + 1), 0.29 * s * level + 0.026 - 0.05 * d, z + d * math.cos(2.4 * k + 1)) @ roll() @ size(1.4))
    for mat, Ms in fruit.items():
        kit.lots(m, mat, olive, Ms, 'shell', 6, 256)
    kit.lots(m, 'stone-leaf-olive', once('w-leaf', square.leaf), [Q @ shift(x, ground(x, z) + 0.014, z) @ rot('y', 360 * r.random()) @ rot('x', near(r, -14, 4)) @ size(0.03, 0.05, near(r, 0.05, 0.075)) for x, z in [(near(r, -1.8, 1.6), near(r, -1.5, 1.7)) for _ in range(26)] if math.hypot(x, z) > 0.45])
    poles(m, WORN, [((-0.75, 0.045, -1.45), (1.65, 0.060, -1.05))], 0.015)
    lay(m, 'stone-clay', once('w-amphora', kit.amphora), place(1.98, 0.055, 1.18, 215) @ rot('x', 87) @ size(0.42))
    fronts.lantern(m, place(-0.95, 2.45, 0.75, 30), 'night', 143.0, size=0.95, kind=1)
    kit.rope(m, [(-0.95, 2.47, 0.75), (-0.92, 3.10, 0.72)], 0.007, 'night')
    b.done()
    return m


# -- the kitchen beds

def tilled(w=4.4, d=1.9):
    """A bed's earth in three ridges with trodden furrows between, clods on it."""
    r = tkit.rng('tilled')
    na, nb = 12, 10
    bump = [[r.random() - 0.5 for _ in range(nb + 1)] for _ in range(na + 1)]

    def top(i, j):
        x, z = -w / 2 + w * i / na, -d / 2 + d * j / nb
        edge = min(1.0, 7 * min(x + w / 2, w / 2 - x, z + d / 2, d / 2 - z))
        return x, 0.155 + edge * (0.045 + 0.050 * math.cos(TAU * z / 0.57 + 0.35 * math.sin(3 * x))) + 0.040 * bump[i][j] * edge, z
    return square.soft(square.facing(tkit.Geo(*kit.skin([[top(i, j) for j in range(nb + 1)] for i in range(na + 1)])), 'y'))


def withy(long, n, k):
    """A withy woven in and out of stakes along x, thick at its butt."""
    rings = []
    for i in range(n + 1):
        i *= 2
        x = -long / 2 + long * i / (2 * n)
        q = 0.0300 - 0.005 * abs(math.sin(2.1 * i / n + k))
        z = 0.024 * math.sin(math.pi * (i / 2 + 0.5 + k))
        y = 0.006 * math.sin(1.7 * i + k)
        rings.append([(x, y + q * 1.25 * math.sin(a), z + 0.8 * q * math.cos(a)) for a in (0.0, TAU / 3, 2 * TAU / 3)])
    return loft(rings)


def wattle(m, w, d):
    """The hurdle round a bed: stakes sharpened by hand, seven withies woven between them."""
    r = tkit.rng(('wattle', m.name))
    at = []
    for k in range(12):
        x = -w / 2 - 0.03 + (w + 0.06) * k / 11
        at += [(x, s * (d / 2 + 0.03)) for s in (-1, 1)]
    for k in range(1, 5):
        at += [(s * (w / 2 + 0.03), -d / 2 + d * k / 5) for s in (-1, 1)]
    lay(m, WORN, once('w-stick', kit.stick_), [shift(x, near(r, -0.03, 0.03), z) @ rot('x', near(r, -4, 4)) @ rot('z', near(r, -4, 4)) @ rot('y', 60 * k) @ size(0.020, 0.36, 0.020) for k, (x, z) in enumerate(at)])
    lay(m, 'stone-wicker', once('w-withy-long', withy, w + 0.14, 11, 0), [shift(0, 0.035 + 0.066 * k + 0.006 * r.random(), s * (d / 2 + 0.03)) @ rot('y', 180 * (k % 2)) for k in range(4) for s in (-1, 1)])
    lay(m, 'stone-wicker', once('w-withy-long', withy, w + 0.14, 11, 0), [shift(s * (w / 2 + 0.03), 0.045 + 0.066 * k, 0) @ rot('y', 90 + 180 * (k % 2)) @ size((d + 0.12) / (w + 0.14), 1, 1) for k in range(4) for s in (-1, 1)])


def skirt():
    """The leaves of a cabbage: six broad ones, each a round dish that lies out over the soil with a frilled rim, four more cupped about its heart, over each other. A metre across."""
    out = []
    for k in range(10):
        low, P = k < 6, []
        for w in (-1.0, -0.5, 0.0, 0.5, 1.0) if low else (-1.0, 0.0, 1.0):
            row = []
            for v in (0.22, 0.72, 1.0) if low else (0.0, 0.50, 1.0):      # a low one begins under the heart, where nobody sees its foot
                if low:                                                # broadest past its middle, dished along its rib and turned up all round
                    half = 0.33 * math.sin(math.pi * (0.10 + 0.72 * v ** 0.9)) ** 0.8
                    q = 0.07 + 0.43 * v * (1 - 0.16 * w * w)
                    up = 0.03 + 0.17 * v + 0.10 * w * w * (0.4 + 0.6 * v) - 0.07 * (v > 0.9) + (0.022 * math.sin(9 * w + 2.4 * k) if abs(w) > 0.9 or v > 0.9 else 0.0)
                else:
                    a, R = 0.86 * w * math.sin(math.pi * (0.24 + 0.50 * v)), 0.285 * (1 - 0.30 * v ** 3) + 0.012 * (k % 2)      # laid round the heart, and in over it at its tip
                    half, q, up = R * math.sin(a), R * math.cos(a), 0.05 + 0.33 * v - 0.05 * w * w
                    row.append((half, up, q))
                    continue
                row.append((w * half, up, q))
            P.append(row)
        g = tkit.Geo(*kit.skin(P)).xf(rot('y', 60 * k + 11 * math.sin(5 * k) if low else 90 * k + 25))
        if low:
            g = square.facing(g, 'y')
        else:                                                          # seen from outside: turned away from the heart
            A = g.V[g.L.reshape(-1, 4)]
            n = np.cross(A[:, 1] - A[:, 0], A[:, 3] - A[:, 0])
            g = g if float((n[:, [0, 2]] * A.mean(axis=1)[:, [0, 2]]).sum()) > 0 else tkit.Geo(g.V, g.L.reshape(-1, 4)[:, ::-1].ravel(), g.C)
        out.append(square.soft(g))
    return square.skins(out)


def heart():
    """Its heart: leaves folded over each other, 0.17 m through, a ridge where each ends."""
    fold = lambda k, a, q, y: (q * (1 + 0.07 * math.sin(3 * a + 14 * y)), y + 0.010 * math.sin(3 * a + 2) * (y > 0.08))
    return square.soft(square.whirl([(0.106, 0.025), (0.122, 0.090), (0.098, 0.140), (0.050, 0.168), (0, 0.174)], 10, fold))


def big_leaf():
    """A marrow's leaf on its stalk, 0.3 m high: five lobes, dished, held level."""
    lobes = lambda k, a, q, y: (q * (1 + 0.20 * math.cos(5 * a)), y + 0.020 * math.cos(5 * a + 2) * (q / 0.15))
    blade = square.whirl([(0, 0.250), (0.080, 0.285), (0.160, 0.262)], 10, lobes)
    flat = square.whirl([(0, 0.250), (0.160, 0.256)], 10, lobes)           # what little shows from below, in one fan
    under = tkit.Geo(flat.V, *tkit._flip(flat.L, flat.C))
    return square.skins([square.soft(blade), square.soft(under), square.soft(geo(tube([(0, 0, 0.05), (0, 0.252, 0.0)], [0.009, 0.006], 3, caps=False)))])


def marrow(kind):
    """A ribbed pumpkin (0) or a long marrow lying along x (1), about 0.3 m, its stalk still on."""
    if kind == 0:
        body = square.whirl([(0, 0.0), (0.125, 0.025), (0.160, 0.095), (0.130, 0.158), (0, 0.166)], 16, lambda k, a, q, y: (q * (1 - 0.09 * (0.5 + 0.5 * math.cos(8 * a))), y))
        return square.skins([square.soft(body), square.soft(geo(tube(curve([(0, 0.155, 0), (0.008, 0.20, 0), (0.035, 0.225, 0.01)], 1), 0.013, 4)))])
    body = geo(turn(lathe([(0, -0.20), (0.045, -0.185), (0.080, -0.08), (0.072, 0.11), (0.035, 0.185), (0, 0.195)], 9), 'z', 90))
    return square.skins([square.soft(body.xf(shift(0, 0.078, 0))), square.soft(geo(tube([(-0.18, 0.08, 0), (-0.235, 0.10, 0.012)], 0.012, 5)))])


BEAN = ((0.0, 0.0), (0.20, 0.06), (0.33, 0.28), (0.27, 0.58), (0.10, 0.86), (0.0, 1.0))      # broad at its foot and drawn out to a point


def bean_leaf():
    """A bean's leaf, three on one stalk: each dished and bent at its tip, and shaded as one over its rib, where two flat halves met in an edge."""
    top = square.soft(walls.leaves(BEAN, 3, 20, 0.16, 0.35, 1.2, under=False))
    T = top.L.reshape(-1, 3)[:, ::-1]                                    # and its underside, as round
    return square.skins([top, sculpt.Skin(top.V, T, -top.N.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), np.zeros(T.size), None, None)])


def label(m, M, crop, layer='shell'):
    """A stick with a slip of wood on it, and what is sown there painted on."""
    lay(m, WORN, once('w-timber', market.planed, 0.09, 0.09), [M @ size(0.026, 0.44, 0.012), M @ shift(0, 0.33, 0.011) @ size(0.15, 0.12, 0.010)], layer)
    icon = {0: lathe([(0.032, 0), (0, 0.002)], 9), 1: prism([(-0.012, -0.036), (0.012, -0.036), (0.008, 0.0), (0.030, 0.036), (0, 0.022), (-0.030, 0.036), (-0.008, 0.0)], 0, 0.002, 'y'), 2: prism([(-0.036, -0.012), (0.0, -0.020), (0.038, -0.004), (0.030, 0.010), (0.0, 0.002), (-0.030, 0.008)], 0, 0.002, 'y')}[crop]
    m.add(('stone-fruit-green', 'stone-paint-green', 'stone-fruit-red')[crop], geo(turn(icon, 'x', 90)).xf(M @ shift(0, 0.39, 0.016)), layer)


def kitchen_bed(w=4.4, d=1.9, crop=0):
    """A raised bed in a woven hurdle: a row crop by day, glowing caps among it after hours. crop: 0 cabbages, 1 leeks and marrows, 2 beans on poles."""
    m = tkit.Model('kitchen-bed-%d' % crop)
    b = kit.Lay(m, ('kitchen', crop))
    r = b.r
    lay(m, SOIL, once('w-tilled', tilled, w, d), np.eye(4))
    lay(m, SOIL, once('w-clod', square.coal), [place(near(r, -w / 2 + 0.2, w / 2 - 0.2), 0.205, near(r, -d / 2 + 0.2, d / 2 - 0.2), 360 * r.random(), 0.014 + 0.032 * r.random() ** 2) for _ in range(10)])
    wattle(m, w, d)
    spots = [(-w / 2 + 0.38 + (w - 0.76) * (i + 0.5 * (j % 2) * 0.6) / 6.3 + near(r, -0.03, 0.03), 0.57 * (j - 1) + near(r, -0.03, 0.03)) for i in range(7) for j in range(3)]
    if crop == 0:
        gone, hearts = {7, 17}, []                                      # two already cut
        lay(m, 'stone-leaf-cabbage', once('w-skirt', skirt), [place(x, 0.225, z, 360 * r.random(), near(r, 0.46, 0.62)) for k, (x, z) in enumerate(spots) if k not in gone])
        for k, (x, z) in enumerate(spots):
            if k not in gone:
                hearts.append(place(x, 0.250, z, 360 * r.random(), near(r, 1.0, 1.3)))
            else:
                m.add('stone-petal-white', geo(lathe([(0.022, 0), (0.020, 0.05), (0, 0.045)], 6)).xf(shift(x, 0.21, z)))
        lay(m, 'stone-leaf-heart', once('w-heart', heart), hearts)
        H = place(1.18, 0.20, 0.27, 40) @ rot('z', 11) @ rot('x', -9)  # a hoe left standing in the furrow
        poles(m, WORN, [kit.through(H, [(0, 0.02, 0), (0, 1.42, 0)])], 0.0165)
        b.build(IRON, [bar((0, -0.09, 0.033), (0, 0.04, 0.033), 0.150, 0.008, about=(0, 0, 1)), bar((0, 0.02, 0.028), (0, 0.10, 0.004), 0.040, 0.030)], 'shell', H)
    elif crop == 1:
        rows, laid = [(-w / 2 + 0.25 + 0.23 * k + near(r, -0.02, 0.02), z + near(r, -0.02, 0.02)) for z in (-0.57, 0.0) for k in range(18)], []
        for k, (x, z) in enumerate(rows):
            if r.random() < 0.05:
                continue
            s, yaw = near(r, 1.15, 1.6), 360 * r.random()
            laid.append(place(x, 0.055, z, yaw, s) @ rot('z', near(r, -7, 7)))
        kit.lots(m, 'stone-petal-white', once('w-leek', kit.leek), laid)
        kit.lots(m, 'stone-leaf-box', once('w-leek-top', kit.leek_top), laid)
        fruit = [(-1.75, 0.58, 0, 1.15, 'stone-fruit-gold'), (-0.95, 0.66, 1, 1.0, 'stone-fruit-green'), (-0.15, 0.52, 0, 1.35, 'stone-petal-gold'), (0.62, 0.68, 1, 1.1, 'stone-leaf-box'), (1.25, 0.55, 0, 0.95, 'stone-fruit-gold'), (1.85, 0.62, 0, 1.2, 'stone-fruit-gold')]
        for x, z, kind, s, mat in fruit:
            lay(m, mat, once('w-marrow', marrow, 0), place(x, 0.20, z, 360 * r.random(), (s * (1.7 if kind else 1), s * (0.75 if kind else 1), s * (0.7 if kind else 1))))
        lay(m, 'stone-leaf-box', once('w-big-leaf', big_leaf), [place(-2.0 + 0.235 * k, 0.19, 0.56 + near(r, -0.17, 0.24), 360 * r.random(), near(r, 0.85, 1.25)) @ rot('z', near(r, -14, 14)) for k in range(18)])
        kit.rope(m, [(-2.05, 0.215, 0.5), (-1.3, 0.235, 0.66), (-0.5, 0.22, 0.52), (0.3, 0.235, 0.70), (1.1, 0.22, 0.56), (2.0, 0.23, 0.68)], 0.011, 'shell', 'stone-leaf-box')
        lay(m, 'stone-petal-gold', once('w-trumpet', lambda: square.whirl([(0, 0), (0.014, 0.005), (0.022, 0.035), (0.055, 0.070), (0, 0.030)], 10, lambda k, a, q, y: (q * (1 + (0.30 if k == 3 else 0) * math.cos(5 * a)), y))), [place(x, 0.27, z, 50 * k) @ rot('x', 34) for k, (x, z) in enumerate(((-1.45, 0.74), (0.25, 0.42), (1.62, 0.42), (-0.55, 0.76)))], 'day')
    else:
        shoots, pods, stakes = [], [], []
        for i in range(4):
            x = -w / 2 + 0.62 + (w - 1.24) * i / 3
            head = np.array([x + near(r, -0.03, 0.03), 1.86 + 0.1 * r.random(), near(r, -0.04, 0.04)])
            for j in range(5):
                a = 0.4 * i + TAU * j / 5
                foot_ = np.array([x + 0.44 * math.sin(a), 0.12, 0.56 * math.cos(a)])
                over = head + (head - foot_) * 0.13
                stakes.append((tuple(foot_), tuple(over)))
                for k in range(5):
                    t = 0.05 + 0.92 * (k + r.random()) / 5
                    p = foot_ + (head - foot_) * t
                    out = np.array([math.sin(a), 0, math.cos(a)]) * (1 - 0.7 * t) + np.array([r.gauss(0, 0.5), 0, r.gauss(0, 0.5)])
                    shoots.append(walls.facing(p + 0.05 * out, (out[0], near(r, -0.7, 0.3), out[2]), (0.4 * out[0], 1.0, 0.4 * out[2]), 0.245 * near(r, 0.7, 1.25)))
                    if k % 3 == 1:
                        pods.append(shift(*(p + 0.075 * out)) @ rot('y', 360 * r.random()) @ rot('x', near(r, -12, 12)) @ size(near(r, 0.8, 1.15)))
            lay(m, ROPE, once('w-coil', lambda: turn(market.torus(0.122, 0.0170, 12, 3), 'z', 86)), [shift(head[0], head[1] - 0.012 + 0.024 * q, head[2]) @ rot('y', 90 * q) @ rot('z', 90) @ size(2.0, 0.40, 0.40) for q in (0, 1)])
        poles(m, WORN, stakes[::2], 0.0155)
        poles(m, GREY, stakes[1::2], 0.0155)
        kit.lots(m, 'stone-leaf-box', whole(once('w-shoot-bean', bean_leaf)), shoots, 'shell', 20, 64)
        kit.lots(m, 'stone-fruit-green', once('w-stick', kit.stick_), [P @ rot('x', 180) @ size(0.0085, 0.15, 0.0105) for P in pods])
        lay(m, 'stone-petal-red', once('w-bean-flower', square.floret), [P @ shift(0.02, 0.05, 0) @ rot('x', 50) @ size(0.022) for P in pods[::2]], 'day')
        can(m, b, place(1.62, 0.21, 0.66, 200))
    label(m, place(-w / 2 + 0.16, 0.06, d / 2 - 0.14, 38) @ rot('z', 5), crop)
    caps(m, b, spots, crop)
    if crop == 0:
        m.light((0, 1.0, 0), 'lit-cyan', 150.0, 0.4, 'night')
    b.done()
    return m


def can(m, b, M):
    """A watering pot of clay: a round belly, a long spout with a pierced head, a hoop to carry it by, a splash of what it held."""
    m.add('stone-clay', geo(join(lathe([(0, 0), (0.070, 0), (0.105, 0.045), (0.118, 0.110), (0.066, 0.192), (0.072, 0.206), (0, 0.18)], 9),
                                 tube(curve([(0.085, 0.060, 0), (0.150, 0.105, 0), (0.205, 0.190, 0), (0.245, 0.235, 0)], 1), [0.024, 0.018, 0.014, 0.013], 4), move(turn(lathe([(0.014, -0.010), (0.038, 0.020), (0, 0.027)], 7), 'z', -50), 0.258, 0.248, 0),
                                 tube(curve([(-0.095, 0.075, 0), (-0.165, 0.135, 0), (-0.140, 0.225, 0), (-0.055, 0.262, 0), (0.035, 0.240, 0), (0.066, 0.195, 0)], 1), 0.0095, 3))).xf(M))


def caps(m, b, spots, crop):
    """What comes up after hours: caps of three sizes in twos and threes between the rows, each with its ring of moss."""
    r = tkit.rng(('caps', crop))
    tints = (('lit-cap-cyan', 'lit-cap-cyan', 'lit-cap-magenta', 'lit-cap-violet'), ('lit-cap-violet', 'lit-cap-cyan', 'lit-cap-violet', 'lit-cap-magenta'), ('lit-cap-magenta', 'lit-cap-violet', 'lit-cap-cyan', 'lit-cap-cyan'))[crop]
    for k, (x, z) in enumerate(spots[crop::3]):
        big = near(r, 1.3, 2.1) if k % 3 else near(r, 2.2, 2.9)
        cx, cz = x + 0.23, (z + 0.285 if z < 0.4 else z - 0.285) + near(r, -0.05, 0.05)
        for j in range(3 if k % 2 else 2):
            s, a = big * (1.0, 0.52, 0.36)[j], r.random() * TAU
            M = place(cx + (0.0 if j == 0 else 0.055 * big / 2 * math.sin(a)), 0.165, cz + (0.0 if j == 0 else 0.055 * big / 2 * math.cos(a)), math.degrees(a)) @ rot('z', near(r, 2, 11))
            wide = near(r, 0.85, 1.25)
            b.put('stalk', 0, 0, 0, 0, (s * 0.85, s, s * 0.85), 'stone-fur-white', 'night', M=M)
            b.put('bonnet', 0.002 * s, 0, 0, 0, (s * wide, s * near(r, 0.9, 1.1), s * wide), tints[(k + (j > 0)) % 4], 'night', M=M)
