# The carved parts of the room's order (src/world/order.js), one object each in public/world/models/order.glb:
#   capital   a Corinthian pilaster capital, 0.44 m shaft, 0.51 m high (1.16 diameters, as the Pantheon's)
#   console   the scrolled bracket under the gallery, 1.25 m out from the wall
#   finial    the pine cone on the stair's newel
#   rosette   the flower in a vault's coffer, 1 m across (scaled where it is set)
#   scroll    the carved end of a tread, in relief on the string
# Each has its own local frame: +z out of the wall it stands on, +y up, its back on z = 0. The shade is
# baked per object. The room paints them itself (stone, or bronze for the finial).
#
#   node scripts/build-world-models.mjs room/order
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bmesh                                                 # noqa: E402
import bpy                                                   # noqa: E402
import kit                                                   # noqa: E402
from mathutils import Matrix, Vector                         # noqa: E402

D = 0.44                                                     # the shaft's width: every size of the capital is a share of it
CAP = 0.51                                                   # its height
TAU = math.tau


def sheet(at, nu, nv, front=(0, 0.2, 1), closed=False):
    """A grid of quads through at(i, j), i in 0..nu, j in 0..nv; its faces look toward front."""
    bm = bmesh.new()
    cols = nu if closed else nu + 1
    rows = [[bm.verts.new(at(i, j)) for i in range(cols)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            k = (i + 1) % cols
            bm.faces.new((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]))
    bm.normal_update()
    if front and sum((f.normal.dot(Vector(front)) * f.calc_area() for f in bm.faces), 0.0) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


def leaf(height, width, lean, curl, pipes=6, rows=4, turn=3, sweep=205, base=0.0):
    """An acanthus leaf: pipes ridges fanned from the foot, a lobed edge, the tip curled out and down.
    height to the bend, width half the leaf's, lean how far the bend stands off the bell."""
    slope = math.atan2(2 * lean, height)
    cols = pipes * 2
    spine = []
    for j in range(rows + 1):
        t = j / rows
        spine.append((height * t, base + lean * t * t, math.atan2(2 * lean * t, height), t * 0.72))
    y, z = spine[-1][0], spine[-1][1]
    for j in range(1, turn + 1):
        a = slope + math.radians(sweep) * j / turn
        mid = slope + math.radians(sweep) * (j - 0.5) / turn
        step = curl * math.radians(sweep) / turn * (1 - 0.1 * j)
        y, z = y + step * math.cos(mid), z + step * math.sin(mid)
        spine.append((y, z, a, 0.72 + 0.28 * j / turn))

    def at(i, j):
        y, z, a, s = spine[j]
        u = 2 * i / cols - 1
        w = width * (0.74 + 0.34 * math.sin(math.pi * min(1.0, s / 0.85)))
        if s > 0.72:
            w *= 1 - 0.5 * ((s - 0.72) / 0.28) ** 1.5
        edge = abs(u) ** 3
        w *= 1 + 0.15 * edge * (1 if j % 2 else -1)
        ridge = width * 0.085 * (1 if i % 2 else -1) * (0.45 + 0.75 * min(1.0, s / 0.5)) * (1 - 0.8 * max(0.0, (s - 0.72) / 0.28))
        bow = -width * 0.30 * u * u
        n = ridge + bow
        lift = -0.05 * height * u * u
        return (u * w, y + lift - n * math.sin(a), z + n * math.cos(a))
    return sheet(at, cols, len(spine) - 1)


def tube(points, across, half_w, half_t, taper=None):
    """A rectangular band along points, half_w wide along across, half_t thick in the plane of its run."""
    across = Vector(across).normalized()
    pts = [Vector(p) for p in points]
    k = len(pts)
    rings = []
    for i, p in enumerate(pts):
        run = (pts[min(k - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        out = run.cross(across).normalized()
        f = taper(i / (k - 1)) if taper else 1.0
        rings.append([p + across * (half_w * f * sx) + out * (half_t * f * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    bm = sheet(lambda i, j: rings[j][i], 4, k - 1, front=None, closed=True)
    bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary and e.verts[0].co in rings[-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def spiral(cx, cy, r0, r1, a0, a1, n):
    """Points (x, y) of a spiral about (cx, cy), radius r0 to r1 while the angle runs a0 to a1 (degrees)."""
    return [(cx + (r0 + (r1 - r0) * i / n) * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + (r0 + (r1 - r0) * i / n) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def bezier(p0, p1, p2, p3, n):
    return [tuple(sum(c * p[k] for c, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), (p0, p1, p2, p3))) for k in range(len(p0)))
            for t in (i / n for i in range(n + 1))]


def put(bm, x=0.0, y=0.0, z=0.0, turn=0.0):
    bm.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Y'))
    return bm


def flower(radius, petals, depth):
    """An open flower on z = 0: two rings of petals round a boss."""
    n = petals * 2
    rings = [(0.0, 1.0), (0.24, 0.62), (0.32, 0.18), (0.7, 0.9), (1.0, 0.3)]

    def at(i, j):
        r, z = rings[j]
        a = TAU * i / n
        out = (1.0 if i % 2 else (0.86 if j > 3 else 0.94 if j > 2 else 1.0))
        return (radius * r * out * math.sin(a), radius * r * out * math.cos(a), depth * z * (1.0 if i % 2 or j < 3 else 0.45))
    bm = sheet(at, n, len(rings) - 1, front=(0, 0, 1), closed=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return bm


def capital(prop):
    stone = 'stone-trim'
    half = D / 2
    bell = [(0.0, half - 0.004, -0.004), (0.16, half - 0.002, 0.0), (0.33, half + 0.012, 0.012), (0.43, half + 0.045, 0.036)]
    for j in range(3):                                       # the bell: front and two returns
        (y0, w0, z0), (y1, w1, z1) = bell[j], bell[j + 1]
        ring = [[(-w, y, -0.1), (-w, y, z), (w, y, z), (w, y, -0.1)] for y, w, z in ((y0, w0, z0), (y1, w1, z1))]
        for s in range(3):
            prop.add_sheet(stone, sheet(lambda i, k, s=s, ring=ring: ring[k][s + i], 1, 1, front=((-1, 0, 0), (0, 0, 1), (1, 0, 0))[s]))
    for x in (-0.112, 0.112):                                # the lower ring: two in front, one on each return
        prop.add_sheet(stone, put(leaf(0.150, 0.100, 0.030, 0.026), x, 0.0, 0.004))
    for s in (-1, 1):
        prop.add_sheet(stone, put(leaf(0.150, 0.062, 0.030, 0.024, pipes=5), s * half, 0.0, -0.045, s * 90), front=(s, 0, 0))
    prop.add_sheet(stone, put(leaf(0.285, 0.098, 0.036, 0.028), 0.0, 0.0, 0.002))
    for s in (-1, 1):                                        # the upper ring's corner leaves, turned to the corner
        prop.add_sheet(stone, put(leaf(0.290, 0.088, 0.050, 0.028), s * (half - 0.010), 0.0, -0.008, s * 40), front=(s, 0, 1))
        # the corner volute: up from the stem between the leaves, out to the abacus's horn and round
        up = bezier((0.0, 0.0), (0.02, 0.10), (0.07, 0.17), (0.155, 0.170), 5)
        roll = spiral(0.155, 0.126, 0.044, 0.012, 90, -330, 11)
        a = math.radians(38)
        path = [(s * (0.112 + u * math.cos(a)), 0.268 + v, 0.012 + u * math.sin(a) * 0.62) for u, v in up[:-1] + roll]
        prop.add(stone, tube(path, (-s * math.sin(a), 0, math.cos(a)), 0.021, 0.008))
        # the inner helix, meeting its twin under the flower
        up = bezier((0.0, 0.0), (0.0, 0.08), (0.03, 0.13), (0.062, 0.130), 4)
        roll = spiral(0.062, 0.102, 0.028, 0.010, 90, -240, 7)
        prop.add(stone, tube([(s * (0.104 - u), 0.268 + v, 0.026 + u * 0.12) for u, v in up[:-1] + roll], (0, 0, 1), 0.013, 0.006))
        prop.add(stone, tube([(s * 0.108, 0.17, 0.012), (s * 0.108, 0.235, 0.020), (s * 0.108, 0.272, 0.022)], (1, 0, 0), 0.020, 0.012, taper=lambda t: 0.7 + 0.5 * t))
    # the abacus: hollowed in front, its horns cut
    plan = [(-0.296, -0.10), (-0.300, 0.060), (-0.276, 0.084)]
    plan += [(-0.276 + 0.552 * i / 8, 0.084 - 0.044 * math.sin(math.pi * i / 8)) for i in range(1, 8)]
    plan += [(0.276, 0.084), (0.300, 0.060), (0.296, -0.10)]
    steps = [(0.440, -0.024), (0.462, -0.004), (0.468, -0.012), (0.480, -0.010), (0.500, 0.004), (0.510, 0.004)]

    def edge(i, j):
        x, z = plan[i]
        y, o = steps[j]
        k = 1 + o / 0.30
        return (x * k, y, z + (o if z > 0 else 0))
    prop.add_sheet(stone, sheet(edge, len(plan) - 1, len(steps) - 1), smooth=40)
    prop.add_sheet(stone, sheet(lambda i, j: (plan[i][0] * 0.92, 0.440, (plan[i][1] - 0.024 if j else -0.10)), len(plan) - 1, 1, front=(0, -1, 0)))
    prop.add_sheet(stone, put(flower(0.046, 6, 0.030), 0.0, 0.470, 0.040))


def console(prop):
    stone = 'stone-trim'
    half = 0.075
    wall, nose = (0.155, -0.292, 0.158), (1.125, -0.128, 0.088)  # the two scrolls: out from the wall, down, radius
    under = bezier((wall[0] + 0.062, wall[1] - 0.146), (0.52, -0.40), (0.72, -0.13), (nose[0] - 0.02, nose[1] - nose[2] + 0.002), 9)
    front = spiral(nose[0], nose[1], nose[2], nose[2], -90, 90, 6)
    back = spiral(wall[0], wall[1], wall[2], wall[2], -168, -72, 4)
    bottom = [(0.0, wall[1] - 0.04)] + back + under[1:] + front[1:]
    n = len(bottom)
    top = [(max(0.0, min(z, 1.2)), -0.038) for z, _ in bottom]
    prop.add_sheet(stone, sheet(lambda i, j: ((half if i else -half), bottom[j][1], bottom[j][0]), 1, n - 1, front=(0, -1, 0.3)))
    for s in (-1, 1):
        prop.add_sheet(stone, sheet(lambda i, j, s=s: (s * half, (top if i else bottom)[j][1], (top if i else bottom)[j][0]), 1, n - 1, front=(s, 0, 0)), front=(s, 0, 0))
        # the scrolls and the rib that joins them, standing off each cheek
        line = spiral(wall[0], wall[1], 0.030, wall[2] - 0.014, 250 - 430, 285, 13) + [(z, y + 0.016) for z, y in under[2:-1:2]] + spiral(nose[0], nose[1], nose[2] - 0.012, 0.022, -90, 300, 10)
        prop.add(stone, tube([(s * (half + 0.004), y, z) for z, y in line], (1, 0, 0), 0.011, 0.011))
    prop.add(stone, kit.block(-half - 0.024, half + 0.024, -0.040, 0.004, -0.01, 1.235, bevel=0))
    prop.add(stone, kit.block(-half - 0.012, half + 0.012, -0.056, -0.038, -0.01, 1.222, bevel=0))
    # the leaf along its underside, foot at the wall's scroll, tip curled under the nose
    run = [back[-1]] + under
    k = len(run) - 1

    def at(i, j):
        z, y = run[j]
        z0, y0 = run[max(0, j - 1)]
        z1, y1 = run[min(k, j + 1)]
        a = math.atan2(y1 - y0, z1 - z0)
        t = j / k
        u = 2 * i / 8 - 1
        w = half * (0.55 + 0.6 * math.sin(math.pi * min(1, 0.15 + t * 0.8))) * (1 + 0.14 * abs(u) ** 3 * (1 if j % 2 else -1))
        off = 0.010 + 0.007 * (1 if i % 2 else -1) + 0.010 * (1 - u * u) + 0.028 * max(0.0, t - 0.7) / 0.3
        return (u * w, y - off * math.cos(a), z + off * math.sin(a))
    prop.add_sheet(stone, sheet(at, 8, k, front=(0, -1, 0)), front=(0, -1, 0))


def finial(prop):
    stone = 'stone-trim'
    prop.add(stone, kit.lathe([(0.0, 0.0), (0.085, 0.0), (0.085, 0.022), (0.070, 0.030), (0.050, 0.046), (0.034, 0.070), (0.046, 0.084), (0.052, 0.094), (0.046, 0.104), (0.030, 0.110), (0.0, 0.110)], 20))
    rows, cols = 16, 20

    def at(i, j):                                            # tiers of scales, each lip standing over the tier under it
        tier, lip = j // 2, j % 2
        t = min(1.0, (tier + (0.72 if lip else 0.0)) / (rows / 2))
        r = 0.080 * math.sin(math.pi * (0.16 + 0.84 * t) ** 0.82) ** 0.75 if j < rows else 0.002
        point = (i + tier) % 2 == 0
        a = TAU * i / cols
        out = r * ((1.02 if point else 0.84) if lip else 0.90)
        return (out * math.sin(a), 0.104 + 0.205 * t + (0.012 if lip and point else 0.0), out * math.cos(a))
    cone = sheet(at, cols, rows, front=None, closed=True)
    bmesh.ops.recalc_face_normals(cone, faces=cone.faces)
    prop.add(stone, cone, smooth=20)


def rosette(prop):
    prop.add_sheet('stone-trim', flower(0.5, 8, 0.24), smooth=60)


def scroll(prop):
    """On the string under a tread: x along the flight, the riser at x = 0, rising toward -x."""
    big = spiral(0.040, -0.044, 0.006, 0.036, -390, 90, 16)
    link = bezier(big[-1], (0.004, -0.008), (-0.035, -0.052), (-0.082, -0.050), 5)
    small = spiral(-0.082, -0.032, 0.018, 0.005, -90, -90 - 380, 10)
    prop.add('stone-trim', tube([(x, y, 0.004) for x, y in big + link[1:-1] + small], (0, 0, 1), 0.010, 0.0062))


class Parts(kit.Prop):
    """kit.Prop with several objects: each made, shaded and named on its own, all written together."""

    def add_sheet(self, material, bm, front=(0, 0, 1), smooth=50.0):
        """An open sheet, whose faces keep the side they were made to look to."""
        self.add(material, bm, smooth)
        mesh = self.pieces[-1].data
        look = Vector(front)
        if sum(p.normal.dot(look) * p.area for p in mesh.polygons) < 0:
            mesh.flip_normals()

    def part(self, name, build, **shade):
        self.pieces = []
        build(self)
        self.shade_in(ground=False, floor=0, **shade)
        obs = self.pieces
        if len(obs) > 1:
            with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]):
                bpy.ops.object.join()
        ob = obs[0]
        ob.data.transform(kit.TO_BLENDER)
        ob.name = ob.data.name = name
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print('PART', name, tris, flush=True)
        return ob, tris


args = kit.arguments()
prop = Parts('order', ['stone-trim'], 12000)
made = {name: prop.part(name, build, **shade) for name, build, shade in (
    ('capital', capital, {'rays': 48, 'reach': 0.14}),
    ('console', console, {'rays': 40, 'reach': 0.22}),
    ('finial', finial, {'rays': 32, 'reach': 0.08}),
    ('rosette', rosette, {'rays': 32, 'reach': 0.4}),
    ('scroll', scroll, {'rays': 24, 'reach': 0.03}),
)}
prop.write(args['out'] or os.path.join(kit.ROOT, 'public', 'world', 'models', 'order.glb'))
if args['preview']:
    views = {'capital': ((0.45, 0.10, 1.15), (0, 0.25, 0), 34), 'console': ((0.9, -0.75, 1.9), (0, -0.2, 0.55), 40),
             'finial': ((0.3, 0.35, 0.75), (0, 0.15, 0), 32), 'rosette': ((0.5, 0.3, 1.9), (0, 0, 0), 36), 'scroll': ((0.05, 0, 0.4), (-0.03, -0.04, 0), 34)}
    for name, view in views.items():
        for other, (ob, _) in made.items():
            ob.hide_render = other != name
        prop.preview(args['preview'], {name: view})
