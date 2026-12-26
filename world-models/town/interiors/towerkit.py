# The shell of the gate's two towers (rooms.py 'watch' in the east one, 'customs' in the west), made once: a square room under a vault of four curved sides that close on
# a round-headed shaft to the open air, a slit to the fields in its south wall, the door's own stone. What each room is called by, paints itself with and holds is its own
# script's (watch.py, customs.py).
#
#   kit = Kit(room, plan)            the room's frame and measures; kit.fabric(paints, ...) builds the shell and the light that comes in by its openings
#
# Every place is in the site's frame, metres, y from the room's own floor. s is 1 for the east tower, whose door is to the west of it, -1 for the west one.
import math

import numpy as np

import tkit
from interiors.shapes import lamp, sheet, strip
from tkit import block, geo, lathe, loft, place, prism, shift, tube, turn

SPRING, RISE = 2.78, 1.62                                             # where the vault starts, and how far it would rise if it closed
EYE, TOP = 0.56, 5.5                                                  # half the shaft's width, and its height
SLIT = (6.28, 1.22, 2.10)                                             # the slit's middle (from the gate's middle line), its sill and its head, inside


def mitred(prof, p, q, corners, near=0.22):
    """A moulding along a wall, to the right of its run from p to q; an end that stands in a corner is cut to meet the next wall's, so no edge of it is baked inside stone."""
    P, Q = np.array(p, dtype=float), np.array(q, dtype=float)
    d = (Q - P) / np.linalg.norm(Q - P)
    out = np.array([-d[1], d[0]])
    a, b = (1.0 if tuple(e) in corners else 0.0 for e in (p, q))
    ends = [(P, d, lambda o: a * (o + 0.0015)), (P, d, lambda o: near), (Q, -d, lambda o: near), (Q, -d, lambda o: b * (o + 0.0015))]
    return loft([[(*(lambda w: (w[0], y, w[1]))(E + out * o + way * along(o)),) for o, y in prof] for E, way, along in ends])


class Kit:
    def __init__(self, room, plan):
        self.room, self.plan = room, plan
        self.x0, self.x1, self.z0, self.z1 = plan['room']
        d = plan['door']
        self.s = 1 if d['faces'] == 'west' else -1
        self.near, self.far = (self.x0, self.x1) if self.s > 0 else (self.x1, self.x0)        # the wall with the door, and the one across from it
        self.mid, self.half, self.head = d['mid'], d['w'] / 2, d['spring']
        self.cx, self.cz = (self.x0 + self.x1) / 2, (self.z0 + self.z1) / 2
        self.wx, self.wz = (self.x1 - self.x0) / 2, (self.z1 - self.z0) / 2
        self.lit, self.burning = [], []                               # where the site draws each small flame, and what each gives

    def rng(self, name):
        return tkit.rng((self.room.id, name))

    # frames on the walls: x along the wall to the right of whoever looks at it, y up, z out into the room
    def door_wall(self, z, y=0.0):
        return place(self.near, y, z, 90 * self.s)

    def far_wall(self, z, y=0.0):
        return place(self.far, y, z, -90 * self.s)

    def north(self, x, y=0.0):
        return place(x, y, self.z0, 0)

    def south(self, x, y=0.0):
        return place(x, y, self.z1, 180)

    def curve(self, t, less=0.0):
        """How far in from its wall a side of the vault is, and how high, at t from 0 (its foot) to 1 (the shaft). less: that far under it."""
        a = t * math.acos(EYE / 2.64)
        k, y = 1 - math.cos(a), math.sin(a)
        nx, ny = math.cos(a) / 2.64, math.sin(a) / RISE
        n = math.hypot(nx, ny)
        return 2.64 * k + less * nx / n, SPRING + RISE * y - less * ny / n

    def slit(self):
        return self.s * SLIT[0]

    def fabric(self, wall, floor, vault, view, stone='stone', vaulted=True):
        room, x0, x1, z0, z1 = self.room, self.x0, self.x1, self.z0, self.z1
        room.add(floor, block(x0 - (0.02 if self.s > 0 else 0), x1 + (0.02 if self.s < 0 else 0), -0.05, 0.0, z0, z1, bevel=0), mapped=True, only=[(0, 1, 0)])
        up = SPRING + 0.02
        room.add(wall, block(x0, x1, 0, up, z0 - 0.1, z0, bevel=0), mapped=True, only=[(0, 0, 1)])
        fx = (self.far, self.far + 0.1 * self.s)
        room.add(wall, block(min(fx), max(fx), 0, up, z0, z1, bevel=0), mapped=True, only=[(-self.s, 0, 0)])
        m, h = self.mid, self.half
        room.add(wall, sheet([(z0, 0), (m - h, 0), (m - h, self.head), (m + h, self.head), (m + h, 0), (z1, 0), (z1, up), (z0, up)], [], lambda u, v: (self.near, v, u), (self.s, 0, 0)), mapped=True)
        # The south wall, and the slit through it: wide inside, a hand's breadth at its outer end.
        cx, sill, top = self.slit(), SLIT[1], SLIT[2]
        w, arch = 0.36, [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi, 13)]
        hole = [(cx - w, sill), (cx + w, sill), *[(cx + w * c, top + w * 0.62 * q) for c, q in arch]]
        room.add(wall, sheet([(x0, 0), (x1, 0), (x1, up), (x0, up)], [hole], lambda u, v: (u, v, z1), (0, 0, -1)), mapped=True)
        deep, n = 0.62, 0.075
        small = [(cx - n, sill + 0.24), (cx + n, sill + 0.24), *[(cx + n * c, top + 0.02 + n * q) for c, q in arch]]
        loops = [[(u, v, z1) for u, v in (*hole, hole[0])], [(u, v, z1 + deep) for u, v in (*small, small[0])]]
        room.add(wall, strip(loops[0], loops[1], (cx, (sill + top) / 2, z1 + 0.3)), dice=0.12, tone=0.6)
        room.add(stone, block(cx - w - 0.10, cx + w + 0.10, sill - 0.09, sill, z1 - 0.10, z1 + 0.02, bevel=0.012), grain='x', dice=0.3)
        ring = [[((w + o) * c, top + (w * 0.62 + o) * q, z) for o, z in ((0.0, 0.0), (0.0, 0.035), (0.13, 0.035), (0.13, 0.0))] for c, q in arch]
        S = self.south(cx)
        for a, b in zip(ring[::2], ring[2::2]):                       # cut stones round its head and down its sides
            room.add(stone, tkit.bev(loft([a, b]), 0.006), S)
        for q in (-1, 1):
            for k in range(3):
                y = sill + (top - sill) * k / 3
                room.add(stone, block(*sorted((q * w, q * (w + (0.13 if k % 2 else 0.17)))), y + 0.003, y + (top - sill) / 3 - 0.003, 0, 0.035, bevel=0.007), S)
        room.add(view, block(cx - 0.75, cx + 0.75, sill - 0.25, top + 0.75, z1 + 1.18, z1 + 1.19, bevel=0), only=[(0, 0, -1)], ghost=True)
        # The vault's four sides, closing on the shaft.
        ts = np.linspace(0.014, 1, 9)
        rim = lambda t, less=0.0: (lambda d, y: ((x0 + d * self.wx / 2.64, x1 - d * self.wx / 2.64, z0 + d * self.wz / 2.64, z1 - d * self.wz / 2.64), y))(*self.curve(t, less))      # noqa: E731
        for side in range(4):
            rows = []
            for t in ts:
                (a, b, c, d), y = rim(t)
                P, Q = (((a, y, c), (b, y, c)), ((b, y, c), (b, y, d)), ((b, y, d), (a, y, d)), ((a, y, d), (a, y, c)))[side]
                rows.append([tuple(np.array(P) + (np.array(Q) - P) * k / 6) for k in range(7)])
            V = np.array([p for r in rows for p in r])
            L = np.array([[j * 7 + k, j * 7 + k + 1, j * 7 + k + 8, j * 7 + k + 7] for j in range(len(ts) - 1) for k in range(6)])
            P = V[L[0]]
            if np.cross(P[1] - P[0], P[2] - P[0]) @ (np.array([self.cx, 1.0, self.cz]) - P[0]) < 0:
                L = L[:, ::-1]
            room.add(vault, tkit.Geo(V, L.ravel().astype(np.int64), np.full(len(L), 4, dtype=np.int64)), mapped=True)
        # A rib of cut stone up each of its four corners, and the ring they lean on.
        for sx, sz in ((0, 2), (1, 2), (1, 3), (0, 3)):
            n = 11
            for k in range(n):
                rings = []
                for t in ((k + 0.02) / n if k else 0.021, (k + 0.98) / n):
                    (q, y), (q2, y2) = (lambda r, h: ((r[sx], r[sz]), h))(*rim(t, -0.03)), (lambda r, h: ((r[sx], r[sz]), h))(*rim(t, 0.085))
                    ax = np.array([1.0 if sx == 0 else -1.0, 1.0 if sz == 2 else -1.0]) / math.sqrt(2)      # toward the middle
                    side = np.array([-ax[1], ax[0]]) * 0.085
                    rings.append([(q[0] + side[0] * 1.5, y, q[1] + side[1] * 1.5), (q2[0] + side[0], y2, q2[1] + side[1]), (q2[0] - side[0], y2, q2[1] - side[1]), (q[0] - side[0] * 1.5, y, q[1] - side[1] * 1.5)])
                room.add(stone, tkit.bev(loft(rings), 0.008), grain='z')
        (a, b, c, d), y = rim(1.0)
        for k in range(4):
            box = ((a - 0.14, a + 0.02, c - 0.14, d + 0.14), (b - 0.02, b + 0.14, c - 0.14, d + 0.14), (a + 0.02, b - 0.02, c - 0.14, c + 0.02), (a + 0.02, b - 0.02, d - 0.02, d + 0.14))[k]
            room.add(stone, block(box[0], box[1], y - 0.07, y + 0.20, box[2], box[3], bevel=0.014), grain='z' if k < 2 else 'x', dice=0.5)
        for way, box in (((1, 0, 0), (a - 0.1, a, c, d)), ((-1, 0, 0), (b, b + 0.1, c, d)), ((0, 0, 1), (a, b, c - 0.1, c)), ((0, 0, -1), (a, b, d, d + 0.1))):
            room.add('brick', block(box[0], box[1], y + 0.12, TOP, box[2], box[3], bevel=0), mapped=True, only=[way])
        room.add('sky', block(a - 0.2, b + 0.2, TOP + 0.02, TOP + 0.03, c - 0.2, d + 0.2, bevel=0), only=[(0, -1, 0)], ghost=True)
        for k in range(1, 5):                                         # and bars across it
            u = a + (b - a) * k / 5
            room.add('iron', tube([(u, y + 0.32, c), (u, y + 0.32, d)], 0.013, 6, caps=False))
        room.add('iron', tube([(a, y + 0.345, self.cz), (b, y + 0.345, self.cz)], 0.013, 6, caps=False))
        self.eye = (a, b, c, d, y)
        # The cornice the vault stands on, a skirting, and the door's stone from inside.
        corner = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        prof = [(0, 0), (0.02, 0), (0.040, 0.030), (0.080, 0.050), (0.100, 0.080), (0.100, 0.120), (0.076, 0.134), (0.060, 0.160), (0.056, 0.195), (0, 0.21)]
        for p, q in zip(corner, corner[1:] + corner[:1]):
            room.add(stone, geo(mitred(prof, p, q, corner)).xf(shift(0, SPRING - 0.17, 0)), dice=0.8, grain='x' if p[1] == q[1] else 'z')
        foot = [(0, 0), (0.036, 0), (0.036, 0.11), (0.022, 0.135), (0, 0.14)]
        f0, f1 = m - h - 0.16, m + h + 0.16
        for p, q in (((x0, z0), (x1, z0)), ((x1, z1), (x0, z1)), ((self.far, z0), (self.far, z1))[::self.s], ((self.near, f0), (self.near, z0))[::self.s], ((self.near, z1), (self.near, f1))[::self.s]):
            room.add(stone, geo(mitred(foot, p, q, corner)), dice=1.2, grain='x' if p[1] == q[1] else 'z')
        F = self.door_wall(m)
        for q in (-1, 1):
            room.add(stone, block(*sorted((q * (h - 0.005), q * (h + 0.16))), 0, self.head, -0.02, 0.030, bevel=0.008), F, dice=0.6, lit_at=(self.s * 0.04, 0, -self.s * q * 0.36))      # lit as the wall beside it is: at its own place the daylight stands on it
        room.add(stone, block(-h - 0.22, h + 0.22, self.head, self.head + 0.21, -0.02, 0.052, bevel=0.012), F, grain='x', dice=0.5)
        room.outside = [(self.near - self.s * d_, 1.6, m + dz) for d_, dz in ((0.45, 0.0), (1.3, 0.35), (2.4, -0.3))]

    def by_day(self, sky, door, sun=9.0, down=210, way=118):
        """The sun down the shaft, the sky with it, and what comes in by the door and the slit."""
        room, (a, b, c, d, y) = self.room, self.eye
        room.sun(sky, (0.167, 0.872, 0.460), sun, 0.8)
        room.area(sky, (self.cx, TOP - 0.05, self.cz), (self.cx, 0, self.cz), b - a, d - c, down)
        for box in ((a - 3.5, a, c - 3.5, d + 4), (b, b + 3.5, c - 3.5, d + 4), (a, b, c - 3.5, c), (a, b, d, d + 4)):
            room.shade(block(box[0], box[1], TOP - 0.01, TOP + 0.01, box[2], box[3], bevel=0))
        for box in ((self.x0 - 0.7, self.x0 - 0.6, self.z0 - 1, self.z1 + 1.5), (self.x1 + 0.6, self.x1 + 0.7, self.z0 - 1, self.z1 + 1.5), (self.x0 - 0.7, self.x1 + 0.7, self.z1 + 1.4, self.z1 + 1.5)):
            room.shade(block(box[0], box[1], 0, TOP, box[2], box[3], bevel=0))
        self.openings(door, way, 8)

    def by_night(self, sky, door, moon=46, way=34):
        room, (a, b, c, d, y) = self.room, self.eye
        room.area(sky, (self.cx, TOP - 0.05, self.cz), (self.cx, 0, self.cz), b - a, d - c, moon)
        self.openings(door, way, 2.5)

    def openings(self, channel, way, slit):
        self.room.area(channel, (self.near + 0.07 * self.s, 1.25, self.mid), (self.near + 3.0 * self.s, 0.8, self.mid), 1.3, 2.1, way)
        self.room.area(channel, (self.slit(), 1.75, self.z1 + 0.60), (self.slit(), 1.1, self.z1 - 2.0), 0.13, 0.7, slit)

    # what both rooms are furnished with
    def framed(self, M, w, h, mat, t=0.055, d=0.045, to='still', **k):
        """Four mitred bars round an opening w by h, its middle at M's origin, standing d out of the wall."""
        out = []
        for s in (-1, 1):
            out.append(prism([(s * w / 2, -h / 2), (s * (w / 2 + t), -h / 2 - t), (s * (w / 2 + t), h / 2 + t), (s * w / 2, h / 2)][::s], 0, d, 'z', bevel=min(0.007, t / 4)))
            out.append(prism([(-w / 2, s * h / 2), (w / 2, s * h / 2), (w / 2 + t, s * (h / 2 + t)), (-w / 2 - t, s * (h / 2 + t))][::s], 0, d, 'z', bevel=min(0.007, t / 4)))
        self.room.add(mat, out[0::2], M, grain='y', to=to, **k)
        self.room.add(mat, out[1::2], M, grain='x', to=to, **k)

    def oil(self, M, watts=1.0, size=1.0, lift=0.0, mat='bronze'):
        """A small lamp with one spout toward +x, its flame the site's."""
        A = M @ np.diag([size, size, size, 1.0])
        belly = tkit.kit.spline([(0.030, 0.0, 0), (0.026, 0.010, 0), (0.046, 0.022, 0), (0.0625, 0.042, 0), (0.054, 0.060, 0), (0.030, 0.071, 0), (0.0, 0.069, 0)], 2)
        spout = tkit.kit.spline([(0.040, 0.042, 0), (0.080, 0.046, 0), (0.118, 0.060, 0)], 3)
        wide = [float(v) for v in np.interp(np.linspace(0, 1, len(spout)), [0, 0.55, 0.85, 1], [0.027, 0.016, 0.0155, 0.0185])]
        grip = tkit.kit.spline([(-0.050, 0.030, 0), (-0.078, 0.032, 0), (-0.094, 0.056, 0), (-0.080, 0.080, 0), (-0.056, 0.072, 0), (-0.046, 0.058, 0)], 2)
        self.room.add(mat, [lathe([(max(0.0, float(p[0])), float(p[1])) for p in belly], 20), tube(spout, wide, 9), tube(grip, 0.0062, 6)], A)
        nose = lamp()[1]
        self.lit.extend(spot(A, nose[0], nose[1] - 0.050, nose[2]))
        self.burning.append((spot(A, nose[0], nose[1] + lift, nose[2]), watts))

    def candle(self, M, watts=1.0, tall=0.11, r=0.012, mat='bronze'):
        room = self.room
        room.add(mat, lathe([(0, 0), (0.052, 0), (0.056, 0.005), (0.050, 0.013), (0.020, 0.016), (0.014, 0.030), (0.020, 0.040), (0.022, 0.056), (0.013, 0.056), (0, 0.040)], 26), M)
        room.add('wax', lathe([(0, 0.04), (r, 0.04), (r * 1.06, 0.058), (r * 0.97, 0.04 + tall * 0.9), (r * 0.75, 0.04 + tall), (0, 0.036 + tall)], 16), M)
        room.add('wax', [tube([(r * math.cos(a), 0.036 + tall, r * math.sin(a)), (r * 1.10 * math.cos(a), 0.036 + tall - d, r * 1.10 * math.sin(a))], [0.003, 0.0045], 6) for a, d in ((0.4, 0.045), (2.4, 0.026), (4.4, 0.060))], M)
        self.lit.extend(spot(M, 0, 0.032 + tall, 0))
        self.burning.append((spot(M, 0, 0.075 + tall, 0), watts))

    def lamps(self, channel, each):
        for p, watts in self.burning:
            self.room.point(channel, p, watts * each, 0.02)
        self.room.spot('flames', self.lit)

    def book(self, B, cover='domus-red', board='walnut'):
        """A fat book lying open on a slope, x along its lines, z toward the reader, one leaf of it ('page') to turn. Its places are the spot 'book'."""
        room = self.room
        room.add(board, [block(-0.33, 0.33, 0.0, 0.016, -0.215, 0.215, bevel=0.005), block(-0.33, 0.33, 0.014, 0.034, 0.200, 0.215, bevel=0.004)], B, grain='x', dice=0.2)
        round_ = [(sx * (0.263 + 0.022 * math.cos(t)), 0.001 + sz * (0.174 + 0.022 * math.sin(t))) for sx, sz, ts in ((1, 1, (0, 0.8, 1.571)), (-1, 1, (1.571, 0.8, 0)), (-1, -1, (0, 0.8, 1.571)), (1, -1, (1.571, 0.8, 0))) for t in ts]
        room.add(cover, prism(round_, 0.016, 0.022, 'y', bevel=0.0018), B)
        rows = [(0.0, 0.041), (0.012, 0.0475), (0.060, 0.056), (0.130, 0.053), (0.210, 0.045), (0.262, 0.038)]
        for s in (-1, 1):
            room.add('paper', loft([[(s * x, y, z) for x, y in rows] + [(s * (0.262 + 0.002 * j), 0.038 - 0.005 * j, z) for j in (1, 2)] + [(s * 0.262, 0.023, z), (0.0, 0.023, z)] for z in np.linspace(-0.180, 0.180, 7)]), B, tone=0.55)
        room.spot('book', [*spot(B, 0, 0.0515, 0), *(float(v) for v in B[:3, 0]), *(float(v) for v in B[:3, 1]), *(float(v) for v in B[:3, 2])])
        room.pivot('page', spot(B, 0, 0.050, 0))
        room.add('paper', [geo(loft([[(x, y, z) for x, y in ((0.004, 0.0465), (0.018, 0.0520), (0.060, 0.0600), (0.130, 0.0570), (0.210, 0.0490), (0.258, 0.0425))][::q] for z in np.linspace(-0.178, 0.178, 5)], caps=False, ring_closed=False)) for q in (1, -1)], B, to='page', tone=0.6, lit_at=(0, 0.5, 0))
        room.add('cloth', tube([(0.004, 0.048, -0.18), (0.008, 0.052, 0.05), (0.014, 0.046, 0.19), (0.020, 0.022, 0.225), (0.022, -0.015, 0.236)], 0.0032, 5), B)


def spot(M, x=0.0, y=0.0, z=0.0):
    return tuple(float(v) for v in (M @ np.array([x, y, z, 1.0]))[:3])


def ways(M):
    """A flat piece's middle, its right and its up, as the site's paper() takes them."""
    return [*spot(M), *(float(v) for v in M[:3, 0]), *(float(v) for v in M[:3, 1])]


def upright(bm):
    """Turned about y, now about z: what is set on a wall."""
    return geo(turn(bm, 'x', 90))


def toward(P, Q, x=0.0):
    """A frame at P whose +y looks at Q, +x level."""
    y = np.array(Q, dtype=float) - P
    y /= np.linalg.norm(y)
    r = np.cross((0.0, 1.0, 0.0), y)
    r /= np.linalg.norm(r)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, y, np.cross(r, y), P
    return M
