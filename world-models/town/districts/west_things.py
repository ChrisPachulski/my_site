# What the west's people work with: the crane and the benches of the builders' yard behind the rotunda, the washing and the
# packing behind the taverns, the vines and the kitchen beds, the fold's hay, the wall's towers and its fires.
# Each function gives a tkit.Model in its own frame, front toward +z, or (where it says so) in the town's. west.py places them.
import math

import bpy  # noqa: F401
import numpy as np

import flora
import parts
import props
import tkit
from tkit import TAU, ball, block, cylinder, geo, join, lathe, move, place, prism, scatter, shift, tube, turn

WOOD, DARK, ROPE, IRON = 'stone-timber', 'stone-timber-dark', 'stone-rope', 'stone-iron'


def coarse(r, x, y, z, size, squash=1.0, step=15, tilt=0):
    """A small thing set down roughly: its place to 3 cm, one of a few ways round and of four sizes, which gzip packs to a third."""
    near = lambda v, q=32: round(v * q) / q
    s = size * (0.76, 0.92, 1.08, 1.24)[int(r.random() * 4)]
    return place(near(x), near(y, 64), near(z), step * int(r.random() * 360 / step), (s, s * squash, s))


def sprays(seed, sizes, lift=0.25, count=18):
    """Ways a leaf card stands off a stem: every card of a plant takes one of them."""
    r = tkit.rng(('sprays', seed))
    out = []
    for k in range(count):
        a = TAU * (k + 0.5 * r.random()) / count
        out.append(np.round(flora.outward((0, 0, 0), (math.sin(a), lift + 0.5 * (r.random() - 0.5), math.cos(a)), sizes[k % len(sizes)], r.random() * TAU) * 128) / 128)
        out[-1][3, 3] = 1.0
    return out


def leafed(ways, r, x, y, z):
    M = ways[int(r.random() * len(ways))].copy()
    M[:3, 3] = [round(v * 32) / 32 for v in (x, y, z)]
    return M


def bar(a, b, r, seg=6):
    return tube([a, b], r, seg)


def beam(a, b, w, seg=4):
    """A squared timber between two points."""
    return tube([a, b], w * 0.7071, seg)


def grown(mats, size):
    return [M @ np.diag([size, size, size, 1.0]) for M in mats]


# -- the builders' yard

WHEEL = dict(r=2.05, y=2.32, z=-1.5, half=0.62)


def crane():
    """A treadwheel crane: shear legs leaning toward +z over the stone they lift, stayed behind, the rope wound on the
    axle of a wheel somebody walks in. After the relief of the Haterii and the cranes builders have made since."""
    m = tkit.Model('crane')
    r, wy, wz, half = WHEEL['r'], WHEEL['y'], WHEEL['z'], WHEEL['half']
    head = np.array([0.0, 8.6, 2.5])
    legs = [beam((s * 1.55, -0.1, -0.2), (s * 0.20, 8.75, 2.56), 0.27) for s in (-1, 1)]
    legs += [beam((-1.32 + 0.19 * k, 1.5 + 1.25 * k, 0.29 + 0.39 * k), (1.32 - 0.19 * k, 1.5 + 1.25 * k, 0.29 + 0.39 * k), 0.13) for k in range(6)]
    sole = [block(s * 1.55 - 0.2, s * 1.55 + 0.2, 0, 0.24, -3.5, 1.1, bevel=0.02) for s in (-1, 1)] + [block(-1.9, 1.9, 0.02, 0.22, z - 0.13, z + 0.13, bevel=0.02) for z in (-3.2, 0.75)]
    trestle = [beam((s * 1.02, 0.2, wz + d), (s * 1.02, wy + 0.12, wz), 0.2) for s in (-1, 1) for d in (-1.5, 1.5)] + [block(s * 1.02 - 0.13, s * 1.02 + 0.13, wy - 0.2, wy + 0.24, wz - 0.24, wz + 0.24, bevel=0.02) for s in (-1, 1)]
    m.add(WOOD, [*legs, *sole, *trestle])
    n = 24
    felloe = geo(block(-0.055, 0.055, r - 0.2, r, -math.pi * r / n * 1.02, math.pi * r / n * 1.02, bevel=0))
    tread = geo(block(-half + 0.05, half - 0.05, r - 0.235, r - 0.2, -math.pi * r / n * 0.8, math.pi * r / n * 0.8, bevel=0))
    ring = [shift(0, wy, wz) @ tkit.rot('x', 360 * k / n) for k in range(n)]
    m.add(WOOD, scatter(felloe, [M @ shift(s * half, 0, 0) for M in ring for s in (-1, 1)]))
    m.add(DARK, scatter(tread, ring))
    spoke = geo(block(-0.04, 0.04, 0.1, r - 0.15, -0.055, 0.055, bevel=0))
    m.add(WOOD, scatter(spoke, [shift(s * half, wy, wz) @ tkit.rot('x', 45 * k + 20) for k in range(8) for s in (-1, 1)]))
    m.add(DARK, move(turn(cylinder(0.14, 2.6, (0, 0, 0), 12), 'z', 90), 0, wy, wz))
    coils = [tube([(-0.95 + 0.036 * k, wy, wz), (-0.92 + 0.036 * k, wy, wz)], 0.176 + 0.008 * (k % 2), 10) for k in range(5)]
    hook_y = 3.5
    ropes = [bar((-0.85, wy + 0.15, wz + 0.05), (-0.06, 8.32, 2.45), 0.02, 5)]
    ropes += [bar((x, 8.25, 2.55), (x, hook_y + 0.55, 2.55), 0.017, 5) for x in (-0.09, 0.0, 0.09)]
    ropes += [bar(tuple(head), (s * 3.0, 0.1, -5.2), 0.024, 5) for s in (-1, 1)]
    ropes += [tube([(0.0, 2.72 + 0.0, 2.55), (s * 0.30, 2.30, 2.55), (s * 0.44, 2.10, 2.55 + 0.3)], 0.016, 4) for s in (-1, 1)]
    m.add(ROPE, [*coils, *ropes])
    pulley = lambda y: [block(-0.17, 0.17, y - 0.2, y + 0.2, 2.45, 2.65, bevel=0.02), move(turn(cylinder(0.15, 0.24, (0, 0, 0), 12), 'z', 90), 0, y, 2.55)]
    m.add(DARK, [*pulley(8.28), *pulley(hook_y + 0.5)])
    m.add(IRON, [tube([(0, hook_y + 0.3, 2.55), (0, hook_y - 0.05, 2.55), (0.1, hook_y - 0.2, 2.55), (0, hook_y - 0.32, 2.55), (-0.09, hook_y - 0.24, 2.55)], 0.024, 6), bar((0, hook_y - 0.3, 2.55), (0, 2.7, 2.55), 0.02)])
    m.add('stone-marble', move(tkit.bev(block(-0.62, 0.62, 0, 0.62, -0.42, 0.42, bevel=0), 0.02), 0, 2.08 - 0.62 + 0.03, 2.55))      # the stone: clear of the ground by more than a man
    m.add(WOOD, [bar((s * 3.0, -0.2, -5.2), (s * 3.05, 0.55, -5.35), 0.07) for s in (-1, 1)])                            # the stays' pegs
    parts.lantern(m, place(1.02, 2.1, wz + 0.42), 'night', 143.0, size=1.1)
    m.add(IRON, bar((1.02, 2.3, wz + 0.1), (1.02, 2.1, wz + 0.44), 0.012, 4), 'night')
    parts.lantern(m, place(0.0, 7.4, 2.12), 'night', 0, size=1.2)
    m.anchor('walker', 0.0, wy - math.sqrt((r - 0.24) ** 2 - 0.40 ** 2), wz + 0.40, 0)
    m.anchor('hung', 0.0, 2.1, 2.55, 0)
    return m


def scaffold(bays=3, lift=2.05, lifts=3, deep=1.25, bay=1.9):
    """Poles lashed in lifts with boards on them, against a wall at z = 0, standing out along +z."""
    m = tkit.Model('scaffold')
    w = bays * bay
    xs = [-w / 2 + bay * k for k in range(bays + 1)]
    top = lift * lifts + 0.9
    m.add(WOOD, scatter(geo(bar((0, -0.1, 0), (0.03, top, 0.0), 0.055)), [place(x, 0, z, 40 * k) for k, x in enumerate(xs) for z in (0.18, deep)]))
    m.add(WOOD, scatter(geo(bar((-w / 2 - 0.35, 0, 0), (w / 2 + 0.35, 0, 0), 0.045)), [shift(0, lift * j + d, z) for j in range(1, lifts + 1) for z in (0.24, deep + 0.06) for d in (0.0, 0.95)]))
    m.add(WOOD, scatter(geo(bar((0, 0, -0.05), (0, 0, deep + 0.3), 0.042)), [shift(x + 0.07, lift * j - 0.08, 0) for j in range(1, lifts + 1) for x in xs]))
    m.add(ROPE, scatter(geo(lathe([(0.05, -0.06), (0.078, -0.05), (0.078, 0.05), (0.05, 0.06)], 8)), [shift(x, lift * j, z) for j in range(1, lifts + 1) for x in xs for z in (0.18, deep)]))
    plank = geo(block(-w / 2 - 0.25, w / 2 + 0.25, 0, 0.045, -0.125, 0.125, bevel=0))
    m.add(DARK, scatter(plank, [place(0.03 * (-1) ** k, lift * j + 0.01, 0.38 + 0.27 * k, 0.4 * (-1) ** (k + j)) for j in range(1, lifts + 1) for k in range(3)]))
    for j in range(lifts):                                             # ladders, a lift each, by turns at either end
        x0, s = (-w / 2 + 0.55, 1) if j % 2 == 0 else (w / 2 - 0.55, -1)
        foot, tip = np.array([x0, lift * j + 0.03, deep + 0.38]), np.array([x0 + s * 0.12, lift * (j + 1) + 0.75, deep - 0.02 + 0.16])
        m.add(WOOD, [bar(tuple(foot + [d, 0, 0]), tuple(tip + [d, 0, 0]), 0.03, 5) for d in (-0.19, 0.19)] + [bar(tuple(foot + (tip - foot) * t + [-0.2, 0, 0]), tuple(foot + (tip - foot) * t + [0.2, 0, 0]), 0.018, 5) for t in np.linspace(0.08, 0.92, 9)])
    tub = lathe([(0, 0), (0.17, 0), (0.21, 0.26), (0.18, 0.26), (0.15, 0.04), (0, 0.04)], 10)
    m.add(DARK, [move(tkit.copy(tub), x, lift * j + 0.06, 0.7) for x, j in ((0.9, 1), (-1.3, 2))])
    m.add('stone-plaster', [move(cylinder(0.165, 0.03, (0, 0, 0), 10), x, lift * j + 0.24, 0.7) for x, j in ((0.9, 1), (-1.3, 2))])
    parts.lantern(m, place(w / 2 - 0.1, lift + 1.0, deep + 0.05), 'night', 0)
    parts.lantern(m, place(-0.6, 2 * lift - 0.1, deep + 0.05), 'night', 143.0)
    return m


def lodge():
    """The masons' lodge: a tiled lean-to with two trades' benches side by side, everything for each to hand. 7 m by 3."""
    m = tkit.Model('lodge')
    W, D = 7.2, 3.0
    for x in (-3.5, 0.0, 3.5):
        m.add(WOOD, block(x - 0.11, x + 0.11, 0, 2.55, D / 2 - 0.22, D / 2, bevel=0.015))
        m.add(WOOD, block(x - 0.11, x + 0.11, 0, 3.75, -D / 2, -D / 2 + 0.22, bevel=0.015))
        m.add('stone-travertine', block(x - 0.2, x + 0.2, -0.1, 0.16, D / 2 - 0.31, D / 2 + 0.09, bevel=0.02))
        m.add(WOOD, [beam((x + s * 0.02, 1.85, D / 2 - 0.11), (x + s * 0.72, 2.5, D / 2 - 0.11), 0.1) for s in (-1, 1) if abs(x + s * 0.72) < 3.6])
    m.add(WOOD, [block(-W / 2, W / 2, 2.52, 2.72, D / 2 - 0.23, D / 2 + 0.01, bevel=0.012), block(-W / 2, W / 2, 3.7, 3.9, -D / 2, -D / 2 + 0.22, bevel=0.012)])
    m.add(DARK, tkit.planks(-W / 2 + 0.05, W / 2 - 0.05, 0.05, 3.7, -D / 2 + 0.03, thick=0.05, count=22, bevel=0))
    parts.roof_tile(m, -W / 2, W / 2, -D / 2, D / 2, 2.74, pitch=21, style='lean', over=0.35, layer='day', seed='lodge', antefix=False)
    parts.roof_slate(m, -W / 2, W / 2, -D / 2, D / 2, 2.74, pitch=21, style='lean', over=0.35, layer='night', seed='lodge', timber=False)
    for x in (-1.75, 1.75):                                          # one bench each: the same bench, set up for a different hand
        m.add(WOOD, [block(x - 1.25, x + 1.25, 0.80, 0.90, -0.62 + 0.27 * k, -0.365 + 0.27 * k, bevel=0) for k in range(3)])
        m.add(WOOD, [block(x + s * 1.05 - 0.07, x + s * 1.05 + 0.07, 0, 0.8, z - 0.07, z + 0.07, bevel=0.01) for s in (-1, 1) for z in (-0.5, 0.05)] + [block(x - 1.05, x + 1.05, 0.22, 0.28, -0.52, 0.07, bevel=0)])
    # the mason's: a capital half cut, chisels in a row, a mallet, a square, a plumb
    leaf = lambda a, y0, tall: turn(move(block(-0.055, 0.055, y0, y0 + tall, 0.0, 0.05, bevel=0.018), 0, 0, 0.175), 'y', a)      # a capital roughed out: its leaves still blocks
    cap = join(lathe([(0, 0), (0.17, 0), (0.18, 0.05), (0.165, 0.2), (0.21, 0.34), (0, 0.34)], 16), *[leaf(45 * k, 0.04, 0.15) for k in range(8)], *[leaf(45 * k + 22.5, 0.10, 0.19) for k in range(8)], block(-0.25, 0.25, 0.34, 0.42, -0.25, 0.25, bevel=0.012))
    m.add('stone-marble', move(cap, -2.2, 0.9, -0.3))
    chisel = geo(join(tube([(0, 0, 0), (0, 0, 0.16), (0, 0, 0.24)], [0.011, 0.011, 0.005], 6)))
    m.add(IRON, scatter(chisel, [place(-1.62 + 0.085 * k, 0.912, -0.28 + 0.03 * (k % 2), 4 * (-1) ** k, 0.8 + 0.06 * k) for k in range(8)]))
    mallet = geo(join(tube([(0, 0, 0), (0, 0, 0.2)], 0.013, 6), turn(lathe([(0, 0.18), (0.05, 0.18), (0.062, 0.24), (0.055, 0.33), (0, 0.33)], 10), 'x', 90)))
    m.add(WOOD, scatter(mallet, [place(-0.86, 0.955, -0.42, 25), place(1.02, 0.955, -0.32, 200), place(-2.75, 0.955, 0.0, 100)]))
    m.add(IRON, [block(-1.7, -1.3, 0.9, 0.912, 0.02, 0.06, bevel=0), block(-1.34, -1.3, 0.9, 0.912, -0.24, 0.06, bevel=0)])
    # the joiner's: a plane, a frame saw, a shutter leaf in pieces, shavings under
    m.add(WOOD, [block(0.62, 0.92, 0.9, 0.985, -0.1, -0.02, bevel=0.012), block(1.5, 2.85, 0.9, 0.935, -0.55, -0.45, bevel=0), block(1.5, 2.85, 0.9, 0.935, -0.1, 0.0, bevel=0), block(1.5, 1.6, 0.936, 0.97, -0.55, 0.0, bevel=0), block(2.75, 2.85, 0.936, 0.97, -0.55, 0.0, bevel=0)] + [block(1.62, 2.73, 0.937, 0.95, -0.42 + 0.065 * k, -0.375 + 0.065 * k, bevel=0) for k in range(5)])
    saw = join(bar((0, 0, 0), (0, 0.62, 0), 0.016), bar((0.9, 0, 0), (0.9, 0.62, 0), 0.016), bar((0, 0.32, 0), (0.9, 0.32, 0), 0.014))
    m.add(WOOD, move(saw, 1.2, 1.55, -D / 2 + 0.1))
    m.add(IRON, block(1.2, 2.1, 1.555, 1.60, -D / 2 + 0.097, -D / 2 + 0.103, bevel=0))
    m.add(ROPE, bar((1.2, 2.16, -D / 2 + 0.1), (2.1, 2.16, -D / 2 + 0.1), 0.008, 4))
    curls = geo(tube([(0.045 * math.sin(a) * (1 + 0.1 * a), 0.045 + 0.045 * math.cos(a), 0.012 * a) for a in np.linspace(0, 5.0, 6)], 0.007, 3))
    r = tkit.rng('curls')
    m.add('stone-bread', scatter(curls, [coarse(r, 0.7 + 2.1 * r.random(), 0.0, -0.55 + 1.25 * r.random(), 1.2, step=45) for _ in range(26)]))
    # on the wall between them, what both reach for; under the benches, stone and board
    m.add(IRON, [bar((x, 2.35, -D / 2 + 0.09), (x + 0.02, 1.75 - 0.1 * (k % 3), -D / 2 + 0.09), 0.014, 5) for k, x in enumerate((-3.0, -2.8, -2.6, -2.4, -0.7, -0.5, 0.5, 0.7))] + [block(x - 0.07, x + 0.07, 1.68, 1.76, -D / 2 + 0.06, -D / 2 + 0.12, bevel=0) for x in (-2.8, -2.4, -0.5, 0.7)])
    m.add(WOOD, block(-3.2, 3.2, 2.36, 2.42, -D / 2 + 0.05, -D / 2 + 0.12, bevel=0))
    m.add(ROPE, [move(turn(lathe([(0.15, -0.03), (0.21, -0.03), (0.21, 0.03), (0.15, 0.03)], 14), 'x', 90), x, 2.05, -D / 2 + 0.12) for x in (-1.6, -1.2)])
    m.add('stone-marble', [block(-2.6, -2.05, 0.28, 0.62, -0.45, 0.0, bevel=0.02), block(-1.9, -1.45, 0.28, 0.5, -0.4, 0.0, bevel=0.02)])
    m.add(WOOD, [block(0.8, 2.7, 0.28 + 0.045 * k, 0.32 + 0.045 * k, -0.48 + 0.03 * (k % 3), -0.16 + 0.03 * (k % 2), bevel=0) for k in range(6)])
    for x, watts in ((-1.75, 0), (1.75, 143.0)):
        parts.lantern(m, place(x, 2.5, 0.35), 'night', watts)
    m.anchor('mason', -1.6, 0, 0.62, 180)
    return m


def lodge_day():
    """What the sunlit ground throws back in under the lodge's roof: without it the benches were a black hole by day."""
    m = tkit.Model('lodge-day')
    for x in (-1.75, 1.75):
        m.light((x, 1.5, 1.2), 'lit-window', 60.0, 0.1, 'day')
    return m


def kit_cart():
    """A handcart drawn up with all it takes to start work on bare ground: every tool in its place, ready to go. Its shafts toward +z."""
    m = tkit.Model('kit-cart')
    for s in (-1, 1):
        rim = join(lathe([(0.43, -0.035), (0.5, -0.035), (0.5, 0.035), (0.43, 0.035)], 16), lathe([(0, -0.08), (0.09, -0.08), (0.09, 0.08), (0, 0.08)], 8), *[block(-0.02, 0.02, -0.018, 0.018, 0.07, 0.45, bevel=0) if not k else turn(block(-0.02, 0.02, -0.018, 0.018, 0.07, 0.45, bevel=0), 'y', 60 * k) for k in range(6)])
        m.add(WOOD, move(turn(rim, 'z', 90), s * 0.72, 0.5, 0.0))
        m.add(IRON, move(turn(lathe([(0.495, -0.04), (0.512, -0.04), (0.512, 0.04), (0.495, 0.04)], 16), 'z', 90), s * 0.72, 0.5, 0.0))
    m.add(WOOD, [block(-0.6, 0.6, 0.62, 0.68, -1.15, 1.0, bevel=0.01), *[beam((s * 0.42, 0.66, 0.2), (s * 0.36, 0.55, 2.3), 0.07) for s in (-1, 1)], bar((-0.45, 0.56, 2.2), (0.45, 0.56, 2.2), 0.03), beam((0.3, 0.6, 1.9), (0.3, 0.0, 1.95), 0.06), bar((-0.7, 0.5, 0), (0.7, 0.5, 0), 0.04)])
    m.add(WOOD, [block(s * 0.6 - 0.02, s * 0.6 + 0.02, 0.68 + 0.17 * k, 0.80 + 0.17 * k, -1.15, 1.0, bevel=0) for s in (-1, 1) for k in range(2)] + [block(-0.6, 0.6, 0.68 + 0.17 * k, 0.80 + 0.17 * k, z - 0.02, z + 0.02, bevel=0) for z in (-1.13, 0.98) for k in range(2)])
    m.add(WOOD, [block(s * 0.57 - 0.03, s * 0.57 + 0.03, 0.68, 1.55, z - 0.03, z + 0.03, bevel=0) for s in (-1, 1) for z in (-1.05, 0.0)] + [block(-0.62, 0.62, 1.5, 1.55, z - 0.025, z + 0.025, bevel=0) for z in (-1.05, 0.0)])
    hafts = [((-0.42 + 0.17 * k), 0.72, -1.0, 2.05 + 0.08 * (k % 3)) for k in range(6)]
    m.add(WOOD, [bar((x, y, z), (x * 1.05, top, z - 0.12), 0.017, 4) for x, y, z, top in hafts])
    blade = {0: prism([(-0.075, 0), (0.075, 0), (0.085, 0.14), (0.05, 0.23), (0, 0.26), (-0.05, 0.23), (-0.085, 0.14)], -0.006, 0.010, 'z'), 1: prism([(-0.17, 0.03), (0, 0.055), (0.17, 0.0), (0.0, 0.0)], -0.018, 0.018, 'z'), 2: join(block(-0.09, 0.05, 0, 0.055, -0.028, 0.028, bevel=0), block(0.05, 0.11, 0.004, 0.05, -0.024, 0.024, bevel=0))}
    m.add(IRON, [move(tkit.copy(blade[k % 3]), x * 1.05, top - 0.02, z - 0.12) for k, (x, y, z, top) in enumerate(hafts)])
    m.add(ROPE, move(lathe([(0.11, 0), (0.2, 0), (0.19, 0.05), (0.205, 0.07), (0.19, 0.11), (0.2, 0.14), (0.18, 0.19), (0.11, 0.18)], 12), 0.3, 0.69, 0.62))
    pail = lambda: lathe([(0, 0), (0.14, 0), (0.2, 0.24), (0.17, 0.24), (0.12, 0.04), (0, 0.04)], 10)
    m.add(DARK, [move(pail(), x, 0.69, z) for x, z in ((-0.32, 0.6), (0.28, 0.1))])
    m.add(IRON, [bar((-0.32 + 0.05 * k, 0.8, 0.62 + 0.04 * (k % 2)), (-0.36 + 0.06 * k, 1.06 + 0.03 * (k % 3), 0.66), 0.011, 4) for k in range(4)])
    m.add('stone-gold', [ball(0.05, (0.28 + 0.05 * k, 0.94, 0.12), 1) for k in range(2)])
    m.add('stone-cloth-violet', geo(prism([(-0.2, 0), (0.2, 0), (0.14, -0.5), (-0.12, -0.46)], 0.0, 0.02, 'z')).xf(place(0.61, 1.2, -0.5, 90)))
    parts.lantern(m, place(0.0, 1.5, 0.08), 'night', 143.0, size=0.8)
    return m


PEGS = ('stone-fruit-red', 'stone-fruit-gold', 'stone-cloth-green', 'stone-cloth-blue')
GLOWS = ('lit-magenta', 'lit-lamp', 'lit-cyan', 'lit-violet')


def works_board():
    """The yard's board: ruled in rows and columns under a little roof, a peg in each square for how the job stands. Anybody can
    read it, and anybody can move a peg."""
    m = tkit.Model('works-board')
    W, y0, y1 = 2.5, 0.85, 2.25
    m.add(WOOD, [block(s * W / 2 - 0.08, s * W / 2 + 0.08, -0.2, 2.62, -0.08, 0.08, bevel=0.012) for s in (-1, 1)] + [block(-W / 2, W / 2, y, y + 0.1, -0.05, 0.07, bevel=0.01) for y in (y0 - 0.1, y1)])
    m.add('stone-infill', block(-W / 2 + 0.08, W / 2 - 0.08, y0, y1, -0.03, 0.03, bevel=0))
    m.add(DARK, block(-W / 2 + 0.08, W / 2 - 0.08, y1 - 0.2, y1, 0.03, 0.036, bevel=0))
    cols, rows = 6, 5
    cw, rh = (W - 0.16) / cols, (y1 - 0.2 - y0) / rows
    m.add(DARK, [block(-W / 2 + 0.08 + cw * k - 0.008, -W / 2 + 0.08 + cw * k + 0.008, y0, y1, 0.03, 0.04, bevel=0) for k in range(1, cols)] + [block(-W / 2 + 0.08, W / 2 - 0.08, y0 + rh * k - 0.008, y0 + rh * k + 0.008, 0.03, 0.04, bevel=0) for k in range(1, rows)])
    peg = geo(ball(0.042, (0, 0, 0.02), 2))
    r = tkit.rng('pegs')
    for layer, keys in (('day', PEGS), ('night', GLOWS)):
        by = {}
        for i in range(cols):
            for j in range(rows):
                done = (i + 0.6 * j) / (cols + 1.5) + 0.25 * tkit.h((i, j), 97) / 97
                if done < 0.78:
                    by.setdefault(keys[min(3, int(done * 4.4))], []).append(shift(-W / 2 + 0.08 + cw * (i + 0.5), y0 + rh * (j + 0.5), 0.04))
        for key, at in by.items():
            m.add(key, scatter(peg, at), layer)
    m.add('stone-marble', scatter(geo(block(-0.13, 0.13, -0.045, 0.045, 0.0, 0.006, bevel=0)), [shift(-W / 2 + 0.08 + cw * (i + 0.5), y1 - 0.1, 0.036) for i in range(cols)]))
    m.add(WOOD, [geo(block(-W / 2 - 0.3, W / 2 + 0.3, 0, 0.035, 0.0, 0.2, bevel=0)).xf(shift(0, 2.80, 0) @ tkit.rot('y', a) @ tkit.rot('x', 32) @ shift(0, 0.012 * (1 - k), 0.17 * k)) for a in (0, 180) for k in range(3)] + [block(s * W / 2 - 0.05, s * W / 2 + 0.05, 2.58, 2.68, -0.42, 0.42, bevel=0.01) for s in (-1, 1)])
    m.add(WOOD, block(-W / 2, W / 2, 0.70, 0.735, 0.05, 0.2, bevel=0))
    m.add(DARK, move(props.basket_shape(0.1, 0.1), 0.9, 0.735, 0.13))
    parts.lantern(m, place(0.0, 2.72, 0.52), 'night', 143.0, size=0.9)
    m.add(IRON, bar((0, 2.72, 0.02), (0, 2.72, 0.54), 0.012, 4), 'night')
    return m


def stock():
    """What the yard has in: dressed blocks on bearers, drums for a shaft, sand and lime, boards in stick. Town-frame places are west.py's."""
    out = {}
    m = out['blocks'] = tkit.Model('stock-blocks')
    r = tkit.rng('blocks')
    proto = geo(tkit.bev(block(-0.5, 0.5, 0, 1, -0.5, 0.5, bevel=0), 0.025))
    at = []
    for j, n in enumerate((4, 3, 1)):
        for k in range(n):
            at.append(place(-1.35 + 0.92 * k + 0.4 * j + 0.05 * r.random(), 0.12 + 0.56 * j, 0.06 * (r.random() - 0.5), 5 * (r.random() - 0.5), (0.84 + 0.05 * r.random(), 0.55, 0.95 + 0.1 * r.random())))
    at.append(place(1.9, 0.0, 1.15, 28, (0.8, 0.5, 0.6)))
    m.add('stone-travertine', scatter(proto, at))
    m.add(WOOD, [block(-1.9, 1.9, 0, 0.12, z - 0.07, z + 0.07, bevel=0.01) for z in (-0.3, 0.3)])
    m = out['drums'] = tkit.Model('stock-drums')
    drum = geo(lathe([(0, 0), (0.48, 0), (0.5, 0.02), (0.5, 0.78), (0.48, 0.8), (0.07, 0.8), (0.07, 0.72), (0, 0.72)], 26))
    m.add('stone-travertine', scatter(drum, [shift(0, 0, 0), place(1.25, 0, 0.25, 0), place(0.05, 0.8, 0.02, 40), shift(0.55, 0.5, -1.15) @ tkit.rot('z', 90), shift(2.35, 0.5, -0.6) @ tkit.rot('y', 24) @ tkit.rot('x', 90)]))
    m = out['sand'] = tkit.Model('stock-sand')
    heap = lathe([(0, -0.05), (1.45, -0.05), (1.15, 0.22), (0.62, 0.62), (0.2, 0.88), (0, 0.92)], 24)
    flora.rough(heap, 0.10, 1.6, 3)
    m.add('stone-earth', heap)
    m.add(WOOD, bar((0.45, 0.35, 0.5), (1.0, 1.45, 0.95), 0.018, 5))
    m.add(IRON, geo(block(-0.12, 0.12, -0.28, 0.02, -0.012, 0.012, bevel=0)).xf(shift(0.45, 0.4, 0.5) @ tkit.rot('x', 24) @ tkit.rot('z', -24)))
    vat = lathe([(0, 0), (0.62, 0), (0.7, 0.5), (0.62, 0.5), (0.56, 0.1), (0, 0.1)], 20)
    m.add(DARK, move(vat, -1.9, 0, 0.9))
    m.add('stone-plaster', move(cylinder(0.61, 0.05, (0, 0, 0), 20), -1.9, 0.38, 0.9))
    m.add(IRON, [move(lathe([(0.63 + 0.08 * t, 0.5 * t - 0.02), (0.655 + 0.08 * t, 0.5 * t - 0.02), (0.655 + 0.08 * t, 0.5 * t + 0.02), (0.63 + 0.08 * t, 0.5 * t + 0.02)], 20), -1.9, 0, 0.9) for t in (0.2, 0.8)])
    m = out['boards'] = tkit.Model('stock-boards')
    board = geo(block(-1.7, 1.7, 0, 0.05, -0.13, 0.13, bevel=0))
    m.add(WOOD, scatter(board, [place(0.06 * (r.random() - 0.5), 0.12 + 0.085 * j, -0.42 + 0.28 * k, 0.8 * (r.random() - 0.5)) for j in range(7) for k in range(4 if j < 6 else 2)]))
    m.add(DARK, scatter(geo(block(-0.03, 0.03, 0, 0.034, -0.56, 0.56, bevel=0)), [shift(x, 0.17 + 0.085 * j, 0) for j in range(6) for x in (-1.3, 0, 1.3)] + [place(x, 0.0, 0, 0, (2.4, 3.4, 1)) for x in (-1.3, 0, 1.3)]))
    return out


# -- behind the taverns

def sheet(w, h, seed, blow=0.10):
    """A sheet on a line along x at y = 0: over it, down h, with the air in it."""
    n, k = 9, 4
    r = tkit.rng(('sheet', seed))
    p, q = 6 * r.random(), 1.4 + r.random()
    rings = []
    for i in range(n + 1):
        u = i / n
        ring = []
        for j in range(k + 1):
            t = j / k
            ring.append((-w / 2 + w * u, -h * t, 0.022 + blow * t * math.sin(q * TAU * u + p) + 0.6 * blow * t * t * math.sin(p + 2.2 * u) + 0.012 * math.sin(26 * u + p) * (1 - t)))
        rings.append(ring)
    front = [[tuple(v) for v in ring] for ring in rings]
    return tkit.loft([ring + [(x, y, z - 0.012) for x, y, z in reversed(ring)] for ring in front])


def drying(length=7.2, post=2.02):
    """Two lines of sheets side by side along x, hung by two people who would each do it their own way: the near line edge to
    edge and pegged square, the far one thrown over as they came. A tub, a basket, a paddle."""
    m = tkit.Model('drying')
    pegs, hung = [], {}
    square = geo(sheet(1.55, 1.24, 'square', 0.07))
    odd = [geo(sheet(0.80, 0.98, 'odd', 0.12)), geo(sheet(0.80, 0.46, 'behind', 0.03))]
    for row, z in enumerate((0.75, -0.75)):
        for x in (-length / 2, 0.0, length / 2):
            m.add(WOOD, bar((x, -0.2, z), (x + 0.03, post + 0.12, z), 0.05))
            m.add(WOOD, block(x - 0.2, x + 0.2, post - 0.06, post, z - 0.03, z + 0.03, bevel=0))
        for a in (-1, 0):
            sag = lambda t: post - 0.02 - 0.16 * 4 * t * (1 - t)
            m.add(ROPE, tube([(a * length / 2 + length / 2 * t, sag(t), z) for t in np.linspace(0, 1, 9)], 0.010, 4))
            for k in range(2 if row == 0 else 3):
                n = 2 if row == 0 else 3
                t = (k + 0.5) / n
                x = a * length / 2 + length / 2 * t
                wide = 1.55 if row == 0 else 0.80
                turned = 0 if row == 0 else (tkit.h((a, k, 2), 13) - 6) * 0.6
                mat = 'stone-cloth-cream' if row == 0 else ('stone-cloth-cream', 'stone-cloth-blue', 'stone-cloth-ochre', 'stone-cloth-cream', 'stone-cloth-red')[tkit.h((k, a, 5), 5)]
                S = place(x, sag(t) + 0.02, z) @ tkit.rot('z', turned) @ np.diag([1.0, 1.0 if row == 0 else 0.8 + 0.1 * (tkit.h((k, a, 1), 11) % 5), 1.0, 1.0])
                hung.setdefault((0 if row == 0 else 1, mat), []).append(S)
                if row:                                                # thrown over: its other end hangs behind
                    hung.setdefault((2, mat), []).append(S @ tkit.shift(0, 0, -0.03))
                pegs += [shift(x + s * wide * 0.42, sag(t) + 0.0, z + 0.02) for s in (-1, 1)] if row == 0 else []
    for (kind, mat), at in hung.items():
        m.add(mat, scatter((square, *odd)[kind], at))
    m.add(DARK, scatter(geo(block(-0.012, 0.012, -0.07, 0.06, -0.02, 0.035, bevel=0)), pegs))
    tub = lathe([(0, 0), (0.42, 0), (0.5, 0.42), (0.44, 0.42), (0.38, 0.08), (0, 0.08)], 18)
    m.add(DARK, move(tub, 2.6, 0, 2.0))
    m.add('lit-water', move(cylinder(0.43, 0.03, (0, 0, 0), 18), 2.6, 0.33, 2.0))
    m.add('stone-cloth-cream', move(flora.rough(ball(0.26, (0, 0, 0), 2, (1.1, 0.42, 0.9)), 0.05, 6, 4), 2.6, 0.36, 2.0))
    m.add(WOOD, bar((2.3, 0.2, 1.9), (3.1, 1.15, 2.35), 0.02, 5))
    m.add(ROPE, move(props.basket_shape(0.34, 0.3), 1.2, 0, 1.75))
    m.add('stone-cloth-cream', move(flora.rough(ball(0.3, (0, 0, 0), 2, (1.0, 0.5, 1.0)), 0.06, 5, 9), 1.2, 0.3, 1.75))
    for x in (-length / 2, length / 2):
        parts.lantern(m, place(x, post + 0.02, 1.24), 'night', 143.0 if x < 0 else 0.0, size=0.8)
        m.add(IRON, bar((x, post - 0.0, 0.72), (x, post + 0.02, 1.26), 0.012, 4), 'night')
    towel = sheet(0.50, 0.72, 'towel', 0.05)                          # the one she has in her hands: west.py's laundress holds its two corners
    m.add('stone-cloth-blue', geo(towel).xf(place(-0.95, 1.925, 0.80)))
    m.anchor('hanger', -0.95, 0, 1.28, 180)
    return m


def packing():
    """Two ways to send the same goods: crates all of one size, each thing in its own square, stacked true; and beside them
    whatever came to hand, roped into one bundle."""
    m = tkit.Model('packing')
    crate = geo(join(block(-0.36, 0.36, 0, 0.03, -0.26, 0.26, bevel=0), *[block(-0.36, 0.36, 0.06 + 0.15 * k, 0.15 + 0.15 * k, s * 0.26 - 0.012, s * 0.26 + 0.012, bevel=0) for k in range(3) for s in (-1, 1)],
                     *[block(s * 0.36 - 0.012, s * 0.36 + 0.012, 0.06 + 0.15 * k, 0.15 + 0.15 * k, -0.26, 0.26, bevel=0) for k in range(3) for s in (-1, 1)], *[block(sx * 0.33 - 0.02, sx * 0.33 + 0.02, 0, 0.42, sz * 0.23 - 0.02, sz * 0.23 + 0.02, bevel=0) for sx in (-1, 1) for sz in (-1, 1)]))
    at = [place(-1.55 + 0.76 * (k % 2), 0.10 + 0.43 * (k // 2), 0.0) for k in range(6)] + [place(-0.62, 0.10, 0.86, 90), place(-1.6, 0.0, 1.05, 12)]
    m.add(WOOD, scatter(crate, at))
    m.add(DARK, [block(-1.95, -0.4, 0, 0.09, z - 0.05, z + 0.05, bevel=0) for z in (-0.18, 0.18)])
    cells = [M @ shift(-0.24 + 0.16 * i, 0.20, -0.14 + 0.14 * j) for M in (at[4], at[5], at[7]) for i in range(4) for j in range(3)]
    jar = geo(lathe([(0, 0), (0.045, 0), (0.06, 0.09), (0.05, 0.17), (0.028, 0.2), (0.036, 0.23), (0, 0.23)], 8))
    m.add('stone-clay', scatter(jar, cells))
    m.add(WOOD, [geo(block(-0.33, 0.33, 0.2, 0.36, z - 0.006, z + 0.006, bevel=0)).xf(M) for M in (at[4], at[5], at[7]) for z in (-0.07, 0.07)])
    sack = lathe([(0, 0), (0.24, 0.0), (0.33, 0.12), (0.31, 0.36), (0.18, 0.54), (0.06, 0.60), (0.075, 0.64), (0.13, 0.72), (0, 0.68)], 12)
    flora.rough(sack, 0.08, 4.0, 2)
    sack = geo(sack)
    m.add('stone-bread', scatter(sack, [place(0.75, 0, -0.1, 20), place(1.3, 0, 0.12, 130, 0.92), place(1.0, 0.38, 0.0, 220, 0.8)]))
    bale = block(1.45, 2.15, 0.0, 0.62, -0.42, 0.32, bevel=0.09)
    tkit.dice(bale, 0.36)
    m.add('stone-cloth-ochre', flora.rough(bale, 0.04, 4.0, 5))
    m.add(ROPE, [tube([(x, 0.31 + 0.335 * math.sin(a), -0.05 + 0.39 * math.cos(a)) for a in np.linspace(0, TAU, 13)], 0.018, 4) for x in (1.62, 1.98)])
    m.add(ROPE, move(props.basket_shape(0.26, 0.3), 0.55, 0, 0.75))
    m.add('stone-fruit-gold', scatter(geo(ball(0.06, (0, 0, 0), 1)), [shift(0.55 + 0.13 * math.sin(2.4 * k) * (k % 3) / 2, 0.29 + 0.03 * (k % 2), 0.75 + 0.13 * math.cos(2.4 * k) * (k % 3) / 2) for k in range(9)]))
    m.add('stone-clay', geo(move(props.amphora_shape(0.85), 0, 0, 0)).xf(shift(1.25, 0.14, 0.95) @ tkit.rot('z', 84)))
    return m


def well():
    """A round kerb worn by ropes, a windlass under two slopes of boards."""
    m = tkit.Model('well')
    m.add('stone-travertine', lathe([(0.62, -0.1), (0.92, -0.1), (0.90, 0.72), (0.96, 0.74), (0.96, 0.86), (0.58, 0.86), (0.58, 0.74), (0.62, 0.72)], 20))
    m.add('stone-travertine', lathe([(0.9, -0.05), (1.35, -0.05), (1.32, 0.09), (0.9, 0.11)], 10))
    m.add('stone-dark', cylinder(0.62, 0.02, (0, 0.18, 0), 24))
    m.add(WOOD, [block(s * 1.05 - 0.08, s * 1.05 + 0.08, 0, 2.3, -0.08, 0.08, bevel=0.012) for s in (-1, 1)] + [move(turn(cylinder(0.1, 2.0, (0, 0, 0), 10), 'z', 90), 0, 1.6, 0)])
    m.add(IRON, tube([(1.12, 1.6, 0), (1.3, 1.6, 0), (1.3, 1.28, 0.14), (1.52, 1.28, 0.14)], 0.018, 6))
    m.add(ROPE, [tube([(-0.12 + 0.033 * k, 1.6, 0), (-0.09 + 0.033 * k, 1.6, 0)], 0.125 + 0.008 * (k % 2), 8) for k in range(7)] + [bar((0.1, 1.55, 0.11), (0.1, 1.02, 0.11), 0.014, 4)])
    pail = lathe([(0, 0), (0.12, 0), (0.15, 0.24), (0.13, 0.24), (0.1, 0.03), (0, 0.03)], 12)
    m.add(DARK, move(tkit.copy(pail), 0.1, 0.72, 0.11))
    m.add(DARK, move(pail, 1.25, 0.05, 0.75))
    m.add(WOOD, [geo(block(-1.35, 1.35, 0, 0.03, 0.0, 0.27, bevel=0)).xf(shift(0, 2.62, 0) @ tkit.rot('y', a) @ tkit.rot('x', 34) @ shift(0, 0.015 * (3 - k), 0.23 * k)) for a in (0, 180) for k in range(4)] + [beam((s * 1.05, 2.25, -0.62), (s * 1.05, 2.25, 0.62), 0.09) for s in (-1, 1)] + [block(-1.36, 1.36, 2.6, 2.68, -0.05, 0.05, bevel=0.01)])
    parts.lantern(m, place(-0.55, 2.3, 0.0), 'night', 143.0, size=0.9)
    return m


def coop():
    """A hen house on legs, its ramp down toward +z, and a run of baskets."""
    m = tkit.Model('coop')
    m.add(WOOD, [block(sx * 0.75 - 0.05, sx * 0.75 + 0.05, 0, 0.7, sz * 0.5 - 0.05, sz * 0.5 + 0.05, bevel=0) for sx in (-1, 1) for sz in (-1, 1)] + [block(-0.85, 0.85, 0.68, 0.74, -0.6, 0.6, bevel=0)])
    m.add(DARK, [tkit.planks(-0.8, 0.8, 0.74, 1.4, 0.55, thick=0.04, count=9, bevel=0), tkit.planks(-0.8, 0.8, 0.74, 1.4, -0.55, thick=0.04, count=9, bevel=0)] + [geo(tkit.planks(-0.55, 0.55, 0.74, 1.4, 0, thick=0.04, count=6, bevel=0)).xf(place(s * 0.8, 0, 0, 90)) for s in (-1, 1)])
    m.add('stone-dark', block(-0.16, 0.16, 0.78, 1.12, 0.56, 0.578, bevel=0))
    m.add('stone-thatch', flora.rough(prism([(-0.95, 1.36), (0.95, 1.36), (0.0, 2.0)], -1.05, 1.05, 'x', 0.03), 0.03, 6, 2))
    m.add(WOOD, [geo(block(-0.13, 0.13, 0, 0.03, 0, 1.15, bevel=0)).xf(shift(0, 0.76, 0.58) @ tkit.rot('x', 40))] + [geo(block(-0.13, 0.13, 0.03, 0.05, 0.12 + 0.17 * k, 0.145 + 0.17 * k, bevel=0)).xf(shift(0, 0.76, 0.58) @ tkit.rot('x', 40)) for k in range(6)])
    return m


def hen(pose=0):
    """A hen: a teardrop of a body, a red comb. pose 1 has her head to the ground."""
    body = join(ball(0.13, (0, 0.21, 0), 2, (0.82, 0.86, 1.22)), prism([(-0.10, 0.22), (-0.17, 0.40), (-0.27, 0.42), (-0.24, 0.30), (-0.14, 0.17)], -0.035, 0.035, 'x', 0.01))
    if pose:
        neck, head, beak = tube([(0, 0.24, 0.11), (0, 0.16, 0.22), (0, 0.075, 0.25)], [0.07, 0.045, 0.03], 7), (0, 0.065, 0.255), ((0, 0.055, 0.27), (0, 0.012, 0.295))
    else:
        neck, head, beak = tube([(0, 0.25, 0.10), (0, 0.33, 0.16), (0, 0.41, 0.165)], [0.075, 0.045, 0.032], 7), (0, 0.425, 0.17), ((0, 0.42, 0.195), (0, 0.41, 0.235))
    h = ball(0.038, head, 1)
    comb = block(-0.006, 0.006, 0.02, 0.055, -0.03, 0.03, bevel=0)
    comb = move(comb, *head) if not pose else move(turn(comb, 'x', 110), *head)
    legs = [tube([(s * 0.04, 0.13, 0.0), (s * 0.045, 0.0, 0.01), (s * 0.05, 0.004, 0.06)], 0.009, 4) for s in (-1, 1)]
    return geo(join(body, neck, h)), geo(comb), geo(join(*legs, tube([beak[0], beak[1]], [0.014, 0.003], 4)))


# -- what is grown

def vineyard(rows, long, gap, seed='vines'):
    """rows of vines along z about the origin, each trained on two cords between stakes. Grapes by Office hours; after them lamps among the leaves."""
    m = tkit.Model('vineyard')
    r = tkit.rng(seed)
    xs = [gap * (k - (rows - 1) / 2) for k in range(rows)]
    n = int(long / 2.6)
    zs = [-long / 2 + long * k / n for k in range(n + 1)]
    m.add(WOOD, scatter(geo(bar((0, -0.2, 0), (0.02, 1.75, 0), 0.04)), [place(x, 0, z, 90 * r.random()) for x in xs for z in zs]))
    m.add(ROPE, scatter(geo(bar((0, 0, -long / 2), (0, 0, long / 2), 0.008, 3)), [shift(x, y, 0) for x in xs for y in (0.85, 1.4)]))
    bole = geo(tube([(0, -0.1, 0), (0.05, 0.25, 0.03), (-0.03, 0.55, -0.02), (0.02, 0.85, 0.05), (0.0, 1.1, 0.35), (0.0, 1.28, 0.75)], [0.065, 0.05, 0.045, 0.036, 0.022, 0.010], 6))
    vines = [place(x + 0.05 * (r.random() - 0.5), 0, z + 1.3 + 0.2 * (r.random() - 0.5), 180 * (k % 2), 0.9 + 0.2 * r.random()) for x in xs for k, z in enumerate(zs[:-1])]
    m.add('stone-bark', scatter(bole, vines))
    leaves, fruit, ways = [], [], sprays('vine', (0.52, 0.62, 0.74), 0.15)
    for V in vines:
        x, z = V[0, 3], V[2, 3]
        for k in range(12):
            leaves.append(leafed(ways, r, x + 0.30 * (r.random() - 0.5), 0.72 + 0.78 * r.random(), z - 1.2 + 2.4 * r.random()))
        for k in range(2):
            fruit.append(coarse(r, x + 0.13 * (-1) ** k, 0.80 + 0.12 * r.random(), z - 0.8 + 1.2 * k + 0.3 * r.random(), 1.0, step=60))
    m.add('stone-sprig-box', scatter(flora.card(n=1), leaves))
    bunch = geo(join(*[ball(0.031 - 0.0007 * k, (0.050 * math.sin(2.4 * k) * (1 - k / 13), -0.020 * k, 0.050 * math.cos(2.4 * k) * (1 - k / 13)), 1) for k in range(11)], tube([(0, 0.0, 0), (0.01, 0.12, 0)], 0.006, 3)))
    m.add('stone-fruit-plum', scatter(bunch, fruit), 'day')
    m.add('lit-magenta', scatter(bunch, fruit[::3]), 'night')
    m.add('stone-fruit-plum', scatter(bunch, [f for k, f in enumerate(fruit) if k % 3]), 'night')
    for x, z in ((xs[-2], zs[2]), (xs[1], zs[-3])):
        m.light((x, 1.5, z), 'lit-magenta', 110.0, 0.4, 'night')
    return m


def kitchen_bed(w=4.4, d=1.9, crop=0):
    """A raised bed edged in wattle: a row crop by day, glowing caps after hours. crop: 0 cabbages, 1 leeks and marrows, 2 beans on poles."""
    m = tkit.Model('kitchen-bed')
    r = tkit.rng(('kitchen', crop))
    m.add('stone-earth', tkit.dice(block(-w / 2, w / 2, -0.05, 0.24, -d / 2, d / 2, bevel=0.04), 1.0))
    stake = geo(bar((0, -0.1, 0), (0, 0.38, 0), 0.02, 5))
    edge = [(-w / 2 - 0.03 + (w + 0.06) * k / 8, s * (d / 2 + 0.03)) for k in range(9) for s in (-1, 1)] + [(s * (w / 2 + 0.03), -d / 2 + d * k / 4) for k in range(1, 4) for s in (-1, 1)]
    m.add(WOOD, scatter(stake, [shift(x, 0, z) for x, z in edge]))
    withy = lambda ln, k: tube([(-ln / 2 + ln * i / 16, 0.05 + 0.065 * k, 0.026 * math.sin(math.pi * (i / 2 + k))) for i in range(17)], 0.02, 3)
    for k in range(4):
        for s in (-1, 1):
            m.add('stone-bark', geo(withy(w + 0.06, k)).xf(shift(0, 0, s * (d / 2 + 0.03))))
            m.add('stone-bark', geo(withy(d + 0.06, k)).xf(place(s * (w / 2 + 0.03), 0, 0, 90)))
    spots = [(-w / 2 + 0.4 + (w - 0.8) * i / 7 + 0.05 * r.random(), -d / 2 + 0.38 + (d - 0.76) * j / 2 + 0.05 * r.random()) for i in range(8) for j in range(3)]
    if crop == 0:
        leafs, hearts = [], []
        for x, z in spots:
            s = 0.8 + 0.35 * r.random()
            hearts.append(place(x, 0.32, z, 360 * r.random(), s))
            leafs += [place(x, 0.22, z, 72 * k + 30 * r.random()) @ tkit.rot('x', 48) @ np.diag([0.30 * s, 0.32 * s, 0.30 * s, 1.0]) for k in range(5)]
        m.add('stone-leaf-box', scatter(geo(flora.rough(ball(0.115, (0, 0, 0), 2, (1, 0.85, 1)), 0.02, 14, 3)), hearts))
        m.add('stone-sprig-box', scatter(flora.card(1.0, 1), leafs))
    elif crop == 1:
        m.add('stone-blade-grass', scatter(flora.card(1.0, 1), [place(x, 0.2, z, 360 * r.random()) @ np.diag([0.34, 0.5 + 0.15 * r.random(), 0.34, 1.0]) for x, z in spots for _ in range(2)]))
        m.add('stone-fruit-gold', scatter(geo(ball(0.12, (0, 0.1, 0), 2, (1.0, 0.75, 1.25))), [place(x, 0.22, z, 360 * r.random(), 0.7 + 0.6 * r.random()) for x, z in spots[1::5]]), 'day')
    else:
        poles, beans = [], []
        for i in range(4):
            x = -w / 2 + 0.6 + (w - 1.2) * i / 3
            poles += [bar((x + 0.32 * math.sin(a), 0.1, 0.42 * math.cos(a)), (x, 2.0, 0), 0.016, 5) for a in (0.3, 0.3 + TAU / 3, 0.3 + 2 * TAU / 3)]
            beans += flora.foliage([(x, 0.55, 0, 0.36, 1.1), (x, 1.15, 0, 0.26, 1.3), (x, 1.7, 0, 0.16, 1.2)], 26, 0.32, ('beans', i), n=1).mats
        m.add(WOOD, poles)
        m.add('stone-sprig-box', scatter(flora.card(n=1), beans))
    caps = {'lit-cyan': [], 'lit-magenta': [], 'lit-violet': []}
    st, cap, gl = (geo(g) for g in flora.mushroom(1.0, 'kitchen'))
    stems = []
    for k, (x, z) in enumerate(spots[crop::3]):
        M = place(x + 0.12, 0.2, z + 0.1, 360 * r.random(), 0.22 + 0.34 * r.random() ** 2)
        stems.append(M)
        caps[('lit-cyan', 'lit-cyan', 'lit-magenta', 'lit-violet')[(k + crop) % 4]].append(M)
    m.add('stone-fur-white', scatter(tkit.merge([st, gl]), stems), 'night')
    for key, at in caps.items():
        if at:
            m.add(key, scatter(cap, at), 'night')
    if crop == 0:
        m.light((0, 1.0, 0), 'lit-cyan', 150.0, 0.4, 'night')
    return m


def harvest():
    """Olives coming in: a cloth spread under the tree, a ladder up into it, baskets part full. The tree's foot is at the origin."""
    m = tkit.Model('harvest')
    cloth = block(-2.3, 1.9, -0.08, -0.034, -1.9, 2.1, bevel=0)
    tkit.dice(cloth, 0.62)
    for v in cloth.verts:
        if v.co.y > -0.05:
            edge = min(1.0, 2.2 * min(v.co.x + 2.3, 1.9 - v.co.x, v.co.z + 1.9, 2.1 - v.co.z))
            v.co.y += 0.012 * edge + 0.036 * edge * (1 + math.sin(5.1 * v.co.x + 2.0 * math.sin(3.3 * v.co.z)) * math.cos(4.3 * v.co.z + v.co.x))
        v.co.x += 0.10 * math.sin(2.2 * v.co.z + 1)
        v.co.z += 0.10 * math.sin(2.6 * v.co.x)
    m.add('stone-rope', turn(cloth, 'y', 14))
    foot, tip = np.array([1.15, 0.0, 1.75]), np.array([0.42, 3.15, 0.50])
    m.add(WOOD, [bar(tuple(foot + [d, 0, 0.5 * d]), tuple(tip + [0.7 * d, 0, 0.35 * d]), 0.028, 6) for d in (-0.24, 0.24)] + [bar(tuple(foot + (tip - foot) * t + [-0.25, 0, -0.12]), tuple(foot + (tip - foot) * t + [0.25, 0, 0.12]), 0.018, 5) for t in np.linspace(0.08, 0.92, 9)])
    r = tkit.rng('olives')
    olive = geo(ball(0.020, (0, 0, 0), 1, (1, 1.25, 1)))
    lying = [shift(-0.2 + 1.7 * r.gauss(0, 0.45), 0.05, 0.1 + 1.6 * r.gauss(0, 0.45)) for _ in range(70)]
    for x, z, s in ((-1.35, 1.5, 1.0), (-2.0, 0.9, 0.85), (1.75, 0.6, 1.0)):
        m.add('stone-dark', move(cylinder(0.25 * s, 0.02, (0, 0, 0), 14), x, 0.03 + 0.21 * s, z))
        lying += [shift(x + 0.2 * s * math.sin(2.4 * k) * (k / 26) ** 0.5, 0.05 + 0.24 * s, z + 0.2 * s * math.cos(2.4 * k) * (k / 26) ** 0.5) for k in range(26)]
    m.add(ROPE, scatter(geo(props.basket_shape(0.30, 0.30)), [place(x, 0.03, z, 0, s) for x, z, s in ((-1.35, 1.5, 1.0), (-2.0, 0.9, 0.85), (1.75, 0.6, 1.0))]))
    m.add('stone-fruit-plum', scatter(olive, lying))
    m.add(WOOD, bar((-0.6, 0.06, -1.5), (1.5, 0.10, -1.2), 0.018, 5))
    parts.lantern(m, place(-0.95, 2.15, 0.75), 'night', 143.0, size=0.9)
    m.add(IRON, bar((-0.95, 2.15, 0.75), (-0.95, 2.75, 0.75), 0.006, 4), 'night')
    return m


def field_wall(runs, seed='field'):
    """A wall of field stones laid dry, knee high, in the town's frame: runs of (x, z) to (x, z)."""
    m = tkit.Model('field-wall')
    r = tkit.rng(seed)
    protos = [geo(flora.rough(tkit.bev(block(-0.5, 0.5, -0.5, 0.5, -0.5, 0.5, bevel=0), 0.20), 0.17, 1.9, k)) for k in range(2)]
    at = [[], []]
    for (ax, az), (bx, bz) in runs:
        L = math.hypot(bx - ax, bz - az)
        yaw = math.degrees(math.atan2(bx - ax, bz - az)) - 90
        for j, (high, wide) in enumerate(((0.23, 0.56), (0.19, 0.50), (0.16, 0.45), (0.12, 0.40))):
            u, y = 0.0, sum((0.23, 0.19, 0.16)[:j])
            while u < L:
                w = 0.32 + 0.09 * int(5 * r.random())
                t = min(1.0, (u + w / 2) / L)
                at[int(r.random() * 2)].append(place(round((ax + (bx - ax) * t) * 32) / 32, y + high / 2 - 0.03, round((az + (bz - az) * t) * 32) / 32, yaw + (-4, 0, 4, 176, 180, 184)[int(6 * r.random())], (w * 1.02, high * (1.04, 1.2)[int(2 * r.random())], wide * (0.88, 1.0, 1.1)[int(3 * r.random())])))
                u += w
    for proto, ms in zip(protos, at):
        m.add('stone-earth', scatter(proto, ms))                       # stones of the field they came out of; dressed stone's finish draws joints on them, and a wet shine after hours
    return m


# -- the fold's hay

def straw(m, *shapes):
    """Straw and hay. By day thatch, as the shed's roof is; after hours thatch goes the grey of rock, and bread keeps its gold by lamplight."""
    for s in shapes:
        m.add('stone-thatch', s, 'day')
        m.add('stone-bread', s, 'night')


def bale():
    b = block(-0.5, 0.5, 0, 0.45, -0.3, 0.3, bevel=0.06)
    tkit.dice(b, 0.3)
    return geo(flora.rough(b, 0.045, 9, 3))


def hay_barn(bays=4, bay=1.75, d=2.4):
    """An open barn in bays, each day's hay to a bay of its own and today's still lying before it."""
    m = tkit.Model('hay-barn')
    W = bays * bay
    for k in range(bays + 1):
        x = -W / 2 + bay * k
        m.add(WOOD, [block(x - 0.07, x + 0.07, 0, 2.3, z - 0.07, z + 0.07, bevel=0.01) for z in (-d / 2, d / 2)] + [block(x - 0.04, x + 0.04, 2.24, 2.36, -d / 2 - 0.1, d / 2 + 0.1, bevel=0)])
        m.add(DARK, [block(x - 0.02, x + 0.02, 0.1 + 0.28 * j, 0.3 + 0.28 * j, -d / 2, d / 2, bevel=0) for j in range(4)])
    m.add(WOOD, [block(-W / 2 - 0.1, W / 2 + 0.1, 2.3, 2.44, z - 0.07, z + 0.07, bevel=0.01) for z in (-d / 2, d / 2)])
    run, pitch = d / 2 + 0.55, math.degrees(math.atan2(1.55, d / 2 + 0.55))
    n, ln = 26, W + 0.8                                              # thatch in courses, each over the one below, its butts ragged
    r = tkit.rng('thatch')
    low = [(-ln / 2 + ln * i / n, 0.07 * r.random() + 0.05 * math.sin(i * 1.3)) for i in range(n + 1)]
    course = tkit.loft([[(x, -0.02 + 0.03 * r.random(), 0.92 + e), (x, 0.13 + 0.05 * r.random(), 0.86 + e), (x, 0.17, 0.42), (x, 0.03, -0.12), (x, -0.02, -0.12)] for x, e in low])
    slope = run / math.cos(math.radians(pitch))
    straw(m, scatter(geo(course), [shift(0, 4.02, 0) @ tkit.rot('y', a) @ tkit.rot('x', pitch) @ shift(0.03 * (-1) ** k, 0.02, slope - 0.86 - 0.66 * k) for a in (0, 180) for k in range(3)]))
    straw(m, geo(join(prism([(-run + 0.1, 2.46), (run - 0.1, 2.46), (0.0, 3.98)], -W / 2 - 0.3, W / 2 + 0.3, 'x'), tube([(-ln / 2 - 0.05, 4.05, 0), (0, 4.10, 0), (ln / 2 + 0.05, 4.04, 0)], 0.17, 7))))
    m.add(ROPE, [tube([(x, 4.0 - 0.62 * abs(z) * 1.05 / 0.62 * 0.9, z) for z in np.linspace(-0.55, 0.55, 5)], 0.016, 4) for x in np.linspace(-ln / 2 + 0.5, ln / 2 - 0.5, 6)])
    bale_ = bale()
    bands = tkit.merge(props.hay().parts[('shell', ROPE)])
    at = [place(-W / 2 + bay * (k + 0.5) + 0.03 * (j % 2), 0.45 * (j // 2), -0.62 + 0.64 * (j % 2), 180 * (j % 2), (1.35, 1, 1.02)) for k, n in enumerate((8, 7, 6, 3)) for j in range(n)]
    at += [place(1.0, 0, 2.3, 24), place(2.4, 0, 2.7, -38)]              # today's: left where it fell
    straw(m, scatter(bale_, at))
    m.add(ROPE, scatter(bands, at))
    rt = tkit.rng('tufts')
    tuft = geo(join(*[tube([(0.30 * (rt.random() - 0.5), 0.0, 0.16 * (rt.random() - 0.5)), (0.42 * (rt.random() - 0.5), 0.03 + 0.05 * rt.random(), 0.30 * (rt.random() - 0.5)), (0.60 * (rt.random() - 0.5), 0.02 + 0.09 * rt.random(), 0.46 * (rt.random() - 0.5))], 0.0055, 3) for _ in range(16)]))
    loose = [M @ place(0.5 * (rt.random() - 0.5), 0.43, 0.2 * (rt.random() - 0.5), 90 * int(4 * rt.random())) for M in at[-2:] + at[-2:] + [at[k] for k in (6, 7, 13, 14, 19, 20, 22, 23)]]
    loose += [place(-W / 2 + 0.4 + 0.72 * k, 2.42 + 0.03 * (k % 2), run - 0.10, 90 * (k % 4)) @ tkit.rot('x', 62) for k in range(10)]
    straw(m, scatter(tuft, loose))
    m.light((0.0, 1.2, 2.4), 'lit-lamp', 60.0, 0.1, 'day')             # what the ground outside throws back in
    tag = geo(join(cylinder(0.13, 0.025, (0, 0, 0), 14)))
    for k in range(bays):                                              # each bay's own mark, one notch more than the last
        x = -W / 2 + bay * (k + 0.5)
        m.add(DARK, tag.xf(shift(x, 2.12, d / 2 + 0.05) @ tkit.rot('x', 90)))
        m.add('stone-gold', [block(x - 0.02 * k + 0.04 * j - 0.009, x - 0.02 * k + 0.04 * j + 0.009, 2.06, 2.18, d / 2 + 0.062, d / 2 + 0.072, bevel=0) for j in range(k + 1)])
    parts.lantern(m, place(-bay, 2.24, d / 2 + 0.6), 'night', 143.0)
    m.add(IRON, bar((-bay, 2.36, d / 2), (-bay, 2.24, d / 2 + 0.62), 0.012, 4), 'night')
    m.add(WOOD, [bar((0.2, 0.0, 2.05), (0.28, 1.55, 1.42), 0.016, 5)] + [bar((0.2 + dx, 0.0, 2.05), (0.2 + dx * 0.5, 0.3, 1.93), 0.009, 4) for dx in (-0.09, 0.0, 0.09)])
    return m


# -- the wall

TOWER = dict(w=5.2, d=3.3, h=6.52)


def tower():
    """A tower on the wall's town side, solid to the walk, a roofed guard post on top. Its back is the wall's inner face, at z = 0; it stands out along +z."""
    m = tkit.Model('wall-tower')
    w, d, h = TOWER['w'], TOWER['d'], TOWER['h']
    m.add('stone-tufa', tkit.dice(block(-w / 2, w / 2, -0.3, h - 0.12, 0, d, bevel=0.03), 1.8))
    m.add('stone-travertine', [block(-w / 2 - 0.1, w / 2 + 0.1, h - 0.12, h, -0.02, d + 0.1, bevel=0.02), block(-w / 2 - 0.06, w / 2 + 0.06, 3.3, 3.52, 0, d + 0.06, bevel=0.02), block(-w / 2 - 0.12, w / 2 + 0.12, -0.3, 0.42, 0, d + 0.12, bevel=0.03)])
    quoin = geo(tkit.bev(block(-0.5, 0.5, 0, 1, -0.5, 0.5, bevel=0), 0.03))
    m.add('stone-travertine', scatter(quoin, [place(s * (w / 2 - (0.24 if k % 2 else 0.14)), 0.42 + 0.48 * k, d - (0.14 if k % 2 else 0.24), 0, (0.56 if k % 2 else 0.36, 0.46, 0.36 if k % 2 else 0.56)) for k in range(6) for s in (-1, 1)] + [place(s * (w / 2 - (0.24 if k % 2 else 0.14)), 3.52 + 0.48 * k, d - (0.14 if k % 2 else 0.24), 0, (0.56 if k % 2 else 0.36, 0.46, 0.36 if k % 2 else 0.56)) for k in range(6) for s in (-1, 1)]))
    m.add(WOOD, tkit.planks(-1.45, -0.35, 0.02, 2.1, d + 0.03, thick=0.06, count=6, gap=0.02, bevel=0.006))      # its door, and the step before it
    m.add(IRON, [block(-1.42, -0.55, y, y + 0.07, d + 0.06, d + 0.075, bevel=0) for y in (0.42, 1.60)] + [move(turn(lathe([(0.055, -0.01), (0.078, -0.01), (0.078, 0.01), (0.055, 0.01)], 10), 'x', 90), -0.52, 1.05, d + 0.08)])
    m.add('stone-travertine', [block(-1.72, -1.45, -0.1, 2.12, d - 0.02, d + 0.13, bevel=0.02), block(-0.35, -0.08, -0.1, 2.12, d - 0.02, d + 0.13, bevel=0.02), block(-1.80, 0.0, 2.10, 2.42, d - 0.02, d + 0.13, bevel=0.02), block(-1.62, -0.18, -0.1, 0.05, d - 0.02, d + 0.24, bevel=0.02)])
    for x, y in ((1.35, 1.1), (1.35, 4.3), (-1.35, 4.3)):
        m.add('stone-dark', block(x - 0.07, x + 0.07, y, y + 1.0, d - 0.1, d + 0.012, bevel=0))
        m.add('stone-travertine', [block(x - 0.24, x - 0.07, y - 0.1, y + 1.1, d - 0.03, d + 0.05, bevel=0.012), block(x + 0.07, x + 0.24, y - 0.1, y + 1.1, d - 0.03, d + 0.05, bevel=0.012), block(x - 0.24, x + 0.24, y + 1.0, y + 1.16, d - 0.03, d + 0.06, bevel=0.012)])
    m.add('stone-paving', tkit.slab_grid(-w / 2 + 0.05, w / 2 - 0.05, 0.05, d - 0.05, h + 0.012, 6, 4, thick=0.05, joint=0.015, seed='tower'))
    # the guard post
    px, z0, z1 = w / 2 - 0.2, 0.32, d - 0.2
    posts = [block(x - 0.1, x + 0.1, h, h + 2.35, z - 0.1, z + 0.1, bevel=0.012) for x in (-px, 0, px) for z in (z1,)] + [block(x - 0.1, x + 0.1, h, h + 2.35, z0 - 0.1, z0 + 0.1, bevel=0.012) for x in (-px, px)]
    m.add(WOOD, posts + [block(-px - 0.1, px + 0.1, h + 2.3, h + 2.48, z - 0.1, z + 0.1, bevel=0.012) for z in (z0, z1)] + [block(x - 0.1, x + 0.1, h + 2.3, h + 2.48, z0, z1, bevel=0.012) for x in (-px, px)])
    m.add(WOOD, [beam((x + s * 0.05, h + 1.75, z1), (x + s * 0.55, h + 2.3, z1), 0.08) for x, s in ((-px, 1), (0, -1), (0, 1), (px, -1))])
    m.add(DARK, [tkit.planks(-px + 0.1, -0.1, h + 0.05, h + 0.92, z1, thick=0.05, count=8, bevel=0), tkit.planks(0.1, px - 0.1, h + 0.05, h + 0.92, z1, thick=0.05, count=8, bevel=0)] + [geo(tkit.planks(-z1 + 0.1, -z0 - 0.1, h + 0.05, h + 0.92, 0, thick=0.05, count=9, bevel=0)).xf(place(x, 0, 0, 90)) for x in (-px, px)])
    m.add(WOOD, [block(-px, px, h + 0.92, h + 1.0, z1 - 0.08, z1 + 0.08, bevel=0.01)] + [block(x - 0.08, x + 0.08, h + 0.92, h + 1.0, z0, z1, bevel=0.01) for x in (-px, px)])
    parts.roof_tile(m, -px, px, z0, z1, h + 2.48, pitch=26, style='hip', over=0.45, layer='day', seed='tower', antefix=False)
    parts.roof_slate(m, -px, px, z0, z1, h + 2.48, pitch=50, style='hip', over=0.35, layer='night', seed='tower', timber=False)
    # what a watch keeps by it
    m.add(DARK, [block(px - 1.55, px - 0.25, h + 0.42, h + 0.47, z1 - 0.52, z1 - 0.14, bevel=0), *[block(px - 1.45 + 1.0 * k, px - 1.37 + 1.0 * k, h, h + 0.42, z1 - 0.46, z1 - 0.2, bevel=0) for k in range(2)]])
    spear = geo(join(tube([(0, 0, 0), (0, 2.0, 0)], 0.014, 5)))
    m.add(WOOD, scatter(spear, [shift(-px + 0.2 + 0.13 * k, h, z1 - 0.18) @ tkit.rot('x', 3) for k in range(3)]))
    m.add(IRON, scatter(geo(tube([(0, 2.0, 0), (0, 2.08, 0), (0, 2.26, 0)], [0.02, 0.028, 0.002], 4)), [shift(-px + 0.2 + 0.13 * k, h, z1 - 0.18) @ tkit.rot('x', 3) for k in range(3)]))
    m.add('stone-clay', geo(props.amphora_shape(0.7)).xf(shift(-px + 0.75, h + 0.02, z1 - 0.32)))
    bell = turn(lathe([(0, 0.0), (0.03, 0.0), (0.10, 0.05), (0.13, 0.2), (0.18, 0.28), (0.14, 0.28), (0.08, 0.12), (0, 0.1)], 14), 'x', 180)
    m.add('stone-bronze', move(bell, 0, h + 2.2, (z0 + z1) / 2))
    m.add(ROPE, bar((0, h + 1.95, (z0 + z1) / 2), (0, h + 1.75, (z0 + z1) / 2 + 0.03), 0.012, 4))
    parts.lantern(m, place(px - 0.7, h + 2.3, z1 - 0.55), 'night', 90.0)
    parts.bracket_lantern(m, shift(0, 0, d), 0.35, 3.05, 'night', watts=143.0, out=0.95)
    return m


def cresset(high=1.42):
    """An iron basket of fire on a merlon's back, the walk side at +z; empty by day."""
    m = tkit.Model('cresset')
    m.add(IRON, [bar((0, high - 0.5, 0.0), (0, high, 0.0), 0.022)] + [tube([(0.05 * math.sin(a), high, 0.05 * math.cos(a)), (0.17 * math.sin(a), high + 0.10, 0.17 * math.cos(a)), (0.21 * math.sin(a), high + 0.34, 0.21 * math.cos(a))], 0.011, 4) for a in [TAU * k / 7 for k in range(7)]] + [lathe([(q - 0.01, y), (q + 0.012, y), (q + 0.012, y + 0.025), (q - 0.01, y + 0.025)], 12) for q, y in ((0.17, high + 0.10), (0.21, high + 0.32))])
    m.add('stone-dark', move(flora.rough(ball(0.16, (0, 0, 0), 1, (1, 0.6, 1)), 0.03, 9, 2), 0, high + 0.16, 0))
    m.add('lit-blaze', props.flames(0.2, 0.58, 6, 'cresset').xf(shift(0, high + 0.2, 0)), 'night')
    m.light((0, high + 0.65, 0.25), 'lit-fire', 260.0, 0.2, 'night')
    return m


def wall_lamp():
    """A lantern on an iron arm out of a wall's face at z = 0."""
    m = tkit.Model('wall-lamp')
    parts.bracket_lantern(m, np.eye(4), 0.0, 0.0, 'night', watts=143.0, out=0.95)      # well out from the wall, or it burns a white disc into the stone and leaves the ground dark
    m.add(IRON, [block(-0.05, 0.05, -0.35, 0.1, -0.01, 0.028, bevel=0), tube([(0, 0.0, 0.02), (0, 0.0, 0.3), (0, 0.07, 0.36)], 0.015, 5)], 'day')
    return m


def handrail(runs):
    """A rail along the walk's open edge, in the town's frame: runs of (x, z) to (x, z), y the walk's height."""
    m = tkit.Model('wall-rail')
    bays = []
    for (ax, az), (bx, bz), y in runs:
        L = math.hypot(bx - ax, bz - az)
        n = max(1, round(L / 2.6))
        yaw = math.degrees(math.atan2(bx - ax, bz - az)) - 90
        for k in range(n):
            t = (k + 0.5) / n
            bays.append(place(ax + (bx - ax) * t, y, az + (bz - az) * t, yaw, (L / n / 2.6, 1, 1)))
    bay = geo(join(block(-1.34, -1.26, -0.05, 1.02, -0.04, 0.04, bevel=0), block(-1.32, 1.32, 0.90, 0.97, -0.03, 0.03, bevel=0), block(-1.30, 1.30, 0.46, 0.51, -0.018, 0.018, bevel=0)))
    m.add(WOOD, scatter(bay, bays))
    m.add(WOOD, scatter(geo(block(-0.05, 0.05, -0.05, 1.08, -0.05, 0.05, bevel=0)), [place(x, y, z) for a, b, y in runs for x, z in (a, b)]))
    return m


def jars():
    """Empty wine jars by the taverns' back doors, some leant on the wall, one on its side."""
    m = tkit.Model('jars')
    jar = geo(join(lathe([(0, 0), (0.045, 0.02), (0.15, 0.30), (0.19, 0.56), (0.15, 0.74), (0.062, 0.82), (0.055, 0.98), (0.078, 1.0), (0.060, 1.03), (0.03, 0.96), (0, 0.9)], 10), *[tube([(s * 0.055, 0.95, 0), (s * 0.14, 0.93, 0), (s * 0.145, 0.76, 0)], 0.014, 4) for s in (-1, 1)]))
    lean = lambda x, z, yaw, tilt, s=1.0: place(x, 0, z, yaw, s) @ tkit.rot('x', tilt)
    m.add('stone-clay', scatter(jar, [lean(-39.0, 69.0, 270, -14), lean(-39.05, 69.42, 262, -17, 0.94), lean(-39.0, 69.85, 280, -13), lean(-39.6, 70.5, 20, 84), lean(-39.0, 41.1, 270, -15), lean(-39.05, 41.5, 276, -12, 0.92)]))
    return m


def woodpile(long=3.2, high=5):
    """Split logs stacked against a wall behind z = 0, between two stakes, and a block with an axe in it."""
    m = tkit.Model('woodpile')
    r = tkit.rng('logs')
    log = geo(tube([(0, 0, -0.42), (0.01, 0.005, 0.42)], 0.085, 7))
    at = [(-long / 2 + 0.17 * k + 0.085 * (j % 2), 0.06 + 0.148 * j, 0.44 + 0.05 * int(3 * r.random())) for j in range(high) for k in range(int(long / 0.17) - j % 2)]
    m.add('stone-bark', scatter(log, [place(*p) for p in at]))
    m.add('stone-bread', scatter(geo(turn(cylinder(0.076, 0.01, (0, 0, 0), 7), 'x', 90)), [place(x, y, z + 0.422) for x, y, z in at]))
    m.add(WOOD, [bar((s * (long / 2 + 0.12), -0.2, 0.6), (s * (long / 2 + 0.16), 1.15, 0.6), 0.045) for s in (-1, 1)])
    m.add('stone-bark', move(lathe([(0, 0), (0.27, 0), (0.25, 0.42), (0, 0.42)], 10), 0.5, 0, 1.75))
    m.add(WOOD, bar((0.42, 0.5, 1.72), (0.05, 0.98, 1.5), 0.018, 5))
    m.add(IRON, geo(prism([(-0.03, -0.03), (0.13, -0.06), (0.13, 0.08), (-0.03, 0.04)], -0.012, 0.012, 'z')).xf(place(0.44, 0.47, 1.73, 30) @ tkit.rot('z', -52)))
    return m


# -- the ground

def flags(way, seed, wide=1.5, least=0.0):
    """Stones trodden into a path along way, [(x, z)], in the town's frame: three shapes, turned and sized."""
    m = tkit.Model('flags-%s' % seed)
    r = tkit.rng(('flags', seed))
    protos = []
    for k in range(3):
        a0 = [TAU * (j + 0.35 * r.random()) / 7 for j in range(7)]
        ring = [((0.42 + 0.14 * r.random()) * math.sin(a), (0.42 + 0.14 * r.random()) * math.cos(a)) for a in a0]
        n = len(ring)                                                 # its top and its worn edge: nobody sees the rest
        V = np.array([(x * 0.94, 0.028, z * 0.94) for x, z in ring] + [(x, -0.012, z) for x, z in ring])
        F = [(0, k, k + 1) for k in range(1, n - 1)] + [f for k in range(n) for f in ((k, n + k, n + (k + 1) % n), (k, n + (k + 1) % n, (k + 1) % n))]
        protos.append(tkit.Geo(V, np.array(F, dtype=np.int64).ravel(), np.full(len(F), 3, dtype=np.int64)))
    spots = [[], [], []]
    pts = [np.array(p, dtype=float) for p in way]
    for p, q in zip(pts, pts[1:]):
        L = float(np.linalg.norm(q - p))
        d = (q - p) / L
        side = np.array([-d[1], d[0]])
        u = 0.0
        while u < L:
            for lane in (-1, 0, 1) if wide > 1.2 else (0,):
                if r.random() < 0.13:
                    continue
                at = p + d * (u + 0.35 * r.random()) + side * (lane * wide / 3 + 0.16 * (r.random() - 0.5))
                M = coarse(r, at[0], 0, at[1], 0.6)
                M[:3, 1], M[1, 3] = (0, 1, 0), (-0.060, -0.053)[int(2 * r.random())]
                spots[int(r.random() * 3)].append(M)
            u += 0.66
    for proto, at in zip(protos, spots):
        m.add('stone-tufa', scatter(proto, at))                        # not the paving's stone: its wet film made coloured paper of a small one after hours
    return m
