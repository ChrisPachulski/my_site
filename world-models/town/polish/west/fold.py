# The sheepfold, round the origin, over the boards' plan of it (places.fold): the wattle fence and its hurdle, the trough, the hay, and the shed at the
# back, whose roof is tiled by day and thatched after hours. install() sets it over the boards'.
import math

import bpy  # noqa: F401
import numpy as np

import flora
import parts
import places
import props
import tkit
from polish import fronts, market, trades, walls
from polish.square import basket, bucket, lay, made, size
from polish.west import wall as wall_
from polish.west.kit import candles, glow_ring, moss
from polish.west.thrift import thrift
from tkit import TAU, ball, block, geo, join, lathe, move, place, prism, rot, shift, tube, turn

R, GATE = 8.6, 90                                                  # the ring, and which way it is open
STONE, WOOD, DARK, WORN, GREY, IRON, ROPE = 'stone-travertine', 'stone-timber', 'stone-timber-dark', 'stone-wood-worn', 'stone-wood-grey', 'stone-iron', 'stone-rope'
BAYS, SPAN = 42, 343.6 / 42


def rods(kind):
    """One bay of wattle, laid between two stakes: hazel rods in and out of them, thick end by thin end, their cut ends standing past. kind 0 is close
    and true, 1 has sagged, 2 has lost two rods and been mended with one laid across."""
    r = tkit.rng(('west-wattle', kind))
    chord, out = 2 * R * math.sin(math.radians(SPAN / 2)), []
    for j in range(11):
        if kind == 2 and j in (4, 5):
            continue
        s, y = (-1) ** j, 0.055 + 0.073 * j if j < 10 else 1.07
        sag = -0.05 * (j / 10) if kind == 1 else 0.0
        a, b = 0.06 + 0.10 * r.random(), 0.04 + 0.10 * r.random()
        thick = 0.013 + 0.007 * r.random()
        w = lambda: 0.012 * r.gauss(0, 1)
        line = [(-chord / 2 - a, y + w(), -0.050 * s), (-chord / 2 + 0.12, y + w(), -0.040 * s), (-chord / 4, y + w() + sag * 0.7, 0.004 * s), (0, y + w() + sag, 0.046 * s), (chord / 4, y + w() + sag * 0.7, 0.006 * s), (chord / 2 - 0.12, y + w(), -0.040 * s), (chord / 2 + b, y + w(), -0.052 * s)]
        out.append(tube(line, [thick * k for k in (1.15, 1.12, 1.06, 1.0, 0.92, 0.84, 0.74)][::s], 4))
    if kind == 2:
        out.append(tube([(-chord / 2 - 0.06, 0.24, 0.07), (0, 0.42, 0.075), (chord / 2 + 0.05, 0.60, 0.07)], [0.019, 0.017, 0.013], 4))
    return join(*out)


def stake(kind):
    """A cleft stake: its bark on one side, split at the head by the mallet (0), or cut to a point (1)."""
    top = [(0.041, 0.0), (0.038, 0.6), (0.034, 1.16), (0.037, 1.20), (0.030, 1.235), (0, 1.225)] if kind == 0 else [(0.040, 0.0), (0.036, 0.7), (0.032, 1.18), (0.018, 1.27), (0, 1.33)]
    return flora.rough(lathe([(0, -0.2), (0.043, -0.2), *top], 9), 0.010, 6.0, 3 + kind)


def fence(m):
    r = tkit.rng('west-fold')
    bays, posts = {}, [[], []]
    for k in range(BAYS + 1):
        a = GATE + 8.2 + SPAN * k
        P = place(0, 0, 0, a) @ shift(0, 0, R)
        if 0 < k < BAYS:
            posts[int(r.random() < 0.6)].append(P @ rot('y', 360 * r.random()) @ rot('x', 2.4 * r.gauss(0, 1)) @ size(1, 0.95 + 0.14 * r.random(), 1))
        if k < BAYS:
            kind = 2 if k in (6, 17, 29, 35) else int(r.random() < 0.45)
            mat = ('stone-bark', 'stone-wicker', 'stone-wood-grey', 'stone-bark', GREY)[(k * 7) % 5]
            bays.setdefault((kind, mat), []).append(place(0, 0, 0, a + SPAN / 2) @ place(0, 0, R, 180 * (k % 2)) @ size(1, 0.97 + 0.08 * r.random(), 1))
    for (kind, mat), at in bays.items():
        lay(m, mat, made(('west-rods', kind), rods, kind), at)
    for kind, at in enumerate(posts):
        lay(m, (WOOD, GREY)[kind], made(('west-stake', kind), stake, kind), at)
    tufts = made('west-wool', lambda: flora.rough(ball(0.055, (0, 0, 0), 2, (1.3, 0.8, 0.5)), 0.035, 26, 2))      # wool where they rub along it
    lay(m, 'stone-fur-white', tufts, [place(0, 0, 0, GATE + 8.2 + SPAN * u) @ shift(0, y, R - 0.06) @ rot('z', 90 * v) @ size(s) for u, y, v, s in ((3.3, 0.55, 0.2, 0.9), (4.6, 0.62, 0.8, 0.7), (9.2, 0.48, 0.5, 1.0), (15.4, 0.60, 0.1, 0.8), (22.7, 0.52, 0.9, 1.1), (30.2, 0.58, 0.4, 0.7), (37.5, 0.50, 0.3, 1.0), (39.6, 0.61, 0.7, 0.8))], 'day')
    # the way in: two posts a hand thick, a ring for the hurdle's rope, and what hangs on them
    a0, a1 = math.radians(GATE - 8.2), math.radians(GATE + 8.2)
    ends = [(R * math.sin(a), R * math.cos(a)) for a in (a0, a1)]
    post = made('west-gatepost', lambda: flora.rough(lathe([(0, -0.2), (0.105, -0.2), (0.098, 0.2), (0.090, 1.30), (0.094, 1.42), (0.080, 1.47), (0.050, 1.50), (0, 1.505)], 14), 0.014, 3.0, 5))
    lay(m, GREY, post, [place(x, 0, z, 70 * k) for k, (x, z) in enumerate(ends)])
    lay(m, ROPE, made('west-bind', lambda: tkit.merge([geo(move(market.torus(0.100, 0.011, 18, 6), 0, y, 0)) for y in (0.0, 0.021, 0.042, 0.063)])), [shift(x, y, z) for x, z in ends for y in (0.45, 1.02)])
    x, z = ends[0]
    lay(m, IRON, made('west-ring', wall_.hung_ring, 0.060, 0.0095), [place(x + 0.09, 1.20, z, 90)])
    m.add('stone-bronze', geo(join(lathe([(0, 0.13), (0.020, 0.13), (0.045, 0.10), (0.052, 0.04), (0.070, 0.0), (0.060, 0.0), (0.040, 0.05), (0, 0.09)], 16), tube([(0, 0.05, 0), (0, -0.015, 0)], 0.008, 5))).xf(shift(x + 0.10, 1.24, z + 0.05)))      # a bell off somebody's neck
    # the hurdle, back against its stake: five rails let into three uprights, a brace, a rope to shut it by
    bars = [tube([(0, 0.19 + 0.235 * k, -1.2), (0.004, 0.195 + 0.235 * k, 0), (0, 0.19 + 0.235 * k, 1.2)], [0.024, 0.021, 0.019][::(-1) ** k], 8) for k in range(5)]
    ups = [prism([(-0.028, -0.036), (0.028, -0.036), (0.028, 0.036), (-0.028, 0.036)], 0.0, top, 'y', 0.010) for top in (1.30, 1.24, 1.34)]
    G = shift(ends[0][0] * 0 + R, 0, 0) @ shift(0, 0, -1.2) @ rot('y', 104) @ shift(0, 0, 1.2)
    m.add(WORN, geo(join(*bars, tube([(0.028, 0.16, -1.2), (0.032, 0.70, 0.0), (0.028, 1.20, 1.2)], 0.018, 8))).xf(G))
    m.add(GREY, geo(join(*[move(u, 0, 0, zz) for u, zz in zip(ups, (-1.2, 0.0, 1.2))])).xf(G))
    lay(m, IRON, made('west-stud', ball, 1.0, (0, 0, 0), 1), [G @ shift(0.030 * s, 0.19 + 0.235 * k, zz) @ size(0.0095) for k in range(5) for zz in (-1.2, 0.0, 1.2) for s in (-1, 1)])
    m.add(ROPE, geo(join(tube([(0, 1.18, 1.22), (0.05, 0.98, 1.27), (0.07, 0.66, 1.25), (0.04, 0.58, 1.22), (0.02, 0.74, 1.20), (0.05, 1.05, 1.24)], 0.011, 6))).xf(G))


def trough(m, T):
    """A stone trough cut from one block, its rim rubbed down by necks, water in it, moss where it weeps."""
    tub = tkit.carve(block(-1.2, 1.2, -0.05, 0.60, -0.40, 0.40, bevel=0.045), block(-1.06, 1.06, 0.14, 0.8, -0.265, 0.265, bevel=0.05))
    tkit.dice(tub, 0.30)
    for v in tub.verts:
        if v.co.y > 0.5:                                           # where they drink
            v.co.y -= 0.045 * math.exp(-((v.co.x - 0.35) / 0.30) ** 2) + 0.030 * math.exp(-((v.co.x + 0.55) / 0.26) ** 2)
    m.add(STONE, geo(flora.rough(tub, 0.018, 3.2, 4)).xf(T))
    m.add('lit-water', geo(block(-1.07, 1.07, 0.40, 0.475, -0.27, 0.27, bevel=0)).xf(T))
    m.add(IRON, geo(join(*[block(x - 0.022, x + 0.022, -0.05, 0.585, z - 0.008, z + 0.008, bevel=0) for x in (-0.70, 0.86) for z in (-0.412, 0.412)])).xf(T))      # it has cracked, and been strapped
    r = tkit.rng('west-trough')
    moss(m, [T @ shift(x, y, z) @ rot('y', 360 * r.random()) @ size(0.05 + 0.06 * r.random()) for x, y, z in ((-1.10, 0.60, 0.33), (1.08, 0.60, -0.30), (0.1, 0.02, 0.44), (-0.6, 0.02, 0.46), (0.75, 0.02, 0.45), (1.22, 0.05, 0.1), (-1.22, 0.06, -0.12), (0.35, 0.59, 0.33))])
    lay(m, WORN, made('west-dip', lambda: join(*[tkit.loft([[(q * math.sin(a), y, q * math.cos(a)) for q, y in ((0.085, 0.0), (0.105, 0.15), (0.095, 0.15), (0.078, 0.012))] for a in np.linspace(0.02, TAU - 0.02, 19)]), tube([(0.10, 0.12, 0), (0.22, 0.17, 0), (0.42, 0.18, 0)], [0.013, 0.012, 0.013], 7)])), [T @ shift(-0.42, 0.575, 0.30) @ rot('y', 24)])


def bale(kind):
    """A bale: pressed, not cut, straw standing out of its ends; the second has burst a string and slumped."""
    b = block(-0.5, 0.5, 0, 0.45, -0.3, 0.3, bevel=0.055)
    tkit.dice(b, 0.17)
    for v in b.verts:
        if kind:
            t = (v.co.x + 0.5)
            v.co.y *= 1 - 0.18 * max(0.0, t - 0.55) / 0.45
            v.co.z *= 1 + 0.10 * max(0.0, t - 0.55) / 0.45
        for x in (-0.25, 0.25):
            v.co.y -= 0.016 * math.exp(-((v.co.x - x) / 0.035) ** 2) * (1 if v.co.y > 0.2 else -1)
    return flora.rough(flora.rough(b, 0.030, 17, 3 + kind), 0.020, 41, 5)


def strands(seed):
    """Loose straw: fourteen stalks fallen every way."""
    r, out = tkit.rng(('west-strands', seed)), []
    for _ in range(14):
        a, d, b, ln = TAU * r.random(), 0.24 * r.random() ** 0.6, TAU * r.random(), 0.10 + 0.14 * r.random()
        x, z, y = d * math.sin(a), d * math.cos(a), 0.012 + 0.030 * r.random()
        out.append(tube([(x, y, z), (x + ln * 0.5 * math.sin(b), y + 0.022 * r.random(), z + ln * 0.5 * math.cos(b)), (x + ln * math.sin(b + 0.25), y * 0.5, z + ln * math.cos(b + 0.25))], 0.0036, 3, caps=False))
    return join(*out)


def straws(m, at, layer='shell'):
    for k in range(2):
        lay(m, 'stone-straw', made(('west-strands', k), strands, k), at[k::2], layer)


def bales(m, at):
    """Bales at 4x4s, each with its two strings."""
    band = made('west-strings', lambda: join(*[tkit.loft([[(x + dx, y, z) for dx in (-0.007, 0.007)] + [(x + dx, y * 0.965 + 0.008, z * 0.965) for dx in (0.007, -0.007)] for y, z in ((-0.004, -0.300), (0.12, -0.309), (0.36, -0.306), (0.452, -0.262), (0.449, 0.0), (0.452, 0.262), (0.36, 0.306), (0.12, 0.309), (-0.004, 0.300))]) for x in (-0.25, 0.25)]))
    lay(m, 'stone-straw', made('west-bale', bale, 1), [M @ rot('y', 180 * (k % 2)) for k, M in enumerate(at)])
    lay(m, ROPE, band, at)
    r = tkit.rng(('west-bales', len(at)))
    straws(m, [M @ shift(0.9 * (r.random() - 0.5), y, z) @ rot('y', 360 * r.random()) for M in at for y, z in ((0.44, 0.1), (0.0, 0.42), (0.0, -0.40))])


SHED = place(0.0, 0, -11.5, 15)
SW, SD, HIGH = 5.4, 4.0, 2.9


def rubble_course(by, T, x0, x1, seed, rows=3):
    """The foot of a wall in field stones, as high as a sheep rubs: put by in by, {(material, which stone): [4x4]}."""
    r = tkit.rng(('west-course', seed))
    y = -0.10
    for j in range(rows):
        x, high = x0, (0.30, 0.25, 0.21, 0.18)[j]
        while x < x1 - 0.06:
            w = min(0.24 + 0.34 * r.random(), x1 - x)
            if x1 - x - w < 0.12:
                w = x1 - x
            by.setdefault((('stone-tufa', STONE, 'stone-granite')[int(3 * r.random() ** 1.6)], int(3 * r.random())), []).append(SHED @ T @ shift(x + w / 2, y, 0.02 * r.random()) @ size(w * 1.03, high * (1.0 + 0.10 * r.random()), 0.15))
            x += w
        y += high * 0.96


def cobble(k):
    """A field stone in a wall, a metre each way: its face and what shows of its sides."""
    return flora.rough(tkit.bev(block(-0.5, 0.5, 0.0, 1.0, -0.4, 0.5, bevel=0), 0.22), 0.11, 2.3, k + 3)


def shed(m):
    """Limewashed plaster over a foot of field stones; a stable door in two halves, the lower one shut; behind it a rack, a manger and straw; on its front
    what the keeper reaches for: shears, a hank of rope, bell collars, a crook."""
    s = tkit.Model('shed')
    door = {'u': SW / 2, 'w': 1.6, 'y0': 0, 'y1': 2.0}
    s.add('stone-plaster', geo(parts.wall(SW, 0, HIGH, 0.4, [door])).xf(shift(-SW / 2, 0, SD / 2)))
    sides = ((90, SD - 0.8, SW / 2), (270, SD - 0.8, SW / 2), (180, SW, SD / 2))
    for yaw, ln, dist in sides:
        s.add('stone-plaster', geo(parts.wall(ln, 0, HIGH, 0.4, [])).xf(place(0, 0, 0, yaw) @ shift(-ln / 2, 0, dist)))
    front, stones = shift(0, 0, SD / 2), {}
    rubble_course(stones, front, -SW / 2 - 0.06, -0.92, 1)
    rubble_course(stones, front, 0.92, SW / 2 + 0.06, 2)
    for k, (yaw, ln, dist) in enumerate(((90, SD, SW / 2), (270, SD, SW / 2), (180, SW, SD / 2))):
        rubble_course(stones, place(0, 0, 0, yaw) @ shift(0, 0, dist), -ln / 2 - 0.05, ln / 2 + 0.05, 3 + k)
    for (mat, k), at in stones.items():
        lay(m, mat, made(('west-cobble', k), cobble, k), at)
    back = SD / 2 - 2.0
    s.add('stone-dark', block(-SW / 2 + 0.4, SW / 2 - 0.4, 0, HIGH, -SD / 2 + 0.4, back - 0.05, bevel=0))
    s.add(GREY, tkit.planks(-SW / 2 + 0.4, SW / 2 - 0.4, 0.0, 2.8, back + 0.03, thick=0.04, count=13, gap=0.014, bevel=0.006))
    rack = [tube([(-1.16 + 0.155 * k, 0.86, back + 0.12), (-1.16 + 0.155 * k, 1.58, back + 0.48)], 0.016, 7) for k in range(16)] + [tube([(-1.28, y, z), (1.28, y, z)], 0.032, 9) for y, z in ((0.86, back + 0.12), (1.58, back + 0.48))]
    s.add(WORN, geo(join(*rack)))
    feed = block(-1.12, 1.12, 0.94, 1.70, back + 0.08, back + 0.42, bevel=0.08)
    tkit.dice(feed, 0.13)
    for v in feed.verts:
        v.co.z -= 0.34 * max(0.0, (1.60 - v.co.y)) * (v.co.z > back + 0.25)
    s.add('stone-straw', flora.rough(flora.rough(feed, 0.08, 7, 3), 0.03, 26, 4))
    s.add(WOOD, geo(join(prism([(back + 0.06, 0.62), (back + 0.06, 0.30), (back + 0.14, 0.22), (back + 0.42, 0.22), (back + 0.52, 0.62), (back + 0.48, 0.62), (back + 0.39, 0.27), (back + 0.16, 0.27), (back + 0.10, 0.62)], -1.30, 1.30, 'x'))))
    straws(s, [shift(x, 0.02, back + z) @ rot('y', 70 * k) for k, (x, z) in enumerate(((-0.6, 0.9), (0.2, 1.1), (0.7, 0.8), (-0.1, 1.5), (0.5, 1.6), (-0.6, 1.5), (0.1, 0.75), (0.3, 2.05), (-0.3, 2.15)))])
    # the frame: two trunks squared by eye and a beam that sits on them
    F = shift(0, 0, SD / 2)
    s.add(WOOD, geo(join(block(-0.99, -0.80, 0, 2.06, -0.16, 0.075, bevel=0.022), block(0.80, 0.98, 0, 2.06, -0.16, 0.070, bevel=0.022), prism([(-1.24, 2.02), (1.22, 2.04), (1.26, 2.13), (1.20, 2.27), (0.2, 2.30), (-1.18, 2.25), (-1.28, 2.14)], -0.16, 0.11, 'z', 0.018))).xf(F))
    s.add(STONE, walls.dished(1.66, 0.14, 0.52, 0.045).xf(F @ shift(0, -0.05, -0.38)))
    L = F @ shift(0, 0.08, -0.03)
    s.add(WORN, geo(join(tkit.planks(-0.79, 0.79, 0.0, 1.02, 0.0, thick=0.045, count=7, gap=0.012, bevel=0.008), *[block(-0.77, 0.77, y, y + 0.11, 0.022, 0.052, bevel=0.007) for y in (0.14, 0.78)], move(turn(block(-0.045, 0.045, 0, 1.52, 0.022, 0.050, bevel=0.006), 'z', -66.5), -0.70, 0.23, 0))).xf(L))
    s.add(WORN, geo(join(tkit.planks(-0.79, 0.0, 0.0, 0.92, 0.0, thick=0.045, count=4, gap=0.012, bevel=0.008), *[block(-0.76, -0.03, y, y + 0.10, 0.022, 0.050, bevel=0.007) for y in (0.12, 0.70)])).xf(F @ shift(-0.80, 1.12, 0.09) @ rot('y', -154) @ shift(0.80, 0, 0)))      # the upper leaf, thrown back on the wall
    lay(s, IRON, walls.nail(0.014, 0.011), [L @ shift(x, y, 0.050) for x in (-0.68, -0.45, -0.22, 0.0, 0.22, 0.45, 0.68) for y in (0.195, 0.835)])
    s.add(IRON, geo(join(block(0.55, 0.92, 0.50, 0.545, 0.055, 0.070, bevel=0.003), block(0.70, 0.745, 0.47, 0.575, 0.050, 0.085, bevel=0.004), tube([(0.62, 0.545, 0.075), (0.62, 0.60, 0.085)], 0.009, 5))).xf(L))
    s.add('stone-fur-white', geo(flora.rough(ball(0.060, (0, 0, 0), 2, (1.2, 0.9, 0.5)), 0.035, 24, 1)).xf(L @ shift(0.36, 0.98, 0.04)), 'day')
    # on its front
    peg = made('west-peg', lambda: turn(lathe([(0, 0), (0.017, 0), (0.014, 0.05), (0.013, 0.12), (0.019, 0.128), (0.017, 0.145), (0, 0.148)], 10), 'x', 82))
    s.add(DARK, geo(block(1.12, 2.42, 1.74, 1.83, -0.01, 0.028, bevel=0.008)).xf(F))
    lay(s, WORN, peg, [F @ shift(x, 1.78, 0.02) for x in (1.24, 1.56, 1.90, 2.28)])
    s.add(ROPE, geo(join(*[tube([(1.24 + q * math.sin(a), 1.755 - q * 1.35 + q * 1.35 * math.cos(a), 0.075 + 0.008 * k) for a in np.linspace(0, TAU, 17)], 0.011, 5) for k, q in enumerate((0.130, 0.142, 0.121, 0.136))])).xf(F))
    s.add(IRON, geo(join(*[prism([(q * 0.010, 0.0), (q * 0.060, -0.02), (q * 0.040, -0.17), (q * 0.002, -0.19)], 0.004 * (q > 0), 0.005 + 0.004 * (q > 0), 'z') for q in (-1, 1)], tube([(-0.055, -0.01, 0.005), (-0.062, 0.10, 0.005), (0, 0.17, 0.005), (0.062, 0.10, 0.005), (0.055, -0.01, 0.005)], 0.0075, 6))).xf(F @ shift(1.56, 1.60, 0.055)))      # shears
    collar = made('west-collar', lambda: join(market.torus(0.085, 0.011, 20, 5), move(lathe([(0, 0), (0.030, 0), (0.026, 0.05), (0.012, 0.062), (0, 0.062)], 12), 0, -0.075, 0.088)))
    lay(s, 'stone-leather', collar, [F @ shift(1.90, 1.69, 0.10) @ rot('x', 78), F @ shift(1.915, 1.68, 0.13) @ rot('x', 74) @ rot('y', 15)])
    s.add(WORN, geo(tube([(0, 0, 0), (0.01, 1.0, 0), (0, 1.62, 0), (0.03, 1.74, 0), (0.12, 1.79, 0), (0.19, 1.72, 0), (0.17, 1.64, 0)], [0.015, 0.014, 0.013, 0.013, 0.013, 0.012, 0.010], 8)).xf(F @ shift(2.30, 0, 0.30) @ rot('x', -8.5)))
    # a bench of a split log, a bucket and a skep of apples cores nobody has thrown out
    B = F @ shift(-1.86, 0, 0.36)
    s.add(WORN, geo(join(prism([(-0.17, 0.44), (-0.155, 0.385), (-0.08, 0.35), (0.08, 0.35), (0.155, 0.385), (0.17, 0.44)], -0.62, 0.62, 'x', 0.006), *[tube([(x + 0.05 * sx, 0, 0.13 * sz), (x, 0.40, 0.07 * sz)], [0.024, 0.029], 9) for x, sx in ((-0.42, -1), (0.42, 1)) for sz in (-1, 1)])).xf(B))
    basket(s, B @ shift(-0.34, 0.44, 0.0), 0.13, 0.15)
    s.add('stone-cloth-cream', geo(flora.rough(ball(0.13, (0, 0, 0), 2, (1, 0.45, 1)), 0.05, 13, 2)).xf(B @ shift(-0.34, 0.585, 0)))
    bucket(s, F @ shift(-0.98, 0.0, 0.46) @ rot('y', 200))
    parts.roof_tile(s, -SW / 2, SW / 2, -SD / 2, SD / 2, HIGH, pitch=24, style='hip', over=0.45, layer='day', seed='shed')
    thatch(s)
    s.add(IRON, tube([(1.42, 2.62, SD / 2), (1.42, 2.62, SD / 2 + 0.62), (1.42, 2.60, SD / 2 + 0.70)], 0.013, 6), 'night')
    fronts.lantern(s, shift(1.42, 2.60, SD / 2 + 0.62), 'night', 90.0, kind=1)
    candles(s, shift(-0.55, 0.62, back + 0.30), [(0, 0, 0, 0.14)], 70.0)
    m.take(s, SHED)


def thatch(s):
    """After hours the shed is thatched: a hipped cap in four courses of reed, each with its butts out over the last, a ridge roll tied down with rods."""
    r = tkit.rng('west-thatch')
    rows, n = [(3.30, 2.52, 2.66), (2.62, 1.92, 3.44), (1.94, 1.32, 4.22), (1.24, 0.72, 4.98)], 44
    for j, (hx, hz, y) in enumerate(rows):
        up = 0.98
        lx, lz = hx - 0.98, hz - 0.86
        rim = []
        for i in range(n):
            a = TAU * i / n
            c, q = math.cos(a), math.sin(a)
            sq = lambda e: math.copysign(abs(e) ** 0.42, e)
            rim.append((sq(q), sq(c), 0.030 * r.gauss(0, 1), 0.050 * r.gauss(0, 1)))
        ring = lambda ax, az, yy, k, o: [(p * (ax + o + k * e), yy + k * f, w * (az + o + k * e)) for p, w, e, f in rim]
        cap = tkit.loft([ring(hx - 0.13, hz - 0.13, y - 0.10, 1.0, 0), ring(hx, hz, y - 0.09, 1.0, 0), ring(hx + 0.02, hz + 0.02, y + 0.02, 1.0, 0), ring(hx - 0.10, hz - 0.10, y + 0.17, 0.5, 0), ring(lx, max(lz, 0.10), y + up, 0.2, 0)], caps=j == 3)
        s.add('stone-straw', geo(cap), 'night')
    s.add('stone-straw', tube([(-0.62, 5.93, 0), (0, 6.00, 0), (0.62, 5.93, 0)], [0.15, 0.17, 0.15], 12), 'night')
    s.add(GREY, geo(join(*[tube([(x - 0.12 * q, 5.72, 0.36 * w), (x, 6.14, 0.0), (x + 0.12 * q, 5.72, -0.36 * w)], 0.017, 5) for x in (-0.44, 0.0, 0.44) for q, w in ((1, 1), (-1, 1))])), 'night')
    s.add('stone-dark', block(-SW / 2 - 0.45, SW / 2 + 0.45, 2.66, 2.72, -SD / 2 - 0.4, SD / 2 + 0.4, bevel=0), 'night')


def fold():
    m = tkit.Model('fold')
    fence(m)
    trough(m, place(-2.0, 0, -3.5, 30))
    bales(m, [place(-5.2, 0, -4.4, 20), place(-5.6, 0, -3.4, 63), place(-5.05, 0.44, -4.05, 2) @ rot('x', 2)])
    r = tkit.rng('west-fold-straw')
    straws(m, [place(x + 0.8 * r.gauss(0, 1), -0.02, z + 0.8 * r.gauss(0, 1), 360 * r.random()) for x, z, n in ((-5.2, -3.6, 12), (-1.8, -4.8, 6), (0.6, -6.9, 8), (6.9, -3.2, 7), (5.6, 3.6, 5), (1.0, 1.0, 5)) for _ in range(n)])
    shed(m)
    for k, (x, z) in enumerate(((-7.6, 3.0), (-3.2, 7.4), (3.4, 7.3), (-3.3, -9.2))):
        glow_ring(m, x, z, 40 + k, 7, 0.45)
    return m


def install():
    places.fold = lambda: thrift(fold(), place(-47.0, 0, 14.0, 0))          # where layout.py puts it
