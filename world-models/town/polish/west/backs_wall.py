# The taverns' long back wall and what leans on it: three back doors, each shut, with its step and its lamp; clay pipes; climbers; herbs drying; a line of
# aprons; a ladder, a bench, a broom; the woodpile under its lean-to; the empty jars. The wall's face is at x = -38.62, its kerb stands 0.10 out of it to
# 0.40 high, and small windows are let in every 5.29 m from z = 42.99, their sills at 2.4. Nothing a visitor could walk into stands 0.45 m out.
import math

import numpy as np

import flora
import tkit
from polish import fronts, market, square, trades, walls
from polish.west import backs_kit as kit
from polish.west.backs_kit import DARK, GREY, IRON, RED, ROPE, STRAW, WORN, bar, curve, lay, near, once, poles, size
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, scatter, shift, tube, turn

FACE = -38.62
DOORS = [(50.15, 'stone-paint-green', 1, 143.0), (61.3, WORN, -1, 143.0), (72.2, RED, 1, 0.0)]      # its middle, its boards, which side its hinges are, its lamp's watts


def on(z, y=0.0, out=0.0):
    """A 4x4 on the wall: x runs along it toward +z, y up, z out of it."""
    return place(FACE - out, y, z, 270)


# -- the woodpile

def billet(kind, long=0.84, r=0.098):
    """Firewood about its own length, z from -long / 2: (wood, bark). kind 0 is a round, 1 split in half, 2 a quarter."""
    rr = tkit.rng(('billet', kind))
    turn_, n = (TAU, math.pi, 0.56 * math.pi)[kind], (7, 5, 4)[kind]
    q = r * (0.84, 1.0, 1.28)[kind]
    arc = [(q * near(rr, 0.94, 1.07) * math.cos(turn_ * i / (n - 1 if kind else n)), q * near(rr, 0.94, 1.07) * math.sin(turn_ * i / (n - 1 if kind else n))) for i in range(n)]
    mid = np.mean(arc + ([(0, 0)] if kind else []), axis=0)
    arc = [(x - mid[0], y - mid[1]) for x, y in arc]
    core = [(-mid[0], -mid[1])] if kind else []
    wood = loft([[(x * 0.97, y * 0.97, z) for x, y in arc + core] for z in (-long / 2, long / 2)])
    ring = arc + (arc[:1] if kind == 0 else [])
    skin = tkit.Geo(*kit.skin([[(x * 1.03, y * 1.03, z) for z in (-long / 2 + 0.008, long / 2 - 0.008)] for x, y in ring]))
    A = skin.V[skin.L.reshape(-1, 4)]
    if float((np.cross(A[:, 1] - A[:, 0], A[:, 3] - A[:, 0])[:, :2] * A.mean(axis=1)[:, :2]).sum()) < 0:
        skin = tkit.Geo(skin.V, skin.L.reshape(-1, 4)[:, ::-1].ravel(), skin.C)
    return geo(wood), skin


def billets(m, laid):
    """laid: [(kind, 4x4, its wood)]."""
    for kind in range(3):
        if 'w-billet-%d' % kind not in square._made:
            square._made['w-billet-%d' % kind], square._made['w-bark-%d' % kind] = billet(kind)
        Ms = kit.gathered([M for k, M, _ in laid if k == kind], 9)
        for mat, some in ((WORN, Ms[::3]), ('stone-bread', [M for i, M in enumerate(Ms) if i % 3])):      # weathered, and freshly split
            if some:
                lay(m, mat, square._made['w-billet-%d' % kind], some)
        if Ms:
            lay(m, 'stone-bark', square._made['w-bark-%d' % kind], Ms)


def axe():
    """An axe, its head about the origin with the edge toward +x and its haft down -y: (iron, haft)."""
    out = []
    for x, h, up, t in ((-0.045, 0.030, 0.0, 0.017), (-0.020, 0.031, 0.0, 0.021), (0.022, 0.030, 0.0, 0.020), (0.050, 0.032, -0.004, 0.011), (0.095, 0.047, -0.012, 0.006), (0.122, 0.060, -0.018, 0.0012)):
        out.append([(x - 0.010 * (abs(v) if x > 0.1 else 0), up + h * v, t * s) for v, s in ((-1, -1), (0, -1.05), (1, -1), (1, 1), (0, 1.05), (-1, 1))])
    haft = [(0.004 * math.sin(6 * t) + 0.018 * t * t, 0.035 - 0.72 * t, 0) for t in np.linspace(0, 1, 5)]
    g = tube(haft, [0.015, 0.014, 0.0135, 0.015, 0.021], 6)
    return geo(loft(out)), geo(g)


def stump():
    """A chopping block: an elm butt with its bark on, flared at the foot, 0.44 m high."""
    ridge = lambda k, a, q, y: (q * (1 + 0.030 * math.sin(4 * a + 1) + 0.040 * math.sin(8.5 * a + 5 * y)), y + (0.008 * math.sin(3 * a) if y > 0.3 else 0))
    return square.creased(square.whirl([(0, -0.03), (0.315, -0.03), (0.285, 0.10), (0.268, 0.425), (0, 0.437)], 17, ridge), 50)


def woodpile(long=3.2, high=5):
    """Split logs stacked against a wall behind z = 0, bark up on the top course, some taken from one end, under a lean-to of shingles; before it a block with
    an axe in it, what it has just split, and its chips."""
    m = tkit.Model('woodpile')
    b = kit.Lay(m, 'woodpile')
    r = b.r
    laid = []
    for j in range(high):
        full = long / 2 - 0.02 - (0.0 if j < 3 else 0.42 * (j - 2) + 0.1 * r.random())      # taken from the near end first
        x = -long / 2 + 0.05 + 0.06 * (j % 2)
        while x < full:
            kind = (1, 2, 1, 2, 0)[int(5 * r.random())]
            step = (0.172, 0.200, 0.178)[kind]
            turned = 360 * r.random() if kind == 0 else (180 if r.random() < 0.55 else 0) + near(r, -30, 30) if j < high - 1 else near(r, -22, 22)
            laid.append((kind, shift(x + step / 2, 0.145 + 0.155 * j + 0.012 * r.random(), 0.56 + near(r, -0.045, 0.06)) @ rot('y', near(r, -2.5, 2.5)) @ rot('z', turned) @ size(near(r, 0.92, 1.06)), GREY if r.random() < 0.28 else WORN))
            x += step
    for k, (x, z, yaw, kind) in enumerate(((0.92, 1.52, 75, 1), (1.02, 1.30, 120, 2), (0.10, 1.32, 15, 2), (0.80, 1.28, 40, 1))):      # just split, where they fell
        laid.append((kind, shift(x, 0.045, z) @ rot('y', yaw) @ rot('z', 200 + 60 * k) @ size(0.92, 0.92, 0.5), WORN))
    billets(m, laid)
    b.build(DARK, [bar((-1.70, 0.045, z), (1.70, 0.045, z), 0.09, 0.08) for z in (0.30, 0.82)])
    # its roof
    for x in (-1.76, 1.76):
        b.build(WORN, [bar((x, -0.05, 1.00), (x, 1.93, 1.00), 0.095, 0.095), bar((x, 1.55, 1.0), (x * 0.80, 1.90, 1.0), 0.05, 0.06), bar((x, 1.60, 0.98), (x, 2.02, 0.55), 0.05, 0.06)])
        lay(m, 'stone-tufa', once('field-stone-0', kit.field_stone, 0), place(x, 0.0, 1.0, 40 * x, (0.34, 0.13, 0.32)))
        b.build(WORN, [bar((x, 2.24, 0.03), (x, 1.90, 1.20), 0.07, 0.085)])
    b.build(WORN, [bar((0, 2.24, 0.03), (0, 1.90, 1.20), 0.07, 0.085), bar((-1.88, 1.955, 1.0), (1.88, 1.955, 1.0), 0.085, 0.08), bar((-1.88, 2.20, 0.045), (1.88, 2.20, 0.045), 0.06, 0.09)])
    pitch = math.degrees(math.atan2(0.34, 1.17))
    R = shift(0, 2.305, 0.0) @ rot('x', pitch)
    m.add(DARK, geo(block(-1.92, 1.92, -0.018, 0.0, 0.0, 1.27, bevel=0)).xf(R))
    kit.shingled(m, (GREY, WORN, GREY, DARK), R, -1.95, 1.95, 1.27, 0.24, 4, 'lean-to', high=0.50)
    lay(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), [R @ shift(x, 0.045, z) @ size(s, 0.13, s * 0.7) for x, z, s in ((-1.4, 1.16, 0.15), (0.5, 1.20, 0.12), (1.5, 0.60, 0.15))])
    # a saw and a coil on the post
    S = shift(-1.70, 1.34, 1.03) @ rot('y', 90) @ rot('z', 84)
    teeth = [(-0.36 + 0.06 * k, -0.035 - 0.014 * (k % 2)) for k in range(13)]
    m.add(IRON, geo(prism(teeth + [(0.36, 0.030), (-0.36, 0.022)], -0.0012, 0.0012, 'z')).xf(S))
    m.add(RED, geo(join(*[prism([(s * 0.345, -0.055), (s * 0.375, -0.050), (s * 0.385, 0.03), (s * 0.375, 0.13), (s * 0.355, 0.13), (s * 0.350, 0.03)], -0.012, 0.012, 'z', 0.004) for s in (-1, 1)], tube([(-0.36, 0.075, 0), (0.36, 0.075, 0)], 0.010, 6))).xf(S))
    # the block and the axe
    C = shift(0.45, 0, 1.70)
    m.add('stone-bark', once('w-stump', stump).xf(C))
    m.add(WORN, geo(square.whirl([(0.250, 0.430), (0.240, 0.445), (0, 0.441)], 17, lambda k, a, q, y: (q * (1 + 0.030 * math.sin(4 * a + 1)), y + 0.008 * math.sin(3 * a) * (q / 0.25)))).xf(C))
    m.add('stone-soot', [geo(prism([(0, -0.0035), (ln, 0), (0, 0.0035)], 0.4395, 0.4445, 'y')).xf(C @ rot('y', a)) for a, ln in ((20, 0.21), (95, 0.15), (170, 0.22), (250, 0.17), (310, 0.20))])
    head, haft = axe()
    A = C @ shift(0.02, 0.437 + 0.066, 0.02) @ rot('y', 35) @ rot('z', -130)
    m.add(IRON, head.xf(A))
    m.add(WORN, haft.xf(A))
    chip = once('w-chip', lambda: prism([(-0.5, -0.22), (0.3, -0.26), (0.5, 0.05), (0.1, 0.24), (-0.42, 0.16)], 0, 0.12, 'y'))
    kit.lots(m, WORN, chip, [C @ rot('y', 360 * r.random()) @ shift(0, 0.002, near(r, 0.30, 0.85)) @ rot('y', 360 * r.random()) @ rot('x', near(r, -10, 24)) @ size(near(r, 0.05, 0.10)) for _ in range(18)])
    b.done()
    return m


# -- the jars

def jars():
    """Empty wine jars by the back doors, in the town's frame: leant on the wall, no two of a potter's side by side, one on its side, one broken where it
    was dropped, and small ones back in their crate."""
    m = tkit.Model('jars')
    b = kit.Lay(m, 'jars')
    jar = once('w-amphora', kit.amphora)
    up = lambda z, out, lean, k, yaw, tip=0.0: shift(FACE - out, -0.04, z) @ rot('z', -lean) @ rot('x', tip) @ rot('y', yaw) @ size(k)
    lay(m, 'stone-clay', jar, [up(68.72, 0.40, 15, 1.10, 20), up(69.49, 0.43, 15, 1.0, 10), up(69.84, 0.42, 16, 1.06, 150, 5), place(-39.66, 0.125, 69.78, 205) @ rot('x', 87) @ size(1.04)])
    lay(m, 'stone-skin', jar, [up(69.12, 0.44, 17, 1.14, 95)])
    snapped = lambda k, a, q, y: (q, min(y, 0.40 + 0.075 * math.sin(2 * a + 0.8) + 0.04 * math.sin(5 * a)) if y > 0.3 else y)
    m.add('stone-clay', square.creased(square.whirl([(0, 0.0), (0.08, 0.03), (0.20, 0.16), (0.238, 0.32), (0.236, 0.50), (0.212, 0.50), (0.215, 0.30), (0.10, 0.06), (0, 0.04)], 17, snapped)).xf(place(-39.52, -0.05, 68.86, 200) @ rot('z', 9)))
    piece = once('w-sherd', lambda: prism([(-0.5, -0.22), (0.3, -0.36), (0.52, 0.04), (0.16, 0.44), (-0.28, 0.30)], 0, 0.10, 'y'))
    kit.lots(m, 'stone-clay', piece, [place(x, -0.012, z, yaw) @ rot('x', t) @ size(s) for x, z, yaw, t, s in ((-39.80, 68.70, 30, 0, 0.19), (-39.74, 69.06, 150, 8, 0.14), (-39.92, 68.92, 260, -5, 0.10), (-39.62, 68.55, 80, 0, 0.12), (-39.86, 69.18, 10, 170, 0.08))])
    # by the packing: two that wait to be washed and one that sits in a ring of straw
    lay(m, 'stone-clay', jar, [up(40.92, 0.45, 18, 1.08, 60)])
    lay(m, 'stone-skin', jar, [up(41.30, 0.41, 16, 1.0, 200)])
    kit.crates(m, [(GREY, place(-39.46, 0, 41.02, 82) @ size(0.72, 0.62, 0.72))])
    lay(m, STRAW, once('straw-bed', kit.straw_bed), place(-39.46, 0.13, 41.02, 82) @ size(0.48, 0.5, 0.34))
    lay(m, 'stone-clay', jar, [place(-39.46, 0.04, 41.02, 82) @ shift(x, 0, z) @ rot('x', t) @ rot('y', 900 * x) @ size(0.36) for x, z, t in ((-0.14, -0.05, 5), (0.05, 0.05, -6), (0.17, -0.06, 4))])
    kit.strewn(m, [(-39.75, 0, 41.3, 0.9), (-39.3, 0, 68.4, 0.9)])
    b.done()
    return m


# -- the wall

def strap_():
    """A strap hinge 0.72 m long, tapering to a spear past two small ears, its knuckle at x = 0."""
    top = [(0.0, 0.030), (0.42, 0.019), (0.56, 0.017), (0.585, 0.046), (0.63, 0.034), (0.62, 0.016), (0.72, 0.0)]
    return join(prism(top + [(x, -y) for x, y in reversed(top[:-1])], 0, 0.010, 'z'), lathe([(0.016, -0.050), (0.016, 0.050), (0, 0.056)], 5))


def back_door(m, b, z, mat, hinge, lamp):
    """A back door: three stones for a frame, five boards on two strap hinges, a ring to draw it by, a step hollowed by feet, and a lamp beside it."""
    D, w, h, foot = on(z), 0.94, 1.86, 0.40
    st = 'stone-travertine'
    for s in (-1, 1):
        for k, (y0, y1) in enumerate(((foot, 1.22), (1.225, foot + h))):
            lay(m, st, once('back-jamb', walls.stone, 0.92, 0.17, 0.14, 'jamb', 2), D @ shift(s * (w / 2 + (0.17 if s > 0 else 0.0)), (y0 + y1) / 2, 0) @ rot('z', 90) @ size((y1 - y0) / 0.92, 1, 1 + 0.05 * k))
    lay(m, st, once('back-lintel', walls.stone, w + 0.56, 0.21, 0.165, 'lintel', 3, 1.2, 0.0, True), D @ shift(0.02 * hinge, foot + h, 0))
    lay(m, st, once('back-sill', walls.dished, w + 0.12, foot, 0.135, 0.022), D)
    lay(m, 'stone-tufa' if hinge > 0 else st, once('back-step', walls.dished, w + 0.34, 0.215, 0.33, 0.042), D @ shift(0.03 * hinge, -0.02, 0.10))
    G = D @ shift(0, foot + 0.012, 0.062)
    m.add('stone-dark', geo(block(-w / 2, w / 2, 0, h, -0.03, -0.012, bevel=0)).xf(G))
    r, x = tkit.rng(('door', z)), -w / 2 + 0.004
    cuts = [near(r, 0.8, 1.2) for _ in range(5)]
    for c in cuts:
        q = (w - 0.008) * c / sum(cuts)
        b.build(mat, [bar((x + q / 2, 0.012 * r.random(), 0.005 * r.random()), (x + q / 2, h - 0.012, 0.005 * r.random()), q - 0.006, 0.026, about=(0, 0, 1))], 'shell', G)
        x += q
    strap = once('back-strap', strap_)
    flip = np.diag([-hinge, 1.0, 1.0, 1.0])
    lay(m, IRON, strap, [G @ shift(hinge * (w / 2 - 0.01), y, 0.014) @ flip for y in (0.34, h - 0.30)])
    lay(m, IRON, once('back-ring', walls.hoop, 0.048, 0.0065, 11), G @ shift(-hinge * 0.33, 0.98, 0.034) @ rot('x', 8))
    lay(m, IRON, once('back-lock', lambda: join(move(ball(0.016, (0, 0, 0), 1), 0, 0.985, 0.022), block(-0.035, 0.035, 0.80, 0.90, 0.010, 0.019, bevel=0.003))), G @ shift(-hinge * 0.33, 0, 0))
    lay(m, 'stone-soot', once('back-keyhole', lambda: join(block(-0.004, 0.004, 0.825, 0.855, 0.018, 0.0205, bevel=0), block(-0.008, 0.008, 0.853, 0.869, 0.018, 0.0205, bevel=0))), G @ shift(-hinge * 0.33, 0, 0))
    arm = D @ shift(-hinge * 0.84, 2.56, 0)                             # a wrought arm, there day and night, and after hours a lantern on it
    lay(m, IRON, once('back-arm', lambda: join(block(-0.028, 0.028, -0.40, 0.09, 0, 0.012, bevel=0.003), tube([(0, 0.0, 0.0), (0, 0.0, 0.47), (0, 0.035, 0.52), (0, 0.055, 0.49)], 0.0105, 4), tube([(0, -0.34, 0.01), (0, -0.30, 0.20), (0, -0.14, 0.34), (0, -0.01, 0.40)], 0.0085, 4), tube([(0, -0.16, 0.17), (0, -0.09, 0.20), (0, -0.06, 0.14), (0, -0.11, 0.11), (0, -0.14, 0.14)], 0.006, 3))), arm)
    fronts.lantern(m, arm @ shift(0, -0.025, 0.45), 'night', lamp, size=0.92, kind=1)


def downpipe():
    """The whole pipe on its wall, x along it: a bell the gutter empties into, five lengths each in the next one's socket, a shoe turned out over the stone."""
    prof = [(0.052, 0.34)]
    for k in range(5):
        prof += [(0.052, 0.98 + 0.70 * k), (0.070, 1.00 + 0.70 * k), (0.070, 1.08 + 0.70 * k), (0.052, 1.10 + 0.70 * k)]
    pipe_ = lathe(prof[:-1] + [(0.052, 3.98), (0.110, 4.10), (0.126, 4.22), (0.100, 4.22), (0, 4.10)], 8)
    shoe = tube([(0, 0.36, 0), (0, 0.17, 0.015), (0, 0.10, 0.11), (0, 0.085, 0.17)], [0.053, 0.053, 0.053, 0.066], 8)
    return move(join(pipe_, shoe), 0, 0, 0.17)


def pipe(m, z, seed):
    """A clay pipe from under the string course to a shoe over its splash stone."""
    lay(m, 'stone-clay', once('w-downpipe', downpipe), on(z))
    lay(m, IRON, once('w-clamp', block, -0.095, 0.095, -0.018, 0.018, 0.0, 0.232, 0), [on(z) @ shift(0, y, 0) for y in (0.84, 2.28, 3.72)])
    lay(m, 'stone-travertine', once('field-stone-0', kit.field_stone, 0), on(z) @ place(0, -0.01, 0.34, 20 * z) @ size(0.44, 0.09, 0.40))
    lay(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), [on(z) @ shift(x, y, o) @ size(s, 0.09, 0.6 * s) for x, y, o, s in ((0.22, 0.0, 0.36, 0.14), (0.10, 0.39, 0.10, 0.09))])


def climber(m, z, wide, height, count, seed, kind):
    """A climber up the wall from a root at its foot: two stems wound together that part and fork, leaves thin low down and thick at the head, and what
    flowers on it. kind: 'ivy' or 'bougainvillea'."""
    F, r = on(z), tkit.rng(('back-climb', seed))
    ways = []
    for k in range(2):
        s = -1 if k else 1
        ways.append(([(s * (0.05 + 0.10 * math.sin(3.3 * t + 2.2 * k)) + s * wide * 0.20 * t, 0.02 + height * (0.78 + 0.08 * k) * t, 0.17 - 0.12 * min(1, 5 * t) + 0.012 * math.sin(9 * t)) for t in np.linspace(0, 1, 7)], 0.036 - 0.006 * k))
    for k in range(8):
        pts = ways[k % 2][0]
        i = min(6, 2 + int(5 * (k / 8) ** 0.8))
        a, s, reach = pts[i], (-1 if (k // 2) % 2 else 1), wide * near(r, 0.30, 0.52)
        tip = (max(-wide / 2, min(wide / 2, a[0] + s * reach)), min(height, a[1] + height * near(r, 0.08, 0.22)), 0.055)
        ways.append((curve([a, ((a[0] + tip[0]) / 2, a[1] + 0.25 * (tip[1] - a[1]), 0.06), tip, *([(tip[0] + s * 0.09, tip[1] - 0.28, 0.20)] if k > 5 else [])], 1), 0.014))
    m.add('stone-bark', [geo(tube(p, [q * (1 - 0.6 * i / (len(p) - 1)) for i in range(len(p))], 4 if q > 0.02 else 3, caps=False)).xf(F) for p, q in ways])
    laid, bloom = [], []
    for _ in range(count):
        pts, q = ways[int(r.random() * 2)] if r.random() < 0.30 else ways[2 + int(r.random() * 8)]
        t = r.random() ** (0.55 if q > 0.02 else 0.9) * (len(pts) - 1.001)
        i = int(t)
        p = np.array(pts[i]) + (np.array(pts[i + 1]) - np.array(pts[i])) * (t - i)
        high = min(1.0, max(0.0, p[1] / height))
        p = p + np.array([r.gauss(0, 0.05 + 0.13 * high), r.gauss(0, 0.05 + 0.10 * high), 0.015 + 0.085 * r.random() * (0.4 + high)])
        if p[1] < 0.45 or p[1] > height + 0.05 or high < 0.32 and r.random() < 0.5:
            continue
        p[2] = min(p[2], 0.12)
        big = 0.190 * near(r, 0.62, 1.25)
        laid.append(F @ walls.facing(p, (r.gauss(0, 0.75), -0.75 + r.gauss(0, 0.35), 0.18 + 0.25 * r.random()), (r.gauss(0, 0.42), 0.55 + r.gauss(0, 0.35), 1.0), big))
        if kind != 'ivy' and high > 0.36 and r.random() < 0.45:
            bloom.append(p + np.array([0.03 * r.gauss(0, 1), 0.0, 0.055 + 0.03 * r.random()]))
    shoot = once('w-shoot-ivy', walls.leaves, kit.IVY, 4, 0, 0.62, 0.38, 1.1, False) if kind == 'ivy' else once('w-shoot-oval', walls.leaves, kit.OVAL, 3, 20, 0.25, 0.35, 1.2)
    kit.lots(m, 'stone-leaf-box', shoot, laid, 'shell', 16, 64)
    if bloom:
        kit.lots(m, 'stone-petal-violet', once('w-bract', walls.bract, 0), [F @ flora.outward(p, (r.gauss(0, 0.6), 0.1 + r.gauss(0, 0.5), 1.0), near(r, 0.15, 0.22), r.random() * TAU) for p in bloom])


def drying_rail(m, b, z0, z1, y):
    """A rod on two brackets with the kitchen's herbs hung heads down along it, a rope of garlic and one of onions."""
    n, r = 7, tkit.rng('herbs')
    poles(m, WORN, [((FACE - 0.17, y, z0), (FACE - 0.17, y + 0.01, z1))], 0.013)
    for z in (z0 + 0.12, z1 - 0.12):
        m.add(IRON, geo(tube([(0, 0.05, 0.0), (0, -0.02, 0.10), (0, -0.018, 0.175), (0, 0.022, 0.19)], 0.007, 5)).xf(on(z, y)))
    for k in range(n):
        z = z0 + 0.10 + (z1 - z0 - 0.2) * (k + 0.5) / n
        if k in (2, 5):                                                # onions, garlic: plaited on a string
            m.add('stone-petal-white' if k == 2 else 'stone-fruit-rose', kit.balls([(0.034 * math.sin(2.4 * j), -0.13 - 0.058 * j, 0.17 + 0.034 * math.cos(2.4 * j), near(r, 0.032, 0.042)) for j in range(8)]).xf(on(z, y)))
            m.add(ROPE, geo(tube([(0, 0.02, 0.17), (0, -0.62, 0.17)], 0.008, 3, caps=False)).xf(on(z, y)))
        else:
            market.bundle(b, FACE - 0.17, y - 0.005, z, near(r, 1.35, 1.7), ('stone-petal-violet', 'stone-petal-gold')[k % 2], 'shell')


def besom(m, G):
    """A broom of birch twigs left leaning by a door, its head splayed where it has been stood on, and a pail."""
    L = G @ rot('z', -9) @ rot('x', -5.5)
    m.add(WORN, geo(tube([(0, 0.30, 0), (0.006, 0.80, 0.004), (0, 1.42, 0)], [0.0145, 0.0130, 0.0120], 5)).xf(L))
    splay = lambda k, a, q, y: (q * (1 + 0.16 * math.cos(8 * a) * (y < 0.2)), y + (0.030 * math.sin(5 * a) if y < 0.1 else 0))
    m.add(STRAW, square.creased(square.whirl([(0, 0.03), (0.105, 0.01), (0.040, 0.27), (0.034, 0.40), (0, 0.42)], 16, splay), 40).xf(L @ size(1, 1, 0.55)))
    for part, mat in ((kit.pail, GREY), (kit.pail_iron, IRON)):
        lay(m, mat, once('w-pail' if mat == GREY else 'w-pail-iron', part), G @ place(0.34, -0.03, 0.10, 20))


def back_wall():
    """What hangs and leans on the taverns' back wall, z 39 to 74, in the town's frame."""
    m = tkit.Model('back-wall')
    b = kit.Lay(m, 'back-wall')
    for door in DOORS:
        back_door(m, b, *door)
    for z, seed in ((47.35, 0), (67.72, 0), (74.30, 0)):
        pipe(m, z, seed)
    climber(m, 56.3, 3.9, 4.1, 120, 1, 'ivy')
    climber(m, 45.55, 3.4, 4.0, 95, 2, 'bougainvillea')
    drying_rail(m, b, 69.95, 71.35, 2.12)
    # the ladder that is always wanted, by the second door
    L = on(59.86) @ shift(0, 0, 0.44) @ rot('x', -7.2)
    b.build(WORN, [bar((s * (0.20 - 0.02 * t), 0, 0), (s * (0.20 - 0.02), 3.02, 0), 0.042, 0.062, about=(0, 0, 1)) for s, t in ((-1, 0), (1, 0))], 'shell', L)
    poles(m, GREY, [((L @ np.array([-0.215, 0.26 + 0.285 * k, 0, 1]))[:3], (L @ np.array([0.215, 0.26 + 0.285 * k + 0.006 * (-1) ** k, 0, 1]))[:3]) for k in range(10)], 0.0145)
    # a bench by it, where peas are shelled
    N = on(62.62)
    b.build(WORN, [bar((-0.50, 0.44, 0.29), (0.50, 0.44, 0.29), 0.25, 0.045)], 'shell', N)
    b.build(DARK, [bar((s * 0.38, 0, 0.29 + d), (s * 0.36, 0.42, 0.29 + d * 0.7), 0.05, 0.045) for s in (-1, 1) for d in (-0.095, 0.095)] + [bar((s * 0.37, 0.16, 0.20), (s * 0.37, 0.16, 0.38), 0.035, 0.03) for s in (-1, 1)], 'shell', N)
    lay(m, 'stone-glaze-green', once('w-bowl', lathe, [(0, 0.012), (0.045, 0), (0.105, 0.045), (0.141, 0.092), (0.128, 0.090), (0.085, 0.052), (0, 0.050)], 15), N @ shift(-0.18, 0.462, 0.29))
    r = tkit.rng('peas')
    m.add('stone-fruit-green', kit.heap_of(11, 0.066, 0.024, 0.010).xf(N @ shift(-0.18, 0.518, 0.29)))
    pod = once('w-pod', lambda: loft([[(0.42 * w * math.cos(a), 0.10 * w * math.sin(a) + 0.12 * (4 * t * (1 - t)), t - 0.5) for a in [TAU * k / 3 for k in range(3)]] for t, w in ((0, 0.02), (0.2, 0.19), (0.8, 0.19), (1, 0.02))]))
    lay(m, 'stone-fruit-green', pod, [N @ place(near(r, 0.04, 0.36), 0.464, near(r, 0.21, 0.37), 360 * r.random(), 0.10) for _ in range(9)] + [N @ place(near(r, -0.4, 0.5), 0.0, near(r, 0.34, 0.50), 360 * r.random(), 0.10) for _ in range(7)])
    besom(m, on(73.18, 0, 0.12))
    # the taverns' own washing, on a line between two hooks
    line = lambda t: 2.16 - 0.10 * 4 * t * (1 - t)
    z0, z1 = 39.05, 42.25
    m.add(ROPE, tube([(FACE - 0.20, line(t), z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 7)], 0.0070, 3, caps=False))
    for z in (z0, z1):
        m.add(IRON, geo(tube([(0, 0.03, 0.0), (0, 0.01, 0.12), (0, 0.0, 0.20), (0, 0.035, 0.215)], 0.0075, 5)).xf(on(z, 2.155)))
    small = once('towel', lambda: kit.linen(0.44, 0.60, 2, 1.6, 0.020, 3, 8, 4, 0.03))
    pegs = []
    for k, (t, mat, wide, fall) in enumerate(((0.16, 'stone-cloth-cream', 1.0, 1.05), (0.34, 'stone-cloth-blue', 1.0, 0.9), (0.53, 'stone-cloth-cream', 1.15, 1.2), (0.74, 'stone-cloth-ochre', 1.0, 0.85), (0.89, 'stone-cloth-cream', 0.7, 0.8))):
        M = on(z0 + (z1 - z0) * t, line(t), 0.20) @ rot('y', 0 if k % 2 else 180)
        lay(m, mat, small, M @ size(wide, fall, 1))
        pegs += [M @ shift(s * 0.205 * wide, 0.004, 0) @ rot('z', 6 * s) for s in (-1, 1)]
    lay(m, 'stone-petal-white', once('dolly', kit.dolly), pegs)
    # by the first door: empties to go back
    kit.crates(m, [(WORN, on(49.0, 0.0, 0.31) @ size(0.72, 0.70, 0.70)), (GREY, on(48.97, 0.298, 0.32) @ rot('y', 178) @ size(0.72, 0.70, 0.70))])
    for k, (x, z) in enumerate(((-0.16, -0.05), (0.0, 0.06), (0.15, -0.04), (0.17, 0.08), (-0.13, 0.09))):
        M = on(48.97, 0.31, 0.32) @ shift(x, 0, z)
        lay(m, ('stone-glaze-green', 'stone-clay', 'stone-glaze-blue', 'stone-clay', 'stone-glaze-honey')[k], once('w-amphora', kit.amphora), M @ rot('x', 6 * (-1) ** k) @ size(0.29), 'day')
        market.bottle(b, ('gourd', 'round')[k % 2], *M[:3, 3], 1.15, market.PAINTS['cmagv'[k]], ('cork', None)[k % 2], paper=False)
    # after hours what comes up along the kerb's foot
    market.mushrooms(b, [(FACE - o, z, s) for z, o, s in ((67.42, 0.20, 1.0), (67.50, 0.30, 0.7), (68.02, 0.22, 1.2), (47.02, 0.22, 1.1), (46.95, 0.33, 0.7), (57.0, 0.18, 1.3), (57.12, 0.28, 0.8), (57.3, 0.17, 0.9), (55.5, 0.20, 1.0), (55.38, 0.30, 0.6))], -0.02, ('c', 'c', 'v', 'm', 'c'))
    b.done()
    return m
