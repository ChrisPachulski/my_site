# Behind the taverns: the washing on its lines, the packing by the wall, the well, the hen house and its hens. What the taverns' back wall carries is in
# backs_wall.py, the hay barn, the beds and the field in backs_field.py, and what they are all made with in backs_kit.py. Each function gives a
# tkit.Model in its own frame, front toward +z, or (where it says so) in the town's; districts/west.py places it.
import math

import numpy as np

import tkit
from districts import west_things as things
from polish import fronts, market, square, walls
from polish.west import backs_kit as kit
from polish.west.backs_field import field_wall, harvest, hay_barn, kitchen_bed, vineyard  # noqa: F401
from polish.west.backs_kit import DARK, GREY, IRON, ROPE, STRAW, WORN, bar, lay, near, once, poles, size
from polish.west.backs_wall import back_wall, jars, strap_, woodpile  # noqa: F401
from tkit import TAU, ball, block, geo, lathe, loft, move, place, rot, shift, tube, turn

CREAM, BLUE, OCHRE, CLOTH_RED, GREEN, BROWN = 'stone-cloth-cream', 'stone-cloth-blue', 'stone-cloth-ochre', 'stone-cloth-red', 'stone-cloth-green', 'stone-cloth-brown'
VIOLET, TEAL = 'stone-cloth-violet', 'stone-cloth-teal'


# -- the washing

def line_post():
    """A turned post, 2.2 m, square-shouldered where the cross-tree goes through."""
    return lathe([(0.066, -0.2), (0.066, 0.32), (0.050, 0.40), (0.048, 1.70), (0.060, 1.74), (0.056, 2.02), (0.030, 2.065), (0.044, 2.12), (0, 2.175)], 9)


def drying(length=7.2, post=2.02):
    """Two lines of washing side by side along x: the near one pinned square by somebody who smooths each hem, the far one thrown over as it came.
    A tub with a washboard, a basket of wet cloth, a bat to beat with. The third thing on the near line is in the laundress's hands."""
    m = tkit.Model('drying')
    b = kit.Lay(m, 'drying')
    top = post - 0.02
    sag = lambda x: top - 0.16 * 4 * ((abs(x) % (length / 2)) / (length / 2)) * (1 - (abs(x) % (length / 2)) / (length / 2))
    slope = lambda x: math.degrees(math.atan2(sag(x + 0.05) - sag(x - 0.05), 0.10))
    on = lambda x, z, dy=0.0, yaw=0.0: shift(x, sag(x) + dy, z) @ rot('z', slope(x)) @ rot('y', yaw)
    xs, feet = (-length / 2, 0.0, length / 2), []
    for k, x in enumerate(xs):
        for z in (0.75, -0.75):
            lay(m, (WORN, GREY, WORN)[k], once('line-post', line_post), [place(x, 0, z, 60 * k + 20 * z) @ rot('x', 0.8 * (-1) ** k)])
            b.build(DARK, [bar((x, 1.90, z - 0.30), (x, 1.90, z + 0.30), 0.055, 0.050)])                       # the cross-tree, braced from the post
            poles(m, WORN, [((x, 1.60, z + 0.03 * s), (x, 1.885, z + 0.235 * s)) for s in (-1, 1)], 0.014)
            for j in range(3):                                         # stones rammed round its foot
                a = 2.1 * j + k + z
                feet.append(place(x + 0.115 * math.sin(a), 0.0, z + 0.115 * math.cos(a), 60 * j, (0.15, 0.10, 0.12)))
    kit.lots(m, 'stone-tufa', once('field-stone-0', kit.field_stone, 0), feet)
    for z in (0.75, -0.75):
        kit.rope(m, [(x, sag(x), z) for x in np.linspace(-length / 2, length / 2, 9)])
        for s in (-1, 1):
            foot_ = (s * (length / 2 + 0.62), 0.05, z + 0.34 * (1 if z > 0 else -1))
            kit.rope(m, [(s * length / 2, 2.0, z), foot_])
            poles(m, WORN, [((foot_[0] + 0.03 * s, -0.10, foot_[2]), (foot_[0] - 0.05 * s, 0.17, foot_[2]))], 0.020)
    pegs = []

    def pin(x, z, wide, n=2):
        for i in range(n):
            pegs.append(on(x + wide * (i / (n - 1) - 0.5) * 0.95, z, 0.004, near(b.r, -25, 25)))
    kit.cloths(m, CREAM, [on(-2.72, 0.75), on(0.95, 0.75, 0, 180) @ size(1.0, 1.05, 0.8)])
    pin(-2.72, 0.75, 1.5, 3)
    pin(0.95, 0.75, 1.5, 4)
    for x, wide, front, back, mat in ((-2.66, 0.74, 0.88, 0.50, BLUE), (1.05, 0.78, 0.76, 0.62, OCHRE), (2.30, 0.58, 0.80, 0.42, GREEN)):      # the far line: blankets thrown over, no pegs, one side longer
        S = on(x, -0.75, 0.012, 3 * x)
        kit.cloths(m, mat, [S @ shift(0, 0, 0.016)], 1.5 * wide, 1.2 * front, 0.7, CREAM if mat != OCHRE else CLOTH_RED)
        kit.cloths(m, mat, [S @ rot('y', 180) @ shift(0, 0, 0.016)], 1.5 * wide, 1.2 * back, 0.6)
    for x, z, mat, trim in ((-1.62, 0.75, OCHRE, CREAM), (-0.42, -0.75, GREEN, OCHRE), (3.22, -0.75, CREAM, BLUE)):
        kit.cloths(m, mat, [on(x, z)], 0.44, 0.60, 0.36, trim)
        pin(x, z, 0.44)
    held = place(-0.95, 1.913, 0.80)        # the one she has in her hands: west.py's laundress holds its two corners
    kit.cloths(m, BLUE, [held], 0.50, 0.72, 0.36, CREAM)
    # by day a family's, after hours the folk's: the same cut, small, and a warmer for a dragon's tail
    gown = once('gown', lambda: kit.gown(0.235, 0.92, 0.27, seed=1))
    for x, z, mat, k in ((2.02, 0.75, CREAM, 1.0), (-1.42, -0.75, CLOTH_RED, 1.02), (2.70, 0.75, OCHRE, 0.58), (-0.22, 0.75, BLUE, 0.50)):
        lay(m, mat, gown, [on(x, z) @ size(k, k, 1)], 'day')
        pin(x, z, 0.36 * k)
    m.add(CLOTH_RED, geo(kit.gown(0.235, 0.92, 0.27, seed=1, part=(0.28, 0.44))).xf(on(2.02, 0.75)), 'day')
    for x, z, mat, k, tall in ((2.02, 0.75, VIOLET, 0.78, 0.50), (-1.42, -0.75, TEAL, 1.15, 0.62), (-0.22, 0.75, CLOTH_RED, 0.50, 0.46), (2.98, 0.75, OCHRE, 0.40, 0.36), (3.26, 0.75, 'stone-cloth-green', 0.36, 0.33)):
        lay(m, mat, gown, [on(x, z) @ size(k, tall, 1)], 'night')
    m.add(TEAL, geo(kit.tail_warmer()).xf(on(2.58, 0.75, 0.01)), 'night')
    m.add(OCHRE, [geo(kit.tail_warmer(part=(t, t + 0.20))).xf(on(2.58, 0.75, 0.01)) for t in (0.30,)], 'night')
    sock = once('sock', kit.sock)
    for mat, spots in ((CLOTH_RED, (3.02, 3.13)), (CREAM, (3.27, 3.36))):
        lay(m, mat, sock, [on(x, 0.75, 0.0, 14 * (-1) ** k) @ size(0.9) for k, x in enumerate(spots)], 'day')
    pegs += [on(x, 0.75) for x in (3.08, 3.32)]
    for P in pegs:
        b.build('stone-petal-white', [bar((0, -0.058, 0), (0, 0.040, 0), 0.018, 0.030)], 'shell', P)
    for a, c in (((-3.6, 2.10, 0.75), (0, 2.10, 0.75)), ((0, 2.10, 0.75), (3.6, 2.10, 0.75))):
        fronts.lamp_string(m, a, c, 0.10, 8)
    fronts.lantern(m, place(0.0, 1.86, 1.06, 12), 'night', 143.0, size=0.85, kind=1)                      # from the near cross-tree of the middle post: on the washing and on her
    washtub(m, b, place(2.6, 0, 2.0))
    kit.basket(m, place(1.2, 0, 1.75), 0.33, 0.27, False)    # and what has been through her hands
    for mat, spots in ((CREAM, ((-0.10, 0.30, 0.10, 20, 62), (0.12, 0.31, -0.06, 110, -66), (0.0, 0.35, 0.02, 200, 70))), (BLUE, ((-0.04, 0.33, -0.10, 290, 64),)), (CLOTH_RED, ((0.13, 0.33, 0.12, 50, -70),))):
        kit.cloths(m, mat, [place(1.2 + x, y, 1.75 + z, yaw) @ rot('x', tilt) @ shift(0, 0.16, 0) for x, y, z, yaw, tilt in spots], 0.42, 0.37, 0.9)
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
    turnings = [M @ rot('y', 18.0 * k) @ size(1, (1.32 if k in (4, 14) else 1.0) + 0.018 * (r.random() - 0.5), 1) for k in range(20)]
    lay(m, WORN, once('tub-stave', stave_), turnings[::2])
    lay(m, GREY, once('tub-stave', stave_), turnings[1::2])
    hoop = once('w-hoop', lambda: loft([[(q * math.sin(a), y, q * math.cos(a)) for a in [TAU * k / 20 for k in range(20)]] for q, y in ((1.028, -0.1), (1.028, 0.1), (0.99, 0.1))], caps=False))
    lay(m, IRON, hoop, [M @ shift(0, y, 0) @ rot('x', t) @ size(q, 0.17, q) for y, q, t in ((0.075, 0.463, 0.0), (0.215, 0.4795, 0.4), (0.345, 0.492, -0.5))])
    m.add('lit-water', geo(lathe([(0.465, 0.33), (0.462, 0.345), (0, 0.345)], 16)).xf(M))
    for x, z, wide in ((-0.14, 0.16, 0.46), (0.10, -0.22, 0.38), (0.24, 0.20, 0.27)):
        kit.suds(m, M @ shift(x, 0.344, z), wide)
    rim = M @ rot('y', 8) @ shift(0, 0.452, 0.485)                      # a sheet left half in the water, over the rim
    kit.cloths(m, CREAM, [rim @ shift(0, 0.01, 0.030) @ rot('x', 3)], 0.44, 0.37, 0.24)
    kit.cloths(m, CREAM, [rim @ shift(0, 0.01, 0.030) @ rot('y', 180) @ rot('x', -42)], 0.44, 0.25, 0.24)
    B = M @ place(0.27, 0.10, -0.10, 250) @ rot('x', -17)              # the board, its foot in the water
    b.build(WORN, [bar((s * 0.135, 0, 0), (s * 0.135, 0.62, 0), 0.036, 0.024) for s in (-1, 1)] + [bar((-0.15, 0.575, 0), (0.15, 0.575, 0), 0.030, 0.075, about=(0, 1, 0))], 'shell', B)
    b.build(GREY, [bar((-0.12, 0.13 + 0.056 * k, 0), (0.12, 0.13 + 0.056 * k, 0), 0.026, 0.050, about=(0, 1, 0.5)) for k in range(8)], 'shell', B)
    P = M @ place(-0.56, 0.0, 0.18, 100) @ rot('x', -13)                # the bat
    b.build(WORN, [bar((0, 0, 0), (0, 0.30, 0), 0.11, 0.028)], 'shell', P)
    poles(m, WORN, [kit.through(P, [(0, 0.28, 0), (0, 0.72, 0)])], 0.016)


# -- the packing

def packing():
    """Two ways to send the same goods: nailed crates all of one size, each jar in its own straw, stacked true and marked; and beside them whatever
    came to hand, in sacks, or corded into one bale. Between the two a post with a steelyard and the reckoning."""
    m = tkit.Model('packing')
    b = kit.Lay(m, 'packing')
    r = b.r
    b.build(DARK, [bar((-1.97, 0.035, z), (-0.40, 0.035, z), 0.09, 0.07) for z in (-0.20, 0.20)])
    b.build(GREY, [bar((-1.90 + 0.245 * k, 0.082, -0.31), (-1.90 + 0.245 * k, 0.082, 0.31), 0.17, 0.022) for k in range(7)])
    at = [place(-1.55 + 0.76 * (k % 2) + 0.012 * (-1) ** (k // 2), 0.095 + 0.425 * (k // 2), 0.012 * (-1) ** k, (1.2, -0.8, 179, 181.5, -1.6, 2.2)[k]) for k in range(6)] + [place(-0.62, 0.0, 0.88, 92), place(-1.6, 0.0, 1.05, 12)]
    kit.crates(m, list(zip((WORN, GREY, WORN, WORN, GREY, WORN, WORN, GREY), at)))
    for L, mat in ((place(-1.02, 0.03, 0.60, 4) @ rot('x', 18), WORN), (place(-2.02, 0.03, 0.55, 14) @ rot('x', 14), GREY)):      # their lids, leant by
        b.build(mat, [bar((-0.37, 0.068 + 0.135 * k, 0), (0.37, 0.068 + 0.135 * k, 0), 0.013, 0.127, about=(0, 1, 0)) for k in range(4)] + [bar((s * 0.26, 0.02, -0.014), (s * 0.26, 0.52, -0.014), 0.06, 0.016) for s in (-1, 1)], 'shell', L)
    full = [at[4], at[5], at[6], at[7]]
    kit.beds(m, [M @ shift(0, h, 0) @ size(0.68, 0.7, 0.48) for M, h in zip(full, (0.30, 0.30, 0.27, 0.22))])
    kit.strewn(m, [(*(M @ np.array([x, h + 0.02, z, 1.0]))[:3], 0.9) for M, h in zip(full, (0.31, 0.31, 0.28, 0.23)) for x, z in ((-0.15, 0.05), (0.14, -0.04))])
    kit.strewn(m, [(-0.1, 0.0, 1.25, 1.2), (-1.0, 0.0, 1.35, 1.0), (-2.2, 0, 1.2, 1.3), (0.2, 0, 0.7, 1.0), (1.5, 0.0, 1.05, 1.1), (1.1, 0, 0.9, 1.0)])
    glazes, glows = ('stone-glaze-honey', 'stone-glaze-green', 'stone-glaze-blue', 'stone-clay'), []
    pots = {}
    for c, (M, h) in enumerate(zip(full, (0.27, 0.27, 0.24, 0.19))):
        for k, (x, z) in enumerate(((-0.24, -0.11), (0.0, -0.12), (0.23, -0.09), (-0.22, 0.11), (0.03, 0.12), (0.25, 0.12))):
            if (c, k) in ((0, 5), (3, 1), (3, 4), (2, 3)):
                continue
            mat, T = glazes[(k + 3 * c) % 4], M @ shift(x, h - 0.02, z) @ rot('y', 360 * r.random()) @ rot('z', near(r, -7, 7))
            if (k + c) % 3:                                             # by day wine and oil in jars, crocks between them
                pots.setdefault(mat, []).append(T @ shift(0, -0.13, 0) @ size(0.36))
            else:
                b.put('crock', 0, 0, 0, 0, 0.95 * b.some(0.92, 1.05), mat, 'day', M=T)
            glows.append((market.PAINTS['cmagv'[(k * 2 + c) % 5]], T @ size(1.12 + 0.2 * (k % 2))))
    for mat, Ts in pots.items():
        lay(m, mat, once('w-amphora', kit.amphora), Ts, 'day')
    kit.phials(m, glows)
    marks = [at[k] @ rot('y', 180 if k in (2, 3) else 0) @ shift(0.05 * (-1) ** k + (0.16 if k in (1, 2, 7) else 0), 0, 0.2675) for k in (0, 1, 1, 2, 3, 4, 5, 7, 7)]
    marks = [M @ shift(-0.32 * (i in (2, 8)), 0, 0) @ size(0.72 if i in (1, 2, 3, 7, 8) else 1.0, 1, 1) for i, M in enumerate(marks)] + [at[6] @ rot('y', 270) @ shift(0, 0, 0.3675)]
    lay(m, 'stone-soot', once('mark-jar', kit.stencil, kit.amphora_mark), marks)
    # what came to hand
    sack, cord = once('sack-tied', kit.sack_tied), once('w-coil', lambda: turn(market.torus(0.122, 0.0170, 12, 3), 'z', 86))
    sacks = [place(0.72, 0, -0.14, 20), place(1.24, 0, 0.06, 130, 0.94), place(1.05, 0.50, -0.20, 200) @ rot('z', 74) @ shift(0.02, -0.22, 0) @ size(0.86)]
    lay(m, 'stone-cloth-ochre', sack, sacks[:2])
    lay(m, 'stone-rope', sack, sacks[2:])
    lay(m, ROPE, cord, [S @ shift(0, y, 0) @ rot('z', 90) @ size(0.8, 0.46, 0.46) for S in sacks for y in (0.557, 0.573)])
    G = place(1.83, 0, -0.05)
    lay(m, 'stone-rope', once('hay-bale', kit.hay_bale), G @ size(0.76, 1.36, 1.22))
    lay(m, 'stone-leather', once('hay-cords', kit.bale_cords), G @ size(0.76, 1.36, 1.22))
    kit.rope(m, kit.through(G, [(-0.36, 0.33, 0.0), (-0.345, 0.60, 0.02), (-0.17, 0.612, 0.03), (0.17, 0.612, -0.02), (0.345, 0.60, 0.0), (0.36, 0.33, 0.0)]), 0.011, 'shell', 'stone-leather')
    m.add('stone-paper', geo(block(-0.07, 0.07, -0.05, 0.05, 0, 0.003, bevel=0)).xf(G @ shift(0.03, 0.42, 0.372) @ rot('z', -6)))
    kit.basket(m, place(0.52, 0, 0.72, 30), 0.23, 0.21)
    q = lambda k: 0.17 * math.sqrt((k + 0.4) / 15)
    for mat, some in (('stone-fruit-gold', lambda k: k % 4), ('stone-fruit-rose', lambda k: not k % 4)):
        lay(m, mat, once('w-ball', kit.ball_), [shift(0.52 + q(k) * math.sin(2.4 * k), 0.185 + 0.04 * (1 - k / 15), 0.72 + q(k) * math.cos(2.4 * k)) @ rot('x', 60 + 50 * k) @ size(0.044) for k in range(15) if some(k)], 'day')
    lay(m, 'stone-leaf-box', once('moss-cushion', kit.cushion), shift(0.52, 0.16, 0.72) @ size(0.21, 0.16, 0.21), 'night')
    market.mushrooms(b, [(0.46, 0.70, 1.15), (0.58, 0.79, 0.85), (0.57, 0.64, 0.7), (0.44, 0.82, 0.6)], 0.195, ('m',))
    lay(m, 'stone-clay', once('w-amphora', kit.amphora), place(1.62, 0.135, 0.93, 100) @ rot('x', 86) @ size(0.92))
    # the steelyard on its post
    b.build(WORN, [bar((0.12, 0, -0.50), (0.12, 1.98, -0.50), 0.10, 0.10), bar((0.12, 1.86, -0.52), (0.12, 1.86, 0.24), 0.065, 0.075), bar((0.12, 1.48, -0.47), (0.12, 1.83, -0.08), 0.045, 0.05)])
    b.build(DARK, [bar((0.12, 0.03, -0.80), (0.12, 0.03, -0.12), 0.09, 0.06), bar((-0.18, 0.03, -0.50), (0.42, 0.03, -0.50), 0.09, 0.06)])
    steelyard(m, b, place(0.12, 1.80, 0.17, 78))
    b.build(DARK, [bar((0.12, 0.92, -0.436), (0.12, 1.38, -0.436), 0.32, 0.016)])                               # the reckoning, chalked in fives
    b.build('stone-paper', [bar((0.02 + 0.024 * i + (0.12 if k % 2 else 0) - 0.02, 1.29 - 0.085 * (k // 2), -0.427), (0.022 + 0.024 * i + (0.12 if k % 2 else 0) - 0.02, 1.34 - 0.085 * (k // 2), -0.427), 0.006, 0.003) for k in range(4) for i in range(4 if k != 3 else 2)])
    b.done()
    return m


def steelyard(m, b, H):
    """A Roman balance hung by its short arm: goods on a hook, a bronze weight slid along the long arm to where they are even."""
    A = H @ shift(0, -0.13, 0) @ rot('z', -5)
    kit.rope(m, kit.through(A, [(-0.12, 0, 0), (0.455, 0, 0)]), 0.0095, 'shell', 'stone-bronze')
    kit.rope(m, [kit.through(H, [(0, 0.06, 0)])[0], kit.through(A, [(0, 0, 0)])[0]], 0.006, 'shell', IRON)
    kit.rope(m, kit.through(A, [(-0.11, 0, 0), (-0.112, -0.17, 0)]), 0.006)
    kit.rope(m, kit.through(A, [(0.305, 0.0, 0), (0.305, -0.06, 0)]), 0.004, 'shell', IRON)
    lay(m, 'stone-bronze', once('w-ball', kit.ball_), A @ shift(0.305, -0.10, 0) @ size(0.036))
    lay(m, 'stone-leather', once('sack-tied', kit.sack_tied), A @ shift(-0.11, -0.40, 0) @ size(0.45, 0.46, 0.45))


# -- the well

def kerb_ring():
    """The kerb's top, one ring of stone: its inner lip cut into grooves where a hundred years of rope have run, its edge worn round."""
    prof = [(0.60, 0.74), (0.573, 0.77), (0.60, 0.872), (0.92, 0.870), (0.958, 0.82), (0.945, 0.735)]
    ruts = [(0.10, 0.030, 0.055), (0.33, 0.045, 0.050), (0.62, 0.022, 0.045), (math.pi - 0.18, 0.038, 0.055), (math.pi + 0.22, 0.026, 0.05), (-0.42, 0.016, 0.04)]
    seg, rings = 28, []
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


def well():
    """A round kerb of three courses under a ring that ropes have cut, a drum to wind on under a roof of shingles, and water a man's length down
    that lights itself after hours."""
    m = tkit.Model('well')
    b = kit.Lay(m, 'well')
    r = b.r
    stones = [[], []]
    for j, (y, h) in enumerate(((-0.06, 0.30), (0.24, 0.27), (0.51, 0.235))):
        for k in range(12):
            stones[0].append(rot('y', 30 * k + 15 * (j % 2) + 4 * j) @ shift(0, y, 0) @ size(1, h * near(r, 0.965, 1.0), 1) @ size(near(r, 0.99, 1.012), 1, near(r, 0.99, 1.012)))
    kit.lots(m, 'stone-travertine', once('kerb-stone', kerb_stone, 0), stones[0], 'shell', 36, 512)
    m.add('stone-travertine', once('kerb-ring', kerb_ring))
    m.add('stone-tufa', geo(lathe([(0.615, 0.80), (0.625, 0.0)], 18)))
    m.add('stone-dark', geo(lathe([(0.880, 0.72), (0.880, -0.02)], 18)))                                    # what shows in the joints
    m.add('lit-water', geo(lathe([(0.63, 0.11), (0, 0.11)], 14)))
    for k in range(9):                                                 # the flags round its foot, trodden and out of level
        a, w = 40 * k + 7, near(r, 0.60, 0.74)
        lay(m, 'stone-tufa' if k % 3 == 1 else 'stone-travertine', once('back-jamb', walls.stone, 0.92, 0.17, 0.14, 'jamb', 2), rot('y', a) @ shift(0, -0.045, 0.87) @ rot('x', near(r, -1, 2)) @ rot('y', near(r, -4, 4)) @ size(w / 0.92, 0.09 / 0.17 * near(r, 0.85, 1.15), 0.47 / 0.14))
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
    coil = once('w-coil', lambda: turn(market.torus(0.122, 0.0170, 12, 3), 'z', 86))
    lay(m, ROPE, coil, [shift(-0.26 + 0.034 * k, 1.6, 0) @ rot('x', 47 * k) for k in range(12)] + [shift(-0.05 + 0.034 * k, 1.6, 0) @ rot('x', 31 * k) @ size(1, 1.20, 1.20) for k in range(3)])
    kit.rope(m, [(1.10, 1.6, 0), (1.245, 1.595, 0), (1.255, 1.285, 0.147), (1.34, 1.285, 0.147)], 0.0150, 'shell', IRON)
    poles(m, WORN, [((1.325, 1.285, 0.147), (1.485, 1.285, 0.147))], 0.022)
    x, z = 0.045, 0.136
    kit.rope(m, [(x, 1.6, z), (x + 0.004, 1.11, z)], 0.0145)
    lay(m, ROPE, coil, [shift(x, 1.12 + 0.02 * k, z) @ rot('z', 80 + 30 * k) @ rot('x', 70 * k) @ size(0.8, 0.22, 0.22) for k in range(3)])      # and the knot it ends in
    P = place(x, 0.80, z, 20) @ rot('x', 3)
    m.add('lit-water', geo(lathe([(0.123, 0.170), (0, 0.170)], 11)).xf(P))
    for Q in (P, place(1.27, 0.045, 0.72, 200), place(1.62, -0.03, 0.42, 60) @ rot('x', 88) @ shift(0, 0.06, 0.13)):      # one on the rope, one set down, one kicked over
        lay(m, GREY, once('w-pail', kit.pail), Q)
        lay(m, IRON, once('w-bail', kit.bail_), Q @ shift(0, 0.10, 0) @ size(0.132, 0.120, 0.10))
    lay(m, 'stone-clay', once('w-amphora', kit.amphora), place(-0.86, 0.05, 0.62, 160) @ rot('x', 14) @ size(0.72))       # leant on the kerb while somebody talks
    # after hours: small caps up the inside of the shaft and along its foot, and the lantern under the roof
    b.done()
    glow = kit.Lay(m, 'well-night')
    for k, (a, y, s) in enumerate(((160, 0.50, 0.9), (176, 0.38, 1.2), (188, 0.55, 0.8), (205, 0.42, 1.0), (150, 0.30, 1.1), (222, 0.56, 0.7))):
        M = rot('y', a) @ shift(0, y, 0.612) @ rot('x', -58)
        glow.put('stalk', 0, 0, 0, 0, s * 0.75, None, 'night', M=M)
        glow.put('bonnet', 0, 0, 0, 0, s * 0.75, ('lit-cyan', 'lit-magenta')[k % 2], 'night', M=M)
    market.mushrooms(glow, [(-0.92, -0.62, 1.2), (-1.02, -0.52, 0.8), (-0.86, -0.74, 0.7), (-1.06, 0.40, 0.9), (-1.12, 0.30, 0.6)], 0.03, ('c',))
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
            b.build(WORN, [bar((sx * 0.76, 0.02, sz * 0.51), (sx * 0.76, 1.42, sz * 0.51), 0.085, 0.085)])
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
    b.build(IRON, [bar((-0.24, 0.265, 0.030), (-0.12, 0.265, 0.030), 0.010, 0.020)], 'shell', D)
    b.build(DARK, [bar((s * 0.185, 0.78, 0.545), (s * 0.185, 1.41, 0.545), 0.030, 0.034) for s in (-1, 1)])
    b.build(GREY, [bar((s * 0.085, 1.10, 0.540), (s * 0.085, 1.42, 0.540), 0.165, 0.014, about=(0, 0, 1)) for s in (-1, 1)])
    b.build(DARK, [bar((-0.15, 1.16, 0.552), (0.15, 1.16, 0.552), 0.014, 0.04, about=(0, 1, 0))])
    kit.rope(m, [(0, 1.17, 0.56), (0.0, 1.47, 0.62)], 0.006)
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
    kit.beds(m, [shift(0.91, 0.865, z) @ size(0.24, 0.6, 0.26) for z in (-0.283, 0.0, 0.283)])
    kit.strewn(m, [(0.91, 0.865, z + d, 0.55) for z in (-0.283, 0.0, 0.283) for d in (-0.05, 0.06)])
    egg = once('w-egg', lambda: square.soft(geo(lathe([(0, 0), (0.019, 0.010), (0.0205, 0.026), (0.013, 0.045), (0, 0.053)], 7))))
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
    kit.beds(m, [Q @ shift(0, 0.095, 0) @ size(0.52, 0.18, 0.10)], 'stone-cheese')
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
    tails, combs = once('hen-tail', kit.plumes, 0.85, 5), once('hen-comb', kit.comb, 0.75)
    for k, (x, z, yaw, pecks) in enumerate(at):
        cock = k == 1
        coat, hackle, tail = ('stone-fur-black', 'stone-fur-fox', 'stone-scale-teal') if cock else COATS[(k * 2) % 3]
        pose = 'peck' if pecks else 'walk' if k == 4 else 'stand'
        H = place(x, 0, z, yaw, 1.22 if cock else 1.0 + 0.06 * (k % 3))
        tilt = {'peck': 20, 'walk': 4, 'stand': -7}[pose]
        A = H @ shift(0, 0.205, 0) @ rot('x', tilt)
        lay(m, coat, body, [A], 'day')
        lay(m, coat, wing, [A @ rot('z', -3), A @ np.diag([-1.0, 1.0, 1.0, 1.0]) @ rot('z', -3)], 'day')
        lay(m, tail, tails, [A @ shift(0, 0.050, -0.125) @ rot('x', -12 if not pecks else -22) @ rot('x', t) @ size(1, q, q) for t, q in (((0, 2.0), (-24, 1.6), (22, 1.5)) if cock else ((0, 1.0),))], 'day')
        lay(m, hackle, down if pecks else up, [A @ size(0.74, 1, 1) if pecks else A @ rot('x', -tilt)], 'day')
        L = A @ (shift(0, -0.186, 0.226) @ rot('x', 72) if pecks else rot('x', -tilt) @ shift(0, 0.197, 0.157) @ rot('y', 0 if cock else 14 * (-1) ** k))
        lay(m, hackle, head, [L], 'day')
        lay(m, 'stone-fruit-red', combs, [L @ size(1, 1.8, 1.5) if cock else L], 'day')
        lay(m, 'stone-beak', bill, [L], 'day')
        lay(m, 'stone-eye', once('hen-eye', ball, 0.0042, (0, 0, 0), 1), [L @ shift(s * 0.0215, 0.007, 0.007) for s in (-1, 1)], 'day')
        for s in (-1, 1):
            lift = pose == 'walk' and s > 0
            F = H @ shift(s * 0.040, 0.045 if lift else 0.0, 0.050 if lift else 0.012 * s) @ rot('x', 25 if lift else 0)
            lay(m, 'stone-beak', leg, [F], 'day')
            lay(m, coat, thigh, [H @ shift(s * 0.042, 0.078 + (0.02 if lift else 0), -0.012 + (0.02 if lift else 0.012 * s)) @ size(1.0, 0.9, 1.15)], 'day')
    return m
