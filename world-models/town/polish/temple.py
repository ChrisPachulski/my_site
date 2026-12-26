# The Workshop's outside, as the piazza sees it: what its pediment, its roof's edge and its foot were bare of. Leaf scrolls and an oak
# wreath carved in the pediment's field, palmettes on its corners and along its eaves, a moulded foot to the podium's sides, and what has
# been planted along it. The building itself is civic.py's.
import math

import bpy  # noqa: F401
import numpy as np

import cast
import civic
import flora
import tkit
from polish.square import made
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, run_moulding, scatter, shift, tube, turn

_rotunda = civic.rotunda
EAVE = 12.38                                                       # the pediment's foot over the room's floor
RISE, HALF = 4.4, 12.2
FIELD = 30.55                                                      # the carved field's face
FOOT = -0.45                                                       # the ground, from the room's floor


def leaf(w=0.5, fat=0.16):
    """One lobe a metre long toward +y: ridged along its middle, its tip turned out."""
    rows = []
    for y, k, z in ((0.0, 0.30, 0.10), (0.22, 0.86, 0.17), (0.5, 1.0, 0.20), (0.76, 0.72, 0.22), (0.95, 0.30, 0.27), (1.0, 0.05, 0.25)):
        rows.append([(-w / 2 * k, y, z * 0.35), (0.0, y, z + fat * k), (w / 2 * k, y, z * 0.35), (0.0, y, 0.0)])
    return loft(rows)


def scroll():
    """A stem that winds in on itself to a flower, a metre from its eye to its back, a leaf at each quarter of its way."""
    line, thick = [], []
    for k in range(38):
        t = k / 37
        a, r = -math.pi / 2 - 1.62 * TAU * t, 1.0 - 0.80 * t ** 0.86
        line.append((r * math.cos(a), r * math.sin(a), 0.03 + 0.09 * t))
        thick.append(0.105 - 0.055 * t)
    parts = [tube(line, thick, 7)]
    for k, size in ((2, 0.74), (7, 0.66), (12, 0.54), (17, 0.42), (23, 0.28)):
        (x0, y0, _), (x1, y1, _) = line[k], line[k + 2]
        one = leaf(0.66)
        for v in one.verts:
            v.co *= size
        turn(one, 'z', math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90 + 38)
        parts.append(move(one, x0, y0, 0.02))
    for k in range(6):                                              # the flower at its eye
        petal = ball(0.095, (0, 0.10, 0.12), 1, (0.72, 1.0, 0.55))
        parts.append(turn(petal, 'z', 60 * k))
    parts.append(ball(0.06, (0, 0, 0.16), 1))
    return geo(join(*parts))


def palmette():
    """A fan of nine leaves over two curls, a metre high, its back flat: what stands on a roof's corners."""
    parts = []
    for k in range(-4, 5):
        one = leaf(0.24, 0.10)
        for v in one.verts:
            v.co *= 0.90 - 0.055 * abs(k)
        parts.append(move(turn(one, 'z', -19 * k), 0, 0.16, 0))
    for s in (-1, 1):
        parts.append(tube([(s * (0.04 + 0.30 * t + 0.13 * math.sin(6.0 * t)), 0.05 + 0.11 * t + 0.10 * (1 - math.cos(5.2 * t)), 0.07) for t in [k / 11 for k in range(12)]], [0.06 - 0.003 * k for k in range(12)], 6))
    parts += [ball(0.10, (0, 0.13, 0.08), 1), block(-0.40, 0.40, -0.06, 0.03, -0.03, 0.17, bevel=0.012)]
    return geo(join(*parts))


def antefix():
    """The small one along an eave: five leaves out of a boss."""
    parts = [ball(0.12, (0, 0.12, 0.06), 1)]
    for k in range(-2, 3):
        x, long = 0.05 * k, 0.92 - 0.10 * abs(k)
        parts.append(move(turn(prism([(-0.05, 0.0), (0.05, 0.0), (0.13, 0.62 * long), (0.0, long), (-0.13, 0.62 * long)], -0.02, 0.10, 'z'), 'z', -27 * k), x, 0.08, 0))
    return geo(join(*parts))


def wreath(m):
    """Oak leaves round the seal, bound at the foot with a ribbon whose ends fly out."""
    y = EAVE + 1.65
    one = made('temple-oak', leaf, 0.46)                            # the shrine's wreath is of the same (edges.py)
    at = []
    for k in range(34):
        for row, (r, out, size) in enumerate(((1.50, 0.02, 0.34), (1.60, 0.00, 0.30))):
            a = TAU * (k + 0.5 * row) / 34
            side = 1 if math.sin(a) > 0 else -1                       # both halves climb from the knot
            at.append(shift(0, y, FIELD + out) @ tkit.rot('z', -math.degrees(a)) @ shift(0, r - 0.10, 0) @ tkit.rot('z', side * (-52 + 26 * row)) @ np.diag([size, size, size, 1.0]))
    m.add('stone-marble', scatter(one, at))
    m.add('stone-marble', geo(join(*[ball(0.045, (1.62 * math.sin(TAU * k / 17), y + 1.62 * math.cos(TAU * k / 17), FIELD + 0.12), 1) for k in range(17)])))


def field(m):
    """The scrolls that fill the pediment either side of the seal, each smaller than the last toward the corner."""
    one = scroll()
    at, x = [], 2.02
    for k in range(6):
        room = RISE * (1 - (x + 0.55) / HALF) - 0.62                  # what the raking cornice leaves over its middle
        r = max(0.16, room / 2.18)
        x += r * 0.98
        y = EAVE + 0.10 + r * 1.04
        for s in (-1, 1):
            at.append(place(s * x, y, FIELD, 0, (s * r, r * (1 if k % 2 == 0 else -1), r * 0.92)))
        x += r * 0.98
    m.add('stone-marble', scatter(one, at))


def small_palmette():
    from polish.west.kit import thin                                # here, and not above: that kit is built on this folder's
    return thin(palmette(), 380)


def edge(m):
    """Palmettes: a great one on each corner of the pediment, and small ones along both eaves behind them."""
    one = made('temple-palmette', small_palmette)    # and the shrine's corners have the same
    corner = [place(s * HALF, EAVE + 0.45 + 0.33, 31.0, 0, 1.15) for s in (-1, 1)]
    along = [place(s * (HALF + 0.02), EAVE + 0.30, 19.7 + 0.92 * k, 90 * s, 0.40) for s in (-1, 1) for k in range(12)]
    m.add('stone-marble', scatter(one, corner))
    m.add('stone-marble', scatter(antefix(), along))


def podium(m):
    """The podium's sides: a rolled foot, a face in courses and a lip, where there was a sawn edge on the grass."""
    foot = [(0, FOOT - 0.10), (0.15, FOOT - 0.10), (0.15, FOOT + 0.05), (0.13, FOOT + 0.10), (0.08, FOOT + 0.125), (0.05, FOOT + 0.15), (0, FOOT + 0.16)]
    lip = [(0, -0.115), (0.03, -0.115), (0.055, -0.085), (0.085, -0.07), (0.09, -0.03), (0.075, -0.012), (0, -0.012)]
    for s in (-1, 1):
        for prof in (foot, lip):
            m.add('stone-marble', run_moulding(prof, (s * HALF, 18.9), (s * HALF, 31.18), s))


def planting(m):
    """Along the podium's sides: acanthus, box and a rose gone wild, thick and thin, with a jar somebody waters them from."""
    r = tkit.rng('podium')
    box, grass = [], []
    for s in (-1, 1):
        z = 19.6
        while z < 30.8:
            size = 0.26 + 0.30 * r.random()
            x = s * (HALF + 0.28 + size * 0.7)
            lumps = [(x + 0.4 * size * (r.random() - 0.5), FOOT + size * (0.55 + 0.35 * j), z + 0.5 * size * (r.random() - 0.5), size * (0.95 - 0.2 * j), 0.9) for j in range(2)]
            box += flora.foliage(lumps, int(16 + 42 * size), 0.36, ('podium', s, round(z, 1)), n=1).mats
            for _ in range(3):
                grass.append(place(s * (HALF + 0.2 + 0.9 * r.random()), FOOT - 0.03, z + 0.8 * r.random(), 360 * r.random()) @ np.diag([0.34, 0.16 + 0.22 * r.random(), 0.34, 1.0]))
            z += size * 1.5 + 1.3 * r.random() ** 2
    m.add('stone-sprig-box', scatter(flora.card(n=1), box))
    m.add('stone-blade-grass', scatter(flora.card(1.0), grass))


def lanterns(m):
    """Four lanterns on long chains behind the front row of columns: after hours all but the middle of the front was one dark lilac."""
    cap = lathe([(0.0, 0.46), (0.035, 0.45), (0.05, 0.40), (0.10, 0.37), (0.19, 0.30), (0.20, 0.27), (0.17, 0.27)], 6)
    foot = lathe([(0, -0.31), (0.03, -0.29), (0.02, -0.26), (0.08, -0.23), (0.15, -0.20), (0.16, -0.17), (0.0, -0.17)], 6)
    bars = [tube([(0.145 * math.sin(TAU * k / 6), -0.18, 0.145 * math.cos(TAU * k / 6)), (0.175 * math.sin(TAU * k / 6), 0.28, 0.175 * math.cos(TAU * k / 6))], 0.011, 4) for k in range(6)]
    link = geo(block(-0.011, 0.011, 0, 0.085, -0.005, 0.005, bevel=0))
    rose = geo(lathe([(0, 9.42), (0.16, 9.42), (0.12, 9.34), (0.05, 9.30), (0, 9.28)], 12))
    pane = geo(lathe([(0.128, -0.17), (0.158, 0.27)], 6))
    flame = geo(lathe([(0, -0.10), (0.024, -0.05), (0.020, 0.02), (0, 0.10)], 8))
    wax = geo(lathe([(0.03, -0.17), (0.03, -0.09), (0, -0.09)], 10))
    spots = [(x, 4.15 + 0.25 * (abs(x) < 8), 28.3) for x in (-9.257, -6.171, 6.171, 9.257)]
    at = [place(*p, 30) for p in spots]
    for p in spots:
        m.light((p[0], p[1] + 0.02, p[2]), 'lit-lamp', 150.0, 0.12, 'night')
    m.add('stone-bronze', scatter(geo(join(cap, foot, *bars)), at))
    m.add('stone-bronze', scatter(link, [place(p[0], y, p[2], 90 * (k % 2)) for p in spots for k, y in enumerate(np.arange(p[1] + 0.44, 9.3, 0.075))]))
    m.add('stone-bronze', scatter(rose, [shift(p[0], 0, p[2]) for p in spots]))
    m.add('stone-wax', scatter(wax, at))
    m.add('stone-glass', scatter(pane, at), 'day')
    m.add('lit-lamp', scatter(flame, at), 'night')


def rotunda():
    """civic.rotunda(), carved, lit and planted."""
    m = _rotunda()
    for dress in (field, wreath, edge, podium, lanterns, planting):
        dress(m)
    return m


def sleek(m):
    """The dragon's body grown together out of its separate limbs, muscle running from one into the next."""
    for key in [k for k in m.parts if k[1].startswith('stone-scale')]:
        whole = tkit.merge(m.parts[key])
        faces, at = [], 0
        for c in whole.C:
            faces.append([int(i) for i in whole.L[at:at + c]])
            at += c
        mesh = bpy.data.meshes.new('sleek')
        mesh.from_pydata(whole.V.tolist(), [], faces)
        o = bpy.data.objects.new('sleek', mesh)
        bpy.context.scene.collection.objects.link(o)
        red = key[1].endswith('red')
        grow = o.modifiers.new('grow', 'REMESH')
        grow.mode, grow.voxel_size = 'VOXEL', 0.13
        ease = o.modifiers.new('ease', 'SMOOTH')
        ease.factor, ease.iterations = 0.5, 9
        thin = o.modifiers.new('thin', 'DECIMATE')
        thin.ratio = 0.10 if red else 0.065                         # it lies forty metres from whoever looks at it, fifteen up
        done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        V = np.array([v.co for v in done.vertices])
        F = [list(p.vertices) for p in done.polygons]
        bpy.data.objects.remove(o)
        m.parts[key] = [tkit.Geo(V, np.array([i for f in F for i in f], dtype=np.int64), np.array([len(f) for f in F], dtype=np.int64))]
    return m


def winged(make):
    """cast.dragon(), but the great one on the roof has skin that hangs between its fingers, drawn thin over veins and torn a little at the
    rim, where five flat panels stood against the sky."""
    def dragon(name, *a, **k):
        r = make(name, *a, **k)
        if name != 'great-dragon':
            return r
        posed = r.pose
        r.pose = lambda *a_, **k_: sleek(posed(*a_, **k_))
        s = r.unit
        skin = next(mat for _, mat, _ in r.parts if 'membrane' in mat)
        r.parts = [p for p in r.parts if p[1] != skin]
        rr = tkit.rng('great-wings')
        for sg, side in ((-1, 'R'), (1, 'L')):
            sh, el, wr = (np.array(r.bones[b + side][1]) for b in ('wing.', 'wing-fore.', 'wing-hand.'))
            tips = [wr + s * np.array(v) for v in ((sg * 1.0, 0.25, -0.2), (sg * 0.75, -0.25, -1.0), (sg * 0.25, -0.5, -1.45))]
            root = s * np.array((sg * 0.16, 0.74, -0.3))
            for tip in tips:
                r.add('wing-hand.' + side, skin, tube([wr, (wr + tip) / 2 + np.array([0, 0.012 * s, 0]), tip], [0.17, 0.125, 0.045], 8))
            for bone, p0, p1, p2 in (('wing-hand.', wr, tips[0], tips[1]), ('wing-hand.', wr, tips[1], tips[2]), ('wing-fore.', el, wr, tips[2]), ('wing-fore.', el, tips[2], root), ('wing.', sh, el, root)):
                nu, nv = 5, 10
                out = np.cross(p1 - p0, p2 - p0)
                out *= (-1 if out[1] > 0 else 1) / max(1e-9, np.linalg.norm(out))
                notch = [0.05 * rr.random() * (rr.random() < 0.4) for _ in range(nv + 1)]
                wide = np.linalg.norm(p2 - p1)

                def at(u, j, up=0.0):
                    v = j / nv
                    bow = math.sin(math.pi * v)
                    reach = u * (1 - 0.20 * bow * u - (notch[j] if u > 0.99 and 0 < j < nv else 0))
                    return p0 + reach * ((p1 - p0) * (1 - v) + (p2 - p0) * v) + out * (0.13 * wide * bow * u ** 1.4 + 0.012 * wide * math.sin(5 * math.pi * v) * u + up)
                rows = [[at(0.02 + 0.98 * i / nu, j) for i in range(nu + 1)] + [at(0.02 + 0.98 * i / nu, j, 0.028) for i in range(nu, -1, -1)] for j in range(nv + 1)]
                r.add(bone + side, 'stone-wing', loft(rows))              # the sky comes through it
                for j in (3, 7):
                    r.add(bone + side, skin, tube([at(u, j, 0.014) for u in (0.08, 0.3, 0.55, 0.78, 0.94)], [0.055, 0.048, 0.038, 0.026, 0.012], 5))
        return r
    return dragon


def install():
    cast.dragon = winged(cast.dragon)
    civic.rotunda = rotunda
