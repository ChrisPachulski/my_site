# The doors of the gate's two towers, for interiors/hollow.py (rooms.py leaves): a guard-room's, two leaves of four oak boards each on two strap hinges, ledged and braced
# behind. civic.py cuts the way they hang in and lays the stone round it (GUARD, guard_door()).
#
# And opened(): the gate house stands so near that the foot and the band of its long south wall reach 0.75 m into the east tower, and the end of its back wing 8 cm through the far wall. interiors/hollow.py takes a face out of a room
# by where its middle is, and the middle of these is far outside: they are cut where the room begins, and hollow.py then takes what is inside.
#
# Both pairs are made of one leaf: its boards and nails differ by a seed, so that neither pair is the other's copy.
import math

import bmesh
import numpy as np

import civic
import tkit
from tkit import TAU, geo, lathe, place, shift, turn

FACE, BOARD = -0.385, 0.045                                          # as interiors/hollow.py hangs its own


def leaf(seed):
    """One leaf as {material: [Geo]}: x from its jamb toward the middle, y over the sill's foot, z out of the wall."""
    from interiors.hollow import bar, hoop, nail, plate
    r = tkit.rng(('guard-leaf', seed))
    wide, foot, head, back = civic.GUARD['w'] / 2 - 0.003, 0.05, civic.GUARD['head'] - civic.GUARD['foot'] - 0.012, FACE - BOARD + 0.004
    out = {}

    def add(mat, *geos):
        out.setdefault('stone-' + mat, []).extend(geos)
    share = np.array([0.8 + 0.45 * r.random() for _ in range(4)])
    at = 0.008 + np.concatenate([[0], np.cumsum(share / share.sum())]) * (wide - 0.008)
    for i in range(4):
        z, low = FACE - 0.007 * r.random(), foot + 0.012 * r.random()
        lean = 0.004 * (r.random() - 0.5)
        add('timber', plate([(at[i] + 0.002, low), (at[i + 1] - 0.002, low + 0.006 * r.random()), (at[i + 1] - 0.002 + lean, head), (at[i] + 0.002 + lean, head)], z - BOARD, z, 0.006))
        if i:                                                          # a tongue in each joint: no light comes through
            q = [(at[i] + s * 0.018, y, back - 0.002) for s, y in ((-1, foot + 0.02), (1, foot + 0.02), (1, head - 0.01), (-1, head - 0.01))]
            add('timber-dark', tkit.Geo(np.array(q + q), np.array([0, 1, 2, 3, 7, 6, 5, 4]), np.array([4, 4])))
    straps = (0.48, 1.86)
    for y in (*straps, 1.17):
        add('timber-dark', bar(np.array([0.035, y]), np.array([wide - 0.03, y + 0.006]), 0.14, back - 0.046, back))
    add('timber-dark', bar(np.array([0.09, straps[0] + 0.11]), np.array([wide - 0.12, straps[1] - 0.11]), 0.12, back - 0.042, back))
    for y in straps:                                                   # a strap that tapers to a spear's point
        add('iron', plate([(0.010, y - 0.036), (0.42, y - 0.022), (0.455, y - 0.044), (0.555, y), (0.455, y + 0.044), (0.42, y + 0.022), (0.010, y + 0.036)], FACE - 0.008, FACE + 0.012, 0.004, back=False))
        add('iron', *[nail(x, y, FACE + 0.011, 0.015) for x in (0.06, 0.20, 0.34, 0.48)])
        add('iron', geo(tkit.cylinder(0.017, 0.12, (0.004, y, -0.436), 6)))
    add('iron', *[nail((at[i] + at[i + 1]) / 2 + 0.02 * (r.random() - 0.5), 1.17 + 0.03 * (-1) ** i, FACE - 0.004, 0.016) for i in range(4)])
    px, py, hoop_ = wide - 0.13, 1.17, 0.058 + 0.006 * r.random()
    add('bronze', geo(turn(lathe([(0.0, 0.034), (0.024, 0.030), (0.046, 0.013), (0.066, 0.010), (0.070, 0.0)][::-1], 14), 'x', 90)).xf(shift(px, py, FACE + 0.001)))
    add('bronze', hoop([(px + hoop_ * math.sin(a), py - 0.052 + hoop_ * math.cos(a), FACE + 0.026 + 0.014 * math.cos(a)) for a in (TAU * k / 14 for k in range(14))], (px, py - 0.052, FACE + 0.026), 0.0078))
    return out


def pair(side):
    """[(k, layer, material, Geo, M)] for the east tower's (1) or the west's (-1): k 0 for the leaf at the lower z."""
    F = place(side * 2.6, civic.GUARD['foot'], 152.0 + civic.GUARD['mid'], -90 * side)
    out = []
    for hand in (-1, 1):                                               # which jamb it hangs from, in the front's own frame
        L = np.diag([-float(hand), 1.0, 1.0, 1.0])
        L[0, 3] = hand * civic.GUARD['w'] / 2
        made = leaf((side, hand))
        if hand < 0:                                                   # and one of them laps over the other where they meet
            from interiors.hollow import plate
            w = civic.GUARD['w'] / 2
            made['stone-timber'].append(plate([(w - 0.028, 0.06), (w + 0.026, 0.06), (w + 0.026, 2.28), (w - 0.028, 2.28)], FACE - 0.006, FACE + 0.013, 0.005, back=False))
        k = int((hand > 0) == (side > 0))
        out += [(k, 'shell', mat, tkit.merge([g.xf(L) for g in geos]), F) for mat, geos in made.items()]
    return out


def watch_door():
    return pair(1)


def customs_door():
    return pair(-1)


OWN = 'gate'                                                         # the towers' own pieces, which are cut to the room already
GROUND = -0.45                                                       # as interiors/hollow.py has it


def cut_at(p, room):
    """A piece of a neighbour with its faces parted along the room's sides and its top."""
    name, grp, lay, mat, g, M, laid = p
    (x0, x1, z0, z1), top = room['room'], room['top'] + room['floor'] + GROUND
    V = g.V @ M[:3, :3].T + M[:3, 3]
    lo, hi = V.min(axis=0), V.max(axis=0)
    if type(g) is not tkit.Geo or hi[0] < x0 or lo[0] > x1 or hi[2] < z0 or lo[2] > z1 or lo[1] > top:
        return p
    bm = tkit.to_bm(tkit.Geo(V, g.L, g.C))
    for co, no in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1)), ((0, top, 0), (0, 1, 0))):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    parted = len(bm.faces)
    low = room['floor'] + GROUND + 0.03                                 # and what is then in the room goes, also what is nearer to its walls than hollow.py looks
    mids = [(f, f.calc_center_median()) for f in bm.faces]
    bmesh.ops.delete(bm, geom=[f for f, c in mids if x0 - 1e-4 < c.x < x1 + 1e-4 and z0 - 1e-4 < c.z < z1 + 1e-4 and low < c.y < top], context='FACES')
    if parted == len(g.C) == len(bm.faces):
        bm.free()
        return p
    if not bm.faces:
        return None
    for f in bm.faces:
        f.material_index = tkit.OPEN                                    # each face keeps its own way: geo() would guess a flat sheet's, and turned the street's whole ground face down
    cut = tkit.geo(bm)
    print('CUT %s %s %s: %d faces were %d' % (name, lay, mat, len(cut.C), len(g.C)), flush=True)
    back = np.linalg.inv(M)
    return (name, grp, lay, mat, tkit.Geo(cut.V @ back[:3, :3].T + back[:3, 3], cut.L, cut.C), M, laid)


def install():
    """Before hollow.py opens the south."""
    from interiors import hollow
    from interiors.rooms import ROOMS
    was = hollow.opened

    def cleared(pieces):
        kept = (p if p[0].startswith(OWN) or p[1].startswith('door-') else cut_at(p, ROOMS['watch']) for p in pieces)
        return [p for p in kept if p is not None]

    def opened(pieces, which=None):
        if which != 'south':
            return was(pieces, which)
        return cleared(was(cleared(pieces), which))      # before, for what it takes out by where a face's middle is; after, for what it has made of the gate house's back
    hollow.opened = opened
