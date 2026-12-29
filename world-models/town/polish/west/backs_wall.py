# The taverns' long back wall and what leans on it: three back doors, each shut, with its step and its lamp; clay pipes; climbers; herbs drying; a line of
# aprons; a ladder, a bench, a broom; the woodpile under its lean-to; the empty jars. The wall's face is at x = -38.62, its kerb stands 0.10 out of it to
# 0.40 high, and small windows are let in every 5.29 m from z = 42.99, their sills at 2.4. Nothing a visitor could walk into stands 0.45 m out.
import math

import numpy as np

import flora
import tkit
from polish import fronts, market, square, walls
from polish.west import backs_kit as kit
from polish.west.kit import whole
from polish.west.backs_kit import DARK, GREY, IRON, RED, STRAW, WORN, bar, curve, lay, near, once, poles, size
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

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
    for kind in range(2):
        if 'w-billet-%d' % kind not in square._made:
            square._made['w-billet-%d' % kind], square._made['w-bark-%d' % kind] = map(whole, billet(kind + 1))     # a log in fewer triangles is a shard
        Ms = kit.gathered([M for k, M, _ in laid if max(1, k) == kind + 1], 9)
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
    return square.creased(square.whirl([(0, -0.03), (0.315, -0.03), (0.285, 0.10), (0.268, 0.425), (0, 0.437)], 13, ridge), 50)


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
    # the block and the axe
    C = shift(0.45, 0, 1.70)
    m.add('stone-bark', once('w-stump', stump).xf(C))
    m.add(WORN, geo(square.whirl([(0.250, 0.430), (0.240, 0.445), (0, 0.441)], 13, lambda k, a, q, y: (q * (1 + 0.030 * math.sin(4 * a + 1)), y + 0.008 * math.sin(3 * a) * (q / 0.25)))).xf(C))
    m.add('stone-soot', [geo(prism([(0, -0.0035), (ln, 0), (0, 0.0035)], 0.4395, 0.4445, 'y')).xf(C @ rot('y', a)) for a, ln in ((20, 0.21), (95, 0.15), (170, 0.22), (250, 0.17), (310, 0.20))])
    head, haft = axe()
    A = C @ shift(0.02, 0.437 + 0.066, 0.02) @ rot('y', 35) @ rot('z', -130)
    m.add(IRON, head.xf(A))
    m.add(WORN, haft.xf(A))
    chip = once('w-chip', lambda: prism([(-0.5, -0.22), (0.3, -0.26), (0.5, 0.05), (0.1, 0.24), (-0.42, 0.16)], 0, 0.12, 'y'))
    kit.lots(m, 'stone-bread', chip, [C @ rot('y', 360 * r.random()) @ shift(0, 0.002, near(r, 0.30, 0.85)) @ rot('y', 360 * r.random()) @ rot('x', near(r, -10, 24)) @ size(near(r, 0.05, 0.10)) for _ in range(12)])
    b.done()
    return m


# -- the jars

def sand_bed(m, b, z0, z1, feet):
    """What a jar with a point for a foot is stood in: sand behind a board on edge, along the wall's foot from z0 to z1, heaped a little round each foot."""
    out = 0.555
    b.build(GREY, [bar((FACE - out, 0.035, z0 - 0.05), (FACE - out, 0.050, z1 + 0.04), 0.030, 0.165, about=(0, 1, 0))])
    b.build(WORN, [bar((FACE - 0.09, 0.035, z), (FACE - out + 0.01, 0.035, z), 0.028, 0.150, about=(0, 1, 0)) for z in (z0, z1)])
    b.build(DARK, [bar((FACE - out - 0.030, -0.10, z), (FACE - out - 0.034, 0.165, z), 0.042, 0.034) for z in ([z0 + 0.12, (z0 + z1) / 2, z1 - 0.10] if z1 - z0 > 1 else [z0 + 0.10, z1 - 0.10])])
    n, across = round((z1 - z0) / 0.153), (0.09, 0.24, 0.37, 0.45, out - 0.012)
    high = lambda o, z: 0.052 + 0.018 * math.sin(5.1 * z + 7 * o) + 0.040 * sum(math.exp(-((z - f) / 0.085) ** 2 - ((o - 0.38) / 0.13) ** 2) for f in feet)      # noqa: E731
    P = [(FACE - o, high(o, z), z) for z in np.linspace(z0 + 0.01, z1 - 0.01, n + 1) for o in across]
    k = len(across)
    F = [(k * i + j, k * i + j + 1, k * (i + 1) + j + 1, k * (i + 1) + j) for i in range(n) for j in range(k - 1)]
    g = tkit.Geo(np.array(P), np.array(F).ravel(), np.full(len(F), 4))
    a, c, d = (g.V[i] for i in F[0][:3])
    m.add('stone-sand', whole(g if np.cross(c - a, d - a)[1] > 0 else tkit.Geo(g.V, np.array(F)[:, ::-1].ravel(), g.C)))


def jars():
    """Empty wine jars by the back doors, in the town's frame: leant on the wall, no two of a potter's side by side, one on its side, one broken where it
    was dropped, and small ones back in their crate."""
    m = tkit.Model('jars')
    b = kit.Lay(m, 'jars')
    jar = whole(once('w-jar', kit.jar))
    BUFF, PALE, ROSE, OCHRE = 'stone-clay-buff', 'stone-clay-pale', 'stone-clay-rose', 'stone-clay-ochre'

    def up(mat, z, k, yaw, lean, out=0.40, tip=0.0):
        """One with its point sunk a hand deep in the sand, its shoulder on the kerb of the wall behind it."""
        lay(m, mat, jar, shift(FACE - out, -0.078, z) @ rot('z', -lean) @ rot('x', tip) @ rot('y', yaw) @ size(k))
    sand_bed(m, b, 68.44, 70.17, (68.68, 68.985, 69.29, 69.60, 69.925))
    sand_bed(m, b, 40.71, 41.46, (40.92, 41.24))
    for row in ((BUFF, 68.68, 1.08, 78, 20.5), (ROSE, 68.985, 1.02, 100, 20.0, 0.40, 2.0), (PALE, 69.29, 0.96, 60, 19.0, 0.41, -1.5), (BUFF, 69.60, 1.10, 95, 21.0), (OCHRE, 69.925, 1.05, 72, 21.5, 0.41, 4.0)):
        up(*row)
    lay(m, ROSE, jar, place(-39.70, 0.104, 69.86, 212) @ rot('x', 87.5) @ rot('y', 38) @ size(1.04))
    M = place(-39.42, 0.0, 68.52, -74) @ rot('x', 77) @ rot('y', 12)      # the one that was dropped, on its side, its mouth to whoever comes by
    clay, fresh = kit.snapped_jar()
    M = shift(0, -0.044 - float(clay.xf(M).V[:, 1].min()), 0) @ M
    m.add(BUFF, whole(clay).xf(M))
    m.add(PALE, whole(fresh).xf(M))
    kit.lots(m, BUFF, once('w-sherd', kit.sherd), [place(x, -0.030, z, yaw) @ rot('x', t) @ size(s, s * 0.9, s) for x, z, yaw, t, s in ((-40.02, 68.66, 30, 4, 0.19), (-39.93, 68.94, 150, 12, 0.13), (-40.16, 68.86, 260, -8, 0.09), (-39.88, 68.36, 80, 176, 0.12), (-40.20, 68.50, 10, 6, 0.07))])
    # by the packing: two that wait to be washed and one that sits in a ring of straw
    up(PALE, 40.92, 1.00, 60, 19.5)
    up(BUFF, 41.24, 1.04, 98, 20.5)
    jar = once('w-amphora', kit.amphora)
    kit.crates(m, [(GREY, place(-39.46, 0, 41.02, 82) @ size(0.72, 0.62, 0.72))])
    kit.beds(m, [place(-39.46, 0.13, 41.02, 82) @ size(0.48, 0.5, 0.34)])
    lay(m, 'stone-clay', jar, [place(-39.46, 0.04, 41.02, 82) @ shift(x, 0, z) @ rot('x', t) @ rot('y', 900 * x) @ size(0.36) for x, z, t in ((-0.14, -0.05, 5), (0.05, 0.05, -6), (0.17, -0.06, 4))])
    kit.strewn(m, [(-39.75, 0, 41.3, 0.9), (-39.3, 0, 68.4, 0.9)])
    b.done()
    return m


# -- the wall

def strap_():
    """A strap hinge 0.72 m long, tapering to a spear past two small ears, its knuckle at x = 0."""
    top = [(0.0, 0.030), (0.42, 0.019), (0.56, 0.017), (0.585, 0.046), (0.63, 0.034), (0.62, 0.016), (0.72, 0.0)]
    return prism(top + [(x, -y) for x, y in reversed(top[:-1])], 0, 0.012, 'z')


def back_door(m, b, z, mat, hinge, lamp):
    """A back door: three stones for a frame, five boards on two strap hinges, a ring to draw it by, a step hollowed by feet, and a lamp beside it."""
    D, w, h, foot = on(z), 0.94, 1.86, 0.40
    st = 'stone-travertine'
    for s in (-1, 1):
        for k, (y0, y1) in enumerate(((foot, 1.22), (1.225, foot + h))):
            lay(m, st, once('back-jamb', walls.stone, 0.92, 0.17, 0.14, 'jamb', 2), D @ shift(s * (w / 2 + (0.17 if s > 0 else 0.0)), (y0 + y1) / 2, 0) @ rot('z', 90) @ size((y1 - y0) / 0.92, 1, 1 + 0.05 * k))
    lay(m, st, once('back-jamb', walls.stone, 0.92, 0.17, 0.14, 'jamb', 2), D @ shift(0.02 * hinge, foot + h, 0) @ size((w + 0.56) / 0.92, 0.21 / 0.17, 0.165 / 0.14))
    lay(m, st, once('back-step', walls.dished, w + 0.34, 0.215, 0.33, 0.042), D @ size((w + 0.12) / (w + 0.34), (foot + 0.02) / 0.215, 0.135 / 0.33))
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
    lay(m, IRON, once('w-coil', lambda: turn(market.torus(0.122, 0.0170, 12, 3), 'z', 86)), G @ shift(-hinge * 0.33, 0.95, 0.034) @ rot('x', 8) @ rot('y', 90) @ size(0.45))
    b.build(IRON, [bar((-hinge * 0.33, 0.80, 0.017), (-hinge * 0.33, 0.93, 0.017), 0.075, 0.012)], 'shell', G)
    arm = D @ shift(-hinge * 0.84, 2.56, 0)                             # a wrought arm, there day and night, and after hours a lantern on it
    b.build(IRON, [bar((0, -0.40, 0.007), (0, 0.09, 0.007), 0.056, 0.014)], 'shell', arm)
    way = [(0, -0.34, 0.01), (0, -0.30, 0.20), (0, -0.14, 0.34), (0, -0.01, 0.40)]
    poles(m, IRON, [kit.through(arm, q) for q in ([(0, 0.0, 0.0), (0, 0.0, 0.48)], [(0, 0.0, 0.47), (0, 0.055, 0.51)], *zip(way, way[1:]))], 0.0105)
    fronts.lantern(m, arm @ shift(0, -0.025, 0.45), 'night', lamp, size=0.92, kind=1)


def downpipe():
    """The whole pipe on its wall, x along it: a bell the gutter empties into, five lengths each in the next one's socket, a shoe turned out over the stone."""
    prof = [(0.052, 0.34)]
    for k in range(4):
        prof += [(0.051, 1.06 + 0.86 * k), (0.073, 1.07 + 0.86 * k), (0.053, 1.18 + 0.86 * k)]
    pipe_ = lathe(prof + [(0.052, 3.98), (0.120, 4.12), (0.120, 4.22), (0, 4.12)], 7)
    shoe = tube([(0, 0.36, 0), (0, 0.17, 0.015), (0, 0.10, 0.11), (0, 0.085, 0.17)], [0.053, 0.053, 0.053, 0.066], 7)
    return move(join(pipe_, shoe), 0, 0, 0.17)


def pipe(m, z, seed):
    """A clay pipe from under the string course to a shoe over its splash stone."""
    lay(m, 'stone-clay', once('w-downpipe', downpipe), on(z))
    lay(m, IRON, once('w-timber', market.planed, 0.09, 0.09), [on(z) @ shift(0, y - 0.018, 0.116) @ size(0.19, 0.036, 0.232) for y in (0.84, 2.35, 3.80)])
    lay(m, 'stone-travertine', once('field-stone-0', kit.field_stone, 0), on(z) @ place(0, -0.01, 0.34, 20 * z) @ size(0.44, 0.09, 0.40))
    lay(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), [on(z) @ shift(x, y, o) @ size(s, 0.09, 0.6 * s) for x, y, o, s in ((0.22, 0.0, 0.36, 0.14), (0.10, 0.39, 0.10, 0.09))])


def climber(m, z, wide, height, count, seed, kind):
    """A climber up the wall from a root at its foot: two stems wound together that part and fork, leaves thin low down and thick at the head, and what
    flowers on it. kind: 'ivy' or 'bougainvillea'."""
    F, r = on(z), tkit.rng(('back-climb', seed))
    ways = []
    for k in range(2):
        s = -1 if k else 1
        ways.append(([(s * (0.05 + 0.10 * math.sin(3.3 * t + 2.2 * k)) + s * wide * 0.20 * t, 0.02 + height * (0.78 + 0.08 * k) * t, 0.17 - 0.12 * min(1, 5 * t) + 0.012 * math.sin(9 * t)) for t in np.linspace(0, 1, 6)], 0.036 - 0.006 * k))
    for k in range(8):
        pts = ways[k % 2][0]
        i = min(5, 1 + int(5 * (k / 8) ** 0.8))
        a, s, reach = pts[i], (-1 if (k // 2) % 2 else 1), wide * near(r, 0.30, 0.52)
        tip = (max(-wide / 2, min(wide / 2, a[0] + s * reach)), min(height, a[1] + height * near(r, 0.08, 0.22)), 0.055)
        ways.append((curve([a, ((a[0] + tip[0]) / 2, a[1] + 0.25 * (tip[1] - a[1]), 0.06), tip, *([(tip[0] + s * 0.09, tip[1] - 0.28, 0.20)] if k > 5 else [])], 1), 0.014))
    ends = [(*kit.through(F, (p[i], p[i + 1])), q * (1 - 0.6 * i / (len(p) - 1))) for p, q in ways for i in range(len(p) - 1)]
    poles(m, 'stone-bark', [e[:2] for e in ends], [e[2] for e in ends])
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
        big = 0.250 * near(r, 0.7, 1.25)
        laid.append(F @ walls.facing(p, (r.gauss(0, 0.75), -0.75 + r.gauss(0, 0.35), 0.18 + 0.25 * r.random()), (r.gauss(0, 0.42), 0.55 + r.gauss(0, 0.35), 1.0), big))
        if kind != 'ivy' and high > 0.36 and r.random() < 0.45:
            bloom.append(p + np.array([0.03 * r.gauss(0, 1), 0.0, 0.055 + 0.03 * r.random()]))
    shoot = once('w-shoot-oval', walls.leaves, kit.OVAL, 3, 20, 0.25, 0.35, 1.2)
    kit.lots(m, 'stone-leaf-box', shoot, laid, 'shell', 16, 64)
    if bloom:
        kit.lots(m, 'stone-petal-violet', shoot, [F @ flora.outward(p, (r.gauss(0, 0.6), 0.1 + r.gauss(0, 0.5), 1.0), near(r, 0.11, 0.16), r.random() * TAU) for p in bloom])


def drying_rail(m, b, z0, z1, y):
    """A rod on two brackets with the kitchen's herbs hung heads down along it, a rope of garlic and one of onions."""
    n, r = 7, tkit.rng('herbs')
    poles(m, WORN, [((FACE - 0.17, y, z0), (FACE - 0.17, y + 0.01, z1))], 0.013)
    for z in (z0 + 0.12, z1 - 0.12):
        kit.rope(m, kit.through(on(z, y), [(0, 0.05, 0.0), (0, -0.02, 0.10), (0, -0.018, 0.175), (0, 0.022, 0.19)]), 0.008, 'shell', IRON)
    for k in range(n):
        z = z0 + 0.10 + (z1 - z0 - 0.2) * (k + 0.5) / n
        if k in (2, 5):                                                # onions, garlic: plaited on a string
            lay(m, 'stone-petal-white' if k == 2 else 'stone-fruit-rose', once('w-ball', kit.ball_), [on(z, y) @ shift(0.034 * math.sin(2.4 * j), -0.13 - 0.058 * j, 0.17 + 0.034 * math.cos(2.4 * j)) @ size(near(r, 0.032, 0.042)) for j in range(8)])
            kit.rope(m, kit.through(on(z, y), [(0, 0.02, 0.17), (0, -0.62, 0.17)]), 0.008)
        else:
            H = on(z, y - 0.015, 0.17) @ rot('y', 60 * k) @ rot('z', near(r, -4, 4))
            lay(m, STRAW, once('w-stick', kit.stick_), [H @ rot('z', a) @ rot('x', 180) @ size(0.012, 0.22, 0.016) for a in (-9, 9)])
            if k in (1, 4):                                            # peppers, strung by their stalks
                lay(m, 'stone-fruit-red', once('w-stick', kit.stick_), [H @ shift(0.030 * math.sin(2.4 * j), -0.10 - 0.030 * j, 0.030 * math.cos(2.4 * j)) @ rot('y', 137 * j) @ rot('x', 180 - near(r, 14, 32)) @ size(0.0135, near(r, 0.09, 0.12), 0.0135) for j in range(11)])
            else:                                                      # bay, sage, thyme, tied by the stem
                lay(m, ('stone-leaf-olive', 'stone-leaf-box')[k % 4 == 3], once('w-shoot-oval', walls.leaves, kit.OVAL, 3, 20, 0.25, 0.35, 1.2), [H @ shift(0, -0.12 - 0.04 * j, 0) @ rot('y', 70 * j) @ rot('x', 180 - 8 * j) @ size(0.13, 0.21, 0.13) for j in range(4)])


def besom(m, G):
    """A broom of birch twigs left leaning by a door, its head splayed where it has been stood on, and a pail."""
    L = G @ rot('z', -9) @ rot('x', -5.5)
    poles(m, WORN, [kit.through(L, [(0, 0.30, 0), (0, 1.42, 0)])], 0.0140)
    splay = lambda k, a, q, y: (q * (1 + 0.16 * math.cos(8 * a) * (y < 0.2)), y + (0.030 * math.sin(5 * a) if y < 0.1 else 0))
    m.add(STRAW, square.creased(square.whirl([(0, 0.03), (0.105, 0.01), (0.040, 0.27), (0.034, 0.40), (0, 0.42)], 11, splay), 40).xf(L @ size(1, 1, 0.55)))
    P = G @ place(0.34, -0.03, 0.10, 20)
    lay(m, GREY, once('w-pail', kit.pail), P)
    lay(m, IRON, once('w-bail', kit.bail_), P @ shift(0, 0.10, 0) @ size(0.132, 0.120, 0.10))


def back_wall():
    """What hangs and leans on the taverns' back wall, z 39 to 74, in the town's frame."""
    m = tkit.Model('back-wall')
    b = kit.Lay(m, 'back-wall')
    for door in DOORS:
        back_door(m, b, *door)
    for z, seed in ((47.35, 0), (67.72, 0), (74.30, 0)):
        pipe(m, z, seed)
    climber(m, 56.3, 3.9, 4.1, 110, 1, 'ivy')
    climber(m, 45.55, 3.4, 4.0, 80, 2, 'bougainvillea')
    drying_rail(m, b, 69.95, 71.35, 2.12)
    # the ladder that is always wanted, by the second door
    L = on(59.86) @ shift(0, 0, 0.44) @ rot('x', -7.2)
    b.build(WORN, [bar((s * (0.20 - 0.02 * t), 0, 0), (s * (0.20 - 0.02), 3.02, 0), 0.042, 0.062, about=(0, 0, 1)) for s, t in ((-1, 0), (1, 0))], 'shell', L)
    poles(m, GREY, [((L @ np.array([-0.215, 0.26 + 0.285 * k, 0, 1]))[:3], (L @ np.array([0.215, 0.26 + 0.285 * k + 0.006 * (-1) ** k, 0, 1]))[:3]) for k in range(10)], 0.0145)
    # a bench by it, where peas are shelled
    N = on(62.62)
    b.build(WORN, [bar((-0.50, 0.44, 0.29), (0.50, 0.44, 0.29), 0.25, 0.045)], 'shell', N)
    b.build(DARK, [bar((s * 0.38, 0, 0.29 + d), (s * 0.36, 0.42, 0.29 + d * 0.7), 0.05, 0.045) for s in (-1, 1) for d in (-0.095, 0.095)] + [bar((s * 0.37, 0.16, 0.20), (s * 0.37, 0.16, 0.38), 0.035, 0.03) for s in (-1, 1)], 'shell', N)
    kit.basket(m, N @ place(0.24, 0.46, 0.29, 40), 0.115, 0.13, False)
    lay(m, 'stone-clay', once('w-amphora', kit.amphora), N @ place(-0.26, 0.04, 0.25, 70) @ rot('x', 8) @ size(0.44))
    lay(m, 'stone-fruit-green', once('w-ball', kit.ball_), [N @ place(0.24 + 0.055 * math.sin(2.4 * k), 0.575 + 0.02 * (k == 0), 0.29 + 0.055 * math.cos(2.4 * k), 50 * k) @ size(0.038) for k in range(6)])
    besom(m, on(73.18, 0, 0.12))
    # the taverns' own washing, on a line between two hooks
    line = lambda t: 2.16 - 0.10 * 4 * t * (1 - t)
    z0, z1 = 39.05, 42.25
    kit.rope(m, [(FACE - 0.20, line(t), z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 6)])
    for z in (z0, z1):
        kit.rope(m, kit.through(on(z, 2.155), [(0, 0.03, 0.0), (0, 0.0, 0.20), (0, 0.035, 0.215)]), 0.0085, 'shell', IRON)
    pegs = []
    for k, (t, mat, wide, fall) in enumerate(((0.16, 'stone-cloth-cream', 1.0, 1.05), (0.34, 'stone-cloth-blue', 1.0, 0.9), (0.53, 'stone-cloth-cream', 1.15, 1.2), (0.74, 'stone-cloth-ochre', 1.0, 0.85), (0.89, 'stone-cloth-cream', 0.7, 0.8))):
        M = on(z0 + (z1 - z0) * t, line(t), 0.20) @ rot('y', 0 if k % 2 else 180)
        kit.cloths(m, walls.wash(mat), [M], 0.44 * wide, 0.60 * fall, 0.7)
        pegs += [M @ shift(s * 0.205 * wide, 0.004, 0) @ rot('z', 6 * s) for s in (-1, 1)]
    for P in pegs:
        b.build('stone-petal-white', [bar((0, -0.058, 0), (0, 0.040, 0), 0.018, 0.030)], 'shell', P)
    # by the first door: empties to go back
    kit.crates(m, [(WORN, on(49.0, 0.0, 0.31) @ size(0.72, 0.70, 0.70)), (GREY, on(48.97, 0.298, 0.32) @ rot('y', 178) @ size(0.72, 0.70, 0.70))])
    glows = []
    for k, (x, z) in enumerate(((-0.16, -0.05), (0.0, 0.06), (0.15, -0.04), (0.17, 0.08), (-0.13, 0.09))):
        M = on(48.97, 0.31, 0.32) @ shift(x, 0, z)
        lay(m, ('stone-glaze-green', 'stone-clay', 'stone-glaze-blue', 'stone-clay', 'stone-glaze-honey')[k], once('w-amphora', kit.amphora), M @ rot('x', 6 * (-1) ** k) @ size(0.29), 'day')
        glows.append((market.PAINTS['cmacm'[k]], M @ rot('z', 5 * (-1) ** k) @ size(1.2)))
    kit.phials(m, glows)
    # after hours what comes up along the kerb's foot
    market.mushrooms(b, [(FACE - o, z, s) for z, o, s in ((67.42, 0.20, 1.0), (67.50, 0.30, 0.7), (68.02, 0.22, 1.2), (47.02, 0.22, 1.1), (46.95, 0.33, 0.7), (57.0, 0.18, 1.3), (57.12, 0.28, 0.8), (57.3, 0.17, 0.9), (55.5, 0.20, 1.0), (55.38, 0.30, 0.6))], -0.02, ('c', 'c', 'v', 'm', 'c'))
    b.done()
    return m
