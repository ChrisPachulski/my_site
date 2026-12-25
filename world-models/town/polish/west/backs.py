# Behind the taverns: the washing on its lines, the packing by the wall, the well, the hen house and its hens. What the taverns' back wall carries is in
# backs_wall.py, the hay barn, the beds and the field in backs_field.py, and what they are all made with in backs_kit.py. Each function gives a
# tkit.Model in its own frame, front toward +z, or (where it says so) in the town's; districts/west.py places it.
import math

import numpy as np

import tkit
from districts import west_things as things
from polish import fronts, market, square, trades, walls
from polish.west import backs_kit as kit
from polish.west.backs_field import field_wall, harvest, hay_barn, kitchen_bed, vineyard  # noqa: F401
from polish.west.backs_kit import DARK, GREY, IRON, RED, ROPE, STRAW, WORN, bar, curve, lay, near, once, poles, size, span
from polish.west.backs_wall import back_wall, jars, strap_, woodpile  # noqa: F401
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, scatter, shift, tube, turn

CREAM, BLUE, OCHRE, CLOTH_RED, GREEN, BROWN = 'stone-cloth-cream', 'stone-cloth-blue', 'stone-cloth-ochre', 'stone-cloth-red', 'stone-cloth-green', 'stone-cloth-brown'
VIOLET, TEAL = 'stone-cloth-violet', 'stone-cloth-teal'


# -- the washing

def line_post():
    """A turned post, 2.2 m, square-shouldered where the cross-tree goes through."""
    return lathe([(0.066, -0.2), (0.066, 0.32), (0.050, 0.40), (0.048, 1.70), (0.060, 1.74), (0.056, 2.02), (0.030, 2.065), (0.044, 2.12), (0, 2.175)], 9)


def drying(length=7.2, post=2.02):
    """Two lines of washing side by side along x: the near one pinned square by somebody who smooths each hem, the far one thrown over as it came.
    A tub with a washboard, a basket of wrung cloth, a bat to beat with. The third thing on the near line is in the laundress's hands."""
    m = tkit.Model('drying')
    b = kit.Lay(m, 'drying')
    top = post - 0.02
    sag = lambda x: top - 0.16 * 4 * ((abs(x) % (length / 2)) / (length / 2)) * (1 - (abs(x) % (length / 2)) / (length / 2))
    slope = lambda x: math.degrees(math.atan2(sag(x + 0.05) - sag(x - 0.05), 0.10))
    on = lambda x, z, dy=0.0, yaw=0.0: shift(x, sag(x) + dy, z) @ rot('z', slope(x)) @ rot('y', yaw)
    xs, feet = (-length / 2, 0.0, length / 2), []
    for k, x in enumerate(xs):
        for z in (0.75, -0.75):
            P = place(x, 0, z, 60 * k + 20 * z) @ rot('x', 0.8 * (-1) ** k)
            lay(m, (WORN, GREY, WORN)[k], once('line-post', line_post), [P])
            b.build(DARK, [bar((x, 1.90, z - 0.30), (x, 1.90, z + 0.30), 0.055, 0.050)])                       # the cross-tree, a peg through it at either end
            poles(m, WORN, [((x, 1.60, z + 0.03 * s), (x, 1.885, z + 0.235 * s)) for s in (-1, 1)], 0.014)
            poles(m, WORN, [((x, 1.86, z + 0.25 * s), (x, 1.975, z + 0.27 * s)) for s in (-1, 1)], 0.010)
            for j in range(3):                                         # stones rammed round its foot
                a = 2.1 * j + k + z
                feet.append(place(x + 0.115 * math.sin(a), 0.0, z + 0.115 * math.cos(a), 60 * j, (0.15, 0.10, 0.12)))
    kit.lots(m, 'stone-tufa', once('field-stone-0', kit.field_stone, 0), feet)
    ropes = [tube([(a * length / 2 + length / 2 * t, sag(a * length / 2 + length / 2 * t * 0.9999), z) for t in np.linspace(0, 1, 8)], 0.0085, 3, caps=False) for a in (-1, 0) for z in (0.75, -0.75)]
    m.add(ROPE, ropes)
    for s in (-1, 1):
        for z in (0.75, -0.75):
            foot_ = (s * (length / 2 + 0.62), 0.05, z + 0.34 * (1 if z > 0 else -1))
            m.add(ROPE, tube([(s * length / 2, 2.0, z), (s * (length / 2 + 0.33), 0.98, z + 0.18 * (1 if z > 0 else -1)), foot_], 0.0075, 3, caps=False))
            poles(m, WORN, [((foot_[0] + 0.03 * s, -0.10, foot_[2]), (foot_[0] - 0.05 * s, 0.17, foot_[2]))], 0.020)
    pegs = []

    def pin(x, z, wide, n=2, tilt=0.0):
        for i in range(n):
            u = x + wide * (i / (n - 1) - 0.5) * 0.95
            pegs.append(on(u, z, 0.004, near(b.r, -25, 25)) @ rot('z', near(b.r, -9, 9)))
    sheets = [kit.linen(1.50, 1.20, 3, 2.7, 0.060, 1, 17, 5, thick=0.009), kit.linen(1.50, 1.26, 4, 3.2, 0.050, 7, 19, 5, 0.07, 0.009)]
    for x, k in ((-2.72, 0), (0.93, 1)):
        m.add(CREAM, sheets[k].xf(on(x, 0.75)))
        pin(x, 0.75, 1.50, 3 + k)
    small = once('towel', lambda: kit.linen(0.44, 0.60, 2, 1.6, 0.020, 3, 8, 4, 0.03))
    band = once('towel-band', lambda: kit.linen(0.44, 0.60, 2, 1.6, 0.020, 3, 8, 1, 0.03, 0.011, v0=0.80, v1=0.88))
    towels = [(-1.62, 0.75, OCHRE, CREAM), (-0.42, -0.75, GREEN, OCHRE), (0.12 + 3.1, -0.75, CREAM, BLUE)]
    lay(m, CREAM, small, [on(towels[2][0], -0.75)])
    for x, z, mat, trim in towels[:2]:
        m.add(mat, small.xf(on(x, z)))
    for x, z, mat, trim in towels:
        m.add(trim, band.xf(on(x, z)))
        pin(x, z, 0.44)
    over = [(-2.72, 1.05, 0.98, 0.52, 11, BLUE, CREAM), (1.05, 1.12, 0.86, 0.70, 12, OCHRE, CLOTH_RED)]       # the far line: blankets, no pegs, each with its stripes
    for x, wide, front, back, seed, mat, trim in over:
        m.add(mat, kit.thrown(wide, front, back, 2.4, 0.030, seed).xf(on(x, -0.75, 0, 4 * (-1) ** seed)))
        for v0, v1 in ((0.865, 0.895), (0.925, 0.975)):
            m.add(trim, kit.thrown(wide, front, back, 2.4, 0.030, seed, 14, 0.0165, v0=v0, v1=v1, nv=1).xf(on(x, -0.75, 0, 4 * (-1) ** seed)))
    m.add(GREEN, kit.linen(0.86, 0.94, 2, 2.2, 0.034, 21, 11, 5).xf(on(2.28, -0.75)))
    pin(2.28, -0.75, 0.86)
    # by day a family's
    big, stripe = once('gown', lambda: kit.gown(0.235, 0.92, 0.27, seed=1)), once('gown-stripe', lambda: join(kit.gown(0.235, 0.92, 0.27, seed=1, part=(-0.42, -0.30)), kit.gown(0.235, 0.92, 0.27, seed=1, part=(0.30, 0.42))))
    for x, z, mat, trim, k in ((2.02, 0.75, CREAM, CLOTH_RED, 1.0), (-1.42, -0.75, CLOTH_RED, None, 1.02), (2.70, 0.75, OCHRE, CLOTH_RED, 0.58), (-0.22, 0.75, BLUE, None, 0.50)):
        lay(m, mat, big, [on(x, z) @ size(k, k, 1)], 'day')
        if trim:
            m.add(trim, stripe.xf(on(x, z) @ size(k, k, 1.04)), 'day')
        pin(x, z, 0.36 * k)
    sock, foot = once('sock', kit.sock), {}
    for k, (x, mat) in enumerate(((3.02, CLOTH_RED), (3.13, CLOTH_RED), (3.27, CREAM), (3.36, CREAM))):
        foot.setdefault(mat, []).append(on(x, 0.75, 0.0, 14 * (-1) ** k) @ size(0.9))
        pegs.append(on(x, 0.75))
    for mat, at in foot.items():
        lay(m, mat, sock, at, 'day')
    # after hours the folk's: a cloak or two with hoods, a warmer for a dragon's tail, small gowns, and socks in fours
    m.add(VIOLET, kit.cape().xf(on(2.02, 0.75, 0.02)), 'night')
    m.add(OCHRE, kit.cape(True).xf(on(2.02, 0.75, 0.02)), 'night')
    m.add(TEAL, geo(kit.cape()).xf(on(-1.42, -0.75, 0.02, 180) @ size(1.15)), 'night')
    m.add(TEAL, geo(kit.tail_warmer()).xf(on(2.52, 0.75, 0.01)), 'night')
    m.add(OCHRE, [geo(kit.tail_warmer(part=(t, t + 0.055))).xf(on(2.52, 0.75, 0.01)) for t in (0.05, 0.20, 0.35, 0.50, 0.65, 0.80)], 'night')
    m.add(CLOTH_RED, big.xf(on(-0.22, 0.75) @ size(0.50, 0.46, 1)), 'night')
    lay(m, OCHRE, sock, [on(x, 0.75, 0, 12 * (-1) ** k) @ size(0.62, 0.62, 0.8) for k, x in enumerate((2.92, 3.02, 3.12, 3.22))], 'night')
    lay(m, 'stone-petal-white', once('dolly', kit.dolly), pegs)
    for a, c in (((-3.6, 2.10, 0.75), (0, 2.10, 0.75)), ((0, 2.10, 0.75), (3.6, 2.10, 0.75))):
        fronts.lamp_string(m, a, c, 0.10, 8)
    fronts.lantern(m, place(0.0, 1.86, 1.06, 12), 'night', 143.0, size=0.85, kind=1)                      # from the near cross-tree of the middle post: on the washing and on her
    m.add(IRON, tube(curve([(0, 1.93, 0.98), (0, 1.915, 1.05), (0, 1.885, 1.065), (0, 1.86, 1.05)], 2), 0.006, 5), 'night')
    washtub(m, b, place(2.6, 0, 2.0))
    # the basket, and what has been through her hands
    square.basket(m, place(1.2, 0, 1.75), 0.31, 0.25, handle=False)
    twist = [once('wrung', kit.wrung, 0, 0.8)] * 2
    heap = {}
    for k, (x, y, z, yaw, tilt, mat) in enumerate(((-0.06, 0.20, 0.06, 20, 4, CREAM), (0.07, 0.215, -0.08, 75, -6, CREAM), (0.02, 0.265, 0.03, 140, 8, BLUE), (-0.08, 0.262, -0.07, 200, -5, CREAM), (0.10, 0.28, 0.10, 300, 14, CLOTH_RED), (0.02, 0.325, -0.02, 35, -3, CREAM))):
        heap.setdefault((mat, k % 2), []).append(place(1.2 + x, y, 1.75 + z, yaw) @ rot('z', tilt) @ size(0.92))
    for (mat, k), at in heap.items():
        lay(m, mat, twist[k], at)
    lay(m, 'stone-petal-white', once('dolly', kit.dolly), [place(0.80 + 0.05 * math.sin(5 * k), 0.004, 1.86 + 0.045 * k, 70 * k) @ rot('x', 88) for k in range(4)] + [place(1.2 + 0.35 * math.sin(a), 0.262, 1.75 + 0.35 * math.cos(a), math.degrees(a)) for a in (0.5, 0.68, 0.84, 2.4)])
    towel = kit.linen(0.50, 0.72, 2, 1.5, 0.022, 5, 10, 5, 0.02)       # the one she has in her hands: west.py's laundress holds its two corners
    m.add(BLUE, towel.xf(place(-0.95, 1.913, 0.80)))
    m.add(CREAM, kit.linen(0.50, 0.72, 2, 1.5, 0.022, 5, 10, 1, 0.02, 0.011, v0=0.84, v1=0.90).xf(place(-0.95, 1.913, 0.80)))
    m.anchor('hanger', -0.95, 0, 1.28, 180)
    b.done()
    return m


def stave_():
    """A stave of the wash tub: 0.42 m high, bellied outward a little, hollowed on its inner face."""
    w = math.pi / 20 * 0.97
    ring = lambda r, y: [((r + o) * math.tan(w) * s, y, r + o) for o, s in ((0, -1), (0.024, -1), (0.027, 0), (0.024, 1), (0, 1))]
    return loft([ring(r, y) for r, y in ((0.425, 0.0), (0.448, 0.20), (0.470, 0.42))])


def washtub(m, b, M):
    r = tkit.rng('washtub')
    stave = once('tub-stave', stave_)
    turnings = [M @ rot('y', 18.0 * k) @ size(1, (1.32 if k in (4, 14) else 1.0) + 0.018 * (r.random() - 0.5), 1) for k in range(20)]
    lay(m, WORN, stave, turnings[::2])
    lay(m, GREY, stave, turnings[1::2])
    hoop = once('hoop', lathe, [(0.992, -0.10), (1.025, -0.10), (1.03, 0.10), (0.992, 0.10), (0.992, -0.10)], 24)
    lay(m, IRON, hoop, [M @ shift(0, y, 0) @ rot('x', t) @ size(q, 0.17, q) for y, q, t in ((0.075, 0.463, 0.0), (0.215, 0.4795, 0.4), (0.345, 0.492, -0.5))])
    m.add('stone-dark', geo(lathe([(0, 0.02), (0.44, 0.02)], 20)).xf(M))
    m.add('lit-water', geo(lathe([(0.465, 0.33), (0.462, 0.345), (0, 0.345)], 24)).xf(M))
    foam = once('suds', kit.suds)
    lay(m, 'stone-petal-white', foam, [M @ place(-0.14, 0.346, 0.16, 20, (0.44, 0.42, 0.40)), M @ place(0.10, 0.344, -0.22, 130, (0.36, 0.34, 0.30)), M @ place(-0.28, 0.345, -0.14, 250, (0.22, 0.26, 0.22)), M @ place(0.30, 0.345, 0.16, 300, (0.20, 0.22, 0.17))])
    over = [(0.30, 0.20), (0.345, 0.30), (0.405, 0.395), (0.440, 0.447), (0.415, 0.505), (0.34, 0.528), (0.25, 0.545), (0.16, 0.560), (0.10, 0.575)]      # a sheet left half in the water, over the rim
    m.add(CREAM, geo(square.drape(over, 0.44, 3, 0.030, 4, 0.010, 9)).xf(M @ rot('y', 8)))
    B = M @ place(0.27, 0.10, -0.10, 250) @ rot('x', -17)              # the board, its foot in the water
    b.build(WORN, [bar((s * 0.135, 0, 0), (s * 0.135, 0.62, 0), 0.036, 0.024) for s in (-1, 1)] + [bar((-0.15, 0.575, 0), (0.15, 0.575, 0), 0.030, 0.075, about=(0, 1, 0)), bar((-0.12, 0.10, 0), (0.12, 0.10, 0), 0.026, 0.05, about=(0, 1, 0))], 'shell', B)
    wave = [(0.012 * math.sin(k * math.pi / 2) if k % 2 else 0.0, 0.12 + 0.035 * k) for k in range(13)]
    m.add('stone-copper', geo(loft([[(x, y, z + 0.004) for z, y in wave] + [(x, y, z - 0.004) for z, y in wave[::-1]] for x in (-0.120, 0.120)])).xf(B))
    paddle = lambda: loft([[(w * math.cos(a), y, t * math.sin(a)) for a in [TAU * k / 8 for k in range(8)]] for y, w, t in ((0, 0.055, 0.012), (0.24, 0.056, 0.016), (0.32, 0.015, 0.014), (0.70, 0.016, 0.016))])
    m.add(WORN, geo(paddle()).xf(M @ place(-0.56, 0.0, 0.18, 100) @ rot('x', -13)))
    for x, z, s in ((-0.62, -0.30, 0.9),):                             # soap in its crock
        m.add('stone-clay', geo(lathe([(0.062, 0), (0.080, 0.03), (0.078, 0.075), (0.088, 0.090), (0.066, 0.075), (0, 0.070)], 10)).xf(M @ shift(x, 0, z) @ size(s)))
        m.add('stone-wax', geo(lathe([(0.055, 0.068), (0.040, 0.090), (0, 0.094)], 7)).xf(M @ shift(x, 0, z) @ size(s)))


# -- the packing

def packing():
    """Two ways to send the same goods: nailed crates all of one size, each jar in its own straw, stacked true and marked; and beside them whatever
    came to hand, in sacks, or corded into one bale. Between the two a post with a steelyard and the reckoning."""
    m = tkit.Model('packing')
    b = kit.Lay(m, 'packing')
    b.build(DARK, [bar((-1.97, 0.035, z), (-0.40, 0.035, z), 0.09, 0.07) for z in (-0.20, 0.20)])
    b.build(GREY, [bar((-1.90 + 0.245 * k, 0.082, -0.31), (-1.90 + 0.245 * k, 0.082, 0.31), 0.17, 0.022) for k in range(7)])
    at = [place(-1.55 + 0.76 * (k % 2) + 0.012 * (-1) ** (k // 2), 0.095 + 0.425 * (k // 2), 0.012 * (-1) ** k, (1.2, -0.8, 179, 181.5, -1.6, 2.2)[k]) for k in range(6)] + [place(-0.62, 0.0, 0.88, 92), place(-1.6, 0.0, 1.05, 12)]
    kit.crates(m, list(zip((WORN, GREY, WORN, WORN, GREY, WORN, WORN, GREY), at)))
    lid = once('crate-lid', kit.crate_lid)
    lay(m, WORN, lid, [place(-1.02, 0.03, 0.60, 4) @ rot('x', -72) @ shift(0, 0, -0.27)])
    lay(m, GREY, lid, [place(-2.02, 0.03, 0.55, 14) @ rot('x', -76) @ shift(0, 0, -0.27)])
    full = [at[4], at[5], at[6], at[7]]
    lay(m, STRAW, once('straw-bed', kit.straw_bed), [M @ shift(0, h, 0) @ size(0.68, 0.7, 0.48) for M, h in zip(full, (0.30, 0.30, 0.27, 0.22))])
    kit.strewn(m, [(*(M @ np.array([x, h + 0.02, z, 1.0]))[:3], 0.9) for M, h in zip(full, (0.31, 0.31, 0.28, 0.23)) for x, z in ((-0.15, 0.05), (0.14, -0.04))])
    kit.strewn(m, [(-0.1, 0.0, 1.25, 1.2), (-1.0, 0.0, 1.35, 1.0), (-2.2, 0, 1.2, 1.3), (0.2, 0, 0.7, 1.0), (1.5, 0.0, 1.05, 1.1), (1.1, 0, 0.9, 1.0)])
    kinds = (('crock', 'stone-glaze-honey'), ('jug', 'stone-glaze-green'), ('vase', 'stone-glaze-blue'), ('honey', 'stone-glaze-honey'), ('crock', 'stone-clay'))
    folk = (('round', 'c', 'cork'), ('gourd', 'm', 'cork'), ('gourd', 'a', 'cork'), ('round', 'g', 'cork'), ('gourd', 'v', 'cork'))
    for c, (M, h) in enumerate(zip(full, (0.27, 0.27, 0.24, 0.19))):
        for k, (x, z) in enumerate(((-0.24, -0.11), (0.0, -0.12), (0.23, -0.09), (-0.22, 0.11), (0.03, 0.12), (0.25, 0.12))):
            if (c, k) in ((0, 5), (3, 1), (3, 4), (2, 3)):
                continue
            kind, mat = kinds[(k + 2 * c) % 5]
            s = 0.95 if kind != 'honey' else 1.5
            b.put(kind, x, h - 0.02, z, None, s * b.some(0.92, 1.0) * (0.72 if kind == 'vase' else 0.80 if kind == 'jug' else 1.0), mat, 'day', b.some(-7, 7), b.some(-7, 7), M=M)
            if kind == 'honey':
                b.put('cap', x, h - 0.02, z, None, s * 0.96, None, 'day', M=M)
            p = M @ np.array([x, h, z, 1.0])
            shape, paint, stop = folk[(k * 2 + c) % 5]
            market.bottle(b, shape, *p[:3], 1.12 + 0.15 * (k % 2), market.PAINTS[paint], stop, paper=False, yaw=0, lean=b.some(-7, 7))
    marks = {'jar': [], 'ring': []}
    for k, mark in ((0, 'jar'), (1, 'ring'), (2, 'ring'), (3, 'jar'), (4, 'jar'), (5, 'jar'), (7, 'ring')):
        marks[mark].append(at[k] @ rot('y', 180 if k in (2, 3) else 0) @ shift(0.05 * (-1) ** k, 0, 0.2675))
    marks['jar'].append(at[6] @ rot('y', 270) @ shift(0, 0, 0.3675))
    lay(m, 'stone-soot', once('mark-jar', kit.stencil, kit.amphora_mark), marks['jar'])
    lay(m, 'stone-soot', once('mark-ring', kit.stencil, kit.ring_mark), marks['ring'])
    # what came to hand
    sack, cord = once('sack-tied', kit.sack_tied), once('neck-cord', kit.neck_cord)
    sacks = [place(0.72, 0, -0.14, 20), place(1.24, 0, 0.06, 130, 0.94), place(1.05, 0.50, -0.20, 200) @ rot('z', 74) @ shift(0.02, -0.22, 0) @ size(0.86)]
    lay(m, 'stone-cloth-ochre', sack, sacks[:2])
    lay(m, 'stone-rope', sack, sacks[2:])
    lay(m, ROPE, cord, sacks)
    G = place(1.83, 0, -0.05)
    m.add(BROWN, geo(kit.bale_of_goods()).xf(G))
    loop = lambda x: loft([[(x + 0.010 * math.cos(q), 0.31 + (0.287 + 0.010 * math.sin(q)) * math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a)), (0.347 + 0.010 * math.sin(q)) * math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a))) for q in (0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3)] for a in [TAU * (k + 0.5) / 16 for k in range(16)]], loop=True)
    m.add(ROPE, geo(join(loop(-0.17), loop(0.17), tube([(-0.36, 0.33, 0.0), (-0.345, 0.60, 0.02), (-0.17, 0.612, 0.03), (0.0, 0.628, 0.0), (0.17, 0.612, -0.02), (0.345, 0.60, 0.0), (0.36, 0.33, 0.0)], 0.011, 3))).xf(G))
    lay(m, ROPE, once('knot', kit.knot), [G @ place(-0.17, 0.617, 0.03, 30) @ rot('x', -80), G @ place(0.17, 0.617, -0.02, 80) @ rot('x', -80), G @ place(-0.17, 0.40, 0.362)])
    m.add('stone-paper', geo(block(-0.07, 0.07, -0.05, 0.05, 0, 0.003, bevel=0)).xf(G @ shift(0.03, 0.42, 0.372) @ rot('z', -6)))
    m.add('stone-soot', geo(join(*[block(-0.052, 0.035 - 0.02 * (k % 2), 0.028 - 0.022 * k, 0.033 - 0.022 * k, 0.003, 0.0036, bevel=0) for k in range(4)])).xf(G @ shift(0.03, 0.42, 0.372) @ rot('z', -6)))
    square.basket(m, place(0.52, 0, 0.72, 30), 0.21, 0.20)
    m.add('stone-fruit-gold', kit.heap_of(13, 0.15, 0.045, 0.06).xf(shift(0.52, 0.19, 0.72)), 'day')
    m.add('stone-fruit-rose', kit.balls([(0.10, 0.045, 0.02, 0.044), (-0.05, 0.075, 0.07, 0.040), (0.0, 0.055, -0.11, 0.043)]).xf(shift(0.52, 0.19, 0.72)), 'day')
    b.put('moss', 0.52, 0.19, 0.72, None, (0.185, 0.16, 0.185), None, 'night')
    market.mushrooms(b, [(0.46, 0.70, 1.15), (0.58, 0.79, 0.85), (0.57, 0.64, 0.7), (0.44, 0.82, 0.6)], 0.195)
    lay(m, 'stone-clay', once('w-amphora', kit.amphora), place(1.62, 0.135, 0.93, 100) @ rot('x', 86) @ size(0.92))
    # the steelyard on its post
    b.build(WORN, [bar((0.12, 0, -0.50), (0.12, 1.98, -0.50), 0.10, 0.10), bar((0.12, 1.86, -0.52), (0.12, 1.86, 0.24), 0.065, 0.075), bar((0.12, 1.48, -0.47), (0.12, 1.83, -0.08), 0.045, 0.05)])
    b.build(DARK, [bar((0.12, 0.03, -0.80), (0.12, 0.03, -0.12), 0.09, 0.06), bar((-0.18, 0.03, -0.50), (0.42, 0.03, -0.50), 0.09, 0.06)])
    steelyard(m, b, place(0.12, 1.80, 0.17, 78))
    walls.tally(m, place(0.12, 1.15, -0.448) @ size(0.86))
    b.done()
    return m


def steelyard(m, b, H):
    """A Roman balance hung by its short arm: goods on a hook, a bronze weight slid along the long arm to where they are even."""
    A = H @ shift(0, -0.13, 0) @ rot('z', -5)
    m.add('stone-bronze', geo(join(tube([(-0.12, 0, 0), (-0.10, 0, 0), (0.0, 0, 0), (0.44, 0, 0), (0.455, 0, 0)], [0.012, 0.009, 0.0105, 0.0065, 0.011], 5))).xf(A))
    link = once('w-hook', lambda: tube(curve([(0, 0, 0), (0, -0.05, 0), (0.024, -0.085, 0), (0, -0.108, 0), (-0.022, -0.088, 0)], 1), 0.0060, 3, caps=False))
    lay(m, IRON, link, [H @ shift(0, 0.0, 0) @ size(1.1), A @ shift(-0.11, -0.005, 0), A @ shift(0.305, 0.0, 0) @ size(0.55), H @ shift(0, 0.06, 0) @ rot('x', 180) @ size(0.5)])
    m.add('stone-bronze', geo(lathe([(0, -0.10), (0.022, -0.095), (0.036, -0.07), (0.034, -0.045), (0.014, -0.022), (0, 0)], 9)).xf(A @ shift(0.305, -0.055, 0)))
    lay(m, 'stone-leather', once('sack-tied', kit.sack_tied), A @ shift(-0.11, -0.40, 0) @ size(0.45, 0.46, 0.45))
    m.add(ROPE, geo(tube([(-0.11, -0.10, 0), (-0.112, -0.16, 0.0)], 0.006, 4)).xf(A))


# -- the well

def kerb_ring():
    """The kerb's top, one ring of stone: its inner lip cut into grooves where a hundred years of rope have run, its edge worn round."""
    prof = [(0.60, 0.74), (0.573, 0.76), (0.574, 0.850), (0.62, 0.876), (0.90, 0.872), (0.957, 0.840), (0.955, 0.750), (0.905, 0.735)]
    ruts = [(0.10, 0.030, 0.055), (0.33, 0.045, 0.050), (0.62, 0.022, 0.045), (math.pi - 0.18, 0.038, 0.055), (math.pi + 0.22, 0.026, 0.05), (-0.42, 0.016, 0.04)]
    seg, rings = 40, []
    for j in range(seg):
        a = TAU * j / seg
        rut = sum(d * math.exp(-((math.atan2(math.sin(a - at), math.cos(a - at))) / w) ** 2) for at, d, w in ruts)
        ring = []
        for q, y in prof:
            if 0.80 < y and q < 0.70:
                q, y = q + rut * (1.2 if y < 0.87 else 0.6), y - rut * (0.7 if q < 0.60 else 0.35)
            y += 0.004 * math.sin(3 * a + 1) + (0.0035 * math.sin(11 * a) if y > 0.85 else 0)
            ring.append((q * math.sin(a), y, q * math.cos(a)))
        rings.append(ring)
    return square.soft(geo(loft(rings, loop=True)))


def kerb_stone(k):
    """One stone of the kerb's courses, bent to the ring: 1 rad would be its whole turn, so it is laid by turning alone. 30 degrees less a joint."""
    r, rings = tkit.rng(('kerb-stone', k)), []
    n, half = 3, math.radians(14.5)
    for i in range(n + 1):
        a = -half + 2 * half * i / n
        c = 0.020 if i in (0, n) else 0.008 + 0.006 * r.random()
        out = 0.918 + 0.010 * (r.random() - 0.5) - (0.010 if i in (0, n) else 0)
        rings.append([(q * math.sin(a), y, q * math.cos(a)) for q, y in ((0.62, 0.0), (out - c, 0.0), (out, c), (out, 1 - 1.3 * c), (out - c, 1.0), (0.62, 1.0))])
    return loft(rings)


def pail_stave():
    return prism([(-0.0335, 0.108), (0.0335, 0.108), (0.036, 0.121), (-0.036, 0.121)], 0.0, 0.24, 'y', 0.0)


def well():
    """A round kerb of three courses under a ring that ropes have cut, a drum to wind on under a roof of shingles, and water a man's length down
    that lights itself after hours."""
    m = tkit.Model('well')
    b = kit.Lay(m, 'well')
    r = b.r
    stones = [[], []]
    for j, (y, h) in enumerate(((-0.06, 0.30), (0.24, 0.27), (0.51, 0.235))):
        for k in range(12):
            stones[int(r.random() * 2)].append(rot('y', 30 * k + 15 * (j % 2) + 4 * j) @ shift(0, y, 0) @ size(1, h * near(r, 0.965, 1.0), 1) @ size(near(r, 0.99, 1.012), 1, near(r, 0.99, 1.012)))
    for k, at in enumerate(stones):
        lay(m, 'stone-travertine', once('kerb-stone-%d' % k, kerb_stone, k), at)
    m.add('stone-travertine', once('kerb-ring', kerb_ring))
    m.add('stone-tufa', geo(lathe([(0.615, 0.80), (0.625, 0.0)], 30)).xf(np.eye(4)))
    m.add('stone-dark', geo(lathe([(0.880, 0.72), (0.880, -0.02)], 30)))                                    # what shows in the joints
    m.add('lit-water', geo(lathe([(0.63, 0.11), (0, 0.11)], 24)))
    for k in range(9):                                                 # the flags round its foot, trodden and out of level
        a, w = 40 * k + 7, near(r, 0.60, 0.74)
        lay(m, 'stone-tufa' if k % 3 == 1 else 'stone-travertine', once('well-flag', walls.stone, 0.67, 0.09, 0.47, 'well', 2, 1.2, 0.012), rot('y', a) @ shift(0, -0.045, 0.87) @ rot('x', near(r, -1, 2)) @ rot('y', near(r, -4, 4)) @ size(w / 0.67, near(r, 0.85, 1.15), 1))
    moss = [(math.radians(a), y, q, s) for a, y, q, s in ((200, 0.02, 0.93, 0.17), (232, 0.03, 0.93, 0.12), (150, 0.0, 0.98, 0.14), (300, 0.0, 1.0, 0.13))]
    lay(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), [shift(q * math.sin(a), y + 0.02, q * math.cos(a)) @ rot('y', math.degrees(a)) @ size(s * 1.3, 0.11, s * 0.7) for a, y, q, s in moss])
    lay(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), [rot('y', a) @ shift(0, y, 0.914) @ rot('x', 90) @ size(s, 0.05, s * 0.8) for a, y, s in ((204, 0.25, 0.10), (217, 0.51, 0.07))])
    # the frame
    for s in (-1, 1):
        b.build(WORN if s < 0 else GREY, [bar((s * 1.05, -0.1, 0), (s * 1.05, 2.34, 0.01), 0.15, 0.13)])
        b.build(WORN, [bar((s * 1.05, 2.33, -0.72), (s * 1.05, 2.33, 0.72), 0.085, 0.10), bar((s * 1.05, 1.86, 0.05), (s * 1.05, 2.27, 0.44), 0.05, 0.06), bar((s * 1.05, 1.86, -0.05), (s * 1.05, 2.27, -0.44), 0.05, 0.06)])
        b.build(DARK, [bar((s * 1.05, 2.38, 0), (s * 1.05, 2.80, 0), 0.08, 0.08)])
        b.build(WORN, [bar((s * 1.05, 2.31, 0.78 * t), (s * 1.05, 2.84, 0.0), 0.06, 0.08) for t in (-1, 1)])
    b.build(GREY, [bar((-1.30, 2.36, s * 0.70), (1.30, 2.36, s * 0.70), 0.06, 0.05) for s in (-1, 1)] + [bar((-1.30, 2.60, s * 0.36), (1.30, 2.60, s * 0.36), 0.05, 0.04) for s in (-1, 1)])
    pitch = math.degrees(math.atan2(0.56, 0.80))
    for a in (0, 180):
        kit.shingled(m, (GREY, WORN, GREY, 'stone-timber-dark'), shift(0, 2.875, 0) @ rot('y', a) @ rot('x', pitch), -1.38, 1.38, 1.02, 0.235, 4, ('well', a), high=0.46)
        m.add(DARK, geo(block(-1.36, 1.36, -0.012, 0.004, 0.0, 0.97, bevel=0)).xf(shift(0, 2.875, 0) @ rot('y', a) @ rot('x', pitch)))
        b.build(WORN, [bar((-1.40, 2.895, 0.055 * (1 if a else -1)), (1.40, 2.90, 0.055 * (1 if a else -1)), 0.13, 0.022, about=(0, 0.8, 0.57 * (1 if a else -1)))])
    lay(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), [shift(0, 2.875, 0) @ rot('x', pitch) @ shift(x, 0.045, z) @ size(s, 0.12, s * 0.7) for x, z, s in ((-1.05, 0.93, 0.15), (0.35, 0.80, 0.11), (1.10, 0.97, 0.12))] + [shift(0, 2.875, 0) @ rot('y', 180) @ rot('x', pitch) @ shift(x, 0.045, z) @ size(s, 0.12, s * 0.7) for x, z, s in ((-0.9, 0.9, 0.16), (0.2, 0.95, 0.13))])
    # the windlass
    drum = turn(lathe([(0.038, -0.985), (0.038, -0.60), (0.150, -0.595), (0.150, -0.545), (0.110, -0.535), (0.110, 0.535), (0.150, 0.545), (0.150, 0.595), (0.052, 0.60), (0.038, 0.62), (0.038, 1.12), (0, 1.12)], 13), 'z', -90)
    m.add(WORN, move(drum, 0, 1.6, 0))
    coil = once('w-coil', lambda: turn(market.torus(0.122, 0.0160, 14, 4), 'z', 86))
    lay(m, ROPE, coil, [shift(-0.26 + 0.034 * k, 1.6, 0) @ rot('x', 47 * k) for k in range(12)] + [shift(-0.05 + 0.034 * k, 1.6, 0) @ rot('x', 31 * k) @ size(1, 1.20, 1.20) for k in range(3)])
    m.add(IRON, geo(tube(curve([(1.10, 1.6, 0), (1.21, 1.6, 0), (1.245, 1.575, 0.012), (1.25, 1.42, 0.085), (1.255, 1.31, 0.135), (1.30, 1.285, 0.147), (1.34, 1.285, 0.147)], 1), 0.0135, 7)))
    m.add('stone-wood-red', move(turn(lathe([(0.017, 0.0), (0.021, 0.04), (0.021, 0.15), (0, 0.158)], 7), 'z', -90), 1.325, 1.285, 0.147))
    x, z = 0.045, 0.136
    m.add(ROPE, tube([(x, 1.6, z), (x, 1.36, z + 0.002), (x + 0.004, 1.13, z)], 0.0135, 4, caps=False))
    lay(m, ROPE, once('knot', kit.knot), [shift(x, 1.135, z) @ size(1.4), shift(x + 0.01, 1.105, z) @ rot('y', 80) @ size(1.2)])
    P = place(x, 0.80, z, 20) @ rot('x', 3)
    m.add('lit-water', geo(lathe([(0.123, 0.170), (0, 0.170)], 11)).xf(P))
    for Q in (P, place(1.27, 0.045, 0.72, 200), place(1.62, -0.03, 0.42, 60) @ rot('x', 88) @ shift(0, 0.06, 0.13)):      # one on the rope, one set down, one kicked over
        lay(m, GREY, once('w-pail', kit.pail), Q)
        lay(m, IRON, once('w-pail-iron', kit.pail_iron), Q)
    m.add('stone-glass', geo(trades.sheet(lambda u, v: ((1.02 + u, 0.052, 0.60 + v), (0, 1, 0)), lambda a: 0.30, 3, (0.6, 1.0), 22, 0.45, 0.012)))  # what has been slopped
    lay(m, 'stone-clay', once('w-jug', kit.jug), place(-0.70, 0.872, 0.34, 160))                                                                    # stood on the kerb while somebody talks
    # after hours: small caps up the inside of the shaft and along its foot, and the lantern under the roof
    b.done()
    glow = kit.Lay(m, 'well-night')
    for k, (a, y, s) in enumerate(((160, 0.50, 0.9), (176, 0.38, 1.2), (188, 0.55, 0.8), (205, 0.42, 1.0), (150, 0.30, 1.1), (222, 0.56, 0.7))):
        M = rot('y', a) @ shift(0, y, 0.612) @ rot('x', -58)
        glow.put('stalk', 0, 0, 0, 0, s * 0.75, None, 'night', M=M)
        glow.put('bonnet', 0, 0, 0, 0, s * 0.75, ('lit-cyan', 'lit-violet', 'lit-magenta')[k % 3], 'night', M=M)
    market.mushrooms(glow, [(-0.92, -0.62, 1.2), (-1.02, -0.52, 0.8), (-0.86, -0.74, 0.7), (-1.06, 0.40, 0.9), (-1.12, 0.30, 0.6)], 0.03, ('c', 'c', 'v'))
    fronts.lantern(m, place(-0.52, 2.26, 0.05, 20), 'night', 143.0, size=0.85, kind=1)
    m.add(IRON, tube([(-0.52, 2.27, 0.05), (-0.52, 2.58, 0.03)], 0.006, 5), 'night')
    glow.done()
    return m


# -- the hen house

def coop():
    """A hen house on legs: framed and boarded, thatched, its hatch drawn up over the ramp, a door to clean it by, and a row of nest boxes on its
    end with the lid thrown back on straw and eggs. After hours some of what lies there is not a hen's."""
    m = tkit.Model('coop')
    b = kit.Lay(m, 'coop')
    r = b.r
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.build(DARK, [bar((sx * 0.76, 0.02, sz * 0.51), (sx * 0.76, 1.42, sz * 0.51), 0.085, 0.085)])
            lay(m, 'stone-tufa', once('field-stone-0', kit.field_stone, 0), place(sx * 0.76, 0.0, sz * 0.51, 50 * sx + 30 * sz, (0.32, 0.12, 0.30)))
    b.build(WORN, [bar((-0.84, 0.735, s * 0.53), (0.84, 0.735, s * 0.53), 0.055, 0.075) for s in (-1, 1)] + [bar((s * 0.78, 0.735, -0.53), (s * 0.78, 0.735, 0.53), 0.055, 0.075) for s in (-1, 1)] + [bar((-0.84, 1.40, s * 0.53), (0.84, 1.40, s * 0.53), 0.055, 0.07) for s in (-1, 1)] + [bar((-0.72, 0.36, s * 0.51), (0.72, 0.30, s * 0.51), 0.04, 0.05) for s in (-1,)])
    m.add('stone-dark', block(-0.74, 0.74, 0.76, 1.40, -0.49, 0.47, bevel=0))
    edge, cut = -0.72, []
    while edge < 0.715:                                                # boards of three widths and three woods, the hatch cut through them
        w = min(near(r, 0.125, 0.19), 0.72 - edge)
        cut.append((edge + 0.003, edge + w - 0.003))
        edge += w
    for k, (a, e) in enumerate(cut):
        mid, wood, z = (a + e) / 2, (WORN, GREY, WORN)[int(r.random() * 3)], 0.505 + 0.006 * r.random()
        if abs(mid) < 0.19:
            b.build(wood, [bar((mid, 1.13, z), (mid, 1.375, z), e - a, 0.020, about=(0, 0, 1))])
        else:
            b.build(wood, [bar((mid, 0.77, z), (mid, 1.375, z), e - a, 0.020, about=(0, 0, 1))])
        b.build(wood, [bar((mid, 0.77, -z), (mid, 1.375, -z), e - a, 0.020, about=(0, 0, 1))])
    for s in (-1, 1):                                                   # the two ends, laid level, up into the gable
        for k in range(8):
            y = 0.81 + 0.135 * k
            half = 0.47 if y < 1.40 else max(0.0, 0.47 * (1 - (y - 1.38) / 0.56))
            if half > 0.06:
                b.build((GREY, WORN, WORN)[int(r.random() * 3)], [bar((s * (0.752 + 0.004 * (k % 2)), y, -half), (s * (0.752 + 0.004 * (k % 2)), y, half), 0.020, 0.128, about=(0, 1, 0))])
    # the door on the front's right, shut; the hatch, up
    D = shift(0.45, 0.80, 0.530)
    b.build(WORN, [bar((-0.085 + 0.17 * k, 0, 0), (-0.085 + 0.17 * k, 0.53, 0), 0.162, 0.018, about=(0, 0, 1)) for k in range(2)], 'shell', D)
    b.build(DARK, [bar((-0.165, y, 0.016), (0.165, y, 0.016), 0.016, 0.055, about=(0, 1, 0)) for y in (0.09, 0.44)], 'shell', D)
    strap = once('back-strap', strap_)
    lay(m, IRON, strap, [D @ shift(0.185, y, 0.024) @ rot('z', 180) @ rot('x', 180) @ size(0.40, 0.62, 0.6) for y in (0.09, 0.44)])
    m.add(IRON, geo(join(move(ball(0.016, (0, 0, 0), 1), -0.135, 0.265, 0.022), block(-0.24, -0.12, 0.255, 0.275, 0.026, 0.034, bevel=0.002))).xf(D))
    b.build(DARK, [bar((s * 0.185, 0.78, 0.545), (s * 0.185, 1.41, 0.545), 0.030, 0.034) for s in (-1, 1)])
    b.build(GREY, [bar((s * 0.085, 1.10, 0.540), (s * 0.085, 1.42, 0.540), 0.165, 0.014, about=(0, 0, 1)) for s in (-1, 1)])
    b.build(DARK, [bar((-0.15, 1.16, 0.552), (0.15, 1.16, 0.552), 0.014, 0.04, about=(0, 1, 0))])
    m.add(ROPE, tube([(0, 1.17, 0.56), (0.01, 1.30, 0.575), (0.0, 1.47, 0.62)], 0.005, 4))
    kit.strewn(m, [(-0.05, 0.775, 0.50, 0.8), (0.06, 0.775, 0.53, 0.7)])
    # the ramp
    R = shift(0, 0.755, 0.555) @ rot('x', 39.5)
    b.build(WORN, [bar((s * 0.070, 0, 0), (s * 0.070, 0, 1.16), 0.134, 0.026, about=(0, 1, 0)) for s in (-1, 1)], 'shell', R)
    b.build(GREY, [bar((-0.135, 0.022, 0.12 + 0.155 * k), (0.135, 0.022, 0.12 + 0.155 * k), 0.026, 0.020, about=(0, 1, 0)) for k in range(7)], 'shell', R)
    # the nest boxes
    b.build(WORN, [bar((x, 0.80, -0.43), (x, 0.80, 0.43), 0.26, 0.020, about=(0, 1, 0)) for x in (0.93,)] + [bar((1.055, 0.885, -0.43), (1.055, 0.885, 0.43), 0.020, 0.17, about=(0, 1, 0))])
    b.build(GREY, [bar((0.77, 0.89, z), (1.045, 0.89, z), 0.018, 0.18, about=(0, 1, 0)) for z in (-0.425, -0.142, 0.142, 0.425)])
    b.build(WORN, [bar((0.785 + 0.030 * k, 1.045 + 0.13 * k, -0.45), (0.785 + 0.030 * k, 1.045 + 0.13 * k, 0.45), 0.125, 0.016, about=(1, -0.22, 0)) for k in range(2)])
    lay(m, IRON, strap, [shift(0.822, 1.0, z) @ rot('z', 77) @ rot('x', 90) @ size(0.32, 0.5, 0.5) for z in (-0.30, 0.30)])
    b.build(DARK, [bar((0.80, 0.62, z), (1.02, 0.79, z), 0.035, 0.035) for z in (-0.38, 0.38)])
    lay(m, STRAW, once('straw-bed', kit.straw_bed), [shift(0.91, 0.865, z) @ size(0.24, 0.6, 0.26) for z in (-0.283, 0.0, 0.283)])
    kit.strewn(m, [(0.91, 0.865, z + d, 0.55) for z in (-0.283, 0.0, 0.283) for d in (-0.05, 0.06)])
    egg = once('w-egg', lambda: square.soft(geo(lathe([(0, 0), (0.012, 0.0025), (0.0205, 0.013), (0.0215, 0.026), (0.0145, 0.044), (0.006, 0.0515), (0, 0.053)], 10))))
    clutch = [(0.90, -0.30, 80), (0.94, -0.27, 70), (0.90, -0.25, 95), (0.90, 0.02, 85), (0.95, 0.0, 75), (0.93, 0.27, 80), (0.89, 0.30, 100), (0.95, 0.31, 60), (0.91, 0.335, 90)]
    lay(m, 'stone-horn', egg, [place(x, 0.900, z, 47 * k) @ rot('x', t) for k, (x, z, t) in enumerate(clutch) if k % 3], 'shell')
    lay(m, 'stone-skin', egg, [place(x, 0.900, z, 47 * k) @ rot('x', t) for k, (x, z, t) in enumerate(clutch) if k % 3 == 0], 'day')
    lay(m, 'lit-phial-cyan', egg, [place(x, 0.895, z, 47 * k) @ rot('x', 20) @ size(1.7) for k, (x, z, t) in enumerate(clutch) if k in (3,)], 'night')
    lay(m, 'lit-phial-magenta', egg, [place(0.94, 0.895, -0.09, 0) @ rot('x', 25) @ size(1.5), place(0.90, 0.895, 0.32, 0) @ rot('x', 25) @ size(1.5)], 'night')
    # the roof
    pitch, slope = math.degrees(math.atan2(0.62, 0.86)), math.hypot(0.62, 0.86)
    for a in (0, 180):
        kit.thatched(m, shift(0, 1.985, 0) @ rot('y', a) @ rot('x', pitch), -1.06, 1.06, slope, 4, ('coop', a), thick=0.95)
        m.add(DARK, geo(block(-1.0, 1.0, -0.035, 0.0, 0.0, slope - 0.05, bevel=0)).xf(shift(0, 1.985, 0) @ rot('y', a) @ rot('x', pitch)))
    ridge_roll(m, 1.10, 2.045, 0.085, 7)
    # a trough of two boards with grain in it, and what has been scratched out of it
    Q = place(0.66, 0, 1.14, 12)
    b.build(WORN, [bar((-0.27, 0.075, s * 0.045), (0.27, 0.075, s * 0.045), 0.018, 0.12, about=(0, 1, 0.75 * s)) for s in (-1, 1)], 'shell', Q)
    b.build(GREY, [bar((s * 0.275, 0.0, 0), (s * 0.275, 0.14, 0), 0.21, 0.020, about=(1, 0, 0)) for s in (-1, 1)], 'shell', Q)
    lay(m, 'stone-cheese', once('straw-bed', kit.straw_bed), [Q @ shift(0, 0.095, 0) @ size(0.52, 0.18, 0.10)])
    kit.strewn(m, [(near(r, -0.7, 0.9), 0.0, near(r, 0.5, 1.5), near(r, 0.8, 1.3)) for _ in range(4)])
    b.done()
    return m


def ridge_roll(m, half, y, r0, count, z=0.0):
    """What closes a thatched ridge: a long roll of straw, bound down under hazel spars that cross over it."""
    n = 9
    m.add(STRAW, loft([[(x, y + 0.014 * math.sin(5 * x) + r0 * (1.0 if math.sin(a) > 0 else 0.6) * math.sin(a) * (1 + 0.08 * (-1) ** (i + k)), z + 1.45 * r0 * math.cos(a)) for k, a in enumerate([TAU * j / 8 for j in range(8)])] for i, x in enumerate(np.linspace(-half, half, n))]))
    spar = []
    for k in range(count):
        x = -half + 0.16 + (2 * half - 0.32) * k / (count - 1)
        for s in (-1, 1):
            spar.append(((x - 0.09 * s, y + r0 + 0.012, z), (x + 0.11 * s, y - 0.10, z + 1.9 * r0)))
            spar.append(((x - 0.09 * s, y + r0 + 0.012, z), (x + 0.11 * s, y - 0.10, z - 1.9 * r0)))
    poles(m, 'stone-bark', spar, 0.0085)


# -- the hens

COATS = (('stone-fur-tan', 'stone-fruit-gold', 'stone-fur-brown'), ('stone-cloth-cream', 'stone-fur-white', 'stone-fur-grey'), ('stone-fur-brown', 'stone-fur-tan', 'stone-fur-black'))      # body, hackles, tail


def hens(at):
    """The hens, in the town's frame: at is [(x, z, yaw, pose)]. Standing with her head up, pecking, walking with a foot lifted; the second of them is
    the cock."""
    m = tkit.Model('hens')
    body, wing, leg, thigh, head, bill = once('hen-body', kit.hen_body), once('hen-wing', kit.wing), once('hen-leg', kit.hen_leg), once('hen-thigh', kit.hen_thigh), once('hen-head', kit.hen_head), once('hen-beak', kit.beak)
    up = once('hen-neck-up', kit.hen_neck, [(0, 0.020, 0.075), (0, 0.075, 0.125), (0, 0.140, 0.142), (0, 0.185, 0.150)])
    down = once('hen-neck-down', kit.hen_neck, [(0, 0.010, 0.095), (0, -0.040, 0.165), (0, -0.125, 0.205), (0, -0.178, 0.222)])
    tails, combs = (once('hen-tail', kit.plumes, 0.85, 5), once('cock-tail', kit.plumes, 1.75, 5)), (once('hen-comb', kit.comb, 0.75), once('cock-comb', kit.comb, 1.5))
    for k, (x, z, yaw, pecks) in enumerate(at):
        cock = k == 1
        coat, hackle, tail = ('stone-fur-black', 'stone-fur-fox', 'stone-scale-teal') if cock else COATS[(k * 2) % 3]
        pose = 'peck' if pecks else 'walk' if k == 4 else 'stand'
        H = place(x, 0, z, yaw, 1.22 if cock else 1.0 + 0.06 * (k % 3))
        tilt = {'peck': 20, 'walk': 4, 'stand': -7}[pose]
        A = H @ shift(0, 0.205, 0) @ rot('x', tilt)
        lay(m, coat, body, [A], 'day')
        lay(m, coat, wing, [A @ rot('z', -3), A @ np.diag([-1.0, 1.0, 1.0, 1.0]) @ rot('z', -3)], 'day')
        lay(m, tail, tails[cock], [A @ shift(0, 0.050, -0.125) @ rot('x', -12 if not pecks else -22)], 'day')
        lay(m, hackle, down if pecks else up, [A @ rot('x', 0 if pecks else -tilt)], 'day')
        L = A @ (shift(0, -0.186, 0.226) @ rot('x', 72) if pecks else rot('x', -tilt) @ shift(0, 0.197, 0.157) @ rot('y', 0 if cock else 14 * (-1) ** k))
        lay(m, hackle, head, [L], 'day')
        lay(m, 'stone-fruit-red', combs[cock], [L], 'day')
        lay(m, 'stone-beak', bill, [L], 'day')
        lay(m, 'stone-eye', once('hen-eye', ball, 0.0042, (0, 0, 0), 1), [L @ shift(s * 0.0215, 0.007, 0.007) for s in (-1, 1)], 'day')
        for s in (-1, 1):
            lift = pose == 'walk' and s > 0
            F = H @ shift(s * 0.040, 0.045 if lift else 0.0, 0.050 if lift else 0.012 * s) @ rot('x', 25 if lift else 0)
            lay(m, 'stone-beak', leg, [F], 'day')
            lay(m, coat, thigh, [H @ shift(s * 0.042, 0.078 + (0.02 if lift else 0), -0.012 + (0.02 if lift else 0.012 * s)) @ size(1.0, 0.9, 1.15)], 'day')
    return m
