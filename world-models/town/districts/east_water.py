# The water side: where the aqueduct is tapped. A thread of the channel falls into a tank against its foot (the castellum), leaves
# it by four lions' mouths into a trough, and runs on in a stone gutter to the clock by the odeon's path: a sundial and a water clock
# on one base. Each function gives a Model in its own frame; all_() says where it stands.
import math

import numpy as np

import detail
import flora
import parts
import props
import sculpt
import tkit
from districts.east_parts import coarse, kerb, leaves, once
from tkit import TAU, ball, block, cone, cylinder, geo, join, lathe, loft, move, place, prism, scatter, shift, tube, turn

TANK = place(52.9, 0, 65.2, 270)                                        # its front looks west; x runs south along it
HIGH = 3.7
CLOCK = (42.2, 30.6, 283)
RILL = [(51.70, 63.4), (50.45, 63.4), (50.45, 38.4), (42.2, 38.4), (42.2, 32.2)]


def run_of(points, mats, card=None):
    """Cards laid head to tail down a line of points: how a jet is drawn. points are (x, y, z), the first where it leaves."""
    out = []
    for M in mats:
        for p, q, w in zip(points, points[1:], np.linspace(1.0, 1.10, len(points) - 1)):
            p, q = np.array(p, dtype=float), np.array(q, dtype=float)
            d = p - q
            long = float(np.linalg.norm(d))
            side = np.array([1.0, 0, 0])
            B = np.eye(4)
            B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = side * 0.10 * w, d * (1 + 0.012 / long), np.cross(side, d / long) * 0.10 * w, q
            out.append(M @ B)
    return out


def castellum():
    """The tank: a body of cut stone against the aqueduct's foot, a brick front with four arches, a lion in each, a trough before them."""
    m = tkit.Model('castellum')
    W, D = 3.4, 3.42
    m.add('stone-plaster-ochre', block(-W + 0.05, W - 0.05, 0.0, HIGH - 0.4, -0.40, -0.335, bevel=0))      # limed behind the arches
    m.add('stone-tufa', tkit.dice(block(-W, W, -0.1, HIGH - 0.35, -D, -0.355, bevel=0), 1.8))
    m.add('stone-travertine', tkit.ring_moulding([(0, -0.1), (0.14, -0.1), (0.14, 0.30), (0.08, 0.40), (0, 0.40)], -W, W, -D, 0))
    us = (-2.46, -0.82, 0.82, 2.46)
    ops = [{'u': u, 'w': 1.16, 'y0': 0.40, 'y1': 2.05, 'arch': True} for u in us]
    m.add('stone-brick', geo(parts.wall(2 * W, 0.0, HIGH - 0.35, 0.36, ops, u0=-W)))
    each = [shift(u, 0, 0) for u in us]
    m.add('stone-brick', scatter(geo(join(*tkit.voussoirs(1.16, 2.05, 0.16, thick=0.24, n=13, proud=0.045, key=1.0, bevel=0))), each))
    m.add('stone-travertine', scatter(geo(join(*[block(s * 0.66 - 0.10, s * 0.66 + 0.10, 1.95, 2.05, -0.34, 0.06, bevel=0.012) for s in (-1, 1)], block(-0.34, 0.34, 1.08, 1.76, -0.36, -0.26, bevel=0.02))), each))
    for x in (-W + 0.13, -1.64, 0.0, 1.64, W - 0.13):                    # brick strips between the arches
        m.add('stone-brick', block(x - 0.12, x + 0.12, 0.40, HIGH - 0.62, -0.02, 0.07, bevel=0))
    prof = [(0, HIGH - 0.62), (0.08, HIGH - 0.62), (0.10, HIGH - 0.50), (0.05, HIGH - 0.46), (0.05, HIGH - 0.30), (0.14, HIGH - 0.24), (0.27, HIGH - 0.16), (0.27, HIGH - 0.05), (0.20, HIGH), (0, HIGH)]
    m.add('stone-travertine', tkit.ring_moulding(prof, -W, W, -D, 0))
    m.add('stone-travertine', tkit.ring_moulding([(0.10, HIGH - 0.02), (0.10, HIGH + 0.42), (0.13, HIGH + 0.44), (0.13, HIGH + 0.54), (-0.40, HIGH + 0.54), (-0.40, HIGH + 0.44), (-0.34, HIGH + 0.42), (-0.34, HIGH - 0.02)], -W, W, -D + 0.34, 0))      # the tank's rim
    m.add('stone-tufa', block(-W + 0.1, W - 0.1, HIGH - 0.4, HIGH, -D, -0.1, bevel=0))
    m.add('lit-water', block(-W + 0.3, W - 0.3, HIGH, HIGH + 0.36, -D + 0.36, -0.3, bevel=0))
    # the lions, what they spout, and the trough
    heads = [place(u, 1.42, -0.27, 0, 1.18) for u in us]
    m.add('stone-marble', scatter(coarse(0.215, detail.lion), heads))
    jets = [shift(u, 0, 0) for u in us]
    m.add('lit-spray', scatter(flora.card(1.0), run_of([(0, 1.30, -0.05), (0, 1.27, 0.12), (0, 1.12, 0.30), (0, 0.84, 0.46), (0, 0.50, 0.56)], jets) + run_of([(0.02, 1.29, -0.05), (0.02, 1.24, 0.10), (0.03, 1.06, 0.26), (0.03, 0.80, 0.40), (0.02, 0.50, 0.49)], jets)))
    m.add('lit-splash', scatter(flora.card(1.0), [shift(u, 0.49, 0.56) @ tkit.rot('y', 45 * k) @ np.diag([0.42, 0.20, 0.42, 1.0]) for u in us for k in range(3)]))
    T0, T1 = 0.16, 1.06
    m.add('stone-travertine', geo(join(block(-0.17, -0.09, 0.42, 0.56, 1.02, 1.30, bevel=0.012), block(0.09, 0.17, 0.42, 0.56, 1.02, 1.30, bevel=0.012), block(-0.17, 0.17, 0.36, 0.44, 1.02, 1.30, bevel=0.012))).at(-1.8, 0, 0))      # the lip it runs over by, into the gutter
    m.add('lit-water', block(-1.89, -1.71, 0.43, 0.50, 1.0, 1.295, bevel=0))
    m.add('lit-spray', scatter(flora.card(1.0), run_of([(0, 0.48, 1.28), (0, 0.38, 1.38), (0, 0.18, 1.45), (0, 0.0, 1.47)], [shift(-1.84, 0, 0), shift(-1.76, 0, 0)])))
    m.add('stone-travertine', tkit.ring_moulding([(-0.17, 0.0), (0.02, 0.0), (0.06, 0.05), (0.06, 0.12), (0, 0.18), (0, 0.46), (0.04, 0.50), (0.04, 0.60), (0.0, 0.62), (-0.17, 0.62)], -W, W, T0, T1))
    m.add('stone-travertine', block(-W + 0.1, W - 0.1, 0.0, 0.2, T0 + 0.1, T1 - 0.1, bevel=0))
    m.add('lit-water', block(-W + 0.14, W - 0.14, 0.2, 0.50, T0 + 0.14, T1 - 0.14, bevel=0))
    m.add('stone-paving-inset', tkit.slab_grid(-W - 1.3, W + 0.7, T1 + 0.04, T1 + 0.95, 0.0, 8, 1, thick=0.1, joint=0.02, jitter=0.012, seed='trough', stagger=True))
    # what comes down: a stone lip let into the channel's side, and the fall, broken into threads
    m.add('stone-travertine', join(block(-0.62, 0.62, 9.72, 9.94, -3.62, -2.78, bevel=0.03), block(-0.62, -0.44, 9.94, 10.24, -3.62, -2.82, bevel=0.02), block(0.44, 0.62, 9.94, 10.24, -3.62, -2.82, bevel=0.02), *[prism([(-3.52, 9.72), (-3.0, 9.72), (-3.52, 9.14)], s * 0.44 - 0.09, s * 0.44 + 0.09, 'x', 0.0) for s in (-1, 1)]))
    m.add('lit-water', block(-0.44, 0.44, 9.94, 10.06, -3.6, -2.80, bevel=0))
    r = tkit.rng('fall')
    falls = []
    y0, y1 = 10.06, HIGH + 0.36
    for layer in range(3):
        for k in range(7):
            x = -0.40 + 0.80 * (k + 0.8 * r.random()) / 7
            cut = [y0, y0 - 1.6 - 0.5 * r.random(), y0 - 3.6 - 0.6 * r.random(), y1]
            for a, b in zip(cut, cut[1:]):
                za, zb = [-2.80 + 0.30 * math.sqrt((y0 - y) / (y0 - y1)) + 0.05 * layer for y in (a, b)]
                M = np.eye(4)
                M[:3, 0] = [0.24 + 0.26 * r.random(), 0, 0]
                M[:3, 1] = [-(0.05 * x), a - b + 0.05, za - zb]
                M[:3, 2] = [0, 0, 0.16]
                M[:3, 3] = [x * (1.0 + 0.25 * (y0 - b) / (y0 - y1)), b - 0.03, zb]
                falls.append(M)
    m.add('lit-fall', scatter(flora.card(1.0), falls))
    m.add('lit-splash', scatter(flora.card(1.0), [place(-0.55 + 1.1 * r.random(), y1 - 0.03, -2.48 + 0.3 * (r.random() - 0.5), 180 * r.random()) @ np.diag([0.6, 0.42, 0.6, 1.0]) for _ in range(16)]))
    # what the wet has grown: fern and moss under the lip, along the rim, at the trough's ends
    lumps = [(-0.75, 9.50, -3.1, 0.24, 0.9), (0.72, 9.42, -3.12, 0.28, 1.0), (-1.9, HIGH + 0.38, 0.02, 0.24, 0.6), (-2.5, HIGH + 0.30, 0.06, 0.32, 0.8), (1.3, HIGH + 0.36, 0.04, 0.22, 0.6), (3.2, HIGH + 0.34, -0.5, 0.34, 0.8), (3.42, 2.6, -1.1, 0.30, 1.1), (-3.42, 2.3, -0.8, 0.26, 1.0)]
    m.add('stone-sprig-box', scatter(leaves(), [place(x + dx, y - 0.10 * k, z, 130 * k + 50 * x) @ np.diag([2.1 * s, 2.1 * s * t, 1.7 * s, 1.0]) @ shift(0, -0.45, 0) for x, y, z, s, t in lumps for k, dx in enumerate((-0.12, 0.16))]))
    m.add('stone-blade-grass', scatter(flora.card(1.0), [place(x, -0.05, z, 360 * r.random()) @ np.diag([0.6, 0.22 + 0.25 * r.random(), 0.6, 1.0]) for x, z in [(-W - 0.2 - 0.3 * r.random(), -D * r.random()) for _ in range(9)] + [(W + 0.2 + 0.3 * r.random(), -D * r.random()) for _ in range(9)]]))
    import districts.east_stage as stage                                 # a dolphin from the odeon's mason on the rim
    m.add('stone-marble', scatter(once('dolphin', stage.dolphin), [place(W - 0.45, HIGH + 0.53, -0.32, 205, 0.92), place(W - 0.45, HIGH - 0.9, -1.8, 0, 0.01)]))
    m.light((0, 1.3, 1.4), 'lit-water', 420.0, 1.2, 'night')
    # (lead is the flat grey the town has for fur: its own 'stone-lead' is a roof's, in courses)
    # the pipes: three of lead out of its south side, along the ground, and the length being joined, on its trestles
    pipe = lambda pts, rad=0.062: tube(pts, rad, 10)                      # noqa: E731
    for k in range(3):
        z = -0.62 - 0.42 * k
        m.add('stone-fur-grey', geo(pipe([(W - 0.05, 0.75, z), (W + 0.30, 0.75, z), (W + 0.46, 0.66, z), (W + 0.50, 0.40, z), (W + 0.56, 0.12, z), (W + 0.80, 0.07, z), (W + 3.0 - 0.35 * k, 0.07, z), (W + 3.4 - 0.35 * k, 0.05, z), (W + 3.6 - 0.35 * k, -0.12, z)])))
        m.add('stone-fur-grey', [geo(turn(cylinder(0.092, 0.10, (0, 0, 0), 10, 0.01), 'z', 90)).at(x, 0.07, z) for x in (W + 1.25, W + 2.35 - 0.3 * k)])
        m.add('stone-bronze', geo(join(turn(cylinder(0.10, 0.05, (0, 0, 0), 12, 0.006), 'z', 90))).at(W + 0.03, 0.75, z))
    m.add('stone-fur-grey', geo(pipe([(3.95, 0.86, 0.42), (6.05, 0.86, 0.42)])))
    m.add('stone-fur-grey', geo(turn(cylinder(0.098, 0.15, (0, 0, 0), 12, 0.02), 'z', 90)).at(4.98, 0.86, 0.42))
    for x in (4.30, 5.72):
        m.add('stone-timber', join(*[tube([(x, 0.80, 0.42 + s * 0.02), (x, 0.0, 0.42 + s * 0.30)], 0.030, 6) for s in (-1, 1)], block(x - 0.045, x + 0.045, 0.74, 0.80, 0.24, 0.60, bevel=0.008), tube([(x, 0.30, 0.24), (x, 0.30, 0.60)], 0.018, 5)))
    m.add('stone-fur-grey', [geo(pipe([(0, 0, 0), (0, 0, 2.0)], 0.062)).xf(place(6.55 + 0.15 * k + 0.07 * j, 0.06 + 0.115 * j, -2.2, 0)) for j in range(2) for k in range(3 - j)])
    # the pot the lead is melted in, on its fire
    P = shift(6.5, 0, 0.75)
    m.add('stone-iron', geo(join(lathe([(0.06, 0.34), (0.20, 0.38), (0.235, 0.50), (0.22, 0.52), (0.19, 0.42), (0, 0.38)], 12), *[tube([(0.20 * math.sin(a), 0.42, 0.20 * math.cos(a)), (0.25 * math.sin(a), 0.0, 0.25 * math.cos(a))], 0.017, 5) for a in (0.3, 0.3 + TAU / 3, 0.3 + 2 * TAU / 3)], lathe([(0, 0.62), (0.10, 0.62), (0.15, 0.70), (0.16, 0.80), (0.14, 0.80), (0.12, 0.70), (0, 0.67)], 12))).xf(P))
    m.add('lit-ember', geo(join(*[ball(0.045 + 0.02 * r.random(), (0.12 * math.sin(2.4 * k), 0.47, 0.12 * math.cos(2.4 * k)), 1) for k in range(7)])).xf(P))
    m.add('stone-fur-grey', geo(lathe([(0, 0.755), (0.128, 0.755), (0, 0.765)], 12)).xf(P))
    m.add('lit-blaze', props.flames(0.13, 0.20, 5, 'plumber').xf(P @ shift(0, 0.48, 0)))
    m.add('stone-iron', scatter(geo(tube([(0, 0.44, 0), (0, 0.66, 0)], 0.011, 4)), [P @ place(0.125 * math.sin(a), 0, 0.125 * math.cos(a)) for a in (0.2, 0.2 + TAU / 3, 0.2 + 2 * TAU / 3)]))
    m.light((6.5, 0.95, 0.95), 'lit-fire', 90.0, 0.2, 'night')
    m.light((0, 1.2, 2.6), 'lit-window', 900.0, 1.2, 'day')               # what the sunlit ground throws back under the arches
    m.add('stone-timber', block(4.2, 5.2, 0, 0.05, 0.85, 1.05, bevel=0.01))
    parts.bracket_lantern(m, shift(0, 0, 0.07), 0.0, 2.92, 'night', out=0.62, watts=60.0)
    return m


def rill():
    """The gutter the trough runs over into, all the way to the clock: two lines of kerb stones level with the ground, the water between."""
    m = tkit.Model('rill')
    r = tkit.rng('rill')
    stones, water, tufts = [], [], []
    for i, ((ax, az), (bx, bz)) in enumerate(zip(RILL, RILL[1:])):
        long = math.hypot(bx - ax, bz - az)
        yaw = math.degrees(math.atan2(bx - ax, bz - az))
        G = place(ax, 0, az, yaw)
        bend = lambda j: math.copysign(1.0, (RILL[j + 1][0] - RILL[j][0]) * G[0, 0] + (RILL[j + 1][1] - RILL[j][1]) * G[2, 0])      # noqa: E731, B023 (which side of this length the next, or the last, lies on)
        for s in (-1, 1):                                                # outside a corner the kerb runs on, inside it stops short: the channel turns between
            z = -(-0.27 if s == -bend(i - 1) else 0.27) - 0.12 * (s != -bend(i - 1)) if i else 0.0
            end = long + ((-0.27 if s == bend(i + 1) else 0.39) if i < len(RILL) - 2 else 0.0)
            while z < end - 0.05:
                d = min(0.55 + 0.45 * r.random(), end - z)
                stones.append(G @ place(s * 0.27, 0.080 - 0.022 * r.random(), z + d / 2, 1.6 * (r.random() - 0.5)) @ np.diag([0.25, 1.0, d - 0.018, 1.0]))
                z += d
        a, b = -0.15 if i else 0.0, long + (0.15 if i < len(RILL) - 2 else 0.0)
        water.append(geo(tkit.dice(block(-0.15, 0.15, -0.09, 0.008, a, b, bevel=0), 2.0)).xf(G))
        for _ in range(int(long * 1.7)):
            tufts.append(G @ place(r.choice((-1, 1)) * (0.62 + 0.14 * r.random()), -0.05, long * r.random(), 360 * r.random()) @ np.diag([0.34, 0.12 + 0.24 * r.random() ** 2, 0.34, 1.0]))
    m.add('stone-travertine', scatter(kerb(), stones))
    m.add('lit-water', water)
    m.add('stone-blade-grass', scatter(flora.card(1.0), tufts))
    return m


def clock():
    """Two records of one hour on one base: a sundial cut in a block of marble, and a water clock whose float carries a pointer up a marked
    slab as its glass fills. It looks toward +z."""
    m = tkit.Model('clock')
    m.add('stone-travertine', lathe([(0, -0.1), (1.62, -0.1), (1.62, 0.13), (1.59, 0.16), (1.36, 0.16), (1.36, 0.31), (1.33, 0.34), (0, 0.34)], 30))
    m.add('stone-paving-inset', scatter(geo(prism([(1.68 * math.sin(a), 1.68 * math.cos(a)) for a in np.linspace(-0.155, 0.155, 4)] + [(2.55 * math.sin(a), 2.55 * math.cos(a)) for a in np.linspace(0.160, -0.160, 5)], -0.1, 0.0, 'y')), [place(0, 0, 0, 18 * k) for k in range(20)]))
    m.add('stone-travertine', scatter(kerb(), [place(0, 0.035 - 0.012 * (k % 3), 0, 360 * (k + 0.5) / 26) @ shift(0, 0, 2.62) @ np.diag([0.61, 1.0, 0.19, 1.0]) for k in range(26) if k not in (3, 4)]))      # a kerb round it, open where the gutter comes in
    m.add('stone-travertine', geo(lathe([(0, 0), (0.15, 0), (0.24, 0.08), (0.26, 0.15), (0.22, 0.15), (0.18, 0.09), (0, 0.05)], 16)).at(0.52, 0.34, 0.74))      # what the spout runs into, and over the steps out of
    m.add('lit-water', geo(join(move(lathe([(0, 0.12), (0.21, 0.12), (0, 0.125)], 16), 0.52, 0.34, 0.74), block(0.47, 0.57, 0.335, 0.347, 0.98, 1.27, bevel=0), block(0.47, 0.57, 0.17, 0.347, 1.262, 1.275, bevel=0), block(0.47, 0.57, 0.155, 0.168, 1.27, 1.53, bevel=0), block(0.47, 0.57, 0.0, 0.168, 1.518, 1.530, bevel=0), block(0.47, 0.57, -0.02, 0.008, 1.52, 2.46, bevel=0))))
    m.add('lit-splash', scatter(flora.card(1.0), [shift(0.52, 0.45, 0.78) @ tkit.rot('y', 60 * k) @ np.diag([0.26, 0.12, 0.26, 1.0]) for k in range(3)]))
    y0 = 0.34
    # the sundial: a pedestal with a wreath, the block, a bowl cut in its face with the hours in it, a bronze pin
    X = shift(-0.66, y0, 0.0)
    ped = join(block(-0.34, 0.34, 0, 0.12, -0.28, 0.28, bevel=0.02), block(-0.27, 0.27, 0.12, 0.74, -0.21, 0.21, bevel=0.015), block(-0.33, 0.33, 0.74, 0.84, -0.27, 0.27, bevel=0.025), tube([(0.13 * math.cos(a), 0.43 + 0.13 * math.sin(a), 0.215) for a in [TAU * k / 12 for k in range(13)]], 0.026, 5, caps=False))
    m.add('stone-travertine', geo(ped).xf(X))
    dial = prism([(-0.22, 0.0), (0.16, 0.0), (0.30, 0.50), (-0.22, 0.50)], -0.34, 0.34, 'x', 0.012)
    bowl = ball(0.275, (0, 0.50, 0.29), 3)
    m.add('stone-marble', geo(tkit.carve(dial, bowl)).xf(X @ shift(0, 0.84, 0)))
    hours = []
    c, rad = np.array([0, 0.50, 0.29]), 0.271
    for k in range(7):                                                  # seven lines, the hours by the third part
        a = math.pi * (k + 1) / 8
        line = [c + rad * np.array([math.cos(a) * math.sin(t), -math.sin(a) * math.sin(t) * 0.96, -math.cos(t)]) for t in np.linspace(0.42, 1.36, 3)]
        hours.append(tube([tuple(p) for p in line], 0.0046, 3, caps=False))
    for t in (0.94,):
        line = [c + rad * np.array([math.cos(a) * math.sin(t), -math.sin(a) * math.sin(t) * 0.96, -math.cos(t)]) for a in np.linspace(0.18, math.pi - 0.18, 11)]
        hours.append(tube([tuple(p) for p in line], 0.0042, 3, caps=False))
    m.add('stone-bronze', geo(join(*hours, tube([(0, 0.485, -0.02), (0, 0.500, 0.12), (0, 0.500, 0.285)], [0.016, 0.011, 0.005], 6))).xf(X @ shift(0, 0.84, 0)))
    # the water clock: a marble chest, a glass in a bronze cage, a dome with the pipe that feeds it; the marked slab beside it and a bird on the pointer
    Y = shift(0.52, y0, -0.05)
    m.add('stone-marble', geo(join(block(-0.40, 0.40, 0, 0.12, -0.34, 0.34, bevel=0.02), block(-0.33, 0.33, 0.12, 0.62, -0.27, 0.27, bevel=0.015), block(-0.39, 0.39, 0.62, 0.72, -0.33, 0.33, bevel=0.025))).xf(Y))
    m.add('stone-bronze', geo(turn(lathe([(0, 0), (0.085, 0), (0.11, 0.02), (0.09, 0.05), (0.03, 0.035), (0, 0.06)], 14), 'x', 90)).xf(Y @ shift(0, 0.36, 0.268)))
    m.add('lit-spray', scatter(flora.card(1.0), run_of([(0, 0.335, 0.32), (0, 0.32, 0.50), (0, 0.24, 0.68), (0, 0.11, 0.80)], [Y])))
    G = Y @ shift(-0.13, 0.72, 0)
    m.add('stone-bronze', geo(join(lathe([(0, 0), (0.185, 0), (0.185, 0.035), (0.15, 0.06), (0, 0.06)], 16), lathe([(0.12, 1.08), (0.185, 1.10), (0.19, 1.14), (0.15, 1.20), (0.06, 1.27), (0.03, 1.33), (0.045, 1.37), (0, 1.41), (0, 1.12)], 16),
                                   *[tube([(0.158 * math.sin(a), 0.03, 0.158 * math.cos(a)), (0.158 * math.sin(a), 1.12, 0.158 * math.cos(a))], 0.012, 5) for a in (TAU / 8, 3 * TAU / 8, 5 * TAU / 8, 7 * TAU / 8)], *[lathe([(0.150, y), (0.166, y), (0.166, y + 0.018), (0.150, y + 0.018)], 12) for y in (0.55,)])).xf(G))
    m.add('lit-water', geo(cylinder(0.128, 0.66, (0, 0.39, 0), 16)).xf(G))
    m.add('stone-marble', geo(join(block(-0.13, 0.13, 0, 1.22, -0.035, 0.035, bevel=0.01), prism([(-0.17, 1.22), (0.17, 1.22), (0, 1.36)], -0.05, 0.05, 'z', 0.008))).xf(Y @ shift(0.26, 0.72, -0.03)))
    m.add('stone-bronze', geo(join(*[block(-0.085 if k % 3 == 0 else -0.05, 0.085 if k % 3 == 0 else 0.05, 0.10 + 0.088 * k, 0.110 + 0.088 * k, 0.03, 0.042, bevel=0) for k in range(13)])).xf(Y @ shift(0.26, 0.72, -0.03)))
    bird = join(ball(0.036, (0, 0.045, 0), 2, (0.75, 0.8, 1.35)), ball(0.021, (0, 0.083, 0.036), 1), cone(0.008, 0.026, (0, 0, 0), 5), tube([(0, 0.05, -0.03), (0, 0.062, -0.095)], [0.017, 0.007], 5))
    m.add('stone-gold', geo(join(tube([(-0.13, 0.66, 0.0), (-0.13, 0.76, 0.02), (0.02, 0.76, 0.05), (0.18, 0.76, 0.05)], 0.009, 5), move(bird, 0.0, 0.77, 0.05))).xf(Y @ shift(0, 0.72, 0)))
    m.add('stone-fur-grey', geo(tube([(-0.13, 2.02, 0), (-0.13, 2.12, -0.06), (-0.13, 2.14, -0.28), (-0.13, 2.02, -0.42), (-0.13, 0.4, -0.44), (-0.13, 0.0, -0.44)], 0.026, 7)).xf(Y))
    m.light((0.45, 1.35, 0.85), 'lit-cyan', 150.0, 0.3, 'night')
    return m


def all_():
    I = np.eye(4)
    x, z, yaw = CLOCK
    return [(castellum(), TANK, None, 'castellum'), (rill(), I, None, 'east-green'), (clock(), place(x, 0, z, yaw), None, 'clock')]
