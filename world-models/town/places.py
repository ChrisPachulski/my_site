# The places that are not houses: the odeon, the fold, the walled garden, the shrine, the schola's
# porch and tower, the dovecote. Each gives a Model in its own frame, front toward +z.
import math

import bpy  # noqa: F401
import bmesh
import numpy as np

import flora
import parts
import props
import tkit
from tkit import TAU, RAD, ball, block, box, cone, cylinder, geo, join, lathe, loft, merge, move, place, prism, scatter, shift, tube, turn, web


def _run(profile, pts, side=-1):
    """A moulding along a line of right-angled turns in plan, mitred at each: profile is [(out, y)], pts [(x, z)]."""
    def out(a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dz)
        return dz / n * side, -dx / n * side
    ways = [out(a, b) for a, b in zip(pts, pts[1:])]
    rings = []
    for i, (x, z) in enumerate(pts):
        w = ways[max(0, i - 1)], ways[min(i, len(ways) - 1)]
        ox, oz = w[0] if abs(w[0][0] - w[1][0]) + abs(w[0][1] - w[1][1]) < 1e-6 else (w[0][0] + w[1][0], w[0][1] + w[1][1])
        rings.append([(x + ox * o, y, z + oz * o) for o, y in profile])
    return loft(rings)


def _lighter(bm, share):
    """A shape with that share of its triangles, the flattest given up first."""
    mesh = tkit.mesh_from(geo(bm), 'lighter')
    o = bpy.data.objects.new('lighter', mesh)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('thin', 'DECIMATE')
    m.ratio = share
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    out = bmesh.new()
    out.from_mesh(done)
    out.transform(tkit.kit.TO_BLENDER.to_4x4().inverted())
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(mesh)
    bpy.data.meshes.remove(done)
    return geo(out)


FLIGHTS, HALF_FLIGHT = (-45, 0, 45), 0.40                               # the odeon's stairs: degrees round, and half their width


def seat_stone(r0, y0, tread, rise, half, worn):
    """One stone of a row of seats, its middle at 0 degrees: half, how far it goes to either side, in degrees. A nose rubbed round where legs hang over it, a hollow
    under that for the heels, a groove where the next row's feet go; its ends knocked off, its middle sat down by worn metres."""
    y1 = y0 + rise
    line = [(r0 + 0.10, y0 - 0.08), (r0 + 0.085, y0 + 0.18), (r0 - 0.03, y0 + 0.345), (r0 - 0.015, y1 - 0.022), (r0 + 0.045, y1), (r0 + 0.46, y1 + 0.004), (r0 + 0.485, y1 - 0.03), (r0 + tread + 0.08, y1 - 0.03)]      # under sixty triangles: from there on east/kit.py thins a shape, and took a corner off
    rings = []
    for t in (-1.0, -0.94, 0.0, 0.94, 1.0):
        a, end, low = half * t * RAD, abs(t) == 1.0, worn * (1 - t * t)
        ring = [(r + (0.022 if end and r < r0 + 0.06 else 0) + (0.5 * low if r < r0 + 0.06 else 0), y - (0.020 if end and y > y0 + 0.28 else 0) - (low if y > y1 - 0.03 and r < r0 + 0.2 else 0.35 * low if y > y1 else 0)) for r, y in line]
        rings.append([(r * math.sin(a), y, r * math.cos(a)) for r, y in ring])
    return tkit.geo(loft(rings, caps=False, ring_closed=False))


def cavea(m, R0, tread, rise, tiers):
    """The rows, as so many stones of two lengths set side by side by hand: no two rows break at one place, one stone sinks and the next leans, and two have
    cracked across and gone down in the middle. Between the wedges the stairs go up, two steps to a row."""
    for k in range(tiers):
        r0, y0 = R0 + tread * k, rise * k
        bed = [[(r_ * math.sin(d * RAD), y, r_ * math.cos(d * RAD)) for r_, y in ((r0 + 0.13, y0 - 0.1), (r0 + 0.13, y0 + rise - 0.075), (r0 + tread + 0.14, y0 + rise - 0.075))] for d in (-5.5, 0.0, 5.5)]
        m.add('stone-dark', scatter(tkit.geo(loft(bed, caps=False, ring_closed=False)), [place(0, 0, 0, -82.5 + 11.0 * i) for i in range(16)]))      # what a joint shows between two stones; whole, east/kit.py would thin it till it stood out of them
        r = tkit.rng(('cavea', k))
        gap = math.degrees(math.asin(HALF_FLIGHT / r0))
        long, short = (math.degrees(w / 2 / (r0 + 0.2)) for w in (0.80 * 2, 0.52 * 2))
        laid = ([], [])
        edges = [-88.0] + [e for a in FLIGHTS for e in (a - gap, a + gap)] + [88.0]
        for w, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
            fits = sorted((abs(2 * (i * long + j * short) / (b - a) - 1), i, j) for i in range(9) for j in range(9) if i + j)
            _, i, j = r.choice([f for f in fits if f[0] < max(0.07, fits[0][0] + 1e-9)])      # so that none is drawn out by much to fill the wedge
            row = [2 * long] * i + [2 * short] * j
            r.shuffle(row)
            pull = (b - a) / sum(row)
            at = a
            broken = {(0, 2): 0, (2, 1): 1}.get((k, w))
            for i, wide in enumerate(row):
                kind = 0 if wide > 2.2 * short else 1
                turn_, sunk, lean = at + wide * pull / 2, 0.016 * r.random() ** 2, 0.55 * (r.random() - 0.5)
                share = 0.994 * pull
                if i == broken:                                         # broken in two: each half tips to the break
                    for s in (-1, 1):
                        laid[1].append(place(0, -0.006, 0, turn_ + s * wide * pull / 4) @ shift(0, 0, 0.012 * s) @ shift(0, y0, 0) @ tkit.rot('z', s * 2.7) @ shift(0, -y0, 0) @ np.diag([0.985 * pull * wide / 2 / (2 * short), 1, 1, 1]))
                else:
                    laid[kind].append(place(0, -sunk, 0, turn_) @ shift(0, y0, 0.014 * (r.random() - 0.5)) @ tkit.rot('z', lean) @ shift(0, -y0, 0) @ np.diag([share, 1, 1, 1]))
                at += wide * pull
        for half, worn, some in zip((long, short), (0.018, 0.010), laid):
            if some:
                m.add('stone-ashlar', scatter(seat_stone(r0, y0, tread, rise, half, worn), some))
        for s, a in enumerate(FLIGHTS):                                  # the row's own step, level with its seats, is laid with the flight
            m.add('stone-ashlar', stair_stone(r0 - 0.005, r0 + tread + 0.02, y0 - 0.02, y0 + rise - 0.004 * ((k + s) % 3), 0.985, r0).xf(place(0, 0, 0, a)))
    low = stair_stone(-tread / 2, 0.10, -0.05, rise / 2, 1.0)
    m.add('stone-ashlar', scatter(low, [place(0, rise * k - 0.006 * ((k + i) % 3), 0, a + 0.5 * ((2 * k + i) % 3 - 1)) @ shift(0.008 * ((k + 2 * i) % 3 - 1), 0, R0 + tread * k) for i, a in enumerate(FLIGHTS) for k in range(tiers)]))


def stair_stone(z0, z1, y0, y1, wide, fan=None):
    """A step of the odeon's stairs, going up toward +z: hollowed where feet have come down on it, its nose round, its ends knocked. fan: the radius it is
    that wide at, when it widens as the wedges beside it do."""
    w = HALF_FLIGHT * wide - 0.004
    rings = []
    for t in (-1.0, -0.92, 0.0, 0.92, 1.0):
        dip, end = 0.020 * max(0.0, 1 - 1.3 * t * t), 0.016 if abs(t) == 1.0 else 0.0
        rings.append([(w * t, y0, z0 + end), (w * t, y1 - 0.040 - end, z0 + end), (w * t, y1 - 0.010 - dip - end, z0 + 0.014 + end), (w * t, y1 - dip - end, z0 + 0.055 + end), (w * t, y1 - 0.4 * dip - end, z1)])
    side = lambda q: [q[0], q[1], q[2], q[3], q[4], (q[4][0], y0, z1)]      # noqa: E731
    g = tkit.geo(loft([side(q) for q in rings], caps=True))
    if fan:
        g.V[:, 0] *= g.V[:, 2] / fan
    return g


def odeon():
    """The small theatre. The orchestra's centre is the origin; the seats rise on the +z side and
    the stage stands across -z, facing them. Five tiers in four wedges, a stage with niches along its front, a
    scaenae frons of two orders and three doors, a passage behind them and a plain back. Violet hangings;
    after hours the illusionist's lamps. What stands on it is districts/east_stage.py's."""
    m = tkit.Model('odeon')
    R0, tread, rise, tiers = 4.2, 0.95, 0.42, 5
    seg = 12 if web() else 40

    def half_ring(profile, a0=-88, a1=88, n=seg):
        """A section [(r, y)] swept round the orchestra."""
        rings = []
        for i in range(n + 1):
            a = (a0 + (a1 - a0) * i / n) * RAD
            rings.append([(r * math.sin(a), y, r * math.cos(a)) for r, y in profile])
        return loft(rings)

    # the orchestra: bands of coloured stone round a marble rose
    m.add('stone-paving-inset', lathe([(0, -0.05), (R0 + 0.05, -0.05), (R0 + 0.05, 0.02), (0, 0.02)], seg * 2))
    m.add('stone-marble', lathe([(R0 - 0.42, 0.0), (R0 - 0.30, 0.0), (R0 - 0.30, 0.034), (R0 - 0.42, 0.034)], seg + 12))
    m.add('stone-marble', lathe([(1.86, 0.0), (2.0, 0.0), (2.0, 0.036), (1.86, 0.036)], 36))
    m.add('stone-counter', lathe([(1.36, 0.0), (1.86, 0.0), (1.86, 0.030), (1.36, 0.030)], 36))
    m.add('stone-marble', lathe([(1.28, 0.0), (1.36, 0.0), (1.36, 0.036), (1.28, 0.036)], 36))
    m.add('stone-basalt', lathe([(0, 0.0), (1.28, 0.0), (1.28, 0.028), (0, 0.028)], 36))
    petal = [(0.10, 0.20), (0.17, 0.48), (0.17, 0.78), (0.10, 1.04), (0.0, 1.20), (-0.10, 1.04), (-0.17, 0.78), (-0.17, 0.48), (-0.10, 0.20)]
    m.add('stone-marble', scatter(geo(prism(petal, 0.0, 0.036, 'y')), [place(0, 0, 0, 30 * k) for k in range(12)]))
    m.add('stone-counter', scatter(geo(prism([(0.0, 0.60), (0.07, 0.88), (0.0, 1.20), (-0.07, 0.88)], 0.0, 0.034, 'y')), [place(0, 0, 0, 30 * k + 15) for k in range(12)]))
    m.add('stone-bronze', lathe([(0, 0.0), (0.17, 0.0), (0.17, 0.042), (0, 0.042)], 20))
    def in_blocks(material, profile, count, a0=-88.0, a1=88.0, bend=2):
        """half_ring() as one block of stone laid count times: each then has a tone of its own, and is fetched once."""
        each = (a1 - a0) / count
        one = geo(half_ring(profile, -each / 2 + 0.02, each / 2 - 0.02, bend))
        m.add(material, scatter(one, [place(0, 0, 0, a0 + each * (i + 0.5)) for i in range(count)]))

    cavea(m, R0, tread, rise, tiers)
    for k in range(tiers):
        m.anchor('seat%d' % k, 0, rise * (k + 1), R0 + tread * k + 0.45, 180)
    rb, top = R0 + tread * tiers, rise * tiers
    m.add('stone-tufa', tkit.dice(half_ring([(rb, -0.1), (rb + 0.7, -0.1), (rb + 0.7, top + 1.14), (rb, top + 1.14)], -90.5, 90.5, 24), 2.4))
    if not web():                                                     # strips up the wall behind the top row, between a foot and the coping
        m.add('stone-travertine', scatter(geo(block(-0.20, 0.20, top + 0.2, top + 1.14, rb - 0.055, rb + 0.05, bevel=0.012)), [place(0, 0, 0, -75 + 30 * k) for k in range(6)]))
    in_blocks('stone-travertine', [(rb + 0.1, top - 0.02), (rb - 0.05, top - 0.02), (rb - 0.05, top + 0.18), (rb - 0.02, top + 0.24), (rb + 0.1, top + 0.24)], 18)              # a foot to lean the heels on
    in_blocks('stone-travertine', [(rb + 0.68, -0.1), (rb + 0.80, -0.1), (rb + 0.80, 0.42), (rb + 0.74, 0.50), (rb + 0.68, 0.50)], 18)
    in_blocks('stone-travertine', [(rb - 0.03, top + 1.12), (rb - 0.05, top + 1.17), (rb - 0.13, top + 1.24), (rb - 0.13, top + 1.33), (rb - 0.08, top + 1.38), (rb + 0.78, top + 1.38), (rb + 0.83, top + 1.33), (rb + 0.83, top + 1.24), (rb + 0.75, top + 1.17), (rb + 0.73, top + 1.12)], 18)
    for s in (-1, 1):                                                 # the end walls (analemmata), coped, a block at the foot of each for what is carved on it
        A = place(0, 0, 0, s * 91)
        m.add('stone-tufa', geo(prism([(R0 - 0.2, 0.86), (R0 + 0.36, 0.86), (rb + 0.7, top + 1.24), (rb + 0.7, -0.1), (R0 - 0.2, -0.1)], -0.33, 0.33, 'x', 0.02)).xf(A))
        cope = prism([(R0 + 0.34, 0.86), (rb + 0.74, top + 1.24), (rb + 0.74, top + 1.38), (R0 + 0.34, 1.00)], -0.40, 0.40, 'x', 0.025)
        foot_ = join(block(-0.42, 0.42, 0.86, 1.00, R0 - 0.28, R0 + 0.42, bevel=0.03), block(-0.40, 0.40, -0.1, 0.16, R0 - 0.27, R0 + 0.5, bevel=0.03))
        m.add('stone-travertine', geo(join(cope, foot_)).xf(A))
    # the stage
    SW, SD, SH = 13.0, 3.4, 1.15
    z1 = -R0 - 0.3
    z0 = z1 - SD
    deep = 0.0 if web() else 0.34
    m.add('stone-travertine', block(-SW / 2, SW / 2, -0.1, SH, z0, z1 - deep, bevel=0.0))
    m.add('stone-timber', tkit.slab_grid(-SW / 2 + 0.1, SW / 2 - 0.1, z0 + 0.1, z1 - 0.12, SH + 0.03, 2 if web() else 6, 3 if web() else 14, thick=0.05, joint=0.01, seed='stage'))
    if not web():                                                     # the pulpitum's front: niches as deep as an arm, round and square by turns, between a foot and a cornice
        F = shift(0, 0, z1)
        niches = [{'u': 1.33 * (k - 3), 'w': 0.84, 'y0': 0.16, 'y1': 0.50 if k % 2 else 0.90, 'arch': bool(k % 2), 'rise': 0.40} for k in range(7)]
        m.add('stone-travertine', geo(parts.wall(SW, -0.1, SH - 0.02, deep + 0.02, niches, u0=-SW / 2)).xf(F))
        m.add('stone-plaster-ochre', [geo(block(o['u'] - 0.42, o['u'] + 0.42, 0.16, 0.92, -deep - 0.03, -deep + 0.012, bevel=0)).xf(F) for o in niches])
        round_ = geo(join(*tkit.voussoirs(0.84, 0.50, 0.12, thick=0.11, n=9, proud=0.035, key=1.0, rise=0.40), *[block(s * 0.475 - 0.055, s * 0.475 + 0.055, 0.16, 0.50, -0.08, 0.03, bevel=0.008) for s in (-1, 1)]))
        square = geo(join(*[block(s * 0.475 - 0.055, s * 0.475 + 0.055, 0.16, 0.92, -0.08, 0.035, bevel=0.01) for s in (-1, 1)], block(-0.57, 0.57, 0.90, 0.99, -0.08, 0.05, bevel=0.01)))
        for frame, arch in ((round_, True), (square, False)):
            m.add('stone-marble', scatter(frame, [F @ shift(o['u'], 0, 0) for o in niches if o['arch'] == arch]))
        for s in (-1, 1):                                             # a strip at each flight's inner side
            m.add('stone-marble', geo(block(s * 4.62 - 0.09, s * 4.62 + 0.09, 0.14, SH - 0.1, -0.05, 0.045, bevel=0.01)).xf(F))
        ends = [(-SW / 2, z0), (-SW / 2, z1), (SW / 2, z1), (SW / 2, z0)]
        m.add('stone-marble', _run([(-0.05, -0.1), (0.07, -0.1), (0.07, 0.08), (0.03, 0.14), (-0.05, 0.14)], ends))
        m.add('stone-marble', _run([(-0.13, SH - 0.13), (0.02, SH - 0.13), (0.05, SH - 0.08), (0.10, SH - 0.05), (0.10, SH + 0.01), (0.07, SH + 0.045), (-0.13, SH + 0.045)], ends))
    for s in (-1, 1):
        m.add('stone-travertine', tkit.steps(1.4, 0.3, SH / 5, 5, (s * (SW / 2 - 1.0), 0, z1 + 1.5)))
    # scaenae frons: two orders of columns before a plastered wall, the entablature broken forward over each
    FH = 7.75
    fz = z0 + 0.5
    back = z0 - 1.35                                                  # the outer face of the back wall
    E1, E2 = SH + 3.4, FH - 0.55
    ops = [{'u': dx, 'w': w_, 'y0': SH, 'y1': SH + h_, 'arch': arch_} for dx, w_, h_, arch_ in ((-4.0, 1.5, 2.5, False), (0.0, 1.9, 2.05, True), (4.0, 1.5, 2.5, False))]
    up = [{'u': x, 'w': 0.96, 'y0': E1 + 0.86, 'y1': E1 + 1.86, 'arch': True} for x in (-4.0, 0.0, 4.0)]
    G = shift(0, 0, fz)
    m.add('stone-plaster', geo(tkit.dice(parts.wall(SW, SH - 0.1, E1 + 0.4, 0.5, ops, u0=-SW / 2), 1.7)).xf(G))
    m.add('stone-plaster', geo(tkit.dice(parts.wall(SW, E1 + 0.4, FH, 0.5, up, u0=-SW / 2), 1.7)).xf(G))
    for o in up:                                                      # each niche: a painted hollow, a sill, a rim
        x = o['u']
        n = 9
        hollow = [[(x + 0.49 * math.cos(math.pi * i / n), y, fz - 0.10 - 0.44 * math.sin(math.pi * i / n)) for i in range(n + 1)] for y in (E1 + 0.86, E1 + 2.40)]
        back_ = [[(px * 1.0, y, pz - 0.05) for px, y, pz in ring] for ring in hollow]
        m.add('stone-dado', loft([hollow[0] + back_[0][::-1], hollow[1] + back_[1][::-1]]))
    m.add('stone-marble', scatter(geo(join(block(-0.62, 0.62, E1 + 0.74, E1 + 0.86, -0.5, 0.12, bevel=0.015), *tkit.voussoirs(0.96, E1 + 1.86, 0.14, thick=0.12, n=9, proud=0.04, key=1.0),
                                           *[block(s * 0.54 - 0.06, s * 0.54 + 0.06, E1 + 0.86, E1 + 1.86, -0.10, 0.04, bevel=0.01) for s in (-1, 1)])), [G @ shift(o['u'], 0, 0) for o in up]))
    parts.arch_dress(m, G, ops[1], depth=0.5, mat='stone-marble')
    for o in (ops[0], ops[2]):
        x, h1 = o['u'], o['y1']
        m.add('stone-marble', geo(join(*[block(x + s * 0.86 - 0.11, x + s * 0.86 + 0.11, SH, h1 + 0.02, -0.5, 0.09, bevel=0.015) for s in (-1, 1)], block(x - 1.02, x + 1.02, h1, h1 + 0.20, -0.5, 0.12, bevel=0.015),
                                       prism([(x - 1.12, h1 + 0.20), (x + 1.12, h1 + 0.20), (x + 1.12, h1 + 0.27), (x, h1 + 0.74), (x - 1.12, h1 + 0.27)], -0.05, 0.10, 'z', 0.0),
                                       *[prism([(x, h1 + 0.86), (x, h1 + 0.72), (x + s * 1.18, h1 + 0.24), (x + s * 1.18, h1 + 0.36)], -0.05, 0.24, 'z', 0.0) for s in (-1, 1)], block(x - 1.18, x + 1.18, h1 + 0.19, h1 + 0.27, -0.05, 0.22, bevel=0.01))).xf(G))
    # the wall's paint: a red foot, panels of broken marble in frames
    foot_ = [(-SW / 2, -5.05), (-2.95, -1.35), (1.35, 2.95), (5.05, SW / 2)]
    m.add('stone-dado', [geo(block(a, b, SH, SH + 0.78, -0.02, 0.03, bevel=0)).xf(G) for a, b in foot_])
    m.add('stone-marble', [geo(block(a, b, SH + 0.78, SH + 0.88, -0.02, 0.07, bevel=0.012)).xf(G) for a, b in foot_])
    bars = []
    for a, b, y0, y1 in ((-2.86, -1.42, SH + 1.08, SH + 2.95), (1.42, 2.86, SH + 1.08, SH + 2.95), (-2.95, -1.15, E1 + 0.95, E1 + 2.1), (1.15, 2.95, E1 + 0.95, E1 + 2.1)):
        m.add('stone-counter', geo(block(a + 0.1, b - 0.1, y0 + 0.1, y1 - 0.1, -0.02, 0.025, bevel=0)).xf(G))
        bars += [G @ shift((a + b) / 2, y, 0) @ np.diag([b - a, 1, 1, 1]) for y in (y0 + 0.05, y1 - 0.05)]
        bars += [G @ shift(x, (y0 + y1) / 2, 0) @ tkit.rot('z', 90) @ np.diag([y1 - y0 - 0.2, 1, 1, 1]) for x in (a + 0.05, b - 0.05)]
    m.add('stone-marble', scatter(geo(block(-0.5, 0.5, -0.05, 0.05, -0.02, 0.05, bevel=0)), bars))
    xs = [-5.6, -2.4, -1.5, 1.5, 2.4, 5.6]
    col = tkit.column(3.4, 0.2, 16, 'corinth')
    at = [place(x, SH, fz + 0.55) for x in xs]
    m.add('stone-marble', scatter(merge([geo(col['base']), _lighter(col['capital'], 0.62)]), at))
    m.add('stone-granite', scatter(geo(col['shaft']), at))
    at2 = [place(x, E1 + 0.72, fz + 0.50) for x in xs]
    h2 = E2 - E1 - 0.72                                               # the upper order, small and far: its mouldings are few
    m.add('stone-marble', scatter(geo(join(box(0.36, 0.05, 0.36, (0, 0.025, 0)), lathe([(0, 0.05), (0.172, 0.05), (0.180, 0.075), (0.150, 0.105), (0.158, 0.130), (0.135, 0.150), (0, 0.150)], 12),
                                           lathe([(0, h2 - 0.22), (0.120, h2 - 0.22), (0.135, h2 - 0.20), (0.118, h2 - 0.18), (0.122, h2 - 0.11), (0.176, h2 - 0.05), (0, h2 - 0.05)], 12), box(0.38, 0.05, 0.38, (0, h2 - 0.025, 0)))), at2))
    m.add('stone-granite', scatter(geo(lathe([(0, 0.15), (0.130, 0.15), (0.126, h2 * 0.5), (0.112, h2 - 0.22), (0, h2 - 0.22)], 12)), at2))

    def broken(lo, hi):
        """The wall's line in plan, brought forward over the columns."""
        pts = [(-SW / 2, fz - 0.4), (-SW / 2, fz + lo)]
        for a, b in ((-5.92, -5.28), (-2.74, -1.16), (1.16, 2.74), (5.28, 5.92)):
            pts += [(a, fz + lo), (a, fz + hi), (b, fz + hi), (b, fz + lo)]
        return pts + [(SW / 2, fz + lo), (SW / 2, fz - 0.4)]
    m.add('stone-marble', _run([(-0.05, E1), (0.0, E1), (0.0, E1 + 0.13), (0.03, E1 + 0.13), (0.06, E1 + 0.28), (0.0, E1 + 0.28), (0.0, E1 + 0.50), (0.09, E1 + 0.58), (0.21, E1 + 0.58), (0.26, E1 + 0.72), (-0.05, E1 + 0.72)], broken(0.12, 0.76)))
    m.add('stone-marble', [block(a, b, E1 + 0.002, E1 + 0.715, fz - 0.05, fz + 0.70, bevel=0) for a, b in ((-5.86, -5.34), (-2.68, -1.22), (1.22, 2.68), (5.34, 5.86))])
    dent = geo(block(-0.032, 0.032, E1 + 0.50, E1 + 0.585, 0, 0.09, bevel=0))
    if not web():
        spots = [shift(x, 0, fz + (0.76 if any(a < x < b for a, b in ((-5.92, -5.28), (-2.74, -1.16), (1.16, 2.74), (5.28, 5.92))) else 0.12)) for x in [-SW / 2 + 0.07 + 0.128 * i for i in range(101)]]
        m.add('stone-marble', scatter(dent, spots))
    m.add('stone-marble', _run([(-0.05, E2), (0.0, E2), (0.03, E2 + 0.16), (0.0, E2 + 0.16), (0.0, E2 + 0.32), (-0.05, E2 + 0.32)], broken(0.12, 0.68)))
    m.add('stone-marble', [block(a, b, E2 + 0.002, E2 + 0.315, fz - 0.05, fz + 0.62, bevel=0) for a, b in ((-5.86, -5.34), (-2.68, -1.22), (1.22, 2.68), (5.34, 5.86))])
    parts.cornice(m, -SW / 2, SW / 2, back, fz + 0.62, FH - 0.24, 'shell', size=0.95)
    m.add('stone-travertine', block(-SW / 2 + 0.02, SW / 2 - 0.02, FH - 0.24, FH + 0.15, back + 0.02, fz + 0.60, bevel=0))
    if web():
        m.add('stone-tile', block(-SW / 2 - 0.3, SW / 2 + 0.3, FH + 0.16, FH + 0.3, back - 0.3, fz + 0.95, bevel=0.03))
    else:
        parts.roof_tile(m, -SW / 2, SW / 2, back, fz + 0.62, FH + 0.14, pitch=15, style='hip', over=0.36, layer='shell', seed='odeon', antefix=False)
    # the passage behind the doors, and the back of the building: brick piers and arches over a stone foot, a door for the players
    IN, OUT = back + 0.32, back
    m.add('stone-room', [block(-SW / 2 + 0.3, SW / 2 - 0.3, SH - 0.05, SH + 3.3, IN - 0.05, IN, bevel=0), *[block(x - 0.06, x + 0.06, SH - 0.05, SH + 3.3, IN, fz - 0.5, bevel=0) for x in (-5.6, -2.1, 2.1, 5.6)]])
    m.add('stone-timber', block(-SW / 2 + 0.3, SW / 2 - 0.3, SH - 0.05, SH + 0.02, IN, fz + 0.02, bevel=0))
    m.add('stone-timber-dark', [block(-SW / 2 + 0.3, SW / 2 - 0.3, SH + 3.24, SH + 3.34, IN, fz - 0.5, bevel=0), *[block(x - 0.05, x + 0.05, SH + 3.08, SH + 3.24, IN, fz - 0.5, bevel=0) for x in (-4.6, -3.4, -0.6, 0.6, 3.4, 4.6)]])
    B = place(0, 0, OUT, 180)                                         # u runs to the right as one looks at the back
    door_u = 2.6
    m.add('stone-plaster', geo(tkit.dice(parts.wall(SW, -0.1, FH, 0.3, [{'u': door_u, 'w': 1.3, 'y0': -0.1, 'y1': 2.2}], u0=-SW / 2), 2.6)).xf(B))
    for s in (-1, 1):
        m.add('stone-plaster', tkit.dice(block(s * SW / 2 - (0.3 if s > 0 else 0), s * SW / 2 + (0.3 if s < 0 else 0), -0.1, FH, OUT + 0.3, fz - 0.5, bevel=0), 1.9))
    if not web():
        parts.door(m, B, door_u, 1.3, 2.2, ajar=0.0, thick=0.1)
        bays = [-SW / 2 + SW * (k + 0.5) / 5 for k in range(5)]
        piers = [-SW / 2 + SW * k / 5 for k in range(6)]
        for x in piers:
            a, b = max(-SW / 2, x - 0.22), min(SW / 2, x + 0.22)
            m.add('stone-brick', geo(join(block(a, b, 0.6, 4.62, -0.02, 0.13, bevel=0), block(a, b, 5.02, FH - 0.30, -0.02, 0.10, bevel=0))).xf(B))
            m.add('stone-travertine', geo(block(a - 0.03, b + 0.03, 3.36, 3.52, -0.02, 0.17, bevel=0.01)).xf(B))
        ring = tkit.voussoirs(SW / 5 - 0.44, 3.52, 0.14, thick=0.26, n=15, proud=0.10, key=1.0, rise=0.86, bevel=0)
        each = [B @ shift(x, 0, 0) for x in bays]
        m.add('stone-brick', scatter(geo(join(*ring)), each))
        # windows under the eaves, barred
        m.add('stone-travertine', scatter(geo(join(block(-0.42, 0.42, 5.52, 5.62, -0.05, 0.12, bevel=0.015), block(-0.40, 0.40, 6.50, 6.64, -0.05, 0.08, bevel=0.015), *[block(s * 0.33 - 0.05, s * 0.33 + 0.05, 5.62, 6.50, -0.05, 0.05, bevel=0.01) for s in (-1, 1)])), each))
        m.add('lit-window', [geo(block(-0.28, 0.28, 5.62, 6.50, -0.02, 0.012, bevel=0)).xf(M) for M in each])
        m.add('stone-iron', scatter(geo(join(*[block(d - 0.011, d + 0.011, 5.62, 6.50, 0.02, 0.042, bevel=0) for d in (-0.14, 0.0, 0.14)], block(-0.28, 0.28, 6.04, 6.065, 0.024, 0.044, bevel=0))), each))
    parts.string_course(m, -SW / 2, SW / 2, OUT, fz - 0.45, 4.72, 'shell', size=1.2)
    m.add('stone-travertine', [geo(block(a, b, -0.1, 0.56, -0.02, 0.17, bevel=0.03)).xf(B) for a, b in ((-SW / 2 - 0.08, door_u - 0.84), (door_u + 0.84, SW / 2 + 0.08))])
    # hangings: cloth in folds, from gold rods over the columns' feet
    for x in (-6.0, 6.0):
        for layer in ('day', 'night'):
            n = 12 if not web() else 2
            rows = []
            for j, y in enumerate((FH - 0.95, E1 + 1.6, E1 + 0.9)):
                fold = [(x - 0.40 + 0.8 * i / (2 * n), y, fz + 0.09 + (0.035 + 0.02 * j) * math.sin(i * math.pi / 2 + 0.3 * j) + 0.02 * j) for i in range(2 * n + 1)]
                rows.append(fold + [(px, py, pz - 0.014) for px, py, pz in fold[::-1]])
            m.add('stone-cloth-violet', loft(rows), layer)
            m.add('stone-gold', join(tube([(x - 0.46, FH - 0.93, fz + 0.10), (x + 0.46, FH - 0.93, fz + 0.10)], 0.025, 7), *[ball(0.045, (x + s * 0.47, FH - 0.93, fz + 0.10), 1) for s in (-1, 1)]), layer)
    if web():
        for k in range(9):                                            # after hours: lamps along the stage's lip
            m.add('lit-violet', ball(0.1, (-SW / 2 + 0.6 + (SW - 1.2) * k / 8, SH + 0.14, z1 - 0.2), 1), 'night')
    m.light((0, SH + 3.0, z1 + 0.6), 'lit-violet', 480.0, 0.5, 'night')
    m.light((0, 2.0, 2.0), 'lit-violet', 90.0, 0.5, 'night')
    m.anchor('stage', 0, SH + 0.05, (z0 + z1) / 2 + 0.3, 0)
    for k, (a, tier) in enumerate(((-30, 1), (-18, 3), (22, 2), (34, 4), (-58, 2), (60, 3))):
        tier = min(tier, tiers - 1)
        r = R0 + tread * tier + 0.5
        m.anchor('aud%d' % k, r * math.sin(a * RAD), rise * (tier + 1), r * math.cos(a * RAD), a + 180)
    return m


def fold():
    """The sheepfold, round the origin: a wattle fence of stakes and woven withies, a hurdle gate
    toward +x, a trough, hay, and a shed at the back: tiled by day, thatched after hours."""
    m = tkit.Model('fold')
    R = 8.6
    n = 20 if web() else 44
    gate_a = 90
    stakes, weave = [], []
    for i in range(n):
        a = 360 * i / n
        if abs(((a - gate_a + 180) % 360) - 180) < 8:
            continue
        s, c = math.sin(a * RAD), math.cos(a * RAD)
        h = 1.25 + 0.1 * math.sin(i * 2.3)
        stakes.append(join(tube([(R * s, -0.2, R * c), (R * s + 0.02 * math.sin(i), h, R * c)], [0.05, 0.035], 6), cone(0.04, 0.1, (R * s + 0.02 * math.sin(i), h, R * c), 6)))
    if web():
        m.add('stone-timber', stakes)
        for j in range(3):
            pts = []
            steps_ = n * 3
            for i in range(steps_ + 1):
                a = (gate_a + 8.2 + 343.6 * i / steps_) * RAD             # from the one gatepost round to the other
                wob = 0.07 * math.sin(i * math.pi / 1.5 + j * math.pi)
                pts.append(((R + wob) * math.sin(a), 0.2 + 0.15 * j + 0.012 * math.sin(i * 0.7 + j), (R + wob) * math.cos(a)))
            weave.append(tube(pts, 0.022, 4))
        m.add('stone-bark', weave)
    else:                                                            # hazel rods woven close between stake and stake, one length of it laid all round
        count, span = 42, 343.6 / 42
        chord = 2 * R * math.sin(span / 2 * RAD)
        r = tkit.rng('wattle')
        for j in range(8):                                             # close to over the knee, then open under one rail: the flock is seen over it
            s, y = (-1) ** j, 0.09 + 0.098 * j if j < 7 else 1.08
            ends = 0.05 * (r.random() - 0.3)
            weave.append(tube([(-chord / 2 - 0.10 - ends, y + 0.02 * r.random(), -0.052 * s), (-chord / 4, y + 0.02 * r.random(), 0.0), (0, y + 0.014 * r.random(), 0.050 * s), (chord / 4, y + 0.02 * r.random(), 0.0), (chord / 2 + 0.08, y + 0.02 * r.random(), -0.052 * s)], [0.021, 0.026, 0.028, 0.026, 0.019], 5))
        run = scatter(geo(join(*weave)), [place(0, 0, 0, gate_a + 8.2 + span * (k + 0.5)) @ place(0, 0, R, 180 * (k % 2)) for k in range(count)])
        m.add('stone-bark', run)
        m.add('stone-timber', scatter(geo(tube([(0, -0.2, 0), (0.015, 1.26, 0), (0.02, 1.37, 0)], [0.047, 0.036, 0.004], 6)), [place(0, 0, 0, gate_a + 8.2 + span * (k + 0.5)) @ shift(0, 0, R) for k in range(count)]))
    gs, gc = math.sin(gate_a * RAD), math.cos(gate_a * RAD)
    hurdle = join(*[tube([(0, 0.2 + 0.24 * k, -1.2), (0, 0.2 + 0.24 * k, 1.2)], 0.025, 5) for k in range(5)], *[tube([(0, 0, z), (0, 1.3, z)], 0.035, 5) for z in (-1.2, 0, 1.2)],
                  tube([(0, 0.2, -1.2), (0, 1.16, 1.2)], 0.022, 5))
    turn(hurdle, 'y', 104, (0, 0, -1.2))                              # back against nothing: the way in stands open
    m.add('stone-timber', move(hurdle, R * gs, 0, R * gc))
    m.take(props.trough(), place(-2.0, 0, -3.5, 30))
    hay = props.hay().parts
    for was, mat in (('stone-thatch', 'stone-bread'), ('stone-rope', 'stone-rope')):      # after hours a straw that stays gold by lamplight
        for layer in ('day', 'night'):
            m.add(was if layer == 'day' else mat, scatter(tkit.merge(hay[('shell', was)]), [place(x, 0.45 * (k == 2), z, yaw) for k, (x, z, yaw) in enumerate(((-5.2, -4.4, 20), (-5.6, -3.4, 60), (-5.0, -4.0, 0)))]), layer)
    # the shed
    SX, SZ, SW_, SD_ = 0.0, -11.5, 5.4, 4.0
    G = place(SX, 0, SZ, 15)
    sub = tkit.Model('shed')
    o = {'u': SW_ / 2, 'w': 1.6, 'y0': 0, 'y1': 2.0}
    sub.add('stone-plaster', geo(parts.wall(SW_, 0, 2.9, 0.4, [o])).xf(shift(-SW_ / 2, 0, SD_ / 2)))
    for yaw, ln, dist in ((90, SD_ - 0.8, SW_ / 2), (270, SD_ - 0.8, SW_ / 2), (180, SW_, SD_ / 2)):
        sub.add('stone-plaster', geo(parts.wall(ln, 0, 2.9, 0.4, [])).xf(place(0, 0, 0, yaw) @ shift(-ln / 2, 0, dist)))
    sub.add('stone-dado', [block(-SW_ / 2 - 0.02, SW_ / 2 + 0.02, 0, 0.9, -SD_ / 2 - 0.02, SD_ / 2 - 0.42, bevel=0)] + [block(*sorted((s * 0.8, s * (SW_ / 2 + 0.02))), 0, 0.9, SD_ / 2 - 0.42, SD_ / 2 + 0.02, bevel=0) for s in (-1, 1)])
    back = SD_ / 2 - (0.4 if web() else 2.0)                          # hollow as far as the door shows: a rack of hay on its back boards
    sub.add('stone-dark', block(-SW_ / 2 + 0.4, SW_ / 2 - 0.4, 0, 2.9, -SD_ / 2 + 0.4, back, bevel=0))
    if not web():
        sub.add('stone-timber', geo(join(tkit.planks(-SW_ / 2 + 0.4, SW_ / 2 - 0.4, 0.0, 2.8, back + 0.03, thick=0.04, count=9, bevel=0), *[tube([(-0.9 + 0.2 * k, 0.75, back + 0.10), (-0.9 + 0.2 * k, 1.45, back + 0.42)], 0.018, 4) for k in range(10)], *[tube([(-1.0, y, z), (1.0, y, z)], 0.028, 4) for y, z in ((0.75, back + 0.10), (1.45, back + 0.42))])))
        sub.add('stone-bread', geo(flora.rough(block(-0.9, 0.9, 0.85, 1.6, back + 0.06, back + 0.34, bevel=0.05), 0.08, 6, 3)))
    sub.add('stone-timber', geo(join(block(-0.95, -0.8, 0, 2.15, -0.1, 0.06, bevel=0.01), block(0.8, 0.95, 0, 2.15, -0.1, 0.06, bevel=0.01), block(-1.0, 1.0, 2.0, 2.18, -0.1, 0.08, bevel=0.01))).xf(shift(0, 0, SD_ / 2)))
    sub.add('stone-timber', geo(join(tkit.planks(-0.8, 0.8, 0.06, 1.0, 0.0, thick=0.045, count=8, bevel=0), block(-0.78, 0.78, 0.2, 0.3, 0.02, 0.05, bevel=0), block(-0.78, 0.78, 0.76, 0.86, 0.02, 0.05, bevel=0))).xf(shift(0, 0, SD_ / 2 - 0.12)))      # its half door shut
    parts.roof_tile(sub, -SW_ / 2, SW_ / 2, -SD_ / 2, SD_ / 2, 2.9, pitch=24, style='hip', over=0.45, layer='day', seed='shed')
    # thatch: a steep hipped cap, shaggy at the eaves
    th = lathe([(0, 2.8), (SW_ * 0.82, 2.8), (SW_ * 0.8, 3.0), (SW_ * 0.5, 4.5), (0.25, 5.9), (0, 5.95)], 4)
    turn(th, 'y', 45)
    bmesh.ops.scale(th, vec=(1.0, 1.0, SD_ / SW_ * 1.08), verts=th.verts)
    if not web():
        bmesh.ops.subdivide_edges(th, edges=th.edges[:], cuts=3)
        flora.rough(th, 0.12, 2.5, 5)
    sub.add('stone-thatch', th, 'night')
    parts.lantern(sub, place(1.3, 2.6, SD_ / 2 + 0.25), 'night', 70.0)
    m.take(sub, G)
    m.anchor('shepherd', 5.0, 0, 3.4, 110)
    m.anchor('dog', 6.2, 0, 5.2, 300)
    for k in range(8):
        a = (30 + 43 * k) * RAD
        d = 3.0 + 3.6 * ((k * 5) % 7) / 7
        m.anchor('sheep%d' % k, d * math.sin(a), 0, d * math.cos(a), (k * 97) % 360)
    m.anchor('fence', R * math.sin(140 * RAD), 1.3, R * math.cos(140 * RAD), 320)
    return m


def coping(T, H):
    """1.8 m of a garden wall's coping in tiles, each its own tone: six covers a side, lapped by the ridge."""
    r = tkit.rng('coping')
    import export_site
    V, N, K = [], [], []
    for i in range(6):
        x = -0.75 + 0.30 * i
        for s in (-1, 1):
            z = -T / 2 + s * (T / 2 + 0.075 + 0.02 * r.random())      # short of the eave: of a tile nobody is sent its underside
            P, Q, _ = export_site.corners(geo(tkit.tube([(x, H + 0.262, -T / 2 + s * 0.04), (x + 0.015 * (r.random() - 0.5), H + 0.072, z)], [0.056, 0.072], 6)))
            V.append(P), N.append(Q), K.append(np.tile([255.0, 255.0, 128 + 8 * round(12 * (r.random() - 0.5)), 255.0], (len(P), 1)))
    for i in range(4):
        x = -0.9 + 0.45 * i
        P, Q, _ = export_site.corners(geo(tkit.tube([(x - 0.01, H + 0.246, -T / 2), (x + 0.46, H + 0.256, -T / 2)], [0.098, 0.084], 8)))
        V.append(P), N.append(Q), K.append(np.tile([255.0, 255.0, 128 + 8 * round(12 * (r.random() - 0.5)), 255.0], (len(P), 1)))
    V = np.concatenate(V)
    return flora.Leafage(V, np.arange(len(V)), np.concatenate(N), np.concatenate(K))


def garden():
    """The walled garden, round its own centre; the gate is in the -x wall (the cardo side). Coped
    walls, an arched gate with its leaves open, four beds edged in box, gravel walks, a pergola
    with a vine over a pool, urns and a bench. Herbs and flowers by day; lit mushrooms after hours. What grows is the boards'; the site's
    is districts/south_garden.py (parts.SKIN is export_site.py's)."""
    m = tkit.Model('garden')
    W, D, H, T = 20.0, 19.0, 2.7, 0.5
    hx, hz = W / 2, D / 2
    gate_o = {'u': D / 2, 'w': 3.6, 'y0': 0, 'y1': 1.9, 'arch': True}
    F = {'left': place(0, 0, 0, 270) @ shift(-D / 2, 0, W / 2), 'right': place(0, 0, 0, 90) @ shift(-D / 2, 0, W / 2), 'front': shift(-W / 2, 0, D / 2), 'back': place(0, 0, 0, 180) @ shift(-W / 2, 0, D / 2)}
    for name, G in F.items():
        ln = D if name in ('left', 'right') else W
        u0, l2 = (T, ln - 2 * T) if name in ('left', 'right') else (0, ln)
        # the gate's wall stands taller over the arch
        for a, b, top, ops in ((u0, D / 2 - 2.7, H, []), (D / 2 - 2.7, D / 2 + 2.7, 4.6, [gate_o]), (D / 2 + 2.7, u0 + l2, H, [])) if name == 'left' else ((u0, u0 + l2, H, []),):
            m.add('stone-plaster', geo(parts.wall(b - a, 0.3, top, T, ops, u0=a)).xf(G))
            if top > H:
                continue
            m.add('stone-tile', geo(prism([(-T - 0.1, H), (0.1, H), (0.1, H + 0.08), (-T / 2, H + 0.26), (-T - 0.1, H + 0.08)], a - 0.05, b + 0.05, 'x')).xf(G))      # the coping, which stops at the gate
            if parts.SKIN:                                          # and what it is made of: cover tiles down both slopes, a roll along the ridge
                n = round((b - a + 0.1) / 1.8)
                step = (b - a + 0.1) / n
                m.add('stone-tile', tkit.scatter(coping(T, H), [G @ shift(a - 0.05 + step * (i + 0.5), 0, 0) @ np.diag([step / 1.8, 1.0, 1.0, 1.0]) for i in range(n)]))
        m.add('stone-tufa', geo(parts.wall(l2, -0.1, 0.3, T + 0.1, [dict(gate_o, arch=False, y1=9)] if name == 'left' else [], u0=u0)).xf(G @ shift(0, 0, 0.05)))
    GL = F['left']
    over = [prism([(D / 2 - 2.9, 4.6), (D / 2 + 2.9, 4.6), (D / 2, 5.5)], -T - 0.05, 0.05, 'z', 0.02)]
    m.add('stone-plaster', geo(join(*over)).xf(GL))
    parts.arch_dress(m, GL, gate_o, depth=T, thick=0.34)
    m.add('stone-tile', geo(join(*[block(D / 2 - 3.05, D / 2 + 3.05, 4.58, 4.7, -T - 0.12, 0.12, bevel=0.02)])).xf(GL))
    for s in (-1, 1):                                                 # the leaves, open inward
        leaf = tkit.planks(0, 1.78, 0.05, 2.7, 0, thick=0.06, count=5)
        leaf = join(leaf, block(0.03, 1.75, 0.5, 0.62, 0.03, 0.06, bevel=0.006), block(0.03, 1.75, 2.1, 2.22, 0.03, 0.06, bevel=0.006))
        if s > 0:
            tkit.mirror(leaf, 'x')
        turn(leaf, 'y', -s * 82)
        move(leaf, D / 2 - s * 1.8, 0, -T - 0.04)
        m.add('stone-timber', geo(leaf).xf(GL))
    # walks: a cross of gravel and a walk round, edged with stone
    m.add('stone-paving-inset', tkit.dice(block(-hx + T, hx - T, -0.05, 0.02, -hz + T, hz - T, bevel=0), 3.0))
    bx, bz = 3.1, 2.7                                                 # the beds stand back from the pool: a way round it
    beds = [(-hx + 1.6, -bx, -hz + 1.6, -bz), (bx, hx - 1.6, -hz + 1.6, -bz), (-hx + 1.6, -bx, bz, hz - 1.6), (bx, hx - 1.6, bz, hz - 1.6)]
    for k, (x0, x1, z0, z1) in enumerate(beds):
        m.add('stone-earth', block(x0 + 0.2, x1 - 0.2, 0, 0.2, z0 + 0.2, z1 - 0.2, bevel=0.02))
        m.add('stone-travertine', tkit.ring_moulding([(0, 0), (0.12, 0), (0.12, 0.14), (0.06, 0.18), (0, 0.18)], x0, x1, z0, z1))
        for hb in () if parts.SKIN else ((x0 + 0.22, x1 - 0.22, z0 + 0.22, z0 + 0.52), (x0 + 0.22, x1 - 0.22, z1 - 0.52, z1 - 0.22), (x0 + 0.22, x0 + 0.52, z0 + 0.52, z1 - 0.52), (x1 - 0.52, x1 - 0.22, z0 + 0.52, z1 - 0.52)):
            m.add('stone-leaf-box', flora.hedge(hb[0], hb[1], hb[2], hb[3], 0.55, (k, hb)))
        for reg in () if parts.SKIN else ('day', 'night'):
            for mat, shape in flora.flower_bed(x0 + 0.5, x1 - 0.5, z0 + 0.5, z1 - 0.5, k, reg):
                m.add(mat, shape, reg)
        if k in (0, 3):
            m.light(((x0 + x1) / 2, 1.2, (z0 + z1) / 2), 'lit-cyan', 150.0, 0.5, 'night')
        else:
            m.light(((x0 + x1) / 2, 1.2, (z0 + z1) / 2), 'lit-magenta', 110.0, 0.5, 'night')
    # the pool and the pergola over it
    m.add('stone-marble', tkit.ring_moulding([(0, 0), (0.3, 0), (0.3, 0.36), (0.22, 0.42), (0, 0.42), (-0.12, 0.3), (-0.12, 0)], -1.5, 1.5, -1.0, 1.0))
    m.add('lit-water', block(-1.5, 1.5, 0.0, 0.3, -1.0, 1.0, bevel=0))
    px, pz = bx + 0.3, bz + 0.3                                       # its posts at the beds' corners, out of the way
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * px, sz * pz
            c = tkit.column(2.6, 0.13, 0, 'tuscan')
            m.add('stone-travertine', merge([geo(v) for v in c.values()]).at(x, 0, z))
    beams = [block(-px - 0.4, px + 0.4, 2.6, 2.76, sz * pz - 0.07, sz * pz + 0.07, bevel=0.012) for sz in (-1, 1)]
    beams += [block(x - 0.05, x + 0.05, 2.76, 2.88, -pz - 0.5, pz + 0.5, bevel=0.01) for x in [-px - 0.2 + (2 * px + 0.4) * i / (4 if web() else 9) for i in range(5 if web() else 10)]]
    m.add('stone-timber', join(*beams))
    for k, (sx, sz) in enumerate(() if parts.SKIN else ((-1, -1), (1, 1), (1, -1))):
        path = [(sx * px + 0.14 * math.sin(t * 9), 0.1 + 2.7 * t, sz * pz + 0.14 * math.cos(t * 9)) for t in [i / 8 for i in range(9)]] + [(sx * 1.4, 2.95, sz * 1.0), (0, 3.0, sz * 0.2)]
        stem, leaves = flora.vine(path, k, 26)
        m.add('stone-bark', stem)
        m.add('stone-leaf-olive', leaves)
    if not parts.SKIN:
        m.add('stone-fruit-plum', [ball(0.045, (-1.6 + 0.2 * (i % 5) + 0.9 * (i // 10), 2.5 - 0.06 * (i % 4), 0.1 - pz + 0.05 * (i % 3)), 1) for i in range(6 if web() else 20)], 'day')
    m.add('lit-wisp', [ball(0.05, (-2.2 + 0.5 * i, 2.5 - 0.1 * (i % 3), pz - 0.3 * (i % 2)), 1) for i in range(10)], 'night')
    m.light((0, 2.2, 0), 'lit-wisp', 90.0, 0.3, 'night')
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        urn = lathe([(0, 0), (0.2, 0), (0.22, 0.08), (0.1, 0.16), (0.1, 0.3), (0.3, 0.55), (0.34, 0.8), (0.26, 0.92), (0.3, 0.98), (0.24, 0.98), (0.2, 0.9), (0, 0.9)], 8 if web() else 16)
        m.add('stone-clay', move(urn, sx * (hx - 1.0), 0.02, sz * (hz - 1.0)))
        if not parts.SKIN:
            m.add('stone-leaf-box', move(flora.bush(0.4, (sx, sz)), sx * (hx - 1.0), 0.95, sz * (hz - 1.0)))
    m.take(props.bench(), place(hx - 1.0, 0, 0, 270))
    m.anchor('gardener', -0.6, 0, 2.9, 200)
    m.anchor('wall', -hx + T / 2 - 0.02, H + 0.26, 5.0, 240)
    m.anchor('gate', -hx - 1.5, 0, 0, 90)
    return m


def shrine():
    """The shrine of the ancestors, front toward +z: a podium with steps between cheek walls, four
    columns, a cella with bronze doors, a pediment, a tiled roof; an altar before it. All of that
    is shell. By day a row of ancestors' herms stands beside it."""
    m = tkit.Model('shrine')
    W, D, PH = 9.4, 13.0, 1.7
    hx, hz = W / 2, D / 2
    m.add('stone-travertine', block(-hx, hx, -0.1, PH, -hz, hz - 2.6, bevel=0.02))
    m.add('stone-marble', tkit.ring_moulding([(0, -0.1), (0.2, -0.1), (0.2, 0.20), (0.17, 0.25), (0.11, 0.28), (0.09, 0.34), (0.045, 0.38), (0.035, 0.42), (0, 0.42)], -hx, hx, -hz, hz - 2.6))
    m.add('stone-marble', tkit.ring_moulding([(0, PH - 0.32), (0.035, PH - 0.32), (0.045, PH - 0.27), (0.12, PH - 0.20), (0.14, PH - 0.16), (0.18, PH - 0.15), (0.18, PH), (0, PH)], -hx, hx, -hz, hz - 2.6))
    m.add('stone-marble', tkit.steps(W - 2.4, 0.37, PH / 7, 7, (0, 0, hz)))
    for s in (-1, 1):
        m.add('stone-travertine', block(s * hx - (1.2 if s > 0 else 0), s * hx + (1.2 if s < 0 else 0), -0.1, PH, hz - 2.6, hz, bevel=0.02))
        m.add('stone-marble', block(s * (hx - 0.6) - 0.68, s * (hx - 0.6) + 0.68, PH, PH + 0.14, hz - 2.7, hz + 0.08, bevel=0.03))
    ch, cr = 5.4, 0.36
    col = tkit.column(ch, cr, 20, 'corinth')
    cg = merge([geo(v) for v in col.values()])
    xs = [-hx + 0.75 + (W - 1.5) * i / 3 for i in range(4)]
    m.add('stone-marble', scatter(cg, [place(x, PH, hz - 3.3) for x in xs] + [place(s * (hx - 0.75), PH, hz - 6.0) for s in (-1, 1)]))
    # cella
    cz1 = hz - 6.6
    o = {'u': W / 2 - 0.8, 'w': 2.2, 'y0': PH, 'y1': PH + 3.7}
    m.add('stone-plaster', geo(parts.wall(W - 1.6, PH, PH + ch, 0.5, [o])).xf(shift(-hx + 0.8, 0, cz1)))
    for yaw, ln, dist, thick in ((90, cz1 + hz - 0.78, hx - 0.8, 0.2), (270, cz1 + hz - 0.78, hx - 0.8, 0.2), (180, W - 1.6, hz - 0.78, 0.12)):
        zc = (cz1 - hz + 0.78) / 2
        G = place(0, 0, zc if yaw != 180 else 0, yaw) @ shift(-ln / 2, 0, dist)
        m.add('stone-lead', geo(parts.wall(ln, PH, PH + ch, thick, [])).xf(G))      # what shows in the joints of the blocks before it (polish/library.py, dressed())
    m.add('stone-dark', block(-hx + 1.0, hx - 1.0, PH, PH + ch, -hz + 0.9, cz1 - 0.5, bevel=0))
    sub = tkit.Model('sd')
    parts.door(sub, np.eye(4), 0, 2.2, 3.7, mat='stone-bronze', frame='stone-marble', ajar=12)
    m.take(sub, place(0, PH, cz1))
    # entablature and pediment
    ey = PH + ch
    prof = [(0, ey), (0.05, ey), (0.05, ey + 0.4), (0.1, ey + 0.46), (0.02, ey + 0.5), (0.02, ey + 0.95), (0.12, ey + 1.0), (0.3, ey + 1.1), (0.3, ey + 1.24), (0.38, ey + 1.32), (0.38, ey + 1.4), (-0.5, ey + 1.4), (-0.5, ey)]
    m.add('stone-marble', tkit.ring_moulding(prof, -hx + 0.3, hx - 0.3, -hz + 0.3, hz - 2.85))
    if not web():
        dent = geo(block(-0.05, 0.05, 0, 0.12, 0, 0.1, bevel=0))
        m.add('stone-marble', scatter(dent, [place(-hx + 0.4 + (W - 0.8) * i / 40, ey + 0.98, hz - 2.84) for i in range(41)]
                                         + [place(-hx + 0.4 + (W - 0.8) * i / 40, ey + 0.98, -hz + 0.29, 180) for i in range(41)] + [place(s * (hx - 0.29), ey + 0.98, hz - 2.95 - (D - 3.35) * i / 45, 90 * s) for s in (-1, 1) for i in range(46)]))
    rise = 2.1
    py = ey + 1.4
    zf = hz - 2.85
    m.add('stone-plaster', prism([(-hx + 0.05, py), (hx - 0.05, py), (0, py + rise + 0.12)], zf - 0.3, zf - 0.1, 'z'))
    m.add('stone-marble', prism([(-hx + 0.05, py), (hx - 0.05, py), (0, py + rise + 0.12)], -hz + 0.045, -hz + 0.6, 'z'))      # the back gable's field, three fingers inside its mouldings: any deeper and what overhangs it was a black slot
    slope = math.degrees(math.atan2(rise, hx + 0.1))
    for zz in (zf, -hz + 0.3):
        for s in (-1, 1):
            L = math.hypot(hx + 0.1, rise) + 0.2
            rk = prism([(0, 0), (L, 0), (L, 0.34), (0, 0.34)], zz - 0.4 if zz > 0 else zz - 0.3, zz + 0.3 if zz > 0 else zz + 0.4, 'z')
            turn(rk, 'z', slope, (0, 0, 0))
            move(rk, -hx - 0.1, py - 0.06, 0)
            if s > 0:
                tkit.mirror(rk, 'x')
            m.add('stone-marble', rk)
    sub = tkit.Model('sr')
    parts.roof_tile(sub, -hx + 0.3, hx - 0.3, -hz + 0.6, zf - 0.85, py + 0.26, pitch=slope, style='gable_z', over=0.25, layer='shell', seed='shrine', antefix=True)
    m.take(sub)
    wreath = lathe([(0.5, -0.07), (0.66, -0.07), (0.7, 0), (0.66, 0.07), (0.5, 0.07), (0.46, 0)], 20)
    turn(wreath, 'x', 90)
    m.add('stone-bronze', move(wreath, 0, py + 0.8, zf - 0.08))
    m.add('stone-marble', [block(x - 0.3, x + 0.3, yy, yy + 0.4, zf - 0.3, zf + 0.25, bevel=0.03) for x, yy in ((0, py + rise + 0.1), (-hx, py + 0.2), (hx, py + 0.2))])
    # the altar
    az = hz + 3.4
    m.add('stone-marble', join(block(-0.9, 0.9, 0, 0.18, az - 0.6, az + 0.6, bevel=0.02), block(-0.7, 0.7, 0.18, 1.05, az - 0.42, az + 0.42, bevel=0.02), block(-0.86, 0.86, 1.05, 1.2, az - 0.56, az + 0.56, bevel=0.03)))
    for s in (-1, 1):
        sc = lathe([(0, -0.56), (0.12, -0.56), (0.12, 0.56), (0, 0.56)], 10)
        turn(sc, 'x', 90)
        m.add('stone-marble', move(sc, s * 0.74, 1.3, az))
    m.add('stone-bronze', move(lathe([(0, 0), (0.1, 0), (0.24, 0.1), (0.26, 0.14), (0, 0.14)], 12), 0, 1.2, az))
    m.add('lit-blaze', props.flames(0.15, 0.36, 5, 'altar').xf(tkit.shift(0, 1.3, az)))
    m.add('lit-blaze', props.smoke(3.8, 1.3).xf(tkit.shift(0, 1.46, az)))
    m.light((0, 1.9, az), 'lit-ember', 120.0, 0.2, 'night')
    # the ancestors, by day, on a long plinth along the podium's side (the cardo's side, as the town places it)
    bx = hx + 2.2
    m.add('stone-travertine', block(bx - 0.5, bx + 0.5, 0, 0.3, -2.0, 6.0, bevel=0.03))
    for k in range(6):
        m.take(props.bust(k), place(bx, 0.3, -1.4 + 1.36 * k, 90), 'day')
        m.add('stone-marble', block(bx - 0.3, bx + 0.3, 0.3, 0.36, -1.7 + 1.36 * k, -1.1 + 1.36 * k, bevel=0.01), 'night')    # the empty places after hours
    m.anchor('keeper', 1.7, 0, az + 0.3, 250)
    m.anchor('tree', hx + 3.5, 0, hz + 1.0, 0)
    return m


def schola_porch(w, d, ground):
    """What the schola adds to a house (its own frame, front toward +z, the house's front at
    z = d/2): a porch of six columns on a low stylobate carrying a beam. The lean-to roof is tiled
    by day and slated after hours, when a round tower with a candle-snuffer roof stands at the
    corner and a lantern hangs over the door."""
    m = tkit.Model('schola-porch')
    hx, zf = w / 2, d / 2
    pd = 3.4
    m.add('stone-travertine', block(-hx, hx, -0.1, 0.36, zf, zf + pd + 0.3, bevel=0.02))
    m.add('stone-marble', tkit.steps(w, 0.34, 0.12, 2, (0, 0, zf + pd + 0.3 + 0.68)))
    ch = ground - 0.36 - 0.5
    col = tkit.column(ch, 0.26, 16, 'tuscan')
    cg = merge([geo(v) for v in col.values()])
    xs = [-hx + 0.6 + (w - 1.2) * i / 5 for i in range(6)]
    m.add('stone-marble', scatter(cg, [place(x, 0.36, zf + pd - 0.2) for x in xs]))
    top = 0.36 + ch
    m.add('stone-marble', join(block(-hx, hx, top, top + 0.5, zf + pd - 0.55, zf + pd + 0.15, bevel=0.03), block(-hx - 0.06, hx + 0.06, top + 0.5, top + 0.62, zf + pd - 0.62, zf + pd + 0.26, bevel=0.03)))
    m.add('stone-timber', [block(x - 0.08, x + 0.08, top + 0.1, top + 0.34, zf, zf + pd - 0.5, bevel=0.01) for x in [-hx + 0.6 + (w - 1.2) * i / 10 for i in range(11)]])
    for layer, fn in (('day', parts.roof_tile), ('night', parts.roof_slate)):
        sub = tkit.Model('lean')
        if layer == 'day':
            parts.roof_tile(sub, -hx, hx, zf - 0.2, zf + pd + 0.2, top + 0.62, pitch=14, style='lean', over=0.25, layer=layer, seed='porch')
        else:
            parts.roof_slate(sub, -hx, hx, zf + 0.3, zf + pd + 0.2, top + 0.62, pitch=20, style='lean', over=0.25, layer=layer, seed='porch')
        m.take(sub)
    # lecterns and a rack of scrolls under the porch
    for x in (-hx + 2.2, hx - 2.2):
        lect = join(block(x - 0.06, x + 0.06, 0.36, 1.4, zf + 1.0, zf + 1.12, bevel=0.01), block(x - 0.3, x + 0.3, 0.36, 0.42, zf + 0.8, zf + 1.3, bevel=0.01))
        top_ = block(x - 0.35, x + 0.35, 0, 0.04, -0.25, 0.25, bevel=0.006)
        turn(top_, 'x', 28)
        m.add('stone-timber', join(lect, move(top_, 0, 1.42, zf + 1.06)))
        sc = lathe([(0, -0.28), (0.035, -0.28), (0.035, 0.28), (0, 0.28)], 8)
        turn(sc, 'z', 90)
        turn(sc, 'x', 28)
        m.add('stone-cloth-cream', move(sc, x, 1.5, zf + 1.02))
    rack = [block(hx - 5.0, hx - 3.4, 0.36 + 0.5 * k, 0.4 + 0.5 * k, zf + 0.05, zf + 0.4, bevel=0.006) for k in range(1, 5)] + [block(xx - 0.03, xx + 0.03, 0.36, 2.5, zf + 0.05, zf + 0.4, bevel=0.006) for xx in (hx - 5.0, hx - 3.4)]
    m.add('stone-timber-dark', join(*rack))
    scrolls = []
    rr = tkit.rng('scrolls')
    for k in range(1, 4):
        for i in range(3 if web() else 8):
            s = lathe([(0, -0.16), (0.04, -0.16), (0.04, 0.16), (0, 0.16)], 6)
            turn(s, 'x', 90)
            scrolls.append(move(s, hx - 4.85 + 0.19 * i, 0.45 + 0.5 * k + 0.08 * (rr.random() > 0.6), zf + 0.22))
    m.add('stone-cloth-cream', scrolls)
    parts.lantern(m, place(0, top - 0.05, zf + pd * 0.5), 'night', 90.0)
    m.add('stone-iron', tube([(0, top + 0.2, zf + pd * 0.5), (0, top - 0.05, zf + pd * 0.5)], 0.008, 4), 'night')
    # the tower: round, three storeys, at the porch's left-hand corner as you face it
    tx, tz, tr = -hx - 0.3, zf - 2.2, 2.3
    th = ground + 7.4
    seg = 10 if web() else 20
    m.add('stone-tufa', move(lathe([(0, 0), (tr + 0.15, 0), (tr + 0.15, 0.6), (tr, 0.75), (tr, ground + 0.2), (0, ground + 0.2)], seg), tx, 0, tz), 'night')
    m.add('stone-infill', move(lathe([(0, ground + 0.2), (tr + 0.12, ground + 0.2), (tr + 0.12, th), (0, th)], seg), tx, 0, tz), 'night')
    tim = [move(lathe([(tr + 0.1, yy), (tr + 0.2, yy), (tr + 0.2, yy + 0.22), (tr + 0.1, yy + 0.22)], seg), tx, 0, tz) for yy in (ground + 0.2, ground + 3.6, th - 0.24)]
    for k in range(10):
        a = TAU * k / 10
        tim.append(move(block(-0.09, 0.09, ground + 0.3, th, tr + 0.06, tr + 0.18, bevel=0.01), 0, 0, 0))
        turn(tim[-1], 'y', math.degrees(a))
        move(tim[-1], tx, 0, tz)
    m.add('stone-timber', tim, 'night')
    for k, (a, yy) in enumerate(((20, ground + 1.3), (110, ground + 1.3), (20, ground + 4.8), (110, ground + 4.8), (200, ground + 4.8))):
        G = place(tx, 0, tz, a) @ shift(0, 0, tr + 0.13)
        parts.window_casement(m, G, {'u': 0.0, 'w': 0.8, 'y0': yy, 'y1': yy + 1.3}, seed=('tower', k), lit=True)
    cone_r = tr + 0.6
    roof = lathe([(0, th - 0.1), (cone_r, th - 0.1), (cone_r, th), (cone_r * 0.7, th + 1.6), (cone_r * 0.28, th + 4.2), (0.04, th + 6.6), (0, th + 6.6)], seg)
    m.add('stone-slate', move(roof, tx, 0, tz), 'night')
    if not web():                                                     # slate courses round the cone
        for j in range(12):
            t = j / 12
            rr_ = cone_r * (1 - t) ** 1.25 + 0.05
            yy = th + 0.05 + 6.2 * (1 - (1 - t) ** 0.8) * 1.0
            m.add('stone-slate', move(lathe([(rr_ * 0.98, yy), (rr_ * 1.04, yy - 0.02), (rr_ * 1.04, yy + 0.05), (rr_ * 0.95, yy + 0.12)], seg), tx, 0, tz), 'night')
    m.add('stone-bronze', move(join(tube([(0, th + 6.5, 0), (0, th + 7.6, 0)], 0.03, 5), ball(0.12, (0, th + 7.1, 0), 1)), tx, 0, tz), 'night')
    m.add('lit-wisp', move(ball(0.16, (0, th + 7.7, 0), 2), tx, 0, tz), 'night')
    m.light((tx, th + 7.7, tz), 'lit-wisp', 250.0, 0.2, 'night')
    m.anchor('speaker', 1.2, 0.36 + 0.24, zf + pd + 0.9, 20)
    for k, (x, z, yaw) in enumerate(((4.2, 3.4, 215), (5.6, 2.6, 235), (6.3, 3.5, 240), (2.6, 4.2, 190))):
        m.anchor('listener%d' % k, x, 0, zf + pd + z, yaw)
    return m


def dovecote():
    """The dovecote that is the town's post, front toward +z: a square tower with rows of nest
    holes on ledges, a counter under an arch with a rack of pigeonholes for letters. A pyramid of
    tile by day; after hours a slate spire with an open lantern, and some of the holes lit."""
    m = tkit.Model('dovecote')
    W, H, T = 6.2, 9.6, 0.5
    hx = W / 2
    o = {'u': W / 2, 'w': 2.6, 'y0': 0.0, 'y1': 1.7, 'arch': True}
    for name, G, ln in [('front', shift(-hx, 0, hx), W), ('right', place(0, 0, 0, 90) @ shift(-hx, 0, hx), W), ('back', place(0, 0, 0, 180) @ shift(-hx, 0, hx), W), ('left', place(0, 0, 0, 270) @ shift(-hx, 0, hx), W)]:
        u0, l2 = (0, ln) if name in ('front', 'back') else (T, ln - 2 * T)
        m.add('stone-plaster', geo(parts.wall(l2, 0.35, H, T, [o] if name == 'front' else [], u0=u0)).xf(G))
        m.add('stone-dado', geo(parts.wall(l2, 0.35, 1.3, 0.02, [dict(o, arch=False, y1=9)] if name == 'front' else [], u0=u0)).xf(G @ shift(0, 0, 0.018)))
        rows = 3 if web() else 5
        cols = 3 if web() else 5
        rr = tkit.rng(('holes', name))
        for j in range(rows):
            yy = 4.4 + 0.95 * j
            m.add('stone-travertine', geo(block(0.4, ln - 0.4, yy - 0.08, yy, 0, 0.3, bevel=0.015)).xf(G))
            for i in range(cols):
                u = ln * (i + 0.5) / cols + (0.25 if j % 2 else -0.0)
                if u > ln - 0.6:
                    continue
                hole = prism(tkit.arch_outline(0.34, 0.2, 6), -0.25, 0.012, 'z')
                lit = rr.random() < 0.3
                m.add('stone-dark', geo(move(hole.copy(), u, yy, 0)).xf(G), 'day')
                m.add('lit-violet' if lit else 'stone-dark', geo(move(hole, u, yy, 0)).xf(G), 'night')
                if not web():
                    m.add('stone-brick', geo(join(*[move(v, u, yy, 0) for v in tkit.voussoirs(0.34, 0.2, 0.05, thick=0.07, n=5, proud=0.03, key=1.0, gap=0.004, bevel=0)])).xf(G))
    F0 = shift(-hx, 0, hx)
    parts.arch_dress(m, F0, o, depth=T)
    parts.dark_room(m, F0, o, depth=2.2)
    parts.plinth(m, -hx, hx, -hx, hx, 0.4)
    parts.string_course(m, -hx, hx, -hx, hx, 3.7)
    # the counter and the rack of pigeonholes behind it
    m.add('stone-timber', geo(join(block(o['u'] - 1.25, o['u'] + 1.25, 0.95, 1.03, -0.5, 0.25, bevel=0.012), block(o['u'] - 1.2, o['u'] + 1.2, 0, 0.95, -0.42, -0.34, bevel=0))).xf(F0))
    rack = [block(o['u'] - 1.2, o['u'] + 1.2, 1.2 + 0.3 * k, 1.23 + 0.3 * k, -2.1, -1.8, bevel=0) for k in range(6)] + [block(o['u'] - 1.2 + 0.3 * i - 0.012, o['u'] - 1.2 + 0.3 * i + 0.012, 1.2, 2.73, -2.1, -1.8, bevel=0) for i in range(9)]
    m.add('stone-timber', geo(join(*rack)).xf(F0))
    rr = tkit.rng('letters')
    letters = []
    for k in range(5):
        for i in range(8):
            if rr.random() < 0.6:
                s = lathe([(0, -0.12), (0.035, -0.12), (0.035, 0.12), (0, 0.12)], 6)
                turn(s, 'x', 90)
                letters.append(move(s, o['u'] - 1.05 + 0.3 * i, 1.29 + 0.3 * k, -1.9))
    m.add('stone-cloth-cream', geo(join(*letters)).xf(F0))
    m.add('stone-bronze', geo(join(tube([(0, 0.032, 0), (0.10, 0.030, 0), (0.13, 0.034, 0)], [0.030, 0.036, 0.040], 8), tube([(0, 0.034, 0), (-0.09, 0.045, 0)], [0.010, 0.012], 5))).xf(F0 @ shift(o['u'] + 0.9, 1.03, -0.1)))   # the seed scoop
    parts.cornice(m, -hx, hx, -hx, hx, H - 0.05, 'day')
    parts.roof_tile(m, -hx, hx, -hx, hx, H + 0.36, pitch=30, style='hip', over=0.5, seed='dove')
    m.add('stone-bronze', move(join(tube([(0, 0, 0), (0, 1.0, 0)], 0.03, 5), ball(0.14, (0, 0.5, 0), 1)), 0, H + 0.36 + (hx + 0.5) * math.tan(30 * RAD), 0), 'day')
    # after hours: timber cap, spire, lantern
    parts.timber_frame(m, F0, W, H - 1.3, H, [0.1, W / 3, 2 * W / 3, W - 0.1], layer='night')
    m.add('stone-timber', tkit.ring_moulding([(0, H), (0.3, H), (0.36, H + 0.12), (0.36, H + 0.26), (0, H + 0.26)], -hx, hx, -hx, hx), 'night')
    sp = lathe([(0, H + 0.2), (hx + 0.55, H + 0.2), (hx + 0.5, H + 0.4), (hx * 0.62, H + 2.6), (hx * 0.3, H + 5.6), (0.9, H + 6.6), (0, H + 6.6)], 4)
    turn(sp, 'y', 45)
    bmesh.ops.scale(sp, vec=(1.41, 1, 1.41), verts=sp.verts)
    m.add('stone-slate', sp, 'night')
    if parts.SKIN:                                                  # slated in courses, as the houses are
        proto = geo(prism([(0.0, 0.0), (0.045, 0.0), (0.014, 1.0), (0.0, 1.0)], -0.5, 0.5, 'x'))
        rr, laid = tkit.rng('spire'), []
        for r0, y0, r1, y1 in ((hx + 0.52, H + 0.36, hx * 0.62, H + 2.6), (hx * 0.62, H + 2.6, hx * 0.3, H + 5.6), (0.93, H + 8.13, 0.36, H + 9.4), (0.36, H + 9.4, 0.05, H + 10.75)):
            L = math.hypot(r0 - r1, y1 - y0)
            rows = max(2, round(L / 0.42))
            for yaw in (0, 90, 180, 270):
                P = place(0, y0, 0, yaw) @ shift(0, 0, r0) @ tkit.rot('x', -math.degrees(math.atan2(r0 - r1, y1 - y0)))
                for j in range(rows):
                    half = r0 + (r1 - r0) * j / rows + 0.03
                    n = max(1, round(2 * half / 0.78))
                    cuts = [0.0] + sorted(min(0.97, max(0.03, (i + (0.5 if j % 2 else 0.12) + 0.25 * (rr.random() - 0.5)) / n)) for i in range(n)) + [1.0]
                    for a, b in zip(cuts, cuts[1:]):
                        if (b - a) * 2 * half > 0.05:
                            laid.append(P @ shift(-half + (a + b) * half, L * j / rows - 0.02, 0.004 * rr.random()) @ np.diag([(b - a) * 2 * half - 0.012, L / rows * 1.12, 1.0, 1.0]))
        m.add('stone-slate', tkit.scatter(proto, laid), 'night')
    sub = tkit.Model('spire')
    m.add('stone-timber', [block(sx * 0.7 - 0.08, sx * 0.7 + 0.08, H + 6.4, H + 8.0, sz * 0.7 - 0.08, sz * 0.7 + 0.08, bevel=0.012) for sx in (-1, 1) for sz in (-1, 1)], 'night')
    cap = lathe([(0, H + 8.0), (1.35, H + 8.0), (1.3, H + 8.15), (0.5, H + 9.4), (0.04, H + 10.8), (0, H + 10.8)], 4)
    turn(cap, 'y', 45)
    m.add('stone-slate', cap, 'night')
    m.add('lit-violet', ball(0.34, (0, H + 7.2, 0), 2), 'night')
    m.light((0, H + 7.2, 0), 'lit-violet', 500.0, 0.3, 'night')
    parts.bracket_lantern(m, F0, 0.7, 3.2, 'night', watts=80.0)
    m.take(props.hanging_sign('scroll'), F0 @ place(W - 0.5, 3.4, 0.0, 0), 'shell')
    for k in range(9):
        j, i = k % 3, k // 3
        m.anchor('perch%d' % k, -hx + 1.0 + 1.9 * i + 0.3 * j, 4.4 + 0.95 * j, hx + 0.16, 0)
    for k in range(7):
        a = TAU * k / 7
        m.anchor('roof%d' % k, 2.2 * math.sin(a), H + 1.6 + 0.3 * (k % 2), 2.2 * math.cos(a), math.degrees(a))
    m.anchor('keeper', 2.4, 0, hx + 1.4, 300)
    m.anchor('counter', 0, 1.03, hx - 0.1, 0)
    return m
