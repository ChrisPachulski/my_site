# The flagged way behind the houses: basalt bedded in earth, worn in two ruts, and what stands by it: four lantern posts by four hands, a milestone.
import math
from functools import cache

import numpy as np

import detail
import flora
import tkit
from polish import market
from polish.east import kit, water
from tkit import TAU, ball, block, geo, join, lathe, loft, merge, place, prism, rot, shift, tube

lay, size, made = kit.lay, kit.size, kit.made
LONG, WIDE = 3.3, 2.0
YAWS = (300, 250, 280, 300)                                             # how the posts are turned
WALLS = (43.6, 51.6, 73.9)                                              # and one on the back of each yard's wall
FACE = 38.6


def worn(x, z, y):
    """How high a spot of the stones lies: hollowed along two ruts a cart's width apart."""
    return y - sum(0.010 * math.exp(-((x - s * 0.64 - 0.02 * math.sin(TAU * z / LONG)) / 0.10) ** 2) for s in (-1, 1))


def cut(cell, side):
    """What of a cell lies where side(x, z) < 0."""
    out, s = [], [side(*p) for p in cell]
    for (a, sa), (b, sb) in zip(zip(cell, s), zip(cell[1:] + cell[:1], s[1:] + s[:1])):
        if sa <= 0:
            out.append(a)
        if (sa < 0) != (sb < 0):
            t = sa / (sa - sb)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def stone(cell, high):
    """One slab: its corners gone round, its shoulder worn off, its top a little domed."""
    x, z = np.mean(cell, axis=0)
    ring = []
    for i, (a, b) in enumerate(cell):
        (p, q), (u, v) = cell[i - 1], cell[(i + 1) % len(cell)]
        for (c, d) in ((p, q), (u, v)):
            f = min(0.32, 0.055 / max(math.hypot(c - a, d - b), 1e-6))
            ring.append((a + (c - a) * f, b + (d - b) * f))
    level = lambda k, y: [(x + (a - x) * k, worn(x + (a - x) * k, z + (b - z) * k, y), z + (b - z) * k) for a, b in ring]      # noqa: E731
    return detail.seen(geo(loft([level(1.0, high - 0.040), level(0.965, high - 0.005), level(0.68, high + 0.002)])), lambda P: P[:, :, 1].max(axis=1) > high - 0.030)


@cache
def paving(kind):
    """A length of road, one of two whose ends are alike, so that either follows the other: three parts for three tones, and the places in its
    joints where things grow."""
    ends, r = tkit.rng('road'), tkit.rng(('road', kind))
    jit = lambda g, s: max(-0.17, min(0.17, g.gauss(0, s)))      # noqa: E731
    seeds = []
    for i in range(4):
        for k in range(6):
            e, n = (jit(ends, 0.11), jit(ends, 0.12)), (jit(r, 0.12), jit(r, 0.13))
            dx, dz = e if k in (0, 1, 4, 5) else n
            seeds.append(((i - 1.5) * WIDE / 4 * 1.02 + dx, (k + 0.5 * (i % 2) + 0.25) * LONG / 6 + dz))
    everywhere = [(x, z + d) for x, z in seeds for d in (-LONG, 0, LONG)]
    everywhere += [(s * WIDE * 0.66 + 0.12 * math.sin((5 if s < 0 else 4) * (k % 6)), (k + (0.5 if s < 0 else 0)) * LONG / 6) for k in range(-6, 12) for s in (-1, 1)]
    kinds, corners = [[], [], []], []
    for n, (x, z) in enumerate(seeds):
        cell = [(x - 0.6, z - 0.6), (x + 0.6, z - 0.6), (x + 0.6, z + 0.6), (x - 0.6, z + 0.6)]
        for p, q in everywhere:                                         # what lies nearer this seed than any other, less half a joint
            dx, dz = p - x, q - z
            far = math.hypot(dx, dz)
            if 1e-6 < far <= 1.5:
                cell = cut(cell, lambda a, b: ((a - x) * dx + (b - z) * dz) / far - far / 2 + 0.017)      # noqa: B023
        high = -0.013 + 0.011 * r.random()                              # the open ground lies at -0.03
        corners += cell
        tone = kinds[(n * 7 + n // 6 + kind) % 3]
        if n == (8, 15)[kind]:                                          # one has sunk
            high = -0.024
        if n in ((13, 3), (9, 20))[kind]:                               # and two are cracked through, a half of each a little lower
            c, s = math.cos(0.5 + n), math.sin(0.5 + n)
            for q in (-1, 1):
                half = cut(cell, lambda a, b: q * ((a - x) * c + (b - z) * s) + 0.006)      # noqa: B023
                if len(half) > 2:
                    tone.append(stone(half, high - 0.004 * (q > 0)))
            continue
        tone.append(stone(cell, high))
    return [merge(some) for some in kinds], [c for c in corners if 0 <= c[1] <= LONG]


def bed(kind):
    """The earth the stones lie in, a hair over the ground, its verge ragged and trodden out. The same at both ends."""
    nz, V, L = 12, [], []
    for i in range(nz + 1):
        z = LONG * i / nz
        a = TAU * i / nz
        for u in (-1, -0.86, -0.74, -0.40, 0, 0.40, 0.74, 0.86, 1):
            s = 1 if u > 0 else -1
            edge = 1.50 + math.sin(math.pi * i / nz) * (0.11 * math.sin(3 * a + s + 2 * kind) + 0.07 * math.sin(5 * a + 2 * s + kind)) if abs(u) > 0.5 else 1.5
            y = {1: -0.046, 0.86: -0.0265, 0.74: -0.021}.get(abs(u), -0.024)
            V.append((u * edge, y + 0.003 * math.sin(math.pi * i / nz) * math.sin(4 * a + 5 * u) * (abs(u) < 1), z))
    for i in range(nz):
        for j in range(8):
            p = i * 9 + j
            L += [p, p + 9, p + 10, p + 1]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(nz * 8, 4, dtype=np.int64))


def gravel(kind, some):
    """Small stones in the joints and out on the verge."""
    r = tkit.rng(('gravel', kind, some))
    _, corners = paving(kind)
    out = []
    for _ in range(12):
        if r.random() < 0.4:
            x, z = r.choice(corners)
            k = 0.010 + 0.010 * r.random()
        else:
            x, z, k = r.choice((-1, 1)) * (1.08 + 0.36 * r.random() ** 1.5), LONG * r.random(), 0.012 + 0.030 * r.random() ** 2
        out.append(geo(tkit.cone(1.0, 0.9, (0, -0.3, 0), 5, 0.55)).xf(place(x, -0.022 + 0.2 * k, z, 360 * r.random()) @ size(k * 1.3, k * 0.65, k)))
    return merge(out)


def tuft(seed):
    """A tuft of short grass, 1 high: eleven blades that bend out, seen from both sides."""
    r = tkit.rng(('way-tuft', seed))
    V, L = [], []
    for k in range(11):
        a, out, h, w = TAU * (k + r.random()) / 11, 0.25 + 0.75 * r.random(), 0.55 + 0.45 * r.random(), 0.045
        c, s = math.cos(a), math.sin(a)
        at = len(V)
        for o, y, side in ((0.06, 0, -w), (0.06, 0, w), (0.06 + out * 0.35, h * 0.62, w * 0.8), (0.06 + out * 0.35, h * 0.62, -w * 0.8), (0.06 + out, h, 0)):
            V.append((o * s + side * c, y, o * c - side * s))
        for f in ((0, 1, 2), (0, 2, 3), (3, 2, 4)):
            L += [at + i for i in f] + [at + i for i in f[::-1]]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))


def hook(x=0.0, y=2.70, z=0.54):
    """The open hook a lantern hangs by, its hollow at the point given."""
    return tube([(x, y + 0.10, z), (x, y + 0.055, z), (x, y + 0.020, z + 0.022), (x, y - 0.004, z), (x, y + 0.016, z - 0.022)], [0.009, 0.009, 0.009, 0.008, 0.005], 8)


def swan(z0, y0, high):
    """An iron arm that springs from (0, y0, z0), rises to high and comes over to the hook."""
    return tube([(0, y0, z0), (0, y0 + 0.4 * (high - y0), z0 - 0.05), (0, high - 0.05, z0 + 0.06), (0, high, z0 + 0.22), (0, high - 0.02, 0.44), (0, 2.80, 0.54)], [0.018, 0.017, 0.016, 0.015, 0.013, 0.010], 10)


def coil(p0, p1, r, turns, thick=0.008, seg=5):
    """Rope wound round a post from one height to another: p0, p1 its axis's ends, upright."""
    n = turns * 12
    return tube([(p0[0] + r * math.sin(TAU * k / 12), p0[1] + (p1[1] - p0[1]) * k / n, p0[2] + r * math.cos(TAU * k / 12)) for k in range(n + 1)], thick, seg)


def herm(m, G):
    """A stone herm: a pillar narrower at its foot, on a step, an old lion's head looking out from it, a garland cut across; the iron arm rises behind."""
    sq = lambda y, a, b: [(-a, y, -b), (a, y, -b), (a, y, b), (-a, y, b)]      # noqa: E731
    m.add('stone-travertine', [geo(block(-0.19, 0.19, -0.10, 0.09, -0.19, 0.19, bevel=0.022)).xf(G), geo(block(-0.155, 0.155, 0.09, 0.15, -0.155, 0.155, bevel=0.014)).xf(G),
                               geo(tkit.bev(loft([sq(0.15, 0.105, 0.095), sq(0.80, 0.120, 0.108), sq(1.44, 0.140, 0.122)]), 0.010)).xf(G),
                               geo(block(-0.165, 0.165, 1.44, 1.49, -0.145, 0.145, bevel=0.012)).xf(G), geo(ball(0.150, (0, 1.68, -0.030), 3, (0.98, 1.22, 0.82))).xf(G)])
    m.add('stone-travertine', [geo(tube([(x, 1.22 - 0.07 * math.sin(math.pi * (x + 0.10) / 0.20), 0.120) for x in np.linspace(-0.10, 0.10, 9)], [0.010, 0.014, 0.017, 0.020, 0.021, 0.020, 0.017, 0.014, 0.010], 8)).xf(G),
                               *[geo(block(s * 0.190 - 0.055, s * 0.190 + 0.055, 1.30, 1.38, -0.035, 0.035, bevel=0.012)).xf(G) for s in (-1, 1)]])
    lay(m, 'stone-travertine', made('lion-1', water.lion, 1), [G @ shift(0, 1.70, 0.055) @ size(0.72)])
    m.add('stone-iron', geo(join(swan(-0.165, 1.10, 3.02), hook(), *[block(-0.150, 0.150, y - 0.018, y + 0.018, -0.158, -0.134, bevel=0.004) for y in (1.14, 1.34)])).xf(G))
    water.moss(m, [(G @ shift(x, y, z), w, w * 0.55) for x, y, z, w in ((-0.15, 0.09, 0.16, 0.05), (0.16, 0.09, -0.10, 0.06), (0.05, 1.85, -0.06, 0.045), (-0.18, -0.03, 0.19, 0.08))], 'herm')


@cache
def ram():
    """A ram's head as a carver leaves it, looking to +z, about 0.3 m: (the head, its horns)."""
    skull = [(0.020, 0.050, -0.105, 0.05), (0.070, 0.085, -0.060, 0.04), (0.078, 0.095, 0.0, 0.03), (0.066, 0.078, 0.060, 0.012), (0.046, 0.055, 0.115, -0.018), (0.040, 0.043, 0.150, -0.038), (0.018, 0.022, 0.168, -0.046)]
    head = loft([[(a * math.cos(t), y + b * math.sin(t), z) for t in np.linspace(0, TAU, 18, endpoint=False)] for a, b, z, y in skull])
    more = [ball(0.013, (s * 0.062, 0.048, 0.058), 2) for s in (-1, 1)] + [tube([(s * 0.060, 0.075, -0.02), (s * 0.120, 0.050, 0.0), (s * 0.150, 0.020, 0.012)], [0.012, 0.022, 0.005], 8) for s in (-1, 1)]
    horns = [tube([(s * (0.045 + 0.030 * k / 4), 0.030 + (0.105 - 0.0045 * k) * math.sin(math.pi * 0.62 - 0.36 * k + math.pi * 0.0), -0.045 - (0.095 - 0.0042 * k) * math.cos(math.pi * 0.38 + 0.36 * k)) for k in range(15)], [0.031 - 0.0018 * k + 0.0016 * (k % 2) for k in range(15)], 10) for s in (-1, 1)]
    return geo(join(head, *more)), geo(join(*horns))


def turned(m, G):
    """A post turned on a lathe, painted once at its rings, a ram's head carved on its top and the lantern on an arm let through it."""
    m.add('stone-travertine', geo(lathe([(0, -0.1), (0.20, -0.1), (0.20, 0.05), (0.185, 0.085), (0.13, 0.10), (0, 0.10)], 24)).xf(G))
    prof = [(0, 0.10), (0.088, 0.10), (0.092, 0.16), (0.074, 0.19), (0.090, 0.23), (0.074, 0.28), (0.060, 0.36), (0.068, 0.80), (0.070, 1.15), (0.060, 1.55), (0.056, 1.62), (0.078, 1.65), (0.082, 1.70), (0.060, 1.74), (0.076, 1.80), (0.060, 1.87), (0.052, 1.95), (0.055, 2.45), (0.074, 2.48), (0.074, 2.86), (0.086, 2.89), (0.086, 2.93), (0, 2.94)]
    m.add('stone-wood-red', geo(lathe(prof, 24)).xf(G))
    lay(m, 'stone-paint-green', made('way-band', lambda: geo(lathe([(0.076, 0), (0.0785, 0.006), (0.0785, 0.030), (0.076, 0.036)], 24))), [G @ shift(0, y, 0) for y in (2.52, 2.80)])
    lay(m, 'stone-paint-cream', made('way-band', lambda: None), [G @ shift(0, 1.655, 0) @ size(1.06, 1, 1.06)])
    m.add('stone-wood-red', geo(market.sawn((0, 2.67, -0.16), (0, 2.79, 0.60), 0.052, 0.070, 0.010)).xf(G))
    m.add('stone-wood-worn', geo(tube([(-0.11, 2.70, 0), (0.11, 2.70, 0)], 0.013, 8)).xf(G))
    m.add('stone-iron', geo(join(hook(), tube([(0, 2.80, 0.54), (0, 2.845, 0.54)], 0.010, 8), block(-0.034, 0.034, 2.72, 2.835, 0.525, 0.555, bevel=0.004))).xf(G))
    head, horns = ram()
    lay(m, 'stone-wood-red', head, [G @ shift(0, 2.99, 0.0) @ size(1.05)])
    lay(m, 'stone-horn', horns, [G @ shift(0, 2.99, 0.0) @ size(1.05)])


def forged(m, G):
    """A smith's post: a bar twisted for half its length, on a stone, two scrolls under its arm and a spike with a ball on it."""
    m.add('stone-tufa', geo(lathe([(0, -0.1), (0.21, -0.1), (0.205, 0.10), (0.17, 0.20), (0.12, 0.235), (0, 0.24)], 8)).xf(G @ rot('y', 22.5)))
    m.add('stone-lead', geo(lathe([(0, 0.23), (0.060, 0.235), (0.045, 0.255), (0, 0.26)], 14)).xf(G))
    rows = []
    for k in range(25):
        y = 0.22 + 2.72 * k / 24
        a = math.pi / 4 + TAU * 2.5 * min(1, max(0, (y - 0.75) / 1.25))
        rows.append([(0.030 * math.cos(a + i * TAU / 4), y, 0.030 * math.sin(a + i * TAU / 4)) for i in range(4)][::-1])
    curl = lambda cy, cz, r0, a0, a1: [(0, cy + (r0 * (1 - 0.75 * k / 16)) * math.sin(a0 + (a1 - a0) * k / 16), cz + (r0 * (1 - 0.75 * k / 16)) * math.cos(a0 + (a1 - a0) * k / 16)) for k in range(17)]      # noqa: E731
    arm = tube([(0, 2.40, 0.02), (0, 2.62, 0.10), (0, 2.80, 0.26), (0, 2.86, 0.42), (0, 2.80, 0.54)], [0.014, 0.014, 0.013, 0.012, 0.010], 10)
    m.add('stone-iron', [geo(loft(rows)).xf(G), geo(join(arm, hook(), tube([(0, 2.84, 0.0), (0, 2.88, 0.20), (0, 2.86, 0.42)], 0.011, 8), tube(curl(2.70, 0.120, 0.075, 2.6, 9.5), 0.008, 7), tube(curl(2.76, 0.315, 0.055, -0.6, -7.2), 0.008, 7),
                                                                   *[lathe([(0.032, y), (0.050, y + 0.010), (0.050, y + 0.028), (0.032, y + 0.038)], 14) for y in (0.70, 2.02, 2.36)], lathe([(0, 2.93), (0.020, 2.94), (0.036, 2.975), (0.020, 3.01), (0.009, 3.04), (0, 3.12)], 16))).xf(G)])


def mended(m, G):
    """A timber post that broke and was not thrown away: its two halves a little out of line, two splints and a winding of rope over the break."""
    m.add('stone-travertine', geo(block(-0.17, 0.17, -0.1, 0.16, -0.17, 0.17, bevel=0.04)).xf(G))
    m.add('stone-timber', [geo(market.sawn((0, 0.14, 0), (0.012, 1.34, 0.004), 0.112, 0.112, 0.016, 0.8, 0.2, 5)).xf(G), geo(market.sawn((0.030, 1.20, -0.006), (0.0, 2.98, 0), 0.108, 0.108, 0.016, 0.8, 0.2, 6)).xf(G)])
    m.add('stone-wood-worn', [geo(market.sawn((0.018, 0.86, s * 0.072), (0.022, 1.78, s * 0.070), 0.078, 0.030, 0.007, 0.6, 0.2, 7 + s)).xf(G) for s in (-1, 1)])
    for k, (a, b) in enumerate(((0.95, 1.06), (1.24, 1.38), (1.58, 1.69))):
        m.add('stone-rope', geo(coil((0.02, a, 0), (0.02, b, 0), 0.098, 5 + (k == 1) * 2, 0.0095)).xf(G))
    m.add('stone-rope', geo(tube([(0.10, 1.25, 0.05), (0.125, 1.16, 0.065), (0.118, 1.02, 0.075), (0.130, 0.92, 0.070)], [0.009, 0.009, 0.009, 0.013], 7)).xf(G))
    m.add('stone-timber', [geo(market.sawn((0, 2.80, -0.14), (0, 2.80, 0.63), 0.066, 0.076, 0.010, 0.6, 0.2, 9)).xf(G), geo(market.sawn((0, 2.34, 0.045), (0, 2.77, 0.40), 0.048, 0.050, 0.008, 0.6, 0.2, 10)).xf(G)])
    m.add('stone-iron', geo(join(hook(), prism([(-0.085, 2.96), (0.085, 2.96), (0.0, 3.05)], -0.080, 0.080, 'z', 0.004))).xf(G))
    lay(m, 'stone-iron', made('way-nail', lambda: geo(lathe([(0, 0), (0.010, 0), (0.007, 0.006), (0, 0.008)], 8))), [G @ shift(0.02 + 0.018 * s, y, 0.086) @ rot('x', 90) for y in (0.91, 1.14, 1.50, 1.73) for s in (-1, 1)])


def milestone(m, x, z, yaw):
    """A round stone that counts the road without a letter: rings for the miles, a wreath, two arrows. yaw: where it looks."""
    M = place(x, 0, z, yaw) @ rot('z', 1.8)
    m.add('stone-travertine', [geo(block(-0.20, 0.20, -0.10, 0.13, -0.20, 0.20, bevel=0.025)).xf(M), geo(lathe([(0, 0.13), (0.180, 0.13), (0.186, 0.16), (0.170, 0.19), (0.168, 0.30), (0.178, 0.31), (0.178, 0.335), (0.168, 0.345), (0.168, 0.375), (0.178, 0.385), (0.178, 0.41), (0.168, 0.42), (0.168, 0.45), (0.178, 0.46), (0.178, 0.485), (0.166, 0.495), (0.160, 1.10), (0.176, 1.12), (0.180, 1.15), (0.170, 1.18), (0.130, 1.215), (0.06, 1.235), (0, 1.24)], 28)).xf(M)])
    on = lambda u, y: M @ rot('y', math.degrees(u / 0.163)) @ shift(0, y, 0.160)      # noqa: E731
    leaf = made('mile-leaf', lambda: geo(prism([(-0.004, 0), (0.004, 0), (0.013, 0.022), (0, 0.052), (-0.013, 0.022)], 0, 0.010, 'z', 0.002)))
    lay(m, 'stone-travertine', leaf, [on(0.085 * math.sin(a), 0.93 - 0.085 * math.cos(a)) @ rot('z', math.degrees(a) * (1) + 90 - s * 90 + 0) @ rot('z', t) for a in np.linspace(0.25, math.pi - 0.2, 9) for s in (0,) for t in (62, 118)])
    lay(m, 'stone-travertine', leaf, [on(-0.085 * math.sin(a), 0.93 - 0.085 * math.cos(a)) @ rot('z', -math.degrees(a)) @ rot('z', t) for a in np.linspace(0.25, math.pi - 0.2, 9) for t in (-62, -118)])
    arrow = made('mile-arrow', lambda: geo(prism([(-0.075, -0.010), (0.025, -0.010), (0.025, -0.032), (0.080, 0), (0.025, 0.032), (0.025, 0.010), (-0.075, 0.010)], -0.022, 0.012, 'z', 0.003)))
    lay(m, 'stone-paint-red', arrow, [on(0, 0.70), on(0, 0.59) @ rot('z', 180)])
    water.moss(m, [(M @ shift(0.03, 1.232, -0.04), 0.06, 0.03), (M @ shift(-0.17, 0.12, 0.15), 0.05, 0.04), (M @ shift(0.18, -0.02, 0.17), 0.09, 0.06)], 'mile')
    lay(m, 'stone-tufa', made('mile-pebble', lambda: geo(ball(1.0, (0, 0, 0), 2, (1.2, 0.7, 1.0)))), [M @ shift(a, 1.232 + b, c) @ size(k) for a, b, c, k in ((-0.05, 0.012, 0.03, 0.022), (-0.02, 0.012, 0.06, 0.016), (-0.035, 0.036, 0.045, 0.014))])      # left by those who passed
    kit.footed(m, [(x, z, 0.20, 0.20, yaw)])


def way(points, posts, stone_at=(46.0, 45.6)):
    """The way through points [(x, z)], its lanterns at posts [(x, z)] and on the yards' walls. stone_at: the milestone's place, None for none."""
    m = tkit.Model('east-way')
    r = tkit.rng('way')
    roads = [paving(k) for k in range(2)]
    at = {(k, t): [] for k in range(2) for t in range(3)}
    beds, stones, tufts, moss = ([], []), {}, ([], []), []
    total, last = 0.0, 0
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        long = math.hypot(bx - ax, bz - az)
        n = max(1, round(long / LONG))
        L = place(ax, 0, az, math.degrees(math.atan2(bx - ax, bz - az)))
        for i in range(n):
            k = last = 0 if r.random() < 2 else last                    # one length of it serves: the wear and the weeds differ
            M = L @ shift(0, 0, long * i / n) @ size(1.0, 1.0, long / n / LONG)
            whole = total + long * i / n < 62                            # it is whole as far as the masons, and has lost stones after
            for t in range(3):
                if whole or r.random() < 0.72:
                    at[k, t].append(M)
            beds[k].append(M)
            stones.setdefault((k, 0), []).append(M)
            for x, z in roads[k][1]:                                    # grass where the wheels do not go, thicker past the masons
                q = r.random()
                if abs(abs(x) - 0.64) > 0.16 and q < (0.16 if whole else 0.34):
                    tufts[int(2 * r.random())].append(M @ place(x, -0.024, z, 360 * r.random(), 0.05 + 0.06 * r.random()))
                elif abs(x) > 0.85 and q > 0.93:
                    moss.append((M @ shift(x, -0.026, z), 0.05 + 0.04 * r.random(), 0.03))
            for _ in range(5 if whole else 9):
                tufts[int(2 * r.random())].append(M @ place(r.choice((-1, 1)) * (1.10 + 0.42 * r.random()), -0.028, LONG * r.random(), 360 * r.random(), 0.07 + 0.11 * r.random()))
        total += long
    for (k, t), mats in at.items():
        if mats:
            lay(m, 'stone-basalt', roads[k][0][t], mats)
    for k in range(2):
        if beds[k]:
            lay(m, 'stone-earth', made('way-bed-%d' % k, bed, k), beds[k])
        if tufts[k]:
            m.add('stone-blade-grass', tkit.scatter(flora.card(1.0), [M @ size(2.3, 1.9, 2.3) for M in tufts[k][::3]]))
    for (k, s), mats in stones.items():
        lay(m, 'stone-tufa' if s else 'stone-granite', made('way-gravel-%d-%d' % (k, s), gravel, k, s), mats)
    water.moss(m, moss, 'way')
    for k, (x, z) in enumerate(posts):
        G = place(x, 0, z, YAWS[k % 4])
        kit.lantern(m, G @ shift(0, 2.70, 0.54), 240.0, k % 4, 330.0)
        kit.footed(m, [(x, z, 0.19, 0.19, YAWS[k % 4])])
    for k, make in enumerate((turned, forged)):                       # turn and turn about, a joiner's and a smith's
        kit.whole(m, 'way-post-%d' % k, make, [place(x, 0, z, YAWS[i % 4]) for i, (x, z) in enumerate(posts) if i % 2 == k])
    for z in WALLS:
        kit.bracket(m, place(FACE + 0.02, 0, z, 90), 0.0, 2.80, 0.55, 240.0)
    if stone_at:
        milestone(m, *stone_at, 250)
    return m
