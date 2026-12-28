# Street dressing: what stands, hangs and is carried in the town. Each gives a Model in its own
# frame (on y = 0, front toward +z). Where a prop changes with the register it has both layers:
# the market stall sells fruit by day and potions after hours, on the same trestles.
import math

import bpy  # noqa: F401
import bmesh
import numpy as np

import flora
import parts
import tkit
from tkit import TAU, ball, block, box, cone, cylinder, geo, join, lathe, move, place, prism, shift, tube, turn, web


def flames(r, h, n=6, seed=0, coal=0.0, heap=0.0):
    """A fire h high over a bed r across half its width: n sheets of it, each on a spot of its own, the tallest in the middle. The site's
    shader turns each to the eye and burns three tongues out of it (finish.js, CUTOUT). coal: how blue its hem is, 0 wood to 1 charcoal;
    heap: how much higher the bed is in its middle."""
    rr = tkit.rng(('flames', seed))
    mats = []
    for k in range(n):
        q = math.sqrt(k / (n - 0.5))                                    # no two nearer than the 6 cm the site knows a card's place to
        a, d = 2.399963 * k + 0.7, 0.66 * r * q
        hh = h * (1.0 - 0.42 * q) * (0.92 + 0.16 * rr.random())
        w = max(0.9 * hh, 0.62 * r)
        mats.append(tkit.place(d * math.sin(a), heap * (1 - q * q), d * math.cos(a), 60.0 * k) @ np.diag([w, hh, w * (1 + 0.4 * coal), 1.0]))
    return tkit.scatter(flora.card(1.0, 1), mats)


def smoke(high, lean=0.0, faint=0):
    """A thread of smoke, high metres until it is gone, its head carried lean metres by the wind (under 9; which way is material.js's).
    It is the fire's own card, told from it by a depth no fire has: ten metres, ten more for each time it is fainter, and the lean. A fainter
    strand goes up beside it: so there is depth in it from every side, and it is laid, not built (a card that is built has lost its depth)."""
    return tkit.scatter(flora.card(1.0, 1), [np.diag([0.4 * high, high, 10.0 * (1 + faint) + lean, 1.0]), tkit.shift(0.10, 0, 0.10) @ np.diag([0.36 * high, 0.9 * high, 10.0 * (2 + faint) + lean, 1.0])])


def amphora_shape(h=0.9):
    s = h / 0.9
    body = lathe([(0, 0.0), (0.03 * s, 0.0), (0.07 * s, 0.08 * s), (0.2 * s, 0.34 * s), (0.22 * s, 0.5 * s), (0.17 * s, 0.64 * s), (0.07 * s, 0.72 * s),
                  (0.06 * s, 0.84 * s), (0.09 * s, 0.88 * s), (0.09 * s, 0.9 * s), (0.05 * s, 0.9 * s), (0.05 * s, 0.86 * s), (0, 0.86 * s)], 8 if web() else 14)
    hs = [tube([(sg * 0.065 * s, 0.84 * s, 0), (sg * 0.2 * s, 0.82 * s, 0), (sg * 0.21 * s, 0.66 * s, 0), (sg * 0.17 * s, 0.6 * s, 0)], 0.018 * s, 5) for sg in (-1, 1)]
    return join(body, *hs)


def amphorae(n=3, seed=0, lean=True):
    """A cluster of amphorae leaning on each other."""
    m = tkit.Model('amphorae-%s' % (seed,))
    r = tkit.rng(('amph', seed))
    for k in range(n):
        a = amphora_shape(0.8 + 0.3 * r.random())
        turn(a, 'y', r.random() * 360)
        if lean:                                                    # a hair out of true in its ring
            turn(a, 'z', (r.random() - 0.5) * 7)
            turn(a, 'x', (r.random() - 0.5) * 7)
        ang = TAU * k / max(1, n) + 0.5 * r.random()
        d = 0.0 if n == 1 else 0.33 if n == 3 else 0.29
        x, z = d * math.sin(ang), d * math.cos(ang)
        m.add('stone-clay', move(a, x, 0.09, z))
        # a jar with a point for a foot stands in a ring on three legs (its model is laid 5 cm down, export_site.py)
        ring = [lathe([(0.128, 0.27), (0.152, 0.27), (0.152, 0.295), (0.128, 0.295)], 14)]
        ring += [tube([(0.2 * math.sin(b), 0.045, 0.2 * math.cos(b)), (0.14 * math.sin(b), 0.285, 0.14 * math.cos(b))], 0.013, 5) for b in (0.4, 0.4 + TAU / 3, 0.4 + 2 * TAU / 3)]
        m.add('stone-iron', move(join(*ring), x, 0, z))
    return m


def barrel_shape(h=0.95, r=0.36):
    b = lathe([(0, 0), (r * 0.82, 0), (r * 0.95, h * 0.25), (r, h * 0.5), (r * 0.95, h * 0.75), (r * 0.82, h), (r * 0.74, h), (r * 0.74, h - 0.04), (0, h - 0.04)], 10 if web() else 18)
    hoops = [lathe([(r * (0.86 + 0.1 * math.sin(math.pi * t)) + 0.004, h * t - 0.025), (r * (0.86 + 0.1 * math.sin(math.pi * t)) + 0.016, h * t - 0.025),
                    (r * (0.86 + 0.1 * math.sin(math.pi * t)) + 0.016, h * t + 0.025), (r * (0.86 + 0.1 * math.sin(math.pi * t)) + 0.004, h * t + 0.025)], 18) for t in (0.12, 0.38, 0.62, 0.88)]
    return b, join(*hoops)


def crate_shape(w=0.7, h=0.45, d=0.5):
    parts_ = [block(-w / 2, w / 2, 0, 0.03, -d / 2, d / 2, bevel=0.004)]
    for k in range(3):
        y = 0.06 + (h - 0.12) * k / 2
        parts_ += [block(-w / 2, w / 2, y, y + 0.09, s * d / 2 - 0.012, s * d / 2 + 0.012, bevel=0.004) for s in (-1, 1)]
        parts_ += [block(s * w / 2 - 0.012, s * w / 2 + 0.012, y, y + 0.09, -d / 2, d / 2, bevel=0.004) for s in (-1, 1)]
    parts_ += [block(sx * (w / 2 - 0.03) - 0.02, sx * (w / 2 - 0.03) + 0.02, 0, h, sz * (d / 2 - 0.03) - 0.02, sz * (d / 2 - 0.03) + 0.02, bevel=0.004) for sx in (-1, 1) for sz in (-1, 1)]
    return join(*parts_)


def basket_shape(r=0.28, h=0.26):
    return lathe([(0, 0), (r * 0.7, 0), (r, h), (r * 1.06, h + 0.02), (r * 0.94, h + 0.02), (r * 0.66, 0.04), (0, 0.04)], 8 if web() else 14)


def heap(mat_choices, r=0.26, y=0.2, count=14, size=0.07, seed=0):
    """Round things piled in a basket or on a table: [(material, shape)]."""
    rr = tkit.rng(('heap', seed))
    out = []
    for k in range(5 if web() else count):
        a, d = rr.random() * TAU, r * math.sqrt(rr.random()) * 0.8
        out.append((rr.choice(mat_choices), ball(size * (0.8 + 0.4 * rr.random()), (d * math.sin(a), y + size * 0.6 + 0.05 * (1 - d / r), d * math.cos(a)), 1)))
    return out


def stall(seed=0, cloth='stone-cloth-violet', night_cloth='stone-cloth-teal'):
    """A market stall: trestle table, a striped cloth roof on four poles, baskets and crates. Fruit,
    bread and jars by day; bottles and lit phials after hours."""
    m = tkit.Model('stall-%s' % (seed,))
    r = tkit.rng(('stall', seed))
    W, D = 2.6, 1.3
    legs = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            legs.append(tube([(sx * (W / 2 - 0.15), 0, sz * (D / 2 - 0.05)), (sx * (W / 2 - 0.25), 0.82, -sz * 0.1)], 0.035, 6))
    legs.append(block(-W / 2, W / 2, 0.82, 0.88, -D / 2, D / 2, bevel=0.012))
    posts = [tube([(sx * (W / 2 + 0.05), 0, sz * (D / 2 + 0.05)), (sx * (W / 2 + 0.05), 2.3 + (0.35 if sz < 0 else 0), sz * (D / 2 + 0.05))], 0.035, 6) for sx in (-1, 1) for sz in (-1, 1)]
    m.add('stone-timber', join(*legs, *posts))
    # the roof cloth in stripes
    n = 4 if web() else 9
    for layer, a_mat, b_mat in (('day', cloth, 'stone-cloth-cream'), ('night', night_cloth, 'stone-cloth-violet')):
        for k in range(n):
            x0, x1 = -W / 2 - 0.2 + (W + 0.4) * k / n, -W / 2 - 0.2 + (W + 0.4) * (k + 1) / n
            bm = bmesh.new()
            rows = []
            for i in range(7):
                t = i / 6
                z = -D / 2 - 0.2 + (D + 0.5) * t
                y = 2.68 - 0.36 * t - 0.07 * math.sin(math.pi * t)
                rows.append((bm.verts.new((x0, y, z)), bm.verts.new((x1, y, z))))
            for a, b in zip(rows, rows[1:]):
                bm.faces.new((a[0], a[1], b[1], b[0]))
            bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.015)
            m.add(a_mat if k % 2 == 0 else b_mat, bm, layer)
        if not web():
            val = [prism([(x, 0), (x + (W + 0.4) / 12 - 0.01, 0), (x + (W + 0.4) / 24, -0.2)], D / 2 + 0.28, D / 2 + 0.3, 'z') for x in [-W / 2 - 0.2 + (W + 0.4) * k / 12 for k in range(12)]]
            m.add(a_mat, move(join(*val), 0, 2.33, 0), layer)
    # wares
    for k, x in enumerate((-0.85, 0.0, 0.85)):
        m.add('stone-rope', move(basket_shape(), x, 0.88, 0.15))
        mats = (('stone-fruit-red', 'stone-fruit-gold'), ('stone-fruit-gold', 'stone-leaf-box'), ('stone-fruit-plum', 'stone-fruit-red'))[k]
        for mat, s in heap(mats, seed=(seed, k)):
            m.add(mat, move(s, x, 0.88, 0.15), 'day')
        for j in range(3 if web() else 6):                           # phials standing in the basket
            a = TAU * j / 6
            ph = lathe([(0, 0), (0.05, 0), (0.06, 0.1), (0.025, 0.16), (0.025, 0.22), (0.035, 0.23), (0, 0.23)], 8)
            m.add(('lit-cyan', 'lit-magenta', 'lit-violet')[(j + k) % 3], move(ph, x + 0.13 * math.sin(a), 1.05, 0.15 + 0.13 * math.cos(a)), 'night')
    m.add('stone-clay', move(amphora_shape(0.7), -1.0, 0.88, -0.35), 'day')
    m.add('stone-clay', move(lathe([(0, 0), (0.12, 0), (0.16, 0.12), (0.1, 0.22), (0.12, 0.26), (0, 0.26)], 10), 0.5, 0.88, -0.35), 'day')
    m.add('stone-bread', [move(ball(0.13, (0, 0, 0), 1, (1, 0.5, 1)), 0.9 + 0.1 * k, 0.94, -0.3 - 0.12 * k) for k in range(2)], 'day')
    m.add('stone-iron', move(lathe([(0, 0), (0.2, 0), (0.24, 0.2), (0.2, 0.26), (0.16, 0.22), (0, 0.22)], 10), -0.6, 0.88, -0.35), 'night')   # a cauldron
    m.add('lit-cyan', move(lathe([(0, 0.2), (0.19, 0.2), (0, 0.24)], 10), -0.6, 0.88, -0.35), 'night')
    m.add('stone-timber', move(crate_shape(), -1.6, 0, 0.5))
    m.add('stone-timber', move(crate_shape(0.6, 0.4, 0.45), 1.7, 0, 0.3))
    b, hoops = barrel_shape(0.8, 0.3)
    m.add('stone-timber', move(b, 1.75, 0, -0.5))
    m.add('stone-iron', move(hoops, 1.75, 0, -0.5))
    parts.lantern(m, place(0, 2.45, 0.2), 'night', 60.0, size=0.8)
    m.add('stone-iron', tube([(0, 2.62, 0.2), (0, 2.45, 0.2)], 0.008, 4), 'night')
    m.anchor('seller', 0, 0, -1.2, 0)
    m.anchor('customer', 0.4, 0, 1.5, 180)
    return m


def table_set(w=1.5, d=0.9, stools=3, seed=0):
    """A tavern table with stools round it. By day a board game laid out; after hours cards and mugs."""
    m = tkit.Model('table-%s' % (seed,))
    top = tkit.planks(-w / 2, w / 2, -d / 2, d / 2, 0, thick=0.05, count=4)
    turn(top, 'x', 90)
    move(top, 0, 0.74, 0)
    legs = [block(sx * (w / 2 - 0.12) - 0.04, sx * (w / 2 - 0.12) + 0.04, 0, 0.72, sz * (d / 2 - 0.1) - 0.04, sz * (d / 2 - 0.1) + 0.04, bevel=0.008) for sx in (-1, 1) for sz in (-1, 1)]
    legs += [block(-w / 2 + 0.12, w / 2 - 0.12, 0.2, 0.27, sz * (d / 2 - 0.1) - 0.02, sz * (d / 2 - 0.1) + 0.02, bevel=0.006) for sz in (-1, 1)]
    m.add('stone-timber', join(top, *legs))
    spots = [(-w / 2 - 0.35, 0.0, 90), (w / 2 + 0.35, 0.0, 270), (0.0, d / 2 + 0.4, 180), (0.0, -d / 2 - 0.4, 0)][:stools]
    for k, (x, z, yaw) in enumerate(spots):
        st = join(cylinder(0.19, 0.05, (0, 0.44, 0), 10, 0.01), *[tube([(0.13 * math.sin(a), 0.44, 0.13 * math.cos(a)), (0.19 * math.sin(a), 0, 0.19 * math.cos(a))], 0.022, 5) for a in (0.5, 2.6, 4.7)])
        m.add('stone-timber-dark', move(st, x, 0, z))
        m.anchor('seat%d' % k, x, 0.46, z, yaw)
    # day: a board with counters
    m.add('stone-timber-dark', block(-0.3, 0.3, 0.765, 0.785, -0.2, 0.2, bevel=0.004), 'day')
    if not web():
        m.add('stone-marble', [block(-0.26 + 0.075 * i, -0.2 + 0.075 * i, 0.785, 0.789, -0.17 + 0.085 * k, -0.105 + 0.085 * k, bevel=0) for i in range(7) for k in range(4) if (i + k) % 2], 'day')
        m.add('stone-fur-white', [cylinder(0.022, 0.014, (-0.23 + 0.075 * i, 0.797, -0.14 + 0.17 * (i % 2)), 8, 0) for i in range(6)], 'day')
        m.add('stone-fur-black', [cylinder(0.022, 0.014, (-0.23 + 0.075 * i, 0.797, 0.14 - 0.17 * (i % 2)), 8, 0) for i in range(6)], 'day')
    m.add('stone-clay', move(lathe([(0, 0), (0.05, 0), (0.06, 0.1), (0.05, 0.11), (0, 0.11)], 8), 0.5, 0.765, 0.2), 'day')
    # night: cards fanned and face down, mugs, a candle
    cards = []
    rr = tkit.rng(('cards', seed))
    for k in range(4 if web() else 11):
        c = block(-0.03, 0.03, 0, 0.002, -0.045, 0.045, bevel=0)
        turn(c, 'y', rr.random() * 360)
        cards.append(move(c, (rr.random() - 0.5) * 0.7, 0.767 + 0.002 * k, (rr.random() - 0.5) * 0.4))
    m.add('stone-cloth-cream', cards, 'night')
    m.add('lit-violet', move(block(-0.03, 0.03, 0, 0.003, -0.045, 0.045, bevel=0), 0.0, 0.79, 0.0), 'night')            # the card in play
    for x, z in ((-0.5, 0.25), (0.52, -0.2)):
        mug = join(lathe([(0, 0), (0.05, 0), (0.055, 0.13), (0.045, 0.13), (0.04, 0.02), (0, 0.02)], 10), tube([(0.05, 0.1, 0), (0.1, 0.09, 0), (0.1, 0.04, 0), (0.05, 0.03, 0)], 0.01, 4))
        m.add('stone-timber-dark', move(mug, x, 0.765, z), 'night')
    m.add('stone-fur-white', cylinder(0.02, 0.14, (0.3, 0.835, 0.28), 6, 0), 'night')
    m.add('lit-lamp', move(cone(0.018, 0.06, (0, 0, 0), 5), 0.3, 0.905, 0.28), 'night')
    m.light((0.3, 1.0, 0.28), 'lit-lamp', 18.0, 0.04, 'night')
    return m


def wheel(r=0.55, spokes=8):
    rim = lathe([(r - 0.07, -0.035), (r, -0.035), (r, 0.035), (r - 0.07, 0.035)], 12 if web() else 24)
    hub = lathe([(0, -0.09), (0.09, -0.09), (0.11, 0), (0.09, 0.09), (0, 0.09)], 10)
    sp = [tube([(0.08 * math.sin(TAU * k / spokes), 0, 0.08 * math.cos(TAU * k / spokes)), ((r - 0.06) * math.sin(TAU * k / spokes), 0, (r - 0.06) * math.cos(TAU * k / spokes))], 0.022, 5) for k in range(spokes)]
    w = join(rim, hub, *sp)
    turn(w, 'z', 90)
    tyre = lathe([(r, -0.04), (r + 0.012, -0.04), (r + 0.012, 0.04), (r, 0.04)], 12 if web() else 24)
    turn(tyre, 'z', 90)
    return w, tyre


def cart():
    """A two-wheeled cart, shafts toward +z. Amphorae in straw by day; lit bottles after hours."""
    m = tkit.Model('cart')
    bed = [block(-0.62, 0.62, 0.62, 0.68, -0.95, 0.95, bevel=0.01)]
    for sx in (-1, 1):
        bed += [block(sx * 0.62 - 0.025, sx * 0.62 + 0.025, 0.68, 0.72 + 0.14 * k + 0.1, -0.95, 0.95, bevel=0.006) for k in (0,)]
        bed += [block(sx * 0.62 - 0.02, sx * 0.62 + 0.02, 0.92, 1.0, -0.95, 0.95, bevel=0.006)]
        bed += [block(sx * 0.62 - 0.03, sx * 0.62 + 0.03, 0.68, 1.02, z - 0.03, z + 0.03, bevel=0.006) for z in (-0.9, -0.3, 0.3, 0.9)]
        bed.append(tube([(sx * 0.5, 0.6, 0.9), (sx * 0.42, 0.72, 2.6)], 0.035, 6))
    bed += [block(-0.62, 0.62, 0.68, 1.0, -0.97, -0.93, bevel=0.006), block(-0.7, 0.7, 0.52, 0.6, -0.05, 0.05, bevel=0.01)]
    m.add('stone-timber', join(*bed))
    for sx in (-1, 1):
        w, tyre = wheel()
        m.add('stone-timber-dark', move(w, sx * 0.74, 0.56, 0))
        m.add('stone-iron', move(tyre, sx * 0.74, 0.56, 0))
    m.add('stone-thatch', block(-0.58, 0.58, 0.68, 0.76, -0.9, 0.9, bevel=0.03))
    for k, (x, z) in enumerate(((-0.3, -0.6), (0.3, -0.55), (-0.28, 0.0), (0.3, 0.05), (0.0, 0.55))):
        a = amphora_shape(0.85)
        turn(a, 'x', -8 + 4 * k)
        m.add('stone-clay', move(a, x, 0.72, z), 'day')
        b = lathe([(0, 0), (0.12, 0), (0.15, 0.25), (0.13, 0.38), (0.05, 0.48), (0.05, 0.6), (0.07, 0.62), (0, 0.62)], 10)
        m.add(('lit-cyan', 'lit-magenta', 'lit-wisp')[k % 3], move(b, x, 0.74, z), 'night')
    m.light((0, 1.4, 0), 'lit-cyan', 60.0, 0.3, 'night')
    m.anchor('hitch', 0, 0, 2.5, 0)
    m.anchor('driver', -1.4, 0, 1.6, 0)
    return m


def line_across(span, kind='laundry', seed=0, sag=0.5):
    """What hangs across the street, in its own frame: from (-span/2, 0, 0) to (span/2, 0, 0), the
    line's ends at y = 0. Laundry by day, a string of lamps after hours: the same rope."""
    m = tkit.Model('line-%s-%s' % (kind, (seed,)))
    r = tkit.rng(('line', seed))
    n = 8 if web() else 24

    def at(t):
        return (-span / 2 + span * t, -sag * 4 * t * (1 - t), 0.0)
    m.add('stone-rope', tube([at(i / n) for i in range(n + 1)], 0.012, 4))
    count = int(span / 0.95)
    for k in range(count):
        t = (k + 0.5 + 0.3 * (r.random() - 0.5)) / count
        x, y, _ = at(t)
        w, h = 0.5 + 0.35 * r.random(), 0.6 + 0.6 * r.random()
        cloth = block(-w / 2, w / 2, -h, 0, -0.008, 0.008, bevel=0)
        if not web():
            tkit.dice(cloth, 0.2)
            ph = r.random() * 6
            for v in cloth.verts:
                v.co.z += 0.05 * math.sin(v.co.x * 9 + ph) * (-v.co.y / h) + 0.12 * (v.co.y / h) ** 2 * math.sin(ph)
        mat = r.choice(('stone-cloth-cream', 'stone-cloth-cream', 'stone-cloth-ochre', 'stone-cloth-blue', 'stone-cloth-red', 'stone-cloth-violet'))
        m.add(mat, move(cloth, x, y, 0), 'day')
    lamps = int(span / 0.7)
    for k in range(lamps):
        t = (k + 0.5) / lamps
        x, y, _ = at(t)
        m.add('lit-lamp', ball(0.075, (x, y - 0.11, 0), 1), 'night')
        m.add('stone-iron', cone(0.045, 0.06, (x, y - 0.06, 0), 5), 'night')
        if k % 4 == 1:
            m.light((x, y - 0.2, 0), 'lit-lamp', 22.0, 0.08, 'night')
    return m


def forge():
    """The smith's hearth, in its own frame (the fire's mouth toward +z): a raised hearth under a
    brick hood and stack, bellows at its side, an anvil on a stump, a quench trough, a rack of tools."""
    m = tkit.Model('forge')
    m.add('stone-brick', join(block(-1.1, 1.1, 0, 0.85, -1.0, 0.3, bevel=0.03), block(-1.1, -0.85, 0.85, 1.9, -1.0, 0.3, bevel=0.02), block(0.85, 1.1, 0.85, 1.9, -1.0, 0.3, bevel=0.02),
                               block(-1.1, 1.1, 0.85, 1.9, -1.0, -0.8, bevel=0.02)))
    hood = tkit.loft([[(-1.15, 1.9, -1.05), (1.15, 1.9, -1.05), (1.15, 1.9, 0.45), (-1.15, 1.9, 0.45)], [(-0.45, 3.1, -0.9), (0.45, 3.1, -0.9), (0.45, 3.1, -0.2), (-0.45, 3.1, -0.2)],
                      [(-0.4, 6.4, -0.85), (0.4, 6.4, -0.85), (0.4, 6.4, -0.25), (-0.4, 6.4, -0.25)]])
    m.add('stone-brick', hood)
    m.add('stone-travertine', join(block(-1.2, 1.2, 0.8, 0.9, -1.05, 0.4, bevel=0.02), block(-0.52, 0.52, 6.4, 6.6, -0.97, -0.13, bevel=0.03)))
    m.add('stone-fur-black', block(-0.8, 0.8, 0.9, 0.98, -0.75, 0.2, bevel=0.02))                # the coal bed
    coals = [ball(0.07 + 0.03 * ((k * 7) % 5) / 5, (-0.6 + 0.2 * (k % 7), 1.0 + 0.03 * (k % 3), -0.6 + 0.22 * (k // 7)), 1) for k in range(8 if web() else 28)]
    m.add('lit-fire', coals)
    m.add('lit-blaze', flames(0.42, 0.50, 8, 'forge', 1.0).xf(shift(0, 0.98, -0.3)))
    m.light((0, 1.5, 0.0), 'lit-fire', 380.0, 0.3, 'day')
    m.light((0, 1.5, 0.0), 'lit-fire', 700.0, 0.3, 'night')
    # bellows
    bl = join(prism([(-0.3, 0), (0.3, 0), (0.08, 0.9), (-0.08, 0.9)], -0.02, 0.02, 'y'), prism([(-0.3, 0), (0.3, 0), (0.08, 0.9), (-0.08, 0.9)], 0.2, 0.24, 'y'))
    lea = prism([(-0.28, 0.02), (0.28, 0.02), (0.07, 0.86), (-0.07, 0.86)], 0.02, 0.2, 'y')
    for g, mat in ((bl, 'stone-timber'), (lea, 'stone-cloth-brown')):
        turn(g, 'y', 90)
        turn(g, 'z', 12)
        m.add(mat, move(g, 2.1, 0.75, -0.4))
    m.add('stone-timber', join(tube([(1.6, 0, -0.7), (1.6, 1.0, -0.7)], 0.04, 6), tube([(1.6, 0, -0.1), (1.6, 1.0, -0.1)], 0.04, 6), tube([(2.9, 1.25, -0.4), (1.5, 1.5, -0.4)], 0.025, 5)))
    m.anchor('bellows', 2.9, 0, 0.1, 270)
    # anvil on a stump
    stump = lathe([(0, 0), (0.3, 0), (0.27, 0.55), (0, 0.55)], 12)
    flora_rough = __import__('flora').rough
    m.add('stone-bark', move(flora_rough(stump, 0.03, 5, 2), 0.3, 0, 1.5))
    anvil = join(block(-0.16, 0.16, 0.55, 0.62, -0.13, 0.13, bevel=0.01), prism([(-0.1, 0.62), (0.1, 0.62), (0.07, 0.72), (-0.07, 0.72)], -0.09, 0.09, 'z', 0.005),
                 block(-0.3, 0.26, 0.72, 0.84, -0.1, 0.1, bevel=0.012), cone(0.085, 0.3, (0, 0, 0), 8))
    horn = cone(0.085, 0.32, (0, 0, 0), 8)
    turn(horn, 'z', 90)
    move(horn, -0.3, 0.78, 0)
    m.add('stone-iron', move(join(anvil, horn), 0.3, 0, 1.5))
    m.anchor('anvil', 0.3, 0.84, 1.5, 0)
    m.anchor('smith', -0.5, 0, 1.6, 90)
    # quench trough, tool rack
    m.add('stone-travertine', join(block(-2.3, -1.4, 0, 0.5, 0.9, 1.5, bevel=0.03)))
    m.add('lit-water', block(-2.22, -1.48, 0.38, 0.46, 0.98, 1.42, bevel=0))
    rack = [block(1.5, 2.7, 1.55, 1.62, -0.98, -0.9, bevel=0.01)]
    m.add('stone-timber', join(*rack))
    tools = []
    for k in range(5):
        x = 1.62 + 0.24 * k
        tools.append(tube([(x, 1.55, -0.92), (x, 0.9 + 0.08 * (k % 2), -0.92)], 0.014, 5))
        if k % 2 == 0:
            tools.append(block(x - 0.07, x + 0.07, 0.86, 0.94, -0.96, -0.88, bevel=0.008))
    m.add('stone-iron', tools)
    return m


def oven():
    """The baker's oven, in its own frame (mouth toward +z): a domed oven on a plinth, a stack, a
    table of loaves and a peel leaning by."""
    m = tkit.Model('oven')
    m.add('stone-tufa', block(-1.5, 1.5, 0, 0.9, -1.6, 1.2, bevel=0.04))
    dome = lathe([(0, 0.9), (1.4, 0.9), (1.38, 1.3), (1.2, 1.8), (0.8, 2.2), (0.3, 2.38), (0, 2.4)], 12 if web() else 22)
    m.add('stone-plaster', move(dome, 0, 0, -0.2))
    o = {'u': 0.0, 'w': 0.8, 'y0': 0.9, 'y1': 1.15, 'arch': True}
    G = shift(0, 0, 1.2)
    for v in tkit.voussoirs(0.8, 1.15, 0.5, thick=0.2, n=9, proud=0.05):
        m.add('stone-brick', geo(v).xf(G))
    m.add('stone-fur-black', geo(block(-0.4, 0.4, 0.9, 1.55, -0.5, -0.02, bevel=0)).xf(G))
    m.add('lit-blaze', flames(0.3, 0.36, 6, 'oven').xf(G @ shift(0, 0.92, -0.3)))
    m.add('stone-travertine', geo(block(-0.7, 0.7, 0.86, 0.94, -0.1, 0.35, bevel=0.02)).xf(G))
    m.add('stone-brick', join(block(-0.3, 0.3, 2.2, 4.2, -0.8, -0.2, bevel=0.02), block(-0.38, 0.38, 4.2, 4.36, -0.88, -0.12, bevel=0.02)))
    m.light((0, 1.3, 1.5), 'lit-fire', 160.0, 0.2, 'day')
    m.light((0, 1.3, 1.5), 'lit-fire', 420.0, 0.2, 'night')
    # the table of loaves
    sub = table_set(1.6, 0.8, 0, seed='bread')
    for (lay, mat), geos in sub.parts.items():
        if lay == 'shell':
            m.add(mat, tkit.merge(geos).xf(place(2.6, 0, 1.6, 20)))
    loaves = []
    for k in range(4 if web() else 9):
        lf = ball(0.14, (0, 0, 0), 1, (1, 0.55, 1))
        if not web():
            for a in range(4):                                       # the loaf scored in eight, panis quadratus
                cut = block(-0.15, 0.15, 0.03, 0.09, -0.006, 0.006, bevel=0)
                turn(cut, 'y', 45 * a)
                lf = join(lf, cut)
        loaves.append(geo(move(lf, -0.55 + 0.37 * (k % 4), 0.84 + 0.0, -0.22 + 0.24 * (k // 4))).xf(place(2.6, 0, 1.6, 20)))
    m.add('stone-bread', tkit.merge(loaves))
    peel = join(tube([(0, 0, 0), (0, 2.2, 0)], 0.02, 5), block(-0.16, 0.16, 2.2, 2.6, -0.012, 0.012, bevel=0.004))
    turn(peel, 'z', -14)
    m.add('stone-timber', move(peel, -1.75, 0, 1.3))
    m.add('stone-timber', [move(crate_shape(0.6, 0.35, 0.45), -2.1, 0, 0.4)])
    sack = ball(0.32, (0, 0, 0), 2, (1, 1.15, 0.85))
    m.add('stone-cloth-cream', [move(sack, 1.8, 0.3, 0.2), move(ball(0.3, (0, 0, 0), 2, (1, 1.0, 0.9)), 2.2, 0.28, 0.5)])
    m.anchor('baker', 0.9, 0, 2.2, 200)
    return m


def counting_table():
    """The money-changer's mensa, in its own frame: a table of coin stacks, an abacus, a balance,
    a strongbox. After hours the takings are a hoard."""
    m = tkit.Model('mensa')
    W, D = 1.9, 0.9
    m.add('stone-timber-dark', join(block(-W / 2, W / 2, 0.78, 0.86, -D / 2, D / 2, bevel=0.015), block(-W / 2 + 0.08, -W / 2 + 0.2, 0, 0.78, -D / 2 + 0.06, D / 2 - 0.06, bevel=0.01),
                                    block(W / 2 - 0.2, W / 2 - 0.08, 0, 0.78, -D / 2 + 0.06, D / 2 - 0.06, bevel=0.01), block(-W / 2 + 0.2, W / 2 - 0.2, 0.3, 0.38, -0.04, 0.04, bevel=0.01)))
    m.add('stone-cloth-green', block(-W / 2 + 0.1, W / 2 - 0.1, 0.86, 0.868, -D / 2 + 0.08, D / 2 - 0.08, bevel=0))
    r = tkit.rng('coins')
    stacks = []
    for i in range(4 if web() else 6):
        for k in range(3):
            n = 2 + int(r.random() * 7)
            stacks.append(cylinder(0.035, 0.011 * n, (-0.7 + 0.11 * i, 0.868 + 0.0055 * n, -0.2 + 0.11 * k), 8, 0))
    m.add('stone-gold', stacks)
    # abacus: a bronze frame with rods and beads
    ab = [block(0.1, 0.62, 0.868, 0.89, -0.2, 0.2, bevel=0.004)]
    m.add('stone-bronze', join(*ab))
    beads = []
    for i in range(7):
        x = 0.15 + 0.07 * i
        beads.append(tube([(x, 0.895, -0.17), (x, 0.895, 0.17)], 0.005, 4))
        for k in range(3 if web() else 5):
            beads.append(ball(0.017, (x, 0.9, -0.14 + 0.05 * k + (0.07 if (i + k) % 3 == 0 else 0)), 1))
    m.add('stone-bronze', beads)
    # the balance
    bal = [tube([(0.78, 0.868, 0.1), (0.78, 1.3, 0.1)], 0.012, 5), tube([(0.56, 1.28, 0.1), (1.0, 1.32, 0.1)], 0.008, 4), cylinder(0.07, 0.02, (0.78, 0.878, 0.1), 8, 0)]
    for sx, yy in ((-1, 1.28), (1, 1.32)):
        x = 0.78 + sx * 0.22
        bal.append(lathe([(0, yy - 0.26), (0.085, yy - 0.25), (0.09, yy - 0.235), (0, yy - 0.245)], 10).copy())
        move(bal[-1], x, 0, 0.1)
        bal += [tube([(x, yy, 0.1), (x + 0.08 * math.sin(a), yy - 0.24, 0.1 + 0.08 * math.cos(a))], 0.003, 3) for a in (0, 2.1, 4.2)]
    m.add('stone-bronze', bal)
    # strongbox
    m.add('stone-timber', block(1.2, 2.0, 0, 0.55, -0.35, 0.35, bevel=0.02))
    m.add('stone-iron', join(*[block(1.2 - 0.01, 2.0 + 0.01, 0, 0.56, z - 0.03, z + 0.03, bevel=0.005) for z in (-0.25, 0.25)], block(1.56, 1.64, 0.3, 0.42, 0.34, 0.38, bevel=0.01)))
    # the hoard: coins heaped on and round the strongbox, a few cups
    coin = geo(cylinder(0.04, 0.012, (0, 0, 0), 6, 0))
    hoard = []
    for k in range(40 if web() else 260):
        a, d = r.random() * TAU, 0.36 * r.random() ** 0.7 if k % 5 < 3 else 0.52 + 0.4 * r.random() ** 1.6      # most on its lid, the rest spilt on the ground
        y = 0.56 + 0.16 * (1 - d / 0.36) * r.random() + 0.01 if d < 0.36 else 0.02 + 0.03 * r.random()
        hoard.append(place(1.6 + d * math.sin(a) * 1.1, y, d * math.cos(a) * 0.8) @ tkit.rot('z', r.random() * 50 - 25) @ tkit.rot('x', r.random() * 50 - 25))
    m.add('stone-gold', tkit.scatter(coin, hoard), 'night')
    m.add('stone-gold', [move(lathe([(0, 0), (0.06, 0), (0.02, 0.04), (0.02, 0.12), (0.08, 0.2), (0.09, 0.3), (0.07, 0.3), (0, 0.2)], 10), 1.2, 0.56, 0.1)], 'night')
    m.light((1.6, 1.3, 0.6), 'lit-lamp', 60.0, 0.3, 'night')
    m.anchor('banker', -0.1, 0, -0.75, 0)
    m.anchor('client', 0.3, 0, 1.3, 180)
    m.anchor('hoard', 1.6, 0.95, 0.0, 200)
    return m


def bust(seed=0):
    """An ancestor: a bust on a tapering herm."""
    m = tkit.Model('bust-%s' % (seed,))
    r = tkit.rng(('bust', seed))
    m.add('stone-travertine', join(block(-0.24, 0.24, 0, 0.1, -0.2, 0.2, bevel=0.015), prism([(-0.17, 0.1), (0.17, 0.1), (0.21, 1.2), (-0.21, 1.2)], -0.15, 0.15, 'z', 0.012),
                                    block(-0.26, 0.26, 1.2, 1.27, -0.2, 0.2, bevel=0.015)))
    sh = ball(0.3, (0, 1.38, 0), 2, (1.0, 0.5, 0.62))
    head = ball(0.155, (0, 1.72, 0.02), 2, (0.9, 1.12, 1.0))
    neck = cylinder(0.075, 0.18, (0, 1.57, 0), 8, 0)
    nose = cone(0.03, 0.07, (0, 0, 0), 4)
    turn(nose, 'x', 100)
    move(nose, 0, 1.74, 0.17)
    hair = ball(0.165, (0, 1.76 + 0.02 * r.random(), -0.03), 2, (0.95, 0.95, 1.0))
    m.add('stone-marble', join(sh, head, neck, nose, hair))
    return m


def pot_plant(seed=0, h=0.5):
    m = tkit.Model('pot-%s' % (seed,))
    m.add('stone-clay', lathe([(0, 0), (0.2, 0), (0.3, h), (0.34, h + 0.03), (0.34, h + 0.08), (0.27, h + 0.08), (0.2, 0.06), (0, 0.06)], 8 if web() else 14))
    import flora
    m.add('stone-leaf-box', move(flora.bush(0.32, seed), 0, h + 0.1, 0))
    if not web():
        m.add('stone-sprig-box', flora.foliage([(0, h + 0.36, 0, 0.40, 0.95)], 55, 0.34, ('pot', seed), droop=-0.1))
    return m


def bench(w=1.8):
    m = tkit.Model('bench')
    m.add('stone-travertine', join(block(-w / 2, w / 2, 0.42, 0.52, -0.22, 0.22, bevel=0.02), *[join(block(sx * (w / 2 - 0.25) - 0.09, sx * (w / 2 - 0.25) + 0.09, 0, 0.42, -0.2, 0.2, bevel=0.03)) for sx in (-1, 1)]))
    return m


def hanging_sign(kind='amphora'):
    """A shop's sign: an iron bracket and a painted board cut to the shape of what is sold."""
    m = tkit.Model('sign-' + kind)
    m.add('stone-iron', join(tube([(0, 0, 0), (0, 0, 0.9)], 0.02, 5), tube([(0, -0.5, 0.0), (0, -0.2, 0.09), (0, 0.0, 0.42)], 0.013, 5), block(-0.04, 0.04, -0.56, 0.08, -0.01, 0.025, bevel=0.006), tube([(0, 0, 0.3), (0, -0.14, 0.3)], 0.006, 3), tube([(0, 0, 0.8), (0, -0.14, 0.8)], 0.006, 3)))
    board = block(-0.02, 0.02, -0.74, -0.14, 0.24, 0.86, bevel=0.01)
    m.add('stone-timber-dark', board)
    shapes = {
        'amphora': [(0.5, -0.66), (0.56, -0.5), (0.64, -0.4), (0.62, -0.3), (0.58, -0.26), (0.6, -0.2), (0.5, -0.2), (0.52, -0.26), (0.48, -0.3), (0.46, -0.4), (0.52, -0.5)],
        'hammer': [(0.52, -0.68), (0.58, -0.68), (0.58, -0.36), (0.72, -0.36), (0.72, -0.22), (0.38, -0.22), (0.38, -0.36), (0.52, -0.36)],
        'coin': [(0.55 + 0.2 * math.sin(TAU * k / 14), -0.44 + 0.2 * math.cos(TAU * k / 14)) for k in range(14)],
        'loaf': [(0.55 + 0.24 * math.sin(TAU * k / 14), -0.48 + 0.14 * math.cos(TAU * k / 14)) for k in range(14)],
        'scroll': [(0.38, -0.6), (0.72, -0.6), (0.72, -0.52), (0.68, -0.52), (0.68, -0.3), (0.72, -0.3), (0.72, -0.22), (0.38, -0.22), (0.38, -0.3), (0.42, -0.3), (0.42, -0.52), (0.38, -0.52)],
    }
    for sx in (-1, 1):
        s = prism(shapes[kind], 0.02, 0.035, 'x')
        if sx < 0:
            tkit.mirror(s, 'x')
        m.add('stone-gold', s)
    return m


def torch():
    """A brazier on a tripod for the piazza after hours; an empty bronze bowl by day."""
    m = tkit.Model('brazier')
    legs = [tube([(0.3 * math.sin(a), 0, 0.3 * math.cos(a)), (0.08 * math.sin(a), 1.1, 0.08 * math.cos(a))], 0.02, 5) for a in (0, TAU / 3, 2 * TAU / 3)]
    m.add('stone-iron', join(*legs, lathe([(0.1, 0.5), (0.12, 0.5), (0.12, 0.53), (0.1, 0.53)], 12)))
    m.add('stone-bronze', lathe([(0, 1.08), (0.1, 1.08), (0.3, 1.24), (0.34, 1.34), (0.3, 1.34), (0.1, 1.14), (0, 1.14)], 14))
    m.add('lit-blaze', flames(0.24, 0.6, 7, 'brazier').xf(shift(0, 1.2, 0)), 'night')
    m.light((0, 1.8, 0), 'lit-fire', 260.0, 0.25, 'night')
    return m


def trough():
    m = tkit.Model('trough')
    m.add('stone-travertine', tkit.carve(block(-1.2, 1.2, 0, 0.6, -0.4, 0.4, bevel=0.04), block(-1.08, 1.08, 0.15, 0.7, -0.28, 0.28, bevel=0)))
    m.add('lit-water', block(-1.08, 1.08, 0.4, 0.5, -0.28, 0.28, bevel=0))
    return m


def hay():
    m = tkit.Model('hay')
    import flora
    b = block(-0.5, 0.5, 0, 0.45, -0.3, 0.3, bevel=0.06)
    if not web():
        tkit.dice(b, 0.15)
        flora.rough(b, 0.04, 9, 3)
    m.add('stone-thatch', b)
    m.add('stone-rope', [block(x - 0.012, x + 0.012, -0.005, 0.47, -0.31, 0.31, bevel=0) for x in (-0.25, 0.25)])
    return m