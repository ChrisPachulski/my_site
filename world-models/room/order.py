# The carved parts of the room's order (src/world/order.js), one object each in public/world/models/order.glb:
#   pilaster  a pilaster's pedestal and attic base, 0.66 m
#   shaft     its fluted shaft, 0.44 m wide, up to the capital's foot at 3.69 m
#   capital   its Corinthian capital, 0.51 m high (1.16 of the shaft's width, as the Pantheon's)
#   <part>-far   the same with less in it, for an eye further off than order.js FAR
#   newel     the stair's newel, 1.2 m, panelled on its four sides
#   rosette   the flower in a vault's coffer, 1 m across (scaled where it is set): two rings of petals on sepals
#   scroll    the console under a tread's end, 42 mm out from the string
#   bracket   what the wall's handrail stands on: a turned rose and a bent arm, 0.2 m out
#   knob      the turned end of that rail, along +x
# Each has its own local frame: +z out of the wall it stands on, +y up, its back on z = 0. The shade is
# baked per object, with the wall, the slab or the coffer it is set on in the way of the light. The room paints
# them itself (stone, or bronze for the bracket and the knob). The rest of what is carved or cast is fittings.py's.
# Places are written in 16 bits,
# normals and shade in 8 (write_small), so a part's node carries its size: order.js takes it from there.
#
#   node scripts/build-world-models.mjs room/order
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh                                                 # noqa: E402
import _kit as kit                                           # noqa: E402  (the kit as order.py was written for it)
from _carve import Parts, bezier, boss, leaf, petals, profile, put, roof_at, sheet, sized, spiral, spun, tube, wall_at, wrapped, write_small  # noqa: E402
from mathutils import Matrix, Vector                         # noqa: E402

D = 0.44                                                     # the shaft's width: every size of the capital is a share of it
CAP = 0.51                                                   # its height
TAU = math.tau


PEDESTAL = '120 0 l120 12 l120 95 l112 100 b8 122 v94 134 h78 158 l78 330 l86 334 h108 366 l115 368 l115 402 l100 420 l-100 420'
BASE = '65 0 l65 10 l65 70 l43 70 b24 128 l41 128 l41 138 h17 156 v32 172 l34 180 l26 180 b16 210 l20 210 l20 220 h0 240'
NECK = '0 0 l7 2 l7 10 b12 34 l0 36'
CAPSTONE = '0 0 l12 0 l12 50 l20 54 l20 100 h48 130 l60 132 l60 172 h80 196 l88 197 l88 220 l-95 220'
PANEL = '0 0 l22 0 l22 16 h36 34 v20 54 l16 56 l16 66 h6 80 l6 88'


def pilaster(prop):
    wrapped(prop, PEDESTAL, D / 2, 0.0)
    wrapped(prop, BASE, D / 2, 0.42, back=-0.12)


def shaft(prop):
    stone = 'stone-trim'
    foot, neck, cap = 0.66, 3.655, 3.69                      # its two ends, the capital's foot
    half = D / 2
    wrapped(prop, NECK, half, neck, back=-0.12)
    for s in (-1, 1):
        prop.add_sheet(stone, sheet(lambda i, j, s=s: (s * half, (foot, foot + 0.09, neck - 0.09, cap)[j], (-0.12, 0.0)[i]), 1, 3, front=(s, 0, 0)), front=(s, 0, 0))
    # seven flutes, each three times the fillet between them, closed at both ends in a half round
    e = D / 29
    f = 3 * e
    ends = [(0.0, 0.0), (0.12, 0.66), (0.5, 1.0)]
    a, b = foot + 0.035, neck - 0.035
    rows = [(foot, 0.0)] + [(a + t * f, k) for t, k in ends] + [(b - t * f, k) for t, k in reversed(ends)] + [(neck, 0.0)]
    arc = [-math.cos(math.pi * i / 4) for i in range(5)]

    def at(i, j):
        y, k = rows[j]
        n, m = divmod(i, 7)
        x0 = -half + n * 4 * e
        if n == 7 or m == 0:
            return (x0, y, 0.0)
        if m == 6:
            return (x0 + e + f, y, 0.0)
        c = arc[m - 1]
        return (x0 + e + f / 2 + c * k * f / 2, y, -math.sqrt(max(0.0, 1 - c * c)) * k * f * 0.42)
    face = sheet(at, 50, len(rows) - 1)
    bmesh.ops.dissolve_degenerate(face, dist=1e-5, edges=face.edges)
    prop.add_sheet(stone, face, smooth=50)


def newel(prop):
    e = 0.095
    for turn in range(4):
        def turned(bm):
            bm.transform(Matrix.Rotation(turn * math.pi / 2, 4, 'Y'))
            return bm
        look = Matrix.Rotation(turn * math.pi / 2, 4, 'Y') @ Vector((0, 0, 1))
        for text, y in ((PEDESTAL, 0.0), (CAPSTONE, 1.09)):
            pts = [(o / 2, h / 2) for o, h in profile(text)]
            prop.add_sheet('stone-trim', turned(sheet(lambda i, j: ((e + pts[j][0]) * (1 if i else -1), y + pts[j][1], e + pts[j][0]), 1, len(pts) - 1)), front=look, smooth=40)
        prop.add_sheet('stone-trim', turned(sheet(lambda i, j: (e * (1 if i else -1), (0.2, 0.28, 1.01, 1.1)[j], e), 1, 3)), front=look)
        pts = [(o / 2, h * 0.4) for o, h in profile(PANEL)]
        box = ((-1, 0), (1, 0), (1, 1), (-1, 1))
        prop.add_sheet('stone-trim', turned(sheet(lambda i, j: (box[i][0] * (0.07 - pts[j][1]), 0.25 + pts[j][1] if box[i][1] == 0 else 1.0 - pts[j][1], e + pts[j][0]), 4, len(pts) - 1, closed=True)), front=look, smooth=40)


def capital(prop, fine=True):
    """Its foot on y = 0."""
    stone = 'stone-trim'
    half = D / 2
    bell = [(0.0, half - 0.012, -0.012), (0.16, half - 0.010, -0.010), (0.33, half + 0.004, 0.002), (0.425, half + 0.040, 0.030), (0.440, half + 0.044, 0.034)]
    for j in range(4):                                       # the bell: front and two returns
        (y0, w0, z0), (y1, w1, z1) = bell[j], bell[j + 1]
        ring = [[(-w, y, -0.1), (-w, y, z), (w, y, z), (w, y, -0.1)] for y, w, z in ((y0, w0, z0), (y1, w1, z1))]
        for s in range(3):
            prop.add_sheet(stone, sheet(lambda i, k, s=s, ring=ring: ring[k][s + i], 1, 1, front=((-1, 0, 0), (0, 0, 1), (1, 0, 0))[s]))
    for x in (-0.111, 0.111):                                # the lower ring: two in front, one on each return
        prop.add_sheet(stone, put(leaf(0.146, 0.106, 0.036, 0.035, lobes=6 if fine else 4, fine=fine), x, 0.0, 0.006), smooth=78)
    for s in (-1, 1):
        prop.add_sheet(stone, put(leaf(0.148, 0.066, 0.028, 0.026, lobes=4 if fine else 3, turn=4 if fine else 3, fine=fine), s * (half + 0.002), 0.0, -0.045, s * 90), front=(s, 0, 0), smooth=78)
    prop.add_sheet(stone, put(leaf(0.280, 0.098, 0.042, 0.038, lobes=6 if fine else 5, fine=fine), 0.0, 0.0, -0.004), smooth=78)
    for s in (-1, 1):                                        # the upper ring's corner leaves, turned to the corner
        prop.add_sheet(stone, put(leaf(0.284, 0.090, 0.052, 0.036, lobes=6 if fine else 5, fine=fine), s * (half - 0.008), 0.0, -0.010, s * 40), front=(s, 0, 1), smooth=78)
        # the corner volute: up from the stem between the leaves, out to the abacus's horn and round, its eye standing out
        a = math.radians(38)
        way = Vector((-s * math.sin(a), 0, math.cos(a)))
        up = bezier((0.0, 0.0), (0.02, 0.10), (0.07, 0.172), (0.158, 0.172), 5)
        roll = spiral(0.158, 0.124, 0.048, 0.013, 90, -420, 15) if fine else spiral(0.158, 0.124, 0.046, 0.016, 90, -300, 7)
        there = lambda u, v, a=a, s=s: (s * (0.108 + u * math.cos(a)), 0.268 + v, 0.016 + u * math.sin(a) * 0.62)
        prop.add(stone, tube([there(u, v) for u, v in up[:-1] + roll], way, 0.024, 0.0085, taper=lambda t: 0.72 + 0.28 * min(1.0, t * 2.5)))
        heart = Vector(there(0.158, 0.124))
        side = Vector((s * math.cos(a), 0, math.sin(a) * 0.62))
        for reach, r, n in ((0.012, 0.040, 8), (0.027, 0.012, 6)) if fine else ():       # the snail's cheek behind the turns, and the eye
            rim = [heart + way * reach + side * (r * math.cos(TAU * i / n)) + Vector((0, r * math.sin(TAU * i / n), 0)) for i in range(n)]
            back = heart - way * reach
            cone = [heart + way * (reach + (0.006 if r < 0.02 else -0.004)), back]
            bm = bmesh.new()
            ring = [bm.verts.new(p) for p in rim]
            tipv = bm.verts.new(cone[0])
            for i in range(n):
                bm.faces.new((ring[i], ring[(i + 1) % n], tipv))
            if r < 0.02:
                root = [bm.verts.new(p - way * reach) for p in rim]
                for i in range(n):
                    bm.faces.new((ring[i], root[i], root[(i + 1) % n], ring[(i + 1) % n]))
            bm.normal_update()
            prop.add_sheet(stone, bm, front=way)
        # a long leaf laid up the volute's stem, its tip under the scroll
        stem = [there(u, v) for u, v in bezier((-0.012, -0.03), (0.0, 0.07), (0.05, 0.135), (0.132, 0.142), 5)]

        def blade(i, j, stem=stem, way=way, s=s):
            p = Vector(stem[j])
            t = j / 5
            u = (i - 2) / 2
            w = 0.036 * math.sin(math.pi * (0.22 + 0.70 * t)) * (1.0 + (0.16 if j % 2 else -0.10) * abs(u))
            return p + way * (u * w + 0.006) + Vector((s * 0.018, -0.024, 0.012)) * (1 - 0.8 * u * u + (0.25 if i % 2 else 0.0)) * (0.5 + 0.5 * t)
        if fine:
            prop.add_sheet(stone, sheet(blade, 4, 5, front=(s, -0.5, 1)), front=(s, -0.5, 1))
        # the inner helix, meeting its twin under the flower
        up = bezier((0.0, 0.0), (0.0, 0.08), (0.03, 0.13), (0.062, 0.130), 4)
        roll = spiral(0.062, 0.100, 0.030, 0.009, 90, -320, 10) if fine else spiral(0.062, 0.100, 0.028, 0.012, 90, -230, 5)
        prop.add(stone, tube([(s * (0.102 - u), 0.268 + v, 0.034 + u * 0.12) for u, v in up[:-1] + roll], (0, 0, 1), 0.015, 0.0062))
        prop.add(stone, tube([(s * 0.107, 0.17, 0.014), (s * 0.107, 0.225, 0.026), (s * 0.107, 0.262, 0.030), (s * 0.107, 0.280, 0.030)], (1, 0, 0), 0.020, 0.012, taper=lambda t: 0.62 + 0.62 * t * t))
    # the abacus: hollowed in front, its horns cut; a cavetto, a fillet and an ovolo
    plan = [(-0.296, -0.10), (-0.302, 0.064), (-0.274, 0.092)]
    plan += [(-0.274 + 0.548 * i / 10, 0.092 - 0.056 * math.sin(math.pi * i / 10)) for i in range(1, 10)]
    plan += [(0.274, 0.092), (0.302, 0.064), (0.296, -0.10)]
    steps = [(0.440, -0.030), (0.446, -0.012), (0.462, -0.020), (0.474, -0.010), (0.478, -0.001), (0.485, -0.001), (0.487, -0.007), (0.500, 0.004), (0.510, 0.004)]

    def edge(i, j):
        x, z = plan[i]
        y, o = steps[j]
        k = 1 + o / 0.30
        return (x * k, y, z + (o if z > 0 else 0))
    prop.add_sheet(stone, sheet(edge, len(plan) - 1, len(steps) - 1), smooth=40)
    prop.add_sheet(stone, sheet(lambda i, j: (plan[i][0] * 0.90, 0.440, (plan[i][1] - 0.030 if j else -0.10)), len(plan) - 1, 1, front=(0, -1, 0)), front=(0, -1, 0))
    for bm in (petals(8, 0.0, ((0.12, 0.16), (0.34, 0.34), (0.50, 0.16)), (0.96, 0.98, 0.66)), boss(((0.17, 0.18), (0.13, 0.42), (0.0, 0.50)), 6)):
        prop.add_sheet(stone, put(sized(bm, 0.135, 0.100), 0.0, 0.472, 0.034))


def rosette(prop):
    stone = 'stone-trim'
    prop.add_sheet(stone, petals(8, math.pi / 8, ((0.20, 0.01), (0.42, 0.045), (0.49, 0.02)), (0.8, 0.50, 0.24)), smooth=40)      # the sepals between
    prop.add_sheet(stone, petals(8, 0.0, ((0.12, 0.05), (0.29, 0.110), (0.405, 0.122), (0.480, 0.062)), (0.98, 1.0, 0.94, 0.60)), smooth=60)
    prop.add_sheet(stone, petals(6, math.pi / 6, ((0.06, 0.10), (0.15, 0.180), (0.230, 0.192), (0.280, 0.140)), (0.98, 1.0, 0.92, 0.58)), smooth=60)
    prop.add_sheet(stone, boss(((0.072, 0.14), (0.086, 0.205), (0.062, 0.245), (0.0, 0.26)), 9), smooth=70)


def rosette_far(prop):
    prop.add_sheet('stone-trim', petals(8, 0.0, ((0.12, 0.05), (0.40, 0.122), (0.485, 0.04)), (0.98, 0.94, 0.54)), smooth=60)
    prop.add_sheet('stone-trim', petals(6, math.pi / 6, ((0.05, 0.12), (0.255, 0.190)), (0.98, 0.78)), smooth=60)
    prop.add_sheet('stone-trim', boss(((0.075, 0.18), (0.0, 0.29)), 6), smooth=70)


def scroll(prop):
    """The console under a tread's end: x along the flight from the riser (0) to the next (0.149), hung from y = 0, z out from the string."""
    stone = 'stone-trim'
    deep = 0.033
    big, small = (0.052, -0.056, 0.049), (0.126, -0.028, 0.0205)
    round_big = spiral(big[0], big[1], big[2], big[2], 158, 318, 9)
    link = bezier(round_big[-1], (0.098, -0.066), (0.100, -0.046), (small[0] - 0.004, small[1] - small[2]), 4)
    round_small = spiral(small[0], small[1], small[2], small[2], -90, 40, 5)
    line = [(-0.003, 0.0), (-0.003, -0.030)] + round_big + link[1:] + round_small + [(0.146, 0.0)]
    n = len(line)
    soft = 0.004                                             # the arris is taken off
    mid = Vector((0.07, -0.03, 0))

    def lip(i, j):
        x, y = line[i]
        inward = (mid - Vector((x, y, 0))).normalized() * soft
        return ((x, y, -0.004), (x, y, deep - soft), (x + inward.x, y + inward.y if 0 < i < n - 1 else y, deep))[j]
    prop.add_sheet(stone, sheet(lip, n - 1, 2, front=None), front=(0, -1, 0.2), smooth=50)
    face = bmesh.new()
    rim = [face.verts.new(lip(i, 2)) for i in range(n)]
    face.faces.new(rim)
    bmesh.ops.triangulate(face, faces=face.faces)
    prop.add_sheet(stone, face)
    # the rib that rolls into both scrolls, standing off the face, and the two eyes
    roll = spiral(big[0], big[1], 0.012, big[2] - 0.006, -400, 45, 17)
    tail = spiral(small[0], small[1], small[2] - 0.004, 0.006, 110, -230, 9)
    over = bezier(roll[-1], (0.076, -0.006), (0.100, -0.003), tail[0], 4)
    prop.add(stone, tube([(x, y, deep + 0.002) for x, y in roll + over[1:-1] + tail], (0, 0, 1), 0.0068, 0.0046), smooth=40)
    for x, y, r in ((big[0], big[1], 0.0105), (small[0], small[1], 0.006)):
        prop.add_sheet(stone, put(sized(boss(((1.0, 0.0), (0.8, 0.9), (0.0, 1.1)), 7), r), x, y, deep - 0.001))
    # a leaf laid along its belly
    belly = line[4:-4]
    k = len(belly) - 1

    def laid(i, j):
        x, y = belly[j]
        x0, y0 = belly[max(0, j - 1)]
        x1, y1 = belly[min(k, j + 1)]
        run = Vector((x1 - x0, y1 - y0, 0)).normalized()
        out = Vector((run.y, -run.x, 0))
        t = j / k
        u = i / 2 - 1
        w = 0.5 * deep * (0.5 + 0.55 * math.sin(math.pi * (0.1 + 0.85 * t))) * (1 + (0.12 if j % 2 else -0.22) * abs(u))
        lift = 0.0035 + 0.0035 * (1 if i % 2 == 0 else -1) * (0.4 if abs(u) == 1 else 1) + 0.004 * (1 - u * u)
        return (x + out.x * lift, y + out.y * lift, 0.5 * deep + u * w)
    prop.add_sheet(stone, sheet(laid, 4, k, front=(0, -1, 0)), front=(0, -1, 0))


def bracket(prop):
    """The rail's middle at (0, 0, 0.2); the rose on the wall 85 mm under it."""
    stone = 'stone-trim'
    low = -0.085
    rose = spun([(0.0, 0.0), (0.046, 0.0), (0.046, 0.006), (0.040, 0.010), (0.036, 0.008), (0.030, 0.015), (0.018, 0.021), (0.015, 0.032), (0.0, 0.034)], 16)
    prop.add(stone, put(rose, 0, low, 0), smooth=40)
    line = bezier((low, 0.024), (low - 0.006, 0.12), (low - 0.016, 0.196), (-0.034, 0.2), 9)
    six = [(math.cos(TAU * i / 7), math.sin(TAU * i / 7)) for i in range(7)]

    def arm(i, j):
        y, z = line[j]
        y0, z0 = line[max(0, j - 1)]
        y1, z1 = line[min(9, j + 1)]
        run = Vector((0, y1 - y0, z1 - z0)).normalized()
        up = Vector((1, 0, 0)).cross(run)
        r = 0.0125 - 0.0035 * math.sin(math.pi * j / 9)
        c, s = six[i % 7]
        return Vector((0, y, z)) + Vector((1, 0, 0)) * (c * r) + up * (s * r)
    prop.add(stone, sheet(arm, 7, 9, front=None, closed=True), smooth=70)
    cup = kit.lathe([(0.0, -0.040), (0.013, -0.040), (0.017, -0.035), (0.012, -0.030), (0.020, -0.018), (0.0, -0.016)], 10)
    prop.add(stone, put(cup, 0, 0, 0.2), smooth=40)


def knob(prop):
    """Turned about +x from the rail's end (x = 0, the rail 20 mm thick about its middle)."""
    bm = kit.lathe([(0.0, -0.012), (0.026, -0.012), (0.029, -0.006), (0.026, 0.0), (0.019, 0.004), (0.016, 0.012), (0.021, 0.019), (0.031, 0.030), (0.035, 0.044), (0.031, 0.058), (0.020, 0.069), (0.010, 0.074), (0.011, 0.081), (0.006, 0.087), (0.0, 0.089)], 14)
    bm.transform(Matrix.Rotation(math.radians(-90), 4, 'Z'))
    prop.add('stone-trim', bm, smooth=45)


args = kit.arguments()
CAPITAL = {'crease': 0.03, 'rays': 80, 'reach': 0.17, 'warm': 0.90, 'least': 0.24, 'bend': 1.35, 'against': (wall_at(-0.12), ((-2, 0.512, -1), (2, 0.512, -1), (2, 0.512, -0.02), (-2, 0.512, -0.02)), ((-0.22, 0, -0.1), (0.22, 0, -0.1), (0.22, 0, 0), (-0.22, 0, 0)))}
prop = Parts('order', ['stone-trim'], 12000)
made = {name: prop.part(name, build, **shade) for name, build, shade in (
    ('pilaster', pilaster, {'rays': 48, 'reach': 0.15, 'against': (wall_at(-0.12, 5.0),)}),
    ('shaft', shaft, {'rays': 48, 'reach': 0.12, 'least': 0.3, 'against': (wall_at(-0.12, 5.0),)}),
    ('capital', capital, CAPITAL),
    ('capital-far', lambda p: capital(p, fine=False), CAPITAL),
    ('rosette-far', rosette_far, {'rays': 64, 'reach': 0.45, 'against': (wall_at(-0.002),)}),
    ('newel', newel, {'rays': 32, 'reach': 0.14, 'least': 0.35, 'bend': 1.0}),
    ('rosette', rosette, {'rays': 64, 'reach': 0.45, 'least': 0.24, 'against': (wall_at(-0.002),)}),
    ('scroll', scroll, {'crease': 0.012, 'rays': 48, 'reach': 0.05, 'against': (wall_at(-0.001), roof_at(0.002))}),
    ('bracket', bracket, {'metal': True, 'rays': 40, 'reach': 0.08, 'least': 0.30, 'bend': 1.0, 'against': (wall_at(-0.001),)}),
    ('knob', knob, {'metal': True, 'rays': 32, 'reach': 0.05, 'least': 0.35, 'bend': 1.0}),
)}
write_small([ob for ob, _ in made.values()], args['out'] or os.path.join(kit.ROOT, 'public', 'world', 'models', 'order.glb'), 'order.py')
if args['preview']:
    views = {'pilaster': ((0.45, 0.9, 1.6), (0, 0.5, 0), 34), 'capital': ((0.35, 0.02, 1.05), (0, 0.25, 0), 34), 'capital-far': ((0.35, 0.02, 1.05), (0, 0.25, 0), 34), 'rosette-far': ((0.5, 0.3, 1.9), (0, 0, 0), 36), 'newel': ((0.9, 1.3, 1.5), (0, 0.6, 0), 44),
             'rosette': ((0.5, 0.3, 1.9), (0, 0, 0), 36), 'scroll': ((0.17, -0.12, 0.34), (0.074, -0.045, 0), 34),
             'bracket': ((0.32, 0.02, 0.46), (0, -0.04, 0.1), 34), 'knob': ((0.16, 0.10, 0.26), (0.03, 0, 0), 34)}
    for name, view in views.items():
        for other, (ob, _) in made.items():
            ob.hide_render = other != name
        prop.preview(args['preview'], {name: view}, size=1400, ground=False)
