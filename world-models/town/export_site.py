# What the site loads: blender --background --python export_site.py -- [--district ID] [--out DIR]
#
# The town from the generators beside this file, a district at a time, three files each:
#   <id>-shell.glb            what never changes, in the site's frame (the room's: its floor is y = 0)
#   <id>-day.glb, <id>-night.glb   a register's dressing, its lamps and its occupants
# The forecourt (no --district) is town-shell, town-day and town-night: what a visitor fetches first. The rest, south, east and
# west, come after it. What is whose: region() below; what a district adds to the plan: districts/<id>.py. In the forecourt's
# files a group until-<id> is what stands for a district until its own files are in: its earth, and its trees.
# Everything is at the boards' level of detail: at the web's a roof is planks and a bush a lump. What nobody
# can see of a tile, a slate or a slab (its underside, its buried end) is left out.
#
# --quick bakes the shade from a few rays: rough, for a first look.
# --layers shell,day writes only those (the three are independent: run them side by side).
# --cast makes only the figures (forecourt.py) again and puts them into the day's and the night's files as they stand:
# what else is in a file is left byte for byte as it was, and the figures are the ones a whole build writes. With --district id
# it is that district's files. --only name,name makes these figures alone and keeps the others too.
# In each file:
#   node <group>              the geometry made once, one primitive a material; group is what is drawn together
#   node part-<key>           a piece that is laid more than once, about its own foot, one mesh
#                             a tree's leaves are a part of their own, extras { sown }: see flora.py Leafage
#   node lay-<n>              where: a POINTS primitive, one point an instance. POSITION is where it stands,
#                             _X, _Y and _Z are its matrix's columns; extras says { part, group }
#   node fig-<id>             one of the cast, every vertex in its bone's bind frame; extras has the bones, the pose
#                             and where it stands. Its primitives' extras say how each is painted: { ramp, finish }
#   the scene's extras        { lamps, planes }
# STEPS: an index list is stored as the steps from each number to the next, zigzag (0, -1, 1, -2 ... as 0, 1, 2,
# 3 ...), modulo 65536. It is what gzip packs best, a third of the plain list; src/world/village/batch.js
# (unstep) turns it back. A figure's vertices are stored the same way, each as its steps from the one before, in units of its
# primitive's grain (its normals in units of twist); src/world/village/figures.js (unpack) turns those back. What stands still is stored so too, and
# every list of it column by column, byte by byte (planes()); unstep turns that back as well, where the scene's extras say planes. Another viewer shows these files as scrambled triangles.
# COLOR_0 is four bytes: the crevice shade, how much of the sky the spot sees, the piece's own tone
# (128 is none; for a figure its place on its ramp of colours), and for a figure the bone, for timber which way its grain runs (64 x, 128 y, 192 z). Positions are 16 bit, normals 8 (KHR_mesh_quantization).
import hashlib
import json
import math
import os
import pickle
import struct
import sys
import time

os.environ['TOWN_LOD'] = 'board'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh                                                 # noqa: E402
import bpy                                                   # noqa: E402
import numpy as np                                           # noqa: E402
from mathutils import Matrix, Vector                         # noqa: E402
from mathutils.bvhtree import BVHTree                        # noqa: E402

import cast_place                                            # noqa: E402
import civic                                                 # noqa: E402
import detail                                                # noqa: E402
import districts                                             # noqa: E402
import flora                                                 # noqa: E402
import forecourt                                             # noqa: E402
import layout                                                # noqa: E402
import parts as parts_                                       # noqa: E402
import people                                                # noqa: E402
import props                                                 # noqa: E402
import roost                                                 # noqa: E402
import sculpt                                                # noqa: E402
import tkit                                                  # noqa: E402
from interiors import hollow                                 # noqa: E402

GROUND = -0.45                                               # the town's ground in the site's frame
WALLS = ('stone-plaster', 'stone-plaster-ochre', 'stone-plaster-rose', 'stone-dado', 'stone-infill')
SKIP = ('wall', 'gate', 'aqueduct', 'hills', 'odeon', 'fold', 'garden', 'dovecote', 'domus', 'insula-w', 'insula-e', 'house-se', 'cart')
# Where the site needs the plan to differ from layout.py. The ring round the fountain was laid under its
# steps; two benches stood on the line, across the way from the door; one cluster of jars stood in the
# forge's hearth. A second cart is drawn up beside the street's mouth, and a pair of cypresses stands either side of each
# path that leaves a north corner.
civic.RING = (0.0, 55.0, 5.4)
BACK = 14.0                                                  # north of this the Workshop is lit by the west's shadow map, not the forecourt's
SOUTH = 91.0                                                 # where the forecourt's part of the street hands over to the south's
STREET = {k: v for k, v in civic.BRANCHES.items() if v[0][1] >= 90}
civic.TRUNK = [(0, 32.3), (0, 49.6)], [(0, 60.4), (0, SOUTH)]
civic.BRANCHES = {k: v for k, v in civic.BRANCHES.items() if v[0][1] < 90}
BESIDE = [('cart', 3.3, 83.7, 0, 1.0)] + [('cypress', sx * 28.4, z, 40 * z, 0.62) for sx in (-1, 1) for z in (32.2, 36.3)]
parts_.SKIN = True


def left_out(name, x, z):
    return (name == 'bench' and abs(x) < 1.0) or (name == 'amphorae-9')
GROUPS = {'rotunda': 'porch', 'fountain': 'middle', 'line': 'line', 'ground': 'ground', 'row-west': 'west', 'smithy': 'east', 'counting': 'east', 'bakery': 'east', 'schola': 'south', 'schola-porch': 'south', 'shrine': 'south'}
STILL = ('eagle', 'great-dragon', 'hoard-drake')  # of the cast, those that stand as the boards pose them
GRAIN = 0.0008                                    # metres
SLEEK = ('sleek', 'gloss', 'dusted', 'curled')    # the dachshunds' coats: smooth and close, so what is under them leans by nothing
SOFT = ('weave', 'fur', 'longfur', 'hair', 'hide', 'coat', *SLEEK)
NEAR, FAR = 0.6, 40.0
R_NEAR, R_FAR = 10, 14


def group_of(name, M):
    x, z = M[0, 3], M[2, 3]
    return GROUPS.get(name) or ('porch' if z < 33 else 'south' if z > 78 else 'west' if x < 0 else 'east')


# -- what is taken

def bounds(g):
    return g.V.min(axis=0), g.V.max(axis=0)


def diced(g, size):
    bm = tkit.to_bm(g)
    tkit.dice(bm, size)
    return tkit.geo(bm)


def rotunda_for_site(model):
    """The Workshop less its inside: the real room stands there. The door's reveal starts where the
    room's own ends (z 15.77)."""
    out = {}
    for (lay, mat), geos in model.parts.items():
        for g in geos:
            lo, hi = bounds(g)
            r = float(np.hypot(g.V[:, 0], g.V[:, 2]).max())
            if mat == 'stone-tufa' or (mat == 'stone-paving' and r < 13.5 and hi[0] > 12.0):
                continue
            if mat == 'stone-travertine' and hi[1] > 17.0 and r < 14.5:                         # the dome's inner face
                continue
            if mat == 'stone-marble' and r < 13.2 and lo[1] > 9.0 and hi[1] < 10.5:             # the inner cornice
                continue
            if mat == 'stone-paving' and lo[2] < 12.5:
                g = tkit.geo(tkit.block(lo[0], hi[0], lo[1], hi[1], 15.77, hi[2], bevel=0))
            elif mat == 'stone-travertine' and abs(lo[2] - 12.0) < 1e-3 and abs(hi[2] - 19.0) < 1e-3:
                x0, x1, y0 = lo[0], hi[0], lo[1]
                back = [x0 if x0 < 2.0 and x0 != 2.5 else x0 + 0.08, x1 if x1 > -2.0 and x1 != -2.5 else x1 - 0.08]
                if y0 > 1.0:                                                                    # over the door
                    back, y0b = [x0, x1], y0 + 0.08
                else:
                    y0b = y0
                # Only its outer ends reach back past the drum's curve. Between them it would stand in the real room,
                # beside the door and in the slit windows.
                out.setdefault((lay, 'stone-ashlar'), []).append(tkit.geo(tkit.block(back[0], back[1], y0b, hi[1], 14.9, 15.77, bevel=0)))
                if y0 <= 1.0:
                    ends = (back[0], -8.6) if x1 < 0 else (8.6, back[1])
                    out[(lay, 'stone-ashlar')].append(tkit.geo(tkit.block(*ends, y0b, hi[1], 12.0, 14.9, bevel=0)))
                g = tkit.geo(tkit.block(x0, x1, y0, hi[1], 15.77, 19.0, bevel=0))
            if not isinstance(g, tkit.Scattered) and g.tris < 400 and (hi - lo).max() > 3.0 and mat in ('stone-travertine', 'stone-marble'):
                g = diced(g, 1.6)
            r = float(np.hypot(g.V[:, 0], g.V[:, 2]).max())
            if mat == 'stone-travertine' and hi[1] <= civic.DRUM_H + 0.01 and abs(r - civic.DRUM_R) < 0.05:   # the drum's wall is brick under stucco; the other plain faces are cut stone
                out.setdefault((lay, 'stone-drum'), []).append(outer_faces(g, civic.DRUM_R - 0.3))
                continue
            out.setdefault((lay, 'stone-ashlar' if mat == 'stone-travertine' else mat), []).append(g)
    model.parts = out


def outer_faces(g, r):
    """A ring of wall less its inner face: the real room's stands there."""
    L, Cn, i = [], [], 0
    for c in g.C:
        idx = g.L[i:i + c]
        i += c
        if np.hypot(*g.V[idx].mean(axis=0)[[0, 2]]) > r:
            L.extend(idx)
            Cn.append(c)
    return tkit.Geo(g.V, np.array(L, dtype=g.L.dtype), np.array(Cn, dtype=g.C.dtype))


def top_faces(g):
    """A slab's upper side and its bevels: nobody sees the rest."""
    L, Cn, i = [], [], 0
    for c in g.C:
        idx = g.L[i:i + c]
        i += c
        n = np.cross(g.V[idx[1]] - g.V[idx[0]], g.V[idx[2]] - g.V[idx[0]])
        if n[1] > 0.05 * np.linalg.norm(n):
            L.extend(idx)
            Cn.append(c)
    used = np.unique(np.array(L, dtype=np.int64))
    at = np.zeros(len(g.V), dtype=np.int64)
    at[used] = np.arange(len(used))
    return tkit.Geo(g.V[used], at[np.array(L, dtype=np.int64)], np.array(Cn, dtype=g.C.dtype))


def showing(g):
    """A tile or a slate as the street sees it: its face and the edge its course ends in."""
    L, Cn, i = [], [], 0
    for c in g.C:
        idx = g.L[i:i + c]
        i += c
        n = np.cross(g.V[idx[1]] - g.V[idx[0]], g.V[idx[2]] - g.V[idx[0]])
        n = n / (np.linalg.norm(n) or 1.0)
        if n[1] > 0.02 or abs(n[2]) > 0.9 and g.V[idx].mean(axis=0)[2] < g.V.mean(axis=0)[2] + 1e-6 or abs(n[2]) > 0.9 and g.V[idx].mean(axis=0)[1] > g.V.mean(axis=0)[1]:
            L.extend(idx)
            Cn.append(c)
    return tkit.Geo(g.V, np.array(L, dtype=g.L.dtype), np.array(Cn, dtype=g.C.dtype))


def fountain_for_site(model):
    """Each bowl's water a little smaller: its rim came out through the bowl."""
    for g in model.parts[('shell', 'lit-water')]:
        lo, hi = bounds(g)
        if lo[1] > 2.8 and hi[1] < 4.4 and hi[1] - lo[1] < 0.2:
            g.V[:, 0] *= 0.93
            g.V[:, 2] *= 0.93


def one(grow, made={}):
    """One young tree of a kind, turned and sized where it stands: three would cost a visitor 100 kB."""
    return lambda h, seed=0, **k: grow(h, seed, **k) if k else made.setdefault(grow, None) or made.update({grow: grow(h, seed)}) or made[grow]


for _kind in ('stone_pine', 'cypress', 'olive'):
    setattr(flora, _kind, one(getattr(flora, _kind)))


def in_ground(M):
    return abs(M[0, 3]) <= 38.0 and M[2, 3] <= SOUTH


def halves(g, M, z):
    """A Geo's faces north of a line, and those south of it."""
    out = []
    starts = np.concatenate([[0], np.cumsum(g.C)[:-1]])
    mid = np.array([(g.V[g.L[a:a + c]].mean(axis=0) @ M[:3, :3].T + M[:3, 3])[2] for a, c in zip(starts, g.C)])
    for side in (mid < z, mid >= z):
        if side.any():
            out.append(tkit.Geo(g.V, np.concatenate([g.L[a:a + c] for a, c, s in zip(starts, g.C, side) if s]), g.C[side]))
    return out


def bare(x, z):
    """Where detail.py's grass, scrub and stones, sown before the town was opened, would come up through something of a district's."""
    return math.hypot(x - 46.5, z - 14.0) < 10.2 and x > 38.0 or abs(math.hypot(x + 47.0, z - 14.0) - 8.6) < 1.1 or abs(x + 47.0) < 3.4 and abs(z - 2.5) < 2.9 or x < -62.0 or abs(x + 49.0) < 1.6 and abs(z - 10.5) < 1.0 or x > 56.6


def in_core(x, z):
    """The forecourt's own ground."""
    return abs(x) < 27.5 and 13.0 < z < SOUTH


def region(name, x, z):
    """Which district a piece of the plan is in, by its name or by where it stands."""
    if name in ('wall', 'wall-stair'):
        return 'west' if z < -30 or x < 0 else 'east'
    if name in ('aqueduct', 'arch-walls', 'odeon'):
        return 'east'
    if in_core(x, z):
        return 'forecourt'
    return 'east' if x >= 27.5 else 'west' if x <= -27.5 or z < 50 else 'south'


EARTH = {'forecourt': [(-27.5, 27.5, 13.0, SOUTH)], 'south': [(-27.5, 27.5, SOUTH, 153.0)], 'east': [(27.5, 59.0, -34.0, 153.0)], 'west': [(-63.0, -27.5, -34.0, 153.0), (-27.5, 27.5, -34.0, 13.0)]}


def earth(which, step):
    """A district's open ground, its cells step metres."""
    return [top_faces(tkit.geo(tkit.dice(tkit.block(x0, x1, -0.4, -0.03, z0, z1, bevel=0), step))) for x0, x1, z0, z1 in EARTH[which]]


def swells(of):
    """The open ground's swells (detail.py, relief()) as pieces of its floor. of(district): the group they go in, or None."""
    out = []
    for g, mats in detail.relief():
        for T in mats:
            x, z = T[0, 3], T[2, 3]
            grp = None if bare(x, z) else of(region('', x, z))
            if grp:
                out.append(('ground', grp, 'shell', 'stone-earth', g, tkit.shift(0, GROUND, 0) @ T, True))
    return out


CUT = ('stone-frond', 'stone-sprig', 'stone-needle', 'stone-blade', 'stone-crown', 'lit-blaze', 'lit-fall', 'lit-spray', 'lit-splash')       # cards the shader cuts a shape out of: always laid, so each knows itself



def unseen(name, g, T):
    """Behind a house's ridge, away from its ends: nobody in the piazza can see it."""
    grp = GROUPS.get(name)
    if grp not in ('west', 'east') and name != 'schola':
        return False
    V = g.V @ T[:3, :3].T + T[:3, 3]
    lo, hi = V.min(axis=0), V.max(axis=0)
    if name == 'schola':
        return lo[2] > 88.4 and hi[0] < -7.6
    if grp == 'west':
        return hi[0] < -33.4 and lo[2] > 39.4 and hi[2] < 73.2
    return lo[0] > 33.4 and lo[2] > 38.8 and hi[2] < 77.6


def over_porch(name, mat, x):
    """The porch's roof behind its eaves' two courses: it rises behind the pediment and the entablature, and from no spot of the ground is any of it seen."""
    return name == 'rotunda' and mat == 'stone-tile' and abs(x) < 11.2


def gather():
    """[(name, group, layer, material, Geo, 4x4)]: every piece, scattered ones once an instance."""
    pieces, lamps = [], []

    def take(model, M, only, beside=False):
        name = model.name
        M = tkit.shift(0, GROUND, 0) @ np.array(M)
        grp = group_of(name, M)
        if name.startswith(('pine', 'cypress', 'olive')) and not beside and region(name, M[0, 3], M[2, 3]) != 'forecourt':
            grp = 'until-' + region(name, M[0, 3], M[2, 3])
        if name.startswith('amphorae'):
            M = tkit.shift(0, -0.05, 0) @ M                             # their points stood on the paving
        for (lay, mat), geos in model.parts.items():
            if only and lay == 'shell':
                lay = only
            for g in geos:
                if isinstance(g, tkit.Scattered) and len(g.mats) > 1:
                    proto = top_faces(g.proto) if name == 'ground' else showing(g.proto) if mat in ('stone-tile', 'stone-slate') else g.proto
                    for m in g.mats:
                        T = M @ m
                        x, _, z = T[:3, :3] @ foot(proto) + T[:3, 3]
                        own = grp                                       # <group>@<district>: drawn with the forecourt, and lit as that district is once it is in
                        if name == 'rotunda' and z < BACK:
                            own = 'drum@west'
                        elif name == 'detail-green':
                            if bare(x, z):
                                continue
                            own = grp if region('', x, z) in ('forecourt', 'south') else grp + '@' + region('', x, z)
                        if in_ground(T) if name == 'ground' else not (unseen(name, proto, T) or over_porch(name, mat, x)):
                            pieces.append((name, own, lay, mat, proto, T, True))
                elif name == 'rotunda':
                    for part in halves(g, M, BACK):
                        x, _, z = part.V[part.L].mean(axis=0) @ M[:3, :3].T + M[:3, 3]
                        pieces.append((name, 'drum@west' if z < BACK else grp, lay, mat, part, M, False))
                elif name == 'ground':
                    lo, hi = bounds(g)
                    if hi[0] - lo[0] > 100:                          # the open ground: a piece a district
                        for which in EARTH:
                            pieces.extend((name, 'ground' if which == 'forecourt' else 'until-' + which, lay, mat, e, M, False) for e in earth(which, 12.0))
                    elif mat == 'stone-earth' or in_ground(tkit.shift(*((lo + hi) / 2))):
                        pieces.append((name, grp, lay, mat, g if mat == 'stone-earth' else top_faces(g), M, False))
                elif not unseen(name, g, M):
                    pieces.append((name, grp, lay, mat, g, M, False))
        for lay, at, key, watts, _ in model.lights:
            p = M @ np.array([*at, 1.0])
            lamps.append((only or lay, [round(float(v), 2) for v in p[:3]], key, watts, name))

    pieces += swells(lambda d: 'ground' if d == 'forecourt' else 'until-' + d)
    for model, M, only in layout.town():
        if model.name in SKIP or model.name.startswith('line-'):
            continue
        x, z = M[0, 3], M[2, 3]
        tree = model.name.startswith(('pine', 'cypress', 'olive'))
        if model.name not in GROUPS and not (-62 < x < 60 and -10 < z < 100 if tree else abs(x) < 31 and 20 < z < 90) or left_out(model.name, x, z):
            continue
        if model.name == 'rotunda':
            rotunda_for_site(model)
            # Its foot: the drum and the block stood 0.35 m over the ground, which nobody saw from the piazza.
            foot_ring = tkit.lathe([(15.3, -0.6), (16.0, -0.6), (16.0, -0.16), (15.92, -0.08), (15.3, -0.08)], 96)
            at_door = [f for f in foot_ring.faces if abs(f.calc_center_median().x) < 2.6 and f.calc_center_median().z > 0]       # it lay in the doorway's floor
            bmesh.ops.delete(foot_ring, geom=at_door, context='FACES')
            model.add('stone-ashlar', foot_ring)
            for s in (-1, 1):
                model.add('stone-ashlar', tkit.block(min(s * 2.6, s * 11.55), max(s * 2.6, s * 11.55), -0.6, 0.0, 12.0, 19.0, bevel=0))
            tkit.LOD = 'web'                                            # the dome's sheets are seen edge-on from the piazza: the web's lathe under the boards' seams
            plain_dome = [g for g in civic.rotunda().parts[('shell', 'stone-lead')] if not isinstance(g, tkit.Scattered)]
            tkit.LOD = 'board'
            model.parts[('shell', 'stone-lead')] = [g for g in model.parts[('shell', 'stone-lead')] if isinstance(g, tkit.Scattered)] + plain_dome
        elif model.name == 'fountain':
            fountain_for_site(model)
        elif GROUPS.get(model.name) in ('west', 'east', 'south'):
            for key, geos in model.parts.items():
                if key[1] in WALLS:
                    model.parts[key] = [diced(g, 1.5) if g.tris < 300 and not isinstance(g, tkit.Scattered) and np.ptp(g.V, axis=0).max() > 2.4 else g for g in geos]
        take(model, M, only)
    for model, grp in detail.forecourt():
        GROUPS[model.name] = grp
        take(model, np.eye(4), None)
    people = cast_place.cast()
    shut = {'cart': props.cart(), 'cypress': flora.cypress(10, 1)}
    for name, x, z, yaw, scale in BESIDE:
        take(shut[name], tkit.place(x, 0.14 if name == 'cart' else 0, z, yaw, scale), None, True)
    return pieces, lamps, people, take


# -- the other districts

def at_web(fn):
    """A generator at the web's level of detail: courses the shader draws, blocks nobody counts."""
    def made(*a, **k):
        was, tkit.LOD = tkit.LOD, 'web'
        try:
            return fn(*a, **k)
        finally:
            tkit.LOD = was
    return made


def in_a_house(x, z):
    """Inside a house's walls, where layout.py stood some jars and pots."""
    return any(abs(x - cx) < (d if yaw in (90, 270) else w) / 2 and abs(z - cz) < (w if yaw in (90, 270) else d) / 2 for w, d, cx, cz, yaw, *_ in layout.HOUSES.values())


def street_line():
    """The commit graph on down the street, and its nodes there."""
    was = civic.TRUNK, civic.RING, civic.BRANCHES
    civic.TRUNK, civic.RING, civic.BRANCHES = [[(0, SOUTH + 0.17), (0, 151.0)]], None, STREET
    m = civic.graph_line()
    civic.TRUNK, civic.RING, civic.BRANCHES = was
    return m


def gather_district(which):
    """What gather() gives, for a district: its pieces, its lamps, and what else throws shade on it."""
    own = districts.BY_ID[which]
    pieces, lamps, near = [], [], []

    def take(model, M, only, group=None):
        name = model.name
        tree = name.startswith(('pine', 'cypress', 'olive')) and name[-1].isdigit()
        M = tkit.shift(0, GROUND, 0) @ np.array(M)
        if name.startswith('amphorae'):
            M = tkit.shift(0, -0.05, 0) @ M
        here = region(name, M[0, 3], M[2, 3])
        split = group is None and (name in ('wall', 'ground') or name in GROUPS)
        if not split and (own.HOME.get(name) or here) != which and group is None:
            return
        for (lay, mat), geos in model.parts.items():
            if only and lay == 'shell':
                lay = only
            for g in geos:
                many = isinstance(g, tkit.Scattered) and len(g.mats) > 1
                proto = g if not many else top_faces(g.proto) if name == 'ground' else showing(g.proto) if mat in ('stone-tile', 'stone-slate') else g.proto
                if not many and name == 'ground':
                    if np.ptp(g.V[:, 0]) > 100:
                        continue
                    proto = top_faces(g)
                mid = foot(proto) if split else None
                for m in g.mats if many else [np.eye(4)]:
                    T = M @ m
                    grp = group or name
                    if split:
                        at = T[:3, :3] @ mid + T[:3, 3]
                        if name in GROUPS and name != 'ground':                       # the back of a house on the piazza: what gather() left out as unseen from there
                            if BACKS.get(name) != which or not unseen(name, proto, T):
                                continue
                            grp = 'back-' + name
                        elif region(name, at[0], at[2]) != which or name == 'ground' and in_ground(tkit.shift(*at)):
                            continue
                        elif name == 'wall':
                            grp = 'wall-north' if at[2] < -33 else 'wall-west' if at[0] < -62 else 'wall-south'
                    elif tree or name.startswith(('pot-', 'amphorae', 'bench', 'brazier')):
                        grp = group or ('grove-%d' % int((M[2, 3] + 34) // 62) if tree else 'small')
                    pieces.append((name, grp, lay, mat, proto, T, many))
        for lay, at, key, watts, _ in model.lights:
            p = M @ np.array([*at, 1.0])
            if name not in GROUPS:
                lamps.append((only or lay, [round(float(v), 2) for v in p[:3]], key, watts, name))

    def shades(shape, x, z, yaw=0):
        near.append((tkit.geo(shape), tkit.shift(0, GROUND, 0) @ tkit.place(x, 0, z, yaw)))

    for model, M, only in layout.town():
        x, z = M[0, 3], M[2, 3]
        if model.name in ('rotunda', 'hills', 'line', 'fountain') or model.name.startswith(('amphorae', 'pot-')) and in_a_house(x, z) or model.name == 'cart' and which != 'south':
            continue
        if model.name in layout.HOUSES:
            for key, geos in model.parts.items():
                if key[1] in WALLS:
                    model.parts[key] = [diced(g, 1.5) if g.tris < 300 and not isinstance(g, tkit.Scattered) and np.ptp(g.V, axis=0).max() > 2.4 else g for g in geos]
        elif model.name in ('wall', 'aqueduct'):
            for key, geos in model.parts.items():
                model.parts[key] = [diced(g, 5.0) if not isinstance(g, tkit.Scattered) and np.ptp(g.V, axis=0).max() > 20 else g for g in geos]
        take(model, M, only)
    for model, M, only, group in [*own.own(), *roost.own(which)]:
        take(model, M, only, group)
    if which == 'south':
        take(street_line(), np.eye(4), None, 'line')
    for e in earth(which, 5.0):
        pieces.append(('ground', 'ground', 'shell', 'stone-earth', e, tkit.shift(0, GROUND, 0), False))
    pieces += swells(lambda d: 'ground' if d == which else None)
    for name, (w, d, cx, cz, yaw, _, opt) in layout.HOUSES.items():
        if own.HOME.get(name) != which:
            shades(tkit.block(-w / 2, w / 2, 0, 4.4 + 3.1 * opt.get('floors', 1), -d / 2, d / 2, bevel=0), cx, cz, yaw)
    shades(tkit.lathe([(0, 0), (civic.DRUM_R, 0), (civic.DRUM_R, 13.0), (0, 21.0)], 32), 0, 0)
    shades(tkit.block(-11.4, 11.4, 0, 14.0, 11.0, 30.0, bevel=0), 0, 0)
    return pieces, lamps, near


BACKS = {'row-west': 'west', 'smithy': 'east', 'counting': 'east', 'bakery': 'east', 'schola': 'south'}

# -- shade

def rays(n):
    out = []
    for i in range(n):
        u = (i + 0.5) / n
        r, a = math.sqrt(u), i * 2.39996323
        out.append((r * math.cos(a), r * math.sin(a), math.sqrt(1.0 - u)))
    return out


QUICK = '--quick' in sys.argv
NEAR_RAYS, FAR_RAYS = (rays(3), rays(5)) if QUICK else (rays(R_NEAR), rays(R_FAR))
FINE, WIDE, FEW = rays(20), rays(12), rays(9)                              # a cheek is seen from nearer than a wall: more looks, less grain


def tree_of(items):
    pts, faces = [], []
    for g, M in items:
        base = len(pts)
        pts.extend(map(tuple, g.V @ M[:3, :3].T + M[:3, 3]))
        i = 0
        flip = np.linalg.det(M[:3, :3]) < 0
        for c in g.C:
            f = [base + int(k) for k in g.L[i:i + c]]
            faces.append(f[::-1] if flip else f)
            i += c
    return BVHTree.FromPolygons(pts, faces)


# A quicker look at a few new pieces among a town that stands: TOWN_SHADE names a file that keeps what a whole build saw from each spot, and a
# build that is given it asks the rays only about spots that are not in it. TOWN_SHADE_KEEP writes one. A shade read from it is as true as the town
# it was made in, so what the site loads is built without either.
KEPT = os.environ.get('TOWN_SHADE')
KEEPS = os.environ.get('TOWN_SHADE_KEEP')
SPOTS = pickle.load(open(KEPT, 'rb')) if KEPT and os.path.exists(KEPT) else {}
TREES = {}                                                   # which layer's town a tree of rays is, by its id


def seen(tree, p, n, floor=None, wall=False, near=None, far=None, reach=NEAR):
    """looked(), or what is kept of it."""
    if not (KEPT or KEEPS) or floor is None:
        return looked(tree, p, n, floor, wall, near, far, reach)
    key = hash((TREES.get(id(tree), 9), *(int(round(float(v) * 500)) for v in p), *(int(round(float(v) * 8)) for v in n), int(wall)))
    if key not in SPOTS:
        SPOTS[key] = looked(tree, p, n, floor, wall, near, far, reach)
    return SPOTS[key]


def looked(tree, p, n, floor=None, wall=False, near=None, far=None, reach=NEAR):
    """(crevice shade, share of the open air) of a spot p that faces n. A wall is looked at from half a
    metre out and has no crevices: its few large faces drew the shade of every shutter into soot."""
    n = Vector(n)
    if n.length < 1e-6:
        return 1.0, 1.0
    n.normalize()
    t = n.orthogonal().normalized()
    b = n.cross(t)
    start = Vector(p) + n * 0.006
    met = 0
    if wall:
        start = Vector(p) + n * 0.5
    near, far = near or NEAR_RAYS, far or FAR_RAYS
    for x, y, z in () if wall else near:
        d = t * x + b * y + n * z
        if tree.ray_cast(start, d, reach)[0] is not None or (floor is not None and d.y < 0 and (start.y - floor) / -d.y < reach):
            met += 1
    shut = 0.0
    for x, y, z in far:
        hit = tree.ray_cast(start, t * x + b * y + n * z, FAR)
        if hit[0] is not None:
            shut += max(0.0, 1.0 - hit[3] / 14.0)                    # what is far off gives light back
    return 0.35 + 0.65 * (1.0 - met / len(near)), 1.0 - shut / len(far)


# -- meshes

def corners(g, smooth=38.0):
    """A Geo's triangles as (vertex of each corner, normal of each corner), in the site's axes."""
    if isinstance(g, (sculpt.Skin, flora.Leafage)):                      # these know their own normals
        return g.V[g.L], g.N, g.L
    mesh = tkit.mesh_from(g, 'tmp', smooth=smooth)
    mesh.calc_loop_triangles()
    n = len(mesh.loop_triangles)
    loops = np.empty(n * 3, dtype=np.int32)
    mesh.loop_triangles.foreach_get('loops', loops)
    vi = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get('vertex_index', vi)
    nor = np.empty(len(mesh.loops) * 3, dtype=np.float32)
    mesh.corner_normals.foreach_get('vector', nor)
    co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get('co', co)
    back = np.array(tkit.kit.TO_BLENDER.to_3x3().inverted())
    P = co.reshape(-1, 3) @ back.T
    N = nor.reshape(-1, 3) @ back.T
    bpy.data.meshes.remove(mesh)
    return P[vi[loops]], N[loops], vi[loops]


def _place(row):
    return np.unique(row, axis=0, return_inverse=True)[1].ravel()


def steps(A, kind):
    """Each row as how far it is from the row before, zigzag."""
    d = np.diff(A.astype(np.int64), axis=0, prepend=0)
    bits = np.dtype(kind).itemsize * 8
    d = (d + (1 << bits - 1)) % (1 << bits) - (1 << bits - 1)
    return np.where(d < 0, -2 * d - 1, 2 * d).astype(np.dtype('u%d' % (bits // 8))).view(kind)


def walked(T):
    """Triangles in the order a walk over the surface meets them, and each turned so that the corner it adds comes last: two of
    three are then corners just seen, and the third is the next number."""
    T = T.tolist()
    across = {}
    for i, t in enumerate(T):
        for k in range(3):
            across.setdefault((t[k], t[(k + 1) % 3]), []).append(i)
    done, out = [False] * len(T), []
    for start in range(len(T)):
        i, turn = start, 0
        trail = []
        while True:
            if not done[i]:
                done[i] = True
                t = T[i]
                a, b, c = t[turn], t[(turn + 1) % 3], t[(turn + 2) % 3]
                out.append((a, b, c))
                trail += [(a, c), (c, b)] if len(out) % 2 else [(c, b), (a, c)]     # over the two edges the new corner made, by turns: a strip
            nxt = None
            while trail and nxt is None:
                p, q = trail.pop()
                nxt = next(((n, T[n].index(p)) for n in across.get((p, q), ()) if not done[n]), None)
            if nxt is None:
                break
            i, turn = nxt
    return np.array(out, dtype=np.int64)


def planes(A):
    """The bytes of a list of rows, column by column: a coordinate's high bytes hardly change along a surface, and gzip packs them to nothing
    once the low ones are not between them. With steps() a third of the town's download."""
    return np.ascontiguousarray(A).view(np.uint8).reshape(len(A), -1).T.tobytes() if len(A) else b''


class Glb:
    """A binary glTF with quantized attributes, written by hand: the exporter has no eight-bit normals."""

    def __init__(self):
        self.blob, self.views, self.acc, self.meshes, self.nodes, self.mats, self.extras = bytearray(), [], [], [], [], [], {}
        self.pools = {}                                      # what stands still: one view for all that is alike in kind, where a view each was a third of the file's text
        self.extras['planes'] = True                         # and written as planes() has it, which batch.js unstep() turns back

    def pour(self):
        """The pools written out. What a file is given after this has views of its own (the figures, which recast() takes off again)."""
        at = {key: self.view(bytes(buf), *key[:2]) for key, buf in self.pools.items()}
        for a in self.acc:
            if isinstance(a['bufferView'], tuple):
                a['bufferView'] = at[a['bufferView']]
        self.pools = None

    def view(self, data, target=None, stride=None):
        while len(self.blob) % 4:
            self.blob.append(0)
        v = {'buffer': 0, 'byteOffset': len(self.blob), 'byteLength': len(data)}
        if target:
            v['target'] = target
        if stride:
            v['byteStride'] = stride
        self.blob.extend(data)
        self.views.append(v)
        return len(self.views) - 1

    def attr(self, A, ctype, kind, norm=False, lohi=None, target=34962, stride=None):
        if self.pools is None:                               # a figure's: views of its own, and its bytes column by column as all the rest are
            a = {'bufferView': self.view(planes(A), target, stride), 'componentType': ctype, 'count': len(A), 'type': kind}
        else:
            key = (target, None if target == 34963 else stride or A.itemsize * A.shape[1], ctype)
            buf = self.pools.setdefault(key, bytearray())
            buf.extend(b'\0' * (-len(buf) % 4))
            a = {'bufferView': key, 'componentType': ctype, 'count': len(A), 'type': kind, **({'byteOffset': len(buf)} if buf else {})}
            buf.extend(planes(A))
        if norm:
            a['normalized'] = True
        if lohi:
            a['min'], a['max'] = lohi
        self.acc.append(a)
        return len(self.acc) - 1

    def mat(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def mesh(self, name, prims, extras=None, close=False, grain=GRAIN):
        """prims: [(material, P, N, RGBA)] by triangle corner, and after them the primitive's own extras if it has any."""
        lo = np.min([p[1].min(axis=0) for p in prims], axis=0)
        hi = np.max([p[1].max(axis=0) for p in prims], axis=0)
        mid, half = (lo + hi) / 2, max(float((hi - lo).max()) / 2, 1e-4)
        out = []
        for mat, P, N, K, *own in prims:                                 # close: each vertex as its steps from the one before (see STEPS)
            Q = np.zeros((len(P), 4), dtype=np.int16)
            soft = close and own[0]['finish'] in SOFT                                  # wool and fur: half as fine
            step = max(1.0, 2.0 ** math.floor(math.log2(max(1.0, grain * (2 if soft else 1) / half * 32767))))     # finer than the grain is noise the gzip cannot pack
            Q[:, :3] = np.clip(np.round((P - mid) / half * 32767 / step) * step, -32767, 32767)
            M = np.zeros((len(P), 4), dtype=np.int8)
            ln = np.linalg.norm(N, axis=1)
            ln[ln == 0] = 1
            M[:, :3] = np.round(N / ln[:, None] * 126 / 2) * 2                      # 7 bits: a flat face's corners stay one vertex
            K = K.astype(np.uint8)
            row = np.concatenate([Q[:, :3].copy().view(np.uint8).reshape(len(P), -1), M[:, :3].copy().view(np.uint8).reshape(len(P), -1), K], axis=1)
            _, first, inv = np.unique(row, axis=0, return_index=True, return_inverse=True)
            inv = inv.ravel()
            if close:
                inv = walked(inv.reshape(-1, 3)).ravel()
                first = np.full(len(first), len(inv), dtype=np.int64)
                np.minimum.at(first, inv, np.arange(len(inv)))
                corner = np.empty(len(first), dtype=np.int64)               # any corner that is this vertex: they are all alike
                corner[_place(row)] = np.arange(len(row))
            order = np.argsort(first)
            rank = np.empty(len(order), dtype=np.int64)
            rank[order] = np.arange(len(order))
            keep, idx = (corner[order] if close else first[order]), rank[inv]
            tri = idx.reshape(-1, 3)
            tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
            if len(keep) > 65535:
                raise SystemExit('%s %s has %d vertices: more than an index can number' % (name, mat, len(keep)))
            step_ = np.diff(tri.ravel(), prepend=0)
            step_ = (step_ + 32768) % 65536 - 32768
            I = np.where(step_ < 0, -2 * step_ - 1, 2 * step_).astype(np.uint16)              # see STEPS above
            q, m, k = Q[keep], M[keep], K[keep]
            lohi = [float(v) for v in q[:, :3].min(axis=0)], [float(v) for v in q[:, :3].max(axis=0)]
            if close:
                twist = 8 if own[0]['finish'] == 'fur' else 4 if soft and own[0]['finish'] not in SLEEK else 2                  # of a coat the shader draws the hairs: what is under them may lean by a few degrees
                q, m, k = steps(q // int(step), np.int16), steps(np.trunc(m / twist), np.int8), steps(k, np.uint8)
                own[0].update(grain=int(step), twist=twist, planes=True)
            elif self.pools is not None:
                q, m = steps(q, np.int16), steps(m, np.int8)
            out.append({
                'attributes': {
                    'POSITION': self.attr(q, 5122, 'VEC3', True, lohi, stride=8),
                    'NORMAL': self.attr(m, 5120, 'VEC3', True, stride=4),
                    'COLOR_0': self.attr(k, 5121, 'VEC4', True),
                },
                'indices': self.attr(I, 5123, 'SCALAR', target=34963),
                'material': self.mat(mat),
                **({'extras': own[0]} if own else {}),
            })
        self.meshes.append({'name': name, 'primitives': out})
        node = {'name': name, 'mesh': len(self.meshes) - 1, 'translation': [round(float(v), 5) for v in mid], 'scale': [round(half, 7)] * 3}
        if extras:
            node['extras'] = extras
        self.nodes.append(node)

    def lay(self, name, part, group, mat, Ms, K):
        A = np.array(Ms)
        T = (np.round(A[:, :3, 3] * 512) / 512).astype(np.float32)
        at = {'POSITION': self.attr(T, 5126, 'VEC3', False, ([float(v) for v in T.min(axis=0)], [float(v) for v in T.max(axis=0)]))}
        for k, axis in enumerate(('_X', '_Y', '_Z')):
            at[axis] = self.attr((np.round(A[:, :3, k] * 1024) / 1024).astype(np.float32), 5126, 'VEC3')
        at['COLOR_0'] = self.attr(K.astype(np.uint8), 5121, 'VEC4', True)
        self.meshes.append({'name': name, 'primitives': [{'attributes': at, 'material': self.mat(mat), 'mode': 0}]})
        self.nodes.append({'name': name, 'mesh': len(self.meshes) - 1, 'extras': {'part': part, 'group': group}})

    def write(self, path):
        while len(self.blob) % 4:
            self.blob.append(0)
        g = {'asset': {'version': '2.0', 'generator': 'world-models/town/export_site.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
             'scene': 0, 'scenes': [{'nodes': list(range(len(self.nodes))), 'extras': self.extras}], 'nodes': self.nodes, 'meshes': self.meshes,
             'materials': [{'name': m} for m in self.mats], 'accessors': self.acc, 'bufferViews': self.views, 'buffers': [{'byteLength': len(self.blob)}]}
        js = json.dumps(g, separators=(',', ':')).encode()
        js += b' ' * (-len(js) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(self.blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(self.blob), 0x004E4942) + bytes(self.blob))
        return os.path.getsize(path)


def tone(seed, spread=1.0):
    return int(128 + spread * (int(hashlib.sha1(seed.encode()).hexdigest()[:4], 16) / 65535 * 2 - 1) * 24)


# How far a material's pieces differ from each other: a slab, a tile and a slate each have their own tone.
SPREAD = {'stone-paving': 0.5, 'stone-paving-inset': 0.5, 'stone-tile': 1.0, 'stone-slate': 0.9, 'stone-basalt': 1.4, 'stone-brick': 1.4, 'stone-timber': 0.8, 'stone-timber-dark': 0.8, 'stone-clay': 1.0, 'stone-marble': 0.25, 'stone-travertine': 0.3, 'stone-granite': 0.2}
PLAIN = ('line',)                                            # self-lit or flat on the ground: no shade is worked out


def foot(g):
    lo, hi = bounds(g)
    return np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])


def key_of(V, g):
    h = hashlib.sha1()
    h.update((np.round(V, 3) + 0.0).astype(np.float32).tobytes())
    h.update(g.L.astype(np.int32).tobytes())
    h.update(g.C.astype(np.int16).tobytes())
    return h.hexdigest()[:10]


def grain(P, vi, seed):
    """For boards joined into one piece: which axis each corner's board is longest along (64 x, 128 y, 192 z), and a tone of its own."""
    root = {}

    def find(a):
        while root.setdefault(a, a) != a:
            root[a] = a = root[root[a]]
        return a
    for a, b, c in vi.reshape(-1, 3):
        root[find(int(a))] = find(int(b))
        root[find(int(b))] = find(int(c))
    own = np.array([find(int(v)) for v in vi])
    axis, tones = np.zeros(len(P)), np.zeros(len(P))
    for n, k in enumerate(np.unique(own)):
        at = own == k
        axis[at] = 64 * (1 + int(np.argmax(np.ptp(P[at], axis=0))))
        tones[at] = tone('board-%s-%d' % (seed, n), 1.6)
    return axis, tones


def corner_key(v, n):
    """A corner of a piece, and about which way it faces there: what is shaded once."""
    return (int(v), *(int(c) for c in np.round(n / (np.linalg.norm(n) or 1) * 4)))


# Where a broad face is looked at from, as shares of its three corners. Its corners alone will not do: they lie under a cornice, behind a moulding or in a
# podium's foot, and what is dark there was drawn over the whole of a wall eight metres wide.
SPREAD_OUT = np.array([(1, 1, 1), (3, 1, 1), (1, 3, 1), (1, 1, 3), (4.5, 4.5, 1), (4.5, 1, 4.5), (1, 4.5, 4.5)], dtype=float)
SPREAD_OUT /= SPREAD_OUT.sum(axis=1)[:, None]
BROAD, BROAD_WALL = 0.75, 2.4                                # metres from a face's corner to its middle: from here on it is broad. A wall is looked at from half a metre out and cut small already
LARGE, PLAIN_LARGE, FEW_FACES = 1.2, 0.5, 60                 # metres: a laid piece this long takes its shade from its faces, a smaller one from its corners; of so few triangles (a wall's block, a board) from shorter on


def covered(tree, p, n):
    """Whether nobody sees a spot: it is inside something solid that stands against it (the first thing it meets has its back to it), or laid against a neighbour."""
    n = Vector(n).normalized()
    hit = tree.ray_cast(Vector(p) + n * 0.006, n, 1.5)
    return hit[0] is not None and (hit[1].dot(n) > 0.05 or hit[3] < 0.05)


def over_faces(tree, P, N, vi, far, wall):
    """{corner_key: what seen() gives} for the corners of broad faces: each has what its faces have about it, looked at all over them, so that a hollow stays
    dark and a plain wall with a cornice on it does not. Spots nobody sees are left out."""
    broad = np.nonzero(far.reshape(-1, 3).max(axis=1) > (BROAD_WALL if wall else BROAD))[0]
    sums = {}
    for t in broad:
        q, n = P[3 * t:3 * t + 3], N[3 * t:3 * t + 3]
        size = np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0]))
        spots, ways = SPREAD_OUT @ q, SPREAD_OUT @ n
        for share, p, way in zip(SPREAD_OUT, spots, ways):
            if covered(tree, p, way):
                continue
            a, b = seen(tree, p, way, GROUND, wall)
            for k in range(3):
                s = sums.setdefault(corner_key(vi[3 * t + k], n[k]), [0.0, 0.0, 0.0])
                w = share[k] * size
                s[0] += w * a
                s[1] += w * b
                s[2] += w
    return {key: (a / w, b / w) for key, (a, b, w) in sums.items() if w > 0}


def of_faces(tree, P, N, T, wall, n=24):
    """(crevice shade, share of the open air) of a large piece that is laid whole at T: from spots all over its faces, a face's share of them by its size, those
    nobody sees left out. Each counts by how open it lies, so a wall has its outer side's and not its room's, and two stones side by side in an arch come out alike."""
    Q, W = P @ T[:3, :3].T + T[:3, 3], N @ np.linalg.inv(T[:3, :3])
    size = np.cumsum(np.linalg.norm(np.cross(Q[1::3] - Q[::3], Q[2::3] - Q[::3]), axis=1))
    got = []
    for i in range(n):
        t = min(int(np.searchsorted(size, (i + 0.5) / n * size[-1])), len(size) - 1)
        u, v = (i * 0.618034 + 0.31) % 1.0, (i * 0.754878 + 0.17) % 1.0
        u, v = (1 - u, 1 - v) if u + v > 1 else (u, v)
        share = np.array([1 - u - v, u, v]) * 0.88 + 0.04
        p, way = share @ Q[3 * t:3 * t + 3], share @ W[3 * t:3 * t + 3]
        if not covered(tree, p, way):
            got.append(seen(tree, p, way, GROUND, wall))
    counts = [(s[1] + 0.02) ** 2 for s in got]
    return tuple(sum(c * s[k] for c, s in zip(counts, got)) / sum(counts) for k in (0, 1)) if got else None


def beneath(tree, P, N, uses, wall):
    """What the faces of a laid piece that look down have of its open air, by corner: the piece has one shade where it lies, which is its front's, and an arch's
    stones were as light underneath. Measured where the piece is laid, over all its places; a face nobody sees, one too small to tell, and one that lies as open
    as the rest keep all of it. uses: [(T, what of_faces() gives there)]."""
    share = np.ones(len(P))
    n = np.cross(P[1::3] - P[::3], P[2::3] - P[::3])
    size = np.linalg.norm(n, axis=1)
    n /= np.maximum(size, 1e-12)[:, None]
    ways = {}
    for t, w in enumerate(np.round(n * 8).astype(int).tolist()):
        ways.setdefault(tuple(w), []).append(t)
    some = uses[::max(1, len(uses) // 24)]
    for ts in ways.values():
        ts = sorted(ts, key=lambda t: -size[t])
        if size[ts].sum() < 0.06 * size.sum():
            continue
        down = [float(v[1] / np.linalg.norm(v)) for v in (n[ts[0]] @ np.linalg.inv(T[:3, :3]) for T, _ in some)]
        if max(down) > 0.3 or np.median(down) > -0.5:
            continue
        got = []
        for T, whole in some:
            for t in ts[:3]:
                for at in SPREAD_OUT[:4]:
                    p, way = at @ P[3 * t:3 * t + 3] @ T[:3, :3].T + T[:3, 3], n[t] @ np.linalg.inv(T[:3, :3])
                    if not covered(tree, p, way):
                        got.append(seen(tree, p, way, GROUND, wall)[1] / max(whole[1], 0.05))
        if got and np.mean(got) < 0.9:
            for t in ts:
                share[3 * t:3 * t + 3] = np.mean(got)
    return share


def shaded(pieces, tree, seed):
    """One material's pieces as corners in the site's frame, each vertex shaded where it stands."""
    Ps, Ns, Ks = [], [], []
    for k, (name, grp, lay, mat, g, M, _) in enumerate(pieces):
        if np.linalg.det(M[:3, :3]) < 0:
            g, M = g.xf(M), np.eye(4)
        P, N, vi = corners(g)
        P = P @ M[:3, :3].T + M[:3, 3]
        N = N @ np.linalg.inv(M[:3, :3])
        K = np.zeros((len(P), 4))
        K[:, 0], K[:, 1], K[:, 2], K[:, 3] = 255, 255, tone('%s-%s-%d' % (seed, mat, k), SPREAD.get(mat, 0.5)) if name != 'rotunda' or mat != 'stone-ashlar' else 128, 255
        if mat.startswith(('stone-timber', 'stone-wood', 'stone-paint')):
            K[:, 3], K[:, 2] = grain(P, vi, seed)
        if name not in PLAIN and not mat.startswith('lit-'):
            memo = {}
            inward = np.repeat(P.reshape(-1, 3, 3).mean(axis=1), 3, axis=0) - P
            far = np.linalg.norm(inward, axis=1)
            S = P + inward * np.minimum(0.5, 0.16 / np.maximum(far, 1e-6))[:, None]               # a wall's corner is inside the next wall: look from just inside the face
            broad = over_faces(tree, P, N, vi, far, mat in WALLS) if mat != 'stone-dark' else {}  # what stands for the dark behind a window stays as dark as its corners
            for i in range(len(P)):
                key = corner_key(vi[i], N[i])
                if key not in memo:
                    memo[key] = broad[key] if key in broad else seen(tree, S[i], N[i], GROUND, mat in WALLS)
                K[i, 0], K[i, 1] = memo[key][0] * 255, memo[key][1] * 255
        Ps.append(P)
        Ns.append(N)
        Ks.append(np.round(K / 8) * 8)
    return np.concatenate(Ps), np.concatenate(Ns), np.clip(np.concatenate(Ks), 0, 255)


def write_layer(glb, pieces, tree):
    """Pieces to parts and lays where one is laid often enough to pay for it, else to their group's mesh."""
    by = {}
    for p in pieces:
        name, grp, lay, mat, g, M, scattered = p
        f = foot(g)
        V = g.V - f
        if np.linalg.det(M[:3, :3]) < 0:                                  # a mirroring one lays the part's mirror image
            S = np.diag([-1.0, 1.0, 1.0])
            g2 = tkit.Geo(g.V, g.L, g.C).mirrored('x')
            f2 = foot(g2)
            T = M @ np.diag([-1.0, 1.0, 1.0, 1.0]) @ tkit.shift(*f2)
            q = tkit.Geo(g2.V - f2, g2.L, g2.C)
        else:
            q, T = tkit.Geo(V, g.L, g.C), M @ tkit.shift(*f)
        size = float(np.ptp(q.V, axis=0).max())
        if size < 2.0 and q.tris >= 30:                                   # a jar is the same jar at any size
            q = tkit.Geo(q.V / size, q.L, q.C)
            T = T @ np.diag([size, size, size, 1.0])
        by.setdefault(key_of(q.V, q), []).append((p, q, T))
    single, laid = {}, []
    for k, uses in by.items():
        q = uses[0][1]
        if uses[0][0][3].startswith(CUT) or len(uses) >= 3 and (len(uses) - 1) * q.tris >= 60 and not uses[0][0][3].startswith('lit-line'):
            laid.append((k, uses))
        else:
            for p, _, _ in uses:
                single.setdefault((p[1], p[3]), []).append(p)
    n = 0
    for k, uses in laid:
        q = uses[0][1]
        own = tree_of([(q, np.eye(4))])
        made = uses[0][0][4]
        if isinstance(made, flora.Leafage):
            glb.mesh('part-' + k, [('stone-travertine', q.V[q.L], made.N, made.K)], {'sown': True}, grain=0.005)
            rows = {}
            for (name, grp, lay, mat, *_), _, T in uses:
                rows.setdefault((grp, mat), []).append(T)
            for (grp, mat), Ts in rows.items():
                K = np.array([[255, 255, tone('%s-%s-%d' % (k, grp, i), 0.8), 255] for i in range(len(Ts))])
                glb.lay('lay-%d' % n, k, grp, mat, Ts, K)
                n += 1
            continue
        P, N, vi = corners(sculpt.Skin(q.V, q.L.reshape(-1, 3), made.N, None, None, None) if isinstance(made, sculpt.Skin) else q)
        look = dict(near=FINE, reach=0.16) if isinstance(made, sculpt.Skin) else {}      # carving: its hollows, not the whole head's
        K = np.full((len(P), 4), 255.0)
        K[:, 2] = 128
        memo = {}
        for i in range(len(P)):
            key = (int(vi[i]), *(int(v) for v in np.round(N[i] * 4)))
            if key not in memo:
                memo[key] = seen(own, P[i], N[i], **look)[0]
            K[i, 0] = round(memo[key] * 255 / 4) * 4
        wholes = {}                                                         # by place: the shade of a large piece, looked at all over its faces
        for (name, grp, lay, mat, *_), _, T in uses:
            broad = np.linalg.norm(T[:3, :3] * np.ptp(P, axis=0), axis=0).max() > (PLAIN_LARGE if q.tris <= FEW_FACES else LARGE)
            if broad and name != 'ground' and not mat.startswith(CUT + ('lit-', 'stone-tile', 'stone-slate', 'stone-dark')):      # a roof's shade is the one bundle.js OPEN knows, and a window's dark stays dark
                wholes[T.tobytes()] = of_faces(tree, P, N, T, mat in WALLS)
        lies = [(T, wholes[T.tobytes()]) for _, _, T in uses if wholes.get(T.tobytes())]
        if lies and not isinstance(made, sculpt.Skin):
            K[:, 1] = np.round(255 * beneath(tree, P, N, lies, uses[0][0][3] in WALLS) / 16) * 16
        glb.mesh('part-' + k, [('stone-travertine', P, N, np.clip(K, 0, 255))])
        sample = np.unique(vi[::max(1, len(vi) // 7)])[:8]
        first = {int(v): i for i, v in reversed(list(enumerate(vi)))}
        rows = {}
        for (name, grp, lay, mat, *_), _, T in uses:
            rows.setdefault((grp, mat), []).append((name, T))
        for (grp, mat), list_ in rows.items():
            K = np.full((len(list_), 4), 255.0)
            for i, (name, T) in enumerate(list_):
                K[i, 2] = tone('%s-%s-%d' % (k, mat, i), SPREAD.get(mat, 0.5))
                if mat.startswith('lit-'):
                    continue
                if name == 'ground':
                    a, b = seen(tree, T[:3, 3] + [0, 0.12, 0], (0, 1, 0))
                    K[i, :2] = 255, b * 255
                    continue
                whole = wholes.get(T.tobytes())
                if whole:
                    K[i, :2] = 128 + 127 * whole[0], 255 * whole[1]
                    continue
                inv = np.linalg.inv(T[:3, :3])
                got = [seen(tree, T[:3, :3] @ P[first[int(v)]] + T[:3, 3], N[first[int(v)]] @ inv, GROUND) for v in sample]
                got.sort(key=lambda s: -s[1])
                K[i, 0] = 128 + 127 * sum(s[0] for s in got) / len(got)
                K[i, 1] = 255 * sum(s[1] for s in got[:max(1, len(got) * 2 // 3)]) / max(1, len(got) * 2 // 3)
            glb.lay('lay-%d' % n, k, grp, mat, [T for _, T in list_], np.clip(np.round(K / 4) * 4, 0, 255))
            n += 1
    groups = {}
    for (grp, mat), ps in single.items():
        groups.setdefault(grp, []).append((mat, *shaded(ps, tree, grp)))
    for grp, prims in groups.items():
        glb.mesh(grp, prims)
    return len(laid), sum(len(u) for _, u in laid)


# -- the cast

def figure(glb, id_, rig, M, pose, lift, more):
    """One of the cast: its parts as they were sculpted, each shaded where it is in the pose the figure holds."""
    held = [pose, *(more['poses'][k] for k in ('sit', 'lie') if k in more.get('poses', {}))]      # one who takes several keeps the light of the most open: a knee is not dark for having been bent
    W, *others = ({b: np.array(m) for b, m in rig.matrices(p).items()} for p in held)
    names = list(rig.bones)
    kept = getattr(rig, 'kept', None) if len(held) == 3 else None      # a dachshund lies in a body of its own (dachshunds.py): in a pose there is only the one or the other

    def there(b, g, k):
        own = g.bones(names) if hasattr(g, 'B') else {b}
        return kept is None or (own <= kept if k == 2 else own != {'laid'})

    def worn(k, w):
        """The parts where the matrices w put them; one whose corners go with bones of their own (dachshunds.py, Hide) is posed already."""
        return [(g.posed([w[n] for n in names]), np.eye(4)) if hasattr(g, 'B') else (g, w[b]) for b, _, g in rig.parts if there(b, g, k)]
    tree, *trees = (tree_of(worn(k, w)) for k, w in enumerate((W, *others)))
    by = {}
    for b, mat, g in rig.parts:
        vi = g.L
        P, own = g.V[vi], g.B[vi] if hasattr(g, 'B') else np.full(len(vi), names.index(b))
        place = [[np.array(w[n]) for n in names] for w in (W, *others)]
        back = [[np.linalg.inv(m[:3, :3]) for m in ms] for ms in place]
        looks = [(t, m, r) for k, (t, m, r) in enumerate(zip((tree, *trees), place, back)) if there(b, g, k)]
        K = np.zeros((len(P), 4))
        last = len(g.ramp) - 1
        fine = 16 if g.finish in SOFT else 8
        K[:, 2] = np.round(np.clip(g.K / max(1, last), 0, 1) * 255 / fine * 2) * fine / 2
        K[:, 3] = own
        memo, sky = {}, 64 if g.finish in SOFT else 32
        near, cell = (FEW, 0.006) if g.finish in ('hair', 'metal', 'nail') else (FINE, 0.003)      # of a lock of hair the ramp says most of what is dark
        at = np.round(np.concatenate([P / cell, g.N * 2], axis=1)).astype(int).tolist()
        for i in range(len(P)):
            o = own[i]
            key = (o, *at[i])                                        # spots this near each other that face one way are shaded as one
            if key not in memo:
                memo[key], *held_ = (seen(t, m[o][:3, :3] @ P[i] + m[o][:3, 3], g.N[i] @ r[o], near=near, far=WIDE) for t, m, r in looks)
                for more_ in held_:
                    memo[key] = tuple(max(p, q) for p, q in zip(memo[key], more_))
            K[i, 0] = round((0.25 + 0.75 * memo[key][0]) * 255 / fine) * fine
            K[i, 1] = round(memo[key][1] * 255 / sky) * sky
        by.setdefault((mat, g.finish, tuple(g.ramp)), []).append((P, g.N, np.clip(K, 0, 255)))
    prims = [(mat, *(np.concatenate([r[i] for r in rs]) for i in range(3)), {'finish': finish, 'ramp': [list(c) for c in ramp]}) for (mat, finish, ramp), rs in by.items()]
    A = np.array(M)
    glb.mesh('fig-' + id_, prims, {
        'bones': [[b, names.index(p) if p else -1, [round(float(v), 4) for v in h]] for b, (p, h) in rig.bones.items()],
        'pose': {b: [round(float(v), 1) for v in r] for b, r in pose.items()}, 'lift': round(lift, 4),      # over the ground: the seated are sunk to their stools
        'at': [round(float(A[0, 3]), 3), round(float(A[2, 3]), 3)], 'yaw': round(math.atan2(A[0, 2], A[2, 2]), 4),
        **{k: {b: [round(float(v), 1) for v in r] for b, r in v.items()} if k == 'act' else v for k, v in more.items()},
        **({'face': rig.face} if hasattr(rig, 'face') else {}),
    }, close=True)
    return rig.tris()


def kept(glb, g, blob, node):
    """One figure of a built file as it stands in it, laid into glb byte for byte."""
    prims = []
    for p in g['meshes'][node['mesh']]['primitives']:
        at = {}
        for key, i in [*p['attributes'].items(), ('indices', p['indices'])]:
            a = dict(g['accessors'][i])
            v = g['bufferViews'][a['bufferView']]
            a['bufferView'] = glb.view(blob[v['byteOffset']:v['byteOffset'] + v['byteLength']], v.get('target'), v.get('byteStride'))
            glb.acc.append(a)
            at[key] = len(glb.acc) - 1
        prims.append({**p, 'attributes': {k: i for k, i in at.items() if k != 'indices'}, 'indices': at['indices'], 'material': glb.mat(g['materials'][p['material']]['name'])})
    glb.meshes.append({'name': node['name'], 'primitives': prims})
    glb.nodes.append({**node, 'mesh': len(glb.meshes) - 1})


def recast(path, lay, which=None, only=None):
    """The figures of a built file made again, the rest of it kept: figures are the last thing a file is given. only: these alone, the others kept too."""
    with open(path, 'rb') as f:
        raw = f.read()
    n = struct.unpack('<I', raw[12:16])[0]
    g = json.loads(raw[20:20 + n])
    first = next((i for i, m in enumerate(g['nodes']) if m['name'].startswith('fig-')), len(g['nodes']))
    glb = Glb()
    glb.pools = None
    glb.nodes, glb.meshes, glb.extras = g['nodes'][:first], g['meshes'][:first], g['scenes'][0]['extras']
    used = [p for m in glb.meshes for p in m['primitives']]
    last = 1 + max(a for p in used for a in [*p['attributes'].values(), *([p['indices']] if 'indices' in p else [])])
    glb.acc = g['accessors'][:last]
    glb.views = g['bufferViews'][:1 + max(a['bufferView'] for a in glb.acc)]
    glb.blob = bytearray(raw[28 + n:28 + n + glb.views[-1]['byteOffset'] + glb.views[-1]['byteLength']])
    glb.mats = [m['name'] for m in g['materials'][:1 + max(p['material'] for p in used)]]
    if which:
        dressed()
    cast = districts.BY_ID[which].cast(lay, only) if which else forecourt.cast(lay, only)
    if not only:
        return write_cast(glb, path, lay, cast)
    made = 0
    for node in g['nodes'][first:]:
        id_ = node['name'][4:]
        if id_ in cast:
            made += figure(glb, id_, *cast[id_])
        else:
            kept(glb, g, raw[28 + n:], node)
    return glb.write(path), made


def dressed():
    """A district's people have the forecourt's makers for their hair, hands and clothes; nothing else of the district is made with them."""
    from polish import folk
    folk.install()
    people.RICH = 0.49


def write_cast(glb, path, lay, cast=None):
    if glb.pools is not None:
        glb.pour()
    n = sum(figure(glb, id_, *f) for id_, f in (forecourt.cast(lay) if cast is None else cast).items()) if lay in forecourt.TOWN else 0
    return glb.write(path), n


def hung(glb, leaves, tree):
    """The leaves of a district's doors (interiors/hollow.py), each group a mesh of its own: the site takes them off the pile to swing them, so nothing
    of them is laid as a part."""
    by = {}
    for p in leaves:
        by.setdefault((p[1], p[3]), []).append(p)
    groups = {}
    for (grp, mat), ps in by.items():
        groups.setdefault(grp, []).append((mat, *shaded(ps, tree, grp)))
    for grp, prims in groups.items():
        glb.mesh(grp, prims)


def write_district(which, out, only_layers):
    for fn in ('town_wall', 'aqueduct', 'hills'):
        setattr(civic, fn, at_web(getattr(civic, fn)))
    pieces, lamps, near = gather_district(which)
    pieces, lamps = hollow.opened(pieces, which), hollow.lamps_left(lamps, which)
    print('PIECES %d' % len(pieces), flush=True)
    solid = [p for p in pieces if p[0] not in ('ground', 'wisps') and p[1] != 'line' and p[3] != 'lit-beam']
    for lay in only_layers:
        tree = tree_of([(p[4], p[5]) for p in solid if p[2] in ('shell', lay)] + near)
        glb = Glb()
        parts, laid = write_layer(glb, [p for p in pieces if p[2] == lay and p[3] != 'lit-beam' and not p[1].startswith('door-')], tree)
        hung(glb, [p for p in pieces if p[2] == lay and p[1].startswith('door-')], tree)
        glb.extras['lamps'] = [[p, key, watts, name] for l, p, key, watts, name in lamps if l == lay]
        dressed()
        size, n = write_cast(glb, os.path.join(out, '%s-%s.glb' % (which, lay)), lay, districts.BY_ID[which].cast(lay))
        print('WROTE %s-%s.glb %d bytes, %d parts laid %d times, figures %d triangles, %d lamps' % (which, lay, size, parts, laid, n, len(glb.extras['lamps'])), flush=True)


def main(argv):
    out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(tkit.kit.ROOT, 'public', 'world', 'village')
    only_layers = argv[argv.index('--layers') + 1].split(',') if '--layers' in argv else tkit.LAYERS
    os.makedirs(out, exist_ok=True)
    if '--district' not in argv:
        import polish
        polish.install()
    if '--cast' in argv:
        which = argv[argv.index('--district') + 1] if '--district' in argv else None
        only = argv[argv.index('--only') + 1].split(',') if '--only' in argv else None
        for lay in only_layers:
            if lay in forecourt.TOWN:
                name = '%s-%s.glb' % (which or 'town', lay)
                size, n = recast(os.path.join(out, name), lay, which, only)
                print('WROTE %s %d bytes, figures %d triangles' % (name, size, n), flush=True)
        return
    if '--district' in argv:
        write_district(argv[argv.index('--district') + 1], out, only_layers)
        return
    pieces, lamps, people, take = gather()
    for model, M, only, tag in people:
        if model.name in STILL and (tag in (None, 'sky-perch')):
            before = len(pieces)
            take(model, M, only)
            for i in range(before, len(pieces)):
                p = list(pieces[i])
                p[1] = 'east' if model.name == 'hoard-drake' else 'sky'
                pieces[i] = tuple(p)
        elif model.name in ('stool', 'wisps', 'olive-lanterns') or (model.name.startswith('pigeon') and M[1, 3] < 0.1):
            take(model, M, only)
    pieces, lamps = hollow.opened(pieces), hollow.lamps_left(lamps)
    heavy = {}
    for name, grp, lay, mat, g, M, _ in pieces:
        heavy[(lay, name, mat)] = heavy.get((lay, name, mat), 0) + g.tris
    print('GATHERED in %.0f s of the processor' % time.process_time(), flush=True)
    print('PIECES %d; most triangles: %s' % (len(pieces), ', '.join('%s %d' % (' '.join(k), n) for k, n in sorted(heavy.items(), key=lambda kv: -kv[1])[:24])), flush=True)
    solid = [p for p in pieces if p[0] not in ('ground', 'line', 'wisps') and p[3] != 'lit-beam']
    trees = {lay: tree_of([(p[4], p[5]) for p in solid if p[2] in ('shell', lay)]) for lay in tkit.LAYERS}
    TREES.update({id(t): i for i, t in enumerate(trees.values())})
    for lay in only_layers:
        glb = Glb()
        parts, laid = write_layer(glb, [p for p in pieces if p[2] == lay and p[3] != 'lit-beam'], trees[lay])
        glb.extras['lamps'] = [[p, key, watts, name] for l, p, key, watts, name in lamps if l == lay]
        size, n = write_cast(glb, os.path.join(out, 'town-%s.glb' % lay), lay)
        print('WROTE town-%s.glb %d bytes, %d parts laid %d times, figures %d triangles, %d lamps' % (lay, size, parts, laid, n, len(glb.extras['lamps'])), flush=True)
        if KEEPS:
            with open(KEEPS, 'wb') as f:
                pickle.dump(SPOTS, f)


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
