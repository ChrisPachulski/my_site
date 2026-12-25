# The masons' lodge of the builders' yard: a tiled lean-to with two trades' benches side by side, everything for each to hand. 7 m by 3. The left
# bench is a stone-carver's, with a capital half out of its block; the right one a joiner's, with a shutter in pieces. Front toward +z.
import math

import numpy as np

import parts
import tkit
from polish import fronts, market, square
from polish.market import Lay, thing
from polish.west import yard_kit as kit
from polish.west.yard_kit import DARK, FRESH, GREY, IRON, MARBLE, RED, ROPE, WORN, board, hewn, lines, nails, pole, put, ring_of, rod, rope, run, sized, tool
from tkit import TAU, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

W, D = 7.2, 3.0
BACK = -D / 2 + 0.075                                                 # the inner face of its back wall
TOP = 0.90                                                            # a bench's


# -- a capital half cut

@thing('y-acanthus', MARBLE)
def _():
    """An acanthus leaf a metre high growing up +y off a bell at z = 0: five lobes a side, a rib up the middle, its tip turned over."""
    py = lambda v: float(np.interp(v, (0, 0.25, 0.5, 0.70, 0.82, 0.91, 1.0), (0, 0.27, 0.56, 0.80, 0.92, 0.95, 0.87)))
    pz = lambda v: float(np.interp(v, (0, 0.25, 0.5, 0.70, 0.82, 0.91, 1.0), (0.02, 0.05, 0.10, 0.18, 0.28, 0.39, 0.45)))

    def f(u, v):
        x = 2 * u - 1
        half = 0.37 * (0.66 + 0.52 * math.sin(math.pi * min(1.0, 0.14 + 0.72 * v))) * (1.0 - 0.66 * max(0.0, v - 0.70) / 0.30)
        lobe = abs(math.sin(math.pi * 3.0 * min(v, 0.999) + 0.10))                # four lobes a side, an eye drilled between each two
        half *= 1.0 - 0.46 * (1.0 - lobe) * x * x
        z = pz(v) - 0.10 * x * x + 0.10 * math.exp(-(x / 0.16) ** 2) + (0.13 * lobe - 0.10) * abs(x) ** 1.5 * (1 if v < 0.9 else 0.4)
        return x * half, py(v) + 0.055 * abs(x) * lobe * (v < 0.7) - 0.07 * abs(x) * (v > 0.7), z
    return square.soft(market.sheet(f, 4, 9, 0.035))


@thing('y-volute', MARBLE)
def _():
    """A capital's corner scroll, its stalk rising from the bell: in the plane z = 0, outward along +x, 0.2 m high."""
    path = [(-0.030, 0.0), (0.006, 0.090), (0.040, 0.142)]
    for k in range(8):
        a, q = math.radians(90 - 60 * k), 0.046 * (1 - k / 9)
        path.append((0.062 + q * math.cos(a), 0.108 + q * math.sin(a)))
    return square.ribbon([(x, y, 0) for x, y in path], [0.030 + 0.016 * min(1.0, k / 6) for k in range(len(path))], 0.017, (0, 0, 1), 0.3)


def capital(b, m, M):
    """0.50 m high, its left side finished and its right still blocks with the leaves drawn on them."""
    m.add(MARBLE, geo(lathe([(0.176, 0), (0.182, 0.020), (0.158, 0.045), (0.160, 0.20), (0.176, 0.30), (0.235, 0.405)], 16)).xf(M))
    done = lambda a: -150 < a < 20
    turns = [((-180 + 45 * k), 0.045, 0.165, 0.160) for k in range(8)] + [((-157.5 + 45 * k), 0.070, 0.265, 0.163) for k in range(8)]
    for a, y, tall, q in turns:
        T = M @ rot('y', a) @ shift(0, y, q)
        if done(a):
            put(b, 'y-acanthus', T @ sized(tall * (0.92 if tall < 0.2 else 0.72), tall, tall * 0.66), MARBLE)
        else:
            put(b, 'y-boasted', T @ sized(0.118, tall, 0.052 if tall < 0.2 else 0.070), MARBLE)
            face = T @ shift(0, 0, 0.053 if tall < 0.2 else 0.071)
            lines(b, face, [((-0.050, 0.01), (-0.050, tall * 0.55), (0, tall * 0.94), (0.050, tall * 0.55), (0.050, 0.01))], 0.0042, 'stone-paint-red', proud=0.001)
    for k in range(4):
        a = -135 + 90 * k
        T = M @ rot('y', a) @ shift(0, 0.255, 0.205) @ rot('y', -90)
        if done(a):
            for e in (-1, 1):
                put(b, 'y-volute', T @ rot('y', 9 * e) @ shift(0, 0, 0.017 * e) @ sized(1.05), MARBLE)
        else:
            put(b, 'y-boasted', M @ rot('y', a) @ shift(0, 0.27, 0.19) @ sized(0.085, 0.14, 0.115), MARBLE)
    side = []
    for k in range(4):                                                 # the abacus: hollow sides, its corners cut
        A = math.radians(45 + 90 * k)
        for j in range(4):
            t = -0.86 + 1.72 * j / 3
            q = 0.232 + 0.062 * t * t
            side.append((q * math.sin(A + math.pi / 4) + 0.262 * t * math.cos(A + math.pi / 4), q * math.cos(A + math.pi / 4) - 0.262 * t * math.sin(A + math.pi / 4)))
    rings = [[(x * f, y, z * f) for x, z in side] for y, f in ((0.405, 0.93), (0.436, 0.97), (0.440, 1.0), (0.476, 1.0))]
    m.add(MARBLE, geo(loft(rings)).xf(M))
    lines(b, M @ shift(0, 0.4785, 0) @ rot('x', -90), [((-0.24, -0.24), (0.24, 0.24)), ((-0.24, 0.24), (0.24, -0.24))], 0.004, 'stone-paint-red', proud=0.001)


@thing('y-boasted', MARBLE)
def _():
    """What a leaf is before it is one: a block standing off the bell, its top struck back, a metre each way."""
    return loft([[(x * w * 0.5, y, z) for x, z in ((-1, -0.35), (-0.92, d), (0.92, d), (1, -0.35))] for y, w, d in ((0.0, 0.90, 0.95), (0.80, 1.0, 1.0), (1.0, 0.80, 0.66))])


# -- the house

def bench(b, x, shelf_mat):
    """Three thick boards on two trestles, through-tenoned and wedged, a stretcher and a shelf of odd boards under."""
    for k, (w, z, mat) in enumerate(((0.285, -0.475, GREY), (0.255, -0.200, WORN), (0.268, 0.068, GREY))):
        board(b, (x - 1.27 + 0.03 * (k % 2), TOP - 0.045, z), (x + 1.26 - 0.02 * (k % 2), TOP - 0.045, z), w, 0.090, mat)
    for s in (-1, 1):
        for z, lean in ((-0.50, -0.03), (0.09, 0.03)):
            hewn(b, (x + s * 1.02, 0.0, z + lean), (x + s * 1.02, TOP - 0.08, z), 0.125, 0.125, WORN)
            hewn(b, (x + s * 1.02, TOP - 0.15, -0.60), (x + s * 1.02, TOP - 0.15, 0.18), 0.085, 0.10, GREY, (0, 1, 0))
        hewn(b, (x + s * 1.02, 0.245, -0.50), (x + s * 1.02, 0.245, 0.09), 0.075, 0.085, GREY, (0, 1, 0))
        nails(b, [(x + s * 1.02, TOP - 0.15, 0.157), (x + s * 1.02, 0.245, 0.158)], 'z', 1.0, WORN)
    for k in range(3):
        board(b, (x - 1.10, 0.305, -0.42 + 0.20 * k), (x + 1.10, 0.305, -0.42 + 0.20 * k), 0.188, 0.030, (shelf_mat, WORN, GREY)[k])


def house(b, m):
    for x in (-3.5, 0.0, 3.5):
        hewn(b, (x, 0.12, D / 2 - 0.11), (x, 2.55, D / 2 - 0.11), 0.215, 0.215, WORN)
        hewn(b, (x, 0.0, -D / 2 + 0.13), (x, 3.75, -D / 2 + 0.13), 0.20, 0.20, GREY)
        put(b, 'y-pad', place(x, 0.0, D / 2 - 0.11, 90 * int(x)), 'stone-travertine')
        hewn(b, (x, 2.55, D / 2 - 0.12), (x, 3.78, -D / 2 + 0.12), 0.13, 0.15, WORN, (0, 1, 0))
        for s in (-1, 1):
            if abs(x + s * 0.72) < 3.6:
                hewn(b, (x + s * 0.07, 1.88, D / 2 - 0.11), (x + s * 0.66, 2.50, D / 2 - 0.11), 0.095, 0.105, GREY)
                nails(b, [(x + s * 0.13, 1.96, D / 2 - 0.053)], 'z', 1.4, WORN)
        hewn(b, (x, 1.80, D / 2 - 0.16), (x, 2.60, D / 2 - 0.80), 0.09, 0.10, GREY)
        nails(b, [(x - 0.04, 2.34, D / 2 + 0.0), (x + 0.045, 2.44, D / 2 + 0.0)], 'z', 1.3, WORN)
    for a, c, mat in ((-W / 2, 0.35, WORN), (-0.10, W / 2, GREY)):
        hewn(b, (a, 2.62, D / 2 - 0.11), (c, 2.63, D / 2 - 0.11), 0.20, 0.215, mat, (0, 0, 1))
    hewn(b, (-W / 2, 3.80, -D / 2 + 0.11), (W / 2, 3.80, -D / 2 + 0.11), 0.19, 0.20, GREY, (0, 0, 1))
    x, k = -W / 2 + 0.04, 0
    while x < W / 2 - 0.1:                                             # its back: boards of every width from three old buildings, one short, one pieced
        w = min(0.24 + 0.17 * b.r.random(), W / 2 - 0.04 - x)
        mat = (WORN, GREY, WORN, GREY, WORN, GREY)[k % 6]
        board(b, (x + w / 2, 0.03 + 0.05 * b.r.random(), -D / 2 + 0.05), (x + w / 2, 3.74, -D / 2 + 0.05), w - 0.008, 0.040 + 0.012 * (k % 2), mat, (0, 0, 1))
        x, k = x + w, k + 1
    for y in (0.62, 2.92):
        hewn(b, (-W / 2 + 0.1, y, BACK + 0.012), (W / 2 - 0.1, y, BACK + 0.012), 0.10, 0.05, WORN, (0, 0, 1))
    parts.roof_tile(m, -W / 2, W / 2, -D / 2, D / 2, 2.74, pitch=21, style='lean', over=0.35, layer='day', seed='lodge', soffit=GREY, antefix=False)
    parts.roof_slate(m, -W / 2, W / 2, -D / 2, D / 2, 2.74, pitch=21, style='lean', over=0.35, layer='night', seed='lodge', timber=False)


@thing('y-pad', 'stone-travertine')
def _():
    """A flat stone under a post, its edges knocked round."""
    r = tkit.rng('pad')
    side = [(-1, -0.7), (-1, 0.7), (-0.7, 1), (0.7, 1), (1, 0.7), (1, -0.7), (0.7, -1), (-0.7, -1)]
    return loft([[(x * q + 0.02 * r.random(), y, z * q + 0.02 * r.random()) for x, z in side] for q, y in ((0.215, -0.12), (0.210, 0.105), (0.190, 0.134))])


def rail(b, x0, x1, y, pegs):
    """A rail along the back wall with turned pegs in it, leaning up."""
    hewn(b, (x0, y, BACK + 0.055), (x1, y, BACK + 0.055), 0.11, 0.040, WORN, (0, 0, 1))
    for x in pegs:
        put(b, 'y-tpeg', shift(x, y, BACK + 0.070), RED)
    nails(b, [(x0 + 0.06, y, BACK + 0.077), (x1 - 0.06, y, BACK + 0.077)], 'z', 1.6)


@thing('y-tpeg', RED)
def _():
    """A turned peg out of a rail, a hand long along +z, tipped up."""
    return turn(turn(lathe([(0.0105, 0.0), (0.0090, 0.075), (0.0165, 0.098), (0, 0.114)], 6), 'x', 90), 'x', -12)


# -- the carver's side

TEMPLATES = (                                                          # profiles cut out of thin board, to try a moulding with
    [(0, 0), (0.30, 0), (0.30, 0.05), (0.26, 0.055), (0.25, 0.085), (0.215, 0.11), (0.16, 0.115), (0.13, 0.135), (0.12, 0.175), (0.08, 0.18), (0.08, 0.215), (0, 0.215)],
    [(0, 0), (0.24, 0), (0.24, 0.04), (0.205, 0.045), (0.185, 0.075), (0.140, 0.092), (0.10, 0.085), (0.075, 0.105), (0.07, 0.15), (0, 0.15)],
    [(0, 0), (0.34, 0), *[(0.34 - 0.04 * k - 0.02 + 0.0, 0.055 + (0.028 if k % 2 else 0.0)) for k in range(8)], (0, 0.055)],
)


def carver(b, m):
    r = b.r
    x = -1.75
    bench(b, x, GREY)
    board(b, (-2.69, TOP + 0.017, -0.17), (-2.07, TOP + 0.017, -0.17), 0.58, 0.035, WORN)
    capital(b, m, place(-2.38, TOP + 0.035, -0.17, 14) @ sized(1.08))
    # a roll of leather with a set in it, one drawn and left on the bench before the leaf it was cutting
    roll = geo(block(-0.28, 0.28, 0.0, 0.007, -0.135, 0.135, bevel=0))
    M = place(-1.35, TOP, -0.12, -7)
    m.add('stone-leather', roll.xf(M))
    m.add('stone-leather', geo(block(-0.25, 0.25, 0.014, 0.021, -0.02, 0.035, bevel=0)).xf(M))
    for k in range(7):
        what = ('y-chisel', 'y-claw')[k % 3 == 1]
        put(b, what, M @ shift(-0.215 + 0.062 * k, 0.010, 0.115 + 0.008 * math.sin(3 * k)) @ rot('y', 90) @ sized(0.92 + 0.05 * (k % 3), 1, 0.8 + 0.25 * (k % 4)))
    put(b, 'y-claw', place(-1.93, TOP + 0.002, 0.10, 24))
    tool(b, 'mallet', place(-1.72, TOP + 0.052, 0.13, 200) @ rot('z', 90))
    tool(b, 'mallet', place(-0.70, TOP + 0.050, -0.36, 65) @ rot('z', 90), 0.86)
    put(b, 'y-compass', place(-0.88, TOP + 0.001, 0.13, 128))
    put(b, 'y-square', place(-0.98, TOP + 0.001, -0.50, 12))
    put(b, 'y-jug', place(-2.86, TOP, -0.44, 40) @ sized(0.95))
    put(b, 'y-pot', place(-2.87, TOP, 0.05) @ sized(1.7, 0.6, 1.7))
    put(b, 'y-canvas', place(-0.63, TOP + 0.006, 0.205, 0) @ sized(0.62, 0.72, 0.8))
    kit.chips(b, -2.25, 0.03, 0.42, 22, y=TOP, big=0.022, deep=0.16)
    kit.chips(b, -2.15, 0.36, 0.95, 80, big=0.050, deep=0.55)
    # under it: blocks to come, a straw mat, a leaf in plaster to copy from
    for k, (px, w, h, d, yaw) in enumerate(((-2.45, 0.52, 0.32, 0.40, 3), (-1.86, 0.40, 0.21, 0.36, -6), (-1.80, 0.27, 0.16, 0.24, 14))):
        T = place(px, 0.322 + (0.212 if k == 2 else 0.0), -0.22, yaw)
        put(b, 'y-ashlar-0', T @ sized(w, h, d), MARBLE if k != 1 else 'stone-travertine')
    put(b, 'y-hank', shift(-0.66, 0.79, 0.165) @ sized(0.95))
    # the wall: templates on their nails, a level and its bob, big dividers, trowel, square, a drawing of the capital at full size
    rail(b, -3.30, -0.22, 2.33, [-3.18 + 0.31 * k for k in range(10)])
    for k, (px, py, tilt, mat) in enumerate(((-3.12, 1.70, 3, WORN),)):
        g = geo(prism(TEMPLATES[k], 0, 0.009, 'z'))
        c = g.V.mean(axis=0)
        m.add(mat, g.xf(shift(px, py + 0.16, BACK + 0.012) @ rot('z', tilt) @ shift(-c[0], -c[1], 0)))
        nails(b, [(px, py + 0.19, BACK + 0.021)], 'z', 1.0)
    draw = shift(-1.90, 1.80, BACK + 0.028) @ rot('x', -3)
    for k in range(4):
        board(b, (-0.40, -0.285 + 0.19 * k, 0.0), (0.40, -0.285 + 0.19 * k, 0.0), 0.187, 0.020, 'stone-paper', (0, 0, 1), M=draw)
    for s in (-1, 1):
        run(b, 'post', (s * 0.31, -0.40, 0.0), (s * 0.31, 0.40, 0.0), 0.05, 0.030, WORN, 'shell', (0, 0, 1), draw @ shift(0, 0, -0.018))
    leaves = [((px - 0.05, y), (px - 0.055, y + 0.11), (px, y + 0.195), (px + 0.055, y + 0.11), (px + 0.05, y)) for px, y in ((-0.11, -0.28), (0.0, -0.28), (0.11, -0.28), (-0.055, -0.13), (0.055, -0.13))]
    elevation = [((-0.17, -0.30), (-0.16, -0.10), (-0.20, 0.08), (-0.25, 0.14)), ((0.17, -0.30), (0.16, -0.10), (0.20, 0.08), (0.25, 0.14)), ((-0.29, 0.14), (0.29, 0.14), (0.29, 0.20), (-0.29, 0.20), (-0.29, 0.14)), ((-0.20, -0.30), (0.20, -0.30)),
                 *leaves, ring_of(0.035, 6, -0.225, 0.075, 0, 300), ring_of(0.035, 6, 0.225, 0.075, 360, 60), ((-0.34, -0.33), (-0.34, 0.24))]
    front = draw @ shift(0, 0, 0.0105)
    lines(b, front, elevation, 0.0055, 'stone-paint-red', proud=0.0012)
    lines(b, front, [*elevation[2:3], *leaves], 0.0065, 'lit-cyan', 'night', 0.0026)
    for q in (-0.36, 0.36):
        nails(b, [(-1.90 + q, 2.10, BACK + 0.060)], 'z', 1.4)
    put(b, 'y-compass', shift(-1.31, 2.27, BACK + 0.10) @ rot('x', 90) @ sized(2.0, 1.6, 2.05))
    put(b, 'y-square', shift(-0.98, 2.30, BACK + 0.09) @ rot('z', -92) @ rot('x', 90) @ sized(1.25, 1.2, 1.25))
    level = [((-0.24, -0.44), (0.0, 0.0)), ((0.24, -0.44), (0.0, 0.0)), ((-0.165, -0.30), (0.165, -0.30))]                 # a plumb level: two legs and a bar with a notch
    for (ax, ay), (bx, by) in level:
        run(b, 'post', (ax, ay, 0.0), (bx, by, 0.004), 0.036, 0.018, WORN, 'shell', (0, 0, 1), shift(-0.55, 2.27, BACK + 0.095))
    rod(b, (-0.55, 2.24, BACK + 0.118), (-0.55, 1.97, BACK + 0.118), 0.0016, 'stone-paper')
    put(b, 'y-bob', shift(-0.55, 1.97, BACK + 0.118) @ sized(0.7))
    put(b, 'y-hank', shift(-1.62, 1.31, BACK + 0.06) @ sized(1.25))
    nails(b, [(-1.62, 1.31, BACK + 0.004)], 'z', 2.0)
    tool(b, 'trowel', shift(-0.98, 1.50, BACK + 0.06) @ rot('x', 84), 1.1)
    tool(b, 'hammer', shift(-0.62, 1.20, BACK + 0.05) @ rot('z', 172), 1.05)
    # a stool pulled out, an apron over it
    for a in (0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3):
        rod(b, (-0.62 + 0.18 * math.sin(a), 0, 0.62 + 0.18 * math.cos(a)), (-0.62 + 0.10 * math.sin(a), 0.46, 0.62 + 0.10 * math.cos(a)), 0.019, WORN)
    put(b, 'y-floor', shift(-0.62, 0.420, 0.62) @ sized(0.185, 0.36, 0.185), WORN)


# -- the joiner's side

def joiner(b, m):
    r = b.r
    x = 1.75
    bench(b, x, WORN)
    # a shutter's leaf in pieces: two stiles and three rails cramped up, slats going in one by one, the rest in a pile
    z0, z1, xa, xb = -0.565, -0.060, 1.62, 2.86
    for z in (z0, z1):
        board(b, (xa, TOP + 0.019, z), (xb, TOP + 0.019, z), 0.068, 0.036, WORN)
    for px in (xa + 0.045, (xa + xb) / 2, xb - 0.045):
        board(b, (px, TOP + 0.020, z0 + 0.03), (px, TOP + 0.020, z1 - 0.03), 0.074, 0.032, GREY)
    for k in range(6):
        run(b, 'plank', (xa + 0.135 + 0.072 * k, TOP + 0.030, z0 + 0.03), (xa + 0.135 + 0.072 * k, TOP + 0.030, z1 - 0.03), 0.062, 0.009, FRESH, 'shell', (0.45, 1, 0))
    for k in range(7):
        T = place(2.62, TOP + 0.045 + 0.011 * (k // 2), -0.30, 84 + 14 * (r.random() - 0.5)) @ shift(0.034 * (k % 2) - 0.02, 0, 0)
        run(b, 'plank', (0, 0, -0.22), (0, 0, 0.22), 0.060, 0.009, FRESH, 'shell', (0, 1, 0), T)
    run(b, 'post', (1.98, TOP + 0.062, z0 - 0.09), (1.98, TOP + 0.062, z1 + 0.13), 0.030, 0.030, RED, 'shell', (0, 1, 0))                      # the cramp across it, its two jaws and its screw
    for pz in (z0 - 0.058, z1 + 0.058):
        run(b, 'post', (1.98, TOP + 0.002, pz), (1.98, TOP + 0.090, pz), 0.046, 0.036, RED)
    rod(b, (1.98, TOP + 0.030, z1 + 0.06), (1.98, TOP + 0.030, z1 + 0.20), 0.011, WORN)
    rod(b, (1.93, TOP + 0.030, z1 + 0.19), (2.03, TOP + 0.030, z1 + 0.19), 0.007, WORN)
    tool(b, 'plane', place(0.98, TOP, -0.06, 14))
    board(b, (0.56, TOP + 0.016, 0.055), (1.52, TOP + 0.016, 0.115), 0.085, 0.030, WORN)                                              # what it was shooting
    tool(b, 'paring', place(1.36, TOP, -0.30, -28))
    tool(b, 'paring', place(1.30, TOP, -0.40, -19), 0.85)
    tool(b, 'maul', place(0.74, TOP + 0.038, -0.44, 62) @ rot('z', -90) @ shift(0, -0.28, 0))
    put(b, 'y-pot', place(0.62, TOP, -0.22) @ sized(1.1))                  # glue, its brush in it
    rod(b, (0.62, TOP + 0.05, -0.22), (0.70, TOP + 0.24, -0.26), 0.007, WORN)
    kit.shavings(b, 1.0, -0.02, 0.30, 12, TOP, deep=0.12, size=0.85)
    kit.shavings(b, 1.15, 0.40, 0.95, 58, deep=0.42)
    # a front vice: a jaw, its two screws
    hewn(b, (0.60, TOP - 0.10, 0.262), (1.30, TOP - 0.10, 0.262), 0.15, 0.055, RED, (0, 0, 1))
    for px in (0.74, 1.16):
        put(b, 'y-mallet', shift(px, TOP - 0.10, 0.270) @ rot('x', 90) @ sized(0.72), WORN)
        rod(b, (px - 0.10, TOP - 0.10 + 0.03 * (px > 1), 0.350), (px + 0.10, TOP - 0.10 - 0.03 * (px > 1), 0.350), 0.0085, WORN)
    # boards under it and leaned at the end, sawn and barked
    for k in range(7):
        board(b, (0.72 + 0.05 * r.random(), 0.340 + 0.036 * (k // 3), -0.40 + 0.19 * (k % 3)), (2.70 - 0.3 * r.random() * (k > 3), 0.340 + 0.036 * (k // 3), -0.40 + 0.19 * (k % 3) + 0.03 * r.random()), 0.150, 0.030, (WORN, GREY)[k % 2])
    for k in range(4):
        board(b, (3.12 + 0.13 * k, 0.0, -0.72 + 0.05 * k), (3.05 + 0.115 * k, 2.10 + 0.22 * (k % 3), BACK + 0.10 + 0.03 * k), 0.16, 0.030, (WORN, GREY, 'stone-timber', WORN)[k], (0, 0, 1))
    # the wall: two saws, an auger, an axe, an adze, a square of wood; a shelf with pots of paint
    rail(b, 0.22, 3.30, 2.33, [0.36 + 0.33 * k for k in range(9)])
    tool(b, 'framesaw', shift(1.86, 1.97, BACK + 0.085) @ rot('z', 2))
    for px in (1.50, 2.22):
        rope(b, [(px, 2.33, BACK + 0.13), (px, 2.23, BACK + 0.085)], 0.005)
    tool(b, 'saw', shift(0.72, 2.24, BACK + 0.10) @ rot('z', -87))
    tool(b, 'axe', shift(2.68, 1.60, BACK + 0.10) @ rot('z', 3), 0.95)
    tool(b, 'maul', shift(0.42, 2.02, BACK + 0.10), 1.0)
    for (ax, ay), (bx, by) in (((0.0, 0.0), (0.0, 0.36)), ((-0.02, 0.0), (0.26, 0.0))):
        run(b, 'post', (ax, ay, 0), (bx, by, 0), 0.036, 0.014, RED, 'shell', (0, 0, 1), shift(1.33, 1.90, BACK + 0.09))
    board(b, (0.55, 1.36, BACK + 0.115), (2.52, 1.36, BACK + 0.115), 0.20, 0.028, WORN)
    for px in (0.72, 2.35):
        hewn(b, (px, 1.34, BACK + 0.19), (px, 1.16, BACK + 0.02), 0.045, 0.045, GREY)
    for k, (px, mat, s) in enumerate(((0.70, 'stone-paint-green', 1.0), (0.86, 'stone-paint-red', 0.86), (1.01, 'stone-paint-blue', 0.94))):          # a painter's three pots, run down their sides
        P = place(px, 1.374, BACK + 0.10, 70 * k) @ sized(s)
        put(b, 'y-pot', P, 'stone-clay')
        put(b, 'y-floor', P @ shift(0, 0.088, 0) @ sized(0.050, 0.02, 0.050), mat)
    for k in range(3):
        run(b, 'plank', (1.52 + 0.235 * k, 1.414, BACK + 0.105), (1.71 + 0.235 * k, 1.414, BACK + 0.110), 0.13, 0.078, (WORN, 'stone-paint-green', RED)[k], 'shell', (0, 1, 0))


@thing('y-pot', 'stone-clay')
def _():
    """A pot a hand high."""
    return lathe([(0.042, 0), (0.059, 0.030), (0.060, 0.072), (0.050, 0.098), (0.056, 0.108), (0.047, 0.108), (0, 0.082)], 11)


def lodge():
    """The masons' lodge."""
    m = tkit.Model('lodge')
    b = Lay(m, 'lodge')
    house(b, m)
    carver(b, m)
    joiner(b, m)
    # after hours a lamp over each bench, phials on the shelf for the moles, lit fungus where the bench's foot is damp
    for x, watts, kind in ((-1.62, 143.0, 2), (1.75, 90.0, 1)):
        rod(b, (x, 2.95, 0.30), (x, 2.46, 0.30), 0.005, IRON, 'night')
        fronts.lantern(m, shift(x, 2.44, 0.30), 'night', watts, size=1.0, kind=kind)
    for px, paint, s in ((1.20, 'lit-phial-cyan', 1.25), (1.34, 'lit-phial-amber', 0.95), (2.44, 'lit-phial-magenta', 1.1)):
        kit.phial(b, place(px, 1.374, BACK + 0.10, 90 * px) @ sized(s), paint)
    kit.mushrooms(b, ((-3.22, -0.75, 1.5), (-3.10, -0.62, 1.0), (3.30, 0.05, 1.3), (0.18, -0.85, 1.2)), 0.0, ('c', 'v', 'c', 'm'))
    kit.done(b)
    m.anchor('mason', -1.6, 0, 0.62, 180)
    return m


def lodge_day():
    """What the sunlit ground throws back in by day, low and before the benches, so that their tops and the tools on the wall are seen. A model of
    its own for its name: districts/west.js knows it by that."""
    m = tkit.Model('lodge-day')
    for x in (-1.75, 1.75):
        m.light((x, 1.65, 0.55), 'lit-window', 24.0, 0.1, 'day')
    return m


def tooled(w, h, d, seed):
    """A small block in a metre each way, standing on y = 0: a drafted edge round its two long faces, the field between left from the point."""
    r = tkit.rng(('tooled', seed))
    face = square.plate(w, h, [(0, -d / 2), (-0.012, d / 2), (-0.075, d / 2), (-0.09, d / 2 + 0.035)], 2, 2)
    V = np.array(face.V)
    top = V[:, 1] > d / 2 + 0.02
    V[top, 1] += np.array([0.050 * (r.random() - 0.5) for _ in range(int(top.sum()))])
    V[top] += np.array([[0.045 * (r.random() - 0.5), 0, 0.045 * (r.random() - 0.5)] for _ in range(int(top.sum()))])
    g = tkit.Geo(V, face.L, face.C).xf(shift(0, h / 2, 0) @ rot('x', 90))
    lo, hi = g.V.min(axis=0), g.V.max(axis=0)
    g.V = (g.V - [(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2]) / (hi - lo)
    return g
