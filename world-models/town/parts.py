# The parts buildings are made of: walls with openings, the two registers' windows and roofs,
# timber framing, doors, awnings, lanterns. Each adds to a Model in the model's own frame.
#
# A facade is described in its own plane: u along the wall from its left end as you face it,
# y up, and the wall's outer face at w = 0 with the building behind it (w negative). face(M) turns
# that frame into the model's: tkit.place(x, y, z, yaw) with yaw 0 for a wall facing +z.
import math

import bpy  # noqa: F401  (before bmesh)
import bmesh
import numpy as np

import tkit
from tkit import TAU, RAD, Geo, bev, block, box, cylinder, geo, join, lathe, loft, merge, move, place, prism, scatter, tube, turn, web


SKIN = False                                                    # export_site.py's: see _roof_body()


def face_frame(x, z, yaw, y=0.0):
    """The 4x4 that carries facade coordinates (u, y, w) to the model's (x, y, z): u runs to the
    viewer's right along the wall, w out of it."""
    return place(x, y, z, yaw)


# ---------------------------------------------------------------------------------------------
# Walls

def wall(length, y0, y1, thick, openings=(), u0=0.0):
    """A wall from u0 to u0 + length, y0 to y1, outer face at w = 0, thick deep, with openings left
    out of it: each {'u': centre, 'w': width, 'y0': sill, 'y1': head or spring, 'arch': bool,
    'rise': arch height}. No booleans: piers, spandrels and, over an arch, a head piece cut to the curve."""
    parts = []
    ops = sorted(openings, key=lambda o: o['u'])
    cursor = u0
    for o in ops:
        a, b = o['u'] - o['w'] / 2, o['u'] + o['w'] / 2
        if a > cursor + 1e-4:
            parts.append(block(cursor, a, y0, y1, -thick, 0, bevel=0))
        sill = max(y0, o.get('y0', y0))
        if sill > y0 + 1e-4:
            parts.append(block(a, b, y0, sill, -thick, 0, bevel=0))
        head = o['y1']
        if o.get('arch'):
            rise = o.get('rise', o['w'] / 2)
            n = 8 if web() else 16
            pts = [(a, y1), (a, head)]
            for i in range(1, n):
                t = math.pi - math.pi * i / n
                pts.append((o['u'] + o['w'] / 2 * math.cos(t), head + rise * math.sin(t)))
            pts += [(b, head), (b, y1)]
            if head + rise < y1 - 1e-4:
                parts.append(prism(pts, -thick, 0, 'z'))
        elif head < y1 - 1e-4:
            parts.append(block(a, b, head, y1, -thick, 0, bevel=0))
        cursor = b
    if cursor < u0 + length - 1e-4:
        parts.append(block(cursor, u0 + length, y0, y1, -thick, 0, bevel=0))
    return join(*parts) if parts else None


def arch_dress(m, M, o, depth=0.5, mat='stone-travertine', layer='shell', imposts=True, thick=0.3):
    """The cut stone round an arched opening: voussoirs with a keystone, imposts at the springing."""
    w, spring = o['w'], o['y1']
    n = 7 if web() else (11 if w < 3.2 else 15)
    for v in tkit.voussoirs(w, spring, depth, thick=thick, n=n, rise=o.get('rise')):
        m.add(mat, geo(move(v, o['u'], 0, 0)).xf(M), layer)
    if imposts:
        for s in (-1, 1):
            x = o['u'] + s * w / 2
            m.add(mat, geo(block(x - 0.2 if s < 0 else x - 0.06, x + 0.06 if s < 0 else x + 0.2, spring - 0.16, spring, -depth, 0.07, bevel=0.02)).xf(M), layer)


def dark_room(m, M, o, depth=2.4, layer='shell', floor='stone-paving-inset'):
    """What is seen through an opening: a room of the dark material behind it, and its threshold."""
    w = o['w']
    top = o['y1'] + (o.get('rise', w / 2) if o.get('arch') else 0.0)
    a, b = o['u'] - w / 2 - 0.3, o['u'] + w / 2 + 0.3
    y0 = o.get('y0', 0.0)
    shell = [block(a, b, y0, top + 0.3, -depth - 0.1, -depth, bevel=0), block(a - 0.1, a, y0, top + 0.3, -depth, -0.45, bevel=0),
             block(b, b + 0.1, y0, top + 0.3, -depth, -0.45, bevel=0), block(a, b, top + 0.3, top + 0.4, -depth, -0.45, bevel=0)]
    if y0 < 0.05 and not web() and depth > 2:                         # a room: plastered walls, a boarded ceiling on joists, the dark beyond a back door
        m.add('stone-room', geo(join(*shell[:3])).xf(M), layer)
        m.add('stone-timber-dark', geo(join(shell[3], *[block(a, b, top + 0.12, top + 0.3, -z - 0.07, -z + 0.07, bevel=0) for z in (0.9, 1.5, 2.1)])).xf(M), layer)
        m.add('stone-timber', geo(join(*[block(b - 1.05 + 0.2 * k + 0.006, b - 0.85 + 0.2 * k - 0.006, y0, 1.95, -depth - 0.02, -depth + 0.025, bevel=0) for k in range(4)])).xf(M), layer)
        m.add('stone-timber', geo(join(block(b - 1.15, b - 1.05, y0, 2.05, -depth, -depth + 0.07, bevel=0), block(b - 0.25, b - 0.15, y0, 2.05, -depth, -depth + 0.07, bevel=0), block(b - 1.15, b - 0.15, 1.95, 2.07, -depth, -depth + 0.07, bevel=0))).xf(M), layer)
    else:
        m.add('stone-dark', geo(join(*shell)).xf(M), layer)
    if y0 < 0.05:
        m.add(floor, geo(block(o['u'] - w / 2, o['u'] + w / 2, -0.05, 0.03, -depth, 0.12, bevel=0.01)).xf(M), layer)


# ---------------------------------------------------------------------------------------------
# Windows. Each fills an opening {'u', 'w', 'y0', 'y1'} already left in a wall of thickness thick.

def window_roman(m, M, o, thick=0.4, layer='day', shutters=True, seed=0):
    """Office hours: a stone sill on two corbels, a flat hood, a wooden lattice in the reveal and
    louvred shutters folded back against the wall."""
    u, w, y0, y1 = o['u'], o['w'], o['y0'], o['y1']
    h = y1 - y0
    r = tkit.rng(('wr', seed))
    stone, wood = 'stone-travertine', 'stone-timber'
    parts = [block(u - w / 2 - 0.16, u + w / 2 + 0.16, y0 - 0.12, y0, -0.1, 0.14, bevel=0.02),
             block(u - w / 2 - 0.12, u + w / 2 + 0.12, y1, y1 + 0.14, -0.1, 0.1, bevel=0.02),
             block(u - w / 2 - 0.2, u + w / 2 + 0.2, y1 + 0.14, y1 + 0.2, -0.1, 0.16, bevel=0.015)]
    for s in (-1, 1):
        parts.append(block(u + s * (w / 2 + 0.02) - 0.07, u + s * (w / 2 + 0.02) + 0.07, y0 - 0.3, y0 - 0.12, -0.05, 0.1, bevel=0.03))
    m.add(stone, geo(join(*parts)).xf(M), layer)
    m.add('stone-dark', geo(block(u - w / 2, u + w / 2, y0, y1, -thick - 0.02, -thick + 0.04, bevel=0)).xf(M), layer)
    m.add('stone-plaster', geo(join(block(u - w / 2 - 0.0, u - w / 2 + 0.03, y0, y1, -thick, 0, bevel=0), block(u + w / 2 - 0.03, u + w / 2, y0, y1, -thick, 0, bevel=0))).xf(M), layer)
    if r.random() < 0.3:                                            # bedding over the sill to air
        c, a, b = r.choice(('stone-cloth-blue', 'stone-cloth-cream', 'stone-cloth-red', 'stone-cloth-ochre')), u - w * (0.4 - 0.3 * r.random()), u + w * (0.12 + 0.3 * r.random())
        fall = 0.4 + 0.3 * r.random()
        m.add(c, geo(join(block(a, b, y0 - 0.0, y0 + 0.035, -0.12, 0.175, bevel=0.01), block(a, b, y0 - fall, y0 + 0.03, 0.15, 0.178, bevel=0.01), *[block(a, b, y0 - fall + 0.06 + 0.05 * k, y0 - fall + 0.08 + 0.05 * k, 0.176, 0.182, bevel=0) for k in range(2)])).xf(M), layer)
    if r.random() < 0.45:                                           # a curtain drawn across part of it
        a = u - w / 2 if r.random() < 0.5 else u
        folds = [(a + w / 2 * k / 12, -thick * 0.8 + 0.03 * (k % 2)) for k in range(13)]
        m.add(r.choice(('stone-cloth-cream', 'stone-cloth-ochre', 'stone-cloth-red')), geo(prism(folds + [(x, z - 0.01) for x, z in reversed(folds)], y0 + 0.02, y1 - 0.05, 'y')).xf(M), layer)
    if not web() and r.random() < 0.6:
        bars = []                                               # the lattice: transennae, bars crossing on the diagonal
        n = 4
        for i in range(-n, n + 1):
            for sgn in (-1, 1):
                x = u + i * w / n * 0.5
                bar = block(-0.018, 0.018, -h * 0.75, h * 0.75, -0.015, 0.015, bevel=0)
                turn(bar, 'z', 45 * sgn)
                move(bar, x, y0 + h / 2, -thick * 0.55 + 0.02 * sgn)
                bars.append(bar)
        lat = join(*bars)
        bmesh.ops.bisect_plane(lat, geom=lat.verts[:] + lat.edges[:] + lat.faces[:], plane_co=(u - w / 2, 0, 0), plane_no=(-1, 0, 0), clear_outer=True)
        bmesh.ops.bisect_plane(lat, geom=lat.verts[:] + lat.edges[:] + lat.faces[:], plane_co=(u + w / 2, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
        bmesh.ops.bisect_plane(lat, geom=lat.verts[:] + lat.edges[:] + lat.faces[:], plane_co=(0, y0, 0), plane_no=(0, -1, 0), clear_outer=True)
        bmesh.ops.bisect_plane(lat, geom=lat.verts[:] + lat.edges[:] + lat.faces[:], plane_co=(0, y1, 0), plane_no=(0, 1, 0), clear_outer=True)
        m.add(wood, geo(lat).xf(M), layer)
    if shutters:
        sw = w / 2
        way = r.choice(((0, 0), (0, 14), (28, 0), (0, 176), (176, 0), (176, 176), (52, 38), (20, 176), (0, 96)))      # flat on the wall, ajar, one shut, both shut
        for s in (-1, 1):
            ajar = way[0] if s < 0 else way[1]
            x0 = u + s * (w / 2 + 0.03)
            leaf = [block(0, sw, 0, 0.07, -0.02, 0.02, bevel=0.006), block(0, sw, h - 0.07, h, -0.02, 0.02, bevel=0.006),
                    block(0, 0.07, 0, h, -0.02, 0.02, bevel=0.006), block(sw - 0.07, sw, 0, h, -0.02, 0.02, bevel=0.006)]
            slats = 4 if web() else 8
            for k in range(slats):
                sl = block(0.06, sw - 0.06, -0.006, 0.006, -0.035, 0.035, bevel=0)
                turn(sl, 'x', -32)
                move(sl, 0, 0.09 + (h - 0.18) * (k + 0.5) / slats, 0)
                leaf.append(sl)
            lf = join(*leaf)
            if s < 0:
                tkit.mirror(lf, 'x')
            turn(lf, 'y', -s * ajar)
            move(lf, x0, y0, 0.03)
            m.add(wood, geo(lf).xf(M), layer)


def window_casement(m, M, o, layer='night', box=False, seed=0, lit=True, shutters=False):
    """After hours: a leaded casement in an oak frame, lit from inside, sometimes with a flower box."""
    u, w, y0, y1 = o['u'], o['w'], o['y0'], o['y1']
    h = y1 - y0
    r = tkit.rng(('wc', seed))
    wood, dark = 'stone-timber', 'stone-timber-dark'
    f = 0.09
    frame = [block(u - w / 2 - f, u + w / 2 + f, y0 - f, y0, -0.12, 0.07, bevel=0.012), block(u - w / 2 - f, u + w / 2 + f, y1, y1 + f, -0.12, 0.07, bevel=0.012),
             block(u - w / 2 - f, u - w / 2, y0, y1, -0.12, 0.07, bevel=0.012), block(u + w / 2, u + w / 2 + f, y0, y1, -0.12, 0.07, bevel=0.012),
             block(u - w / 2 - f - 0.05, u + w / 2 + f + 0.05, y0 - f - 0.05, y0 - f, -0.1, 0.12, bevel=0.012)]
    m.add(wood, geo(join(*frame)).xf(M), layer)
    m.add('lit-window' if lit else 'stone-dark', geo(block(u - w / 2, u + w / 2, y0, y1, -0.1, -0.06, bevel=0)).xf(M), layer)
    bars = [block(u - 0.022, u + 0.022, y0, y1, -0.06, -0.02, bevel=0), block(u - w / 2, u + w / 2, y0 + h * 0.56 - 0.022, y0 + h * 0.56 + 0.022, -0.06, -0.02, bevel=0)]
    if not web():                                                   # the lead: a diamond lattice in each light
        n = 3
        for i in range(-n * 2, n * 2 + 1):
            for sgn in (-1, 1):
                bar = block(-0.007, 0.007, -h, h, -0.004, 0.004, bevel=0)
                turn(bar, 'z', 38 * sgn)
                move(bar, u + i * w / (n * 2), y0 + h / 2, -0.05)
                bars.append(bar)
    lat = join(*bars)
    for co, no in (((u - w / 2, 0, 0), (-1, 0, 0)), ((u + w / 2, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, -1, 0)), ((0, y1, 0), (0, 1, 0))):
        bmesh.ops.bisect_plane(lat, geom=lat.verts[:] + lat.edges[:] + lat.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    m.add(dark, geo(lat).xf(M), layer)
    if shutters:
        for s in (-1, 1):
            lf = tkit.planks(0, w / 2, 0, h, 0, thick=0.035, count=3)
            lf = join(lf, block(0.02, w / 2 - 0.02, h * 0.15, h * 0.15 + 0.07, 0.015, 0.04, bevel=0.005), block(0.02, w / 2 - 0.02, h * 0.78, h * 0.78 + 0.07, 0.015, 0.04, bevel=0.005))
            if s < 0:
                tkit.mirror(lf, 'x')
            move(lf, u, y0, 0.045)                                 # shut over the light: beside it, the wall's posts ran across them
            m.add(wood, geo(lf).xf(M), layer)
    if box:
        bx = block(u - w / 2 - 0.05, u + w / 2 + 0.05, y0 - 0.36, y0 - 0.14, 0.1, 0.34, bevel=0.012)
        m.add(dark, geo(bx).xf(M), layer)
        blooms = []
        for k in range(5 if web() else 9):
            x = u - w / 2 + w * r.random()
            blooms.append((r.choice(('lit-cyan', 'lit-magenta', 'stone-leaf-box', 'stone-leaf-box')), tkit.ball(0.06 + 0.04 * r.random(), (x, y0 - 0.1 + 0.08 * r.random(), 0.22), 1)))
        for mat, b in blooms:
            m.add(mat, geo(b).xf(M), layer)


def door(m, M, u, w, h, layer='shell', mat='stone-timber', arch=False, studs=True, ajar=0.0, thick=0.4, frame='stone-travertine'):
    """A boarded door in a stone frame: two leaves of planks, ledges, studs and ring pulls."""
    f = 0.18
    fr = [block(u - w / 2 - f, u - w / 2, 0, h, -0.1, 0.06, bevel=0.02), block(u + w / 2, u + w / 2 + f, 0, h, -0.1, 0.06, bevel=0.02),
          block(u - w / 2 - f - 0.06, u + w / 2 + f + 0.06, h, h + 0.24, -0.1, 0.1, bevel=0.02),
          block(u - w / 2 - f - 0.12, u + w / 2 + f + 0.12, h + 0.24, h + 0.32, -0.1, 0.16, bevel=0.02),
          block(u - w / 2 - f, u + w / 2 + f, -0.02, 0.1, -0.2, 0.22, bevel=0.02)]
    m.add(frame, geo(join(*fr)).xf(M), layer)
    for s in (-1, 1):
        leaf = tkit.planks(0, w / 2 - 0.01, 0.1, h, 0, thick=0.06, count=2 if web() else 3)
        extra = [block(0.02, w / 2 - 0.03, 0.35, 0.47, 0.03, 0.06, bevel=0.006), block(0.02, w / 2 - 0.03, h - 0.4, h - 0.28, 0.03, 0.06, bevel=0.006),
                 block(0.02, w / 2 - 0.03, h * 0.5, h * 0.5 + 0.12, 0.03, 0.06, bevel=0.006)]
        leaf = join(leaf, *extra)
        metal = []
        if studs and not web():
            for yy in (0.41, h * 0.5 + 0.06, h - 0.34):
                for k in range(3):
                    metal.append(tkit.ball(0.024, (0.08 + (w / 2 - 0.16) * k / 2, yy, 0.062), 1))
        ring = tkit.tube([(w / 2 - 0.12 + 0.05 * math.cos(a), h * 0.45 + 0.05 * math.sin(a), 0.075) for a in [TAU * k / 10 for k in range(11)]], 0.008, 5, caps=False)
        parts_m = join(ring, *metal) if metal else ring
        for g, mt in ((leaf, mat), (parts_m, 'stone-bronze')):
            if s > 0:
                tkit.mirror(g, 'x')
            turn(g, 'y', s * ajar)
            move(g, u + s * (w / 2), 0, -0.08)                    # each leaf hung on its own jamb
            m.add(mt, geo(g).xf(M), layer)
    m.add('stone-dark', geo(block(u - w / 2, u + w / 2, 0, h, -thick - 0.25, -thick - 0.2, bevel=0)).xf(M), layer)


# ---------------------------------------------------------------------------------------------
# Roofs. A roof covers the rectangle x0..x1, z0..z1 from eave height y. Its planes are described
# once, facing +z, and turned for the other sides.

def _planes(w, d, over, pitch, style):
    """[(yaw, half eave length, plan depth, polygon in (u, v))] for a roof on w by d."""
    a, b = w / 2 + over, d / 2 + over
    c = math.cos(pitch * RAD)
    out = []
    if style == 'hip':
        if a >= b:
            s = b / c
            for yaw in (0, 180):
                out.append((yaw, a, b, [(0, 0), (2 * a, 0), (2 * a - b, s), (b, s)]))
            for yaw in (90, 270):
                out.append((yaw, b, a, [(0, 0), (2 * b, 0), (b, s)]))
        else:
            s = a / c
            for yaw in (90, 270):
                out.append((yaw, b, a, [(0, 0), (2 * b, 0), (2 * b - a, s), (a, s)]))
            for yaw in (0, 180):
                out.append((yaw, a, b, [(0, 0), (2 * a, 0), (a, s)]))
    elif style == 'gable_x':                                          # the ridge runs along x
        s = b / c
        for yaw in (0, 180):
            out.append((yaw, a, b, [(0, 0), (2 * a, 0), (2 * a, s), (0, s)]))
    elif style == 'gable_z':
        s = a / c
        for yaw in (90, 270):
            out.append((yaw, b, a, [(0, 0), (2 * b, 0), (2 * b, s), (0, s)]))
    elif style == 'lean':                                             # one plane falling toward +z
        s = 2 * b / c
        out.append((0, a, b, [(0, 0), (2 * a, 0), (2 * a, s), (0, s)]))
    return out


def _inside(poly, u, v, margin=0.0):
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        L = math.hypot(ex, ey)
        if L < 1e-9:
            continue
        if ((u - x0) * -ey + (v - y0) * ex) / L < margin:
            return False
    return True


def _plane_matrix(yaw, half, depth, pitch, cx, y, cz):
    """Plane coordinates (u along the eave, n off the surface, v up the slope) to the model's."""
    p = pitch * RAD
    A = np.eye(4)
    A[:3, 0] = (1, 0, 0)
    A[:3, 1] = (0, math.cos(p), math.sin(p))
    A[:3, 2] = (0, math.sin(p), -math.cos(p))
    A[:3, 3] = (-half, 0, depth)
    return place(cx, y, cz, yaw) @ A


def _pan_proto(col, course):
    L = course * 1.12
    bm = bmesh.new()
    lo, hi = 0.05, 0.0
    hw = col / 2 - 0.01
    pts = [(-hw, lo, 0), (hw, lo, 0), (hw, lo + 0.03, 0), (-hw, lo + 0.03, 0), (-hw * 0.92, hi, L), (hw * 0.92, hi, L), (hw * 0.92, hi + 0.03, L), (-hw * 0.92, hi + 0.03, L)]
    vs = [bm.verts.new(p) for p in pts]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)):
        bm.faces.new([vs[i] for i in f])
    return geo(bm)


def _imbrex_proto(course, r0=0.105, r1=0.08, seg=5):
    L = course * 1.14
    rings = []
    for v, r, lift in ((0.0, r0, 0.075), (L, r1, 0.03)):
        ring = [(r * math.cos(math.pi * k / seg), lift + r * math.sin(math.pi * k / seg), v) for k in range(seg + 1)]
        rings.append(ring)
    return geo(loft(rings))


LOOSE = {}                                                      # by a model's name, the share of its cover tiles that lie out of line, where it is not all of them


def roof_tile(m, x0, x1, z0, z1, y, pitch=22.0, style='hip', over=0.55, layer='day', seed=0, soffit='stone-timber', antefix=True):
    """Office hours' roof: tegulae with imbrices over their joints, antefixes along the eaves, cover
    tiles on ridge and hips, and rafter ends under the overhang. Gives the ridge's height."""
    w, d = x1 - x0, z1 - z0
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    r = tkit.rng(('tile', seed))
    col, course = (1.0, 2.4) if web() else (0.52, 0.62)
    pan, imb = _pan_proto(col, course), _imbrex_proto(course, seg=3 if web() else 5)
    ante = geo(prism([(-0.11, 0), (0.11, 0), (0.12, 0.12), (0.07, 0.22), (0, 0.25), (-0.07, 0.22), (-0.12, 0.12)], -0.02, 0.03, 'z', 0.008))
    tiles, covers, antes = [], [], []
    loose = LOOSE.get(m.name, 0.0 if layer == 'shell' else 1.0)      # a temple's roof is kept up
    top = 0.0
    for yaw, half, depth, poly in _planes(w, d, over, pitch, style):
        P = _plane_matrix(yaw, half, depth, pitch, cx, y, cz)
        vmax = max(p[1] for p in poly)
        top = max(top, vmax * math.sin(pitch * RAD))
        ncol = int(round(2 * half / col))
        cw = 2 * half / ncol
        nrow = int(math.ceil(vmax / course))
        for j in range(nrow):
            v = j * course
            for i in range(ncol):
                u = (i + 0.5) * cw
                if _inside(poly, u, v + course * 0.5, 0.02 if style == 'hip' else -0.05):
                    tiles.append(P @ place(u, 0.004 * r.random(), v, 0, (cw / col, 1, 1)))
            for i in range(ncol + 1):                               # laid by hand on mortar long gone: none quite in line, and one in forty has slid
                u = i * cw
                if _inside(poly, u, v + course * 0.5, 0.02 if style == 'hip' else -0.25):
                    if r.random() >= loose:
                        covers.append(P @ place(u, 0.003, v))
                        continue
                    slid = 0 < j < nrow - 1 and r.random() < 0.025 / loose
                    covers.append(P @ place(u + 0.007 * r.randint(-2, 2), 0.010 if slid else 0.003, v + (-0.05 * r.randint(2, 4) if slid else 0.012 * r.randint(-1, 1) if j else 0.0), 1.1 * r.randint(-2, 2) * (3 if slid else 1)))
                    if j == 0 and antefix and not web():
                        antes.append(P @ place(u, 0.03, -0.02))
    m.add('stone-tile', scatter(pan, tiles), layer)
    m.add('stone-tile', scatter(imb, covers), layer)
    if antes:
        m.add('stone-tile', scatter(ante, antes), layer)
    for yaw, half, depth, poly in _planes(w, d, over, pitch, style):   # the eaves: the first course is bedded on a board, or the sky shows between tile and roof
        m.add('stone-tile', geo(block(0.04, 2 * half - 0.04, -0.13, 0.045, 0.0, 0.16, bevel=0)).xf(_plane_matrix(yaw, half, depth, pitch, cx, y, cz)), layer)
    _roof_body(m, w, d, cx, y, cz, over, pitch, style, layer, 'stone-tile', soffit)
    _ridges(m, w, d, cx, y, cz, over, pitch, style, layer, 'stone-tile', radius=0.13, step=0.6)
    if not web():                                                   # rafter ends under the eave
        a, b = w / 2 + over, d / 2 + over
        ends = []
        sides = ((0, a, b), (180, a, b)) + (((90, b, a), (270, b, a)) if style == 'hip' else ())
        if style == 'gable_z':
            sides = ((90, b, a), (270, b, a))
        for yaw, half, depth in sides:
            n = int(2 * half / 0.62)
            for i in range(n + 1):
                u = -half + 0.25 + (2 * half - 0.5) * i / max(1, n)
                ends.append(place(cx, y, cz, yaw) @ place(u, -0.19, depth - over * 0.5 - 0.06) @ tkit.rot('x', -pitch))
        m.add(soffit, scatter(geo(block(-0.06, 0.06, -0.07, 0.07, -over * 0.55, over * 0.5, bevel=0.01)), ends), layer)
    return y + top


def roof_slate(m, x0, x1, z0, z1, y, pitch=52.0, style='gable_x', over=0.35, layer='night', seed=0, gable='stone-infill', timber=True):
    """After hours' roof: slates in courses, each its own width and a shade off its neighbours, a
    ridge roll with a crest, bargeboards and a framed gable. Gives the ridge's height."""
    w, d = x1 - x0, z1 - z0
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    r = tkit.rng(('slate', seed))
    expo = 1.2 if web() else 0.36
    L = expo * 2.1
    bm = bmesh.new()
    pts = [(-0.5, 0.04, 0), (0.5, 0.04, 0), (0.5, 0.065, 0), (-0.5, 0.065, 0), (-0.5, 0.0, L), (0.5, 0.0, L), (0.5, 0.02, L), (-0.5, 0.02, L)]
    vs = [bm.verts.new(p) for p in pts]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)):
        bm.faces.new([vs[i] for i in f])
    slate = geo(bm)
    mats = []
    top = 0.0
    for yaw, half, depth, poly in _planes(w, d, over, pitch, style):
        P = _plane_matrix(yaw, half, depth, pitch, cx, y, cz)
        vmax = max(p[1] for p in poly)
        top = max(top, vmax * math.sin(pitch * RAD))
        nrow = int(math.ceil(vmax / expo))
        for j in range(nrow):
            v = j * expo - 0.06
            u = -0.2 * r.random() - (0.25 if j % 2 else 0)
            while u < 2 * half:
                sw = (3.2 if web() else 0.46) * (0.8 + 0.5 * r.random())
                uc = u + sw / 2
                if _inside(poly, min(max(uc, 0.2), 2 * half - 0.2), v + expo * 0.6, 0.0 if style == 'hip' else -0.3):
                    a, b = max(u, -0.04), min(u + sw, 2 * half + 0.04)
                    mats.append(P @ place((a + b) / 2, 0.006 * r.random(), v + 0.03 * (r.random() - 0.5), 0, (b - a - 0.012, 1, 1)))
                u += sw
    m.add('stone-slate', scatter(slate, mats), layer)
    _roof_body(m, w, d, cx, y, cz, over, pitch, style, layer, 'stone-slate', 'stone-timber-dark')
    _ridges(m, w, d, cx, y, cz, over, pitch, style, layer, 'stone-iron', radius=0.09, step=0.0)
    # Gables: the wall up into the roof, framed, with bargeboards on the verges.
    a, b = w / 2, d / 2
    ends = ()
    if style == 'gable_x':
        ends = ((90, b, a), (270, b, a))
    elif style == 'gable_z':
        ends = ((0, a, b), (180, a, b))
    for yaw, half, depth in ends:
        G = place(cx, y, cz, yaw)
        hh = (half + over) * math.tan(pitch * RAD)
        tri = prism([(-half, 0), (half, 0), (0, half * math.tan(pitch * RAD))], depth - 0.3, depth, 'z')
        m.add(gable, geo(tri).xf(G), layer)
        if timber:
            tp = [block(-0.09, 0.09, 0, half * math.tan(pitch * RAD) - 0.1, depth - 0.02, depth + 0.05, bevel=0.01)]
            for s in (-1, 1):
                for frac in (0.5,):
                    x = s * half * frac
                    tp.append(block(x - 0.08, x + 0.08, 0, (half - abs(x)) * math.tan(pitch * RAD) - 0.1, depth - 0.02, depth + 0.05, bevel=0.01))
                brace = block(-0.07, 0.07, 0, half * 0.62, depth - 0.02, depth + 0.045, bevel=0.01)
                turn(brace, 'z', s * 38, (0, 0, 0))                      # leaning in: leaning out, it came through the slates
                move(brace, s * half * 0.5, 0.1, 0)
                tp.append(brace)
            tp.append(block(-half * 0.5, half * 0.5, half * math.tan(pitch * RAD) * 0.5 - 0.08, half * math.tan(pitch * RAD) * 0.5 + 0.08, depth - 0.02, depth + 0.05, bevel=0.01))
            m.add('stone-timber', geo(join(*tp)).xf(G), layer)
        for s in (-1, 1):                                           # bargeboards
            L2 = (half + over) / math.cos(pitch * RAD) - 0.02                     # they meet under the ridge; run past it they stood out of the slates as two sticks
            bb = block(0, L2, -0.14, 0.14, depth + over - 0.07, depth + over, bevel=0.012)
            turn(bb, 'z', pitch, (0, 0, 0))
            move(bb, -(half + over), -0.06, 0)
            if s > 0:
                tkit.mirror(bb, 'x')
            m.add('stone-timber-dark', geo(bb).xf(G), layer)
        fin = tkit.cone(0.07, 0.7, (0, hh - 0.1, depth + over - 0.03), 6)
        m.add('stone-timber-dark', geo(fin).xf(G), layer)
    return y + top


def _roof_body(m, w, d, cx, y, cz, over, pitch, style, layer, mat, soffit):
    """The solid under the covering, so no light comes through between tiles, and the boarded soffit."""
    a, b = w / 2 + over, d / 2 + over
    t = math.tan(pitch * RAD)
    drop = 0.05
    if style == 'hip':
        if a >= b:
            ridge = [(-(a - b), b * t, 0), ((a - b), b * t, 0)]
        else:
            ridge = [(0, a * t, -(b - a)), (0, a * t, (b - a))]
        bm = bmesh.new()
        base = [bm.verts.new(p) for p in ((-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b))]
        r0, r1 = bm.verts.new(ridge[0]), bm.verts.new(ridge[1])
        bm.faces.new(base)
        if a >= b:
            bm.faces.new((base[3], base[2], r1, r0))
            bm.faces.new((base[1], base[0], r0, r1))
            bm.faces.new((base[0], base[3], r0))
            bm.faces.new((base[2], base[1], r1))
        else:
            bm.faces.new((base[0], base[3], r1, r0))
            bm.faces.new((base[2], base[1], r0, r1))
            bm.faces.new((base[1], base[0], r0))
            bm.faces.new((base[3], base[2], r1))
        body = bm
    elif style == 'gable_x':                                          # stopped short of the gable walls, which close the ends
        body = prism([(-b, 0), (b, 0), (0, b * t)], -a + over + 0.45, a - over - 0.45, 'x')
    elif style == 'gable_z':
        body = prism([(-a, 0), (a, 0), (0, a * t)], -b + over + 0.45, b - over - 0.45, 'z')
    else:
        body = prism([(-b, 2 * b * t), (b, 0), (-b, 0)], -a, a, 'x')
    body = geo(move(body, cx, y - drop, cz))
    m.add(soffit, body, layer)
    if SKIN and style in ('gable_x', 'gable_z', 'lean'):               # boards under the covering out to its ends: past the gable wall it was seen through from below
        e, half = 0.09, a if style == 'gable_z' else b
        line = [(-half, 0), (0, half * t), (half, 0), (half, -e), (0, half * t - e), (-half, -e)] if style != 'lean' else [(-half, 2 * half * t), (half, 0), (half, -e), (-half, 2 * half * t - e)]
        run = (-b + 0.05, b - 0.05, 'z') if style == 'gable_z' else (-a + 0.05, a - 0.05, 'x')
        m.add(soffit, move(prism(line, *run), cx, y + 0.02, cz), layer)
    if SKIN:                                                          # the slopes in the covering's own paint, just under it: what is left of a roof seen from afar
        m.add(mat, _slopes(body).at(0, 0.03, 0), layer)


def _slopes(g):
    """A roof's faces that look up."""
    L, C, i = [], [], 0
    for c in g.C:
        idx = g.L[i:i + c]
        i += c
        n = np.cross(g.V[idx[1]] - g.V[idx[0]], g.V[idx[2]] - g.V[idx[0]])
        if n[1] > 0.3 * np.linalg.norm(n):
            L.extend(idx)
            C.append(c)
    return tkit.Geo(g.V, np.array(L, dtype=g.L.dtype), np.array(C, dtype=g.C.dtype))


def _ridges(m, w, d, cx, y, cz, over, pitch, style, layer, mat, radius=0.13, step=0.6):
    """Cover tiles along the ridge and down the hips (step > 0: one tile a step; else one roll)."""
    a, b = w / 2 + over, d / 2 + over
    t = math.tan(pitch * RAD)
    lines = []
    if style == 'hip':
        if a >= b:
            r0, r1 = (-(a - b), b * t, 0), ((a - b), b * t, 0)
            lines = [(r0, r1), ((-a, 0, b), r0), ((-a, 0, -b), r0), ((a, 0, b), r1), ((a, 0, -b), r1)]
        else:
            r0, r1 = (0, a * t, -(b - a)), (0, a * t, (b - a))
            lines = [(r0, r1), ((-a, 0, -b), r0), ((a, 0, -b), r0), ((-a, 0, b), r1), ((a, 0, b), r1)]
    elif style == 'gable_x':
        lines = [((-a, b * t, 0), (a, b * t, 0))]
    elif style == 'gable_z':
        lines = [((0, a * t, -b), (0, a * t, b))]
    for p0, p1 in lines:
        P0 = np.array(p0) + (cx, y + 0.07, cz)
        P1 = np.array(p1) + (cx, y + 0.07, cz)
        L = float(np.linalg.norm(P1 - P0))
        if L < 0.05:
            continue
        if step > 0 and not web():
            n = max(1, int(L / step))
            for k in range(n):
                q0 = P0 + (P1 - P0) * (k / n)
                q1 = P0 + (P1 - P0) * ((k + 1.12) / n)
                m.add(mat, tube([q0, q1], [radius, radius * 0.82], 7), layer)
        else:
            m.add(mat, tube([P0, P1], radius, 6), layer)


def dormer(m, x, z, y, yaw, w=1.3, h=1.3, layer='night', lit=True, seed=0):
    """A gabled dormer standing on a slate roof, a casement in its face."""
    D = place(x, y, z, yaw)
    depth = 1.9
    walls = join(block(-w / 2, w / 2, 0, h, -depth, 0, bevel=0))
    m.add('stone-infill', geo(walls).xf(D), layer)
    fr = [block(-w / 2 - 0.05, -w / 2 + 0.1, 0, h, -0.02, 0.05, bevel=0.01), block(w / 2 - 0.1, w / 2 + 0.05, 0, h, -0.02, 0.05, bevel=0.01),
          block(-w / 2 - 0.05, w / 2 + 0.05, h - 0.1, h + 0.04, -0.02, 0.05, bevel=0.01), block(-w / 2 - 0.05, w / 2 + 0.05, -0.04, 0.1, -0.02, 0.06, bevel=0.01)]
    m.add('stone-timber', geo(join(*fr)).xf(D), layer)
    sub = tkit.Model('d')
    window_casement(sub, place(0, 0, 0.06), {'u': 0, 'w': w - 0.42, 'y0': 0.24, 'y1': h - 0.2}, layer=layer, seed=seed, lit=lit)
    roof_slate(sub, -w / 2, w / 2, -depth, 0.12, h, pitch=48, style='gable_z', over=0.16, layer=layer, seed=('d', seed), timber=False)
    m.take(sub, D)
    return m


def chimney(m, x, z, y0, y1, layer='night', w=0.7, smoke=False, mat='stone-brick'):
    """A brick stack with an oversailing cap and two pots."""
    parts = [block(x - w / 2, x + w / 2, y0, y1, z - w / 2, z + w / 2, bevel=0.015),
             block(x - w / 2 - 0.07, x + w / 2 + 0.07, y1 - 0.26, y1 - 0.12, z - w / 2 - 0.07, z + w / 2 + 0.07, bevel=0.02),
             block(x - w / 2 - 0.12, x + w / 2 + 0.12, y1 - 0.12, y1, z - w / 2 - 0.12, z + w / 2 + 0.12, bevel=0.02)]
    m.add(mat, join(*parts), layer)
    for s in (-1, 1):
        m.add('stone-clay', move(lathe([(0, 0), (0.11, 0), (0.09, 0.3), (0.12, 0.34), (0.12, 0.4), (0.07, 0.4), (0.07, 0.05), (0, 0.05)], 10), x + s * w * 0.2, y1, z), layer)


def timber_frame(m, M, length, y0, y1, posts, rails=(), braces=(), layer='night', u0=0.0, proud=0.05, t=0.2):
    """Framing on a wall face: posts at the given u, rails at the given y, braces as
    (u0, y0, u1, y1). A sole plate and a wall plate close it."""
    parts = [block(u0 - 0.02, u0 + length + 0.02, y0, y0 + t * 1.2, -0.04, proud + 0.02, bevel=0.015),
             block(u0 - 0.02, u0 + length + 0.02, y1 - t, y1, -0.04, proud + 0.02, bevel=0.015)]
    for u in posts:
        parts.append(block(u - t / 2, u + t / 2, y0, y1, -0.04, proud, bevel=0.015))
    for yy, a, b in rails:
        parts.append(block(a, b, yy - t * 0.4, yy + t * 0.4, -0.04, proud - 0.005, bevel=0.012))
    for a, ya, b, yb in braces:
        L = math.hypot(b - a, yb - ya)
        br = block(0, L, -t * 0.36, t * 0.36, -0.04, proud - 0.012, bevel=0.012)
        turn(br, 'z', math.degrees(math.atan2(yb - ya, b - a)), (0, 0, 0))
        move(br, a, ya, 0)
        parts.append(br)
    m.add('stone-timber', geo(join(*parts)).xf(M), layer)


def jetty(m, M, length, y, out, layer='night', u0=0.0, spacing=0.62):
    """What carries an overhanging storey: joist ends in a row and a moulded bressummer on them."""
    n = max(2, int(length / spacing))
    ends = [place(u0 + 0.2 + (length - 0.4) * i / n, y - 0.2, 0) for i in range(n + 1)]
    proto = geo(prism([(0, 0), (out + 0.02, 0), (out + 0.02, 0.08), (out - 0.06, 0.2), (0, 0.2)], -0.07, 0.07, 'x', 0.01))
    m.add('stone-timber-dark', scatter(proto, ends).xf(M), layer)
    m.add('stone-timber', geo(block(u0 - 0.03, u0 + length + 0.03, y, y + 0.24, out - 0.2, out + 0.06, bevel=0.03)).xf(M), layer)


def bracket_lantern(m, M, u, y, layer='night', out=0.7, watts=26.0, lit=True):
    """An iron bracket with a scroll, and a four-sided lantern hung from it."""
    reach = out - 0.16
    plate = block(u - 0.045, u + 0.045, y - 0.56, y + 0.1, -0.01, 0.028, bevel=0.008)
    arm = block(u - 0.018, u + 0.018, y - 0.02, y + 0.02, 0.0, out + 0.02, bevel=0.005)
    strut = tube([(u, y - 0.5 + 0.49 * (1 - math.cos(a)), 0.02 + reach * math.sin(a)) for a in [math.pi / 2 * k / 7 for k in range(8)]], 0.017, 6)
    curl = tube([(u, y - 0.135 + (0.112 - 0.011 * k) * math.cos(0.62 * k), 0.142 + (0.112 - 0.011 * k) * math.sin(0.62 * k)) for k in range(9)], 0.011, 5)   # from the arm's underside round to the plate and in
    tip = tube([(u, y + 0.01, out), (u, y + 0.07, out + 0.02), (u, y + 0.085, out - 0.03), (u, y + 0.05, out - 0.05)], 0.011, 5)
    hook = tube([(u, y, out - 0.05), (u, y - 0.17, out - 0.05)], 0.011, 5)
    m.add('stone-iron', geo(join(plate, arm, strut, curl, tip, hook)).xf(M), layer)
    lantern(m, M @ place(u, y - 0.16, out - 0.05), layer, watts, lit=lit)


def lantern(m, M, layer='night', watts=26.0, lit=True, size=1.0):
    """A lantern hanging from the origin: cap, four glazed sides in an iron cage, a finial below."""
    s = size
    cage = [tkit.cone(0.17 * s, 0.14 * s, (0, -0.16 * s, 0), 4), box(0.3 * s, 0.03 * s, 0.3 * s, (0, -0.17 * s, 0), bevel=0.004),
            box(0.26 * s, 0.03 * s, 0.26 * s, (0, -0.48 * s, 0), bevel=0.004), tkit.cone(0.05 * s, -0.09 * s, (0, -0.49 * s, 0), 4)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            cage.append(block(sx * 0.12 * s - 0.012, sx * 0.12 * s + 0.012, -0.48 * s, -0.17 * s, sz * 0.12 * s - 0.012, sz * 0.12 * s + 0.012, bevel=0))
    cg = join(*cage)
    turn(cg, 'y', 45)
    m.add('stone-iron', geo(cg).xf(M), layer)
    glass = box(0.21 * s, 0.28 * s, 0.21 * s, (0, -0.325 * s, 0), bevel=0.01)
    turn(glass, 'y', 45)
    m.add('lit-lamp' if lit else 'stone-cloth-cream', geo(glass).xf(M), layer)
    if lit and watts:
        p = M @ np.array([0, -0.33 * s, 0, 1.0])
        m.light(p[:3], 'lit-lamp', watts, 0.1 * s, layer)


def awning(m, M, u, w, y, out=2.2, drop=0.75, layer='day', mat='stone-cloth-violet', poles=True, seed=0, scallop=True):
    """A cloth awning over a shop: a sagging sheet from the wall to a rail on two poles, a
    scalloped valance along its front edge."""
    r = tkit.rng(('aw', seed))
    nx, nz = (2, 2) if web() else (8, 6)
    bm = bmesh.new()
    grid = []
    for i in range(nx + 1):
        row = []
        for k in range(nz + 1):
            fu, fz = i / nx, k / nz
            sag = 0.16 * math.sin(math.pi * fz) * (0.7 + 0.3 * math.sin(math.pi * fu)) + 0.03 * math.sin(fu * 7 + r.random())
            row.append(bm.verts.new((u - w / 2 + w * fu, y - drop * fz - sag, out * fz)))
        grid.append(row)
    for i in range(nx):
        for k in range(nz):
            bm.faces.new((grid[i][k], grid[i + 1][k], grid[i + 1][k + 1], grid[i][k + 1]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.018)
    m.add(mat, geo(bm).xf(M), layer)
    if scallop:
        n = 5 if web() else int(w / 0.3)
        val = []
        for i in range(n):
            a = u - w / 2 + w * i / n
            b = a + w / n
            val.append(prism([(a + 0.008, 0), (b - 0.008, 0), (b - 0.008, -0.16), ((a + b) / 2, -0.27), (a + 0.008, -0.16)], out - 0.012, out + 0.012, 'z'))
        v = join(*val)
        move(v, 0, y - drop + 0.02, 0)
        m.add(mat, geo(v).xf(M), layer)
    if poles:
        ps = [tube([(u + s * (w / 2 - 0.08), 0, out - 0.03), (u + s * (w / 2 - 0.08), y - drop + 0.03, out - 0.03)], 0.035, 7) for s in (-1, 1)]
        ps.append(tube([(u - w / 2, y - drop + 0.02, out - 0.03), (u + w / 2, y - drop + 0.02, out - 0.03)], 0.028, 6))
        ps += [cylinder(0.09, 0.14, (u + s * (w / 2 - 0.08), 0.07, out - 0.03), 8) for s in (-1, 1)]
        m.add('stone-timber', geo(join(*ps)).xf(M), layer)
        m.add('stone-rope', geo(join(*[tube([(u + s * (w / 2 - 0.08), y - drop + 0.04, out - 0.03), (u + s * (w / 2 + 0.5), y + 0.05, 0.02)], 0.008, 4) for s in (-1, 1)])).xf(M), layer)


def cornice(m, x0, x1, z0, z1, y, layer='day', mat='stone-travertine', size=1.0, modillions=True):
    """A classical cornice round a building: bed mould, modillion blocks, corona and cyma."""
    s = size
    prof = [(0, 0), (0.06 * s, 0), (0.06 * s, 0.07 * s), (0.11 * s, 0.11 * s), (0.11 * s, 0.2 * s), (0.34 * s, 0.2 * s), (0.34 * s, 0.31 * s), (0.4 * s, 0.37 * s), (0.44 * s, 0.37 * s), (0.44 * s, 0.42 * s), (0, 0.42 * s)]
    prof = [(o, y + h) for o, h in prof]
    m.add(mat, tkit.ring_moulding(prof, x0, x1, z0, z1), layer)
    if modillions and not web():
        proto = geo(block(-0.07 * s, 0.07 * s, 0.1 * s, 0.2 * s, 0, 0.3 * s, bevel=0))
        mats = []
        for yaw, half, depth in ((0, (x1 - x0) / 2, (z1 - z0) / 2), (180, (x1 - x0) / 2, (z1 - z0) / 2), (90, (z1 - z0) / 2, (x1 - x0) / 2), (270, (z1 - z0) / 2, (x1 - x0) / 2)):
            n = max(2, int(2 * half / (0.42 * s)))
            for i in range(n + 1):
                mats.append(place((x0 + x1) / 2, y, (z0 + z1) / 2, yaw) @ place(-half + 2 * half * i / n, 0, depth + 0.02))
        m.add(mat, scatter(proto, mats), layer)


def string_course(m, x0, x1, z0, z1, y, layer='shell', mat='stone-travertine', size=1.0):
    s = size
    prof = [(0, y), (0.05 * s, y), (0.09 * s, y + 0.05 * s), (0.09 * s, y + 0.15 * s), (0.05 * s, y + 0.2 * s), (0, y + 0.2 * s)]
    m.add(mat, tkit.ring_moulding(prof, x0, x1, z0, z1), layer)


def plinth(m, x0, x1, z0, z1, h=0.4, layer='shell', mat='stone-travertine'):
    prof = [(0, -0.05), (0.1, -0.05), (0.1, h - 0.08), (0.06, h), (0, h)]
    m.add(mat, tkit.ring_moulding(prof, x0, x1, z0, z1), layer)
