# What the builders' yard has in: dressed blocks on bearers, drums for a shaft, sand and lime, boards in stick; the brazier; and the banker the
# mason cuts at. Each in its own frame, front toward +z; districts/west.py places them.
import math

import bmesh
import numpy as np
from mathutils import Vector

import flora
import props
import tkit
from polish import fronts, square, trades
from polish.market import Lay, thing
from polish.west import yard_kit as kit
from polish.west.yard_kit import DARK, GREY, MARBLE, MARKS, RED, RUNES, STONE, WORN, board, hewn, lines, pole, poly, put, ring_of, rod, rope, run, sized, tool
from polish.west.yard_lodge import tooled
from tkit import TAU, ball, block, geo, lathe, loft, move, place, prism, rot, shift


# -- blocks

def knocked(g, breaks):
    """A block, in a metre each way on y = 0, with corners and stretches of its edges broken off: breaks are [(a point it goes through, the way it faces)]."""
    bm = tkit.to_bm(g)
    for at, way in breaks:
        got = bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=at, plane_no=Vector(way).normalized(), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in got['geom_cut'] if isinstance(e, bmesh.types.BMEdge)], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return square.creased(geo(bm), 8)                                     # stone breaks sharp


# Two ways a dressed block has been handled: each corner that is gone is two breaks that do not quite agree. (x, z -0.5 to 0.5, y 0 to 1; the front is +z.)
BREAKS = (
    [((0.462, 0.95, 0.470), (0.9, 1.0, 0.7)), ((0.482, 0.90, 0.478), (1.0, 0.25, 0.9)), ((-0.484, 0.04, 0.478), (-1.0, -0.7, 0.8)), ((-0.455, 0.965, 0.484), (-0.25, 1.0, 0.8))],
    [((-0.462, 0.94, 0.470), (-0.8, 1.0, 0.8)), ((-0.480, 0.88, 0.484), (-1.0, 0.2, 0.7)), ((0.486, 0.97, 0.484), (0.5, 0.9, 0.9)), ((0.46, 0.95, -0.45), (0.8, 0.9, -0.9))],
)
for k_ in range(2):
    thing('y-ashlar-%d' % k_, STONE)(lambda k_=k_: knocked(tooled(0.87, 0.55, 1.0, 11), BREAKS[k_]))


@thing('y-lewis', 'stone-dark')
def _():
    """The slot an iron is let into to lift a stone by, looking up out of y = 0."""
    return poly([(-0.055, 0.0015, 0.014), (0.055, 0.0015, 0.014), (0.055, 0.0015, -0.014), (-0.055, 0.0015, -0.014)], [[0, 1, 2, 3]])


def blocks():
    m = tkit.Model('stock-blocks')
    b = Lay(m, 'blocks')
    r = b.r
    at = []
    for j, n in enumerate((4, 3, 1)):
        for k in range(n):
            x, w, d = -1.35 + 0.92 * k + 0.4 * j + 0.05 * r.random(), 0.84 + 0.05 * r.random(), 0.95 + 0.10 * r.random()
            M = place(x, 0.125 + 0.562 * j, 0.06 * (r.random() - 0.5), 5 * (r.random() - 0.5))
            put(b, 'y-ashlar-%d' % ((k + j) % 2), M @ sized(w, 0.55, d), STONE)
            at.append((M, w, d, 0))
    for M, w, d, back in at[6:7] + at[3:4]:                              # lewis holes where a top shows, a line struck through each
        T = M @ shift(0, 0.5505, 0)
        put(b, 'y-lewis', T)
        lines(b, T @ rot('x', -90), [((-w * 0.42, 0), (-0.09, 0)), ((0.09, 0), (w * 0.42, 0))], 0.005, 'stone-petal-red', proud=0.001)
    marks = list(MARKS)
    for k, (M, w, d, back) in enumerate(at):                             # whose it is and where it goes
        F = M @ rot('y', back) @ shift(-w * 0.30 + 0.12 * (k % 3), 0.36 - 0.12 * (k % 2), d / 2 - 0.010)
        q = 0.115 + 0.03 * (k % 2)
        lines(b, F @ shift(-0.003, 0.004, 0), MARKS[marks[k % 5]], 0.011, 'stone-wood-grey', size=q, proud=0.0135)      # cut a finger's nail deep: a thin shade under its edge, and the fresh stone
        lines(b, F, MARKS[marks[k % 5]], 0.010, MARBLE, size=q, proud=0.0143)
    for z in (-0.3, 0.3):
        hewn(b, (-1.92, 0.055, z), (1.95, 0.055, z), 0.15, 0.13, GREY, (0, 1, 0))
    for j, (y, x0, x1) in enumerate(((0.69, -1.6, 1.7), (1.252, -0.75, 0.8))):                   # laths and straw between, so that no edge bears
        for z in (-0.28, 0.26):
            board(b, (x0, y - 0.004, z), (x1, y - 0.002, z), 0.075, 0.014, WORN)
        for _ in range(5):
            b.put('straw', x0 + (x1 - x0) * r.random(), y - 0.012, 0.36 + 0.14 * r.random(), None, 0.8 + 0.5 * r.random(), None, 'shell')
    for _ in range(6):
        b.put('straw', -1.9 + 3.8 * r.random(), 0.0, 0.62 + 0.35 * r.random(), None, 1.1 + 0.6 * r.random(), None, 'shell')
    # one drawn out of the stack on rollers, a bar under it, a wedge where it was left
    O = place(1.9, 0, 1.15, 28)
    for z in (-0.17, 0.17):
        pole(b, (-0.52, 0.062, z), (0.52, 0.062, z), 0.062, WORN, M=O)
    put(b, 'y-ashlar-1', O @ shift(0, 0.122, 0) @ sized(0.80, 0.50, 0.60))
    put(b, 'y-lewis', O @ shift(0, 0.6225, 0))
    lines(b, O @ shift(-0.164, 0.385, 0.292), MARKS['pick'], 0.012, 'stone-wood-grey', size=0.17, proud=0.0100)
    lines(b, O @ shift(-0.16, 0.38, 0.292), MARKS['pick'], 0.011, MARBLE, size=0.17, proud=0.0108)
    put(b, 'y-crow', O @ shift(0.30, 0.105, 0.36) @ rot('y', 90) @ rot('z', -52))
    kit.wedge(b, O @ shift(-0.30, 0.0, 0.36) @ rot('y', 180), 0.12, 0.09, 0.20, RED)
    tool(b, 'mallet', O @ shift(0.12, 0.675, 0.06) @ rot('y', 40) @ rot('z', 90))
    put(b, 'y-square', O @ shift(-0.30, 0.6235, -0.16) @ rot('y', 8))
    tool(b, 'sledge', shift(-2.06, 0.0, 0.52) @ rot('z', -10) @ rot('x', -7) @ rot('y', 70))
    kit.chips(b, 1.7, 1.45, 0.75, 34, MARBLE, big=0.055, deep=0.4)
    kit.chips(b, -0.2, 0.78, 1.8, 40, MARBLE, big=0.050, deep=0.22)
    rope(b, [(-0.98, 1.28, 0.06), (-0.80, 1.27, 0.40), (-0.70, 1.26, 0.52), (-0.66, 0.95, 0.60), (-0.62, 0.55, 0.60)], 0.013)
    put(b, 'y-coil', shift(-1.12, 1.245, 0.08) @ sized(0.80))
    # after hours: the marks answer a carrying-rune, and what likes the damp comes up between
    for k, key, s in ((1, 'bind', 0.17), (5, 'lift', 0.20), (7, 'horn', 0.18), (2, 'day', 0.14)):
        M, w, d, back = at[k]
        lines(b, M @ rot('y', back) @ shift(0.10, 0.26, d / 2 - 0.010), RUNES[key], 0.014, 'lit-cyan' if k != 7 else 'lit-violet', 'night', 0.018, s)
    kit.mushrooms(b, ((-1.92, 0.42, 1.9), (-1.80, 0.56, 1.2), (0.28, 0.60, 1.4), (1.28, 0.84, 1.5)), 0.0, ('c', 'c', 'v', 'm', 'm', 'c'))
    kit.mushrooms(b, ((0.62, 0.30, 0.8), (0.70, 0.38, 0.55), (-0.46, 0.44, 0.7)), 1.24, ('v', 'c'))
    kit.done(b)
    return m


# -- drums

@thing('y-drum', STONE)
def _():
    """A plain drum 1 m across and 0.8 m high: a dressed band at either edge, the middle from the point; its bed hollowed inside a true rim."""
    return lathe([(0, 0), (0.499, 0), (0.499, 0.062), (0.510, 0.078), (0.510, 0.722), (0.499, 0.738), (0.499, 0.8), (0.375, 0.8), (0.36, 0.786), (0, 0.786)], 22)


@thing('y-fluted', STONE)
def _():
    """The bottom drum of a shaft: twenty flutes run down to a band."""
    ring = lambda y, q, deep: [((q - deep * f) * math.sin(TAU * (k + u) / 20), y, (q - deep * f) * math.cos(TAU * (k + u) / 20)) for k in range(20) for u, f in ((0.0, 0), (0.16, 0), (0.58, 1.0))]
    return loft([ring(y, q, d) for y, q, d in ((0.0, 0.498, 0), (0.105, 0.498, 0), (0.165, 0.498, 0.036), (0.8, 0.492, 0.036))])


def drums():
    m = tkit.Model('stock-drums')
    b = Lay(m, 'drums')
    side = shift(0.55, 0.51, -1.15) @ rot('z', 90) @ shift(0, -0.4, 0)
    out = shift(2.35, 0.51, -0.6) @ rot('y', 24) @ rot('x', 90) @ shift(0, -0.4, 0)
    put(b, 'y-drum', shift(0, 0, 0))
    put(b, 'y-drum', place(0.05, 0.806, 0.02, 40))
    put(b, 'y-drum', side)
    put(b, 'y-drum', out)
    put(b, 'y-fluted', place(1.25, 0, 0.25, 4))
    for T in (place(0.05, 0.806, 0.02, 40), out @ shift(0, 0.0, 0)):     # the bosses it is lifted by, left on till it is up
        for a in range(4):
            put(b, 'y-boss', T @ rot('y', 90 * a + 20) @ shift(0, 0.40, 0.505))
    for T, y in ((place(1.25, 0, 0.25, 4), 0.801), (out, 0.801)):
        lines(b, T @ shift(0, y, 0) @ rot('x', -90), [((-0.48, 0), (-0.378, 0)), ((0, 0.378), (0, 0.48))], 0.007, 'stone-petal-red', proud=0.001)
    hub = place(1.25, 0.72, 0.25)                                        # the fluted one's pin: a plug of oak with bronze in it
    m.add(DARK, geo(block(-0.045, 0.045, 0, 0.066, -0.045, 0.045, bevel=0)).xf(hub))
    rod(b, (1.25, 0.78, 0.25), (1.25, 0.857, 0.25), 0.018)
    for M, d in ((shift(0.55, 0, -1.15), 0.40), (place(2.35, 0, -0.6, 114), 0.40)):               # chocked either side
        for s in (-1, 1):
            for x in (-0.24, 0.24):
                kit.wedge(b, M @ shift(x, 0, s * d) @ rot('y', 0 if s < 0 else 180) @ shift(0, 0, -0.02) @ rot('y', 180) @ shift(0, 0, -0.16), 0.11, 0.13, 0.24, WORN)
    # the pattern of a shaft's flute, a line and its reel, a claw left on the bed it was cleaning
    ringed = lambda q: [(q * math.sin(math.radians(a)), q * math.cos(math.radians(a))) for a in range(0, 95, 15)]
    m.add(WORN, geo(prism(ringed(0.50) + ringed(0.36)[::-1], 0, 0.010, 'y')).xf(place(1.25, 0.80, 0.25, 130)))
    put(b, 'y-claw', place(1.05, 0.80, 0.42, -30))
    tool(b, 'mallet', place(1.42, 0.853, 0.02, 100) @ rot('z', 90))
    put(b, 'y-compass', place(1.36, 0.80, 0.52, 75) @ sized(0.9))
    put(b, 'y-crow', shift(-0.66, 0.0, 0.30) @ rot('z', -13) @ rot('y', 180))
    kit.chips(b, 1.35, 0.95, 0.75, 46, MARBLE, big=0.05, deep=0.35)
    kit.chips(b, 0.2, 0.70, 0.7, 16, MARBLE, big=0.05, deep=0.2)
    for _ in range(6):
        b.put('straw', -0.4 + 3.0 * b.r.random(), 0.0, -0.35 + 0.3 * b.r.random(), None, 1.2 + 0.5 * b.r.random(), None, 'shell')
    lines(b, shift(0, 0.42, 0) @ rot('y', 12) @ shift(0, 0, 0.511), MARKS['trident'], 0.013, size=0.17, proud=0.005)
    # after hours
    lines(b, shift(0, 1.20, 0.02) @ rot('y', 22) @ shift(0.05, 0, 0.512), RUNES['bind'], 0.016, 'lit-violet', 'night', 0.007, 0.26)
    for k, key in enumerate(('day', 'horn', 'bind', 'star', 'horn')):
        lines(b, out @ shift(0, 0.801, 0) @ rot('x', -90) @ rot('z', 72 * k) @ shift(0, 0.24, 0), {**MARKS, **RUNES}[key], 0.012, 'lit-cyan', 'night', 0.006, 0.12)
    kit.mushrooms(b, ((0.52, 0.42, 1.8), (0.64, 0.52, 1.2), (0.44, 0.54, 0.8), (1.86, -0.02, 1.3), (1.94, 0.10, 0.9), (-0.52, 0.22, 1.1)), 0.0, ('c', 'm', 'c', 'v'))
    kit.done(b)
    return m


@thing('y-boss', STONE)
def _():
    """A lifting boss: a rough knob standing 11 cm out of a drum's side."""
    return flora.rough(loft([[(x * w, y * h, z) for x, y in ((-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6))] for z, w, h in ((-0.03, 0.085, 0.105), (0.05, 0.078, 0.095), (0.108, 0.052, 0.064))]), 0.012, 14.0, 3)


# -- sand and lime

SAND = 'stone-sand'


def heap_height(x, z):
    """The heap: a cone at the slope sand lies at, slid on its near side where it is dug, trodden at the foot."""
    q = math.hypot(x, z * 1.04)
    n = trades.rough(1.7 * x, 0.4, 1.7 * z)
    y = 0.95 * max(0.0, 1.0 - q / 1.46) ** 0.92 * (1 + 0.10 * n)
    y = min(y, 0.80 + 0.03 * n)
    dug = math.exp(-(((x - 0.36) / 0.34) ** 2 + ((z - 0.78) / 0.30) ** 2))
    return max(0.0, y - 0.20 * dug + 0.035 * math.exp(-(((x - 0.36) / 0.5) ** 2 + ((z - 1.22) / 0.14) ** 2)))


def heap():
    rings = []
    for f in (1.09, 1.0, 0.84, 0.62, 0.40, 0.20, 0.05):          # its foot runs out thin: nothing of it stands up steep
        ring = []
        for k in range(26):
            a = TAU * k / 26
            q = 1.42 * f * (1 + 0.15 * trades.rough(2.1 * math.sin(a), 2.0, 2.1 * math.cos(a)))
            x, z = q * math.sin(a), q * math.cos(a)
            ring.append((x, -0.02 if f > 1.0 else min(heap_height(x, z), 0.028) if f == 1.0 else heap_height(x, z) + 0.004, z))
        rings.append(ring)
    return loft(rings)


def sand():
    m = tkit.Model('stock-sand')
    b = Lay(m, 'sand')
    r = b.r
    m.add(SAND, heap())
    tool(b, 'shovel', shift(0.42, heap_height(0.42, 0.60) - 0.16, 0.58) @ rot('y', 28) @ rot('x', 196) @ shift(0, -1.60, 0))
    for _ in range(16):                                                # what rolled off it, and pebbles sieved out of it
        a, q = TAU * r.random(), 1.30 + 0.28 * r.random()
        s = 0.035 + 0.045 * r.random() ** 2
        put(b, 'y-spall', place(q * math.sin(a), 0, q * math.cos(a), 360 * r.random(), s), STONE)
    # the lime: slaked in a wide tub, its hoe standing in it, white over the edge and down the staves
    T = shift(-1.9, 0, 0.9)
    kit.tub(b, T, 0.66, 0.50, 'stone-plaster', 0.80, (WORN, GREY, WORN), (0.14, 0.76), flare=1.07)
    tool(b, 'hoe', T @ shift(0.16, 0.485, -0.06) @ rot('y', 160) @ rot('x', 154) @ shift(0, -1.45, 0))
    for k in range(4):
        a, L = TAU * (int(14 * r.random()) + 0.1) / 14, 0.12 + 0.20 * r.random()
        run(b, 'y-line', (0, 0, 0), (0, -L, 0), 0.028 + 0.02 * r.random(), 0.006, 'stone-plaster', 'shell', (0, 0, 1), T @ rot('y', math.degrees(a)) @ shift(0, 0.49, 0.686))
    kit.tub(b, place(-1.02, 0, 1.46, 60), 0.145, 0.24, None, 0.5, (GREY, WORN), flare=1.15, bail=True)
    board(b, (-2.45, 0.02, 1.92), (-1.25, 0.02, 1.86), 0.20, 0.034, GREY)
    # after hours
    kit.mushrooms(b, ((-2.62, 0.62, 1.5), (-2.70, 0.78, 1.0), (-1.45, -0.62, 1.5), (1.60, 0.58, 1.2), (1.66, 0.38, 0.8)), 0.0, ('c', 'v', 'm', 'c'))
    lines(b, T @ rot('y', 14) @ shift(0, 0.25, 0.690), RUNES['day'], 0.014, 'lit-cyan', 'night', 0.008, 0.16)
    kit.done(b)
    return m


# -- boards in stick

def timber_stack():
    m = tkit.Model('stock-boards')
    b = Lay(m, 'boards')
    r = b.r
    for x in (-1.3, 0.0, 1.3):
        hewn(b, (x, 0.055, -0.60), (x + 0.03, 0.055, 0.60), 0.17, 0.13, GREY, (0, 1, 0))
        for j in range(6):
            run(b, 'plank', (x + 0.03 * (r.random() - 0.5), 0.183 + 0.085 * j, -0.58), (x + 0.03 * (r.random() - 0.5), 0.183 + 0.085 * j, 0.57), 0.045, 0.034, WORN, 'shell', (0, 1, 0))
    for j in range(7):
        n = 4 if j < 6 else 2
        z = -0.55
        for k in range(n):
            w = 0.215 + 0.055 * r.random()
            zc, y, yaw = z + w / 2, 0.141 + 0.085 * j, 0.8 * (r.random() - 0.5)
            z += w + 0.012 + 0.02 * r.random()
            mat = (WORN, WORN, GREY, WORN)[int(4 * r.random())] if j < 6 else WORN
            a, c = -1.70 + 0.14 * r.random(), 1.70 - 0.16 * r.random()
            Q = shift(0, y, zc) @ rot('y', yaw)
            board(b, (a, 0, 0), (c, 0, 0), w, 0.050, mat, M=Q)
    top = 0.168 + 0.51
    tool(b, 'saw', place(-0.55, top + 0.022, 0.42, 9) @ rot('x', 90) @ shift(0, 0, -0.012))
    kit.shavings(b, -0.1, 0.34, 0.30, 5, top, deep=0.10)
    tool(b, 'axe', shift(-1.02, 0.0, 0.92) @ rot('x', -24) @ rot('y', 90))
    # its far end under a cloth against the rain, held by two stones
    put(b, 'y-canvas', shift(1.14, 0.690, 0.565) @ sized(1.9, 1.0, 1.9), 'stone-cloth-ochre')
    for x, z in ((0.92, 0.36), (1.40, 0.42)):
        put(b, 'y-spall', place(x, 0.700, z, 50 * x, (0.20, 0.17, 0.17)), STONE)
    # sawn on the spot: what was cut off
    for k in range(4):
        run(b, 'post', (-1.62 + 0.23 * k, 0.026, 0.84 + 0.10 * (k % 2)), (-1.50 + 0.25 * k, 0.026, 1.02 - 0.12 * (k % 2)), 0.09, 0.050, (WORN, GREY)[k % 2], 'shell', (0, 1, 0))
    # after hours: shelves of lit fungus out of the damp end, and at its foot
    for k in range(6):
        j, u = int(6 * r.random()), -1.45 + 1.9 * r.random()
        put(b, 'y-shelf', place(u, 0.15 + 0.085 * j, 0.555, 25 * (r.random() - 0.5)) @ sized(0.055 + 0.055 * r.random()), 'lit-cyan', 'night')
    for k in range(3):
        put(b, 'y-shelf', place(-1.685, 0.17 + 0.11 * k, -0.40 + 0.21 * k, -90 + 20 * (r.random() - 0.5)) @ sized(0.05 + 0.05 * r.random()), 'lit-cyan', 'night')
    kit.mushrooms(b, ((-1.86, 0.30, 1.7), (-1.94, 0.16, 1.1), (1.86, 0.46, 1.3), (1.90, 0.32, 0.8)), 0.0, ('m', 'c', 'c', 'v'))
    kit.done(b)
    return m


@thing('y-shelf', 'lit-cyan')
def _():
    """A bracket of fungus growing out of a face at z = 0, a metre out: a half round, thick at its root, its rim turned down."""
    return loft([[(q * math.cos(a), y, q * math.sin(a) * 0.86 - 0.05) for a in np.linspace(0, math.pi, 6)] for q, y in ((0.10, -0.20), (1.0, -0.08), (0.92, 0.09), (0.30, 0.28))])


def stock():
    """All of it, by the names districts/west.py places them by."""
    return {'blocks': blocks(), 'drums': drums(), 'sand': sand(), 'boards': timber_stack()}


@thing('y-bowl', 'stone-sooty')
def _():
    """A brazier's bowl, 0.68 m across its rim, black with use in and out: its middle over the origin."""
    return lathe([(0, 1.08), (0.11, 1.088), (0.20, 1.115), (0.265, 1.175), (0.30, 1.25), (0.325, 1.345), (0.316, 1.362), (0.285, 1.27), (0, 1.17)], 20)


@thing('y-brim', 'stone-copper')
def _():
    """The bowl's rolled rim, where hands and the wind keep the copper bare."""
    return lathe([(0.322, 1.338), (0.342, 1.349), (0.345, 1.362), (0.332, 1.374), (0.313, 1.362)], 20)


def fire():
    """The yard's brazier: a copper bowl on three iron legs with a ring to tie them, ash and charred ends in it by day, coals and a fire after hours."""
    m = tkit.Model('brazier')
    b = Lay(m, 'brazier')
    put(b, 'y-bowl', np.eye(4))
    put(b, 'y-brim', np.eye(4))
    for k in range(3):
        T = rot('y', 62 + 120 * k)
        for p, q, w in (((0, 0.0, 0.315), (0, 0.05, 0.285), 0.024), ((0, 0.04, 0.288), (0, 1.16, 0.205), 0.0155)):
            rod(b, p, q, w, M=T)
        put(b, 'y-ring', T @ rot('y', 60) @ shift(0, 1.265, 0.325) @ sized(0.042))
    put(b, 'y-hoop', shift(0, 0.52, 0) @ sized(0.238, 0.030, 0.238))
    put(b, 'y-surface', shift(0, 1.285, 0) @ sized(0.290, 0.30, 0.290), 'stone-soot')
    for k in range(30):                                                # heaped over the rim in the middle, or nobody standing by it saw a coal: dead ones at the edge
        a, d = 2.39996 * k, math.sqrt((k + 0.5) / 30)
        T = place(0.255 * d * math.sin(a), 1.285 + 0.075 * (1 - d * d), 0.255 * d * math.cos(a), 71 * k, 0.066 + 0.026 * ((k * 0.618) % 1))
        live = d < 0.80 and k % 5 != 3
        put(b, 'y-spall', T, 'stone-soot', 'day' if live else 'shell')
        if live:
            put(b, 'y-spall', T, 'lit-ember', 'night')
    for k in range(4):
        a = 1.7 * k
        pole(b, (0.05 * math.sin(a), 1.365, 0.05 * math.cos(a)), (0.285 * math.sin(a + 0.4), 1.398, 0.285 * math.cos(a + 0.4)), 0.024, 'lit-char')
    m.add('lit-blaze', props.flames(0.22, 0.56, 7, 'brazier', heap=0.05).xf(shift(0, 1.305, 0)), 'night')
    m.light((0, 1.8, 0), 'lit-fire', 260.0, 0.25, 'night')
    kit.done(b)
    return m


# -- the banker

@thing('y-egg', MARBLE)
def _():
    """An egg of an egg-and-dart, a metre high, standing off z = 0, in the lip round it."""
    return square.soft(geo(move(ball(0.5, (0, 0, 0), 1, (0.98, 1.1, 0.95)), 0, 0.52, 0.02)))


def banker():
    """What a mason cuts at: a stump bound with iron, a board, and on it a length of cornice, its moulding finished as far as the middle.
    The mason's own punch stands on it: its top stays at 0.915. He stands at the origin and looks along +z."""
    m = tkit.Model('banker')
    b = Lay(m, 'banker')
    c = shift(-0.02, 0, 0.61)

    def ridge(k, a, q, y):
        return (q * (1 + 0.020 * math.sin(9 * a + 0.8) + 0.014 * math.sin(4 * a)) if q > 0.05 else q), y
    m.add('stone-bark', square.whirl([(0.395, -0.03), (0.342, 0.16), (0.335, 0.533)], 18, ridge).xf(c))
    put(b, 'y-floor', c @ shift(0, 0.530, 0) @ sized(0.322, 0.10, 0.322), WORN)
    for y in (0.14, 0.44):
        put(b, 'y-hoop', c @ shift(0, y, 0) @ sized(0.352 if y < 0.3 else 0.342, 0.036, 0.352 if y < 0.3 else 0.342))
    board(b, (-0.32, 0.551, 0.61), (0.28, 0.551, 0.61), 0.44, 0.020, WORN)
    # the stone. In section (z, y) from its back up and over: finished to x = -0.01, stepped out with the point beyond
    done = [(0.36, 0.560), (0.695, 0.560), (0.695, 0.612), (0.720, 0.626), (0.724, 0.655), (0.742, 0.664), (0.768, 0.722), (0.822, 0.752), (0.822, 0.768), (0.852, 0.788), (0.860, 0.835), (0.856, 0.900), (0.846, 0.915), (0.36, 0.915)]
    rough_ = [(0.36, 0.560), (0.728, 0.560), (0.728, 0.600), (0.728, 0.640), (0.732, 0.655), (0.776, 0.656), (0.776, 0.700), (0.778, 0.750), (0.838, 0.752), (0.858, 0.760), (0.860, 0.835), (0.861, 0.900), (0.848, 0.915), (0.36, 0.915)]
    r = tkit.rng('banker')
    rings = [[(x, y, z) for z, y in done] for x in (-0.36, -0.02)]
    rings += [[(x, y + (0.007 * (r.random() - 0.5) if 0.57 < y < 0.90 else 0), z + (0.010 * (r.random() - 0.5) if z > 0.4 and 0.57 < y < 0.90 else 0)) for z, y in rough_] for x in (0.004, 0.09, 0.18, 0.27, 0.34)]
    m.add(MARBLE, loft(rings))
    for k in range(4):
        put(b, 'y-egg', shift(-0.316 + 0.080 * k, 0.6585, 0.752) @ rot('x', 38) @ sized(0.066, 0.098, 0.050))
    F = shift(0, 0, 0.8615)
    lines(b, F, [((0.0, 0.785), (0.33, 0.785)), ((0.0, 0.845), (0.33, 0.845))], 0.004, 'stone-petal-red', proud=0.001)
    T = shift(0, 0.9155, 0) @ rot('x', -90)
    lines(b, T, [((-0.35, -0.80), (0.33, -0.80)), ((0.0, -0.85), (0.0, -0.40))], 0.003, 'stone-petal-red', proud=0.001)
    kit.chips(b, -0.05, 0.62, 0.22, 14, y=0.915, big=0.024, deep=0.12)
    put(b, 'y-claw', place(-0.30, 0.916, 0.46, -12))
    put(b, 'y-chisel', place(-0.31, 0.916, 0.405, 4) @ sized(1, 1, 1.3))
    # round it: chips thickest where he works, a pot of water with a brush, a mallet and a sledge put down
    clear = lambda x, z: math.hypot(x + 0.02, z - 0.61) < 0.37
    kit.chips(b, 0.0, 0.66, 1.05, 120, big=0.055, clear=clear)
    kit.chips(b, 0.16, 0.99, 0.30, 34, big=0.075, clear=clear)
    put(b, 'y-pot', shift(-0.52, 0, 0.98) @ sized(2.0, 1.5, 2.0))
    rod(b, (-0.48, 0.06, 0.96), (-0.36, 0.30, 0.84), 0.009, WORN)
    tool(b, 'mallet', place(0.50, 0.055, 0.88, 24) @ rot('z', 90), 1.05)
    tool(b, 'hammer', place(-0.30, 0.022, 1.12, 130) @ rot('z', 90) @ rot('y', 90))
    tool(b, 'sledge', shift(0.53, 0.0, 0.52) @ rot('z', 15) @ rot('y', 60), 0.72)
    # after hours: a lamp on a crooked pole over the stone, the line he follows, the next egg already lit
    P = [(-0.74, -0.1, 0.42), (-0.72, 1.20, 0.44), (-0.75, 2.02, 0.44), (-0.66, 2.30, 0.48), (-0.46, 2.38, 0.56), (-0.32, 2.31, 0.62)]
    m.add(WORN, tkit.tube([tuple(p) for p in tkit.kit.spline(P, 2)], [0.034, 0.033, 0.032, 0.031, 0.030, 0.029, 0.027, 0.024, 0.021, 0.018, 0.014], 5), 'night')
    fronts.lantern(m, shift(-0.33, 2.27, 0.62), 'night', 143.0, size=1.0, kind=1)
    lines(b, F, [((0.0, 0.785), (0.33, 0.785)), ((0.0, 0.845), (0.33, 0.845))], 0.0055, 'lit-cyan', 'night', 0.003)
    for k in range(2):
        lines(b, shift(0.045 + 0.080 * k, 0.703, 0.7785), [ring_of(0.030, 6)], 0.0045, 'lit-cyan', 'night', 0.004)
    lines(b, T, [((0.0, -0.85), (0.0, -0.40)), ((-0.35, -0.80), (0.33, -0.80))], 0.005, 'lit-cyan', 'night', 0.0025)
    kit.mushrooms(b, ((-0.86, 0.60, 1.3), (-0.92, 0.48, 0.8), (0.62, 0.62, 0.9)), 0.0, ('v', 'c', 'm'))
    kit.done(b)
    return m
