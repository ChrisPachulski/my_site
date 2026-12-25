# The treadwheel crane of the builders' yard, and the scaffold against the Workshop's drum. After the relief of the Haterii, the wheel at
# Harwell church and the cranes builders have made since. Each is in its own frame, front toward +z; districts/west.py places it.
import math

import numpy as np

import tkit
from polish import fronts, trades
from polish.market import Lay, thing
from polish.west import yard_kit as kit
from polish.west.yard_kit import DARK, GREY, IRON, MARBLE, RED, ROPE, WORN, board, hewn, nails, pole, put, rod, rope, run, sized
from tkit import TAU, geo, loft, place, rot, shift

WHEEL = dict(r=2.05, y=2.32, z=-1.5, half=0.62)
HUNG = 2.11                                                           # the top of the stone it lifts


@thing('y-felloe', WORN)
def _():
    """An eighth of the wheel's rim about the x axis, 2.05 m to its outside, its ends cut on the slant."""
    r = tkit.rng('felloe')
    return loft([[(x, q * math.sin(a), q * math.cos(a)) for q, x in ((1.845, -0.056), (2.05 - 0.006 * r.random(), -0.056), (2.05 - 0.006 * r.random(), 0.056), (1.845, 0.056))] for a in (TAU * (0.004 + 0.992 * i / 4) / 8 for i in range(5))])


@thing('y-cornice', MARBLE)
def _():
    """A length of the Workshop's cornice, 1.24 m along x and 0.62 m high from y = 0, as it goes up: a drip, a hollow and a round under its
    shelf; its back is only roughed. z from -0.42 to 0.42."""
    side = [(-0.42, 0.0), (0.21, 0.0), (0.21, 0.115), (0.235, 0.135), (0.235, 0.260), (0.275, 0.275), (0.318, 0.345), (0.408, 0.345), (0.408, 0.480), (0.420, 0.580), (0.408, 0.620), (-0.42, 0.620)]
    return loft([[(x, y, z) for z, y in side] for x in (-0.62, 0.62)])


def wheel(b, m):
    r, wy, wz, half = WHEEL['r'], WHEEL['y'], WHEEL['z'], WHEEL['half']
    hub = shift(0, wy, wz)
    for s in (-1, 1):
        for k in range(8):
            put(b, 'y-felloe', hub @ rot('x', 45 * k + 11 * s) @ shift(s * half, 0, 0), WORN if (k + s) % 3 else GREY)
            J = hub @ rot('x', 45 * k + 11 * s) @ shift(s * (half + 0.058), 0, 1.95)                    # an iron plate over each joint
            run(b, 'plank', (0, -0.17, 0), (0, 0.17, 0), 0.055, 0.007, IRON, 'shell', (1, 0, 0), J)
        for turn_, out in ((19, -0.030), (109, 0.030)):                # two pairs of arms that clasp the axle, halved where they cross
            for e in (-1, 1):
                A = hub @ rot('x', turn_) @ shift(s * half + out, 0, 0.175 * e)
                hewn(b, (0, -1.87, 0), (0, 1.87, 0), 0.075, 0.115, GREY if out < 0 else WORN, (0, 0, 1), M=A)
        for k in range(4):                                             # and four short ones into the axle between them
            hewn(b, (0, 0.10, 0), (0, 1.87, 0), 0.055, 0.080, WORN, (0, 0, 1), M=hub @ rot('x', 64 + 90 * k) @ shift(s * half, 0, 0))
        nails(b, [(0, 0.175 * e, 0.175 * f) for e in (-1, 1) for f in (-1, 1)], 'x' if s > 0 else '-x', 1.4, WORN, M=hub @ rot('x', 19) @ shift(s * (half + 0.068), 0, 0))
    n = 30
    for k in range(n):                                                 # what is trodden: boards from rim to rim, worn pale in the middle, a cleat on every second
        T = hub @ rot('x', 360 * k / n)
        board(b, (-0.66, 0, r - 0.222), (0.66, 0, r - 0.222), 0.354 + 0.02 * b.r.random(), 0.036, (GREY, WORN, WORN, GREY, WORN)[(k * 7) % 5], (0, 0, 1), M=T)
        if k % 3 == 1:
            run(b, 'plank', (-0.50, 0.02, r - 0.250), (0.50, 0.02, r - 0.250), 0.036, 0.022, GREY, 'shell', (0, 0, 1), T)
    pole(b, (-1.30, wy, wz), (1.30, wy, wz), 0.128, WORN)
    for x in (-1.09, -0.70, 0.70, 1.09):
        put(b, 'y-hoop', hub @ shift(x, 0, 0) @ rot('z', 90) @ sized(0.129, 0.036, 0.129))


def rigging(b, m):
    """The rope from the axle up over the head and down in four parts to the block, and what hangs in it."""
    wy, wz = WHEEL['y'], WHEEL['z']
    R = 0.147
    for k in range(6):
        put(b, 'y-turn', shift(-0.90 + 0.038 * k, wy, wz) @ rot('z', 90) @ rot('y', 47 * k) @ sized(R))
    for k in range(2):
        put(b, 'y-turn', shift(-0.883 + 0.034 * k, wy, wz) @ rot('z', 90) @ rot('y', 31 * k) @ sized(R + 0.028))
    head, low = 8.14, 3.98
    Z = 2.62
    kit.tackle(b, shift(0, head, Z), 3)
    kit.tackle(b, shift(0, low, 2.55) @ rot('z', 180) @ rot('y', 4), 2)
    rope(b, [(-0.81, wy - 0.096, wz + 0.143), (-0.074, head + 0.02, Z - 0.118)], 0.018, turn_=60)
    for k, (x0, x1) in enumerate(((-0.074, -0.037), (0.0, -0.037), (0.0, 0.037), (0.074, 0.037))):
        s = 1 if k % 2 == 0 else -1
        rope(b, [(x0, head, Z + 0.115 * s), (x1, low, 2.55 + 0.115 * s)], 0.0165, turn_=60)
    rope(b, [(0.0, 8.52, 2.50), (0.02, 8.62, 2.70), (0.02, 8.50, 2.74), (0, head + 0.38, Z)], 0.017)                  # the grommet it hangs by
    put(b, 'y-hook', shift(0, low - 0.42, 2.55))
    put(b, 'y-ring', shift(0, low - 0.80, 2.55) @ rot('y', 90) @ sized(0.055))
    top = (0, low - 0.855, 2.55)
    for x in (-0.36, 0.36):                                            # two slings right round the stone, sacking where they turn over its edges
        for s in (-1, 1):
            zs = 0.445 if s > 0 else 0.440
            rope(b, [top, (x, HUNG + 0.02, 2.55 + s * (zs - 0.01)), (x * 0.99, HUNG - 0.30, 2.55 + s * (zs + 0.004)), (x, HUNG - 0.632, 2.55 + s * (0.42 if s < 0 else 0.22))], 0.0175, turn_=30)
        rope(b, [(x, HUNG - 0.638, 2.55 - 0.42), (x, HUNG - 0.638, 2.55 + 0.22)], 0.0165)
        put(b, 'y-canvas', shift(x, HUNG + 0.012, 2.55 + 0.425) @ rot('y', 0) @ sized(0.36, 0.42, 0.8), 'stone-cloth-ochre')
        put(b, 'y-canvas', shift(x, HUNG + 0.012, 2.55 - 0.422) @ rot('y', 180) @ sized(0.36, 0.42, 0.8), 'stone-cloth-ochre')
    put(b, 'y-cornice', shift(0, HUNG - 0.62, 2.55))
    for k in range(9):
        run(b, 'post', (-0.54 + 0.135 * k, HUNG - 0.478, 2.79), (-0.54 + 0.135 * k, HUNG - 0.370, 2.79), 0.088, 0.090, MARBLE)
    kit.lines(b, shift(0, HUNG - 0.205, 2.55 + 0.408), [((-0.07, -0.045), (0.0, 0.045), (0.07, -0.045))], 0.010)      # which stone it is: a setter's mark on its band
    # after hours a rune does part of the lifting: cut in its back and along its band, and lit
    B = shift(0, HUNG - 0.31, 2.55 - 0.42) @ rot('y', 180)
    kit.lines(b, B, kit.MARKS['arrow'], 0.022, size=0.34)
    kit.lines(b, B, kit.RUNES['lift'], 0.020, 'lit-cyan', 'night', 0.006, 0.38)
    band = shift(0, HUNG - 0.205, 2.55 + 0.409)
    for x, key in ((-0.50, 'bind'), (0.0, 'day'), (0.50, 'horn')):
        kit.lines(b, band @ shift(x, 0, 0), {**kit.RUNES, **kit.MARKS}[key], 0.0085, 'lit-cyan', 'night', 0.006, 0.092)
    rope(b, [(0.56, HUNG - 0.02, 2.55 - 0.36), (0.585, HUNG - 0.62, 2.55 - 0.42), (0.56, 0.75, 2.40), (0.50, 0.03, 2.34)], 0.0115, slack=0.02, turn_=50)       # the line it is turned by
    put(b, 'y-coil', shift(0.36, 0.0, 2.44) @ rot('y', 200) @ sized(0.92))


def crane():
    """A treadwheel crane: shear legs leaning toward +z over the stone they lift, stayed behind, the rope wound on the axle of a wheel
    somebody walks in."""
    m = tkit.Model('crane')
    b = Lay(m, 'crane')
    wy, wz = WHEEL['y'], WHEEL['z']
    leg = lambda s, y: np.array([s * (1.55 - 1.35 * (y + 0.1) / 8.85), y, -0.2 + 2.76 * (y + 0.1) / 8.85])
    way = lambda s: tuple((leg(s, 5) - leg(s, 1)) / np.linalg.norm(leg(s, 5) - leg(s, 1)))
    for s in (-1, 1):
        hewn(b, tuple(leg(s, 0.10)), tuple(leg(s, 4.6)), 0.26, 0.26, WORN, (0, -0.3, 1))              # two lengths, scarfed and banded
        hewn(b, tuple(leg(s, 4.1)), tuple(leg(s, 8.72)), 0.215, 0.215, GREY, (0, -0.3, 1))
        frame = np.eye(4)
        d = np.array(way(s))
        x = np.cross(d, (0, 0, 1))
        x /= np.linalg.norm(x)
        frame[:3, 0], frame[:3, 1], frame[:3, 2] = x, d, np.cross(x, d)
        for y, w in ((0.42, 0.27), (4.14, 0.27), (4.52, 0.268), (8.30, 0.226)):
            put(b, 'y-band', shift(*leg(s, y)) @ frame @ sized(w, 0.055, w))
    for k in range(13):                                                # rungs through both legs, their ends pinned: the way to the head
        y = 0.95 + 0.58 * k
        a, c = leg(-1, y), leg(1, y)
        if k in (1, 5, 9):
            hewn(b, tuple(a - [0.22, 0, 0]), tuple(c + [0.22, 0, 0]), 0.12, 0.10, WORN, (0, 1, 0))
        else:
            pole(b, tuple(a - [0.17, 0, 0]), tuple(c + [0.17, 0, 0]), 0.030, GREY)
    hewn(b, (-0.34, 8.56, 2.48), (0.34, 8.56, 2.48), 0.11, 0.11, DARK)
    rope(b, [(-0.16, 8.50, 2.62), (0.16, 8.70, 2.62), (0.16, 8.50, 2.36), (-0.16, 8.70, 2.36), (-0.16, 8.50, 2.62)], 0.015)
    wheel(b, m)
    rigging(b, m)
    # what it stands on: two sleepers, three beams let in across them, a knee to each leg, wedges and flat stones where the ground is low
    for s in (-1, 1):
        hewn(b, (s * 1.55, 0.13, -3.55), (s * 1.55, 0.13, 1.15), 0.36, 0.24, GREY, (0, 1, 0))
        hewn(b, (s * 1.50, 0.22, 0.95), tuple(leg(s, 1.75) + [s * 0.02, 0, 0.02]), 0.12, 0.13, WORN)
        hewn(b, (s * 1.50, 0.22, -1.25), tuple(leg(s, 1.45) + [s * 0.02, 0, -0.02]), 0.12, 0.13, WORN)
        # the wheel's bearings: a pair of struts to a block with the axle's iron in it, an iron keep over that, grease run down
        for d in (-1, 1):
            hewn(b, (s * 1.02, 0.18, wz + 1.55 * d), (s * 1.02, wy - 0.06, wz + 0.13 * d), 0.17, 0.17, WORN if d > 0 else GREY)
            nails(b, [(s * 1.108, wy - 0.42, wz + 0.36 * d)], 'x' if s > 0 else '-x', 1.5, WORN)
        hewn(b, (s * 1.02, 0.94, wz - 0.98), (s * 1.02, 0.94, wz + 0.98), 0.11, 0.13, GREY, (0, 1, 0))
        hewn(b, (s * 1.02, wy - 0.095, wz - 0.27), (s * 1.02, wy - 0.095, wz + 0.27), 0.25, 0.25, DARK, (0, 1, 0))
        hewn(b, (s * 1.02, wy + 0.112, wz - 0.22), (s * 1.02, wy + 0.112, wz + 0.22), 0.23, 0.115, WORN, (0, 1, 0))
        for d in (-1, 1):
            rod(b, (s * 1.02, wy - 0.10, wz + 0.17 * d), (s * 1.02, wy + 0.215, wz + 0.17 * d), 0.013)
            nails(b, [(s * 1.02, wy + 0.17, wz + 0.17 * d)], 'y', 2.6)
        kit.wedge(b, shift(s * 0.62, 0.0, wz + 0.30), 0.16, 0.33, 0.46, RED)                           # chocked, when nobody walks
        kit.wedge(b, shift(s * 1.55, 0.0, 1.17), 0.30, 0.10, 0.22, WORN)
    for z in (-3.15, wz + 1.55, 0.78):
        hewn(b, (-1.95, 0.14, z), (1.95, 0.14, z), 0.24, 0.20, WORN, (0, 1, 0))
        nails(b, [(s * 1.55, 0.246, z) for s in (-1, 1)], 'y', 1.6, WORN)
    # stays: two ropes to stakes behind, each hauled taut by a lashing through two eyes
    for s in (-1, 1):
        foot, top = np.array((s * 3.03, 0.42, -5.28)), np.array((s * 0.10, 8.50, 2.40))
        u = (top - foot) / np.linalg.norm(top - foot)
        rope(b, [tuple(foot + u * 1.15), tuple(top)], 0.020, turn_=90)
        F = np.eye(4)
        side = np.cross(u, (0, 1, 0))
        side /= np.linalg.norm(side)
        F[:3, 0], F[:3, 1], F[:3, 2] = side, u, np.cross(side, u)
        for q in (0.45, 1.05):                                         # the two eyes, cut from an ash plank
            put(b, 'y-cheek', shift(*(foot + u * q)) @ F @ rot('y', 90) @ sized(0.040, 0.17, 0.20), WORN)
        for e in (-0.05, 0.0, 0.05):
            rod(b, tuple(foot + u * 0.45 + side * e), tuple(foot + u * 1.05 + side * e), 0.007, ROPE)
        rope(b, [tuple(foot), tuple(foot + u * 0.42)], 0.017)
        hewn(b, (s * 3.0, -0.25, -5.2), (s * 3.05, 0.58, -5.36), 0.12, 0.12, WORN)
        put(b, 'y-bind', shift(s * 3.035, 0.42, -5.32) @ rot('x', 11) @ sized(0.078, 0.12, 0.078))
        put(b, 'y-band', shift(s * 3.048, 0.55, -5.354) @ rot('x', 11) @ sized(0.118, 0.035, 0.118))
        hewn(b, (s * 3.25, -0.2, -5.62), (s * 3.28, 0.30, -5.76), 0.09, 0.09, GREY)
        rope(b, [(s * 3.05, 0.24, -5.34), (s * 3.27, 0.20, -5.70)], 0.012)
    # left about it: spare rope on a pin, a pot of grease with its stick, a maul on the beam
    put(b, 'y-hank', shift(1.13, 1.42, wz + 0.71) @ rot('y', 90) @ sized(1.25))
    put(b, 'y-pin', shift(1.10, 1.42, wz + 0.71) @ rot('z', -90) @ sized(0.7, 3.0, 0.7))
    kit.tub(b, shift(1.42, 0.25, wz - 0.42), 0.10, 0.16, 'stone-soot', 0.8, bail=True)
    rod(b, (1.42, 0.36, wz - 0.42), (1.53, 0.62, wz - 0.34), 0.010, WORN)
    kit.tool(b, 'maul', shift(-1.62, 0.31, -0.98) @ rot('y', 70) @ rot('z', 90), 1.15)
    # after hours
    arm = [(1.02, wy + 0.17, wz + 0.10), (1.02, wy + 0.36, wz + 0.14), (1.02, wy + 0.42, wz + 0.34), (1.02, wy + 0.36, wz + 0.52), (1.02, wy + 0.30, wz + 0.50)]
    m.add(IRON, tkit.tube(arm, 0.012, 5), 'night')
    fronts.lantern(m, shift(1.02, wy + 0.27, wz + 0.50), 'night', 143.0, size=1.0, kind=2)
    fronts.lantern(m, shift(0.0, 7.62, 2.20), 'night', 0, size=1.0, kind=1)
    kit.mushrooms(b, ((-1.86, -0.30, 1.5), (-1.80, -0.16, 1.0), (1.84, 0.98, 1.3)), 0.0)
    kit.done(b)
    m.anchor('walker', 0.0, wy - math.sqrt((WHEEL['r'] - 0.24) ** 2 - 0.40 ** 2), wz + 0.40, 0)
    m.anchor('hung', 0.0, 2.1, 2.55, 0)
    return m


# -- the scaffold

def ladder(b, foot, tip, n, wide=0.38):
    """Two poles split from one and rungs let into them, a wedge in every other rung's end."""
    foot, tip = np.array(foot, dtype=float), np.array(tip, dtype=float)
    for s in (-1, 1):
        pole(b, tuple(foot + [s * wide / 2, 0, 0]), tuple(tip + [s * wide * 0.44, 0, 0]), 0.030, GREY)
    for k in range(n):
        p = foot + (tip - foot) * (0.06 + 0.88 * k / (n - 1))
        w = wide / 2 * (1 - 0.12 * k / n) + 0.045
        rod(b, tuple(p - [w, 0, 0]), tuple(p + [w, 0, 0]), 0.0165, WORN)


def scaffold(bays=3, lift=2.05, lifts=3, deep=1.25, bay=1.9):
    """Poles lashed in lifts with boards on them, against a wall at z = 0, standing out along +z."""
    m = tkit.Model('scaffold')
    b = Lay(m, 'scaffold')
    r = b.r
    w = bays * bay
    xs = [-w / 2 + bay * k for k in range(bays + 1)]
    top = lift * lifts + 0.9
    front = deep
    for k, x in enumerate(xs):
        for z, back in ((0.18, True), (front, False)):
            pole(b, (x, -0.1, z), (x + 0.03 * (-1) ** k, 4.4, z), 0.056, WORN if (k + back) % 2 else GREY)
            pole(b, (x + 0.075 * (-1) ** k, 3.5, z + 0.02), (x + 0.05 * (-1) ** k, top + 0.35 * r.random(), z), 0.050, GREY if (k + back) % 2 else WORN)      # a second pole lashed on to go higher
            for y in (3.66, 4.24):
                put(b, 'y-bind', shift(x + 0.045 * (-1) ** k, y, z + 0.01) @ sized(0.098, 0.13, 0.068))
        board(b, (x - 0.20, 0.016, front), (x + 0.20, 0.016, front), 0.26, 0.055, WORN)        # a pad under each foot
        kit.wedge(b, shift(x - 0.06, 0.045, front + 0.05) @ rot('y', 90), 0.09, 0.05, 0.12, RED)
    for j in range(1, lifts + 1):
        y = lift * j
        for z, dy, a, c in ((front + 0.10, 0.0, -w / 2 - 0.40, w / 2 + 0.30), (front + 0.10, 0.98, -w / 2 - 0.22, w / 2 + 0.46), (0.28, 0.0, -w / 2 - 0.30, w / 2 + 0.36)):
            pole(b, (a, y + dy + 0.02, z), (c, y + dy - 0.02, z), 0.045, WORN if j % 2 else GREY)
        for k, x in enumerate(xs):
            put(b, 'y-lash', place(x, y, front, 0) @ rot('z', 5 * (-1) ** (j + k)))
            if j == 1:
                put(b, 'y-lash', place(x, y, 0.18, 0) @ rot('z', -4 * (-1) ** k))
            put(b, 'y-lash', place(x, y + 0.98, front, 0) @ rot('z', 180 if k % 2 else 6))
        for x in [x + 0.11 for x in xs] + [x + bay / 2 for x in xs[:-1]]:                                          # putlogs: over the ledger and into the wall
            e = 0.03 * (r.random() - 0.5)
            hewn(b, (x, y + 0.085 + e * 0.3, -0.10), (x + e, y + 0.085, front + 0.28 + 0.12 * r.random()), 0.075, 0.080, WORN if r.random() < 0.6 else GREY, (0, 1, 0))
        for k in range(4):                                             # what is walked on: two lengths a row, lapped, no two ends in line
            z = 0.36 + 0.245 * k
            cut = xs[1] + (0.32, -0.2, 0.5, 1.6)[k] + 0.4 * (j % 2)
            wood = (GREY, WORN, GREY, 'stone-wood-worn')[(k + j) % 4]
            board(b, (-w / 2 - 0.28 - 0.16 * r.random(), y + 0.145, z), (cut + 0.30, y + 0.150, z + 0.012 * (-1) ** k), 0.232, 0.042, wood)
            board(b, (cut, y + 0.172, z - 0.006), (w / 2 + 0.22 + 0.18 * r.random(), y + 0.146, z), 0.228, 0.042, WORN if wood == GREY else GREY)
        board(b, (-w / 2 - 0.2, y + 0.25, front - 0.065), (w / 2 + 0.2, y + 0.25, front - 0.07), 0.17, 0.028, WORN if j % 2 else GREY, (0, 0, 1))
    pole(b, (xs[0] + 0.05, 0.25, front + 0.17), (xs[2] - 0.05, 2 * lift + 0.5, front + 0.19), 0.042, GREY)      # a brace across the front, lashed where it crosses
    pole(b, (xs[3] - 0.05, 2 * lift + 0.2, front + 0.17), (xs[1] + 0.2, 3 * lift + 0.6, front + 0.18), 0.040, WORN)
    for x, y in ((xs[0] + 0.05, 0.36), (xs[1], 2.42), (xs[2] - 0.12, 4.30), (xs[3] - 0.10, 4.40)):
        put(b, 'y-bind', shift(x, y, front + 0.08) @ rot('z', 24) @ sized(0.074, 0.11, 0.125))
    for j in range(lifts):                                             # ladders, a lift each, by turns at either end
        x0, s = (-w / 2 + 0.55, 1) if j % 2 == 0 else (w / 2 - 0.55, -1)
        y0 = lift * j + (0.17 if j else 0.0)
        ladder(b, (x0, y0, front + 0.42), (x0 + s * 0.12, lift * (j + 1) + 0.95, front + 0.16), 10)
        rope(b, [(x0 + s * 0.10 - 0.18, lift * (j + 1) + 0.04, front + 0.27), (x0 + s * 0.10 + 0.19, lift * (j + 1) - 0.01, front + 0.27)], 0.010)
        put(b, 'y-bind', shift(x0 + s * 0.11 - 0.16, lift * (j + 1) + 0.02, front + 0.22) @ sized(0.045, 0.09, 0.085))
    # the first lift, at a visitor's eye and over it: a tub of lime with a trowel across it, a hawk, a brush, bricks, a jug, a cloth on the rail
    y1, y2 = lift + 0.17, 2 * lift + 0.17
    kit.tub(b, shift(0.42, y1, 0.98), 0.20, 0.24, 'stone-plaster', 0.80, (WORN, GREY), flare=1.12)
    kit.tool(b, 'trowel', shift(0.40, y1 + 0.252, 0.96) @ rot('y', 35))
    kit.tub(b, shift(-1.35, y2, 0.95), 0.19, 0.25, 'stone-plaster', 0.72, (WORN, WORN), flare=1.12, bail=True)
    rod(b, (-1.33, y2 + 0.12, 0.95), (-1.20, y2 + 0.62, 0.86), 0.011, WORN)
    for k in range(9):                                                 # bricks brought up, laid crosswise
        a, c = k // 3, k % 3
        T = shift(2.10, y1 + 0.028 + 0.056 * a, 0.92) @ rot('y', 90 * (a % 2) + 4 * r.random()) @ shift(0, 0, 0.105 * (c - 1))
        put(b, 'y-brick', T, 'stone-clay')
    put(b, 'y-brick', shift(1.72, y1 + 0.028, 1.02) @ rot('y', 63), 'stone-clay')
    put(b, 'y-pot', shift(-0.36, y1, 1.02) @ sized(1.5, 1.2, 1.5))
    put(b, 'y-jug', shift(-2.35, y1, 0.92) @ sized(1.05))
    put(b, 'y-canvas', shift(-0.95, lift + 0.99 + 0.050, front + 0.13) @ rot('y', -4) @ sized(1.0, 1.25, 1.0), 'stone-cloth-blue')
    # a gin wheel at the head, its rope down to a pail on the ground's side, tied off at a hand's height
    gx = xs[2] + 0.55
    pole(b, (gx, 3 * lift + 0.20, 0.30), (gx, 3 * lift + 0.62, front + 0.62), 0.050, WORN)
    put(b, 'y-sheave', shift(gx, 3 * lift + 0.36, front + 0.50) @ sized(0.13, 0.14, 0.14), DARK)
    for s in (-1, 1):
        put(b, 'y-cheek', shift(gx + 0.038 * s, 3 * lift + 0.39, front + 0.50) @ sized(0.018, 0.36, 0.30), WORN)
    rope(b, [(gx, 3 * lift + 0.36, front + 0.375), (gx - 0.10, 1.22, front + 0.12)], 0.0125, turn_=45)
    rope(b, [(gx, 3 * lift + 0.36, front + 0.625), (gx + 0.02, 3.02, front + 0.64)], 0.0125, turn_=45)
    kit.tub(b, shift(gx + 0.02, 2.62, front + 0.64), 0.145, 0.24, 'stone-plaster', 0.85, (GREY, WORN), flare=1.15)
    for s in (-1, 1):
        rod(b, (gx + 0.02, 3.04, front + 0.64), (gx + 0.02 + 0.158 * s, 2.85, front + 0.64), 0.0085, ROPE)
    put(b, 'y-bind', shift(gx - 0.10, 1.16, front + 0.02) @ rot('z', 12) @ sized(0.072, 0.12, 0.072))
    pole(b, (xs[2] - 0.2, 1.10, front + 0.10), (xs[3] + 0.3, 1.13, front + 0.10), 0.042, GREY)       # the rail it is tied to
    for x in xs[2:]:
        put(b, 'y-lash', shift(x, 1.11, front))
    put(b, 'y-hank', shift(gx + 0.24, 1.13, front + 0.16) @ sized(1.1))
    # a plumb line down the wall from the second lift
    rod(b, (-0.62, y2, 1.62), (-0.62, y1 - 0.62, 1.62), 0.0022, 'stone-paper')
    put(b, 'y-bob', shift(-0.62, y1 - 0.62, 1.62) @ sized(1.15))
    # on the ground under it: a mortar board with what is left of a mixing, bricks, chips, drips
    for k in range(5):
        board(b, (-0.55, 0.035, 0.42 + 0.165 * k), (0.52 + 0.05 * r.random(), 0.035, 0.42 + 0.165 * k), 0.158, 0.03, GREY if k % 2 else WORN)
    put(b, 'y-surface', shift(-0.05, 0.075, 0.74) @ sized(0.34, 0.9, 0.27), 'stone-plaster')
    put(b, 'y-surface', shift(-0.08, 0.135, 0.73) @ rot('y', 70) @ sized(0.17, 0.7, 0.20), 'stone-plaster')
    kit.tool(b, 'hoe', shift(0.62, 0.02, 1.02) @ rot('z', 74) @ rot('y', 90))
    kit.tool(b, 'hammer', shift(1.62, y1 + 0.018, 0.86) @ rot('y', 25) @ rot('z', 90) @ rot('y', 90))
    kit.tool(b, 'shovel', shift(1.0, 1.22, 0.52) @ rot('z', -28) @ rot('x', 188), 0.86)
    for k in range(14):
        T = shift(-1.62 + 0.25 * (k % 4), 0.030 + 0.057 * (k // 4), 0.52 + 0.0) @ rot('y', 90 + 5 * (r.random() - 0.5))
        put(b, 'y-brick', T, 'stone-clay')
        put(b, 'y-brick', T @ shift(0.0, 0, 0.108), 'stone-clay') if k < 8 else None
    # after hours
    fronts.lantern(m, place(w / 2 - 0.1, lift + 0.96, front + 0.14), 'night', 0, kind=1)
    fronts.lantern(m, place(-0.6, 2 * lift - 0.02, front + 0.12), 'night', 143.0, size=1.0, kind=2)
    kit.mushrooms(b, ((-2.62, 0.62, 1.4), (-2.50, 0.72, 0.9), (2.60, 0.55, 1.2), (2.48, 0.44, 1.7)), 0.0, ('v', 'c', 'm'))
    kit.lines(b, shift(xs[1] + 0.02, 1.58, front + 0.060), kit.RUNES['horn'], 0.010, 'lit-violet', 'night', 0.004, 0.16)
    kit.done(b)
    return m


@thing('y-brick', 'stone-clay')
def _():
    """A brick lying flat about its middle, its edges worn: 0.24 by 0.054 by 0.10 m."""
    return tkit.block(-0.12, 0.12, -0.027, 0.027, -0.05, 0.05, bevel=0)

