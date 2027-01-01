# What the village's buildings are built with (SPEC.md, "Models"), on top of the room's kit.py.
#
# The room's kit bakes and joins furniture made of small bmesh solids. A building is a few large planes
# with openings in them, so here a model is a list of flat polygons in the room's axes (+y up, front +z,
# metres), each with a register, a material and a tone, and only the faces somebody can see are made.
# finish() bakes the shade (COLOR_0) corner by corner against the register's own geometry, and writes one
# object per register: shell, day, night, with the lantern-<n> and ember-<n> pieces as their children.
#
#   m = Model('fountain'); m.box('stone-trim', ...); m.finish(views)
import importlib.util
import json
import math
import os
import random
import re
import struct
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# The room's kit has this file's own name, so it is loaded by its path.
spec = importlib.util.spec_from_file_location('room_kit', os.path.join(ROOT, 'world-models', 'room', '_kit.py'))
kit = importlib.util.module_from_spec(spec)
sys.modules['room_kit'] = kit
spec.loader.exec_module(kit)

kit.KINDS = ('stone', 'lit', 'paint', 'glow')
kit.PREVIEW = {**kit.PREVIEW, 'paint': ((0.6, 0.5, 0.4), 0.85), 'glow': ((1.0, 0.8, 0.4), 0.9)}
TAU = math.tau
GROUND = -0.45
TRIM, WALL, VOID = 'stone-trim', 'stone-wall', 'paint-void'
STONES = {'day': {'floor': '#d8ceb6', 'wall': '#ebe5d6', 'trim': '#f4efe4', 'massing': '#c8bfa9', 'seam': '#c8bfa9', 'inset': '#cdc1a6'},
          'night': {'floor': '#2f2d33', 'wall': '#323036', 'trim': '#3e3c43', 'massing': '#58565d', 'seam': '#1b191f', 'inset': '#2b2a2f'}}


def spans(a, b, step):
    """a to b in equal pieces no longer than step, as the list of cut points."""
    n = max(1, math.ceil(abs(b - a) / step - 1e-6)) if step else 1
    return [a + (b - a) * i / n for i in range(n + 1)]


def clip(points, lo, hi):
    """The part of a wall's profile [(y, offset, material of the piece above)] between two heights."""
    out = []
    for (y0, o0, mat), (y1, o1, _) in zip(points, points[1:]):
        a, b = max(y0, lo), min(y1, hi)
        if b - a > 1e-5:
            at = lambda y: o0 + (o1 - o0) * (y - y0) / (y1 - y0) if y1 > y0 else o1
            out.append((mat, a, at(a), b, at(b)))
    return out


class Model:
    def __init__(self, name, seed=None):
        self.name = name
        self.faces = []                                     # (node, material, [corner, ...], tone)
        self.stack = [Matrix.Identity(4)]
        self.node = 'shell'
        self.count = {'lantern': 0, 'ember': 0}
        self.rng = random.Random(seed or name)
        self.occluders = []                                 # polygons that shade the bake and are not written

    # -- where, and in which register ----------------------------------------------------------
    def at(self, x=0.0, y=0.0, z=0.0, yaw=0.0):
        model = self

        class Frame:
            def __enter__(self):
                model.stack.append(model.stack[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y'))

            def __exit__(self, *_):
                model.stack.pop()
        return Frame()

    def into(self, node):
        model, was = self, self.node

        class Register:
            def __enter__(self):
                model.node = node

            def __exit__(self, *_):
                model.node = was
        return Register()

    def light(self, kind):
        """The next lantern-<n> or ember-<n> node; use as: with m.light('ember'): m.box(...)"""
        n = self.count[kind]
        self.count[kind] += 1
        return self.into(f'{self.node}/{kind}-{n}')

    def jitter(self, spread):
        return 1.0 - spread * self.rng.random()

    # -- polygons ------------------------------------------------------------------------------
    def face(self, mat, pts, out=None, tone=1.0):
        """One flat polygon; out is roughly the way it faces, and turns the winding to agree."""
        clean = []
        for p in pts:
            p = Vector(p)
            if not clean or (p - clean[-1]).length > 1e-5:
                clean.append(p)
        if len(clean) > 1 and (clean[0] - clean[-1]).length < 1e-5:
            clean.pop()
        if len(clean) < 3:
            return
        n = Vector()
        for a, b in zip(clean, clean[1:] + clean[:1]):
            n += a.cross(b)
        if n.length < 1e-7:
            return
        if out is not None and n.dot(Vector(out)) < 0:
            clean.reverse()
        top = self.stack[-1]
        self.faces.append((self.node, mat, [top @ p for p in clean], tone))

    def grid(self, mat, at, u, v, us, vs, out, tone=1.0, spread=0.0):
        """A flat patch: the points at + u*i + v*j for i in us, j in vs."""
        at, u, v = Vector(at), Vector(u), Vector(v)
        for a, b in zip(us, us[1:]):
            for c, d in zip(vs, vs[1:]):
                self.face(mat, [at + u * a + v * c, at + u * b + v * c, at + u * b + v * d, at + u * a + v * d], out, tone * self.jitter(spread))

    def box(self, mat, x0, x1, y0, y1, z0, z1, skip='', ch=0.0, step=None, tone=1.0):
        """A block by its extents. skip leaves out faces nobody sees: t(op) b(ottom) f(ront, +z) k (back) l(-x) r(+x).
        ch chamfers the top edges. step is the longest face before it is cut for the bake."""
        sx, sy, sz = (spans(a, b, step) for a, b in ((x0, x1), (y0, y1 - ch), (z0, z1)))
        X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
        if 'f' not in skip:
            self.grid(mat, (0, 0, z1), X, Y, sx, sy, Z, tone)
        if 'k' not in skip:
            self.grid(mat, (0, 0, z0), X, Y, sx, sy, (0, 0, -1), tone)
        if 'r' not in skip:
            self.grid(mat, (x1, 0, 0), Z, Y, sz, sy, X, tone)
        if 'l' not in skip:
            self.grid(mat, (x0, 0, 0), Z, Y, sz, sy, (-1, 0, 0), tone)
        if 'b' not in skip:
            self.grid(mat, (0, y0, 0), X, Z, sx, sz, (0, -1, 0), tone)
        if 't' in skip:
            return
        a0, a1 = x0 + (0 if 'l' in skip else ch), x1 - (0 if 'r' in skip else ch)
        c0, c1 = z0 + (0 if 'k' in skip else ch), z1 - (0 if 'f' in skip else ch)
        tx = [a0] + sx[1:-1] + [a1]
        tz = [c0] + sz[1:-1] + [c1]
        self.grid(mat, (0, y1, 0), X, Z, tx, tz, Y, tone)
        if ch:
            low = y1 - ch
            if 'f' not in skip:
                self.face(mat, [(x0, low, z1), (x1, low, z1), (a1, y1, c1), (a0, y1, c1)], (0, 1, 1), tone)
            if 'k' not in skip:
                self.face(mat, [(x0, low, z0), (x1, low, z0), (a1, y1, c0), (a0, y1, c0)], (0, 1, -1), tone)
            if 'r' not in skip:
                self.face(mat, [(x1, low, z0), (x1, low, z1), (a1, y1, c1), (a1, y1, c0)], (1, 1, 0), tone)
            if 'l' not in skip:
                self.face(mat, [(x0, low, z0), (x0, low, z1), (a0, y1, c1), (a0, y1, c0)], (-1, 1, 0), tone)

    def prism(self, mat, poly, plane, a, b, caps='ab', tone=1.0, skip=()):
        """A polygon pushed through: plane 'xy' runs along z, 'zy' along x, 'xz' (a plan) along y, from a to b.
        caps: which ends are closed (a, b). skip: the numbers of the sides not made (side i runs from corner i)."""
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
        place = {'xy': lambda u, v, w: (u, v, w), 'zy': lambda u, v, w: (w, v, u), 'xz': lambda u, v, w: (u, w, v)}[plane]
        axis = Vector(place(0, 0, 1))
        for i, (p, q) in enumerate(zip(poly, poly[1:] + poly[:1])):
            if i in skip:
                continue
            du, dv = q[0] - p[0], q[1] - p[1]
            out = place(dv, -du, 0) if area > 0 else place(-dv, du, 0)
            self.face(mat, [place(*p, a), place(*q, a), place(*q, b), place(*p, b)], out, tone)
        low, high = (a, b) if a < b else (b, a)
        if 'a' in caps:
            self.face(mat, [place(*p, a) for p in poly], axis * (-1 if a == low else 1), tone)
        if 'b' in caps:
            self.face(mat, [place(*p, b) for p in poly], axis * (1 if b == high else -1), tone)

    def bar(self, mat, p, q, w, h=None, caps='', tone=1.0):
        """A square bar from p to q, w thick (h the other way)."""
        p, q = Vector(p), Vector(q)
        axis = (q - p).normalized()
        side = axis.cross(Vector((0, 1, 0)) if abs(axis.y) < 0.95 else Vector((0, 0, 1))).normalized()
        up = side.cross(axis)
        s, u = side * (w / 2), up * ((h or w) / 2)
        ring = [s + u, u - s, -s - u, s - u]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            self.face(mat, [p + a, p + b, q + b, q + a], a + b, tone)
        if 'a' in caps:
            self.face(mat, [p + r for r in ring], -axis, tone)
        if 'b' in caps:
            self.face(mat, [q + r for r in ring], axis, tone)

    def lathe(self, mat, profile, n=12, cx=0.0, cz=0.0, start=0.0, a0=0.0, a1=360.0, tone=1.0, spread=0.0, leave=None):
        """A profile [(radius, y)] listed up the outside, turned about an upright axis at (cx, cz). Angles in
        degrees from +z toward +x. leave(angle, y) true leaves that facet out."""
        full = abs(a1 - a0) >= 359.999
        angles = [math.radians(start + a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        if full:
            angles[-1] = angles[0]
        for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
            for i in range(n):
                s, t = angles[i], angles[i + 1]
                mid = math.radians(start + a0 + (a1 - a0) * (i + 0.5) / n)
                if leave and leave(math.degrees(mid), (y0 + y1) / 2):
                    continue
                pt = lambda r, y, a: (cx + r * math.sin(a), y, cz + r * math.cos(a))
                out = (math.sin(mid) * (y1 - y0), r0 - r1, math.cos(mid) * (y1 - y0))
                self.face(mat, [pt(r0, y0, s), pt(r0, y0, t), pt(r1, y1, t), pt(r1, y1, s)], out, tone * self.jitter(spread))

    def around(self, mat, x0, x1, z0, z1, profile, sides='frkl', step=None, ends=0.0):
        """A moulding round a rectangle: profile [(offset outward, y)] going up the outside, mitred at the corners.
        A side not listed is not made; its neighbours then run on by ends past the corner."""
        for (o0, y0), (o1, y1) in zip(profile, profile[1:]):
            normal = (y1 - y0, o0 - o1)                     # outward, up
            for s in sides:
                left, right = {'f': 'lr', 'k': 'lr', 'l': 'kf', 'r': 'kf'}[s]
                lo, hi = (x0, x1) if s in 'fk' else (z0, z1)
                for a, b in zip(spans(0, 1, step / (hi - lo) if step else None), spans(0, 1, step / (hi - lo) if step else None)[1:]):
                    row = []
                    for o, y, t in ((o0, y0, a), (o0, y0, b), (o1, y1, b), (o1, y1, a)):
                        p = lo - (o if left in sides else ends)
                        q = hi + (o if right in sides else ends)
                        w = p + (q - p) * t
                        row.append({'f': (w, y, z1 + o), 'k': (w, y, z0 - o), 'l': (x0 - o, y, w), 'r': (x1 + o, y, w)}[s])
                    out = {'f': (0, normal[1], normal[0]), 'k': (0, normal[1], -normal[0]), 'l': (-normal[0], normal[1], 0), 'r': (normal[0], normal[1], 0)}[s]
                    self.face(mat, row, out)

    # -- a wall with openings ------------------------------------------------------------------
    def wall(self, x0, x1, profile, openings=(), corners=(True, True), step=3.0):
        """A wall in the plane z = 0 of the frame, facing +z. profile is [(y, offset, material above)] from the
        ground up. corners: whether each end runs out with the offset to meet the next wall. An opening is a dict:
        x (centre), w, y0, y1, rise (0 square headed, else the arch's height), n (its segments), depth, jamb,
        back (the material closing it, or None), floor (the material underfoot), proud (how far the arch's soffit runs
        out past the wall, to meet a band round it)."""
        z = 0.0
        out = (0, 0, 1)
        holes = sorted(openings, key=lambda o: o['x'])
        edge = x0
        solids = []
        for o in holes:
            solids.append((edge, o['x'] - o['w'] / 2))
            edge = o['x'] + o['w'] / 2
        solids.append((edge, x1))
        for i, (a, b) in enumerate(solids):
            if b - a < 1e-4:
                continue
            cut = spans(a, b, step)
            for mat, y0, f0, y1, f1 in clip(profile, -99, 99):
                for p, q in zip(cut, cut[1:]):
                    l0 = p - (f0 if i == 0 and p == a and corners[0] else 0)
                    l1 = p - (f1 if i == 0 and p == a and corners[0] else 0)
                    r0 = q + (f0 if i == len(solids) - 1 and q == cut[-1] and corners[1] else 0)
                    r1 = q + (f1 if i == len(solids) - 1 and q == cut[-1] and corners[1] else 0)
                    self.face(mat, [(l0, y0, z + f0), (r0, y0, z + f0), (r1, y1, z + f1), (l1, y1, z + f1)], (0, max(0.0, f0 - f1) - max(0.0, f1 - f0), y1 - y0 + 1e-3))
        top = profile[-1][0]
        for o in holes:
            a, b, sill, head = o['x'] - o['w'] / 2, o['x'] + o['w'] / 2, o['y0'], o['y1']
            rise, n, depth = o.get('rise', 0.0), o.get('n', 10), o.get('depth', 0.3)
            spring = head - rise
            jamb = o.get('jamb')
            for mat, y0, f0, y1, f1 in clip(profile, -99, sill):    # the wall under a window
                self.face(mat, [(a, y0, f0), (b, y0, f0), (b, y1, f1), (a, y1, f1)], (0, max(0.0, f0 - f1), 1))
            for mat, y0, f0, y1, f1 in clip(profile, sill, spring):
                for x, way in ((a, 1), (b, -1)):
                    self.face(jamb or mat, [(x, y0, -depth), (x, y0, f0), (x, y1, f1), (x, y1, -depth)], (way, 0, 0))
            floor = o.get('floor', jamb or profile[0][2])
            self.face(floor, [(a, sill, -depth), (b, sill, -depth), (b, sill, 0.0), (a, sill, 0.0)], (0, 1, 0))
            over = [s for s in clip(profile, head, 99)]
            mat = over[0][0] if over else profile[-2][2]
            if rise:
                curve = [(o['x'] - o['w'] / 2 * math.cos(math.pi * i / n), spring + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
                level = next((y for y, _, _ in profile if y >= head + 0.02), top)
                rows = [y for y, _, _ in profile if spring + 1e-4 < y < level - 1e-4]
                for i, (p, q) in enumerate(zip(curve, curve[1:])):
                    shape = [(p[0], p[1], 0), (q[0], q[1], 0)]
                    shape += [(b, y, 0) for y in rows] if i == n - 1 else []
                    shape += [(q[0], level, 0), (p[0], level, 0)]
                    shape += [(a, y, 0) for y in reversed(rows)] if i == 0 else []
                    self.face(mat, shape, out)
                    mid = ((p[0] + q[0]) / 2 - o['x'], (p[1] + q[1]) / 2 - spring)
                    self.face(jamb or mat, [(p[0], p[1], 0), (q[0], q[1], 0), (q[0], q[1], -depth), (p[0], p[1], -depth)] if not o.get('proud') else
                              [(p[0], p[1], o['proud']), (q[0], q[1], o['proud']), (q[0], q[1], -depth), (p[0], p[1], -depth)], (-mid[0], -mid[1], 0))
                if top - level > 1e-4:
                    for j, (m2, y0, f0, y1, f1) in enumerate(clip(profile, level, 99)):
                        low = [(x, y0, f0) for x, _ in curve] if j == 0 else [(a, y0, f0), (b, y0, f0)]
                        self.face(m2, low + [(b, y1, f1), (a, y1, f1)], out)
            else:
                curve = [(a, head), (b, head)]
                self.face(jamb or mat, [(a, head, 0), (b, head, 0), (b, head, -depth), (a, head, -depth)], (0, -1, 0))
                for m2, y0, f0, y1, f1 in over:
                    self.face(m2, [(a, y0, f0), (b, y0, f0), (b, y1, f1), (a, y1, f1)], out)
            back = o.get('back', VOID)
            if back:
                self.face(back, [(a, sill, -depth), (b, sill, -depth)] + [(x, y, -depth) for x, y in reversed(curve)] if rise else
                          [(a, sill, -depth), (b, sill, -depth), (b, head, -depth), (a, head, -depth)], out)

    def archivolt(self, mat, x, spring, r, rise, wide, proud=0.06, n=10, key=True, foot=None):
        """The stepped band round an arched opening (half width r), with its imposts and keystone, on a wall at z = 0."""
        ring = [(math.cos(math.pi * i / n), math.sin(math.pi * i / n)) for i in range(n + 1)]
        inner = [(x - r * c, spring + rise * s) for c, s in ring]
        outer = [(x - (r + wide) * c, spring + (rise + wide) * s) for c, s in ring]
        for (a, b), (c, d) in zip(zip(inner, inner[1:]), zip(outer, outer[1:])):
            self.face(mat, [(*a, proud), (*b, proud), (*d, proud), (*c, proud)], (0, 0, 1))
            self.face(mat, [(*c, proud), (*d, proud), (*d, 0), (*c, 0)], ((c[0] + d[0]) / 2 - x, (c[1] + d[1]) / 2 - spring + 0.01, 0))
        for side in (-1, 1):
            a, b = sorted((x + side * (r - 0.02), x + side * (r + wide + 0.06)))
            self.box(mat, a, b, spring - 0.2, spring, 0, proud + 0.05, skip='k')
            if foot is not None:
                a, b = sorted((x + side * r, x + side * (r + wide)))
                self.box(mat, a, b, foot, spring - 0.2, 0, proud, skip='ktb')
        if key:
            h = spring + rise
            self.prism(mat, [(x - 0.13, h - 0.03), (x + 0.13, h - 0.03), (x + 0.2, h + wide + 0.1), (x - 0.2, h + wide + 0.1)], 'xy', 0, proud + 0.07, caps='b')

    def frame(self, mat, x, w, y0, y1, wide=0.12, proud=0.05, sill=0.1, high=False):
        """A square opening's architrave on a wall at z = 0, with a sill that stands further out. high: it is over
        everyone's head, so the upper faces are left out."""
        top = 't' if high else ''
        a, b = x - w / 2, x + w / 2
        for p, q in ((a - wide, a), (b, b + wide)):
            self.box(mat, p, q, y0, y1, 0, proud, skip='ktb')
        self.box(mat, a - wide, b + wide, y1, y1 + wide, 0, proud, skip='k' + top)
        if sill:
            self.box(mat, a - wide - 0.06, b + wide + 0.06, y0 - 0.1, y0, -0.02, proud + sill, skip='k' + top)

    # -- roofs ---------------------------------------------------------------------------------
    def slope(self, mat, x0, x1, path, lip=0.05, step=3.2, spread=0.12, ribs=None, rib=0.075, side=1):
        """One side of a roof whose ridge runs along x: path [(z, y)] from the eave up to the ridge, one course of
        tiles between each two points, each course's lower edge standing lip proud of the one below it."""
        cut = spans(x0, x1, step)
        for i, ((z0, y0), (z1, y1)) in enumerate(zip(path, path[1:])):
            d = Vector((0, y1 - y0, z1 - z0)).normalized()
            up = Vector((0, abs(d.z), abs(d.y) * side))
            for p, q in zip(cut, cut[1:]):
                tone = self.jitter(spread)
                a, b = Vector((0, y0, z0)) + up * lip, Vector((0, y1, z1)) + up * 0.004
                self.face(mat, [(p, a.y, a.z), (q, a.y, a.z), (q, b.y, b.z), (p, b.y, b.z)], up, tone)
                self.face(mat, [(p, y0, z0), (q, y0, z0), (q, a.y, a.z), (p, a.y, a.z)], (0, -d.y, -d.z), tone * 0.9)
        if ribs:
            n = round((x1 - x0) / ribs)
            a, b = Vector((0, path[0][1], path[0][0])), Vector((0, path[-1][1], path[-1][0]))
            d = (b - a).normalized()
            up = Vector((0, abs(d.z), abs(d.y) * side))
            for i in range(n + 1):
                x = x0 + rib + (x1 - x0 - 2 * rib) * i / n
                tone = self.jitter(spread)
                s, base = Vector((rib, 0, 0)), Vector((x, 0, 0)) - d * 0.05
                lo, hi = base + a + up * 0.01, Vector((x, 0, 0)) + b + up * 0.01
                crest = up * (lip + rib)
                self.face(mat, [lo - s, lo + crest, hi + crest, hi - s], up - Vector((1, 0, 0)), tone)
                self.face(mat, [lo + s, lo + crest, hi + crest, hi + s], up + Vector((1, 0, 0)), tone)
                self.face(mat, [lo - s, lo + s, lo + crest], -d, tone * 0.8)

    def gable_roof(self, x0, x1, front, back, thick=0.16, mat='paint-tile', edge='paint-tileDark', soffit='paint-wood', wall_f=None, wall_b=None, ribs=0.55, ends='lr', lip=0.05, step=3.2, spread=0.12, ridge=0.16):
        """A roof with its ridge along x. front, back: paths [(z, y)] from each eave to the shared ridge point.
        wall_f, wall_b: the z where each wall meets the soffit. ends: which verges get a board."""
        self.slope(mat, x0, x1, front, lip=lip, ribs=ribs, step=step, spread=spread, side=1)
        self.slope(mat, x0, x1, back, lip=lip, step=99, spread=spread, side=-1)
        for path, w, way in ((front, wall_f, 1), (back, wall_b, -1)):
            (z0, y0), (z1, y1) = path[0], path[1]
            cut = spans(x0, x1, step * 2)
            self.grid(edge, (0, 0, z0), (1, 0, 0), (0, 1, 0), cut, [y0 - thick, y0], (0, 0, way))
            if w is not None:
                yw = y0 + (y1 - y0) * (z0 - w) / (z0 - z1) - thick
                for p, q in zip(cut, cut[1:]):
                    self.face(soffit, [(p, y0 - thick, z0), (q, y0 - thick, z0), (q, yw, w), (p, yw, w)], (0, -1, 0))
        outline = front + list(reversed(back))[1:]
        for s, x, way in (('l', x0, -1), ('r', x1, 1)):
            if s not in ends:
                continue
            for (za, ya), (zb, yb) in zip(outline, outline[1:]):
                hi, lo = lip + 0.05, -thick - 0.06
                a, b = (x + way * 0.05, x - way * 0.1)
                self.face(edge, [(a, ya + lo, za), (a, yb + lo, zb), (a, yb + hi, zb), (a, ya + hi, za)], (way, 0, 0))
                self.face(edge, [(a, ya + hi, za), (a, yb + hi, zb), (b, yb + hi, zb), (b, ya + hi, za)], (0, 1, 0))
                self.face(edge, [(a, ya + lo, za), (a, yb + lo, zb), (b, yb + lo, zb), (b, ya + lo, za)], (0, -1, 0))
                self.face(edge, [(b, ya + lo, za), (b, yb + lo, zb), (b, yb + hi, zb), (b, ya + hi, za)], (-way, 0, 0))
            bends = [p for i, p in enumerate(outline) if i in (0, len(outline) - 1) or abs((p[1] - outline[i - 1][1]) * (outline[i + 1][0] - p[0]) - (outline[i + 1][1] - p[1]) * (p[0] - outline[i - 1][0])) > 0.02]
            for (za, ya), (zb, yb) in zip(bends, bends[1:]):  # the underside of the overhang
                m = x - way * 0.8
                self.face(soffit, [(x, ya - thick, za), (x, yb - thick, zb), (m, yb - thick, zb), (m, ya - thick, za)], (0, -1, 0), 0.7)
            for (z, y), d in ((outline[0], 1), (outline[-1], -1)):
                self.face(edge, [(x + way * 0.05, y - thick - 0.06, z), (x - way * 0.1, y - thick - 0.06, z), (x - way * 0.1, y + lip + 0.05, z), (x + way * 0.05, y + lip + 0.05, z)], (0, 0, d))
        rz, ry = front[-1]
        if ridge:
            r = ridge
            self.prism(edge, [(rz - r * 1.3, ry - r * 0.4), (rz - r * 1.1, ry + r * 0.6), (rz - r * 0.4, ry + r * 1.2), (rz + r * 0.4, ry + r * 1.2), (rz + r * 1.1, ry + r * 0.6), (rz + r * 1.3, ry - r * 0.4)], 'zy', x0 - 0.08, x1 + 0.08, skip=(5,))

    # -- the bake and the file -----------------------------------------------------------------
    def bake(self, rays=40, reach=1.6, ground=0.0, floor=0.42, size=60.0):
        """How open each corner is to the light round it, 0.34 closed in to 1 open. A near surface counts for
        more than a far one. The shell is shaded as the mean of what stands on it in each register."""
        ways = []
        for i in range(rays):
            u = (i + 0.5) / rays
            r, a = math.sqrt(u), i * 2.39996323
            ways.append((r * math.cos(a), r * math.sin(a), math.sqrt(1.0 - u)))
        roots = sorted({f[0].split('/')[0] for f in self.faces})
        others = [r for r in roots if r != 'shell'] or ['shell']

        def tree(names):
            points, polys = [], []
            sets = [f[2] for f in self.faces if f[0].split('/')[0] in names and '/' not in f[0]] + self.occluders
            if ground is not None:
                sets = sets + [[Vector((-size, ground, -size)), Vector((-size, ground, size)), Vector((size, ground, size)), Vector((size, ground, -size))]]
            for pts in sets:
                polys.append(list(range(len(points), len(points) + len(pts))))
                points.extend(pts)
            return BVHTree.FromPolygons(points, polys)
        trees = {r: tree(('shell', r)) for r in others}
        known = {}

        def openness(root, p, n):
            key = (root, round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 2), round(n.y, 2), round(n.z, 2))
            if key in known:
                return known[key]
            t = n.orthogonal().normalized()
            b = n.cross(t)
            total = 0.0
            use = others if root == 'shell' else [root]
            for r in use:
                for x, y, z in ways:
                    d = trees[r].ray_cast(p, t * x + b * y + n * z, reach)[3]
                    if d is not None:
                        total += 1.0 - (d / reach) ** 2
            known[key] = 1.0 - (1.0 - floor) * total / (rays * len(use))
            return known[key]
        shades = []
        for node, mat, pts, tone in self.faces:
            n = Vector()
            for a, b in zip(pts, pts[1:] + pts[:1]):
                n += a.cross(b)
            n.normalize()
            if mat.startswith('glow'):
                shades.append([1.0] * len(pts))
                continue
            mid = sum(pts, Vector()) / len(pts)
            shades.append([max(0.0, min(1.0, tone * openness(node.split('/')[0], p + (mid - p) * min(0.25, 0.03 / max((mid - p).length, 1e-6) + 0.09) + n * 0.01, n))) for p in pts])
        # Corners that meet at one point of one plane take one shade, so the file keeps one vertex for them.
        groups = {}
        for i, (node, mat, pts, tone) in enumerate(self.faces):
            n = Vector()
            for a, b in zip(pts, pts[1:] + pts[:1]):
                n += a.cross(b)
            n.normalize()
            for j, p in enumerate(pts):
                groups.setdefault((node, mat, round(tone, 3), *(round(v, 3) for v in p), *(round(v, 2) for v in n)), []).append((i, j))
        for spots in groups.values():
            values = [shades[i][j] for i, j in spots]
            if len(spots) > 1 and max(values) - min(values) < 0.06:
                mean = sum(values) / len(values)
                for i, j in spots:
                    shades[i][j] = mean
        return shades

    def finish(self, views=None, smooth=(), fine=None, **bake):
        args = kit.arguments()
        used = sorted({f[1] for f in self.faces})
        prop = kit.Prop(self.name, used, 14000)
        shades = self.bake(**bake)
        nodes = {}
        for f, s in zip(self.faces, shades):
            nodes.setdefault(f[0], []).append((f, s))
        made, tris = {}, 0
        for node in sorted(nodes, key=lambda k: (k.count('/'), ['shell', 'day', 'night'].index(k.split('/')[0]), k)):
            root = node.split('/')[0]
            points, index, polys, mats, colors = [], {}, [], [], []
            pivot = Vector()
            if '/' in node:
                every = [p for f, _ in nodes[node] for p in f[2]]
                pivot = Vector([(min(p[i] for p in every) + max(p[i] for p in every)) / 2 for i in range(3)])
            names = sorted({f[1] for f, _ in nodes[node]})
            for (_, mat, pts, _), shade in nodes[node]:
                corner = []
                for p in pts:
                    q = p - pivot
                    key = (round(q.x, 4), round(q.y, 4), round(q.z, 4))
                    if key not in index:
                        index[key] = len(points)
                        points.append((key[0], -key[2], key[1]))
                    corner.append(index[key])
                if len(set(corner)) != len(corner):
                    keep = [i for i, c in enumerate(corner) if c not in corner[:i]]
                    corner, shade = [corner[i] for i in keep], [shade[i] for i in keep]
                if len(corner) < 3:
                    continue
                polys.append(corner)
                mats.append(names.index(mat))
                colors.extend(shade)
            mesh = bpy.data.meshes.new(node.replace('/', '-'))
            mesh.from_pydata(points, [], polys)
            for n in names:
                mesh.materials.append(prop.mats[n])
            mesh.polygons.foreach_set('material_index', mats)
            mesh.shade_flat()
            layer = mesh.color_attributes.new('shade', 'BYTE_COLOR', 'CORNER')
            layer.data.foreach_set('color', [c for s in colors for c in (round(s, 2),) * 3 + (1.0,)])
            mesh.color_attributes.active_color = layer
            mesh.color_attributes.render_color_index = 0
            ob = bpy.data.objects.new(node.split('/')[-1], mesh)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = (pivot.x, -pivot.z, pivot.y)
            if '/' in node:
                if root not in made:
                    empty = bpy.data.objects.new(root, None)
                    bpy.context.scene.collection.objects.link(empty)
                    made[root] = empty
                ob.parent = made[root]
            made[node] = ob
            tris += sum(len(p) - 2 for p in polys)
        print('TRIS', tris, flush=True)
        path = args['out'] or os.path.join(ROOT, 'public', 'world', 'village', self.name + '.glb')
        write_glb(path, made, smooth, fine)
        if args['preview']:
            preview(self.name, made, args['preview'], views or {'quarter': ((14, 1.6, 22), (0, 3, 0), 50)})


NEAR = 12                                                      # of 255: shades at one place no further apart than this become one, the one between them


def write_glb(path, made, smooth=(), fine=None):
    """The .glb, written here and not by Blender's exporter: the 5.2 exporter gives the baked shade to a mesh's
    first material only and white to the rest, and spends eight bytes a corner on it where four will do.
    smooth: materials whose slopes the site works out itself, by place (batch.js, smoothed()): their triangles share
    their corners, one for each place, or a few where the shade there is not one.
    fine: (corners are at whole parts of a metre, slopes of one) as many of them as this says, for what is never seen near: half as many bytes to send."""
    doc = {'asset': {'version': '2.0', 'generator': 'world-models/village/arch/_kit.py'}, 'scene': 0, 'scenes': [{'nodes': []}],
           'nodes': [], 'meshes': [], 'materials': [], 'accessors': [], 'bufferViews': [], 'buffers': []}
    body = bytearray()
    paint = {}

    def put(data, target, kind, form, count, **more):
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(body), 'byteLength': len(data), 'target': target})
        body.extend(data + b'\0' * (-len(data) % 4))
        doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': form, 'count': count, 'type': kind, **more})
        return len(doc['accessors']) - 1
    where = {}
    for node, ob in made.items():
        entry = {'name': ob.name.split('.')[0]}
        if ob.location.length > 1e-9:
            entry['translation'] = [round(v, 5) for v in (ob.location.x, ob.location.z, -ob.location.y)]
        where[node] = len(doc['nodes'])
        doc['nodes'].append(entry)
        if '/' in node:
            doc['nodes'][where[node.split('/')[0]]].setdefault('children', []).append(where[node])
        else:
            doc['scenes'][0]['nodes'].append(where[node])
        if ob.type != 'MESH':
            continue
        mesh = ob.data
        mesh.calc_loop_triangles()
        shade = mesh.color_attributes['shade'].data
        parts = {}
        ways, shades = {}, {}
        shared = {i for i, m in enumerate(mesh.materials) if m.name in smooth}
        for t in mesh.loop_triangles:
            if t.material_index in shared:
                for loop in t.loops:
                    at = (t.material_index, mesh.loops[loop].vertex_index)
                    ways[at] = ways.get(at, Vector()) + t.normal * t.area
                    shades.setdefault(at, set()).add(round(shade[loop].color[0] * 255))
        one = {at: (min(s) + max(s)) // 2 for at, s in shades.items() if max(s) - min(s) <= NEAR}
        for t in mesh.loop_triangles:
            corners, index = parts.setdefault(t.material_index, ({}, []))
            for loop in t.loops:
                at = (t.material_index, mesh.loops[loop].vertex_index)
                way = ways[at].normalized() if at in ways else t.normal
                n = tuple(round(v, 4) + 0.0 for v in (way.x, way.z, -way.y))
                p = mesh.vertices[mesh.loops[loop].vertex_index].co
                at_ = (p.x, p.z, -p.y)
                if fine:
                    at_, n = (tuple(round(v * k) / k + 0.0 for v in q) for q, k in ((at_, fine[0]), (n, fine[1])))
                key = (*at_, *n, one.get(at, round(shade[loop].color[0] * 255)))
                index.append(corners.setdefault(key, len(corners)))
        primitives = []
        for slot in sorted(parts):
            corners, index = parts[slot]
            name = mesh.materials[slot].name
            if name not in paint:
                paint[name] = len(doc['materials'])
                doc['materials'].append({'name': name, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 0.85}})
            rows = list(corners)
            count = len(rows)
            lo, hi = ([f(struct.unpack('<f', struct.pack('<f', r[i]))[0] for r in rows) for i in range(3)] for f in (min, max))
            primitives.append({'attributes': {
                'POSITION': put(b''.join(struct.pack('<3f', *r[:3]) for r in rows), 34962, 'VEC3', 5126, count, min=lo, max=hi),
                'NORMAL': put(b''.join(struct.pack('<3f', *(r[3:6] if fine else Vector(r[3:6]).normalized())) for r in rows), 34962, 'VEC3', 5126, count),
                'COLOR_0': put(b''.join(bytes((r[6], r[6], r[6], 255)) for r in rows), 34962, 'VEC4', 5121, count, normalized=True),
            }, 'indices': put(struct.pack(f'<{len(index)}' + ('H' if count < 65535 else 'I'), *index), 34963, 'SCALAR', 5123 if count < 65535 else 5125, len(index)), 'material': paint[name]})
        entry['mesh'] = len(doc['meshes'])
        doc['meshes'].append({'name': mesh.name, 'primitives': primitives})
    doc['buffers'].append({'byteLength': len(body)})
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(body)) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(body), b'BIN\0') + body)
    print('WROTE', os.path.relpath(path, ROOT), os.path.getsize(path), flush=True)


def paints():
    """{register: {material: linear rgb}} for the previews, read from the paint table."""
    text = open(os.path.join(ROOT, 'src', 'world', 'village', 'paint.js'), encoding='utf8').read()
    out = {}
    for register in ('day', 'night'):
        out[register] = {'stone-' + k: v for k, v in STONES[register].items()}
        for kind, table in (('paint', 'PAINT'), ('glow', 'GLOW')):
            body = text.split('export const ' + table)[1].split('export const')[0]
            part = body.split(register + ':')[1].split('night:')[0] if register == 'day' else body.split('night:')[1]
            for key, value in re.findall(r"(\w+): \['(#[0-9a-f]{6})'", part):
                out[register].setdefault(kind + '-' + key, value)
    line = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return {r: {k: tuple(line(int(v[i:i + 2], 16) / 255) for i in (1, 3, 5)) for k, v in t.items()} for r, t in out.items()}


def preview(name, made, outdir, views, size=1280):
    """Workbench looks at each register, the baked shade times the paint table's colour. views is
    {name: (camera, target, fov degrees across the height)} in the room's axes."""
    os.makedirs(outdir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    shading = scene.display.shading
    shading.light, shading.color_type, shading.show_backface_culling = 'STUDIO', 'VERTEX', True
    scene.render.resolution_x, scene.render.resolution_y = size, round(size * 9 / 16)
    cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    cam.data.clip_end = 1000
    scene.collection.objects.link(cam)
    scene.camera = cam
    table = paints()
    registers = [r for r in ('day', 'night') if any(k.split('/')[0] == r for k in made)] or ['day']
    for register in registers:
        for node, ob in made.items():
            ob.hide_render = node.split('/')[0] not in ('shell', register)
            if ob.type != 'MESH':
                continue
            mesh = ob.data
            tints = [table[register].get(m.name, (1, 0, 1)) for m in mesh.materials]
            shade, look = mesh.color_attributes['shade'], mesh.color_attributes.get('look') or mesh.color_attributes.new('look', 'BYTE_COLOR', 'CORNER')
            shade = mesh.color_attributes['shade']
            gain = 1.0 if register == 'day' else 2.2
            for poly in mesh.polygons:
                tint = tints[poly.material_index]
                for i in poly.loop_indices:
                    s = shade.data[i].color[0]
                    look.data[i].color = (*(min(1.0, s * c * gain) for c in tint), 1.0)
            mesh.color_attributes.active_color = look
        for view, (at, target, fov) in views.items():
            pos, aim = kit.TO_BLENDER @ Vector(at), kit.TO_BLENDER @ Vector(target)
            cam.location = pos
            cam.rotation_euler = (aim - pos).to_track_quat('-Z', 'Y').to_euler()
            cam.data.sensor_fit = 'VERTICAL'
            cam.data.angle = math.radians(fov)
            scene.render.filepath = os.path.join(outdir, f'{name}-{view}-{register}.png')
            bpy.ops.render.render(write_still=True)
            print('PREVIEW', scene.render.filepath, flush=True)
