# What the builders' yard is put together from: hewn timbers, sawn boards, round poles, laid rope with its lashings, coils and blocks, nails and
# trenails, chips, shavings and dust, lines cut or chalked on a face, and the tools of a mason, a joiner and a labourer at true size.
#
# A shape is named once (market.thing) and set down through a market.Lay by matrix, so a pole costs its bytes once however many
# stand in the scaffold. A tool is a list of shapes of several materials laid through one matrix: tool().
import math

import numpy as np

import flora
import tkit
from polish import market, square, trades
from polish.market import THINGS, thing
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

WORN, GREY, RED, DARK, TIMBER = 'stone-wood-worn', 'stone-wood-grey', 'stone-wood-red', 'stone-timber-dark', 'stone-timber'
IRON, ROPE, STONE, MARBLE = 'stone-iron', 'stone-rope', 'stone-travertine', 'stone-marble'
WOODS = (WORN, GREY, WORN, TIMBER)


def put(b, what, M, mat=None, layer='shell'):
    b.at.setdefault((layer, mat or THINGS[what][0], what), []).append(np.array(M, dtype=np.float64))


def done(b):
    """Everything set down, each shape once: one that stands alone in its model too, so that its like in another is known for the same."""
    for (layer, mat, what), mats in b.at.items():
        square.lay(b.m, mat, market.made(what), mats, layer)


def sized(x=1.0, y=None, z=None):
    return np.diag([x, x if y is None else y, x if z is None else z, 1.0])


# A laid piece knows only its own two level measures (batch.js boxed()), and the shader runs a wood's grain along the longer. So what lies down
# is laid from a twin of itself whose length is along x: on its flat, or on its edge.
LYING = {'-flat': np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]), '-edge': np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]])}
WOODEN = ('stone-wood', 'stone-timber', 'stone-paint', 'stone-straw', 'stone-paper')
FRESH = 'stone-straw'                                                 # wood just cut


def twin(what, way):
    if what + way not in THINGS:
        THINGS[what + way] = (THINGS[what][0], lambda: market.made(what).xf(np.linalg.inv(LYING[way])))
    return what + way


def run(b, what, p0, p1, w, t=None, mat=None, layer='shell', about=None, M=None):
    """A piece a metre long along y, a metre thick, drawn out from p0 to p1: w across, t the way about looks."""
    q = market.stick(p0, p1, w, w if t is None else t, about).M
    q = q if M is None else M @ q
    x, y, z = (abs(q[1, k]) / np.linalg.norm(q[:3, k]) for k in range(3))
    wood = (mat or THINGS[what][0]).startswith(WOODEN)
    what = 'post' if what == 'plank' and not wood else {'plank': 'y-board', 'post': 'y-hewn', 'y-rod': 'y-pole'}.get(what, what) if wood else what
    if y < 0.72 and wood:
        way = '-edge' if what == 'y-board' and z < x else '-flat'
        what, q = twin(what, way), q @ LYING[way]
    put(b, what, q, mat, layer)


def hewn(b, p0, p1, w, t=None, mat=WORN, about=None, layer='shell', M=None):
    run(b, 'y-hewn', p0, p1, w, t, mat, layer, about, M)


def board(b, p0, p1, w, t=0.036, mat=None, about=(0, 1, 0), layer='shell', M=None):
    run(b, 'y-board', p0, p1, w, t, mat or b.r.choice(WOODS), layer, about, M)


def pole(b, p0, p1, r, mat=None, layer='shell', M=None):
    run(b, 'y-pole', p0, p1, r, r, mat or b.r.choice((WORN, GREY)), layer, None, M)


def rod(b, p0, p1, r, mat=IRON, layer='shell', M=None):
    run(b, 'y-rod', p0, p1, r, r, mat, layer, None, M)


def poly(V, faces):
    """A shape of a few flat faces."""
    return tkit.Geo(np.array(V, dtype=float), np.array([i for f in faces for i in f]), np.array([len(f) for f in faces]))


def timber(seed, cx, cz, cuts=4, wear=0.06):
    """A metre of timber as the axe left it: its arrises struck off unevenly, a bite out of one here and there."""
    r, rings = tkit.rng(('timber', seed)), []
    for k in range(cuts + 1):
        ring = []
        for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            q = 1.0 + 1.1 * r.random() ** 2 + (1.5 if r.random() < 0.14 else 0.0)
            ex, ez = 0.5 - wear * 0.5 * r.random(), 0.5 - wear * 0.5 * r.random()
            pair = [(sx * ex, sz * (ez - cz * q)), (sx * (ex - cx * q), sz * ez)]
            ring += pair if sx * sz > 0 else pair[::-1]
        rings.append([(x, k / cuts, z) for x, z in ring])
    return loft(rings)


@thing('y-hewn', WORN)
def _():
    return timber(1, 0.075, 0.075, 1)


@thing('y-board', WORN)
def _():
    """A sawn board: its long edges not quite straight, its ends not quite square."""
    r = tkit.rng('board')
    ring = lambda y, e: [(x * (1 - e * r.random()), y + (0.004 * (r.random() - 0.5) if 0 < y < 1 else 0), z) for x, z in ((0.5, 0.5), (-0.5, 0.5), (-0.5, -0.5), (0.5, -0.5))]
    return loft([ring(0, 0.05), ring(0.55, 0.10), ring(1, 0.05)])


@thing('y-pole', WORN)
def _():
    """A stripped sapling: thinner to its top, not quite straight."""
    rings = []
    for y, q, ox, oz in ((0, 1.0, 0, 0), (0.45, 0.95, 0.24, 0.16), (1.0, 0.84, 0, 0)):
        rings.append([(ox + q * math.sin(TAU * j / 6), y, oz + q * math.cos(TAU * j / 6)) for j in range(6)])
    return square.creased(geo(loft(rings)), 62)


@thing('y-rod', IRON)
def _():
    return loft([[(math.sin(TAU * j / 6), y, math.cos(TAU * j / 6)) for j in range(6)] for y in (0, 1)])


# -- rope

@thing('y-rope', ROPE)
def _():
    """Three quarters of a turn of a rope a metre long and two metres thick: laid end to end its strands run on."""
    return loft([[((1.0 if j % 2 else 0.86) * math.sin(a + TAU * j / 4), y, (1.0 if j % 2 else 0.86) * math.cos(a + TAU * j / 4)) for j in range(4)] for y, a in ((k / 4, math.pi * k / 4) for k in range(5))], caps=False)


def rope(b, path, r, mat=ROPE, layer='shell', M=None, slack=0.0, turn_=56.0):
    """A rope through points: a turn of its strands every turn_ times its half thickness. slack: how far it hangs between two points."""
    P = [np.array(p, dtype=float) for p in path]
    for p, q in zip(P, P[1:]):
        L = float(np.linalg.norm(q - p))
        if L < 1e-4:
            continue
        n = max(1, round(L / (turn_ * r)))
        at = [p + (q - p) * k / n - np.array([0, slack * 4 * (k / n) * (1 - k / n), 0]) for k in range(n + 1)]
        for u, v in zip(at, at[1:]):
            run(b, 'y-rope', tuple(u), tuple(v), r, r, mat, layer, (0.3, 0.1, 0.95) if abs((v - u)[2]) < 0.8 * np.linalg.norm(v - u) else (1, 0, 0.2), M)


@thing('y-turn', ROPE)
def _():
    """One turn of rope round a drum of 1 m: laid at an axle's thickness."""
    return square.soft(geo(loft([[((1 + 0.13 * math.cos(t)) * math.sin(a), 0.13 * math.sin(t), (1 + 0.13 * math.cos(t)) * math.cos(a)) for t in (TAU * j / 4 for j in range(4))] for a in (TAU * i / 12 for i in range(12))], loop=True)))


@thing('y-lash', ROPE)
def _():
    """What ties an upright on the y axis to a rail along x before it: turns over the rail and round behind the post, crossed, and the end hanging."""
    band = lambda s: [[(x, s * x * 0.55 + h, z) for x, z in ((-0.080, 0.155 + 0.002 * s), (0.080, 0.155 + 0.002 * s), (0.086, -0.062), (-0.086, -0.062))] for h in (-0.034, 0.034)]
    V, F = [], []
    for s in (-1, 1):
        lo, hi = band(s)
        n = len(V)
        V += lo + hi
        F += [[n + i, n + (i + 1) % 4, n + 4 + (i + 1) % 4, n + 4 + i] for i in range(4)]
    n = len(V)
    V += [(0.066, 0.0, 0.160), (0.088, 0.0, 0.160), (0.106, -0.26, 0.150), (0.090, -0.27, 0.150), (0.080, -0.02, 0.140), (0.098, -0.26, 0.136)]
    F += [[n, n + 3, n + 2, n + 1], [n, n + 4, n + 5, n + 3], [n + 1, n + 2, n + 5, n + 4]]
    return poly(V, F)


@thing('y-bind', ROPE)
def _():
    """Turns of cord round something a metre thick across."""
    return lathe([(1.0, -0.45), (1.15, -0.30), (1.03, -0.02), (1.15, 0.28), (1.0, 0.45)], 8)


@thing('y-hank', ROPE)
def _():
    """A coil made up and hung from a peg at the origin, its last turns taken round the neck."""
    out = []
    for k in range(2):
        w, h, d = 0.090 + 0.026 * k, 0.42 - 0.05 * k, 0.014 * (k - 1)
        out.append(tube([(w * math.sin(a) * (0.55 + 0.45 * (1 - math.cos(a)) / 2), -0.5 * h * (1 - math.cos(a)), d) for a in (TAU * i / 8 for i in range(9))], 0.019, 4, caps=False))
    out.append(move(lathe([(0.034, -0.030), (0.048, 0.0), (0.034, 0.030)], 7), 0, -0.105, 0))
    return square.soft(geo(join(*out)))


@thing('y-coil', ROPE)
def _():
    """Rope laid down in rounds on the ground, the last of them loose."""
    path = []
    for i in range(2 * 8):
        a = TAU * i / 8
        path.append(((0.205 - 0.022 * (i > 7)) * math.sin(a), 0.020 + 0.034 * (i > 7), (0.205 - 0.022 * (i > 7)) * math.cos(a)))
    path += [(0.04, 0.05, 0.24), (0.18, 0.018, 0.31), (0.34, 0.018, 0.33)]
    return square.soft(geo(tube(path, 0.026, 4)))


# -- blocks and tackle

@thing('y-sheave', DARK)
def _():
    """A pulley's wheel 1 m in radius about the x axis, grooved."""
    return turn(lathe([(0, -0.17), (1.0, -0.14), (0.82, 0.0), (1.0, 0.14), (0, 0.17)], 9), 'z', 90)


@thing('y-cheek', WORN)
def _():
    """A pulley block's shell, a hand thick, its corners rounded: 1 m high."""
    side = [(0.36 * math.sin(a) * (1.0 - 0.10 * math.cos(a)), 0.5 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a))) for a in (TAU * (k + 0.5) / 8 for k in range(8))]
    return prism(side, -0.5, 0.5, 'x')


def tackle(b, M, sheaves=2, layer='shell'):
    """A pulley block 0.46 m high about the origin: cheeks, grooved wheels on a pin between them, an iron strap down either side and an eye."""
    pitch = 0.074
    for k in range(sheaves + 1):
        x = (k - sheaves / 2) * pitch
        put(b, 'y-cheek', M @ shift(x, 0, 0) @ sized(0.026, 0.46, 0.52), WORN if k % 2 else GREY, layer)
    for k in range(sheaves):
        put(b, 'y-sheave', M @ shift((k - (sheaves - 1) / 2) * pitch, 0, 0) @ sized(0.12), DARK, layer)
    w = sheaves * pitch / 2 + 0.018
    for s in (-1, 1):
        run(b, 'post', (s * w, -0.24, 0), (s * w, 0.27, 0), 0.008, 0.050, IRON, layer, (0, 0, 1), M)
        put(b, 'y-nail', M @ shift(s * w, 0, 0) @ rot('z', -90 * s) @ sized(2.4), IRON, layer)
        run(b, 'post', (s * w, 0.27, 0), (0, 0.345, 0), 0.050, 0.010, IRON, layer, (0, 0, 1), M)
    put(b, 'y-ring', M @ shift(0, 0.385, 0) @ sized(0.048), IRON, layer)


@thing('y-ring', IRON)
def _():
    """A ring about the z axis, 1 m to the middle of its bar."""
    return turn(market.torus(1.0, 0.20, 9, 3), 'x', 90)


@thing('y-hook', IRON)
def _():
    """A forged hook with its eye at the origin, its point turned out: 0.34 m."""
    bow = [(0, -0.05, 0), (0, -0.16, 0), (0.070, -0.235, 0), (0.070, -0.315, 0), (0.0, -0.345, 0), (-0.070, -0.305, 0), (-0.100, -0.215, 0)]
    return square.soft(geo(join(tube(bow, [0.019, 0.020, 0.026, 0.028, 0.029, 0.022, 0.005], 5), move(turn(market.torus(0.040, 0.013, 8, 3), 'x', 90), 0, -0.012, 0))))


# -- fastenings

@thing('y-nail', IRON)
def _():
    """A forged nail's head, standing on y = 0."""
    ring = [(0.0130 * math.sin(TAU * k / 5), 0.0, 0.0130 * math.cos(TAU * k / 5)) for k in range(5)]
    return poly(ring + [(0.55 * x, 0.0085, 0.55 * z) for x, _, z in ring], [[k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k] for k in range(5)] + [[5, 6, 7, 8, 9]])


@thing('y-pin', WORN)
def _():
    """A trenail's end standing out of a joint, cut off askew."""
    ring = [(0.017 * math.sin(TAU * k / 5), -0.004, 0.017 * math.cos(TAU * k / 5)) for k in range(5)]
    return poly(ring + [(x, 0.026 + 0.6 * x, z) for x, _, z in ring], [[k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k] for k in range(5)] + [[5, 6, 7, 8, 9]])


@thing('y-band', IRON)
def _():
    """A forged strap round a squared timber a metre each way."""
    return loft([[(x * q, y, z * q) for q, y in ((0.49, -0.5), (0.545, -0.5), (0.545, 0.5), (0.49, 0.5))] for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))], loop=True)


@thing('y-hoop', IRON)
def _():
    """A flat iron band round something 1 m in radius, 1 m high about y = 0."""
    return lathe([(1.024, -0.5), (1.024, 0.5), (0.985, 0.5)], 16)


def nails(b, spots, out, size=1.0, mat=IRON, layer='shell', M=None):
    """Nail heads (or, by what they are of, pegs) at spots, standing out one way."""
    turn_ = {'y': np.eye(4), 'z': rot('x', 90), '-z': rot('x', -90), 'x': rot('z', -90), '-x': rot('z', 90)}[out]
    for p in spots:
        q = shift(*p) @ turn_ @ sized(size)
        put(b, 'y-nail' if mat == IRON else 'y-pin', q if M is None else M @ q, mat, layer)


def wedge(b, M, w, h, L, mat=WORN, layer='shell'):
    put(b, 'y-wedge', M @ sized(w, h, L), mat, layer)


@thing('y-wedge', WORN)
def _():
    """A chock on y = 0, a metre each way: high at z = 0, nothing at z = 1."""
    return prism([(0, 0), (1, 0), (1, 0.10), (0.04, 1.0), (0, 0.95)], -0.5, 0.5, 'x', 0.02)


# -- what a day's work leaves

@thing('y-chip', MARBLE)
def _():
    """A flake off a chisel, a metre long, thin at its edges."""
    return tkit.to_bm(tkit.Geo(np.array([(-0.5, 0, -0.18), (0.10, 0, -0.42), (0.52, 0.03, 0.05), (0.08, 0, 0.40), (-0.42, 0.02, 0.22), (0.02, 0.26, -0.03), (-0.18, 0.20, 0.10)], dtype=float), np.array([0, 5, 1, 1, 5, 2, 2, 5, 3, 3, 6, 4, 4, 6, 0, 0, 6, 5, 5, 6, 3, 4, 0, 1, 4, 1, 3, 3, 1, 2]), np.full(10, 3)))


@thing('y-spall', MARBLE)
def _():
    """A bigger piece, broken on every side."""
    return flora.rough(ball(0.5, (0, 0.24, 0), 0, (1.0, 0.62, 0.8)), 0.34, 2.6, 5)


def chips(b, x, z, reach, count, mat=MARBLE, y=0.0, big=0.05, layer='shell', M=None, deep=None, clear=None):
    """Chips fallen round a spot, thickest at it."""
    for _ in range(round(count * 0.32)):
        a, d = TAU * b.r.random(), reach * b.r.random() ** 0.75
        px, pz = x + d * math.sin(a), z + (deep or reach) / reach * d * math.cos(a)
        if clear and clear(px, pz):
            continue
        s = big * (0.7, 0.9, 1.0, 1.3, 1.9)[int(5 * b.r.random())]
        px, pz = (round(px * 128) / 128, round(pz * 128) / 128) if M is None else (px, pz)
        T = place(px, y, pz, 45 * int(8 * b.r.random()), s)
        put(b, 'y-chip', T if M is None else M @ T, mat, layer)


@thing('y-curl', FRESH)
def _():
    """A shaving off a plane: a ribbon rolled up along x, its last turn open."""
    P = [((0.050 - 0.008 * k) * math.sin(1.15 * k), 0.052 - (0.050 - 0.008 * k) * math.cos(1.15 * k)) for k in range(6)]
    V = [(s * 0.016 + 0.004 * k, y, x) for k, (x, y) in enumerate(P) for s in (-1, 1)]
    F = [[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(5)]
    n = len(V)
    return poly(V + [(x, y + 0.002, z) for x, y, z in V], F + [[n + i for i in f[::-1]] for f in F])


def shavings(b, x, z, reach, count, y=0.0, layer='shell', deep=None, size=1.0):
    for _ in range(round(count * 0.55)):
        a, d = TAU * b.r.random(), reach * b.r.random() ** 0.7
        s = size * (0.75, 1.0, 1.4)[int(3 * b.r.random())]
        px, pz = round((x + d * math.sin(a)) * 64) / 64, round((z + (deep or reach) / reach * d * math.cos(a)) * 64) / 64
        put(b, 'y-curl', place(px, y, pz, 30 * int(12 * b.r.random()), s), FRESH, layer)


# -- lines on a face

@thing('y-line', 'stone-dark')
def _():
    """A cut or a chalk stroke on z = 0 from the origin up y, a metre long and a metre wide, thinner at its ends, standing 1 m off."""
    return poly([(-0.36, 0.0, 1), (0.36, 0.0, 1), (0.5, 0.5, 1), (0.36, 1.0, 1), (-0.36, 1.0, 1), (-0.5, 0.5, 1)], [[0, 1, 2, 3, 4, 5]])


def lines(b, M, strokes, wide=0.010, mat='stone-dark', layer='shell', proud=0.0025, size=1.0):
    """Strokes [((x, y), (x, y), ...)] on the face M's z looks out of."""
    for path in strokes:
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            ax, ay, bx, by = ax * size, ay * size, bx * size, by * size
            L = math.hypot(bx - ax, by - ay)
            put(b, 'y-line', M @ shift(ax, ay, 0) @ rot('z', math.degrees(math.atan2(ax - bx, by - ay))) @ sized(wide, L, proud), mat, layer)


def ring_of(r, n=14, x=0.0, y=0.0, a0=0.0, a1=360.0):
    return tuple((x + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), y + r * math.cos(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1))


# Marks a mason cuts for his wage, and what they are after hours: each about 1 m high round the origin.
MARKS = {
    'arrow': (((0, -0.5), (0, 0.5)), ((-0.32, 0.16), (0, 0.5), (0.32, 0.16))),
    'star': (((0, -0.5), (0, 0.5)), ((-0.43, -0.25), (0.43, 0.25)), ((-0.43, 0.25), (0.43, -0.25))),
    'trident': (((0, -0.5), (0, 0.5)), ((-0.32, 0.5), (-0.30, 0.10), (0, -0.05), (0.30, 0.10), (0.32, 0.5))),
    'hourglass': (((-0.3, -0.5), (0.3, 0.5), (-0.3, 0.5), (0.3, -0.5), (-0.3, -0.5)),),
    'pick': (((0, -0.5), (0, 0.5)), ((-0.36, 0.28), (0, 0.44), (0.36, 0.28)), ((-0.16, -0.30), (0.16, -0.30))),
}
RUNES = {
    'lift': (((0, -0.5), (0, 0.5)), ((-0.34, 0.14), (0, 0.5), (0.34, 0.14)), ((-0.34, -0.20), (0, 0.14), (0.34, -0.20)), ring_of(0.70, 9)),
    'bind': (((-0.22, -0.5), (-0.22, 0.5)), ((-0.22, 0.46), (0.24, 0.22), (-0.22, -0.02)), ((-0.22, -0.02), (0.26, -0.5))),
    'day': (((-0.3, -0.5), (-0.3, 0.5), (0.3, -0.5), (0.3, 0.5)),),
    'horn': (((0, -0.5), (0, 0.5)), ((0, 0.18), (0.32, 0.5)), ((0, -0.12), (0.32, 0.2))),
}


# -- tools: the handle's foot on y = 0, its head at the top, unless it says otherwise

TOOLS = {}


def tool(b, name, M, size=1.0, wood=None, layer='shell'):
    for mat, what, T in TOOLS[name]:
        put(b, what, np.array(M) @ sized(size) @ T, wood if wood and mat == WORN else mat, layer)


def haft(L, r=0.0165, x=0.0):
    return (WORN, 'y-pole', shift(x, 0, 0) @ sized(r, L, r))


@thing('y-shovel', IRON)
def _():
    """A shoveller's pan: broad, its sides turned up, a point worn off its edge."""
    rows = [(0.0, 0.055, 0.028), (0.05, 0.110, 0.012), (0.24, 0.130, 0.0), (0.335, 0.055, 0.012)]
    face = [[(w * u, y, z + 0.050 * abs(u) ** 2.4 + e) for u, e in ((-1, 0), (0, 0), (1, 0), (1, 0.005), (0, 0.005), (-1, 0.005))] for y, w, z in rows]
    return join(loft(face), tube([(0, 0.24, 0.004), (0, 0.33, 0.012), (0, 0.56, 0.036)], [0.008, 0.020, 0.021], 6))


@thing('y-grip', WORN)
def _():
    """The crutch at a spade's other end: a cross piece on its neck, 0.13 m across, its middle at the origin."""
    return join(turn(lathe([(0, -0.066), (0.017, -0.05), (0.017, 0.05), (0, 0.066)], 6), 'z', 90), lathe([(0.014, -0.060), (0.020, 0.0)], 6))


@thing('y-pick', IRON)
def _():
    """A pick's head across x: a point one side and a chisel edge the other, bowed, its eye at the origin."""
    path = [(-0.27, -0.052, 0.003, 0.003), (-0.12, -0.004, 0.016, 0.018), (0.0, 0.010, 0.024, 0.027), (0.12, -0.004, 0.016, 0.022), (0.25, -0.044, 0.0035, 0.030)]
    return loft([[(x, y + sy * h, sz * w) for sy, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for x, y, h, w in path])


@thing('y-axe', IRON)
def _():
    """An axe's head: its poll toward -x, a bearded edge toward +x, the eye at the origin."""
    side = [(-0.062, -0.028), (0.030, -0.030), (0.156, -0.088), (0.170, -0.020), (0.160, 0.056), (0.026, 0.028), (-0.062, 0.028)]
    thick = lambda x: 0.021 if x < 0.04 else 0.0012
    return loft([[(x, y, s * thick(x)) for x, y in side] for s in (-1, 1)])


@thing('y-sledge', IRON)
def _():
    return turn(lathe([(0, -0.085), (0.034, -0.085), (0.032, 0.0), (0.034, 0.085), (0, 0.085)], 8), 'z', 90)


@thing('y-hammer', IRON)
def _():
    """A mason's hammer: a square face toward -x, a pick's point drawn out toward +x."""
    return loft([[(x, y + sy * h, sz * h) for sy, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for x, y, h in ((-0.070, 0.0, 0.0185), (-0.030, 0.0, 0.0165), (0.030, 0.0, 0.0165), (0.118, -0.012, 0.0025))])


@thing('y-mallet', RED)
def _():
    """A stone-carver's mallet: a bell of beech beaten hollow round its middle by the chisels."""
    return lathe([(0, 0), (0.044, 0.0), (0.049, 0.060), (0.060, 0.118), (0.050, 0.142), (0, 0.142)], 9)


@thing('y-maul', WORN)
def _():
    """A joiner's mallet: a squared head across x."""
    return prism([(-0.080, -0.050), (0.080, -0.044), (0.080, 0.044), (-0.080, 0.050)], -0.034, 0.034, 'z')


@thing('y-chisel', IRON)
def _():
    """A cold chisel lying along x, its beaten head at nought and its edge at 0.21 m."""
    return loft([[(x, 0.0085 + y * h, z * w) for y, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for x, h, w in ((0.0, 0.0095, 0.0095), (0.016, 0.0072, 0.0072), (0.14, 0.0072, 0.0072), (0.210, 0.0008, 0.0150))])


@thing('y-claw', IRON)
def _():
    """A claw chisel: its teeth cut in a broad end."""
    return join(loft([[(x, 0.0085 + y * h, z * h) for y, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for x, h in ((0.0, 0.0095), (0.016, 0.0070), (0.16, 0.0070))]),
                prism([(0.155, -0.006), (0.180, -0.018), (0.212, -0.018), (0.196, -0.009), (0.212, 0.0), (0.196, 0.009), (0.212, 0.018), (0.180, 0.018), (0.155, 0.006)], 0.0045, 0.0125, 'y'))


@thing('y-square', IRON)
def _():
    """A mason's square lying flat: 0.36 m by 0.24 m, a stop along its short arm."""
    return prism([(0, 0), (0.36, 0), (0.36, 0.030), (0.030, 0.030), (0.030, 0.24), (0, 0.24)], 0, 0.006, 'y')


@thing('y-compass', IRON)
def _():
    """Dividers lying flat, open to a hand's breadth: two legs from a hinge, a quadrant across them."""
    legs = [prism([(s * x, z) for x, z in ((-0.008, 0.0), (0.010, 0.0), (0.079, 0.31), (0.066, 0.26))], 0.004, 0.012, 'y') for s in (-1, 1)]
    quad = prism([((0.13 + a) * math.sin(t), (0.13 + a) * math.cos(t)) for a, t in ((-0.004, -0.40), (-0.004, 0.0), (-0.004, 0.40), (0.005, 0.40), (0.005, 0.0), (0.005, -0.40))], 0.012, 0.015, 'y')
    return join(*legs, quad, lathe([(0.015, 0.002), (0.015, 0.018), (0, 0.020)], 7))


@thing('y-bob', 'stone-bronze')
def _():
    """A plumb bob hanging from the origin: a turned pear with a steel point."""
    return lathe([(0, 0), (0.008, -0.010), (0.025, -0.038), (0.026, -0.058), (0.008, -0.104), (0, -0.124)], 8)


@thing('y-trowel', IRON)
def _():
    """A bricklayer's trowel lying flat: a leaf of steel to +z and the cranked neck of its handle."""
    leaf = prism([(-0.052, 0.0), (0.052, 0.0), (0.056, 0.035), (0.0, 0.185), (-0.056, 0.035)], 0.0, 0.0028, 'y')
    return join(leaf, tube([(0, 0.004, 0.045), (0, 0.034, -0.026), (0, 0.036, -0.058)], 0.0065, 4))


@thing('y-knob', WORN)
def _():
    """A turned handle along -z from the origin: a palm long."""
    return turn(lathe([(0.0095, 0.0), (0.0165, 0.080), (0, 0.112)], 6), 'x', -90)


@thing('y-saw', IRON)
def _():
    """A hand saw's blade in the plane z = 0, from its handle at x = 0: 0.55 m, toothed."""
    teeth = [(0.05 + 0.48 * k / 10, -0.052 + 0.018 * k / 10 - (0.0140 if k % 2 else 0.0)) for k in range(11)]
    return prism([(0.0, 0.052), (0.0, -0.045), *teeth, (0.545, -0.030), (0.555, 0.010)], -0.0013, 0.0013, 'z')


@thing('y-sawgrip', WORN)
def _():
    """Its handle: a closed loop of beech."""
    return move(turn(loft([[(q * math.sin(a) * 0.82, y, q * math.cos(a)) for q, y in ((0.068, -0.010), (0.068, 0.010), (0.038, 0.010), (0.038, -0.010))] for a in (TAU * k / 7 for k in range(7))], loop=True), 'x', 90), -0.045, 0, 0)


@thing('y-cheekbar', WORN)
def _():
    """The upright end of a frame saw, 0.56 m, its horns turned out, about its middle."""
    return loft([[(x + sx * 0.013, y, sz * 0.010) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y in ((0.030, -0.28), (0.0, -0.14), (0.0, 0.12), (0.040, 0.28))])


@thing('y-toothed', IRON)
def _():
    """A frame saw's blade, 0.80 m along x about its middle, toothed below."""
    return prism([(-0.40, 0.016), *[(-0.39 + 0.78 * k / 12, -0.012 - (0.014 if k % 2 else 0)) for k in range(13)], (0.40, 0.016)], -0.0012, 0.0012, 'z')


@thing('y-plane', WORN)
def _():
    """A jack plane's stock lying along x: 0.42 m, its throat open, a horn before it and a tote behind."""
    side = [(-0.21, 0.0), (0.21, 0.0), (0.21, 0.062), (0.080, 0.062), (0.052, 0.026), (0.034, 0.026), (0.004, 0.062), (-0.21, 0.062)]
    tote = [(-0.165, 0.060), (-0.075, 0.060), (-0.094, 0.120), (-0.080, 0.146), (-0.112, 0.156), (-0.136, 0.130)]
    return join(prism(side, -0.031, 0.031, 'z'), prism(tote, -0.011, 0.011, 'z'), tube([(0.150, 0.058, 0), (0.160, 0.104, 0), (0.188, 0.110, 0)], [0.013, 0.013, 0.007], 5))


@thing('y-iron', IRON)
def _():
    """The plane's iron, leaning in its throat."""
    return move(turn(block(-0.0022, 0.0022, -0.05, 0.10, -0.022, 0.022, bevel=0), 'z', 40), 0.020, 0.055, 0)


@thing('y-crow', IRON)
def _():
    """A crowbar standing, 1.25 m: a chisel foot turned out and a point."""
    return tube([(0.085, 0.0, 0), (0.020, 0.070, 0), (0.0, 0.180, 0), (0.0, 1.16, 0), (0.0, 1.25, 0)], [0.005, 0.015, 0.0155, 0.015, 0.003], 5)


@thing('y-hoe', IRON)
def _():
    """A lime hoe's blade at a haft's end: a swan's neck and a broad plate."""
    return join(tube([(0, -0.06, 0), (0, 0.075, 0.03), (0, 0.030, 0.105)], [0.021, 0.012, 0.010], 5), loft([[(0.115 * u, y, z + e) for u, e in ((-1, 0), (1, 0), (1, 0.005), (-1, 0.005))] for y, z in ((0.045, 0.100), (-0.115, 0.098))]))


@thing('y-besom', 'stone-straw')
def _():
    """A bundle of birch twigs a haft stands in, 0.42 m, wider at the foot."""
    ring = lambda y, a, c: [((a if k % 2 else c) * math.sin(TAU * k / 12), y + (0.03 if k % 2 and y < 0.1 else 0), 0.8 * (a if k % 2 else c) * math.cos(TAU * k / 12)) for k in range(12)]
    return loft([ring(0.0, 0.092, 0.050), ring(0.31, 0.034, 0.022), ring(0.42, 0.028, 0.022)])


TOOLS.update({
    'shovel': [haft(1.10), (IRON, 'y-shovel', shift(0, 1.60, 0) @ rot('z', 180)), (WORN, 'y-grip', rot('z', 180))],
    'pick': [haft(0.94, 0.019), (IRON, 'y-pick', shift(0, 0.905, 0))],
    'axe': [haft(0.72, 0.0155), (IRON, 'y-axe', shift(0, 0.68, 0))],
    'sledge': [haft(0.80, 0.017), (IRON, 'y-sledge', shift(0, 0.77, 0))],
    'hammer': [haft(0.33, 0.0125), (IRON, 'y-hammer', shift(0, 0.315, 0))],
    'mallet': [(WORN, 'y-pole', sized(0.0135, 0.16, 0.0135)), (RED, 'y-mallet', shift(0, 0.13, 0))],
    'maul': [haft(0.30, 0.0135), (WORN, 'y-maul', shift(0, 0.28, 0))],
    'hoe': [haft(1.45, 0.016), (IRON, 'y-hoe', shift(0, 1.45, 0))],
    'broom': [(WORN, 'y-pole', shift(0, 0.30, 0) @ sized(0.0135, 1.05, 0.0135)), ('stone-straw', 'y-besom', np.eye(4))],
    'trowel': [(IRON, 'y-trowel', np.eye(4)), (WORN, 'y-knob', shift(0, 0.036, -0.050))],
    'saw': [(IRON, 'y-saw', np.eye(4)), (WORN, 'y-sawgrip', shift(-0.01, 0.0, 0))],
    'plane': [(WORN, 'y-plane', np.eye(4)), (IRON, 'y-iron', np.eye(4)), (RED, 'y-iron', shift(0.012, -0.006, 0) @ sized(1, 0.9, 0.86))],
    'paring': [(IRON, 'y-chisel', shift(0.0, 0, 0)), (WORN, 'y-knob', shift(0.010, 0.0085, 0) @ rot('y', 90) @ sized(1.05))],
    'framesaw': [(RED, 'y-cheekbar', shift(-0.40, 0, 0) @ rot('y', 180)), (RED, 'y-cheekbar', shift(0.40, 0, 0)), (WORN, 'y-pole', shift(-0.40, 0.02, 0) @ rot('z', -90) @ sized(0.0115, 0.80, 0.0115)), (IRON, 'y-toothed', shift(0, -0.245, 0)),
                 (ROPE, 'y-rope', shift(-0.36, 0.262, 0) @ rot('z', -90) @ sized(0.0062, 0.36, 0.0062)), (ROPE, 'y-rope', shift(0.0, 0.262, 0) @ rot('z', -90) @ sized(0.0062, 0.36, 0.0062)), (WORN, 'y-rod', shift(0, 0.275, 0.004) @ rot('z', 176) @ sized(0.007, 0.27, 0.004))],
})


# -- pails, tubs, jugs

@thing('y-jug', 'stone-clay')
def _():
    """A pitcher 0.3 m high: a foot, a belly, a lip drawn out over +z, a handle behind."""
    body = lathe([(0.052, 0.0), (0.092, 0.092), (0.092, 0.142), (0.037, 0.236), (0.052, 0.288), (0.028, 0.236), (0, 0.225)], 9)
    for v in body.verts:
        if v.co.y > 0.28 and v.co.z > 0.02:
            v.co.z *= 1.45
    return square.soft(geo(join(body, tube([(0, 0.262, -0.040), (0, 0.300, -0.082), (0, 0.150, -0.092)], 0.011, 4))))




@thing('y-tub', WORN)
def _():
    """Fourteen staves round, 1 m in radius and 1 m high, no two of one height, a hand's daylight between none of them."""
    r, h, out = tkit.rng('tub'), math.pi / 14 * 0.985, []
    for k in range(14):
        a, tall = TAU * k / 14, 1.0 + 0.05 * (r.random() - 0.5) + (0.06 if k in (3, 9) else 0.0)
        p = lambda q, e, y: (q * math.sin(a + e), y, q * math.cos(a + e))
        out.append(([p(1.0, -h, 0), p(1.0, h, 0), p(1.0, h, tall), p(1.0, -h, tall), p(0.925, h, tall), p(0.925, -h, tall), p(0.925, h, 0.1), p(0.925, -h, 0.1)], [[0, 1, 2, 3], [3, 2, 4, 5], [5, 4, 6, 7], [2, 1, 6, 4], [0, 3, 5, 7]]))
    return poly([v for V, _ in out for v in V], [[8 * n + i for i in f] for n, (_, F) in enumerate(out) for f in F])


@thing('y-floor', DARK)
def _():
    return lathe([(0.95, 0.06), (0.95, 0.13), (0, 0.13)], 9)


@thing('y-surface', 'stone-plaster')
def _():
    """What fills a tub 1 m in radius: lime, drawn into ridges by the hoe and risen at the wall."""
    r = lambda x, z: 0.045 * math.sin(6.0 * x + 2.2 * z) + 0.05 * (x * x + z * z) ** 2
    rings = [[(q * math.sin(TAU * k / 10), r(q * math.sin(TAU * k / 10), q * math.cos(TAU * k / 10)), q * math.cos(TAU * k / 10)) for k in range(10)] for q in (0.97, 0.62, 0.25)]
    return loft([[(x, -0.12, z) for x, y, z in rings[0]], *rings])


@thing('y-bail', IRON)
def _():
    """A pail's handle fallen to one side, for a mouth 1 m in radius."""
    return tube([(1.03 * math.cos(a), 0.02 + 0.30 * math.sin(a), 0.98 * math.sin(a)) for a in np.linspace(0, math.pi, 8)], 0.036, 3)


def tub(b, M, r, h, full=None, fill=0.72, wood=(WORN, GREY), hoops=(0.16, 0.74), bail=False, flare=1.0, layer='shell'):
    """Fourteen staves in two hoops, r to its outside, a floor in it and what it holds. flare: how much wider at the mouth than r."""
    wide = (1 + flare) / 2
    put(b, 'y-tub', M @ rot('y', 360 * b.r.random()) @ sized(r * wide, h, r * wide), wood[0], layer)
    put(b, 'y-floor', M @ sized(r * wide, h, r * wide), DARK, layer)
    for y in hoops:
        q = r * wide + 0.002
        put(b, 'y-hoop', M @ shift(0, h * y, 0) @ sized(q, 0.030 if r > 0.25 else 0.020, q), IRON, layer)
    top = r * wide
    if full:
        put(b, 'y-surface', M @ shift(0, h * fill, 0) @ rot('y', 360 * b.r.random()) @ sized(top * 0.96, 0.5 * r, top * 0.96), full, layer)
    if bail:
        put(b, 'y-bail', M @ shift(0, h * 0.98, 0) @ rot('y', 360 * b.r.random()) @ sized(r * wide), IRON, layer)


@thing('y-canvas', 'stone-cloth-cream')
def _():
    """A cloth over an edge at the origin: half of it down the front, creased, its hem uneven; 0.6 m wide."""
    def f(u, v):
        d = max(0.0, v - 0.30) / 0.70
        a = 15.0 * u + 1.3 * math.sin(4.7 * u + 0.6) + 0.5 * d
        return ((u - 0.5) * 0.60 * (1 - 0.16 * d) + 0.018 * d * math.cos(a), (0.012 + 0.006 * math.sin(a)) * (d == 0) - (0.46 + 0.05 * math.sin(4.4 * u + 0.4)) * d, (-0.20 * (1 - v / 0.30) if d == 0 else 0.018) + (0.005 + 0.044 * d ** 0.7) * (math.sin(a) + 0.35 * math.sin(2.3 * a + 1)))
    return square.soft(market.sheet(f, 9, 3, 0.006))


@thing('y-shroom', 'lit-cyan')
def _():
    """A mushroom a hand high, lit through from its gills to its foot."""
    g = lathe([(0.016, 0), (0.0095, 0.045), (0.012, 0.082), (0.056, 0.070), (0.050, 0.096), (0.026, 0.118), (0, 0.124)], 8)
    return square.soft(geo(g))


def mushrooms(b, spots, y=0.0, mats=('c', 'm', 'v')):
    for k, (x, z, s) in enumerate(spots):
        put(b, 'y-shroom', place(x, y, z, 45 * k) @ rot('z', 8 * math.sin(5 * k + x)) @ sized(s * (0.8 + 0.4 * b.r.random()), s, s), {'c': 'lit-cyan', 'm': 'lit-magenta', 'v': 'lit-violet'}[mats[k % len(mats)]], 'night')


@thing('y-phial', 'lit-phial-cyan')
def _():
    """A phial 0.13 m high: a round belly, a neck, a lip."""
    return square.soft(geo(lathe([(0.026, 0), (0.042, 0.022), (0.038, 0.050), (0.013, 0.074), (0.012, 0.104), (0.018, 0.112), (0, 0.114)], 9)))


def phial(b, M, mat):
    """One on a shelf, a stub of wood in its neck."""
    put(b, 'y-phial', M, mat, 'night')
    put(b, 'y-pin', M @ shift(0, 0.112, 0) @ sized(0.62, 0.9, 0.62), WORN, 'night')
