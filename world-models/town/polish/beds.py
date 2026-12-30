# What flowers along the piazza's northern edge, on the open ground either side of the porch: poppies, daisies and vetch in drifts by day;
# after hours their heads are shut, small lit mushrooms stand among them in rings, and lanterns hang in the two olives. What stands is under a hand's height.
import math

import bpy  # noqa: F401
import numpy as np

import detail
import layout
import parts
import tkit
from tkit import TAU, geo, join, lathe, move, place, scatter, turn


EYES = {'stone-petal-poppy': 'stone-fur-black', 'stone-petal-gold': 'stone-leather'}      # a poppy's heart is black


def flower(petals, long, cup, stem, wild=False):
    """(stem and leaves, petals, eye) of one flower, a few triangles each. cup 0 is a flat star of petals, above that a bowl as deep."""
    if wild:                                                        # out of doors: thin in the stalk, with narrow leaves and a second one still shut; what is sold cut or stands in a pot is plain
        stalk = join(tkit.tube([(0, 0, 0), (0.016, stem * 0.55, 0.004), (0.008, stem, 0)], [0.0024, 0.0020, 0.0017], 3),
                     tkit.tube([(0, 0, 0), (-0.030, stem * 0.52, 0.012), (-0.050, stem * 0.70, 0.022), (-0.066, stem * 0.66, 0.030)], [0.0019, 0.0016, 0.0014, 0.0012], 3),      # and one still in bud, which hangs its head
                     move(lathe([(0, -0.022), (0.0078, -0.009), (0, 0.004)], 4), -0.067, stem * 0.655, 0.031))
        blades = [turn(turn(tkit.prism([(-0.006, 0), (0.006, 0), (0.009, tall * 0.5), (0.001, tall), (-0.006, tall * 0.45)], -0.0008, 0.0008, 'z'), 'x', lean), 'y', a) for a, tall, lean in ((30, 0.12, 34), (150, 0.10, 48), (265, 0.09, 40))]
    else:
        stalk = tkit.tube([(0, 0, 0), (0.008, stem, 0)], [0.0036, 0.0026], 3)
        blades = [turn(turn(tkit.prism([(-0.010, 0), (0.010, 0), (0.002, tall)], -0.001, 0.001, 'z'), 'x', 34), 'y', a) for a, tall in ((30, 0.11), (190, 0.08))]
    if cup and petals == 4:                                         # a poppy: four broad thin petals that lap, crumpled at the rim
        n = 12
        head = lathe([(0.004, 0), (long * 0.62, cup * 0.28), (long, cup), (long * 0.60, cup * 0.40), (0, cup * 0.12)], n)
        for v in head.verts:
            a, q = math.atan2(v.co.x, v.co.z), math.hypot(v.co.x, v.co.z) / long
            lobe = abs(math.cos(2 * a)) ** 0.5
            v.co.x *= 1 - 0.20 * q * (1 - lobe)
            v.co.z *= 1 - 0.20 * q * (1 - lobe)
            v.co.y += cup * q * q * (0.20 * math.cos(2 * a + 0.6) + 0.16 * math.sin(7 * a) - 0.25 * (1 - lobe))
    elif cup:
        head = lathe([(0.004, 0), (long * 0.7, cup * 0.35), (long, cup), (long * 0.55, cup * 0.45), (0, cup * 0.12)], petals + 1)
    else:
        star = [((long if k % 2 else long * 0.42) * math.cos(math.pi * k / petals), (long if k % 2 else long * 0.42) * math.sin(math.pi * k / petals)) for k in range(2 * petals)]
        head = turn(tkit.prism(star, -0.001, 0.002, 'z'), 'x', -90)
    eye = lathe([(0.0105, 0.001), (0.0085, 0.010), (0, 0.012)], 7) if petals == 4 else lathe([(0.0075, 0.002), (0.006, 0.008), (0, 0.009)], 5)
    return geo(join(stalk, *blades)), geo(move(head, 0.008, stem, 0)), geo(move(eye, 0.008, stem + cup * 0.12, 0))


def petal(r, wide):
    """One petal of a poppy, seen from both sides: narrow at its foot, broad and creased like thin paper at its rim. About a unit long, out along +z."""
    a, b, n, rows = TAU * r.random(), 0.06 + 0.05 * r.random(), 3, 2
    P = []
    for j in range(rows + 1):
        v = 0.10 + 0.90 * j / rows
        for i in range(n + 1):
            s = 2 * i / n - 1
            crease = b * v * math.sin(5.2 * s + a) + 0.05 * v * r.gauss(0, 1)
            P.append((s * wide * (0.22 + 0.80 * v ** 0.8), 0.10 + 0.76 * v ** 1.2 - 0.12 * v ** 4 + crease - 0.10 * s * s * v, (0.94 + 0.10 * r.random()) * v - 0.26 * s * s * v))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(rows) for i in range(n)]
    n_ = len(P)                                                     # its back has corners of its own, a hair behind: two faces on the same ones are taken for one
    L = [k for f in F for k in f] + [k + n_ for f in F for k in reversed(f)]
    return tkit.Geo(np.array(P + [(x, y - 0.012, z) for x, y, z in P]), np.array(L, dtype=np.int64), np.full(2 * len(F), 4, dtype=np.int64))


def poppy(r, tall, state='open', long=0.044):
    """(green, petals, heart, shut) of one poppy: a thin stalk that bends over at its neck, and a bowl of four petals looking out where it leans.
    state: 'open', or 'bud', which hangs its head, or 'pod', what is left when the petals are down."""
    a, nod = TAU * r.random(), math.radians({'open': 22 + 34 * r.random(), 'bud': 150, 'pod': 8}[state])
    s, c, lean = math.sin(a), math.cos(a), tall * (0.10 + 0.16 * r.random())
    top = np.array([lean * s, tall, lean * c])
    neck = top - np.array([0.020 * math.sin(nod) * s, 0.020 if state != 'bud' else -0.012, 0.020 * math.sin(nod) * c])
    green = [geo(tkit.tube([(0, 0, 0), (lean * 0.25 * s, tall * 0.55, lean * 0.25 * c), tuple(neck), tuple(top)], [0.0024, 0.0019, 0.0016, 0.0016], 3))]
    b = a + 2.0 + 2.0 * r.random()                                  # and a leaf or two at its foot, cut like a feather
    for k in range(2):
        q = 0.07 + 0.05 * r.random()
        green.append(geo(tkit.prism([(-0.004, 0), (0.004, 0), (0.016, q * 0.45), (0.006, q * 0.5), (0.011, q * 0.78), (0, q), (-0.013, q * 0.62), (-0.005, q * 0.52)], -0.0006, 0.0006, 'z')).xf(tkit.rot('y', math.degrees(b) + 150 * k) @ tkit.rot('x', 38 + 22 * r.random())))
    H = np.eye(4)
    H[:3, :3] = (tkit.rot('y', math.degrees(a)) @ tkit.rot('x', math.degrees(nod)) @ tkit.rot('y', 360 * r.random()))[:3, :3]
    H[:3, 3] = top
    if state == 'open':
        by = [petal(r, w).xf(H @ tkit.rot('y', y + 14 * (r.random() - 0.5)) @ tkit.rot('x', t) @ place(scale=long * q)) for w, y, t, q in ((0.98, 0, 14 * r.random(), 1.06), (0.98, 180, 14 * r.random(), 1.06), (0.84, 90, -9, 0.92), (0.84, 270, -9, 0.92))]
        heart = geo(lathe([(0.36, 0.17), (0.30, 0.26), (0.15, 0.34), (0.12, 0.46), (0, 0.50)], 6)).xf(H @ place(scale=long))
        return green, by, [heart], [geo(lathe([(0, 0.0), (0.0085, 0.010), (0.0100, 0.022), (0, 0.044)], 5)).xf(H)]
    green.append(geo(lathe([(0, -0.004), (0.0085, 0.008), (0.0095, 0.018), (0.004, 0.026), (0, 0.027)] if state == 'bud' else [(0, 0), (0.0070, 0.008), (0.0085, 0.018), (0.0105, 0.020), (0, 0.024)], 5)).xf(H))
    return green, [], [], []


def poppies(seed, wide, heights):
    """(green, petals, hearts, shut) of a clump of poppies as they come up together, no two of one height, wide metres about."""
    r = tkit.rng(('poppies', seed))
    parts_ = [[], [], [], []]
    for k, tall in enumerate(heights):
        a, d = 2.4 * k + r.random(), wide * ((k + 0.3) / len(heights)) ** 0.5
        M = place(d * math.sin(a), 0, d * math.cos(a))
        for into, some in zip(parts_, poppy(r, tall, 'bud' if k % 7 == 3 else 'pod' if k % 7 == 5 else 'open', 0.040 + 0.012 * r.random())):
            into += [g.xf(M) for g in some]
    return [tkit.merge(p) for p in parts_]


def mushroom():
    """(stalk, cap) of a small one that lights itself."""
    stalk = tkit.tube([(0, 0, 0), (0.007, 0.022, 0.002), (0, 0.062, 0)], [0.0095, 0.0060, 0.0055], 6, caps=False)
    cap = lathe([(0.005, 0.066), (0.022, 0.058), (0.038, 0.047), (0.040, 0.051), (0.035, 0.066), (0.022, 0.081), (0.008, 0.088), (0, 0.089)], 11)
    return geo(stalk), geo(cap)


def drifts(r, spots, wide, count):
    """Where flowers of one kind come up: thick about each spot, thin away from it, never on the paving."""
    out = []
    for x, z in spots:
        for _ in range(count):
            a, d = r.random() * TAU, wide * r.random() ** 1.5
            px, pz = x + d * math.sin(a) * 1.5, z + d * math.cos(a) * 0.7
            if detail.open_ground(px, pz) and abs(px) > 13.9:
                out.append((px, pz))
    return out


def beds(m):
    r = tkit.rng('beds')
    kinds = (
        ('stone-petal-poppy', None, [(15.6, 31.6), (-18.4, 31.4), (24.4, 30.6), (-25.6, 31.4)], 1.1, 15),
        ('stone-petal-white', flower(8, 0.024, 0, 0.10, True), [(17.6, 31.7), (-15.4, 31.5), (22.6, 31.8), (-22.8, 31.8), (14.9, 27.5), (-15.2, 26.4)], 1.1, 12),
        ('stone-petal-violet', flower(5, 0.014, 0.022, 0.13, True), [(19.6, 30.8), (-20.6, 31.6), (26.0, 31.6), (-14.6, 29.4), (16.2, 23.5)], 0.9, 12),
        ('stone-petal-gold', flower(6, 0.022, 0, 0.12, True), [(21.0, 31.9), (-24.2, 30.4), (15.0, 30.0), (-17.0, 28.6)], 0.9, 12),
    )
    for petal, one, spots, wide, count in kinds:
        at = [place(x, -0.03, z, 360 * r.random(), 0.65 + 0.55 * r.random() ** 2) @ tkit.rot('x', 16 * (r.random() - 0.5)) @ tkit.rot('z', 16 * (r.random() - 0.5)) for x, z in drifts(r, spots, wide, count)]
        if one is None:                                             # the poppies come up by threes, of three heights
            for some, clump in ((at[::6], poppies('a', 0.13, (0.19, 0.135, 0.165, 0.11))), (at[3::6], poppies('b', 0.15, (0.15, 0.19, 0.12)))):
                for mat, g, lay in zip(('stone-leaf-box', petal, EYES[petal], petal), clump, (None, 'day', 'day', 'night')):
                    m.add(mat, scatter(g, some), *([lay] if lay else []))
            continue
        stalk, head, eye = one
        m.add('stone-leaf-box', scatter(stalk, at))
        m.add(petal, scatter(head, at), 'day')
        m.add(EYES.get(petal, 'stone-petal-gold'), scatter(eye, at), 'day')
        bud = geo(lathe([(0, 0.0), (0.007, 0.006), (0.009, 0.018), (0, 0.036)], 5))
        tall = float(head.V[:, 1].min())
        m.add(petal, scatter(bud, [M @ tkit.shift(0.008, tall, 0) for M in at]), 'night')
    stalk, cap = mushroom()
    stalks, caps = [], {}
    rings = [(16.8, 31.0, 0.55, 11), (-16.6, 30.9, 0.42, 9), (23.4, 31.4, 0.3, 5), (-23.6, 31.2, 0.6, 10), (-19.5, 27.0, 0.5, 6), (14.4, 25.0, 0.3, 5), (-14.3, 28.0, 0.25, 5)]
    for n, (x, z, wide, count) in enumerate(rings):
        for k in range(count):
            a, d = TAU * (k + 0.5 * r.random()) / count, wide * (0.85 + 0.3 * r.random())
            px, pz = x + d * math.sin(a), z + d * math.cos(a)
            if not detail.open_ground(px, pz):
                continue
            M = place(px, -0.03, pz, 360 * r.random(), (1.0, 0.8 + 0.9 * r.random(), 1.0)) @ tkit.rot('x', 20 * (r.random() - 0.5)) @ np.diag([0.7 + 0.9 * r.random()] * 3 + [1.0])
            stalks.append(M)
            caps.setdefault(('lit-cap-cyan', 'lit-cap-violet', 'lit-cap-cyan', 'lit-cap-magenta')[n % 4], []).append(M)
    m.add('stone-cloth-cream', scatter(stalk, stalks), 'night')
    for mat, Ms in caps.items():
        m.add(mat, scatter(cap, Ms), 'night')


def hung(town):
    """What layout.town() lays, and after hours three lanterns on cords in each of the two olives by the porch: the ground there was one black."""
    out = town()
    for model, M, _ in list(out):
        x, z = M[0, 3], M[2, 3]
        if not model.name.startswith('olive') or not 18 < abs(x) < 22 or not 25 < z < 29:
            continue
        m = tkit.Model('lamps-in-olive')
        r = tkit.rng(('hung', x > 0))
        tips = [M @ np.array([a, b, c, 1.0]) for a, b, c, _ in model.anchors.values()]
        near = sorted(tips, key=lambda p: -p[2])[:3]                     # the boughs on the paving's side
        for k, p in enumerate(near):
            at = (p[0] - x, max(2.25, p[1] - 0.75 - 0.35 * r.random()), p[2] - z)
            m.add('stone-rope', tkit.tube([(at[0], at[1] + 0.2, at[2]), (at[0], p[1] + 0.35, at[2])], 0.006, 3), 'night')
            parts.lantern(m, place(*at, 40 * k), 'night', 55.0, size=0.8 - 0.1 * k)
        m.lights = [(lay, at, key, 105.0, r_) for lay, at, key, _, r_ in m.lights[:1]]      # one light a tree is enough for the ground under it
        out.append((m, place(x, 0, z), 'night'))
    return out


def install():
    town = layout.town
    layout.town = lambda: hung(town)
    grown = detail.weeds

    def weeds():
        m = grown()
        beds(m)
        return m
    detail.weeds = weeds
