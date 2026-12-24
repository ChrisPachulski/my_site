# What is fixed to the room's stone (src/world/order.js), one object each in public/world/models/fittings.glb:
#   console   the scrolled bracket under the gallery, 1.24 m out from the wall: a volute at each end of an S, a leaf under it
#   corbel    the bracket under a gallery sign's front, hung from the slab behind it: its volute stands under the sign's foot
#   post      a baluster of the stair's and the gallery's rail, 0.97 m, stretched where a step asks for it
#   knot      the ring and the rosette where a rail's bars cross, about +z
#   clasp     the sleeve on a bar where it is held, along +y
#   foot      what the stair's low rail stands on, on the treads with no post: 0.18 m, stretched
#   socket    the rose in the newel where the handrail goes in, about +z
#   finial    the pine cone on the stair's newel
#   <part>-far   the same with less in it, for an eye further off than order.js FAR (a clasp has none: it is not drawn there)
# Frames, shade and the file are as order.py's; the metal parts carry their wear too (_carve.py, part).
#
#   node scripts/build-world-models.mjs room/fittings
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh                                                 # noqa: E402
import _kit as kit                                           # noqa: E402
from _carve import Parts, bezier, boss, laid, petals, put, roof_at, sheet, sized, spiral, spun, wall_at, wrapped, write_small  # noqa: E402
from mathutils import Vector                                 # noqa: E402

TAU = math.tau
STONE = 'stone-trim'


def heading(a):
    """The way a spiral runs at an angle in degrees, the angle growing."""
    return (-math.sin(math.radians(a)), math.cos(math.radians(a)))


def inset(line, by):
    """A closed line of (out, up) points moved in by so much."""
    n = len(line)
    area = sum(line[i][0] * line[(i + 1) % n][1] - line[(i + 1) % n][0] * line[i][1] for i in range(n))
    out = []
    for i in range(n):
        (x0, y0), (x1, y1) = line[i - 1], line[(i + 1) % n]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        k = by if area > 0 else -by
        out.append((line[i][0] - (y1 - y0) / d * k, line[i][1] + (x1 - x0) / d * k))
    return out


def ribbon(points, off, high, half_t):
    """A raised band along points, high along off from its foot, its three seen sides; thinner toward its ends."""
    pts = [Vector(p) for p in points]
    off = Vector(off)
    k = len(pts) - 1

    def at(i, j):
        run = (pts[min(k, j + 1)] - pts[max(0, j - 1)]).normalized()
        t = 0.6 + 0.4 * min(1.0, 5 * j / k, 5 * (1 - j / k))
        return pts[j] + run.cross(off) * (half_t * t * (-1, -0.8, 0.8, 1)[i]) + off * (high * t if i in (1, 2) else 0.0)
    return sheet(at, 3, k, front=None)


def ancon(prop, half, wall, nose, seat, leave, meet, grip, over, top, leafy, fine):
    """A scrolled bracket in the plane (out, up): wall and nose its two volutes (out, up, radius), seat the angle the first starts at,
    leave and meet where the S leaves the one and meets the other, grip how stiffly, over the angle the second runs on to and top the
    points that close it; leafy = (where along the belly the leaf starts, the angle round the nose where it ends, its lobes, its curl)."""
    n = 1 if fine else 0.33
    steps = lambda k: max(3, round(k * n))                   # noqa: E731
    a, b = [(c[0] + c[2] * math.cos(math.radians(t)), c[1] + c[2] * math.sin(math.radians(t))) for c, t in ((wall, leave), (nose, meet))]
    (ux, uy), (vx, vy) = heading(leave), heading(meet)
    under = bezier(a, (a[0] + ux * grip[0], a[1] + uy * grip[0]), (b[0] - vx * grip[1], b[1] - vy * grip[1]), b, steps(8))
    back = spiral(*wall[:2], wall[2], wall[2], seat, leave, steps(6))
    front = spiral(*nose[:2], nose[2], nose[2], meet, over, steps(10))
    line = back + under[1:] + front[1:] + top
    soft = 0.006
    small = inset(line, soft)
    rows = ((-half, small), (-half + soft, line), (half - soft, line), (half, small))
    body = bmesh.new()
    rims = [[body.verts.new((x, y, z)) for z, y in at] for x, at in rows]
    for lo, hi in zip(rims, rims[1:]):
        for i in range(len(line)):
            k = (i + 1) % len(line)
            body.faces.new((lo[i], lo[k], hi[k], hi[i]))
    bmesh.ops.triangulate(body, faces=[body.faces.new(rims[0]), body.faces.new(rims[-1])])
    prop.add(STONE, body, smooth=44)                         # closed: its shade is baked from outside
    for s in (-1, 1):
        # The channel's rib: out of one eye, along the belly, into the other.
        turns = 500 if fine else 330
        k = 0.018
        rib = spiral(*wall[:2], 0.17 * wall[2], wall[2] - k, leave - turns, leave, steps(15)) + inset(back + under + front, k)[len(back) + 1:len(back) + len(under) - 1] + spiral(*nose[:2], nose[2] - k, 0.17 * nose[2], meet, meet + turns, steps(14))
        prop.add_sheet(STONE, ribbon([(s * (half - 0.002), y, z) for z, y in rib], (s, 0, 0), 0.0190, 0.0110), front=(s, 0, 0), smooth=40)
        for z, y, r in (wall, nose):
            prop.add_sheet(STONE, put(sized(boss(((1.0, 0.0), (0.72, 0.85), (0.0, 1.1)) if fine else ((1.0, 0.0), (0.0, 1.0)), 7 if fine else 5), 0.19 * r, 0.016), s * (half - 0.001), y, z, s * 90), front=(s, 0, 0), smooth=60)
        if not fine:
            continue
        # A fillet down each edge of the belly, the leaf sunk between them.
        run = under + front[1:]
        out = inset(run + top, -0.010)[:len(run)]
        bm = sheet(lambda i, j, s=s: (lambda p: (s * (half - 0.015) + (-0.0085, -0.0085, 0.0085, 0.0085)[i], p[1], p[0]))((out if i in (1, 2) else run)[j]), 3, len(run) - 1, front=None)
        prop.add_sheet(STONE, bm, front=(0, -1, 0.2), smooth=40)
    start, end, lobes, curl = leafy
    belly = under[round(start * (len(under) - 1)):] + spiral(*nose[:2], nose[2], nose[2], meet, end, steps(10))[1:]
    prop.add_sheet(STONE, laid(belly, half * 0.98, lobes, fine, curl, 0.008), front=(0, -1, 0.3), smooth=75)


def console(prop, fine=True):
    ancon(prop, 0.105, (0.155, -0.300, 0.152), (1.128, -0.146, 0.090), 190, 288, 262, (0.40, 0.34), 450, [(0.0, -0.056)], (0.0, 300, 8, 0.030), fine)
    wrapped(prop, '-60 0 l6 0 l6 9 h22 24 l24 24 l24 60 l-60 60' if fine else '-60 0 l0 0 l20 24 l24 60', 0.105, -0.058, front=1.212, back=-0.01)


def corbel(prop, fine=True):
    ancon(prop, 0.105, (0.112, -0.114, 0.110), (0.600, -0.752, 0.114), 176, 262, 214, (0.36, 0.32), 450, [(0.56, -0.560), (0.56, 0.0), (0.0, 0.0)], (0.30, 372, 8, 0.030), fine)
    wrapped(prop, '-80 0 l5 0 l5 10 h18 28 l22 28 l22 58 l-60 58' if fine else '-80 0 l0 0 l18 28 l22 58 l-60 58', 0.105, -0.640, front=0.706, back=0.50)


def post(prop, fine=True):
    if not fine:
        prop.add(STONE, kit.lathe([(0.026, 0.012), (0.011, 0.07), (0.019, 0.47), (0.012, 0.87), (0.023, 0.91), (0.021, 0.97)], 5), smooth=60)
        return prop.add(STONE, kit.block(-0.038, 0.038, 0.0, 0.014, -0.038, 0.038, bevel=0))
    prop.add(STONE, kit.block(-0.040, 0.040, -0.002, 0.010, -0.040, 0.040, bevel=0.003))
    prop.add(STONE, kit.lathe([(0.030, 0.008), (0.030, 0.016), (0.022, 0.020), (0.026, 0.034), (0.0125, 0.056), (0.0115, 0.088), (0.0190, 0.098), (0.0190, 0.116), (0.0130, 0.140), (0.0205, 0.166), (0.0205, 0.192), (0.0130, 0.200), (0.0185, 0.440), (0.0245, 0.462), (0.0245, 0.482), (0.0185, 0.504), (0.0115, 0.850), (0.0185, 0.864), (0.0130, 0.878), (0.0150, 0.905), (0.0245, 0.935), (0.0245, 0.97)], 8), smooth=50)
    for x in (-1, 1):
        for z in (-1, 1):
            prop.add(STONE, kit.move(kit.lathe([(0.0062, 0.008), (0.0050, 0.0130), (0.0, 0.0145)], 5), x * 0.031, 0, z * 0.031), smooth=70)


def hoop(prop, r, round_, section):
    """A cast ring about +z through (off the radius, out) points."""
    m = len(section)
    prop.add(STONE, sheet(lambda i, j: ((r + section[j % m][0]) * math.sin(TAU * i / round_), (r + section[j % m][0]) * math.cos(TAU * i / round_), section[j % m][1]), round_, m, front=None, closed=True), smooth=50)


def knot(prop, fine=True):
    if not fine:
        hoop(prop, 0.1, 14, [(-0.010, 0.0), (0.0, 0.012), (0.010, 0.0)])
        return prop.add(STONE, spun([(0.030, -0.010), (0.030, 0.012), (0.0, 0.024)], 6), smooth=70)
    hoop(prop, 0.1, 28, [(-0.012, -0.005), (-0.009, 0.010), (0.0, 0.0135), (0.009, 0.010), (0.012, -0.005)])
    prop.add(STONE, spun([(0.0, -0.017), (0.036, -0.017), (0.038, -0.013), (0.038, 0.011), (0.035, 0.015), (0.0, 0.015)], 10), smooth=50)
    prop.add_sheet(STONE, put(sized(petals(8, 0.0, ((0.10, 0.10), (0.30, 0.24), (0.44, 0.10)), (0.96, 1.0, 0.62)), 0.078, 0.046), 0, 0, 0.013), smooth=60)
    prop.add_sheet(STONE, put(boss(((0.0115, 0.0), (0.0110, 0.0075), (0.0065, 0.0120), (0.0, 0.0135)), 9), 0, 0, 0.0145), smooth=70)


def clasp(prop):
    prop.add(STONE, kit.lathe([(0.0150, -0.017), (0.0205, -0.012), (0.0205, 0.012), (0.0150, 0.017)], 4), smooth=44)


def foot(prop):
    prop.add(STONE, kit.block(-0.027, 0.027, -0.002, 0.008, -0.027, 0.027, bevel=0))
    prop.add(STONE, kit.lathe([(0.021, 0.006), (0.0095, 0.024), (0.0075, 0.108), (0.0140, 0.126), (0.0085, 0.142), (0.0150, 0.172), (0.0110, 0.192)], 6), smooth=50)


def socket(prop):
    rings = [(0.060, -0.004), (0.060, 0.012), (0.055, 0.017), (0.049, 0.017), (0.047, 0.013), (0.041, 0.013), (0.036, 0.022), (0.030, 0.027)]
    plate = sheet(lambda i, j: (rings[j][0] * math.sin(TAU * i / 20), 1.55 * rings[j][0] * math.cos(TAU * i / 20), rings[j][1]), 20, len(rings) - 1, front=None, closed=True)
    prop.add_sheet(STONE, plate, front=(0, 0, 1), smooth=40)
    prop.add_sheet(STONE, sheet(lambda i, j: (rings[-1][0] * (1 - j) * math.sin(TAU * i / 20), 1.55 * rings[-1][0] * (1 - j) * math.cos(TAU * i / 20), rings[-1][1]), 20, 1, front=(0, 0, 1), closed=True))
    prop.add(STONE, kit.move(kit.lathe([(0.0, -0.040), (0.026, -0.032), (0.038, -0.014), (0.040, 0.0), (0.038, 0.014), (0.026, 0.032), (0.0, 0.040)], 10), y=0.048, z=0.040), smooth=80)
    for y in (-0.079, 0.079):
        prop.add_sheet(STONE, put(boss(((0.0062, 0.0), (0.0056, 0.0045), (0.0, 0.0065)), 7), 0, y, 0.0165), smooth=70)


def finial(prop):
    """A turned foot, a ring of leaves, and the cone: scales set round and up as they grow, each a shield with a boss, over the ones under it."""
    prop.add(STONE, kit.lathe([(0.0, 0.0), (0.084, 0.0), (0.087, 0.004), (0.087, 0.016), (0.082, 0.021), (0.074, 0.022), (0.071, 0.026), (0.060, 0.031), (0.047, 0.040), (0.038, 0.053), (0.034, 0.068), (0.036, 0.073), (0.046, 0.077), (0.050, 0.084), (0.046, 0.091), (0.036, 0.095), (0.034, 0.100), (0.0, 0.100)], 20), smooth=38)
    low, tall = 0.098, 0.212

    def radius(t):
        return 0.079 * math.sin(math.pi * (0.13 + 0.87 * t) ** 0.80) ** 0.72 if t < 1 else 0.0
    prop.add(STONE, kit.lathe([(0.0, low)] + [(0.90 * radius(t / 12), low + tall * t / 12) for t in range(0, 12, 2)] + [(0.0, low + tall)], 14), smooth=80)
    for k in range(9):                                       # leaves that hold the cone
        a = TAU * k / 9
        rows = ((0.034, 0.000, 0.018), (0.062, 0.012, 0.024), (0.080, 0.036, 0.018), (0.090, 0.050, 0.001))
        prop.add_sheet(STONE, sheet(lambda i, j, a=a: ((rows[j][0] + (0.004 if i == 1 else 0.0)) * math.sin(a) + (i - 1) * rows[j][2] * math.cos(a), low - 0.004 + rows[j][1], (rows[j][0] + (0.004 if i == 1 else 0.0)) * math.cos(a) - (i - 1) * rows[j][2] * math.sin(a)), 2, 3, front=(math.sin(a), 0, math.cos(a))), front=(math.sin(a), 0.2, math.cos(a)), smooth=70)
    n = 76
    for k in range(n):
        t = 0.10 + 0.88 * ((k + 0.5) / n) ** 1.06
        a = k * math.radians(137.50776)
        r = radius(t)
        slope = math.atan2(radius(t + 0.01) - radius(t - 0.01), 0.02 * tall)
        up = Vector((math.sin(a) * math.sin(slope), math.cos(slope), math.cos(a) * math.sin(slope)))
        side = Vector((math.cos(a), 0, -math.sin(a)))
        out = side.cross(up) * -1
        if out.dot(Vector((math.sin(a), 0, math.cos(a)))) < 0 and t < 0.9:
            out = -out
        if t >= 0.9 and out.y < 0:
            out = -out
        at = Vector((r * math.sin(a), low + tall * t, r * math.cos(a)))
        w = max(0.0085, 0.33 * r ** 0.92 * 1.18)
        h = min(0.021, max(0.010, 1.05 * w))
        shape = ((0.0, -1.0, -0.004), (0.82, -0.40, -0.002), (0.86, 0.45, 0.002), (0.0, 1.10, 0.0075), (-0.86, 0.45, 0.002), (-0.82, -0.40, -0.002))
        bm = bmesh.new()
        rim = [bm.verts.new(at + side * (w * x) + up * (h * y) + out * z) for x, y, z in shape]
        mid = [bm.verts.new(at + side * (w * 0.42 * x) + up * (h * (0.42 * y + 0.12)) + out * (0.0085 + 0.2 * z)) for x, y, z in shape[::2]]
        tip = bm.verts.new(at + up * (h * 0.2) + out * 0.0125)
        for i in range(3):
            k = (i + 1) % 3
            for face in ((rim[2 * i], rim[2 * i + 1], mid[i]), (rim[2 * i + 1], rim[2 * k], mid[k]), (rim[2 * i + 1], mid[k], mid[i]), (mid[i], mid[k], tip)):
                bm.faces.new(face)
        bm.normal_update()
        prop.add_sheet(STONE, bm, front=out, smooth=75)


args = kit.arguments()
CONSOLE = {'crease': 0.035, 'rays': 80, 'reach': 0.20, 'least': 0.10, 'bend': 1.6, 'against': (wall_at(-0.001), roof_at(0.003))}
CORBEL = {'crease': 0.035, 'rays': 80, 'reach': 0.20, 'least': 0.10, 'bend': 1.5, 'against': (roof_at(0.001), ((-0.4, -0.585, 0.56), (0.4, -0.585, 0.56), (0.4, -0.585, 0.72), (-0.4, -0.585, 0.72)))}
CAST = {'metal': True, 'rays': 48, 'reach': 0.05, 'least': 0.20, 'bend': 1.2}
prop = Parts('fittings', ['stone-trim'], 12000)
made = {name: prop.part(name, build, **shade) for name, build, shade in (
    ('console', console, CONSOLE),
    ('console-far', lambda p: console(p, fine=False), CONSOLE),
    ('corbel', corbel, CORBEL),
    ('corbel-far', lambda p: corbel(p, fine=False), CORBEL),
    ('post', post, CAST),
    ('post-far', lambda p: post(p, fine=False), CAST),
    ('knot', knot, CAST),
    ('knot-far', lambda p: knot(p, fine=False), {**CAST, 'reach': 0.12, 'against': (wall_at(-0.03),)}),
    ('clasp', clasp, {**CAST, 'against': (wall_at(-0.020), )}),
    ('foot', foot, CAST),
    ('socket', socket, CAST),
    ('finial', finial, {**CAST, 'rays': 64, 'reach': 0.030, 'least': 0.12, 'bend': 1.5}),
)}
write_small([ob for ob, _ in made.values()], args['out'] or os.path.join(kit.ROOT, 'public', 'world', 'models', 'fittings.glb'), 'fittings.py')
if args['preview']:
    views = {'console': ((0.9, -0.75, 1.9), (0, -0.2, 0.55), 40), 'console-far': ((0.9, -0.75, 1.9), (0, -0.2, 0.55), 40), 'corbel': ((0.75, -1.25, 1.75), (0, -0.45, 0.40), 40), 'corbel-far': ((0.75, -1.25, 1.75), (0, -0.45, 0.40), 40),
             'post': ((0.4, 0.8, 1.6), (0, 0.48, 0), 40), 'knot': ((0.10, 0.10, 0.36), (0, 0, 0), 44), 'socket': ((0.12, 0.10, 0.34), (0, 0, 0), 44), 'finial': ((0.3, 0.35, 0.75), (0, 0.15, 0), 32)}
    for name, view in views.items():
        for other, (ob, _) in made.items():
            ob.hide_render = other != name
        prop.preview(args['preview'], {name: view}, size=1400, ground=False)
