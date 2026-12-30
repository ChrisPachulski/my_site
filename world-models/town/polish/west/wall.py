# The town wall from its own side: what is in its arches and along its foot, the towers with their doors and guard posts, the stairs, the walk's rail,
# the fire baskets and the lamps. The wall's stones, arches, flags and merlons are civic.py's. Each function gives a tkit.Model: a tower, a stair,
# a basket and a lamp in their own frames, dress() and rail() in the town's.
import math

import bpy  # noqa: F401
import numpy as np

import civic
import flora
import parts
import props
import sculpt
import tkit
from polish import fresco, fronts, market, square, trades, walls
from polish.square import jug, lay, made, size
from polish.west.kit import candles, climb, garland, glow_ring, lion, moss, thin, whole
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

STONE, WOOD, DARK, WORN, GREY, IRON, ROPE = 'stone-travertine', 'stone-timber', 'stone-timber-dark', 'stone-wood-worn', 'stone-wood-grey', 'stone-iron', 'stone-rope'
TOWER = dict(w=5.2, d=3.3, h=6.52)
WALK = 6.52


def pole(a, b, r, r2=None, n=7):
    """A round timber, a little out of true."""
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    mid = (a + b) / 2 + 0.006 * np.array([math.sin(7 * a[0] + a[2]), math.sin(5 * b[1]), math.cos(9 * a[1] + b[0])])
    return tube([tuple(a), tuple(mid), tuple(b)], [r, (r + (r2 or r)) / 2, r2 or r], n)


def timber(x0, x1, y0, y1, z0, z1):
    """A squared timber with its arrises planed off."""
    return block(x0, x1, y0, y1, z0, z1, bevel=0.016)


def hung_ring(r=0.055, thick=0.009):
    """A ring in a boss, at the origin, facing +z."""
    return join(move(turn(lathe([(0, 0), (0.030, 0), (0.026, 0.012), (0.010, 0.020), (0, 0.022)], 12), 'x', 90), 0, 0, 0), move(turn(market.torus(r, thick, 18, 6), 'x', 84), 0, -r + 0.004, 0.020))


# -- the towers

def core():
    """A tower on the wall's town side, solid to the walk, a roofed guard post on top: what is alike in all four. Its back is the wall's inner face."""
    m = tkit.Model('wall-tower')
    w, d, h = TOWER['w'], TOWER['d'], TOWER['h']
    m.add('stone-tufa', tkit.dice(block(-w / 2, w / 2, -0.3, h - 0.12, 0, d, bevel=0.03), 1.8))
    bands = [[(-0.05, h - 0.30), (0.05, h - 0.30), (0.08, h - 0.24), (0.16, h - 0.16), (0.16, h - 0.02), (0.13, h), (-0.05, h)], [(-0.05, 3.26), (0.05, 3.26), (0.09, 3.34), (0.09, 3.46), (0.05, 3.52), (-0.05, 3.55)]]
    for prof in bands:
        m.add(STONE, geo(tkit.ring_moulding(prof, -w / 2, w / 2, -0.4, d)))
    quoin = [made(('west-quoin', k), walls.corner_stone, a, b, 40 + k) for k, (a, b) in enumerate(((0.62, 0.36), (0.34, 0.60)))]
    for s in (-1, 1):
        for k in range(12):
            y = 0.42 + 0.48 * k if k < 6 else 3.56 + 0.44 * (k - 6)
            lay(m, STONE, quoin[k % 2 if s > 0 else 1 - k % 2], [place(s * w / 2, y, d, 180 if s > 0 else 90) @ size(1, (0.47 if k < 6 else 0.43) / 0.352, 1)])
    foot = [made(('west-foot', k), walls.stone, long, 0.44, 0.20, 60 + k, 3, 1.4) for k, long in enumerate((1.30, 1.05, 0.90))]
    for T, spots in ((shift(0, -0.06, d), ((-1.95, 0), (-0.02, 1), (1.10, 2), (2.10, 1))), (place(w / 2, -0.06, d / 2, 90), ((-1.0, 0), (0.18, 1), (1.12, 2))), (place(-w / 2, -0.06, d / 2, 270), ((-1.1, 1), (-0.1, 2), (0.98, 0)))):
        for x, k in spots:
            lay(m, STONE, foot[k], [T @ shift(x, 0, -0.02)])
    for x, y in ((1.35, 1.1), (1.35, 4.2), (-1.35, 4.2)):              # the loops: a slit that widens inward, let into one cut stone
        lay(m, 'stone-dark', made('west-loop-hole', block, -0.055, 0.055, 0.06, 1.02, -0.02, 0.050), [shift(x, y, d)])
        lay(m, STONE, made('west-loop', loop), [shift(x, y, d)])
    post(m)
    return m


def loop():
    out = [prism([(s * 0.052, -0.02), (s * 0.150, 0.062), (s * 0.235, 0.062), (s * 0.25, 0.046), (s * 0.25, -0.02)], 0.0, 1.08, 'y') for s in (-1, 1)]
    out += [block(-0.27, 0.27, 1.05, 1.22, -0.02, 0.075, bevel=0.014), block(-0.30, 0.30, -0.11, 0.035, -0.02, 0.095, bevel=0.018), block(-0.16, 0.16, 0.50, 0.60, -0.01, 0.052, bevel=0)]
    return join(*out)


def post(m):
    """The guard post: chamfered posts on stones, a breast rail over boards and crossed laths, a horn to blow on a strap, and a roof on braces."""
    w, d, h = TOWER['w'], TOWER['d'], TOWER['h']
    m.add('stone-paving', tkit.slab_grid(-w / 2 + 0.05, w / 2 - 0.05, 0.05, d - 0.05, h + 0.012, 6, 4, thick=0.05, joint=0.015, seed='tower'))
    px, z0, z1 = w / 2 - 0.2, 0.32, d - 0.2
    legs = [(-px, z1), (0, z1), (px, z1), (-px, z0), (px, z0)]

    def leg():
        """Square at its foot and its head, its corners taken off between."""
        a, c = 0.095, 0.032
        ring = lambda q, y: [(q, y, a), (a, y, q), (a, y, -q), (q, y, -a), (-q, y, -a), (-a, y, -q), (-a, y, q), (-q, y, a)]
        return tkit.loft([ring(a - 0.004, 0.10), ring(a - 0.004, 0.40), ring(a - c, 0.47), ring(a - c, 1.62), ring(a - 0.004, 1.69), ring(a - 0.004, 2.35)])
    lay(m, WORN, made('west-leg', leg), [shift(x, h, z) for x, z in legs])
    lay(m, STONE, made('west-pad', lambda: tkit.loft([[(sx * q, y, sz * q) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))] for q, y in ((0.150, -0.01), (0.150, 0.085), (0.125, 0.11), (0.0, 0.112))])), [shift(x, h, z) for x, z in legs])
    m.add(WOOD, [timber(-px - 0.16, px + 0.16, h + 2.30, h + 2.48, z - 0.09, z + 0.09) for z in (z0, z1)] + [timber(x - 0.09, x + 0.09, h + 2.30, h + 2.48, z0, z1) for x in (-px, 0, px)])
    knee = made('west-knee', curved_brace)
    lay(m, WORN, knee, [place(x, h + 1.70, z, yaw) for x, z, yaw in ((-px, z1, 0), (0, z1, 0), (0, z1, 180), (px, z1, 180), (-px, z1, 90), (px, z1, 90), (-px, z0, 270), (px, z0, 270))])
    rail_ = lambda a, b: prism([(-0.075, 0.90), (-0.075, 0.95), (-0.045, 0.985), (0.045, 0.985), (0.075, 0.95), (0.075, 0.90)], a, b, 'x')
    runs = [(shift(0, h, z1), -px + 0.09, -0.09), (shift(0, h, z1), 0.09, px - 0.09), (place(-px, h, 0, 90), -z1 + 0.09, -z0 - 0.09), (place(px, h, 0, 90), -z1 + 0.09, -z0 - 0.09)]
    lath = made('west-lath', lambda: tkit.planks(-0.047, 0.047, 0, 1, 0, thick=0.020, count=1, gap=0, bevel=0.004))
    boards_, laths = [], []
    for T, a, b in runs:
        m.add(WORN, geo(rail_(a, b)).xf(T))
        m.add(WOOD, geo(join(timber(a, b, 0.08, 0.15, -0.04, 0.04), timber(a, b, 0.50, 0.555, -0.035, 0.035))).xf(T))
        n = round((b - a) / 0.165)
        r = tkit.rng(('post-boards', round(a, 2)))
        boards_ += [T @ shift(a + (b - a) * (k + 0.5) / n, 0.13, 0.002 * r.gauss(0, 1)) @ size(1.68, 0.40 - 0.02 * r.random(), 1.3) for k in range(n)]
        cells = max(2, round((b - a) / 0.40))
        for k in range(cells):                                     # over them crossed laths: what is outside is seen, and light comes in
            x0, wide = a + (b - a) * k / cells, (b - a) / cells
            for s in (-1, 1):
                long, lean = math.hypot(wide, 0.345), math.degrees(math.atan2(wide, 0.345))
                laths.append(T @ shift(x0 + (0 if s > 0 else wide), 0.553, 0.012 * s) @ rot('z', -s * lean) @ size(0.42, long, 0.8))
    lay(m, WOOD, lath, boards_)
    lay(m, GREY, lath, laths)
    parts.roof_tile(m, -px, px, z0, z1, h + 2.48, pitch=26, style='hip', over=0.45, layer='day', seed='tower', antefix=False)
    parts.roof_slate(m, -px, px, z0, z1, h + 2.48, pitch=50, style='hip', over=0.35, layer='night', seed='tower', timber=False)
    # to call the others with: an ox's horn, bound in bronze at its lip and its mouth, on a strap from the middle of the roof
    H = shift(0, h + 1.90, (z0 + z1) / 2)
    curl = sculpt.curve([(-0.215, 0.120, 0.0), (-0.165, 0.030, 0.012), (-0.060, -0.045, 0.016), (0.070, -0.040, 0.008), (0.175, 0.045, 0.0)], 4)
    fat = [0.012 + 0.046 * (k / (len(curl) - 1)) ** 1.25 for k in range(len(curl))]
    m.add('stone-horn', geo(tube(curl, fat, 12)).xf(H))
    m.add('stone-bronze', geo(join(tube([curl[-2], curl[-1]], [fat[-2] + 0.004, fat[-1] + 0.006], 14), tube([curl[0], curl[1]], [0.017, 0.0165], 10))).xf(H))
    m.add('stone-leather', geo(join(*[tube([curl[k], (0.45 * curl[k][0], 0.235, 0.004), (0, 0.43, 0)], 0.0085, 5) for k in (3, 13)], *[move(turn(market.torus(fat[k] + 0.005, 0.0075, 12, 4), 'z', 90), *curl[k]) for k in (3, 13)])).xf(H))
    # the watch's bench with its legs let through, spears in a rack
    m.add(WORN, [prism([(z1 - 0.50, h + 0.435), (z1 - 0.50, h + 0.465), (z1 - 0.488, h + 0.478), (z1 - 0.15, h + 0.478), (z1 - 0.14, h + 0.465), (z1 - 0.14, h + 0.435)], px - 1.62, px - 0.22, 'x')] + [pole((px - x, h, z1 - 0.32 + s * 0.15), (px - x, h + 0.485, z1 - 0.32 + s * 0.10), 0.026, 0.020, 9) for x in (1.42, 0.40) for s in (-1, 1)])
    m.add(WOOD, [timber(-px + 0.10, -px + 0.78, h + 1.12, h + 1.18, z1 - 0.20, z1 - 0.10), timber(-px + 0.10, -px + 0.78, h + 0.02, h + 0.09, z1 - 0.26, z1 - 0.10)])
    spear = made('west-spear', lambda: tube([(0, 0, 0), (0, 0.9, 0), (0, 2.02, 0)], [0.013, 0.015, 0.011], 8))
    head = made('west-spearhead', lambda: tkit.loft([[(x, y, 0), (0, y, t), (-x, y, 0), (0, y, -t)] for x, y, t in ((0.014, 1.96, 0.014), (0.013, 2.06, 0.013), (0.036, 2.13, 0.009), (0.026, 2.24, 0.007), (0.002, 2.34, 0.001))]))
    stand_ = [shift(-px + 0.20 + 0.155 * k, h + 0.05, z1 - 0.17) @ rot('x', 1.5) @ rot('z', (1.5, -1, 0.6, -1.6)[k]) for k in range(4)]
    lay(m, WORN, spear, stand_)
    lay(m, IRON, head, stand_)


def post_day():
    """What the sunlit flags throw back up under a guard post's roof."""
    m = tkit.Model('post-day')
    m.light((0.2, TOWER['h'] + 1.3, 1.7), 'lit-window', 60.0, 0.1, 'day')
    return m


def curved_brace():
    """A knee: cut from a bough that grew so."""
    line = [(0.05, 0.0), (0.075, 0.22), (0.17, 0.40), (0.33, 0.53), (0.56, 0.60)]
    out, inn = [], []
    for i, (x, y) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        q = math.hypot(dx, dy)
        out.append((x - dy / q * 0.045, y + dx / q * 0.045))
        inn.append((x + dy / q * 0.045, y - dx / q * 0.045))
    return prism(out + inn[::-1], -0.045, 0.045, 'z', 0.008)


LEAVES = 'stone-paint-green', 'stone-paint-red', 'stone-wood-worn', 'stone-paint-blue'


def tower(k=0):
    """What is one tower's own: its door in its own paint, its number, what stands by it and in the post over it. k is its place in west.py's TOWERS."""
    m = tkit.Model('tower-own')
    d, h = TOWER['d'], TOWER['h']
    paint = LEAVES[k]
    G = shift(-0.90, 0, d)                                         # the door, 1.12 by 2.06
    half, tall = 0.56, 2.02
    st = []
    for s in (-1, 1):
        side = [(s * (half + a), b) for a, b in ((-0.004, -0.05), (-0.004, 0.10), (0.012, 0.115), (0.090, 0.115), (0.100, 0.135), (0.190, 0.140), (0.205, 0.120), (0.205, -0.02))]
        st.append(prism(side, 0.10, tall + 0.10, 'y'))
        st.append(move(walls.scroll_bracket(0.18, 0.26, 0.13, False), s * (half + 0.11), tall + 0.42, 0.06))
    lintel = [(-0.05, tall + 0.10), (0.125, tall + 0.10), (0.145, tall + 0.13), (0.145, tall + 0.36), (0.16, tall + 0.40), (-0.05, tall + 0.40)]
    hood = [(-0.05, tall + 0.40), (0.24, tall + 0.40), (0.28, tall + 0.43), (0.30, tall + 0.48), (0.16, tall + 0.56), (-0.05, tall + 0.60)]
    st += [prism(lintel, -half - 0.21, half + 0.21, 'x'), prism(hood, -half - 0.30, half + 0.30, 'x')]
    m.add(STONE, geo(join(*st)).xf(G))
    m.add(STONE, walls.dished(1.56, 0.17, 0.44, 0.045).xf(G @ shift(0, -0.05, 0.02)))
    leaf = [walls.leaf_boards(half - 0.004, tall - 0.04).xf(G @ shift(s * (half - 0.004), 0.12, 0.045) @ np.diag([-s, 1.0, 1.0, 1.0])) for s in (-1, 1)]
    m.add(paint, tkit.merge(leaf))
    m.add(IRON, tkit.merge([walls.strap(half * 0.9).xf(G @ shift(s * (half - 0.01), 0.12 + y, 0.077) @ np.diag([-s, 1.0, 1.0, 1.0])) for s in (-1, 1) for y in (0.36, 1.66)]))
    lay(m, IRON, walls.nail(0.017, 0.014), [G @ shift(s * x, 0.12 + y, 0.078) for s in (-1, 1) for y in (0.10, 0.94, 1.30) for x in (0.10, 0.24, 0.38, 0.49)])
    boss = made('west-boss', lambda: turn(lathe([(0.078, 0), (0.074, 0.012), (0.052, 0.010), (0.046, 0.022), (0.022, 0.034), (0, 0.036)], 14), 'x', 90))
    lay(m, 'stone-bronze', boss, [G @ shift(s * 0.28, 1.36, 0.076) for s in (-1, 1)])
    lay(m, 'stone-bronze', made('west-ring', hung_ring, 0.060, 0.0095), [G @ shift(s * 0.28, 1.335, 0.135) for s in (-1, 1)])
    m.add(IRON, geo(join(block(0.03, 0.115, 0.84, 0.985, 0.078, 0.090, bevel=0.004), tube([(0.07, 0.945, 0.095), (0.07, 0.90, 0.095)], 0.009, 5))).xf(G))
    # its number, cut in a bronze plate over the hood: a stroke more for each
    M = shift(0.62, 2.30, d)
    lay(m, STONE, made('west-plate-frame', block, -0.30, 0.30, -0.19, 0.19, -0.02, 0.05, 0.014), [M])
    lay(m, 'stone-bronze', made('west-plate', block, -0.245, 0.245, -0.135, 0.135, 0.04, 0.064, 0.008), [M])
    lay(m, 'stone-soot', made('west-stroke', block, -0.013, 0.013, -0.085, 0.085, 0.062, 0.067, 0.0), [M @ shift(0.066 * (j - k / 2), 0, 0) for j in range(k + 1)], 'day')
    lay(m, 'lit-cyan', made('west-stroke', block, -0.013, 0.013, -0.085, 0.085, 0.062, 0.067, 0.0), [M @ shift(0.066 * (j - k / 2), 0, 0) for j in range(k + 1)], 'night')
    arm = tkit.Model('west-arm')                                  # the same bracket on all four: fronts.py would give each its own
    fronts._hung['west-arm'] = 0
    fronts.bracket_lantern(arm, shift(0, 0, d), 0.38, 3.05, 'night', out=0.85, watts=143.0)
    m.take(arm)
    # what stands by the door
    if k in (0, 2):                                                # a bench for whoever is off watch, a jug on it
        B = place(1.52, 0, d + 0.30)
        lay(m, STONE, made('west-bench', lambda: join(prism([(-0.21, 0.37), (-0.21, 0.44), (-0.18, 0.465), (0.18, 0.465), (0.21, 0.44), (0.21, 0.37)], -0.72, 0.72, 'x'), *[block(x - 0.10, x + 0.10, -0.05, 0.38, -0.17, 0.17, bevel=0.02) for x in (-0.46, 0.46)])), [B])
        jug(m, B @ shift(0.42, 0.465, 0.02) @ rot('y', 200), 'stone-glaze-green' if k else 'stone-clay', 0.9)
    else:                                                          # a cask with a cup on it, and a broom
        cask(m, place(1.55, 0, d + 0.42, 30 * k))
        lay(m, WORN, made('west-broomstick', lambda: tube([(0, 0.34, 0), (0, 1.0, 0), (0, 1.55, 0)], [0.014, 0.013, 0.011], 8)), [shift(2.18, 0, d + 0.42) @ rot('x', -11)])
        lay(m, 'stone-straw', made('west-broom', lambda: join(*[tube([(0, 0.40, 0), (0.05 * math.sin(a), 0.20, 0.03 * math.cos(a)), (0.10 * math.sin(a), 0.0, 0.055 * math.cos(a))], [0.019, 0.016, 0.009], 3) for a in np.linspace(0, TAU, 9)[:-1]], lathe([(0.02, 0.33), (0.034, 0.35), (0.034, 0.41), (0.02, 0.43)], 9))), [shift(2.18, 0, d + 0.42) @ rot('x', -11)])
    # and in the post: a shield on the middle post, a cup on the bench
    px, z1 = TOWER['w'] / 2 - 0.2, d - 0.2
    S = place(0, h + 1.36, z1 - 0.10, 180)
    face = lathe([(0, 0.105), (0.05, 0.100), (0.22, 0.072), (0.335, 0.022), (0.345, 0.0), (0, 0.0)], 30)
    m.add(paint, geo(turn(face, 'x', 90)).xf(S))
    m.add('stone-bronze', geo(join(turn(market.torus(0.342, 0.014, 30, 6), 'x', 90), move(turn(lathe([(0, 0), (0.095, 0), (0.090, 0.020), (0.060, 0.055), (0, 0.075)], 18), 'x', 90), 0, 0, 0.085))).xf(S))
    lay(m, 'stone-gold', made('west-ray', lambda: prism([(-0.028, 0.115), (0.028, 0.115), (0.010, 0.27), (0, 0.30), (-0.010, 0.27)], 0, 0.012, 'z')), [S @ rot('z', 45 * j) @ shift(0, 0, 0.082) @ rot('x', 15) for j in range(8)])
    lay(m, 'stone-copper', market.made('cup'), [shift(px - 0.62, h + 0.478, z1 - 0.34) @ size(0.95)])
    fronts.lantern(m, place(px - 0.7, h + 2.28, z1 - 0.62, 20), 'night', 90.0, kind=2 * (k % 2))
    if k % 2:                                                      # one watch has a stack of stones to throw, the other apples on the bench
        for j, (x, y, z) in enumerate(((0, 0, 0), (0.23, 0, 0.03), (0.10, 0, 0.21), (0.11, 0.17, 0.08))):
            lay(m, 'stone-tufa', made('west-shot', ball, 0.115, (0, 0.105, 0), 2), [shift(-px + 1.1 + x, h + 0.02 + y, z1 - 0.52 + z)])
    else:
        lay(m, 'stone-fruit-red', market.made('pippin'), [shift(px - 1.16 + 0.09 * j, h + 0.478, z1 - 0.30 + 0.04 * (j % 2)) @ rot('x', 40 * j) for j in range(4)])
    return m


def cloak():
    """A cloak on a nail: gathered at its collar, heavy to its hem."""
    return market.sheet(lambda u, v: ((2 * u - 1) * (0.075 + 0.10 * v ** 0.6), -0.98 * v - 0.05 * math.sin(math.pi * u) * v, 0.03 + (0.012 + 0.045 * v) * (1 + math.sin(u * 17 + 0.7 * math.sin(3 * v)))), 17, 4, 0.010)


def hung(m, cloth, T):
    lay(m, cloth, made('west-cloak', lambda: whole(geo(cloak()))), [T])


def cask(m, T):
    """A standing cask with a cup left on it."""
    stave = made('west-cask', lambda: lathe([(0, 0.02), (0.235, 0.02), (0.240, 0.0), (0.262, 0.0), (0.300, 0.20), (0.312, 0.40), (0.300, 0.60), (0.262, 0.80), (0.240, 0.80), (0.235, 0.765), (0, 0.765)], 26))
    lay(m, WORN, stave, [T])
    lay(m, IRON, made('west-hoop', lathe, [(0.985, -0.022), (1.015, -0.022), (1.022, 0.022), (0.985, 0.022), (0.985, -0.022)], 26), [T @ shift(0, y, 0) @ size(q, 1, q) for y, q in ((0.07, 0.274), (0.22, 0.303), (0.58, 0.303), (0.73, 0.274))])
    lay(m, 'stone-glaze-red', market.made('cup'), [T @ shift(0.07, 0.768, 0.05)])


# -- the stairs

def wall_stair(steps=26, tread=0.32, width=1.6, high=6.52, landing=2.0):
    """A stair up to the wall's walk, its foot at x = 0, climbing along +x against the wall (which is at -z): each step one stone, hollowed where
    feet go; a rope to hold on the wall side, a cut string down the open side with a cupboard shut under it."""
    m = tkit.Model('wall-stair')
    rise, long = high / steps, tread * steps
    prof = [(0.0, -0.3), (0.0, 0.0), (long, high - rise), (long + landing, high - rise), (long + landing, -0.3)]
    m.add('stone-tufa', tkit.dice(prism(prof, -width / 2, width / 2 - 0.10, 'z'), 1.6))
    worn = [made(('west-step', k), walls.dished, width + 0.012, rise + 0.02, tread + 0.05, dip) for k, dip in enumerate((0.030, 0.044, 0.022))]
    for k in range(steps):                                         # a step's own long side is x; here it lies across the stair
        lay(m, STONE, worn[k % 3], [place(tread * (k + 1) + 0.02, rise * k - 0.02, 0, 270)])
    m.add(STONE, block(long, long + landing, high - rise, high, -width / 2, width / 2 + 0.02, bevel=0.02))
    slope = lambda x: rise * x / tread
    band = [(0.10, 0.06), (long + 0.02, slope(long) - 0.10), (long + landing, high - rise - 0.10), (long + landing, high - rise - 0.40), (long + 0.10, slope(long) - 0.42), (0.55, 0.06)]
    m.add(STONE, prism(band, width / 2 - 0.12, width / 2 + 0.035, 'z'))
    # under it, where a man can stand, a shut cupboard in a flat arch
    C = shift(long - 0.62, 0, width / 2 - 0.10)
    m.add(STONE, tkit.merge([geo(v) for v in tkit.voussoirs(1.3, 1.95, 0.2, thick=0.30, n=7, proud=0.13, rise=0.30, bevel=0)] + [geo(block(s * 0.80 - 0.15, s * 0.80 + 0.15, -0.1, 1.95, -0.1, 0.12, bevel=0.016)) for s in (-1, 1)]).xf(C))
    m.add('stone-paint-green', tkit.merge([walls.leaf_boards(0.645, 2.10).xf(C @ shift(s * 0.65, 0.04, 0.035) @ np.diag([-s, 1.0, 1.0, 1.0])) for s in (-1, 1)]))
    m.add(IRON, geo(join(*[prism([(s * 0.63, y - 0.030), (s * 0.12, y - 0.020), (s * 0.07, y), (s * 0.12, y + 0.020), (s * 0.63, y + 0.030)], 0.068, 0.082, 'z') for s in (-1, 1) for y in (0.42, 1.62)])).xf(C))
    m.add(IRON, geo(join(block(-0.26, 0.26, 1.08, 1.13, 0.075, 0.095, bevel=0.004), block(-0.045, 0.045, 0.99, 1.09, 0.09, 0.125, bevel=0.008), tube([(0.028 * math.cos(a), 1.09 + 0.04 * math.sin(a), 0.108) for a in np.linspace(0, math.pi, 7)], 0.007, 5))).xf(C))      # a bar over both, and its padlock
    # a rope through rings on the wall side
    at = lambda x: (x, slope(x) + 1.12, -width / 2 + 0.10)
    xs = [0.5 + 1.50 * k for k in range(6)]
    pts = []
    for a, b in zip(xs, xs[1:]):
        for t in np.linspace(0, 1, 5)[:-1]:
            x, y, z = at(a + (b - a) * t)
            pts.append((x, y - 0.42 * t * (1 - t), z + 0.03 * math.sin(math.pi * t)))
    pts += [at(xs[-1]), (xs[-1] + 0.05, at(xs[-1])[1] - 0.30, -width / 2 + 0.09)]
    m.add(ROPE, tube([(xs[0] - 0.04, at(xs[0])[1] - 0.34, -width / 2 + 0.09), *pts], 0.020, 5))
    lay(m, IRON, made('west-eye', lambda: join(turn(market.torus(0.036, 0.0085, 14, 5), 'x', 0), tube([(0, 0, -0.036), (0, 0, -0.13)], 0.010, 6))), [shift(*at(x)) for x in xs])
    # its first stone: a stump of a post with a worn ball
    lay(m, STONE, made('west-newel', lambda: join(block(-0.13, 0.13, -0.1, 0.78, -0.13, 0.13, bevel=0.022), block(-0.155, 0.155, 0.78, 0.84, -0.155, 0.155, bevel=0.014), ball(0.125, (0, 0.945, 0), 3))), [shift(-0.06, 0, width / 2 - 0.13)])
    fronts.lantern(m, place(-0.06, 1.62, width / 2 - 0.13 + 0.16, 15), 'night', 143.0, size=0.9, kind=2)
    m.add(IRON, tube([(-0.06, 1.05, width / 2 - 0.13), (-0.06, 1.58, width / 2 - 0.13), (-0.06, 1.70, width / 2 - 0.08), (-0.06, 1.68, width / 2 + 0.03)], [0.014, 0.013, 0.011, 0.009], 6))
    return m


# -- the walk

def rail(runs):
    """A rail along the walk's open edge, in the town's frame, runs of (x, z) to (x, z), y the walk's height: squared posts with a worn pole through them and
    a slack rope under it, and on some posts a small lantern after hours."""
    m = tkit.Model('wall-rail')
    posts, bars, ropes, lamps = [], [], [], []
    n_all = 0
    for (ax, az), (bx, bz), y in runs:
        L = math.hypot(bx - ax, bz - az)
        n = max(1, round(L / 2.6))
        yaw = math.degrees(math.atan2(bx - ax, bz - az)) - 90
        for k in range(n + 1):
            t = k / n
            P = place(ax + (bx - ax) * t, y, az + (bz - az) * t, yaw)
            posts.append(P @ rot('z', 1.2 * math.sin(2.9 * n_all)) @ size(1, 1 + 0.035 * math.sin(5.1 * n_all), 1))
            if n_all % 9 == 5:
                lamps.append(P)
            if k < n:
                T = P @ size(L / n, 1, 1)
                bars.append(T if n_all % 2 else T @ shift(1, 0, 0) @ rot('y', 180))
                ropes.append(T)
            n_all += 1

    def upright():
        a, c = 0.052, 0.016
        ring = lambda q, y: [(q - c, y, q), (q, y, q - c), (q, y, -q + c), (q - c, y, -q), (-q + c, y, -q), (-q, y, -q + c), (-q, y, q - c), (-q + c, y, q)]
        return join(tkit.loft([ring(a, -0.08), ring(a, 1.03), ring(a * 0.80, 1.055), ring(a * 0.80, 1.075), ring(a * 1.05, 1.09), ring(a * 1.05, 1.11), ring(a * 0.5, 1.15)]))
    lay(m, WOOD, made('west-upright', upright), posts)
    lay(m, WORN, made('west-pole', lambda: tube([(0.0, 0.95, 0), (0.22, 0.956, 0.006), (0.5, 0.945, 0.012), (0.78, 0.952, 0.004), (1.0, 0.95, 0)], [0.036, 0.040, 0.035, 0.040, 0.036], 7)), bars)
    lay(m, ROPE, made('west-slack', lambda: tube([(t, 0.52 - 0.30 * t * (1 - t), 0) for t in np.linspace(0, 1, 7)], 0.0115, 5, caps=False)), ropes)
    for k, P in enumerate(lamps):
        fronts.lantern(m, P @ shift(0, 1.36, 0.16), 'night', 0, size=0.62, kind=2)
    lay(m, IRON, made('west-crook', lambda: tube([(0, 1.10, 0), (0, 1.40, 0.02), (0, 1.46, 0.09), (0, 1.43, 0.16), (0, 1.375, 0.16)], [0.010, 0.009, 0.008, 0.007, 0.006], 6)), lamps, 'night')
    return m


def cresset(high=1.42):
    """An iron basket of fire on a merlon's back, the walk side at +z: flat bars bent to a cup and riveted to two hoops, split logs in it, burnt out by day."""
    m = tkit.Model('cresset')
    ribs = 8
    rib = made('west-rib', lambda: tkit.loft([[(-0.013, y, q), (0.013, y, q), (0.013, y + e, q + o), (-0.013, y + e, q + o)] for q, y, e, o in ((0.012, -0.02, 0.007, 0.0), (0.075, 0.005, 0.007, -0.002), (0.150, 0.065, 0.004, -0.007), (0.185, 0.15, 0.0, -0.008), (0.205, 0.30, 0.0, -0.008), (0.232, 0.40, 0.004, -0.007), (0.262, 0.425, 0.007, 0.0))]))
    lay(m, IRON, rib, [shift(0, high, 0) @ rot('y', 360 * k / ribs) for k in range(ribs)])
    lay(m, IRON, made('west-hoop', lathe, [(0.985, -0.022), (1.015, -0.022), (1.022, 0.022), (0.985, 0.022), (0.985, -0.022)], 26), [shift(0, high + y, 0) @ size(q, 0.7, q) for y, q in ((0.12, 0.183), (0.30, 0.212))])
    m.add(IRON, [tube([(0, high - 0.50, 0), (0, high - 0.02, 0)], 0.022, 8), lathe([(0, high - 0.51), (0.075, high - 0.51), (0.070, high - 0.485), (0.030, high - 0.46), (0, high - 0.46)], 12), lathe([(0.020, high - 0.20), (0.036, high - 0.19), (0.036, high - 0.165), (0.020, high - 0.155)], 10)])
    r = tkit.rng('cresset')
    wood, bark = (made(('west-log', k), lambda k=k: trades.log(3, 0.34, 0.040)[k]) for k in (0, 1))
    at = [shift(0, high + 0.20 + 0.035 * k, 0) @ rot('y', 73 * k) @ rot('x', 18 * (-1) ** k) for k in range(4)]
    lay(m, 'lit-char', wood, at)
    lay(m, 'lit-char', bark, at)
    lay(m, 'stone-soot', made('west-ash', lambda: flora.rough(ball(0.15, (0, 0, 0), 2, (1, 0.35, 1)), 0.03, 9, 2)), [shift(0, high + 0.12, 0)])
    lay(m, 'lit-ember', made('west-coal', lambda: flora.rough(ball(0.034, (0, 0, 0), 1), 0.02, 30, 1)), [shift(0.14 * math.sin(2.4 * k) * (k / 22) ** 0.5, high + 0.185 + 0.05 * r.random(), 0.14 * math.cos(2.4 * k) * (k / 22) ** 0.5) for k in range(22)], 'night')
    m.add('lit-blaze', props.flames(0.2, 0.62, 6, 'cresset').xf(shift(0, high + 0.2, 0)), 'night')
    m.light((0, high + 0.65, 0.25), 'lit-fire', 260.0, 0.2, 'night')
    return m


def wall_lamp():
    """A lantern on a wrought arm out of a wall's face at z = 0. By day the arm is there with its lantern dark."""
    m = tkit.Model('wall-lamp')
    fronts.bracket_lantern(m, np.eye(4), 0.0, 0.0, 'night', out=0.85, watts=143.0)
    fronts.bracket_lantern(m, np.eye(4), 0.0, 0.0, 'day', out=0.85, watts=0, lit=False)
    return m


# -- in the arches, along the foot and in the gaps between the merlons

NORTH, SOUTH, WEST = -33.2, 151.2, -62.2
# Which arch of which run has what: src/world/village/districts/west.js has the same, for what a visitor cannot walk through.
SPRINGS = (('w', 16), ('n', 6))
SHRINES = (('w', 9), ('w', 24), ('n', 3), ('s', 4))
WHEELS = (('w', 8, 1.2), ('n', 2, 2.2), ('w', 22, -0.5))
SEATS = (('w', 12), ('w', 20), ('n', 2), ('s', 3), ('w', 4))


def wall_at(run, u):
    """A spot at the foot of the wall's inner face: run 'w' at z = u, 'n' and 's' at x = u; x along the wall, z out of it."""
    return place(WEST, 0, u, 90) if run == 'w' else place(u, 0, NORTH, 0) if run == 'n' else place(u, 0, SOUTH, 180)


def arch_u(run, i):
    """The middle of the wall's ith arch (civic.py town_wall())."""
    return 152 - (i + 0.5) * 6.2 if run == 'w' else -63 + (i + 0.5) * 122 / 19 if run == 'n' else -63 + (i + 0.5) * 53.4 / 8


def spring_(m, T):
    """A wall fountain: a lion's mask on a slab, a trough on two blocks, a cup on a chain. Its water is still: the tap is shut."""
    m.add('stone-marble', geo(join(prism([(-0.46, 0.70), (0.46, 0.70), (0.46, 1.62), (0.30, 1.86), (0.0, 1.95), (-0.30, 1.86), (-0.46, 1.62)], -0.02, 0.10, 'z', 0.016))).xf(T))
    lay(m, 'stone-bronze', made('west-lion', lion), [T @ shift(0, 1.36, 0.10) @ size(0.92)])
    m.add('stone-bronze', geo(join(tube([(0, 1.30, 0.28), (0, 1.27, 0.40), (0, 1.22, 0.44)], [0.020, 0.018, 0.021], 9), tube([(0.05, 1.33, 0.34), (-0.05, 1.33, 0.34)], 0.008, 6))).xf(T))
    tub = tkit.carve(block(-0.78, 0.78, 0.22, 0.74, 0.02, 0.72, bevel=0.035), block(-0.66, 0.66, 0.36, 0.9, 0.13, 0.60, bevel=0.03))
    m.add(STONE, geo(flora.rough(tub, 0.012, 5.0, 3)).xf(T))
    m.add(STONE, geo(join(*[block(x - 0.13, x + 0.13, -0.08, 0.23, 0.10, 0.62, bevel=0.02) for x in (-0.48, 0.48)], block(-1.0, 1.0, -0.10, 0.025, 0.0, 1.05, bevel=0.03))).xf(T))
    m.add('lit-water', geo(block(-0.67, 0.67, 0.55, 0.655, 0.12, 0.61, bevel=0)).xf(T))
    r = tkit.rng('spring-moss')
    moss(m, [T @ shift(x, y, z) @ rot('y', 360 * r.random()) @ size(0.05 + 0.06 * r.random()) for x, y, z in ((-0.70, 0.73, 0.66), (0.62, 0.745, 0.68), (0.74, 0.74, 0.30), (-0.45, 0.03, 0.74), (0.30, 0.03, 0.80), (0.86, 0.03, 0.42), (-0.86, 0.03, 0.60))])
    M = T @ shift(0.55, 1.18, 0.02)
    lay(m, IRON, made('west-ring', hung_ring, 0.060, 0.0095), [M @ size(0.7)])
    lay(m, 'stone-copper', market.made('cup'), [T @ shift(0.50, 0.745, 0.64) @ rot('z', 6)])
    jug(m, T @ shift(-0.42, 0.028, 0.88) @ rot('y', 30), 'stone-clay', 1.25)


def genius(P):
    """The household's own spirit as every kitchen in Pompeii has him: a man in a toga with a dish over an altar and a horn of plenty on his arm, between two bays;
    and under him the snake that keeps the place, coming for what is on its own altar. x -0.38 to 0.38, y 1.19 to 2.03."""
    F = fresco
    P.stroke(F.OCHRE, [(-0.33, 1.500), (0.0, 1.506), (0.33, 1.498)], (0.016, 0.022, 0.014), 2, 1)      # the ground he stands on
    x = 0.045
    P.stroke(F.GREY, [(x - 0.02, 1.510), (x + 0.10, 1.514), (x + 0.17, 1.510)], (0.010, 0.018, 0.004), 3, 1)
    for s in (-1, 1):
        P.stroke(F.CLAY, [(x + 0.026 * s, 1.560), (x + 0.026 * s, 1.526), (x + 0.050 * s, 1.514)], (0.024, 0.020, 0.012), 4, 1)
    P.strip(F.CREAM, [(x - 0.070, 1.552), (x - 0.076, 1.640), (x - 0.064, 1.740), (x - 0.056, 1.800), (x - 0.028, 1.832)], [(x + 0.078, 1.546), (x + 0.084, 1.640), (x + 0.076, 1.740), (x + 0.064, 1.806), (x + 0.028, 1.834)], 5)
    P.stroke(F.WINE, [(x - 0.066, 1.800), (x + 0.010, 1.700), (x + 0.062, 1.610), (x + 0.074, 1.552)], (0.006, 0.016, 0.016, 0.010), 6)      # the band of his toga and its folds
    for a, b, w in (((x - 0.050, 1.720), (x - 0.040, 1.560), 0.008), ((x - 0.018, 1.690), (x + 0.004, 1.556), 0.009), ((x + 0.022, 1.660), (x + 0.036, 1.552), 0.008), ((x + 0.040, 1.790), (x + 0.050, 1.660), 0.007)):
        P.stroke(F.GREY, [a, ((a[0] + b[0]) / 2 - 0.008, (a[1] + b[1]) / 2), b], (0.002, w, 0.003), 6)
    P.stroke(F.OCHRE, [(x + 0.070, 1.790), (x + 0.080, 1.680), (x + 0.074, 1.560)], (0.006, 0.016, 0.008), 6)
    P.stroke(F.CLAY, [(x - 0.052, 1.796), (x - 0.112, 1.744), (x - 0.176, 1.752)], (0.032, 0.025, 0.017), 5)      # the arm with the dish
    P.stroke(F.CREAM, [(x - 0.044, 1.806), (x - 0.084, 1.772), (x - 0.098, 1.728)], (0.044, 0.050, 0.022), 6)
    P.stroke(F.OCHRE, [(x - 0.226, 1.760), (x - 0.190, 1.750), (x - 0.150, 1.760)], (0.006, 0.017, 0.006), 6)
    P.stroke(F.OCHRE, [(x + 0.060, 1.700), (x + 0.086, 1.766), (x + 0.106, 1.836), (x + 0.110, 1.876)], (0.008, 0.024, 0.040, 0.058), 7)      # the horn and what grows out of it
    P.stroke(F.BROWN, [(x + 0.074, 1.706), (x + 0.102, 1.772), (x + 0.124, 1.846)], (0.004, 0.009, 0.012), 8)
    for dx, dy, mat in ((-0.022, 0.0, F.RED), (0.004, 0.014, F.GOLD), (0.028, 0.004, F.VIOLET), (-0.006, 0.030, F.GREEN), (0.020, 0.028, F.RED)):
        P.disc(mat, x + 0.112 + dx, 1.884 + dy, 0.015, 0.015, 9, 8)
    P.stroke(F.CLAY, [(x + 0.056, 1.790), (x + 0.092, 1.736), (x + 0.078, 1.704)], (0.028, 0.022, 0.016), 9)
    P.disc(F.CLAY, x - 0.002, 1.868, 0.028, 0.036, 6, 12)
    P.stroke(F.CLAY, [(x, 1.845), (x, 1.822)], (0.024, 0.030), 5, 1)
    P.stroke(F.BROWN, [(x - 0.030, 1.872), (x - 0.018, 1.902), (x + 0.012, 1.906), (x + 0.028, 1.876), (x + 0.024, 1.850)], (0.010, 0.020, 0.022, 0.016, 0.006), 7)
    for q in (-0.013, 0.009):
        P.disc(F.BLACK, x + q, 1.872, 0.0036, 0.0030, 8, 6)
    P.stroke(F.BROWN, [(x - 0.010, 1.850), (x + 0.004, 1.850)], (0.003, 0.004), 8, 1)
    # his altar, alight
    P.field(F.CREAM, -0.190, -0.112, 1.508, 1.602, 4, 0.002, 2)
    P.field(F.BROWN, -0.126, -0.112, 1.510, 1.600, 5, 0.002, 2)
    for y, w in ((1.512, 0.016), (1.604, 0.018)):
        P.stroke(F.CREAM, [(-0.204, y), (-0.098, y + 0.002)], (w, w), 6, 1)
    P.stroke(F.RED, [(-0.152, 1.612), (-0.162, 1.640), (-0.146, 1.672), (-0.152, 1.704)], (0.036, 0.040, 0.020, 0.003), 6)
    P.stroke(F.GOLD, [(-0.150, 1.612), (-0.154, 1.634), (-0.148, 1.660)], (0.020, 0.018, 0.003), 7)
    for bx, s in ((-0.300, -1), (0.300, 1)):                               # a bay either side of him
        P.stroke(F.BROWN, [(bx, 1.504), (bx + 0.006 * s, 1.640), (bx, 1.840)], (0.014, 0.010, 0.005), 3)
        for j in range(11):
            y, q = 1.585 + 0.026 * j, 0.070 * math.sin(math.pi * (0.25 + 0.068 * j))
            for t in (-1, 1):
                P.stroke(F.GREEN if (j + t) % 3 else F.BLACK, [(bx, y), (bx + t * q * 0.6, y + 0.022), (bx + t * q, y + 0.034)], (0.004, 0.022, 0.003), 4 + j % 2, 1)
    # the snake
    snake(P, -0.330, 0.150, 1.300, 1)
    P.field(F.CREAM, 0.215, 0.285, 1.232, 1.345, 4, 0.002, 2)
    P.field(F.BROWN, 0.272, 0.285, 1.234, 1.343, 5, 0.002, 2)
    for y in (1.236, 1.348):
        P.stroke(F.CREAM, [(0.204, y), (0.297, y + 0.002)], (0.015, 0.016), 6, 1)
    P.disc(F.CREAM, 0.236, 1.368, 0.014, 0.018, 7, 8)                      # an egg and a fir cone on it
    P.disc(F.BROWN, 0.264, 1.372, 0.013, 0.022, 7, 8)
    for gx in (-0.345, -0.20, -0.06, 0.07, 0.175, 0.335):
        for t in (-0.028, 0.0, 0.026):
            P.stroke(F.GREEN, [(gx, 1.232), (gx + 0.5 * t, 1.272), (gx + 1.4 * t, 1.300 - 8 * abs(t) ** 1.6)], (0.010, 0.011, 0.002), 3, 1)


def snake(P, x0, x1, y, way):
    """A bearded, crested snake going from x0 to x1 in loops, its head up."""
    ts = np.linspace(0, 1, 17)
    body = [(x0 + (x1 - x0) * t, y - 0.030 + 0.038 * math.sin(4.6 * math.pi * t + 0.6) * (0.4 + 0.6 * t)) for t in ts]
    body += [(x1 + way * 0.024, y + 0.030), (x1 + way * 0.010, y + 0.075), (x1 + way * 0.026, y + 0.108)]
    wide = [0.005 + 0.031 * min(1.0, 1.7 * t) for t in ts] + [0.032, 0.026, 0.020]
    P.stroke(fresco.BROWN, body, wide, 5)
    P.stroke(fresco.OCHRE, [(x, v - 0.008) for x, v in body[2:18]], [0.35 * w for w in wide[2:18]], 6)
    for j in range(3, 17):
        P.stroke(fresco.BLACK, [(body[j][0] - 0.004, body[j][1] + 0.44 * wide[j]), (body[j][0] + 0.005, body[j][1] - 0.02 * wide[j])], (0.008, 0.003), 7, 1)
    hx, hy = body[-1]
    P.disc(fresco.BROWN, hx + way * 0.014, hy + 0.004, 0.027, 0.0165, 7, 10)
    P.disc(fresco.GOLD, hx + way * 0.018, hy + 0.009, 0.0045, 0.0045, 8, 6)
    P.stroke(fresco.RED, [(hx - way * 0.010, hy + 0.018), (hx + way * 0.002, hy + 0.038), (hx + way * 0.016, hy + 0.020)], (0.004, 0.012, 0.004), 8, 1)
    P.stroke(fresco.RED, [(hx + way * 0.016, hy - 0.010), (hx + way * 0.010, hy - 0.030)], (0.010, 0.003), 8, 1)
    P.stroke(fresco.RED, [(hx + way * 0.038, hy + 0.002), (hx + way * 0.064, hy + 0.008)], (0.004, 0.002), 8, 1)


PICTURE = {}


def picture():
    """What is painted on every one of them, {paint: its shape}: the back's field and border with the genius in it, and in the gable a wreath on blue."""
    P = fresco.Paint('shrine')
    P.field(fresco.GOLD, -0.404, 0.404, 1.162, 2.048, 0, 0.0, 4)
    for q, b, mat in ((0.018, 0.030, fresco.RED), (0.046, 0.007, fresco.WINE)):
        for s in (-1, 1):
            P.stroke(mat, [(s * (0.404 - q), y) for y in np.linspace(1.175, 2.048, 5)], [b * (1 + 0.12 * math.sin(3 * j + s)) for j in range(5)], 1, 1)
        P.stroke(mat, [(x, 1.176 + q) for x in np.linspace(-0.40, 0.40, 5)], [b * (1 + 0.12 * math.sin(2 * j)) for j in range(5)], 1, 1)
    genius(P)
    G = fresco.Paint('gable')
    G.strip(fresco.BLUE, [(-0.49, 2.212), (-0.24, 2.212), (0.0, 2.212), (0.24, 2.212), (0.49, 2.212)], [(-0.49, 2.224), (-0.24, 2.346), (0.0, 2.468), (0.24, 2.346), (0.49, 2.224)], 0)
    for j in range(12):
        a = TAU * j / 12
        c, s = math.cos(a), math.sin(a)
        G.stroke((fresco.GOLD, fresco.GREEN)[j % 2], [(0.062 * c, 2.302 + 0.062 * s), (0.070 * c - 0.024 * s, 2.302 + 0.070 * s + 0.024 * c), (0.060 * c - 0.046 * s, 2.302 + 0.060 * s + 0.046 * c)], (0.008, 0.026, 0.004), 1 + j % 2, 1)
    G.disc(fresco.RED, 0, 2.302, 0.026, 0.026, 1, 8)
    for s in (-1, 1):
        G.stroke(fresco.RED, [(s * 0.075, 2.262), (s * 0.150, 2.246), (s * 0.220, 2.262), (s * 0.290, 2.240)], (0.006, 0.014, 0.011, 0.014), 1)
    back, gable = P.shapes(shift(0, 0, 0.0365)), G.shapes(shift(0, 0, 0.2025))
    return {mat: whole(tkit.merge([g[mat] for g in (back, gable) if mat in g])) for mat in {**back, **gable}}


def dove_():
    """roost.py's dove, its parts put together: what somebody gave in bronze for something."""
    import roost
    made_ = [(part, g) for part, _, g in roost.dove()]
    whole_ = tkit.merge([tkit.Geo(g.V, g.L, g.C) for _, g in made_] + [tkit.Geo(g.V, g.L, g.C).xf(np.diag([-1.0, 1.0, 1.0, 1.0])) for part, g in made_ if part == 3])
    return square.soft(thin(whole_, 300))


def aedicula():
    """The shrine's stone, x along the wall, z out of it: a shelf, two consoles, jambs behind the columns, an architrave under a run of teeth, and a gable whose
    raking mouldings meet over a sunk field."""
    run = lambda prof, a, b: loft([[(x, y, z) for z, y in prof] for x in (a, b)])      # noqa: E731
    out = [run([(-0.02, 1.050), (0.27, 1.050), (0.30, 1.072), (0.325, 1.080), (0.340, 1.104), (0.340, 1.148), (0.328, 1.160), (-0.02, 1.160)], -0.62, 0.62)]
    out += [move(walls.scroll_bracket(0.28, 0.30, 0.12, False), s * 0.42, 1.055, 0.0) for s in (-1, 1)]
    out += [block(min(s * 0.405, s * 0.585), max(s * 0.405, s * 0.585), 1.155, 2.065, -0.02, 0.060, bevel=0) for s in (-1, 1)]
    out.append(run([(-0.02, 2.050), (0.252, 2.050), (0.254, 2.084), (0.264, 2.088), (0.264, 2.116), (0.276, 2.122), (0.276, 2.150), (0.312, 2.166), (0.322, 2.178), (0.322, 2.200), (-0.02, 2.200)], -0.63, 0.63))
    out += [block(-0.60 + 0.10 * j - 0.028, -0.60 + 0.10 * j + 0.028, 2.122, 2.150, 0.27, 0.300, bevel=0) for j in range(13)]
    out.append(prism([(-0.60, 2.195), (0.60, 2.195), (0, 2.505)], -0.02, 0.200, 'z', 0.0))
    for s in (-1, 1):
        for z1, lo, hi in ((0.268, 0.0, 0.050), (0.322, 0.032, 0.076)):      # the lower member set back under the upper
            out.append(loft([[(s * 0.675, 2.190 + lo, z), (s * 0.675, 2.190 + hi, z), (0, 2.532 + hi, z), (0, 2.532 + lo, z)] for z in (-0.02, z1)]))
    return geo(join(*out))


def shrine_(m, T, k):
    """A small shrine let into an arch: a shelf on consoles, two columns under a moulded gable, a back of plaster with its picture, a lamp and what people bring."""
    lay(m, STONE, made('shrine-aedicula', lambda: whole(aedicula())), T)
    m.add('stone-plaster', geo(block(-0.42, 0.42, 1.158, 2.06, 0.0, 0.034, bevel=0)).xf(T))
    if not PICTURE:
        PICTURE.update(picture())
    for mat, g in PICTURE.items():
        lay(m, mat, g, T)
    column = made('shrine-small-column', lambda: whole(geo(join(lathe([(0, 0.010), (0.073, 0.012), (0.073, 0.022), (0.058, 0.036), (0.066, 0.048), (0.052, 0.064), (0.049, 0.600), (0.0445, 0.790), (0.052, 0.796), (0.046, 0.806), (0.050, 0.826), (0.070, 0.858), (0, 0.860)], 16), block(-0.076, 0.076, -0.004, 0.012, -0.076, 0.076, bevel=0.0), block(-0.074, 0.074, 0.856, 0.894, -0.074, 0.074, bevel=0.005)))))
    lay(m, STONE, column, [T @ shift(s * 0.50, 1.160, 0.20) for s in (-1, 1)])
    lay(m, fresco.RED, made('shrine-small-shaft', lambda: whole(geo(lathe([(0.0535, 0.068), (0.0540, 0.072), (0.0540, 0.318), (0.0530, 0.322)], 16)))), [T @ shift(s * 0.50, 1.160, 0.20) for s in (-1, 1)])
    if k % 2:
        lay(m, 'stone-gold', made('west-sun', lambda: join(ball(0.075, (0, 0, 0), 2, (1, 1, 0.45)), *[turn(prism([(-0.016, 0.10), (0.016, 0.10), (0, 0.20 if j % 2 else 0.16)], -0.004, 0.012, 'z'), 'z', 30 * j) for j in range(12)])), [T @ shift(0, 2.302, 0.206) @ size(0.52)])
    else:
        B = T @ shift(0.215, 1.160, 0.200) @ rot('y', -62)
        lay(m, 'stone-bronze', made('west-dove', lambda: whole(dove_())), [B @ shift(0, 0.022, 0) @ size(1.05)])
        lay(m, 'stone-bronze', made('west-dove-base', lambda: lathe([(0, 0), (0.062, 0), (0.064, 0.007), (0.054, 0.013), (0.052, 0.022), (0, 0.022)], 18)), [B @ shift(0, 0, 0.004) @ size(1.1, 1, 1.4)])
    lay(m, ('stone-petal-red', 'stone-petal-white')[k % 2], walls.rose_head(), [T @ shift(x, 1.185, z) @ rot('x', 60) @ rot('y', 80 * j) @ size(0.060) for j, (x, z) in enumerate(((-0.24, 0.27), (-0.17, 0.30), (0.02, 0.30), (0.09, 0.27)))])
    candles(m, T, [(-0.30, 1.16, 0.17, 0.12), (0.34, 1.16, 0.12, 0.17), (0.05, 1.16, 0.19, 0.08), (-0.22, 1.16, 0.13, 0.07)], 143.0 if k % 2 == 0 else 0.0)
    garland(m, [T @ shift(0, 2.070, 0.255) @ size(0.44, 0.40, 0.55)], 3 + k, ('stone-cloth-madder', 'stone-cloth-red')[k % 2])


def cart_wheel():
    """An old wheel leant up: felloes with their joints, spokes thick at the hub, an iron tyre worn through."""
    out, n = [], 6
    for k in range(n):
        a0, a1 = TAU * k / n + 0.012, TAU * (k + 1) / n - 0.012
        out.append(tkit.loft([[(q * math.cos(a), q * math.sin(a), z) for q, z in ((0.43, -0.034), (0.52, -0.034), (0.52, 0.034), (0.43, 0.034))] for a in np.linspace(a0, a1, 6)]))
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        out.append(tube([(0.08 * math.cos(a), 0.08 * math.sin(a), 0), (0.26 * math.cos(a), 0.26 * math.sin(a), 0), (0.44 * math.cos(a), 0.44 * math.sin(a), 0)], [0.030, 0.021, 0.024], 7))
    out.append(turn(lathe([(0, -0.13), (0.070, -0.13), (0.078, -0.09), (0.105, -0.04), (0.105, 0.04), (0.078, 0.09), (0.070, 0.13), (0, 0.13)], 18), 'x', 90))
    return join(*out)


def tuft():
    """A weed out of a joint of the wall, 1 m across: seven stalks that arch out along +y and hang, their leaves in pairs, seen from both sides."""
    r = tkit.rng('wall-tuft')
    V, L = [], []
    for f in range(7):
        a, lean, long = TAU * (f + 0.7 * r.random()) / 7, 0.45 + 0.4 * r.random(), 0.45 + 0.25 * r.random()
        c, s = math.cos(a), math.sin(a)
        rib = [(long * lean * t ** 1.3, long * (0.9 * t - 0.40 * lean * t ** 2.4)) for t in np.linspace(0, 1, 5)]
        for k in range(4):
            (o, y), (o2, y2) = rib[k], rib[k + 1]
            w = long * (0.22, 0.27, 0.21, 0.12)[k]
            for q in (-1, 1):
                at = len(V)
                V += [(p * s + side * c, high, p * c - side * s) for p, high, side in ((o, y, 0.0), (o2, y2, 0.0), ((o + o2) / 2 + 0.3 * w, (y + y2) / 2 - 0.15 * w, q * w))]
                L += [at, at + 1, at + 2, at, at + 2, at + 1]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))


def dress():
    """What the wall's town side has that its bays have not in common."""
    m = tkit.Model('wall-dress')
    r = tkit.rng('wall-dress')
    # where its rain comes out
    spout = made('west-spout', lambda: join(prism([(0.0, -0.10), (0.42, -0.055), (0.46, -0.02), (0.45, 0.025), (0.0, 0.06)], -0.085, 0.085, 'x', 0.016), prism([(0.05, 0.05), (0.45, 0.015), (0.462, 0.035), (0.05, 0.075)], -0.035, 0.035, 'x')))
    spouts = []
    for run, n in (('w', 30), ('n', 19), ('s', 8)):
        for i in range(n + 1):
            u = arch_u(run, i - 0.5)
            if run == 'n' and u > 27 or run == 's' and u > -14 or run == 'w' and min(abs(u - 17), abs(u - 84)) < 3.4 or run == 'n' and abs(u + 30) < 3.4 or run == 's' and abs(u + 51.5) < 3.4 or run == 'n' and 7 < u < 19:
                continue
            if i % 2 == 0:
                spouts.append(wall_at(run, u) @ shift(0, 5.44, 0))
    lay(m, STONE, spout, spouts)
    # stones that came down or were never moved, along the foot
    rubble = made('west-rubble', lambda: flora.rough(tkit.bev(block(-0.5, 0.5, -0.12, 0.88, -0.5, 0.5, bevel=0), 0.16), 0.15, 2.1, 1))
    at = []
    for run, a, b in (('w', -30, 148), ('n', -60, 6), ('s', -61, -26)):
        u = a
        while u < b:
            u += 0.8 + 8.0 * r.random() ** 2
            if run == 'w' and min(abs(u - 17), abs(u - 84)) < 3.6 or run == 'n' and (abs(u + 30) < 3.6 or -5.4 < u < 3.2) or run == 's' and abs(u + 51.5) < 3.6:
                continue
            for _ in range(1 + int(2.4 * r.random())):
                s = 0.12 + 0.30 * r.random() ** 2
                at.append(wall_at(run, u + 0.5 * r.gauss(0, 1)) @ shift(0, -0.03, 0.14 + 0.30 * r.random()) @ rot('y', 15 * int(24 * r.random())) @ size(s * 1.3, s * 0.8, s))
    lay(m, 'stone-tufa', rubble, at)
    # weeds in its joints, thicker on the side that looks north, under the string where the rain comes over, and by the spouts
    weeds = ([], [])
    for run, a, b, many in (('w', -31, 150, 74), ('n', -60, 7, 22), ('s', -61, -11, 40)):
        for k in range(many):
            u, y = a + (b - a) * (k + r.random()) / many, (5.72, 5.46, 4.9, 4.1, 3.2, 2.3, 1.2, 0.36)[int(8 * r.random() ** (0.8 if run == 's' else 1.1))]
            weeds[int(2 * r.random())].append(wall_at(run, u) @ shift(0, y, 0.10 if y in (5.72, 0.36) else 0.05) @ rot('x', 20 if y in (5.72, 0.36) else 62) @ rot('y', 360 * r.random()) @ size(min(0.40 if y < 2.6 else 9.9, (0.42 + 0.50 * r.random() ** 2) * (1.25 if run == 's' else 1.0))))      # where one walks, no further out than a hand
    for mat, some in zip(('stone-leaf-olive', 'stone-leaf-cypress'), weeds):
        lay(m, mat, made('wall-tuft', tuft), some)
    # an arch here and there has something in it
    for run, i in SPRINGS:
        spring_(m, wall_at(run, arch_u(run, i)))
    for k, (run, i) in enumerate(SHRINES):
        shrine_(m, wall_at(run, arch_u(run, i)), k)
    for k, (run, i, wide, high, bloom, lit) in enumerate((('w', 18, 2.4, 5.2, 'stone-petal-violet', 'lit-magenta'), ('w', 6, 2.2, 4.8, 'stone-petal-white', 'lit-cyan'), ('w', 27, 2.2, 5.0, None, None), ('n', 4, 2.4, 5.3, 'stone-petal-red', 'lit-magenta'), ('n', 1, 2.0, 4.4, None, None), ('s', 2, 2.3, 5.0, 'stone-petal-white', 'lit-violet'), ('w', 13, 1.8, 4.2, None, None))):
        T = wall_at(run, arch_u(run, i) + (0.8 if k % 2 else -0.7))
        climb(m, None, wide, high, 'wall-%d' % k, 0, 0.245, gap=1.25, bloom=bloom, night=lit, flat=T @ shift(0, 0, 0.04))
    wheel = made('west-wheel', cart_wheel)
    lay(m, GREY, wheel, [wall_at(run, arch_u(run, i) + du) @ shift(0, 0.49, 0.20) @ rot('x', -13) for run, i, du in WHEELS])
    lay(m, STONE, made('west-seat', lambda: join(prism([(0.02, 0.36), (0.02, 0.45), (0.40, 0.45), (0.44, 0.42), (0.44, 0.36)], -1.05, 1.05, 'x', 0.0), *[block(x - 0.12, x + 0.12, -0.08, 0.37, 0.02, 0.36, bevel=0.02) for x in (-0.75, 0.75)])), [wall_at(run, arch_u(run, i)) for run, i in SEATS])
    # between the merlons: what a watch puts down
    gap = lambda run, k: place(-63.55, WALK + 0.30, 152 - k * 186 / 84, 90) if run == 'w' else place(-63 + k * 122 / 55, WALK + 0.30, -34.55, 0) if run == 'n' else place(-63 + k * 53.4 / 24, WALK + 0.30, 152.55, 180)
    shot = made('west-shot', ball, 0.115, (0, 0.105, 0), 2)
    lay(m, 'stone-tufa', shot, [gap(run, k) @ shift(x, y, z) for run, k in (('w', 12), ('w', 33), ('w', 58), ('n', 11), ('n', 27), ('s', 8), ('w', 77)) for x, y, z in ((-0.24, 0, 0), (0, 0, 0.02), (0.24, 0, 0), (-0.12, 0.19, 0), (0.12, 0.19, 0.01), (0, 0.38, 0))])
    for run, k in (('w', 9), ('w', 41), ('n', 16), ('s', 13)):
        jug(m, gap(run, k) @ shift(0.18, 0, 0.02) @ rot('y', 60 * k), ('stone-clay', 'stone-glaze-green')[k % 2], 1.0)
    for run, k in (('w', 3), ('w', 17), ('w', 28), ('w', 37), ('w', 52), ('w', 64), ('w', 73), ('n', 9), ('n', 13), ('n', 22), ('s', 5), ('s', 11), ('s', 16)):
        candles(m, gap(run, k), [(-0.16, 0, 0.05, 0.16), (-0.05, 0, 0.0, 0.10), (0.07, 0, 0.07, 0.21)])
    moss(m, [gap(run, k + 0.5) @ shift(0.9 * (r.random() - 0.5), 0.80, 0.27) @ rot('x', 62) @ rot('y', 360 * r.random()) @ size(0.05 + 0.08 * r.random(), 0.05, 0.05 + 0.06 * r.random()) for run, n in (('w', 84), ('n', 40), ('s', 22)) for k in range(0, n, 4)])
    for k, (run, u, d) in enumerate((('w', 96, 0.5), ('w', 112, 0.6), ('w', 131, 0.5), ('w', 66, 0.5), ('w', 45, 0.6), ('w', 27, 0.5), ('w', -8, 0.6), ('n', -48, 0.6), ('n', -18.5, 0.5), ('n', 21, 0.5), ('s', -38, 0.6), ('s', -58, 0.6))):
        p = wall_at(run, u) @ np.array([0, 0, d, 1.0])
        glow_ring(m, float(p[0]), float(p[2]), 20 + k, 8, 0.6)
    return m


def install():
    civic.wall_stair = wall_stair
