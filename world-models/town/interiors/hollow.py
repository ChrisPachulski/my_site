# Opens up a building of the forecourt that a visitor walks into (rooms.py ROOMS), for export_site.py: what filled it is taken out, what
# stood across its way in is cut, and two timber leaves are hung there. It works on whole pieces, whatever model they came from, so a
# house's generator knows nothing of its room.
#
#   pieces = hollow.opened(pieces, which)       pieces as gather() gives them, or gather_district() for a district's (which: its id; None, the forecourt)
#   lamps = hollow.lamps_left(lamps, which)
#
# A district's leaves are written by export_site.py hung(), each group a mesh of its own, whatever its district does to the rest of its pieces.
#
# A door need not be an arch, nor its room level with the ground outside (rooms.py square, floor): heights here are over the room's floor. Where
# the building's model hangs its doors already (leaves: 'own'), those are its leaves, hung as deep in the wall as the timber ones are. Where its
# maker has doors made to be hung here (leaves: 'module:function'), that gives them, and the frame round them: [(k, layer, material, Geo, 4x4 in the
# plan's frame)], k 0 or 1 as below, None for the frame. One of them may be a register's alone, and one leaf may fill the whole way in.
#
# The leaves are drawn shut, each a group of its own: door-<id>-0 is the one at the lower x or z, door-<id>-1 the other. The site swings
# each about the upright line where the wall's inner face meets its jamb.
#
# All of it is worked out in the front's own frame, whichever way the front looks: x along the front from the middle of the opening (toward
# the site's +x or +z), y over the ground, z out of the wall, so what is inside is at z < 0.
#
# A room taller than one storey goes on up into the roof or the spire over its walls (rooms.py loft): of that only the faces that look down go.
#
# The site draws walls from the front only. What looks out of the building may therefore stay where it is, and hides nothing from inside.
import importlib
import math

import bmesh
import numpy as np

import tkit
from interiors.rooms import ROOMS

GROUND = -0.45                                               # the town's ground in the site's frame, as export_site.py has it
WAYS = {'west': ((0, 0, 1), (-1, 0, 0)), 'east': ((0, 0, 1), (1, 0, 0)), 'south': ((1, 0, 0), (0, 0, 1)), 'north': ((1, 0, 0), (0, 0, -1))}      # along the front, and out of it
LINING = 0.06                                                # what lined the opening starts this far before the wall's inner face
STAND = 0.3                                                  # a weed this near the wall is in the way of whoever goes in
RETURN = 0.25                                                # the plinth ends in a corner stone this long at each jamb
FLOOR = 0.004                                                # lower than this is the street's own paving
WEEDS = ('stone-blade', 'stone-sprig', 'stone-frond', 'stone-needle')
SAWN = 0.365                                                 # behind this the reveal is clear, for the leaves to hang in
SILL = 0.03                                                  # the threshold's top
FACE = -0.385                                                # the leaves' boards, their outer side
BOARD = 0.045
MOST = 3500                                                  # triangles a pair of leaves
LEAVES = ('stone-bronze', 'stone-gold')                      # what a building's own doors are made of: their leaves, and what is set on them


# -- the front's own frame

class Front:
    def __init__(self, room):
        door = room['door']
        along, out = (np.array(v, dtype=float) for v in WAYS[door['faces']])
        self.B = np.eye(4)
        self.B[:3, 0], self.B[:3, 1], self.B[:3, 2] = along, (0, 1, 0), out
        self.B[:3, 3] = along * door['mid'] + np.abs(out) * door['front'] + np.array([0, GROUND + room.get('floor', 0.0), 0])
        self.inv = np.linalg.inv(self.B)
        self.hand = float(np.sign(np.linalg.det(self.B[:3, :3])))                    # -1 for north and east, whose frame turns the other way: a face's corners do too
        self.half, self.spring, self.deep = door['w'] / 2, door['spring'], abs(door['inner'] - door['front'])
        self.square, self.own = door.get('square', False), door.get('leaves') == 'own'
        self.made = door['leaves'] if ':' in door.get('leaves', '') else None
        self.crown = self.spring + (0 if self.square else self.half)
        x0, x1, z0, z1 = room['room']
        ends = np.array([[x, GROUND, z, 1.0] for x in (x0, x1) for z in (z0, z1)]) @ self.inv.T
        self.u0, self.u1, self.far = ends[:, 0].min(), ends[:, 0].max(), ends[:, 2].min()
        self.top, self.cut, self.blind = room['top'], room.get('cut', 0.0), room.get('blind')
        self.windows = [(a - door['mid'], b - door['mid'], y0, y1) for a, b, y0, y1 in room['windows']]
        self.loft = room.get('loft', {})

    def into(self, g, M):
        return g.V @ (self.inv @ M)[:3, :3].T + (self.inv @ M)[:3, 3]

    def within(self, P, start, low=FLOOR):
        """Which of these spots are in the room's volume, taken from start (z) inward."""
        return (P[:, 0] > self.u0) & (P[:, 0] < self.u1) & (P[:, 1] > low) & (P[:, 1] < self.top) & (P[:, 2] < start) & (P[:, 2] > self.far)

    def aloft(self, P, lay):
        """Which of these spots are over the walls, in what the room reaches up into there: a roof or a spire, which a register has to itself."""
        y, half = np.array(self.loft[lay], dtype=float).T
        reach = np.interp(P[:, 1], y, half)
        return (P[:, 1] >= y[0]) & (P[:, 1] <= y[-1]) & (np.abs(P[:, 0] - (self.u0 + self.u1) / 2) < reach) & (np.abs(P[:, 2] - (self.far - self.deep) / 2) < reach)

    def way(self, P, less=0.0, side=0.0, low=FLOOR, out=STAND):
        """Which are in the way in: under the arch and before the room, less that much of its head and side of its jambs."""
        x, y = P[:, 0], P[:, 1]
        r = self.half - less
        under = (np.abs(x) < self.half - side) & ((y < self.spring - (less if self.square else 0)) | (not self.square and np.hypot(x, y - self.spring) < r))
        return under & (y > low) & (P[:, 2] < out) & (P[:, 2] > -self.deep - 0.2)


def middles(V, g):
    starts = np.concatenate([[0], np.cumsum(g.C)[:-1]]).astype(int)
    return np.array([V[g.L[a:a + c]].mean(axis=0) for a, c in zip(starts, g.C)])


def looks(V, g, hand=1.0):
    """The way each face looks. hand: of the frame its spots are in (Front.hand)."""
    starts, out = np.concatenate([[0], np.cumsum(g.C)[:-1]]).astype(int), []
    for a, c in zip(starts, g.C):
        P = V[g.L[a:a + c]]
        n = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, c - 1))
        out.append(hand * n / (np.linalg.norm(n) or 1.0))
    return np.array(out)


def less(g, keep, V=None):
    """A Geo with only the faces in keep, or None."""
    if not keep.any():
        return None
    starts = np.concatenate([[0], np.cumsum(g.C)[:-1]]).astype(int)
    L = np.concatenate([g.L[a:a + c] for a, c, k in zip(starts, g.C, keep) if k])
    used, at = np.unique(L, return_inverse=True)
    return tkit.Geo((g.V if V is None else V)[used], at.ravel(), g.C[keep])


# -- what goes

def closed(bm):
    bmesh.ops.edgeloop_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
    return bm


def clip(g, *planes):
    """A solid less what is past each plane (a spot on it, the way that goes), closed again where it was cut."""
    bm = tkit.to_bm(g)
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        closed(bm)
    return tkit.geo(bm)


def parted(g, reach):
    """A moulding that runs along the front, less what of it is nearer the opening's middle than reach. Its runs round the other sides are left."""
    bm = tkit.to_bm(g)
    for s in (-1, 1):
        front = [f for f in bm.faces if all(v.co.z > -1.0 for v in f.verts)]
        some = {e for f in front for e in f.edges} | {v for f in front for v in f.verts}
        bmesh.ops.bisect_plane(bm, geom=front + list(some), plane_co=(s * reach, 0, 0), plane_no=(1, 0, 0))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) < reach and all(v.co.z > -1.0 for v in f.verts)], context='FACES')
    return tkit.geo(closed(bm))


def across(F, V, g):
    """Whether it stands across the way in. A long face has its middle elsewhere, and a wall's over an arch has it in the opening: so
    each is cut at the opening's edges, and taken by triangles."""
    bm = tkit.to_bm(tkit.Geo(V, g.L, g.C))
    for co, no in (((-F.half, 0, 0), (1, 0, 0)), ((0, 0, 0), (1, 0, 0)), ((F.half, 0, 0), (1, 0, 0)), ((0, F.spring, 0), (0, 1, 0))):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    mid = np.array([f.calc_center_median()[:] for f in bm.faces]).reshape(-1, 3)
    bm.free()
    return F.way(mid, less=0.03, side=0.07).any()


def spans(F, V):
    """Whether it runs over the whole width of the way in, low enough to trip on."""
    front = V[V[:, 2] > -1.0]
    return len(front) and front[:, 0].min() < -F.half - RETURN and front[:, 0].max() > F.half + RETURN and front[:, 1].max() < 1.0


def apart(g):
    """A Geo as the solids it was joined from."""
    bm, out = tkit.to_bm(g), []
    left = set(bm.verts)
    for first in bm.verts[:]:                                            # in the order they were made: a set hands them out by where they lie in memory, another way each build
        if first not in left:
            continue
        left.discard(first)
        some, todo = set(), [first]
        while todo:
            v = todo.pop()
            some.add(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in left:
                    left.discard(w)
                    todo.append(w)
        verts = sorted(some, key=lambda v: v.index)
        at = {v: i for i, v in enumerate(verts)}
        faces = [f for f in bm.faces if f.verts[0] in some]
        out.append(tkit.Geo(np.array([v.co[:] for v in verts]), np.array([at[v] for f in faces for v in f.verts], dtype=np.int64), np.array([len(f.verts) for f in faces], dtype=np.int64)))
    bm.free()
    return out


def unsilled(F, V, g):
    """A door's stone frame less its sill between the jambs, whose ends stay under them; or None, if that is not all that lies across the way in."""
    out = []
    for one in apart(tkit.Geo(V, g.L, g.C)):
        if not across(F, one.V, one):
            out.append(one)
        elif one.V[:, 1].max() < 0.2:
            out += [clip(one, ((s * (F.half - 0.002), 0, 0), (-s, 0, 0))) for s in (-1, 1)]
        else:
            return None
    return tkit.merge(out)


def hollowed(F, p, plinths, hung):
    """What is left of a piece: a list of pieces. hung: takes the building's own doors."""
    name, grp, lay, mat, g, M, laid = p
    V = F.into(g, M)
    lo, hi = V.min(axis=0), V.max(axis=0)
    if F.own and mat in LEAVES and max(-lo[0], hi[0]) < F.half and lo[1] > -0.05 and hi[1] < F.crown and lo[2] > -0.3 and hi[2] < 0.3:
        hung.append((lay, mat, tkit.Geo(V, g.L, g.C)))
        return []
    if lay in F.loft and type(g) in (tkit.Geo, tkit.Scattered) and hi[1] > F.loft[lay][0][0] and name != 'ground':      # under a roof only what looks down goes: what looks up and out is the building's own, seen from the street
        gone = F.aloft(middles(V, g), lay) & (looks(V, g, F.hand)[:, 1] < -0.02)
        if gone.all():
            return []
        if gone.any():
            g = less(g, ~gone)
            p = (name, grp, lay, mat, g, M, laid)
            V = F.into(g, M)
            lo, hi = V.min(axis=0), V.max(axis=0)
    if name == 'ground' or lo[0] > F.u1 + F.cut or hi[0] < F.u0 - F.cut or lo[1] > F.top + 0.4 or lo[2] > STAND or hi[2] < F.far - F.cut or hi[1] < FLOOR:
        return [p]
    pane = (mat.startswith('lit-') or mat == 'stone-dark') and hi[2] - lo[2] < 0.1
    if pane:
        for a, b, y0, y1 in F.windows:
            if lo[0] > a - 0.2 and hi[0] < b + 0.2 and lo[1] > y0 - 0.2 and hi[1] < y1 + 0.2 and lo[2] > -F.deep - LINING:
                return [(name, grp, lay, mat, less(g, looks(V, g, F.hand)[:, 2] > -0.5), M, laid)]
        if -F.deep - 0.2 < hi[2] <= -F.deep and not F.way(V.mean(axis=0)[None], out=0).any():      # the dark behind a door's boards: only what looks out, at the wall's inner face
            back = V + [0, 0, 0.01 - F.deep - hi[2]]
            return [(name, grp, lay, mat, less(g, looks(V, g, F.hand)[:, 2] > 0.5, back), F.B, False)]
    if (F.within(V, LINING - F.deep, -0.06) | F.way(V, -0.002, -0.002, -0.06)).all():
        return []
    foot = np.array([[(lo[0] + hi[0]) / 2, lo[1] + 0.02, (lo[2] + hi[2]) / 2]])
    if mat.startswith(WEEDS) and F.way(foot).any() and lo[1] < 0.5:
        return []
    if type(g) not in (tkit.Geo, tkit.Scattered):             # it knows its own normals: whole or not at all
        return [p]
    mid = middles(V, g)
    gone = F.within(mid, 0.001 - F.deep)
    if F.cut:                                                  # a wall's inner face stands before the niche cut in it
        n, on = looks(V, g, F.hand), (mid[:, 1] > FLOOR) & (mid[:, 1] < F.top + 1.6) & (mid[:, 0] > F.u0 - F.cut) & (mid[:, 0] < F.u1 + F.cut) & (mid[:, 2] > F.far - F.cut) & (mid[:, 2] < -F.deep)
        gone |= on & (((mid[:, 2] < F.far + 0.05) & (n[:, 2] > 0.7)) | ((mid[:, 0] < F.u0 + 0.05) & (n[:, 0] > 0.7)) | ((mid[:, 0] > F.u1 - 0.05) & (n[:, 0] < -0.7)))
    if mat == 'stone-dark' and hi[2] - lo[2] > 1.0:                                  # and the lids over the room, which are wider than it
        gone |= (np.abs(looks(V, g, F.hand)[:, 1]) > 0.5) & F.within(np.stack([mid[:, 0], np.full(len(mid), 1.0), mid[:, 2]], axis=1), 0)
    if gone.any():
        g = less(g, ~gone)
        if g is None:
            return []
        p = (name, grp, lay, mat, g, M, laid)
        V = F.into(g, M)
        lo, hi = V.min(axis=0), V.max(axis=0)
    if lo[0] > F.half or hi[0] < -F.half or lo[1] > F.crown:
        return [p]
    own = tkit.Geo(V, g.L, g.C)
    if spans(F, V) and across(F, V, g):
        plinths.append((name, grp, lay, mat, hi[1], V[V[:, 2] > -1.0][:, 2].max()))
        return [(name, grp, lay, mat, parted(own, F.half + RETURN), F.B, False)]
    if hi[0] - lo[0] < 1.0 and lo[2] < -SAWN - 0.02 and F.way(V, 0.03, 0.02, out=-SAWN).any():       # an impost stands out from the jamb where a leaf hangs: it is sawn back
        s = math.copysign(1.0, lo[0] + hi[0])
        return [(name, grp, lay, mat, tkit.merge([clip(own, ((0, 0, -SAWN), (0, 0, -1))), clip(own, ((0, 0, -SAWN), (0, 0, 1)), ((s * F.half, 0, 0), (-s, 0, 0)))]), F.B, False)]
    if across(F, V, g):
        if mat.startswith(WEEDS):                              # its foot is beside the way, and it leans in
            return []
        rest = unsilled(F, V, g) if F.square else None
        if rest is not None:
            return [(name, grp, lay, mat, rest, F.B, False)]
        raise SystemExit('hollow.py: %s %s %s stands across the way in, and is neither a plinth nor a weed' % (name, lay, mat))
    return [p]


# -- what comes instead

def corner_stones(F, h, out):
    """The plinth's end at each jamb: a stone that turns into the reveal. The wall itself starts over the plinth, so it is the reveal's foot too."""
    outline = [(out, -0.05), (out, h - 0.08), (out - 0.04, h), (-F.deep, h), (-F.deep, -0.05)]
    return [tkit.geo(tkit.prism(outline, *sorted((s * (F.half - 0.004), s * (F.half + RETURN))), 'x', bevel=0.008)) for s in (-1, 1)]


def threshold(F):
    """A travertine sill, hollowed where feet have gone, most of all at its front edge."""
    X = np.linspace(-F.half, F.half, 15)
    rows = [(0.14, -0.05, 0.0), (0.14, SILL - 0.017, 0.7), (0.122, SILL, 1.0), (-0.05, SILL, 0.75), (-0.33, SILL, 0.9), (-F.deep - 0.04, SILL, 0.6), (-F.deep - 0.04, -0.05, 0.0)]
    V = [(x, y - 0.016 * worn * math.exp(-((x - 0.12) / 0.62) ** 2), z) for z, y, worn in rows for x in X]
    n = len(X)
    L = [i for r in range(len(rows) - 1) for k in range(n - 1) for i in (r * n + k, r * n + k + 1, (r + 1) * n + k + 1, (r + 1) * n + k)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64))


def inset(poly, by):
    """A polygon (counter-clockwise) drawn in by that much all round."""
    P = np.array(poly, dtype=float)
    a, b = P - np.roll(P, 1, axis=0), np.roll(P, -1, axis=0) - P
    na, nb = (np.stack([-d[:, 1], d[:, 0]], axis=1) / np.linalg.norm(d, axis=1)[:, None] for d in (a, b))
    m = na + nb
    return P + m * (by / np.maximum(0.35, 1.0 + (na * nb).sum(axis=1)))[:, None]


def plate(poly, z0, z1, bevel, back=True):
    """A flat piece, its outline (x, y) counter-clockwise as seen from outside, from z0 to z1, its arrises taken off. back=False: nailed on, its
    sides splayed and nothing behind."""
    P, Q, n = np.array(poly, dtype=float), inset(poly, bevel), len(poly)
    rings = [(Q, z0), (P, z0 + bevel), (P, z1 - bevel), (Q, z1)] if back else [(P, z0), (Q, z1)]
    V = np.concatenate([np.column_stack([R, np.full(n, z)]) for R, z in rings])
    L, C = [], []
    for r in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            L += [r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i]
            C.append(4)
    L += range((len(rings) - 1) * n, len(rings) * n)
    C.append(n)
    if back:
        L += range(n - 1, -1, -1)
        C.append(n)
    return tkit.Geo(V, np.array(L, dtype=np.int64), np.array(C, dtype=np.int64))


def bar(a, b, wide, z0, z1, bevel=0.008):
    """A squared timber from a to b, (x, y) each."""
    d = np.array(b, dtype=float) - a
    n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * wide / 2
    return plate([a - n, b - n, b + n, a + n], z0, z1, bevel)


def nail(x, y, z, r=0.017):
    """A forged nail's domed head: a low cone, whose shading runs over its ribs (export_site.py corners()) and rounds it."""
    V = [(x + r * math.cos(a), y + r * math.sin(a), z) for a in (tkit.TAU * k / 8 + x for k in range(8))] + [(x, y, z + 0.72 * r)]
    return tkit.Geo(np.array(V), np.array([i for k in range(8) for i in (k, (k + 1) % 8, 8)], dtype=np.int64), np.full(8, 3, dtype=np.int64))


STRAP = [(0.0, 0.042), (0.10, 0.042), (0.93, 0.019), (1.00, 0.016), (1.05, 0.058), (1.115, 0.078), (1.165, 0.060), (1.115, 0.040), (1.105, 0.020), (1.27, 0.0)]     # half a strap hinge, tapering to a fleur


def leaf(F, seed, n, laps=False):
    """One leaf as {material: [Geo]}: x from its jamb toward the middle, y over the ground, z out of the wall. laps: it has the strip that covers the joint."""
    r = tkit.rng(('leaf', seed))
    wide = F.half - 0.003
    start, foot = 0.008, SILL + 0.02
    face = lambda a, n: math.cos(math.pi / 2 / n) / math.cos(a % (math.pi / n) - math.pi / 2 / n)      # an arch cut in n flats, against its circle
    stones = 11 if 2 * F.half < 3.2 else 15                                                            # parts.py arch_dress()

    def arc(a):
        rho = F.half * min(face(a, 16), face(a, stones)) - 0.008
        return F.half - rho * math.cos(a), F.spring + rho * math.sin(a)
    curve = [arc(a) for a in np.linspace(0, math.pi / 2, 181)]

    def head(x):
        return float(np.interp(x, [c[0] for c in curve], [c[1] for c in curve]))
    kinks = [arc(math.pi * k / stones) for k in range(1, stones // 2 + 1)]
    out = {}

    def add(mat, *geos):
        out.setdefault('stone-' + mat, []).extend(geos)

    # The boards: n of uneven width, the joints between them not quite upright, none quite level with the next.
    share = np.array([0.8 + 0.45 * r.random() for _ in range(n)])
    at = start + np.concatenate([[0], np.cumsum(share / share.sum())]) * (wide - start)
    lean = [0.0] + [0.012 * (r.random() - 0.5) for _ in range(n - 1)] + [0.0]
    joint = lambda i, y: at[i] + lean[i] * (y / F.crown - 0.5)
    fronts = []
    for i in range(n):
        gap = [0.0 if e in (0, n) else 0.0015 + 0.0015 * r.random() for e in (i, i + 1)]
        ya, yb = head(at[i]), head(at[i + 1])
        a, b = joint(i, ya) + gap[0], joint(i + 1, yb) - gap[1]
        low = foot + 0.010 * r.random()
        top = [(b, head(b))] + [k for k in reversed(kinks) if a + 0.03 < k[0] < b - 0.03] + [(a, head(a) if i else F.spring + 0.002)]
        z = FACE + 0.004 - 0.010 * r.random()
        fronts.append(z)
        add('timber', plate([(joint(i, 0) + gap[0], low + 0.004 * r.random()), (joint(i + 1, 0) - gap[1], low), *top], z - BOARD, z, 0.006))
        if i:                                                                        # a loose tongue in each joint: no light comes through
            m, w0, w1 = FACE - BOARD / 2, 0.016, min(head(at[i] - 0.016), head(at[i] + 0.016)) - 0.012
            q = [(at[i] - w0, foot + 0.02, m), (at[i] + w0, foot + 0.02, m), (at[i] + w0, w1, m), (at[i] - w0, w1, m)]
            add('timber-dark', tkit.Geo(np.array(q + q), np.array([0, 1, 2, 3, 7, 6, 5, 4]), np.array([4, 4])))
    z_at = lambda x: fronts[min(n - 1, max(0, int(np.searchsorted(at, x)) - 1))]

    # Behind: three ledges and a brace that carries the free end down to the lowest hinge. The top one lies in the arch's head.
    back = FACE - BOARD + 0.004
    straps, ledges = (0.66, 1.42, min(2.03, F.spring - 0.24)), None
    over = F.spring + 0.38 * F.half
    ledges = [(straps[0], start + 0.03), (straps[2], start + 0.03), (over, next(c[0] for c in curve if c[1] > over + 0.11))]
    for y, x in ledges:
        add('timber-dark', bar(np.array([x, y]), np.array([wide - 0.03, y + 0.006]), 0.15, back - 0.050, back))
    add('timber-dark', bar(np.array([0.10, straps[0] + 0.12]), np.array([wide - 0.16, straps[2] - 0.12]), 0.14, back - 0.046, back))

    # Outside: the hinges' straps, each nailed through, and a row of nails into every ledge, one a board and by turns over and under.
    iron = FACE - 0.006
    scale = min(1.0, (wide - 0.4) / 1.29)
    for y in straps:
        half = [(0.012 + x * scale, h) for x, h in STRAP]
        add('iron', plate([(x, y - h) for x, h in half] + [(x, y + h) for x, h in half[-2::-1]], iron, FACE + 0.012, 0.003, back=False))
        add('iron', *[nail(0.012 + x * scale, y, FACE + 0.011, 0.015) for x in (0.05, 0.28, 0.55, 0.80, 1.09)])
        # Its knuckle, bent round the boards' edge to the pin: with the leaf standing open the edge is seen, and a pin alone hung in the air.
        eye = -F.deep + 0.014
        add('iron', tkit.geo(tkit.cylinder(0.017, 0.13, (0.004, y, eye), 6)), tkit.geo(tkit.block(-0.014, 0.052, y - 0.034, y + 0.034, eye - 0.018, FACE - BOARD + 0.004, bevel=0)))
    for k, (y, x0) in enumerate([*ledges, (straps[1], 0)]):
        for i in range(n):
            x = (at[i] + at[i + 1]) / 2 + 0.02 * (r.random() - 0.5)
            if x > x0 + 0.03:
                off = 0.0 if k == 2 else (0.105 if 0.98 < (x - 0.012) / scale < 1.20 else 0.066) * (-1) ** i      # clear of the fleur
                add('iron', nail(x, y + off + 0.008 * (r.random() - 0.5), z_at(x) - 0.001))

    # The foot: a plain rail across it, of paler wood than the boards and worn low where boots have been. (Of iron it was a black band to whoever stood inside.)
    x0, x1 = start + 0.012, wide - 0.040
    across_ = np.linspace(x0, x1, 7)
    low = [(x, foot + 0.016 + 0.012 * r.random() * (0.3 + x / wide)) for x in across_]
    add('wood-worn', plate(low + [(x1, 0.318), (x0, 0.322)], iron, FACE + 0.018, 0.009, back=False))
    add('iron', *[nail(x, 0.262 - 0.115 * (i % 2), FACE + 0.017, 0.014) for i, x in enumerate(np.linspace(x0 + 0.06, x1 - 0.06, 7))])

    # Where the two meet a cover strip is nailed on one of them, over the other's edge: no light comes through. They swing alike, so it is never in the way.
    if laps:
        y1 = head(wide - 0.030) - 0.006
        add('timber', plate([(wide - 0.030, foot + 0.006), (wide + 0.030, foot + 0.006), (wide + 0.030, y1), (wide - 0.030, y1)], iron, FACE + 0.015, 0.006, back=False))
        add('iron', *[nail(wide, foot + 0.12 + (y1 - foot - 0.24) * i / 6, FACE + 0.014, 0.011) for i in range(7)])

    # The pull: a ring through a boss's lip, hanging a little out from the boards.
    # Each is forged a little wider or narrower: three alike would be written as a part laid three times, and that part stays shut when the leaf swings.
    px, py, hoop_ = wide - 0.20, 1.15, 0.070 + 0.008 * r.random()
    boss = tkit.geo(tkit.lathe([(0.0, 0.0), (0.082, 0.0), (0.078, 0.012), (0.052, 0.018), (0.040, 0.034), (0.0, 0.042)], 14)).xf(tkit.shift(px, py, FACE + 0.001) @ tkit.rot('x', 90))
    ring = [(px + hoop_ * math.sin(a), py - 0.062 + hoop_ * math.cos(a), FACE + 0.027 + 0.018 * math.cos(a)) for a in (tkit.TAU * k / 16 for k in range(16))]
    add('bronze', boss, hoop(ring, (px, py - 0.062, FACE + 0.027), 0.0085))

    # Inside: the keeps a draw-bar drops into.
    hook = [(back, 1.33), (back, 1.09), (back - 0.115, 1.09), (back - 0.115, 1.24), (back - 0.103, 1.24), (back - 0.103, 1.102), (back - 0.012, 1.102), (back - 0.012, 1.33)]
    for x in (0.26, wide - 0.28):
        add('iron', tkit.geo(tkit.prism(hook, x - 0.027, x + 0.027, 'x')))
    return out


def own_leaves(F, id_, hung):
    """The building's own doors as leaves() gives them: set back in the wall, and framed behind, where whoever is inside sees them."""
    out = []
    for k, s in enumerate((-1.0, 1.0)):
        by = {}
        for _, mat, g in hung:
            if s * g.V[:, 0].mean() > 0:
                by.setdefault(mat, []).append(g)
        face = max(g.V[:, 2].max() for g in by[LEAVES[0]])
        back, foot, head = (f(np.concatenate([g.V[:, i] for g in by[LEAVES[0]]])) for f, i in ((np.min, 2), (np.min, 1), (np.max, 1)))
        a, b = 0.012, F.half - 0.012                                                # from its hinge to where the two meet, less the pivot's play
        ribs = [(a, a + 0.13, foot, head), (b - 0.13, b, foot, head)] + [(a, b, y, y + 0.15) for y in (foot, foot + 0.30 * (head - foot), foot + 0.64 * (head - foot), head - 0.15)]
        by[LEAVES[0]] += [tkit.geo(tkit.block(*sorted((s * (F.half - u0), s * (F.half - u1))), y0, y1, back - 0.022, back + 0.004, bevel=0.006)) for u0, u1, y0, y1 in ribs]
        if k == 0:                                                                  # and one of them laps over the other behind, so that no light comes between
            by[LEAVES[0]].append(tkit.geo(tkit.block(-0.05, 0.036, foot, head, back - 0.034, back - 0.022, bevel=0.004)))
        for mat, geos in by.items():
            out.append(('door-' + id_, 'door-%s-%d' % (id_, k), 'shell', mat, tkit.merge(geos).xf(tkit.shift(0, SILL - foot + 0.004, FACE - face + 0.05)), F.B, False))
    print('HOLLOW %s: its own doors are %d triangles' % (id_, sum(p[4].tris for p in out)), flush=True)
    return out


def made_leaves(F, id_):
    """The leaves a building's own maker has for its way in, and what frames them."""
    module, name = F.made.split(':')
    up, out = tkit.shift(0, GROUND, 0), []
    for k, lay, mat, g, M in getattr(importlib.import_module(module), name)():
        out.append((id_ if k is None else 'door-' + id_, id_ if k is None else 'door-%s-%d' % (id_, k), lay, mat, g, up @ np.array(M), False))
    for lay in sorted({p[2] for p in out}):
        n = sum(p[4].tris for p in out if p[2] == lay and p[0].startswith('door-'))
        print('HOLLOW %s: its own maker\'s leaves are %d triangles, %s' % (id_, n, lay), flush=True)
        if n > MOST:
            raise SystemExit('hollow.py: the leaves of %s are over %d triangles' % (id_, MOST))
    return out


def hoop(path, mid, r):
    """A closed ring of round bar."""
    n, V = len(path), []
    P, mid = np.array(path), np.array(mid)
    axis = np.cross(P[0] - mid, P[n // 4] - mid)
    axis /= np.linalg.norm(axis)
    for p in P:
        away = (p - mid) / np.linalg.norm(p - mid)
        V += [p + r * (math.cos(a) * away + math.sin(a) * axis) for a in (tkit.TAU * (k + 0.5) / 4 for k in range(4))]
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    for i in range(n):
        for k in range(4):
            j, m = (i + 1) % n, (k + 1) % 4
            bm.faces.new((vs[i * 4 + k], vs[i * 4 + m], vs[j * 4 + m], vs[j * 4 + k]))
    return tkit.geo(bm)


def leaves(F, id_):
    """The two of them as pieces, one a material: a piece laid three times would be written as a part of its own."""
    out = []
    for k, s in enumerate((1.0, -1.0)):                                              # from the lower jamb up, and from the upper one down
        L = np.diag([s, 1.0, 1.0, 1.0])
        L[0, 3] = -s * F.half
        for mat, geos in leaf(F, (id_, k), 8 - k, laps=k == 0).items():
            out.append(('door-' + id_, 'door-%s-%d' % (id_, k), 'shell', mat, tkit.merge([g.xf(L) for g in geos]), F.B, False))
    n = sum(p[4].tris for p in out)
    print('HOLLOW %s: its leaves are %d triangles' % (id_, n), flush=True)
    if n > MOST:
        raise SystemExit('hollow.py: the leaves of %s are over %d triangles' % (id_, MOST))
    return out


# -- what export_site.py calls

def rooms_of(which):
    return {id_: room for id_, room in ROOMS.items() if room.get('district') == which}


def opened(pieces, which=None):
    for id_, room in rooms_of(which).items():
        F, plinths, hung, out = Front(room), [], [], []
        for p in pieces:
            out.extend(hollowed(F, p, plinths, hung))
        for name, grp, lay, mat, h, off in plinths:
            out.extend((name, grp, lay, mat, g, F.B, False) for g in corner_stones(F, h, off))
        name, grp = plinths[0][:2] if plinths else (id_, next(p[1] for p in out if p[0] == id_))
        out.append((name, grp, 'shell', 'stone-travertine', threshold(F), F.B, False))
        if F.blind:
            a, b, y0, y1 = F.blind
            out.append((name, grp, 'shell', 'stone-dark', tkit.Geo(np.array([(a, y0, -0.02), (b, y0, -0.02), (b, y1, -0.02), (a, y1, -0.02)], dtype=float), np.arange(4), np.array([4])), F.B, False))
        was, now = (sum(p[4].tris for p in ps) for ps in (pieces, out))
        print('HOLLOW %s: %d triangles taken out, %d plinths parted' % (id_, was - now, len(plinths)), flush=True)
        if F.own and not hung:
            raise SystemExit('hollow.py: %s has no doors of its own to hang' % id_)
        pieces = out + (own_leaves(F, id_, hung) if F.own else made_leaves(F, id_) if F.made else leaves(F, id_))
    return pieces


def lamps_left(lamps, which=None):
    fronts = [Front(room) for room in rooms_of(which).values()]
    return [l for l in lamps if not any(F.within((F.inv @ np.array([*l[1], 1.0]))[None, :3], LINING - F.deep).any() for F in fronts)]
