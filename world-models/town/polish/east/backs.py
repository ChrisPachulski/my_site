# The three houses' long backs, the wall at x = 38.6 that looks to +x: pipes, climbers, back doors, signs and what the hands inside hang on a nail
# or stand on a shelf. In the town's frame; nothing is deeper than 0.32 m.
import math

import numpy as np

import tkit
from polish import market, walls
from polish.east import kit, store, water, yards
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

lay, size, made = kit.lay, kit.size, kit.made
FACE = 38.6


def on(z, y=0.0):
    """The wall's frame at z: +x along it (toward -z), +z out of it."""
    return place(FACE, y, z, 90)


def world(M, p):
    return tuple((M @ np.array([*p, 1.0]))[:3])


def pipes(m, at, top=4.05):
    """A pipe to a house, {z: whose}, of the stuff its front's is, from under the string course to a shoe over a stone."""
    n, zs = int((top - 0.62) / 0.72), tuple(at)
    for z, name in at.items():
        stuff = walls.DRAIN.get(name, 'stone-clay-old')
        lay(m, stuff, walls.pipe_length(), [on(z, 0.42 + 0.72 * k) @ shift(0, 0, 0.10) @ rot('y', 50 * k) for k in range(n)])
        lay(m, stuff, walls.pipe_foot(), [on(z) @ shift(0, 0, 0.10)])
        lay(m, stuff, walls.hopper(), [on(z, 0.42 + 0.72 * n) @ shift(0, 0, 0.115)])
    lay(m, 'stone-iron', walls.clamp(0.004, 0.10), [on(z, y) for z in zs for y in (0.80, 1.98, 3.12)])
    lay(m, 'stone-travertine', walls.splash_stone(1), [on(z, -0.03) @ size(0.9, 1, 0.75) for z in zs])
    water.moss(m, [(FACE + 0.14 + 0.08 * (k % 2), -0.01, z + 0.20 * (-1) ** k, 0.10, 0.03) for z in zs for k in range(2)], 'pipes')


def climber(m, z, wide, height, count, outline, mat, seed, bloom=None, grow=0.17):
    """Two stems from one root, forking on the wall, their leaves thin at the foot and thick at the head."""
    r, F = tkit.rng(('back-climber', seed)), on(z)
    ways = []
    for s in (-1, 1):
        ways.append([(s * (0.04 + wide * 0.22 * t) + 0.09 * math.sin(4 * t + s), -0.02 + height * (0.86 + 0.06 * s) * t, 0.09 - 0.045 * min(1, 4 * t)) for t in np.linspace(0, 1, 8)])
    for k in range(8):
        a, s = ways[k % 2][2 + k // 2 + (k > 5)], (-1 if k % 4 < 2 else 1)
        tip = (a[0] + s * wide * (0.22 + 0.24 * r.random()), a[1] + height * (0.06 + 0.16 * r.random()), 0.055)
        ways.append(store.smoothed([(a[0] + 5, a[1], a[2]), ((a[0] + tip[0]) / 2 + 5, a[1] + 0.3 * (tip[1] - a[1]) - 0.03, 0.05), (tip[0] + 5, tip[1], tip[2])], 3))
        ways[-1] = [(x - 5, y, q) for x, y, q in ways[-1]]
    m.add('stone-bark', [geo(tube(p, list(np.linspace(0.030 if i < 2 else 0.013, 0.007, len(p))), 8 if i < 2 else 5)).xf(F) for i, p in enumerate(ways)])
    laid, flowers = [[], []], [[], []]
    for j in range(count):
        p = ways[int(10 * r.random())]
        t = r.random() ** 0.7 * (len(p) - 1.001)
        i = int(t)
        q = np.array(p[i]) + (np.array(p[i + 1]) - np.array(p[i])) * (t - i)
        if q[1] < 0.3:
            continue
        high = q[1] / height
        q = q + np.array([r.gauss(0, 0.05 + 0.10 * high), r.gauss(0, 0.05 + 0.08 * high), 0.0])
        q[2] = 0.045 + 0.075 * r.random()
        laid[j % 2].append(F @ walls.facing(q, (r.gauss(0, 0.7), -0.75 + r.gauss(0, 0.3), 0.20), (r.gauss(0, 0.4), 0.5 + r.gauss(0, 0.3), 1.0), grow * (0.70 + 0.5 * r.random())))
        if bloom and high > 0.35 and j % 7 == 0:
            flowers[j % 2].append(F @ walls.facing(q + np.array([0, 0, 0.05]), (0.3 * r.gauss(0, 1), 0.5, 0.6), (0, 0.2, 1), 0.9))
    for k in (0, 1):
        lay(m, mat, walls.leaves(outline, 3, k, 0.62, 0.38, under=False), laid[k])
        if flowers[k]:
            lay(m, bloom, walls.rose_head(), flowers[k])
    kit.footed(m, [(FACE + 0.10, z, 0.06, 0.12, 0)])


def back_door(m, z, mat, seed):
    """A back door, shut and barred: a stone frame, one leaf of thick boards on two straps, a bolt, a handle, a hood on brackets, a step."""
    M, w, h, y0 = np.eye(4) if z is None else on(z), 0.92, 2.02, 0.14
    m.add('stone-travertine', [geo(b).xf(M) for b in (*[block(s * (w / 2 + 0.075) - 0.075, s * (w / 2 + 0.075) + 0.075, y0 - 0.02, y0 + h, 0, 0.115, bevel=0.012) for s in (-1, 1)], block(-w / 2 - 0.19, w / 2 + 0.19, y0 + h, y0 + h + 0.17, 0, 0.135, bevel=0.014))])
    lay(m, 'stone-travertine', walls.dished(1.24, 0.17, 0.31, 0.022), [M @ shift(0, -0.03, 0)])
    r = tkit.rng(('back-door', seed))
    m.add('stone-soot', geo(block(-w / 2, w / 2, y0, y0 + h, 0, 0.020, bevel=0)).xf(M))
    edges = [-w / 2 + 0.006, -0.245, -0.02, 0.21, w / 2 - 0.006]
    m.add(mat, [geo(block(a + 0.004, b - 0.004, y0 + 0.012 + 0.008 * r.random(), y0 + h - 0.008, 0.016, 0.052 + 0.007 * r.random(), bevel=0.007)).xf(M) for a, b in zip(edges, edges[1:])])
    lay(m, 'stone-iron', walls.strap(0.72), [M @ shift(-w / 2 + 0.01, y, 0.058) for y in (y0 + 0.34, y0 + 1.62)])
    lay(m, 'stone-iron', walls.nail(0.013, 0.010), [M @ shift(x, y, 0.066) for y in (y0 + 0.34, y0 + 1.62) for x in (-0.36, -0.14, 0.04)] + [M @ shift(x, y, 0.056) for x in (-0.13, 0.095, 0.32) for y in (y0 + 0.12, y0 + 1.90)])
    B = M @ shift(0.20, y0 + 1.16, 0.058)                                # the bolt in its staples, and the padlock on it
    m.add('stone-iron', geo(join(tube([(-0.02, 0, 0.018), (0.31, 0, 0.018)], 0.012, 12), *[block(x - 0.012, x + 0.012, -0.030, 0.030, 0, 0.034, bevel=0.004) for x in (0.03, 0.15, 0.29)], tube([(0.09, 0, 0.018), (0.09, -0.01, 0.045), (0.09, -0.06, 0.050)], 0.007, 8))).xf(B))
    m.add('stone-bronze', geo(join(block(0.125, 0.185, -0.105, -0.045, 0.026, 0.048, bevel=0.007), tube([(0.137, -0.05, 0.037), (0.137, -0.018, 0.040), (0.155, -0.002, 0.042), (0.173, -0.018, 0.040), (0.173, -0.05, 0.037)], 0.005, 8))).xf(B))
    lay(m, 'stone-iron', made('door-ring', lambda: walls.hoop(0.050, 0.008)), [M @ shift(0.33, y0 + 0.98, 0.074)])
    lay(m, 'stone-iron', walls.nail(), [M @ shift(0.33, y0 + 0.985, 0.054)])
    y = y0 + h + 0.44                                                    # the hood
    m.add('stone-timber', geo(prism([(0, y), (0.31, y - 0.13), (0.31, y - 0.10), (0, y + 0.035)], -0.72, 0.72, 'x')).xf(M))
    knee = store.smoothed([(0, y - 0.36, 0.04), (0, y - 0.24, 0.12), (0, y - 0.13, 0.26)], 4)
    m.add('stone-timber', [geo(market.sawn((s * 0.60 + a[0], *a[1:]), (s * 0.60 + b[0], *b[1:]), 0.05, 0.05, 0.007)).xf(M) for s in (-1, 1) for a, b in zip(knee, knee[1:])])
    tiles(m, M @ shift(0, y + 0.036, 0) @ rot('x', 22.7), 1.44, 0.32, 8)


def tiles(m, M, wide, long, n):
    """A row of half-round tiles down M's +z, hollow side and round side by turns."""
    arc = [(q * math.cos(a), q * math.sin(a)) for q, aa in ((1.0, np.linspace(0, math.pi, 9)), (0.80, np.linspace(math.pi, 0, 9))) for a in aa]
    tile = made('back-tile', lambda: geo(loft([[(u * q, v * q * 0.72, z) for u, v in arc] for z, q in ((0, 0.86), (1.0, 1.0))])))
    q = wide / n / 2
    lay(m, 'stone-clay', tile, [M @ shift(-wide / 2 + q * (2 * k + 1), 0.0, 0) @ rot('y', 1.5 * math.sin(5 * k)) @ size(q * 1.06, q * 1.06, long * (1 + 0.03 * math.sin(3 * k))) for k in range(n)])


def board(m, z, y, what):
    """A trade's sign: a carved and painted board on the wall, its figure in relief."""
    M = on(z, y) @ rot('z', (1.5, -2.0, 1.0)[('hammer', 'coins', 'loaf').index(what)])
    out = [(0.34 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)), 0.27 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a))) for a in (TAU * k / 20 for k in range(20))]
    m.add('stone-timber', geo(prism([(x * 1.10, v * 1.12) for x, v in out], 0.004, 0.034, 'z', 0.008)).xf(M))
    m.add({'hammer': 'stone-paint-blue', 'coins': 'stone-paint-green', 'loaf': 'stone-paint-red'}[what], geo(prism(out, 0.030, 0.040, 'z')).xf(M))
    m.add('stone-gold', geo(tube([(x * 1.03, v * 1.04, 0.038) for x, v in out + out[:1]], 0.009, 5, caps=False)).xf(M))
    G = M @ shift(0, 0, 0.038)
    if what == 'hammer':
        m.add('stone-wood-worn', geo(tube([(-0.12, -0.17, 0.014), (0.07, 0.10, 0.018)], [0.017, 0.014], 12)).xf(G))
        m.add('stone-gold', geo(turn(block(-0.115, 0.115, -0.045, 0.045, 0, 0.042, bevel=0.010), 'z', -35)).xf(G @ shift(0.075, 0.105, 0)))
        m.add('stone-paint-cream', geo(prism([(-0.02, -0.19), (0.17, -0.19), (0.15, -0.155), (0.11, -0.14), (0.11, -0.10), (0.24, -0.075), (0.24, -0.045), (0.0, -0.045), (-0.0, -0.09), (0.05, -0.11), (0.04, -0.15)], 0, 0.022, 'z', 0.004)).xf(G))
    elif what == 'coins':
        coin = made('sign-coin', lambda: geo(turn(lathe([(0, 0), (0.070, 0), (0.074, 0.006), (0.070, 0.016), (0.060, 0.014), (0.056, 0.010), (0.022, 0.012), (0.016, 0.018), (0, 0.019)], 14), 'x', 90)))
        lay(m, 'stone-gold', coin, [G @ shift(x, v, d) for x, v, d in ((-0.13, -0.08, 0), (0.02, -0.10, 0), (0.16, -0.07, 0), (-0.06, 0.04, 0.012), (0.09, 0.045, 0.012), (0.01, 0.155, 0.02))])
    else:
        m.add('stone-bread', geo(turn(lathe([(0.175, 0), (0.182, 0.018), (0.160, 0.044), (0.10, 0.060), (0, 0.064)], 18), 'x', 90)).xf(G))
        m.add('stone-paint-cream', [geo(tube([(0.030 * math.sin(a), 0.030 * math.cos(a), 0.063), (0.10 * math.sin(a), 0.10 * math.cos(a), 0.060), (0.158 * math.sin(a), 0.158 * math.cos(a), 0.044)], 0.006, 6)).xf(G) for a in (TAU * k / 8 for k in range(8))])
    lay(m, 'stone-iron', walls.nail(0.013, 0.010), [M @ shift(s * 0.30, t * 0.215, 0.034) for s in (-1, 1) for t in (-1, 1)])


def shelf(m, M, w, deep=0.24, mat='stone-wood-worn'):
    """A shelf at M, its top at y = 0, on two scrolled brackets."""
    m.add(mat, geo(block(-w / 2, w / 2, -0.034, 0, 0, deep, bevel=0.007)).xf(M))
    side = [(0, -0.034), (deep * 0.86, -0.034), (deep * 0.80, -0.065), (deep * 0.50, -0.085), (deep * 0.32, -0.14), (deep * 0.24, -0.21), (0.03, -0.24), (0, -0.24)]
    m.add('stone-timber', [geo(prism(side, s * w * 0.36 - 0.016, s * w * 0.36 + 0.016, 'x', 0.004)).xf(M) for s in (-1, 1)])


def pegs(m, spots, layer='shell'):
    """A forged hook at each 4x4 on the wall."""
    hook = made('wall-hook', lambda: geo(join(tube([(0, 0, -0.01), (0, -0.004, 0.045), (0, 0.004, 0.066), (0, 0.024, 0.070)], 0.0055, 8), move(turn(lathe([(0, 0), (0.017, 0), (0.014, 0.005), (0, 0.007)], 14), 'x', 90), 0, 0, 0))))
    lay(m, 'stone-iron', hook, spots, layer)


def tools(m, z):
    """The smith's rack: a rail of pegs with tongs, hammers, a rasp and horseshoes."""
    M = on(z, 1.62)
    m.add('stone-timber', geo(join(block(-0.95, 0.95, -0.045, 0.045, 0.004, 0.034, bevel=0.007), block(-0.95, 0.95, -0.60, -0.53, 0.004, 0.030, bevel=0.007))).xf(M))
    pegs(m, [M @ shift(-0.82 + 0.182 * k, -0.005, 0.034) for k in range(10)])
    tongs = made('tongs', lambda: geo(join(*[tube([(s * 0.045, -0.02, 0), (s * 0.034, -0.25, 0), (s * 0.006, -0.40, 0.006 * s), (-s * 0.034, -0.46, 0.005 * s), (-s * 0.030, -0.53, 0), (-s * 0.004, -0.575, 0)], [0.0065, 0.008, 0.012, 0.010, 0.009, 0.008], 8) for s in (-1, 1)], move(turn(lathe([(0, 0), (0.017, 0), (0.014, 0.012), (0, 0.016)], 14), 'x', 90), 0, -0.41, 0.004))))
    lay(m, 'stone-iron', tongs, [M @ shift(x, -0.01, 0.075) @ rot('z', a) @ size(1, k, 1) for x, a, k in ((-0.82, 2, 1.0), (-0.45, -3, 0.86), (0.64, 2, 1.08))])
    haft, head = made('haft', lambda: geo(tube([(0, 0.02, 0), (0.002, -0.16, 0), (0, -0.40, 0)], [0.011, 0.013, 0.016], 12))), made('hammer-head', lambda: geo(join(block(-0.052, 0.040, -0.026, 0.026, -0.024, 0.024, bevel=0.007), prism([(0.038, -0.024), (0.092, -0.006), (0.092, 0.006), (0.038, 0.024)], -0.020, 0.020, 'z', 0.003))))
    some = [M @ shift(x, 0.045, 0.078) @ rot('z', a) @ size(k) for x, a, k in ((-0.27, 2, 1.0), (-0.09, -2, 0.85), (0.10, 1, 1.2))]
    lay(m, 'stone-wood-worn', haft, some)
    lay(m, 'stone-iron', head, some)
    shoe = made('horseshoe', lambda: geo(tube([((0.058 - 0.010 * (abs(a) > 2.2)) * math.sin(a), 0.066 * math.cos(a) - 0.066, 0) for a in np.linspace(-2.62, 2.62, 19)], 0.0085, 8)))
    lay(m, 'stone-iron', shoe, [M @ shift(x, 0.010 - 0.010 * k, 0.072 + 0.016 * k) @ rot('z', 6 * math.sin(4 * k)) for x in (0.28, 0.46) for k in range(3)])
    m.add('stone-iron', geo(join(block(-0.018, 0.018, -0.40, -0.12, -0.004, 0.004, bevel=0.002))).xf(M @ shift(0.82, 0.02, 0.066)))
    m.add('stone-wood-worn', geo(move(lathe([(0, 0), (0.012, 0), (0.018, 0.04), (0.013, 0.10), (0.016, 0.13), (0, 0.135)], 14), 0, -0.12, 0)).xf(M @ shift(0.82, 0.02, 0.066)))


def ladder(m, z, y):
    """A ladder hung level on two hooks, 2.3 long."""
    M = on(z, y)
    m.add('stone-wood-grey', geo(join(*[tube([(-1.15, v, 0.10), (0.1, v + 0.012, 0.104), (1.15, v + 0.03 * s, 0.10)], [0.024, 0.026, 0.021], 12) for s, v in ((-1, -0.17), (1, 0.17))], *[tube([(-1.0 + 0.25 * k, -0.19, 0.10), (-1.0 + 0.25 * k, 0.20, 0.10)], 0.0135, 9) for k in range(9)])).xf(M))
    m.add('stone-iron', geo(join(*[tube([(x, 0.24, 0.0), (x, 0.235, 0.12), (x, 0.17, 0.142), (x, 0.137, 0.12), (x, 0.142, 0.075)], 0.008, 8) for x in (-0.72, 0.70)])).xf(M))


def shrine(m, z, y):
    """The house's own gods: a little gabled niche with a painted back, a lamp, an offering."""
    M = on(z, y)
    m.add('stone-travertine', geo(join(block(-0.33, 0.33, -0.07, 0, 0, 0.26, bevel=0.012), block(-0.29, 0.29, -0.13, -0.07, 0, 0.20, bevel=0.010), block(-0.32, 0.32, 0.54, 0.60, 0, 0.235, bevel=0.010), prism([(-0.34, 0.60), (0.34, 0.60), (0, 0.80)], 0, 0.22, 'z', 0.010))).xf(M))
    lay(m, 'stone-marble', made('shrine-post', lambda: geo(lathe([(0, 0), (0.036, 0), (0.036, 0.018), (0.028, 0.034), (0.024, 0.050), (0.022, 0.44), (0.027, 0.455), (0.026, 0.475), (0.038, 0.50), (0.038, 0.54), (0, 0.54)], 24))), [M @ shift(s * 0.255, 0, 0.175) for s in (-1, 1)])
    m.add('stone-paint-red', geo(block(-0.29, 0.29, 0, 0.54, 0.002, 0.014, bevel=0)).xf(M))
    m.add('stone-paint-cream', geo(join(*[block(a, b, c, d, 0.012, 0.019, bevel=0) for a, b, c, d in ((-0.21, 0.21, 0.06, 0.072), (-0.21, 0.21, 0.48, 0.492), (-0.21, -0.198, 0.06, 0.492), (0.198, 0.21, 0.06, 0.492))])).xf(M))
    m.add('stone-gold', geo(tube([(0.13 * math.sin(3.4 * t) * (1 - 0.35 * t), 0.10 + 0.32 * t, 0.026 + 0.008 * math.sin(6 * t)) for t in np.linspace(0, 1, 17)], list(np.linspace(0.008, 0.017, 17)), 10)).xf(M))      # the snake of the place
    m.add('stone-clay', geo(join(lathe([(0, 0), (0.034, 0), (0.052, 0.014), (0.048, 0.030), (0.018, 0.034), (0, 0.030)], 24), tube([(0, 0.018, 0.035), (0, 0.022, 0.078)], [0.018, 0.012], 10), tube([(0, 0.014, -0.045), (0, 0.040, -0.066), (0, 0.030, -0.040)], 0.006, 8))).xf(M @ shift(-0.05, 0, 0.165)))
    m.add('lit-fire', geo(lathe([(0, 0), (0.007, 0.008), (0.009, 0.018), (0.004, 0.036), (0, 0.048)], 12)).xf(M @ shift(-0.05, 0.026, 0.243)), 'night')
    lay(m, 'stone-clay', walls.bowl(), [M @ place(0.11, 0, 0.17, 0, 0.62)])
    lay(m, 'stone-fruit-red', made('shrine-fruit', lambda: geo(ball(1, (0, 0, 0), 2))), [M @ shift(0.11 + 0.024 * math.sin(2.1 * k), 0.040, 0.17 + 0.024 * math.cos(2.1 * k)) @ size(0.021) for k in range(3)])
    store.laurel(m, M @ shift(0, 0.66, 0.235) @ rot('x', 90) @ size(0.5), 0.115, 'stone-leaf-olive')


def pots(m, z, y):
    """A shelf of pots with the light of flasks among them after hours."""
    M = on(z, y)
    shelf(m, M, 1.40)
    shelf(m, M @ shift(0, 0.46, 0), 1.10, 0.20)
    add = lambda mat, g, at: lay(m, mat, g, [at], 'day')                 # noqa: E731
    for k, (x, v, d, col) in enumerate(((-0.50, 0, 0.12, 'stone-petal-red'), (0.10, 0, 0.12, 'stone-petal-violet'), (0.36, 0.46, 0.10, 'stone-petal-white'))):
        P = M @ shift(x, v, d)
        lay(m, 'stone-clay', walls.flower_pot(k % 2), [P])
        lay(m, 'stone-earth', walls.soil(), [P @ shift(0, 0.002, 0)])
        walls.planted(add, P @ shift(0, 0.13, 0), 0.20, col, ('backs', k), 4)
    lay(m, 'stone-glaze-green', walls.jug(), [M @ place(-0.20, 0, 0.12, 40, 0.86)])
    lay(m, 'stone-glaze-honey', walls.jug(), [M @ place(-0.34, 0.46, 0.10, 200, 0.80)])
    lay(m, 'stone-glaze-blue', walls.bowl(), [M @ place(0.42, 0.028 * k, 0.12, 0, 0.95 - 0.03 * k) for k in range(3)])
    lay(m, 'stone-glaze-red', walls.bowl(), [M @ place(-0.02, 0.46 + 0.026 * k, 0.10, 0, 0.82) for k in range(2)])
    b = market.Lay(m, 'back-phials')
    kinds = [k for k in market.NECK if k in market.PHIALS]
    glass = made('back-phial', lambda: geo(lathe([(0, 0), (0.030, 0), (0.044, 0.018), (0.046, 0.045), (0.030, 0.080), (0.014, 0.100), (0.013, 0.128), (0.020, 0.134), (0.018, 0.140), (0, 0.138)], 24)))
    cork = made('back-cork', lambda: geo(lathe([(0, 0.132), (0.012, 0.132), (0.015, 0.158), (0, 0.160)], 14)))
    del b, kinds
    spots = ((-0.50, 0, 'cyan', 1.1), (0.10, 0, 'magenta', 1.25), (0.23, 0, 'amber', 0.9), (0.62, 0, 'green', 1.0), (0.18, 0.46, 'violet', 1.05), (0.36, 0.46, 'cyan', 0.9), (0.47, 0.46, 'amber', 1.15))
    for col in dict.fromkeys(s[2] for s in spots):
        lay(m, 'lit-phial-' + col, glass, [M @ place(x, v, 0.15, 0, k) for x, v, c, k in spots if c == col], 'night')
    lay(m, 'stone-wood-worn', cork, [M @ place(x, v, 0.15, 0, k) for x, v, _, k in spots], 'night')
    m.light(world(M, (0.05, 0.42, 0.42)), 'lit-window', 34.0, 0.08, 'night')


def hung(m, z0, z1, y):
    """By the bakery: a pole on hooks with strings of onions and garlic and bunches of herbs drying."""
    r = tkit.rng('hung')
    pegs(m, [on(z, y) for z in (z0 + 0.1, z1 - 0.1)])
    yards.rods(m, 'stone-wood-worn', [((FACE + 0.062, y + 0.014, z0), (FACE + 0.062, y + 0.018, z1), 0.013)])
    bulb = made('bulb', lambda: geo(lathe([(0, -0.040), (0.018, -0.038), (0.037, -0.018), (0.039, 0.002), (0.026, 0.026), (0.009, 0.042), (0.006, 0.062), (0, 0.064)], 9)))
    sets, ropes = {'stone-fruit-gold': [], 'stone-petal-white': []}, []
    for k, (z, mat, n, q) in enumerate(((z0 + 0.22, 'stone-fruit-gold', 11, 1.0), (z0 + 0.52, 'stone-petal-white', 12, 0.72), (z1 - 0.30, 'stone-fruit-gold', 12, 0.95))):
        ropes.append(geo(tube([(FACE + 0.062, y + 0.03, z), (FACE + 0.066, y - 0.3, z), (FACE + 0.062, y - 0.10 - 0.044 * n * q, z)], 0.008, 7)))
        for i in range(n):
            a = 2.2 * i + r.random()
            sets[mat].append(shift(FACE + 0.070 + 0.034 * q * abs(math.cos(a)), y - 0.10 - 0.044 * q * i, z + 0.042 * q * math.sin(a)) @ rot('y', 90 - math.degrees(a)) @ rot('x', 24) @ size(q))
    m.add('stone-straw', ropes)
    for mat, Ms in sets.items():
        lay(m, mat, bulb, Ms)
    for k in range(0):
        at = [on(z, y - 0.075) @ shift(0, 0, 0.064) @ rot('y', 70 * k + 30) for z in (z0 + 0.80 + 0.17 * k, z0 + 1.16 + 0.17 * k)]
        lay(m, 'stone-straw', walls.bunch(k), at)
        lay(m, 'stone-leaf-olive' if k else 'stone-leaf-box', walls.leaves(walls.OVAL, 5, k, 0.30, 0.35), [M @ shift(0, -0.10, 0) @ rot('y', 120 * i) @ rot('x', 180) @ size(0.24) for M in at for i in range(3)])


def cage(m, z, y):
    pegs(m, [on(z, y) @ size(1.5)])
    M = on(z, y - 0.004) @ shift(0, 0, 0.155)
    m.add('stone-iron', geo(tube([(0, 0.004, -0.155), (0, 0.030, -0.06), (0, 0.006, 0)], 0.006, 8)).xf(M))
    wicker, iron, bird = walls.bird_cage()
    lay(m, 'stone-wicker', wicker, [M], 'shell')
    lay(m, 'stone-iron', iron, [M])
    lay(m, 'stone-fruit-gold', bird, [M], 'day')


def dial(m, z, y):
    """A sundial scratched on a skin of plaster, its gnomon a bronze rod."""
    M = on(z, y)
    m.add('stone-plaster', geo(prism([(0.40 * math.sin(a) * (1 + 0.02 * math.sin(7 * a)), 0.36 * math.cos(a) * (1 + 0.02 * math.sin(5 * a))) for a in (TAU * k / 32 for k in range(32))], 0.002, 0.014, 'z', 0.005)).xf(M))
    lines = [tube([(0.05 * math.cos(a), 0.12 + 0.05 * math.sin(a), 0.014), (0.30 * math.cos(a), 0.12 + 0.34 * math.sin(a), 0.014)], 0.0035, 5) for a in (-math.pi * k / 12 for k in range(1, 12))]
    arc = [tube([(q * math.cos(a), 0.12 + q * 1.1 * math.sin(a), 0.014) for a in np.linspace(-math.pi + 0.2, -0.2, 17)], 0.0035, 5) for q in (0.17, 0.30)]
    m.add('stone-paint-red', geo(join(*lines, *arc, tube([(-0.31, 0.12, 0.014), (0.31, 0.12, 0.014)], 0.0035, 5))).xf(M))
    m.add('stone-bronze', geo(join(tube([(0, 0.12, 0.0), (0, 0.055, 0.17)], [0.007, 0.004], 10), move(turn(lathe([(0, 0), (0.024, 0), (0.018, 0.008), (0, 0.010)], 20), 'x', 90), 0, 0.12, 0.013))).xf(M))


def vents(m, spots):
    """Openings to air a store, each of three tiles set on edge in a brick frame, sooted over."""
    for z, y in spots:
        M = on(z, y)
        m.add('stone-soot', geo(block(-0.17, 0.17, -0.11, 0.11, 0, 0.008, bevel=0)).xf(M))
        m.add('stone-brick', [geo(b).xf(M) for b in (block(-0.23, 0.23, 0.11, 0.165, 0, 0.050, bevel=0.006), block(-0.23, 0.23, -0.165, -0.11, 0, 0.060, bevel=0.006), block(-0.23, -0.17, -0.11, 0.11, 0, 0.040, bevel=0.006), block(0.17, 0.23, -0.11, 0.11, 0, 0.040, bevel=0.006))])
        tiles(m, M @ shift(0, 0.036, 0.004), 0.34, 0.042, 3)
        tiles(m, M @ shift(0, -0.072, 0.004), 0.34, 0.042, 3)
    water.runs(m, 'stone-soot', [(on(z, y + 0.34) @ shift(0, 0, 0.004), 0.22, 0.30) for z, y in spots], 'vents')


def backs():
    m = tkit.Model('east-backs')
    pipes(m, {37.45: 'smithy', 52.25: 'counting', 65.85: 'bakery'})
    # the smithy
    board(m, 48.35, 1.72, 'hammer')
    climber(m, 49.55, 1.15, 3.5, 95, walls.VINE, 'stone-leaf-box', 'fig', grow=0.24)
    vents(m, [(44.6, 1.95)])
    # the counting house
    # the bakery
    rope, nail = walls.coil()
    C = on(69.0, 1.86)
    lay(m, 'stone-rope', rope, [C])
    lay(m, 'stone-iron', nail, [C])
    kit.whole(m, 'back-door', lambda s, M: back_door(s, None, 'stone-timber', 2), [on(63.2), on(74.9)])
    return m
