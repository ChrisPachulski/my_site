# What the room's own carved and cast parts are made with (order.py, fittings.py): sheets, leaves, spirals, bosses, a set of parts
# shaded each on its own, and the writer that puts them in one small file.
import json
import math
import re
import struct
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh                                                 # noqa: E402
import bpy                                                   # noqa: E402
import _kit as kit                                           # noqa: E402  (the kit as order.py was written for it)
from mathutils import Matrix, Vector                         # noqa: E402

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


LOBE = ((0.0, 0.0), (0.30, 0.95), (0.70, 0.85))   # up one lobe of a leaf's edge: where, and how full it is


def leaf(height, width, lean, curl, lobes=4, turn=5, sweep=205, base=0.0, tip=0.62, fine=True):
    """An acanthus leaf: a midrib and pipes fanned from the foot, lobes parted by drilled eyes along both edges,
    the tip rolled out and down. height to the bend, width half the leaf's, lean how far the bend stands off the bell."""
    across = (0.0, 0.11, 0.24, 0.38, 0.55, 0.80, 1.0) if fine else (0.0, 0.35, 0.60, 1.0)      # from the midrib to the edge: rib, hollow, pipe, hollow (the eyes), lobe, edge
    lift = (1.0, -0.6, 0.7, -0.7, 0.5, 0.25, -0.45) if fine else (0.8, -0.6, 0.5, -0.4)
    last = len(across) - 1
    spine = []
    for n in range(lobes):
        for part, full in LOBE if fine else ((0.0, 0.0), (0.55, 1.0)):
            t = (n + part) / lobes
            spine.append((height * t, base + lean * t ** 2.2, math.atan2(2.2 * lean * t ** 1.2, height), t, full, 0.0))
    slope = math.atan2(2.2 * lean, height)
    y, z = height, base + lean
    spine.append((y, z, slope, 1.0, 0.3, 0.0))
    for j in range(1, turn + 1):
        mid = slope + math.radians(sweep) * (j - 0.5) / turn
        step = curl * math.radians(sweep) / turn * (1 - 0.12 * j)
        y, z = y + step * math.cos(mid), z + step * math.sin(mid)
        spine.append((y, z, slope + math.radians(sweep) * j / turn, 1.0, float(j % 2), j / turn))

    def at(i, j):
        y, z, a, t, full, rolled = spine[j]
        k = abs(i - last)
        u = across[k] * (1 if i > last else -1)
        w = width * (0.60 + 0.46 * math.sin(math.pi * min(1.0, 0.08 + t * 0.80))) * (1 - (1 - tip) * rolled ** 1.4)
        if k > last - 2:
            w *= 0.98 if t < 0.05 else (0.80 + 0.24 * full if rolled == 0 else 0.94 + 0.08 * full)
        fade = (0.35 + 0.65 * min(1.0, t * 2.2)) * (1 - 0.85 * rolled)
        n = width * 0.155 * lift[k] * fade - width * 0.26 * u * u * (1 - 0.5 * rolled)
        if fine and k == 4 and full == 0 and 0.05 < t and rolled == 0:
            n -= width * 0.15                                # the eye between two lobes, drilled back into the leaf
        if k == last and rolled == 0:
            n += width * 0.12 * full
        rise = height * 0.100 * u * u * (0.3 + 0.7 * full) * (1 - rolled) * (1 if t < 1 else 0.2)
        return (u * w, y + rise - n * math.sin(a), z + n * math.cos(a))
    return sheet(at, 2 * last, len(spine) - 1)


def laid(line, width, lobes=6, fine=True, curl=0.0, stand=0.004):
    """An acanthus leaf laid along a line of (out, up) points, foot first, its back on the line and its face to the line's right (under a
    bracket that runs out from the wall); curl: how far its last fifth lifts off."""
    pts = [Vector(p) for p in line]
    far = [0.0]
    for a, b in zip(pts, pts[1:]):
        far.append(far[-1] + (b - a).length)

    def spot(t):
        d = t * far[-1]
        i = max(0, min(len(pts) - 2, next((k for k, f in enumerate(far) if f > d), len(far)) - 1))
        a, b = pts[i], pts[i + 1]
        p = a.lerp(b, (d - far[i]) / max(1e-9, far[i + 1] - far[i]))
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 2)]
        return p, (b - a).normalized()
    across = (0.0, 0.09, 0.26, 0.50, 0.74, 1.0) if fine else (0.0, 0.45, 1.0)
    last = len(across) - 1
    lobes = lobes if fine else 3
    rows = [((n + part) / lobes, full) for n in range(lobes) for part, full in (((0.0, 0.0), (0.35, 0.90), (0.75, 1.0)) if fine else ((0.0, 0.0), (0.55, 1.0)))] + [(1.0, 0.2)]

    def at(i, j):
        t, full = rows[j]
        p, run = spot(t)
        out = Vector((run.y, -run.x))
        k = abs(i - last)
        u = across[k] * (1 if i > last else -1)
        w = width * (0.66 + 0.40 * math.sin(math.pi * min(1.0, 0.10 + t * 0.78))) * (1.0 if t < 0.93 else 0.62)
        if k >= last - 1:
            w *= 0.74 + 0.28 * full
        # A round rib up the middle with a groove either side; the lobes sweep out and on from it, cut deeper the nearer the edge.
        n = stand + width * ((0.36 if k == 0 else 0.10 if k == 1 else (0.15 + 0.18 * full - 0.12 * (1 - full) * abs(u) - (0.07 if k == 3 else 0.0) * full) * (1 - 0.45 * u ** 4)) if fine else 0.22 * (1 - u * u) * (0.5 + 0.5 * full) + (0.10 if k == 0 else 0.0))
        n += curl * max(0.0, (t - 0.8) / 0.2) ** 1.6 * (1 - 0.35 * u * u)
        back = width * (0.52 * abs(u) ** 1.4 if fine else 0.42 * u * u * full)                     # the lobes sweep on toward the tip
        q = p + run * back + out * n
        return (u * w, q.y, q.x)
    return sheet(at, 2 * last, len(rows) - 1, front=None)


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


def petals(count, turn, line, spread):
    """A ring of petals about +z, each two facets wide, parted from the next by a gap: line is (radius, height) from its root to its tip,
    spread the share of its slice it fills at each, its middle a groove and its tip round."""
    bm = bmesh.new()
    slice_ = math.pi / count
    for k in range(count):
        rows = []
        for j, ((r, z), s) in enumerate(zip(line, spread)):
            row = []
            for side in (-1, 0, 1):
                a = TAU * k / count + turn + side * slice_ * s
                far = r * (1.10 if side == 0 and j == len(line) - 1 else 1.0)
                row.append(bm.verts.new((far * math.sin(a), far * math.cos(a), z - (0.075 * min(1.0, 2.4 * r) if side == 0 else 0.0))))
            rows.append(row)
        for lo, hi in zip(rows, rows[1:]):
            for i in (0, 1):
                bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
    bm.normal_update()
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


def boss(rings, seg):
    """A knob about +z: (radius, height) from its foot to its crown."""
    bm = sheet(lambda i, j: (rings[j][0] * math.sin(TAU * i / seg), rings[j][0] * math.cos(TAU * i / seg), rings[j][1]), seg, len(rings) - 1, front=(0, 0, 1), closed=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return bm


def sized(bm, k, depth=None):
    bm.transform(Matrix.Diagonal((k, k, depth if depth is not None else k, 1)))
    return bm


def profile(text):
    """order.js's notation, in millimetres: 'o y l o y h o y b o y'. Gives back points (o, y) in metres."""
    words = re.findall(r'([lhvb]?)(-?[\d.]+) (-?[\d.]+)', text)
    pts = []

    def quarter(kind, a, b):
        for i in range(1, 4):
            t = i / 3 * math.pi / 2
            s, c = math.sin(t), 1 - math.cos(t)
            u, v = (s, c) if kind == 'h' else (c, s)
            pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * v))
    for kind, o, y in words:
        p = (float(o) / 1000, float(y) / 1000)
        if kind in ('', 'l'):
            pts.append(p)
        elif kind == 'b':
            a = pts[-1]
            mid = (a[0] + p[0], (a[1] + p[1]) / 2)
            quarter('h', a, mid)
            quarter('v', mid, (a[0], p[1]))
        else:
            quarter(kind, pts[-1], p)
    return pts


def spun(rings, seg):
    """(radius, z) turned about +z."""
    bm = kit.lathe([(r, z) for r, z in rings], seg)
    bm.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
    return bm


class Parts(kit.Prop):
    """kit.Prop with several objects: each made, shaded and named on its own, all written together."""

    def add_sheet(self, material, bm, front=(0, 0, 1), smooth=50.0):
        """An open sheet, whose faces keep the side they were made to look to."""
        self.add(material, bm, smooth)
        mesh = self.pieces[-1].data
        look = Vector(front)
        if sum(p.normal.dot(look) * p.area for p in mesh.polygons) < 0:
            mesh.flip_normals()

    def part(self, name, build, metal=False, crease=0.0, warm=1.0, **shade):
        """metal: green carries the shade less what hands have rubbed (bronze.js reads the wear as 1 - green / red); on stone the closed
        spots are not only darker but browner, as dust and lamp smoke leave them."""
        self.pieces = []
        build(self)
        self.shade_in(ground=False, floor=0, **{'least': 0.16, 'bend': 1.25, **shade})
        if crease:                                           # and once more for what is cut into it, a finger deep
            for ob in self.pieces:
                ob.data.color_attributes[kit.SHADE].name = 'broad'
            self.shade_in(ground=False, floor=0, rays=48, reach=crease, least=0.42, bend=1.2)
            for ob in self.pieces:
                broad, fine = ([c.color[0] for c in ob.data.color_attributes[key].data] for key in ('broad', kit.SHADE))
                for corner, k in zip(ob.data.color_attributes[kit.SHADE].data, (a * b for a, b in zip(broad, fine))):
                    corner.color = (k, k, k, 1.0)
                ob.data.color_attributes.remove(ob.data.color_attributes['broad'])
        for ob in self.pieces:
            mesh = ob.data
            edge = [0.0] * len(mesh.vertices)
            if metal:
                bm = bmesh.new()
                bm.from_mesh(mesh)
                bm.normal_update()
                for v in bm.verts:                            # how far the faces fall away from the spot, 1 on an arris
                    ways = [(v.co - e.other_vert(v).co).normalized().dot(v.normal) for e in v.link_edges]
                    edge[v.index] = max(0.0, min(1.0, 2.4 * (sum(ways) / max(1, len(ways)) - 0.22)))
                bm.free()
            data = mesh.color_attributes[kit.SHADE].data
            for loop in mesh.loops:
                s = data[loop.index].color[0]
                data[loop.index].color = (s, s * (1 - 0.5 * edge[loop.vertex_index]), s, 1.0) if metal else (s, s * (1 - (1 - warm) * 0.45) * (1 - 0.10 * (1 - s)), s * warm * (1 - 0.24 * (1 - s)), 1.0)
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


def write_small(obs, path, by):
    """Every part as one primitive: places in 16 bits over the part's own half extent (the node's scale), normals and shade in 8, each
    corner that is the same in all three written once."""
    data, views, accessors, meshes, nodes = bytearray(), [], [], [], []

    def view(raw, target, stride=None):
        while len(data) % 4:
            data.append(0)
        views.append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(raw), 'target': target, **({'byteStride': stride} if stride else {})})
        data.extend(raw)
        return len(views) - 1
    for ob in obs:
        mesh = ob.data
        mesh.calc_loop_triangles()
        back = kit.TO_BLENDER.inverted()
        turn = back.to_3x3()
        places = [back @ v.co for v in mesh.vertices]
        size = max(max(abs(c) for c in p) for p in places)
        shade = mesh.color_attributes[kit.SHADE].data
        seen, corners, index = {}, [], []
        for tri in mesh.loop_triangles:
            for loop in tri.loops:
                n = turn @ mesh.corner_normals[loop].vector
                key = (*(round(c / size * 32767) for c in places[mesh.loops[loop].vertex_index]), *(round(c * 127) for c in n), *(min(255, round(c * 255)) for c in shade[loop].color[:3]))
                if key not in seen:
                    seen[key] = len(corners)
                    corners.append(key)
                index.append(seen[key])
        places, normals, shades = (view(b''.join(raw), 34962, stride) for raw, stride in (               # apart: they gzip a third smaller
            ((struct.pack('<hhhxx', *c[:3]) for c in corners), 8), ((struct.pack('<bbbx', *c[3:6]) for c in corners), 4), ((struct.pack('<BBBB', *c[6:9], 255) for c in corners), 4)))
        lo, hi = [[f(c[i] for c in corners) for i in range(3)] for f in (min, max)]
        first = len(accessors)
        accessors.extend([
            {'bufferView': places, 'componentType': 5122, 'count': len(corners), 'type': 'VEC3', 'min': lo, 'max': hi},
            {'bufferView': normals, 'componentType': 5120, 'normalized': True, 'count': len(corners), 'type': 'VEC3'},
            {'bufferView': shades, 'componentType': 5121, 'normalized': True, 'count': len(corners), 'type': 'VEC4'},
            {'bufferView': view(struct.pack('<%dH' % len(index), *index), 34963), 'componentType': 5123, 'count': len(index), 'type': 'SCALAR'}])
        meshes.append({'name': ob.name, 'primitives': [{'attributes': {'POSITION': first, 'NORMAL': first + 1, 'COLOR_0': first + 2}, 'indices': first + 3, 'material': 0}]})
        nodes.append({'name': ob.name, 'mesh': len(meshes) - 1, 'scale': [size / 32767] * 3})
    while len(data) % 4:
        data.append(0)
    doc = {'asset': {'version': '2.0', 'generator': 'world-models/room/' + by}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0,
           'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'materials': [{'name': 'stone-trim', 'doubleSided': True}], 'accessors': accessors, 'bufferViews': views,
           'buffers': [{'byteLength': len(data)}]}
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(data)) + struct.pack('<II', len(text), 0x4E4F534A) + text + struct.pack('<II', len(data), 0x004E4942) + data)
    print('WROTE', os.path.basename(path), os.path.getsize(path), flush=True)


def wall_at(z, r=2.0):
    return ((-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z))


def roof_at(y, r=2.0):
    return ((-r, y, -r), (r, y, -r), (r, y, r), (-r, y, r))


def wrapped(prop, text, half, y, front=0.0, back=-0.6, k=1.0):
    """A profile round the front and the two sides of a post half wide each way, standing on y."""
    pts = profile(text)
    ring = [(-1, 0), (-1, 1), (1, 1), (1, 0)]
    prop.add_sheet('stone-trim', sheet(lambda i, j: (ring[i][0] * (half + pts[j][0] * k), y + pts[j][1] * k, front + pts[j][0] * k if ring[i][1] else back), 3, len(pts) - 1), smooth=40)
