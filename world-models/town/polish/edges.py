# What the piazza's second look found bare over people's heads and past the paving's edge: dormers and chimneys after hours, and by day what stands on a
# tiled roof (vents, a hatch, a nest, a terrace of posts and cloth); the coffers of the shrine's porch and its lamp; garlands and crisp slabs between and on the
# columns of the Workshop's front, at the level its back has (west/rotunda.py); and bushes with stems, low borders and lanterns on crooks round the two olives.
import math

import bpy  # noqa: F401
import numpy as np

import civic
import detail
import flora
import palette
import parts
import places
import tkit
from polish import temple, walls
from polish.square import lay, made, size
from polish.west import ground as west_ground
from polish.west.kit import festoon, thin, whole
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, scatter, shift, tube, turn

IRON = 'stone-iron'
was = {}


# -- the roofs after hours

def bargeboard(half, high, drop=0.17, n=5):
    """One raking board of a gable, its lower edge cut in half rounds; from the eave at (half, 0) up to (0, high), 4 cm thick from z = 0."""
    long = math.hypot(half, high)
    edge = [(0, -0.03), (long, -0.03)]
    for k in range(n):
        for j in range(5):
            b = math.pi * j / 4
            edge.append((long - long * (k + 0.5 - 0.5 * math.cos(b)) / n, drop * 0.62 + 0.38 * drop * math.sin(b)))
    return turn(prism(edge, 0.0, 0.042, 'z', 0), 'z', math.degrees(math.atan2(high, -half)))


def crest(which, part):
    """What stands on a dormer's peak: a turned spike with a crescent, a star or a cat's tail of iron on it."""
    wood = lathe([(0, -0.30), (0.030, -0.27), (0.050, -0.20), (0.028, -0.14), (0.036, -0.10), (0.036, 0.16), (0.062, 0.19), (0.062, 0.215), (0.030, 0.25), (0.052, 0.31), (0.040, 0.37), (0.012, 0.42), (0, 0.43)], 9)
    if which == 0:
        iron = turn(prism([(0.13 * math.cos(b), 0.13 * math.sin(b)) for b in np.linspace(0.6, TAU - 0.6, 15)] + [(0.045 + 0.105 * math.cos(b), 0.105 * math.sin(b)) for b in np.linspace(TAU - 0.95, 0.95, 13)], -0.008, 0.008, 'z', 0), 'z', 22)
    elif which == 1:
        iron = prism([((0.15 if k % 2 == 0 else 0.060) * math.sin(math.pi * k / 5), (0.15 if k % 2 == 0 else 0.060) * math.cos(math.pi * k / 5)) for k in range(10)], -0.008, 0.008, 'z', 0)
    else:
        iron = tube([(-0.02 + 0.10 * math.sin(3.1 * t), -0.15 + 0.32 * t, 0) for t in np.linspace(0, 1, 9)], [0.012, 0.018, 0.021, 0.021, 0.019, 0.017, 0.014, 0.010, 0.005], 6)
    return (wood, move(iron, 0, 0.57, 0))[part]


def dormer(m, x, z, y, yaw, w=1.3, h=1.3, layer='night', lit=True, seed=0):
    """parts.dormer() in three builds: narrow and steep, broad with a box of flowers, or square with its shutters thrown back; carved boards up its gable, a
    crest on its peak, a round light under it."""
    k = tkit.h(('dormer', seed), 3)
    w, h, pitch, paint = ((1.14, 1.50, 57, 'stone-paint-green'), (1.52, 1.22, 47, 'stone-paint-red'), (1.30, 1.32, 51, 'stone-paint-blue'))[k]
    D, depth, over = place(x, y, z, yaw), 1.9, 0.20
    lay(m, 'stone-infill', made(('edge-dormer-wall', k), lambda: block(-w / 2, w / 2, 0, h, -depth, -0.050, bevel=0)), [D], layer)      # its face behind the pane's, or nobody is at home
    post = [block(s * (w / 2 - 0.02) - 0.085, s * (w / 2 - 0.02) + 0.085, -0.02, h + 0.02, -0.06, 0.070, bevel=0.014) for s in (-1, 1)]
    sill = prism([(-0.05, -0.12), (0.06, -0.12), (0.09, -0.08), (0.15, -0.055), (0.16, 0.01), (0.13, 0.03), (-0.05, 0.05)], -w / 2 - 0.13, w / 2 + 0.13, 'x')
    brace = [turn(block(-0.032, 0.032, -0.17, 0.17, 0.02, 0.066, bevel=0.006), 'z', 45 * s, (0, 0, 0)) for s in (-1, 1)]
    brace = [move(b, s * (w / 2 - 0.20), h - 0.17, 0) for b, s in zip(brace, (-1, 1))]
    cheeks = [block(s * w / 2 - 0.028, s * w / 2 + 0.028, a, a + 0.09, -depth, -0.04, bevel=0) for s in (-1, 1) for a in (0.30, 0.86)]
    lay(m, 'stone-timber', made(('edge-dormer-frame', k), lambda: join(*post, sill, *brace, *cheeks, block(-w / 2 - 0.10, w / 2 + 0.10, h - 0.10, h + 0.06, -0.05, 0.085, bevel=0.014))), [D], layer)
    sub = tkit.Model('d')
    parts.window_casement(sub, place(0, 0, 0.055), {'u': 0, 'w': w - 0.40 - 0.26 * (k == 2 and tkit.h(('shut', seed), 3) == 0), 'y0': 0.20, 'y1': h - 0.17}, layer=layer, seed=seed, lit=lit, box=k == 1, shutters=k == 2 and tkit.h(('shut', seed), 3) == 0)
    parts.roof_slate(sub, -w / 2, w / 2, -depth, 0.12, h, pitch=pitch, style='gable_z', over=over, layer=layer, seed=('d', seed), timber=False)
    m.take(sub, D)
    half = w / 2 + over
    high = half * math.tan(math.radians(pitch))
    front = D @ shift(0, h + 0.012, 0.12 + over + 0.005)
    lay(m, paint, made(('edge-barge', k), lambda: geo(move(bargeboard(half, high), half, 0, 0))), [front], layer)
    lay(m, paint, made(('edge-barge-left', k), lambda: geo(turn(move(bargeboard(half, high), half, 0, -0.042), 'y', 180))), [front], layer)
    wood, iron = (made(('edge-crest', k, j), crest, k, j) for j in (0, 1))
    lay(m, 'stone-timber', wood, [front @ shift(0, high - 0.02, 0.02)], layer)
    lay(m, 'stone-gold' if k < 2 else IRON, iron, [front @ shift(0, high - 0.02, 0.02)], layer)
    lay(m, 'stone-timber', made('edge-eye', lambda: geo(turn(lathe([(0.085, -0.02), (0.085, 0.035), (0.110, 0.045), (0.128, 0.030), (0.128, -0.02)], 18), 'x', 90))), [D @ shift(0, h + 0.30, 0.135)], layer)
    if lit:
        lay(m, 'lit-window', made('edge-eye-pane', lambda: geo(turn(lathe([(0, 0.0), (0.088, 0.0), (0.088, -0.02), (0, -0.02)], 14), 'x', 90))), [D @ shift(0, h + 0.30, 0.138)], layer)
    return m


POTS = (
    [(0, 0), (0.125, 0), (0.128, 0.03), (0.105, 0.06), (0.092, 0.36), (0.098, 0.40), (0.128, 0.43), (0.128, 0.47), (0.098, 0.485), (0.078, 0.47), (0.078, 0.10), (0, 0.10)],
    [(0, 0), (0.135, 0), (0.110, 0.05), (0.100, 0.20), (0.118, 0.24), (0.100, 0.28), (0.086, 0.62), (0.112, 0.66), (0.118, 0.70), (0.090, 0.72), (0.070, 0.70), (0.070, 0.10), (0, 0.10)],
    [(0, 0), (0.150, 0), (0.158, 0.05), (0.128, 0.09), (0.140, 0.24), (0.122, 0.28), (0.096, 0.27), (0.096, 0.08), (0, 0.08)],
)


def hat():
    """A pot's lid on three legs, for the pot that smokes in the wind."""
    return geo(join(*[tube([(0.085 * math.sin(a), 0, 0.085 * math.cos(a)), (0.085 * math.sin(a), 0.14, 0.085 * math.cos(a))], 0.010, 4) for a in (0.3, 0.3 + TAU / 3, 0.3 + 2 * TAU / 3)], lathe([(0, 0.13), (0.155, 0.13), (0.160, 0.145), (0.080, 0.21), (0, 0.235)], 18)))


def stack(low):
    """The top of a brick stack a metre wide and low metres tall: a plinth, a sunk field in each face, and three courses that each stand out over the last on a row of dentils."""
    a = 0.36
    out = [block(-a, a, 0, low, -a, a, bevel=0.012), block(-a - 0.05, a + 0.05, low * 0.30, low * 0.30 + 0.09, -a - 0.05, a + 0.05, bevel=0.012)]
    for k in range(4):
        for x in (-a + 0.055, a - 0.055):
            out.append(turn(block(x - 0.055, x + 0.055, low * 0.30 + 0.09, low - 0.22, a - 0.01, a + 0.032, bevel=0), 'y', 90 * k))
        out += [turn(block(x - 0.035, x + 0.035, low - 0.24, low - 0.17, a - 0.01, a + 0.055, bevel=0), 'y', 90 * k) for x in np.linspace(-a + 0.03, a - 0.03, 4)]
    out += [block(-a - o, a + o, low + y0, low + y1, -a - o, a + o, bevel=0.010) for o, y0, y1 in ((0.060, -0.17, -0.10), (0.095, -0.10, -0.03), (0.055, -0.03, 0.05))]
    return geo(join(*out))


def nest():
    """What a stork has built and left: a metre of sticks laid round, and some of them on end."""
    r, out = tkit.rng('edge-nest'), []
    for k in range(38):
        a, q, y = TAU * r.random(), 0.30 + 0.20 * r.random(), 0.04 + 0.26 * r.random()
        t, d = a + math.pi / 2 + 0.5 * (r.random() - 0.5), 0.20 + 0.16 * r.random()
        c = (q * math.cos(a), y, q * math.sin(a))
        out.append(tube([(c[0] - d * math.cos(t), y - 0.05 * r.random(), c[2] - d * math.sin(t)), (c[0] + d * math.cos(t), y + 0.07 * r.random(), c[2] + d * math.sin(t))], [0.013, 0.007], 3, caps=False))
    return geo(join(lathe([(0, 0.02), (0.36, 0.0), (0.44, 0.10), (0.38, 0.24), (0.20, 0.17), (0, 0.15)], 14), *out))


def chimney(m, x, z, y0, y1, layer='night', w=0.7, smoke=False, mat='stone-brick'):
    """parts.chimney(): a stack with its courses, two or three pots that never matched, an iron tie, and now and then a nest."""
    k = tkit.h(('stack', m.name, round(x, 1)), 97)
    C = place(x, 0, z)
    top = 1.7
    lay(m, mat, made('edge-shaft', lambda: block(-0.36, 0.36, 0, 1, -0.36, 0.36, bevel=0)), [C @ shift(0, y0, 0) @ size(1, y1 - top + 0.02 - y0, 1)], layer)
    lay(m, mat, made('edge-stack', stack, top), [C @ shift(0, y1 - top, 0)], layer)
    if k % 4 == 1:
        lay(m, 'stone-bark', made('edge-nest', nest), [C @ shift(0, y1 + 0.04, 0) @ rot('y', 40)], layer)
        return
    spots = ((-0.17, 0.02, k % 3, 1.0), (0.18, -0.06, (k + 1) % 3, 0.94)) + (((0.03, 0.20, (k + 2) % 3, 0.8),) if k % 2 else ())
    for px, pz, which, s in spots:
        lay(m, 'stone-clay', made(('edge-pot', which), lambda which=which: geo(lathe(POTS[which], 13))), [C @ shift(px, y1 + 0.04, pz) @ rot('x', 3 * math.sin(k + px * 9)) @ size(s)], layer)
    lay(m, IRON, made('edge-hat', hat), [C @ shift(spots[0][0], y1 + 0.04 + (0.47, 0.70, 0.27)[spots[0][2]], spots[0][1])], layer)


# -- the roofs by day

def vent():
    """A clay smoke vent: a drum with four slots, a lid like a hat, bedded in mortar."""
    drum = [loft([[(q * math.sin(a), y, q * math.cos(a)) for a in np.linspace(c - 0.52, c + 0.52, 4) for q in (0.17,)] + [(q * math.sin(a), y, q * math.cos(a)) for a in np.linspace(c + 0.52, c - 0.52, 4) for q in (0.135,)] for y in (0.34, 0.64)]) for c in [TAU * k / 4 for k in range(4)]]
    return geo(join(*drum, lathe([(0, -0.35), (0.185, -0.35), (0.175, 0.30), (0.195, 0.32), (0.195, 0.36), (0.15, 0.37), (0, 0.33)], 12), lathe([(0, 0.62), (0.18, 0.62), (0.25, 0.60), (0.262, 0.62), (0.19, 0.71), (0.09, 0.79), (0.05, 0.81), (0.06, 0.86), (0.03, 0.90), (0, 0.905)], 13)))


def hatch(m, T):
    """A way out onto the tiles: a curb of boards, its lid propped on a stick, a coil of rope left on the edge."""
    m.add('stone-timber', geo(join(*[block(s * 0.42 - 0.03, s * 0.42 + 0.03, -0.30, 0.17, -0.36, 0.36, bevel=0) for s in (-1, 1)], *[block(-0.45, 0.45, -0.30, 0.17, s * 0.36 - 0.03, s * 0.36 + 0.03, bevel=0) for s in (-1, 1)])).xf(T), 'day')
    m.add('stone-dark', geo(block(-0.40, 0.40, 0.0, 0.05, -0.34, 0.34, bevel=0)).xf(T), 'day')
    lid = [block(-0.47 + 0.235 * k, -0.24 + 0.235 * k, 0, 0.035, 0, 0.80, bevel=0) for k in range(4)] + [block(-0.44, 0.44, 0.035, 0.07, z - 0.04, z + 0.04, bevel=0) for z in (0.14, 0.64)]
    m.add('stone-wood-worn', geo(turn(join(*lid), 'x', -52)).xf(T @ shift(0, 0.17, -0.40)), 'day')
    m.add('stone-wood-worn', geo(tube([(0.36, 0.14, 0.30), (0.36, 0.66, 0.06)], 0.014, 5)).xf(T), 'day')


def terrace(m, T, deep):
    """An altana, as Rome's housetops still have: four posts through the tiles, a deck with a rail of crossed laths, a cloth drawn over it, a pot or two, and a stool
    somebody sits on of an evening. T: its deck's middle; deep: how far the tiles lie under the deck at its front."""
    w, d = 1.9, 1.25
    post = [block(sx * w - 0.055, sx * w + 0.055, -deep if sz > 0 else -0.6, 2.10 if sz > 0 else 2.38, sz * d - 0.055, sz * d + 0.055, bevel=0) for sx in (-1, 1) for sz in (-1, 1)]
    rails = [block(-w, w, y, y + 0.06, d - 0.03, d + 0.03, bevel=0) for y in (0.10, 0.92)] + [block(s * w - 0.03, s * w + 0.03, y, y + 0.06, -d, d, bevel=0) for s in (-1, 1) for y in (0.10, 0.92)]
    tops = [block(-w - 0.22, w + 0.22, 2.08, 2.17, d - 0.05, d + 0.05, bevel=0), block(-w - 0.22, w + 0.22, 2.36, 2.45, -d - 0.05, -d + 0.05, bevel=0)]
    m.add('stone-timber', geo(join(*post, *rails, *tops, block(-w - 0.10, w + 0.10, -0.10, -0.02, d - 0.05, d + 0.10, bevel=0))).xf(T), 'day')
    m.add('stone-wood-worn', geo(join(*[block(-w - 0.10, w + 0.10, -0.04, 0.0, -d + 2 * d * k / 9 + 0.006, -d + 2 * d * (k + 1) / 9 - 0.006, bevel=0) for k in range(9)])).xf(T), 'day')
    lath = made('edge-lath', lambda: geo(join(*[turn(block(-0.013, 0.013, -0.53, 0.53, -0.008 + 0.010 * s, 0.008 + 0.010 * s, bevel=0), 'z', 40 * s, (0, 0, 0)) for s in (-1, 1)])))
    lay(m, 'stone-paint-green', lath, [T @ shift(-w + 0.32 + 0.632 * k, 0.53, d) for k in range(6)] + [T @ shift(s * w, 0.53, -d + 0.42 + 0.832 * k) @ rot('y', 90) for s in (-1, 1) for k in range(3)], 'day')
    n, k = 15, 9
    cloth = [[(-w - 0.10 + (2 * w + 0.20) * i / (n - 1), 2.44 - 0.27 * j / (k - 1) - 0.34 * math.sin(math.pi * j / (k - 1)) * (0.6 + 0.4 * math.sin(math.pi * i / (n - 1))) + 0.020 * math.sin(2.1 * i), -d + (2 * d + 0.18) * j / (k - 1)) for j in range(k)] for i in range(n)]
    V, L = [p for row in cloth for p in row] + [(x, y - 0.012, z) for row in cloth for x, y, z in row], []
    for i in range(n - 1):
        for j in range(k - 1):
            a, b, c, e = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j
            L += [a, b, c, e] + [q + n * k for q in (e, c, b, a)]
    m.add('stone-cloth-ochre', tkit.Geo(np.array(V), np.array(L), np.full(len(L) // 4, 4)).xf(T), 'day')
    for px, pz, s in ((-1.55, 0.85, 1.0), (1.50, 0.90, 0.8), (-1.05, 0.95, 0.7)):
        lay(m, 'stone-clay', made('edge-roof-pot', lambda: geo(lathe([(0, 0), (0.10, 0), (0.14, 0.20), (0.165, 0.22), (0.165, 0.26), (0.14, 0.265), (0.13, 0.22), (0, 0.21)], 20))), [T @ shift(px, 0, pz) @ size(s)], 'day')
        m.add('stone-sprig-box', scatter(flora.card(n=1), [T @ shift(px, 0, pz) @ size(s) @ M for M in flora.foliage([(0, 0.40, 0, 0.19, 1.1)], 26, 0.26, ('roof', px), n=1).mats]), 'day')


def roof_tile(m, x0, x1, z0, z1, y, pitch=22.0, style='hip', over=0.55, layer='day', *a, **k):
    """walls.roof_tile(), and what the piazza sees on its front slope."""
    top = was['roof_tile'](m, x0, x1, z0, z1, y, pitch, style, over, layer, *a, **k)
    if layer != 'day' or m.name not in ROOFS:
        return top
    slope = math.tan(math.radians(pitch))
    on = lambda u, t, up=0.0: place(x0 + (x1 - x0) * u, y + slope * t + up, z1 + over - t)
    for what, u, t in ROOFS[m.name]:
        if what == 'vent':
            lay(m, 'stone-clay', made('edge-vent', vent), [on(u, t, 0.16) @ rot('y', 70 * u * 9)], 'day')
        elif what == 'hatch':
            hatch(m, on(u, t, 0.10) @ rot('x', pitch))
        elif what == 'nest':
            lay(m, 'stone-bark', made('edge-nest', nest), [on(u, t, 0.10) @ rot('y', 200)], 'day')
        else:
            terrace(m, on(u, t + 1.35, 0.42), slope * 2.6 + 0.5)
    return top


ROOFS = {                                                          # along the front, 0 to 1, and how far in from the eave
    'row-west': (('terrace', 0.42, 2.6), ('vent', 0.10, 3.2), ('vent', 0.245, 4.4), ('hatch', 0.70, 3.4), ('vent', 0.80, 2.4), ('vent', 0.90, 4.9)),
    'smithy': (('vent', 0.30, 3.8), ('vent', 0.72, 2.5)),
    'counting': (('hatch', 0.34, 2.9), ('vent', 0.70, 4.2)),
    'bakery': (('vent', 0.32, 2.7), ('nest', 0.52, 6.5), ('vent', 0.74, 3.9)),
    'schola': (('vent', 0.20, 3.1), ('hatch', 0.40, 3.0), ('vent', 0.83, 4.4)),
}


# -- the shrine's porch

def coffers(m):
    """The ceiling of its porch, which had none: beams each way, a stepped frame in every square, a gold star on blue. In the shrine's frame."""
    (x0, x1), (z0, z1), y, nx, nz = (-3.95, 3.95), (-0.16, 3.25), 7.36, 6, 3
    cx, cz = (x1 - x0) / nx, (z1 - z0) / nz
    m.add('stone-paint-blue', geo(block(x0, x1, y + 0.21, y + 0.26, z0, z1, bevel=0)))
    m.add('stone-marble', geo(join(*[block(x0 + cx * k - 0.12, x0 + cx * k + 0.12, y - 0.02, y + 0.22, z0, z1, bevel=0.014) for k in range(nx + 1)], *[block(x0, x1, y, y + 0.22, z0 + cz * k - 0.12, z0 + cz * k + 0.12, bevel=0.014) for k in range(nz + 1)])))
    a, b = cx / 2 - 0.12, cz / 2 - 0.12
    step = lambda o, up: [block(-a + o, a - o, up, 0.21, s * (b - o) - 0.045 * (s > 0), s * (b - o) + 0.045 * (s < 0), bevel=0) for s in (-1, 1)] + [block(s * (a - o) - 0.045 * (s > 0), s * (a - o) + 0.045 * (s < 0), up, 0.21, -b + o, b - o, bevel=0) for s in (-1, 1)]
    at = [shift(x0 + cx * (i + 0.5), y, z0 + cz * (j + 0.5)) for i in range(nx) for j in range(nz)]
    lay(m, 'stone-paint-cream', made('edge-coffer', lambda: geo(join(*step(0.0, 0.07)))), at)
    lay(m, 'stone-paint-red', made('edge-coffer-in', lambda: geo(join(*step(0.045, 0.14)))), at)
    lay(m, 'stone-gold', made('edge-star', lambda: geo(join(turn(prism([((0.20 if k % 2 == 0 else 0.085) * math.sin(math.pi * k / 8), (0.20 if k % 2 == 0 else 0.085) * math.cos(math.pi * k / 8)) for k in range(16)], -0.022, 0.0, 'z', 0), 'x', -90), ball(0.055, (0, -0.02, 0), 1, (1, 0.7, 1))))), [T @ shift(0, 0.205, 0) for T in at])
    crown = [(-0.1, 0), (0.05, 0), (0.06, 0.05), (0.13, 0.12), (0.14, 0.18), (0.20, 0.22), (0.20, 0.30), (-0.1, 0.30)]
    m.add('stone-marble', geo(prism([(z0 + 0.06 + o, y - 0.29 + h) for o, h in crown], x0, x1, 'x')))


def ribbon():
    """A ribbon's end flying out from a knot: a strip that falls and turns, half a metre to the right."""
    rows = [(0.02, 0.00, 0.045), (0.13, 0.05, 0.05), (0.25, -0.03, 0.055), (0.38, 0.01, 0.06), (0.50, -0.09, 0.075)]
    V = [(a, b + s * c, 0.03 * math.sin(6 * a) + o) for o in (0.0, -0.012) for a, b, c in rows for s in (-1, 1)]
    n = len(rows)
    L = [i for k in range(n - 1) for i in (2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1)] + [2 * n + i for k in range(n - 1) for i in (2 * k + 1, 2 * k + 3, 2 * k + 2, 2 * k)]
    return tkit.Geo(np.array(V), np.array(L), np.full(len(L) // 4, 4))


def shrine():
    m = was['shrine']()
    # The ring in its gable, half behind the cornice from the steps, is oak leaves bound with a ribbon now; and its three bare blocks carry palmettes.
    ring = next(g for g in m.parts[('shell', 'stone-bronze')] if g.V[:, 1].min() > 8.0)
    x, y, z = ring.V.mean(axis=0)
    ring.V[:] = (ring.V - [x, y, z]) * 0.62 + [x, y + 0.20, z + 0.02]
    y += 0.20
    turn_ = [(TAU * (k + 0.5 * row) / 18, r, q) for k in range(18) for row, (r, q) in enumerate(((0.34, 0.24), (0.42, 0.21)))]
    leaves = [shift(x, y, z + 0.03) @ rot('z', -math.degrees(a)) @ shift(0, r, 0) @ rot('z', (1 if math.sin(a) > 0 else -1) * (-50 + 26 * (r > 0.4))) @ size(q) for a, r, q in turn_]
    lay(m, 'stone-gold', made('temple-oak', temple.leaf, 0.46), leaves)
    lay(m, 'stone-cloth-red', made('edge-ribbon', ribbon), [shift(x, y - 0.42, z + 0.10) @ size(s, 1, 1) for s in (1, -1)])
    lay(m, 'stone-marble', made('temple-palmette', temple.small_palmette), [shift(s * 4.7, y - 1.0 + 0.62, z - 0.02) @ size(0.72) for s in (-1, 1)] + [shift(0, y - 1.0 + 2.62, z - 0.02) @ size(0.80)])
    coffers(m)
    return m


def shrine_lamp():
    """detail.shrine_lamp(): a bronze wheel on three chains with a glass cup of oil at each of its six spokes, in the same place, with the same light."""
    m = tkit.Model('detail-shrine')
    G = place(16.0, 0, 89.0, 180) @ shift(0, 5.0, 1.9)
    band = lathe([(0.340, -0.030), (0.372, -0.030), (0.380, 0.0), (0.372, 0.030), (0.340, 0.030), (0.340, -0.030)], 44)
    hub = lathe([(0, -0.150), (0.018, -0.135), (0.012, -0.110), (0.050, -0.075), (0.085, -0.030), (0.085, 0.010), (0.050, 0.040), (0.025, 0.055), (0, 0.06)], 24)
    spokes = [tube([(0.07 * math.sin(a), 0.0, 0.07 * math.cos(a)), (0.20 * math.sin(a), -0.035, 0.20 * math.cos(a)), (0.350 * math.sin(a), 0.0, 0.350 * math.cos(a))], [0.014, 0.009, 0.012], 6) for a in [TAU * (k + 0.5) / 6 for k in range(6)]]
    chains = [tube([(0.36 * math.sin(a), 0.03, 0.36 * math.cos(a)), (0.020 * math.sin(a), 1.02, 0.020 * math.cos(a))], 0.007, 5) for a in (0.45, 0.45 + TAU / 3, 0.45 + 2 * TAU / 3)]
    cups = [TAU * k / 6 for k in range(6)]
    m.add('stone-bronze', geo(join(band, hub, *spokes, *chains, ball(0.040, (0, 1.04, 0), 2), tube([(0, 1.04, 0), (0, 2.16, 0)], 0.010, 6), lathe([(0, 2.14), (0.09, 2.16), (0.10, 2.22), (0, 2.23)], 16))).xf(G))
    cup = geo(lathe([(0, -0.110), (0.012, -0.108), (0.020, -0.090), (0.052, 0.030), (0.060, 0.055), (0.052, 0.055), (0.040, 0.020), (0, 0.015)], 12))
    m.add('stone-bronze', scatter(cup, [G @ shift(0.36 * math.sin(a), 0.035, 0.36 * math.cos(a)) for a in cups]))
    m.add('lit-lamp', scatter(geo(lathe([(0, 0), (0.026, 0.02), (0.022, 0.06), (0, 0.12)], 6)), [G @ place(0.36 * math.sin(a), 0.055, 0.36 * math.cos(a)) for a in cups]), 'night')
    m.light((G @ np.array([0, 0.1, 0, 1.0]))[:3], 'lit-lamp', 143.0, 0.2, 'night')
    return m


# -- the Workshop's front

COLUMNS = [-10.8 + 21.6 * k / 7 for k in range(8)]


def abacus():
    """The slab on a capital, hollow-sided and twice moulded, its corners cut and a flower in the middle of each side."""
    def ring(grow, y):
        out = []
        for k in range(4):
            for t in np.linspace(-0.88, 0.88, 5):
                out.append(np.array([t * 0.93, 0.70 + 0.21 * t * t]) * grow)
                a = math.pi / 2 * k
                x, z = out.pop()
                out.append((x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a)))
        return out
    slab = loft([ring(q, y) for q, y in ((0.94, -0.235), (0.98, -0.150), (1.05, -0.115), (1.06, -0.030), (1.04, 0.004))])
    flower = lambda: turn(cone_of_petals(), 'x', 90)
    return geo(join(slab, *[turn(move(flower(), 0, -0.105, 0.745), 'y', 90 * k) for k in range(4)]))


def cone_of_petals():
    """A flower of ten points about a boss, its face up."""
    return loft([[((q if j % 2 == 0 else q * 0.62) * math.sin(TAU * j / 10), y, (q if j % 2 == 0 else q * 0.62) * math.cos(TAU * j / 10)) for j in range(10)] for q, y in ((0.120, 0.012), (0.045, 0.035), (0.030, 0.065))])


def swags(m, at, seed, ribbon):
    """west/kit.garland() in fewer triangles, under names of its own: these hang seven metres up, lane west's at arm's reach."""
    lay(m, 'stone-leaf-box', made('edge-festoon', lambda: thin(festoon('leaves'), 210)), at)
    lay(m, ('stone-fruit-gold', 'stone-fruit-red')[seed % 2], made('edge-festoon-fruit', festoon, 'fruit'), at)
    lay(m, ribbon, made('edge-festoon-ribbons', lambda: thin(festoon('ribbons'), 120)), at)
    lay(m, 'lit-lamp', made('edge-festoon-lamps', festoon, 'lamps'), at, 'night')


def front(m):
    """What lane west's drum wears, brought round to the porch: festoons from shaft to shaft, lit after hours, and slabs with an edge on the capitals."""
    spots = [(x, 30.0) for x in COLUMNS] + [(COLUMNS[i], z) for z in (26.4, 22.8) for i in (0, 2, 5, 7)]
    lay(m, 'stone-marble', made('edge-abacus', abacus), [shift(x, 9.6, z) for x, z in spots])
    half = (COLUMNS[1] - COLUMNS[0]) / 2
    span = (2 * half - 1.12) / 2.4
    for k, ribbon in enumerate(('stone-cloth-red', 'stone-cloth-cream')):
        swags(m, [shift(COLUMNS[i] + half, 8.02, 29.98) @ size(span, 1.35, 1.7) for i in range(7) if i % 2 == k], k, ribbon)
        swags(m, [place(s * 10.8, 8.02, z, 90) @ size(1.03, 1.35, 1.7) for s in (-1, 1) for j, z in enumerate((28.2, 24.6)) if j == k], k, ribbon)


def scroll():
    """temple.scroll(), for thirteen metres up: nobody comes nearer."""
    return whole(thin(was['scroll'](), 210))


def rotunda():
    m = was['rotunda']()
    front(m)
    return m


# -- past the paving's edge

LAVENDER = 'stone-blade-lavender'                                    # a paint of this file's own (paint.js has it too)
palette.TOWN.setdefault(LAVENDER, ('#8d74b8', '#5d4aa0', 'leaf', 0, 0))
BUSHES = [(-17.2, 28.9, 'rose', 1.05), (-16.1, 29.6, 'box', 0.75), (17.7, 29.6, 'rose', 1.15), (16.6, 30.2, 'rosemary', 0.85), (24.8, 27.6, 'box', 1.1), (-30.4, 25.8, 'box', 1.2), (28.6, 26.2, 'rose', 1.05), (-19.0, 19.5, 'box', 1.0), (18.6, 20.6, 'box', 1.05), (-25.4, 28.4, 'rosemary', 0.95),
          (-33.0, 19.5, 'box', 1.1), (33.2, 19.0, 'box', 1.0), (-42, 44, 'box', 1.0), (41, 47, 'box', 0.9), (-44, 21, 'box', 1.2), (44, 24, 'box', 1.1)]


# A visitor walks through all that stands here, as through the grass: so it is of cards, which stop nobody (scripts/village/survey.mjs), and what has a body ends a hand
# above the ground.

def planted(m):
    """The bushes: lane west's sprays, over stems cut off where the leaves hide them; a rose has buds that shine after hours."""
    r = tkit.rng('edge-bushes')
    laid, buds = {}, []
    for x, z, kind, s in BUSHES:
        M = place(x, -0.03, z, 360 * r.random()) @ size(s * (0.92 + 0.16 * r.random()), s * (0.88 + 0.24 * r.random()), s * (0.92 + 0.16 * r.random()))
        laid.setdefault(kind, []).append(M)
        if kind == 'rose':
            for bx, by, bz, q, h in west_ground.GROWN[kind][0]:
                for _ in range(2):
                    a = TAU * r.random()
                    buds.append(M @ flora.outward((bx + 0.8 * q * math.sin(a), by + 0.8 * h, bz + 0.8 * q * math.cos(a)), (0.6 * math.sin(a), 0.8, 0.6 * math.cos(a)), 0.045, 360 * r.random()))
    for kind, at in laid.items():
        sprays, leaf = west_ground.bush('rose' if kind == 'box' else kind)
        lay(m, leaf, sprays, at)
        lay(m, 'stone-bark', made('edge-stems', lambda: walls.cut_level(west_ground.wood(0), 0.19)[0]), at)
    lay(m, 'lit-magenta', made('edge-bud', lambda: lathe([(0, 0), (0.7, 0.35), (0.45, 1.0), (0, 1.25)], 5)), buds, 'night')


def border(m):
    """Along the kerb either side of the steps: clumps of lavender and thyme a hand from the paving, thick and thin, with gaps where people step over."""
    r = tkit.rng('edge-border')
    green, bloom = [], []
    for s in (-1, 1):
        x = 14.4
        while x < 26.4:
            if 19.0 < x < 19.9 or r.random() < 0.13:
                x += 0.8
                continue
            q, z = 0.19 + 0.12 * r.random(), 31.86 - 0.28 * r.random()
            M = shift(s * x, -0.04, z)
            green += [M @ G for G in flora.foliage([(0, q * 0.9, 0, q, 0.9)], int(11 + 26 * q), 0.27, ('border', s, round(x, 1)), n=1).mats]
            if r.random() < 0.7:
                bloom += [M @ place(0.55 * q * math.sin(a), q * 0.95, 0.55 * q * math.cos(a), 360 * r.random()) @ rot('x', 14) @ size(0.34, 0.24 + 0.08 * r.random(), 0.34) for a in [TAU * k / 5 + r.random() for k in range(5)]]
            x += q * (1.3 + 1.2 * r.random())
    m.add('stone-sprig-olive', scatter(flora.card(n=1), green))
    m.add(LAVENDER, scatter(flora.card(n=1), bloom))
    blades = []                                                     # and thin grass between them and out under the olives, thickest by a stem or a stone
    while len(blades) < 430:
        s, x, z = r.choice((-1, 1)), r.uniform(13.6, 27.5), 32.0 - 12.0 * r.random() ** 1.7
        near = min(math.hypot(s * x - bx, z - bz) for bx, bz in [(b[0], b[1]) for b in BUSHES] + [(-19.5, 27.0), (20.0, 27.5)])
        if near < 0.3 or not detail.open_ground(s * x, z) or r.random() > 0.16 + math.exp(-((near - 0.9) / 0.9) ** 2) + 0.35 * (z > 31.0):
            continue
        blades.append(place(round(s * x, 2), -0.05, round(z, 2), 30 * int(12 * r.random())) @ size(0.55, (0.20, 0.28, 0.40)[int(3 * r.random() ** 1.5)], 0.55))
    m.add('stone-blade-grass', scatter(flora.card(1.0), blades))


def crooks(m):
    """After hours two lanterns on iron crooks at the foot of each of the two olives by the porch, inside the round a visitor is kept out of (plan.js), and within reach of the ones that
    hang in the tree, so the site makes one light of them."""
    for ox, oz in ((-19.5, 27.0), (20.0, 27.5)):
        for x, z, yaw in ((0.16, 0.46, 0), (-0.20, -0.42, 180)):
            G = place(ox + x, 0, oz + z, yaw)
            m.add(IRON, geo(tube([(0, -0.1, 0), (0, 1.25, 0), (0.02, 1.47, 0), (0.10, 1.60, 0), (0.21, 1.60, 0), (0.28, 1.50, 0)], [0.016, 0.014, 0.012, 0.011, 0.010, 0.008], 7)).xf(G), 'night')
            parts.lantern(m, G @ shift(0.28, 1.505, 0), 'night', 60.0, size=0.72)


def weeds():
    m = was['weeds']()
    m.parts.pop(('shell', 'stone-sprig-box'), None)                 # the old scrub: loose sprays on no stem
    planted(m)
    for s in (-1, 1):                                               # a gutter of dark stone along the fronts' feet: before a door that opens there was a black slot between the paving and the step
        m.add('stone-paving-inset', geo(block(min(s * 26.18, s * 26.72), max(s * 26.18, s * 26.72), -0.06, -0.013, 37.8 if s < 0 else 37.2, 74.6 if s < 0 else 78.8, bevel=0)))
    border(m)
    crooks(m)
    return m


def install():
    for mod, names in ((parts, ('dormer', 'chimney', 'roof_tile')), (places, ('shrine',)), (temple, ('scroll',)), (civic, ('rotunda',)), (detail, ('weeds', 'shrine_lamp'))):
        for n in names:
            was[n] = getattr(mod, n)
            setattr(mod, n, globals()[n])
