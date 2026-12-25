# The works board of the builders' yard and the cart of tools. The board is how the yard knows how each stone stands: six columns from the drawing
# to the wreath, a peg in a hole for each piece of work, moved along as it is done. Front toward +z; districts/west.py places them.
import math

import tkit
from polish import fronts, market, square
from polish.market import Lay, thing
from polish.west import yard_kit as kit
from polish.west.yard_kit import DARK, FRESH, GREY, IRON, RED, WORN, board, hewn, lines, nails, pole, poly, put, ring_of, rod, rope, run, sized, tool
from tkit import TAU, geo, join, lathe, loft, place, prism, rot, shift

WIDE, LOW, HIGH = 2.5, 0.85, 2.25                                     # the board's face, and its six columns by five rows
COLS, ROWS, HEAD = 6, 5, 0.20
CELL = ((WIDE - 0.16) / COLS, (HIGH - HEAD - LOW) / ROWS)
FACE = 0.032                                                          # how far its painted boards stand toward the reader

# Pictures for the heads of the columns, about 0.1 m high round the origin: the drawing, the block, the chisel at it, the hook, the trowel, the wreath.
SIGNS = (
    (((-0.055, -0.040), (0.055, -0.040), (0.055, 0.040), (-0.055, 0.040), (-0.055, -0.040)), ((-0.030, -0.022), (0.0, 0.026), (0.030, -0.022)), ((-0.018, -0.004), (0.018, -0.004))),
    (((-0.055, -0.038), (0.030, -0.038), (0.030, 0.020), (-0.055, 0.020), (-0.055, -0.038)), ((-0.055, 0.020), (-0.028, 0.042), (0.057, 0.042), (0.030, 0.020)), ((0.057, 0.042), (0.057, -0.016), (0.030, -0.038))),
    (((-0.050, -0.040), (0.020, 0.022)), ((0.020, 0.044), (0.044, 0.014)), ((0.030, 0.050), (0.054, 0.022)), ((0.010, 0.010), (0.028, 0.032)), ((-0.062, -0.044), (-0.030, -0.044))),
    (((0.0, 0.050), (0.0, 0.012)), ring_of(0.026, 6, 0.0, -0.014, 0, 250), ((-0.016, 0.050), (0.016, 0.050))),
    (((0.0, -0.046), (0.034, 0.004), (0.022, 0.020), (-0.022, 0.020), (-0.034, 0.004), (0.0, -0.046)), ((0.0, 0.020), (0.0, 0.050))),
    (ring_of(0.036, 9, 0, 0, 24, 336), *[((0.036 * math.sin(a), 0.036 * math.cos(a)), (0.054 * math.sin(a + 0.24), 0.054 * math.cos(a + 0.24))) for a in (0.7 + 0.98 * k for k in range(5))]),
)
PEGS = ('stone-fruit-red', 'stone-fruit-gold', 'stone-glaze-green', 'stone-glaze-blue')
GEMS = ('lit-phial-magenta', 'lit-phial-amber', 'lit-phial-cyan', 'lit-phial-violet')


@thing('y-hole', 'stone-dark')
def _():
    return poly([(0.0150 * math.sin(TAU * k / 8), 0.0014, 0.0150 * math.cos(TAU * k / 8)) for k in range(8)], [[*range(8)]])


@thing('y-shank', WORN)
def _():
    return lathe([(0.0095, 0), (0.0095, 0.022), (0.0160, 0.027), (0, 0.036)], 6)


@thing('y-head0', PEGS[0])
def _():
    """A turned head: a ball with a bead on it."""
    return square.soft(geo(lathe([(0, 0.030), (0.022, 0.038), (0.0305, 0.055), (0.022, 0.078), (0.0110, 0.086), (0.0115, 0.096), (0, 0.101)], 10)))


@thing('y-head1', PEGS[1])
def _():
    """One like an acorn."""
    return lathe([(0, 0.030), (0.0285, 0.039), (0.0300, 0.053), (0.0265, 0.056), (0.0200, 0.086), (0, 0.102)], 10)


@thing('y-head2', PEGS[2])
def _():
    """One like a drum, a line round it."""
    return lathe([(0, 0.031), (0.0260, 0.036), (0.0270, 0.055), (0.0235, 0.058), (0.0270, 0.061), (0.0255, 0.081), (0, 0.085)], 10)


@thing('y-gem', GEMS[0])
def _():
    """After hours: a cut drop of glass on the same collar, six faces round."""
    return loft([[(q * math.sin(TAU * (k + 0.5 * (j % 2)) / 6), y, q * math.cos(TAU * (k + 0.5 * (j % 2)) / 6)) for k in range(6)] for j, (q, y) in enumerate(((0.012, 0.034), (0.0300, 0.057), (0.0215, 0.082), (0.0045, 0.104)))])


@thing('y-tile', 'stone-tile')
def _():
    """A small pan tile lying up +z from its lower edge at z = 0, 0.17 m by 0.30 m, its half-round over the joint at its left."""
    lift = lambda z: 0.016 * (1 - z / 0.30)
    V = [(x, y + lift(z), z) for z in (0.0, 0.30) for x, y in ((-0.080, 0.004), (0.080, 0.004), (0.080, -0.010), (-0.080, -0.010))]
    F = [[0, 1, 5, 4], [3, 2, 1, 0]]
    for z, up, q in ((-0.010, 0.022, 0.046), (0.30, 0.004, 0.038)):
        V += [(-0.085 + q * math.sin(a), up + q * 0.92 * math.cos(a), z) for a in (-1.45, -0.72, 0.0, 0.72, 1.45)]
    F += [[8 + k, 9 + k, 14 + k, 13 + k] for k in range(4)] + [[12, 11, 10, 9, 8]]
    return poly(V, F)


@thing('y-ridge', 'stone-tile')
def _():
    """A ridge tile along x, 0.24 m, lapped."""
    arc = lambda q, x: [(x, q * math.cos(a) * 0.9, q * math.sin(a)) for a in (-1.5 + 3.0 * k / 6 for k in range(7))]
    return loft([arc(0.080, -0.13), arc(0.067, 0.12)])


@thing('y-note', 'stone-paper')
def _():
    """A sheet pinned by its top edge, 0.13 m by 0.17 m, its foot curling off the board."""
    V = [((u - 0.5) * 0.13, -0.17 * v, 0.003 + 0.034 * v ** 3 * (0.35 + 0.9 * u)) for v in (0, 0.5, 0.8, 1.0) for u in (0, 1)]
    return poly(V, [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(3)])


def cell(i, j):
    return -WIDE / 2 + 0.08 + CELL[0] * (i + 0.5), LOW + CELL[1] * (j + 0.5)


def works_board():
    """Ruled in rows and columns under a little roof, a peg in each square for how the job stands. Anybody can read it, and anybody can move a peg."""
    m = tkit.Model('works-board')
    b = Lay(m, 'works-board')
    r = b.r
    for s in (-1, 1):                                                  # posts in stone shoes, their arrises struck off, a knee each to the roof's beam
        x = s * WIDE / 2
        hewn(b, (x, -0.2, 0), (x, 2.66, 0), 0.165, 0.165, WORN)
        put(b, 'y-pad', place(x, -0.012, 0, 90 * (s > 0)) @ sized(0.92, 0.9, 0.84), 'stone-travertine')
        hewn(b, (x, 2.62, -0.46), (x, 2.62, 0.48), 0.12, 0.13, GREY, (0, 1, 0))
        hewn(b, (x, 2.20, 0.07), (x, 2.57, 0.36), 0.075, 0.085, GREY)
        nails(b, [(x, 2.545, 0.085), (x + 0.04, LOW - 0.02, 0.086), (x - 0.04, HIGH + 0.06, 0.086)], 'z', 1.1, WORN)
    inner = WIDE / 2 - 0.08
    y, k = LOW, 0
    while y < HIGH - 0.02:                                              # its face: seven boards of different widths under one coat of paint
        w = min(0.17 + 0.075 * r.random(), HIGH - y)
        w = HIGH - y if HIGH - y - w < 0.09 else w
        board(b, (-inner - 0.03, y + w / 2, 0.0), (inner + 0.03, y + w / 2, 0.0), w + 0.006, 0.058 + 0.003 * (k % 2), 'stone-paper' if k else 'stone-paint-cream', (0, 0, 1))
        y, k = y + w, k + 1
    run(b, 'plank', (-inner, (LOW + HIGH) / 2, 0.0), (inner, (LOW + HIGH) / 2, 0.0), HIGH - LOW, 0.034, DARK, 'shell', (0, 0, 1))
    for x in (-0.86, 0.0, 0.86):
        hewn(b, (x, LOW - 0.04, -0.055), (x, HIGH + 0.04, -0.055), 0.10, 0.05, GREY, (0, 0, 1))
    for y, w in ((LOW - 0.045, 0.095), (HIGH + 0.045, 0.095)):
        hewn(b, (-WIDE / 2 + 0.05, y, 0.022), (WIDE / 2 - 0.05, y, 0.022), w, 0.105, WORN, (0, 0, 1))
    for s in (-1, 1):
        run(b, 'post', (s * (inner - 0.014), LOW, 0.036), (s * (inner - 0.014), HIGH, 0.036), 0.030, 0.026, RED, 'shell', (0, 0, 1))
    # the rules, struck with a brush along a lath: no two quite of one width
    F = shift(0, 0, FACE)
    for k in range(1, COLS):
        x = -inner + CELL[0] * k
        lines(b, F, [((x, LOW + 0.004), (x + 0.003 * (r.random() - 0.5), HIGH - HEAD))], 0.009 + 0.004 * r.random(), 'stone-paint-red', proud=0.0016)
    for k in range(1, ROWS):
        y = LOW + CELL[1] * k
        lines(b, F, [((-inner + 0.03, y), (0.1, y + 0.003 * (r.random() - 0.5))), ((0.08, y), (inner - 0.03, y))], 0.008 + 0.003 * r.random(), 'stone-paint-red', proud=0.0016)
    run(b, 'plank', (-inner, HIGH - HEAD, 0.042), (inner, HIGH - HEAD, 0.042), 0.028, 0.030, RED, 'shell', (0, 0, 1))
    # the heads of the columns: a painted board on two hooks each, a picture on it
    for k, sign in enumerate(SIGNS):
        S = shift(-inner + CELL[0] * (k + 0.5), HIGH - 0.092, FACE + 0.016) @ rot('z', 1.6 * math.sin(4.1 * k + 1)) @ rot('x', -3)
        board(b, (-0.150, 0, 0), (0.150, 0, 0), 0.128, 0.016, ('stone-paint-blue', 'stone-paint-green')[k % 2], (0, 0, 1), M=S)
        nails(b, [(s * 0.115, 0.050, 0.008) for s in (-1, 1)], 'z', 0.8, M=S)
        E = S @ shift(0, 0, 0.0085)
        lines(b, E, sign, 0.0075, 'stone-petal-white', proud=0.0016, size=0.92)
        lines(b, E, sign, 0.0060, 'lit-cyan' if k < 5 else 'lit-magenta', 'night', 0.0035, 0.92)
    # a hole to a square, and the pegs. A square by the clerk's hand is left for the one in it
    holes = rot('x', 90)
    for i in range(COLS):
        for j in range(ROWS):
            x, y = cell(i, j)
            put(b, 'y-hole', shift(x, y, FACE) @ holes)
            done = (i + 0.6 * j) / (COLS + 1.5) + 0.25 * tkit.h((i, j), 97) / 97
            if done >= 0.78:
                continue
            c = min(3, int(done * 4.4))
            M = shift(x, y, FACE - 0.004) @ rot('x', 4 * (r.random() - 0.5)) @ rot('y', 9 * (r.random() - 0.5)) @ holes @ rot('y', 360 * r.random()) @ sized(1.12)
            put(b, 'y-shank', M)
            put(b, 'y-head%d' % ((i + 2 * j) % 3), M, PEGS[c], 'day')
            put(b, 'y-gem', M @ sized(1.06), GEMS[c], 'night')
    # notes pinned beside their pegs; what is on them is a few rules
    for i, j, dx, tilt, mat in ((0, 2, 0.085, 4, 'stone-paper'), (2, 0, -0.10, -5, 'stone-paper'), (3, 4, 0.09, 3, 'stone-paper'), (4, 1, -0.02, -3, 'stone-paper')):
        x, y = cell(i, j)
        N = shift(x + dx, y + 0.085, FACE + 0.001) @ rot('z', tilt)
        put(b, 'y-note', N @ sized(0.92, 0.92, 1), mat)
        nails(b, [(0, -0.012, 0.004)], 'z', 0.75, M=N)
        lines(b, N @ shift(0, 0, 0.0046), [((-0.045, -0.045), (0.040, -0.045))], 0.008, 'stone-paint-red', proud=0.0008)
    # a shelf: a bowl of pegs waiting, chalk, a rag over its edge; the chalk that is used hangs on a cord
    board(b, (-WIDE / 2 + 0.06, 0.716, 0.150), (WIDE / 2 - 0.06, 0.716, 0.150), 0.215, 0.034, WORN)
    run(b, 'plank', (-WIDE / 2 + 0.06, 0.740, 0.262), (WIDE / 2 - 0.06, 0.740, 0.262), 0.044, 0.014, GREY, 'shell', (0, 0, 1))
    for x in (-0.95, 0.0, 0.95):
        hewn(b, (x, 0.70, 0.22), (x, 0.52, 0.02), 0.045, 0.05, GREY)
        hewn(b, (x, 0.76, -0.01), (x, 0.46, -0.01), 0.075, 0.05, WORN, (0, 0, 1))
    top = 0.733
    put(b, 'y-pot', shift(0.82, top, 0.145) @ sized(1.75, 0.62, 1.6))
    for k in range(6):
        a = 2.4 * k
        M = shift(0.82 + 0.036 * math.sin(a), top + 0.042 + 0.012 * (k // 4), 0.145 + 0.036 * math.cos(a)) @ rot('y', 77 * k) @ rot('x', 72) @ shift(0, -0.05, 0)
        put(b, 'y-shank', M)
        put(b, 'y-head%d' % (k % 3), M, PEGS[k % 4], 'day')
        put(b, 'y-gem', M, GEMS[k % 4], 'night')
    for k, x in enumerate((0.42, 0.50, 0.55)):
        run(b, 'post', (x, top + 0.009, 0.13), (x + 0.055, top + 0.009, 0.15 + 0.02 * k), 0.017, 0.017, 'stone-petal-white', 'shell', (0, 1, 0))
    tool(b, 'maul', place(-0.20, top + 0.035, 0.14, 74) @ rot('z', 90) @ shift(0, -0.15, 0), 0.8)
    put(b, 'y-canvas', shift(-0.72, top + 0.012, 0.275) @ sized(0.50, 0.62, 0.72), 'stone-cloth-red')
    rope(b, [(1.13, HIGH - 0.23, 0.075), (1.135, 1.80, 0.074), (1.12, 1.36, 0.076)], 0.0042)
    run(b, 'post', (1.12, 1.37, 0.076), (1.118, 1.30, 0.078), 0.018, 0.018, 'stone-petal-white', 'shell', (0, 0, 1))
    # the roof: a ridge on the posts, rafters, boards, a hundred small pan tiles
    ridge = 2.93
    fall = 33
    hewn(b, (-WIDE / 2 - 0.24, ridge - 0.10, 0), (WIDE / 2 + 0.24, ridge - 0.10, 0), 0.10, 0.12, WORN, (0, 0, 1))
    for s in (-1, 1):
        hewn(b, (s * WIDE / 2, 2.64, 0), (s * WIDE / 2, ridge - 0.12, 0), 0.12, 0.12, WORN)
        hewn(b, (-WIDE / 2 - 0.22, 2.665, s * 0.40), (WIDE / 2 + 0.22, 2.665, s * 0.40), 0.075, 0.085, GREY, (0, 1, 0))
        for k in range(8):
            x = -WIDE / 2 - 0.16 + (WIDE + 0.32) * k / 7
            run(b, 'post', (x, ridge - 0.055, s * 0.02), (x, ridge - 0.055 - math.tan(math.radians(fall)) * 0.58, s * 0.60), 0.052, 0.050, WORN if k % 2 else GREY)
        side = shift(0, ridge + 0.005, 0) @ rot('y', 0 if s > 0 else 180) @ rot('x', fall)
        for k in range(3):
            board(b, (-WIDE / 2 - 0.27, -0.028, 0.12 + 0.215 * k), (WIDE / 2 + 0.27, -0.028, 0.12 + 0.215 * k), 0.208, 0.020, (WORN, GREY, WORN)[k], (0, 1, 0), M=side)
        for row in range(3):                                           # laid from the eave up, one slipped, one gone at the back
            for k in range(18):
                if s < 0 and row == 0 and k == 12:
                    continue
                x = -1.445 + 0.170 * k
                slip = 0.05 if (s, row, k) == (1, 0, 13) else 0.006 * r.random()
                put(b, 'y-tile', side @ shift(x, 0.020 + 0.004 * r.random(), 0.685 - 0.215 * row + slip) @ rot('y', 180 + (6 if slip > 0.04 else 1.2 * (r.random() - 0.5))) @ rot('x', -3.4), 'stone-tile')
    for k in range(13):
        put(b, 'y-ridge', shift(-1.44 + 0.24 * k, ridge + 0.012, 0) @ rot('z', 1.5 * (r.random() - 0.5)), 'stone-tile')
    # after hours: a lantern out over whoever reads
    m.add(IRON, tkit.tube([(0, 2.80, 0.05), (0, 2.76, 0.46), (0, 2.70, 0.80), (0, 2.66, 0.86), (0, 2.625, 0.84)], 0.011, 5), 'night')
    fronts.lantern(m, shift(0, 2.60, 0.84), 'night', 100.0, size=1.0, kind=2)
    kit.mushrooms(b, ((-1.38, 0.20, 1.6), (-1.46, 0.10, 1.0), (1.40, -0.16, 1.2)), 0.0, ('m', 'c', 'v', 'c', 'm'))
    kit.done(b)
    return m


# -- the cart of tools

def kit_cart():
    """A handcart drawn up with all it takes to start work on bare ground: every tool in its place, ready to go. Its shafts toward +z."""
    m = tkit.Model('kit-cart')
    b = Lay(m, 'kit-cart')
    for s in (-1, 1):                                                  # ten spokes in eight felloes, a tyre, a hub bound twice: the crane's own rim, small
        A = shift(s * 0.715, 0.56, 0) @ rot('x', 20 if s > 0 else 47)
        for k in range(8):
            put(b, 'y-felloe', A @ rot('x', 45 * k) @ sized(0.62, 0.273, 0.273), WORN)
        for k in range(10):
            pole(b, (0, 0.05, 0), (0, 0.515, 0), 0.024, WORN, M=A @ rot('x', 36 * k))
        put(b, 'y-hoop', A @ rot('z', 90) @ sized(0.554, 0.074, 0.554))
        pole(b, (-0.13, 0, 0), (0.13, 0, 0), 0.085, WORN, M=A)
        for x in (-0.09, 0.09):
            put(b, 'y-hoop', A @ shift(x, 0, 0) @ rot('z', 90) @ sized(0.084, 0.026, 0.084))
    deck = 0.690
    rod(b, (-0.86, 0.56, 0), (0.86, 0.56, 0), 0.026)
    hewn(b, (-0.62, 0.575, 0), (0.62, 0.575, 0), 0.10, 0.10, GREY, (0, 1, 0))
    for s in (-1, 1):
        hewn(b, (s * 0.42, 0.632, -1.14), (s * 0.42, 0.632, 1.02), 0.075, 0.080, WORN, (0, 1, 0))
        P = [(s * 0.42, 0.64, 0.85), (s * 0.41, 0.66, 1.30), (s * 0.385, 0.72, 1.80), (s * 0.375, 0.735, 2.28)]
        m.add(WORN, tkit.tube([tuple(p) for p in tkit.kit.spline(P, 2)], [0.040, 0.039, 0.037, 0.034, 0.031, 0.028, 0.025], 7))
        put(b, 'y-bind', shift(s * 0.377, 0.733, 2.12) @ rot('x', 88) @ sized(0.029, 0.16, 0.029))
        hewn(b, (s * 0.40, 0.655, 1.30), (s * 0.45, 0.0, 1.42), 0.055, 0.050, GREY)
    rod(b, (-0.45, 0.722, 2.02), (0.45, 0.722, 2.02), 0.019, WORN)
    hewn(b, (-0.47, 0.22, 1.385), (0.47, 0.22, 1.385), 0.045, 0.035, WORN, (0, 1, 0))
    for k in range(7):                                                 # its floor, one board newer than the rest
        z = -1.05 + 0.325 * k
        board(b, (-0.62, deck - 0.016, z), (0.62, deck - 0.016, z), 0.316, 0.032, (GREY, WORN, GREY, WORN, 'stone-timber', GREY, WORN)[k])
    for s in (-1, 1):                                                  # its sides: stakes, two boards with daylight between
        for z in (-1.10, -0.36, 0.36, 0.98):
            hewn(b, (s * 0.60, 0.60, z), (s * 0.635, 1.06, z), 0.050, 0.045, WORN, (1, 0, 0))
            nails(b, [(s * 0.666, 0.88, z)], 'x' if s > 0 else '-x', 1.4)
        for y, w in ((0.795, 0.150), (0.965, 0.125)):
            board(b, (s * (0.588 + 0.02 * (y > 0.9)), y, -1.16), (s * (0.588 + 0.02 * (y > 0.9)), y + 0.004, 1.03), w, 0.024, GREY if (y > 0.9) == (s > 0) else 'stone-paint-green', (1, 0, 0))
    for z in (-1.13, 1.0):
        for y, w in ((0.795, 0.150), (0.965, 0.125)):
            board(b, (-0.60, y, z), (0.60, y, z), w, 0.024, 'stone-paint-green' if y < 0.9 else GREY, (0, 0, 1))
    # the rack at its tail: two posts, two rails, a leather loop for each haft; heads up, no two of a kind
    for s in (-1, 1):
        hewn(b, (s * 0.555, deck, -1.02), (s * 0.555, 1.62, -1.02), 0.060, 0.060, WORN)
        rope(b, [(s * 0.555, 1.56, -1.0), (s * 0.60, 1.05, -0.42)], 0.007)
    for y in (1.24, 1.56):
        hewn(b, (-0.60, y, -1.05), (0.60, y, -1.05), 0.055, 0.045, GREY, (0, 1, 0))
    rack_ = (('shovel', -0.46, 0.0, 5, 0.94), ('pick', -0.27, 0.36, 0, 1.0), ('broom', -0.08, 0.86, 0, 1.0), ('sledge', 0.12, 0.42, 80, 1.05), ('hoe', 0.34, 0.0, 200, 0.92), ('axe', 0.50, 0.46, 30, 1.0))
    for name, x, up, yaw, s in rack_:
        tool(b, name, shift(x, deck + 0.02 + max(0.0, up), -0.945) @ rot('x', -3.2) @ rot('z', 2.4 * math.sin(9 * x)) @ rot('y', yaw), s, None if x < 0.2 else GREY)
    rod(b, (0.02, 1.53, -1.09), (0.02, 1.20, -1.09), 0.0018, 'stone-paper')
    put(b, 'y-bob', shift(0.02, 1.20, -1.09))
    # a carpenter's box with a bar to carry it by: a saw through it, trowels, chisels standing in their holes
    X = place(-0.24, deck, -0.42, 86)
    for s in (-1, 1):
        board(b, (-0.33, 0.085, s * 0.125), (0.33, 0.085, s * 0.125), 0.150, 0.018, WORN, (0, 0, 1), M=X)
        m.add(RED, geo(prism([(-0.125, 0), (0.125, 0), (0.125, 0.16), (0.035, 0.30), (0.025, 0.345), (-0.025, 0.345), (-0.035, 0.30), (-0.125, 0.16)], -0.010, 0.010, 'z')).xf(X @ shift(s * 0.32, 0.008, 0) @ rot('y', 90)))
    board(b, (-0.32, 0.012, 0), (0.32, 0.012, 0), 0.25, 0.018, GREY, M=X)
    rod(b, (-0.335, 0.315, 0), (0.335, 0.315, 0), 0.0145, WORN, M=X)
    tool(b, 'saw', X @ shift(-0.20, 0.155, 0.055) @ rot('z', 12), 0.95)
    tool(b, 'trowel', X @ shift(0.12, 0.165, -0.04) @ rot('y', 70) @ rot('z', 24))
    for k in range(4):
        tool(b, 'paring', X @ shift(0.02 + 0.055 * k, 0.24, 0.092) @ rot('z', -96) @ rot('x', 12 * k), 0.9, WORN)
    tool(b, 'hammer', X @ shift(0.24, 0.05, -0.05) @ rot('z', 18))
    # two pails, a coil of new rope, stakes, a sack of lime with its neck tied, a sheet over the side
    kit.tub(b, shift(0.30, deck, -0.28), 0.165, 0.26, 'stone-plaster', 0.55, (WORN, GREY), flare=1.14, bail=True)
    tool(b, 'trowel', shift(0.28, deck + 0.268, -0.31) @ rot('y', 120), 0.95)
    kit.tub(b, shift(-0.38, deck, 0.60), 0.150, 0.24, None, 0.5, (GREY, WORN), flare=1.14, bail=True)
    for k in range(5):                                                 # stakes for setting out, their heads painted
        a, top = 0.9 * k, deck + 0.42 + 0.03 * (k % 3)
        run(b, 'post', (-0.38 + 0.05 * math.sin(a), deck + 0.04, 0.60 + 0.05 * math.cos(a)), (-0.38 + 0.13 * math.sin(a), top, 0.60 + 0.12 * math.cos(a)), 0.026, 0.022, (FRESH, WORN)[k % 2])
        run(b, 'post', (-0.38 + 0.1216 * math.sin(a), top - 0.036, 0.60 + 0.1128 * math.cos(a)), (-0.38 + 0.1306 * math.sin(a), top + 0.004, 0.60 + 0.1206 * math.cos(a)), 0.028, 0.024, RED)
    for k in range(3):
        put(b, 'y-coil', shift(0.31, deck + 0.066 * k, 0.60) @ rot('y', (130, 215, 170)[k]) @ sized(0.92 - 0.04 * k))
    kit.tub(b, shift(0.0, deck, 0.18), 0.17, 0.30, 'stone-plaster', 0.86, (WORN, GREY), flare=1.05)
    put(b, 'y-crow', shift(0.52, deck + 0.02, -0.55) @ rot('x', 82) @ rot('y', 100))

    put(b, 'y-canvas', shift(0.645, 1.045, 0.26) @ rot('y', 90) @ sized(1.0, 1.05, 0.9), 'stone-cloth-violet')
    put(b, 'y-jug', place(0.02, deck, 0.80, 205) @ sized(0.95), 'stone-glaze-green')
    kit.wedge(b, shift(0.72, 0, 0.42), 0.11, 0.13, 0.20, GREY)
    kit.wedge(b, shift(0.72, 0, -0.42) @ rot('y', 180), 0.11, 0.13, 0.20, WORN)
    # after hours: what a mole takes to work. Its lamp is at the shafts' end of the load; the brazier beside it lights the rest
    pole(b, (0.54, deck, 0.95), (0.54, 1.66, 0.95), 0.020, GREY, 'night')
    rod(b, (0.54, 1.62, 0.95), (0.36, 1.62, 1.02), 0.008, IRON, 'night')
    fronts.lantern(m, shift(0.36, 1.60, 1.02), 'night', 110.0, size=1.0, kind=1)
    for x, z, s, mat in ((0.18, 0.80, 1.15, 'lit-phial-cyan'), (0.34, 0.86, 0.95, 'lit-phial-amber'), (0.46, 0.80, 1.3, 'lit-phial-magenta')):
        kit.phial(b, place(x, deck + 0.002, z, 60 * x) @ sized(s), mat)
    for z, key in ((-0.62, 'bind'), (-0.46, 'horn')):
        lines(b, shift(0.612, 0.795, z) @ rot('y', 90), kit.RUNES[key], 0.010, 'lit-cyan', 'night', 0.006, 0.10)
    kit.mushrooms(b, ((-0.36, 0.58, 1.1), (-0.44, 0.64, 0.8), (-0.34, 0.68, 0.6)), deck + 0.12, ('c', 'm'))
    kit.done(b)
    return m
