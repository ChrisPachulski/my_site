# What the shops on the piazza are, seen from the street: a room of its own for each trade behind the goods that fronts.py sets out. The
# coppersmith's hearth under a copper hood, the greengrocer's limewash and herringbone, the eating house's red panels and its stair, the
# apothecary's green panelling and curtain, the baker's tiles and oven, the cheesemonger's vault. Bays that are walked into are not here.
#
# install() goes after fronts.install(): shop_counter() takes the plain room of parts.dark_room() out of the house, lets fronts.py set
# down its goods, and builds the new walls round them. A room is in metres from its arch's left foot, as fronts.Shop has it: x along the
# front, y up, z back from the street (below 0). Its walls stand at x = -0.3 and w + 0.3 and at z = -2.6, its ceiling at 3.95.
#
# The site draws a face from its front alone, so a wall here is one sheet that looks into the room. What is laid three times or more is a
# piece laid by matrix (Room.lay); the rest is baked together, a mesh a paint.
import math

import bpy  # noqa: F401
import numpy as np

import buildings
import detail
import flora
import palette
import parts
import props
import sculpt
import tkit
from polish import fronts, square
from tkit import TAU, ball, block, geo, join, lathe, loft, merge, place, prism, rot, scatter, shift, tube, turn

FRONT, BACK, TOP = -0.45, -2.60, 3.95                                 # where a room's side walls begin, its back wall and its ceiling
DAYLIGHT = 'lit-daylight' if 'lit-daylight' in palette.TOWN else 'stone-petal-white'
_old = {}
sized, proto = fronts.sized, fronts.proto


# -- hands' tools

def skin(fn, nu, nv):
    """An open surface fn(s, t), s and t from 0 to 1, that looks the way ds x dt points."""
    V = [fn(i / nu, k / nv) for i in range(nu + 1) for k in range(nv + 1)]
    w = nv + 1
    L = [j for i in range(nu) for k in range(nv) for j in (i * w + k, (i + 1) * w + k, (i + 1) * w + k + 1, i * w + k + 1)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(nu * nv, 4, dtype=np.int64))


def wall(us, ys, holes=()):
    """A wall's face on z = 0, in cells between the lines us and ys, less those inside a hole (u0, u1, y0, y1)."""
    w, V, L = len(ys), [(u, y, 0.0) for u in us for y in ys], []
    for i in range(len(us) - 1):
        for k in range(w - 1):
            u, y = (us[i] + us[i + 1]) / 2, (ys[k] + ys[k + 1]) / 2
            if not any(a < u < b and c < y < d for a, b, c, d in holes):
                L += (i * w + k, (i + 1) * w + k, (i + 1) * w + k + 1, i * w + k + 1)
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64))


def even(a, b, step):
    return list(np.linspace(a, b, max(1, round((b - a) / step)) + 1))


def fronted(g, deep):
    """A thick piece of wall less its back."""
    return detail.seen(geo(g), lambda P: P[:, :, 2].max(axis=1) > -deep + 1e-3)


def stone_face():
    """A stone's face a metre by a metre, 0.03 proud, its edges struck off."""
    return detail.seen(geo(loft([[(sx * (0.5 - d), sy * (0.5 - d), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d, z in ((0, 0.0), (0.006, 0.020), (0.030, 0.030))])), lambda P: P[:, :, 2].max(axis=1) > 0.001)


def flag():
    """A paving stone's top a metre by a metre, its edges worn."""
    return stone_face().xf(rot('x', -90) @ sized(1, 1, 0.5) @ shift(0, 0, -0.030))


def panel():
    """A sunk panel's moulded frame, a metre by a metre, with its field raised in it."""
    return detail.seen(geo(loft([[(sx * (0.5 - d), sy * (0.5 - d), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d, z in ((0, 0.0), (0.012, 0.024), (0.045, 0.024), (0.062, 0.006), (0.110, 0.006), (0.140, 0.020))])), lambda P: P[:, :, 2].max(axis=1) > 0.001)


def framed(u, y, wide, high):
    """The 4x4 that stands a metre-square face on a wall, its middle at (u, y)."""
    return shift(u, y, 0) @ sized(wide, high, 1)


class Room:
    """One shop's room: what is baked, by paint, and what is laid, in fronts.Shop's own frame."""

    def __init__(self, S):
        self.S, self.w, self.b, self.r = S, S.w, S.w + 0.3, tkit.rng(('room', S.kind))
        self.baked = {}
        self.back, self.left, self.right = shift(0, 0, BACK), shift(-0.3, 0, 0) @ rot('y', 90), shift(self.b, 0, 0) @ rot('y', -90)      # each wall's own frame: z out of it into the room; along the left one u is how far back (0.45 to 2.6), along the right one less that

    def put(self, mat, *shapes, T=None, layer='shell'):
        self.baked.setdefault((mat, layer), []).extend(geo(g) if T is None else geo(g).xf(T) for g in shapes)

    def lay(self, mat, piece, Ts, layer='shell'):
        if Ts:
            fronts.lay(self.S.m, mat, piece, [self.S.M @ T for T in Ts], layer)

    def goods(self, what, Ts, mat=None):
        own, g = fronts.goods()[what]
        self.lay(mat or own, g, Ts)

    def light(self, x, y, z, key='lit-fire'):
        at = (self.S.M @ np.array([x, y, z, 1.0]))[:3]
        for layer in ('day', 'night'):
            self.S.m.light(at, key, 60.0, 0.1, layer)

    def daylight(self, T, u0, u1, y0, y1, night='stone-dark'):
        """An opening's far side: the sky by day."""
        face = wall([u0, u1], [y0, y1])
        self.put(DAYLIGHT, face, T=T, layer='day')
        self.put(night, face, T=T, layer='night')

    def box(self, x0, x1, y0, y1, z, mat, floor=None, top=None, end=True):
        """A place beyond the back wall: its two sides, its floor and ceiling, its end at z."""
        deep = BACK - z
        self.put(mat, wall([0, deep], [y0, y1]), T=shift(x0, 0, BACK) @ rot('y', 90))
        self.put(mat, wall([-deep, 0], [y0, y1]), T=shift(x1, 0, BACK) @ rot('y', -90))
        if end:
            self.put(mat, wall([x0, x1], [y0, y1]), T=shift(0, 0, z))
        self.put(floor or mat, skin(lambda s, t: (x0 + (x1 - x0) * s, y0 + 0.031, BACK + 0.02 - (deep + 0.02) * t), 1, 1))
        self.put(top or mat, skin(lambda s, t: (x0 + (x1 - x0) * s, y1, z + deep * t), 1, 1))

    def ground(self, bed, sill):
        """What the floor is laid on, and the threshold."""
        self.put(bed, skin(lambda s, t: (-0.3 + (self.w + 0.6) * s, 0.026, FRONT - 0.05 + (BACK - FRONT + 0.05) * t), 3, 2))
        self.put(sill, detail.seen(geo(block(0, self.w, -0.05, 0.03, -0.52, 0.12, bevel=0.012)), lambda P: P[:, :, 1].max(axis=1) > -0.03))

    def stones(self, mat, lengths, deep, x0=-0.3, gap=0.008, lift=0.0305):
        """Paving in rows along the front, each row its own cuts, the joints never in line."""
        Ts, z = [], FRONT - 0.07
        while z - deep > BACK - 0.02:
            x = x0 - 0.4 * self.r.random()
            while x < self.b:
                long = self.r.choice(lengths)
                a, e = max(x, x0), min(x + long, self.b)
                if e - a > 0.08:
                    Ts.append(shift((a + e) / 2, lift - 0.004 * self.r.random(), z - deep / 2) @ sized(e - a - gap, 1, deep - gap))
                x += long
            z -= deep
        self.lay(mat, proto('room-flag', flag), Ts)

    def lid(self, mat, step=1.8):
        """The ceiling."""
        self.put(mat, skin(lambda s, t: (-0.3 + (self.w + 0.6) * s, TOP, BACK + (FRONT - BACK) * t), 2, 1))

    def beams(self, mat, zs, high, thick):
        self.put(mat, *[detail.seen(geo(block(-0.3, self.b, TOP - high, TOP, z - thick / 2, z + thick / 2, bevel=0.012)), lambda P: P[:, :, 1].min(axis=1) < TOP - 0.02) for z in zs])

    def hook(self, T, u, y):
        """An iron peg in a wall."""
        self.put('stone-iron', tube([(u, y, 0), (u, y - 0.004, 0.045), (u, y + 0.022, 0.060)], 0.006, 5), T=T)

    def done(self):
        for (mat, layer), gs in self.baked.items():
            # Laid once, not baked: export_site.py cuts a big piece of wall small, and an open sheet came out of that turned to either side.
            self.S.m.add(mat, tkit.scatter(merge(gs).xf(self.S.M), [np.eye(4)]), layer)


def swag(R, T, u0, u1, y, drop, n=13, fruit='stone-fruit-gold'):
    """A garland between two nails: laurel on a cord, fruit in it, a ribbon at each end."""
    line = [(u0 + (u1 - u0) * k / n, y - drop * 4 * (k / n) * (1 - k / n), 0.030) for k in range(n + 1)]
    R.put('stone-rope', tube(line, 0.008, 4), T=T)
    leaf, Ts, berries = square.made('leaf', square.leaf), [], []
    for k in range(1, n):
        a, b = np.array(line[k - 1]), np.array(line[k + 1])
        way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for j, side in enumerate((-58, 0, 58)):
            Ts.append(T @ shift(*line[k]) @ rot('z', way + side) @ rot('y', 90) @ rot('z', 78 - 30 * abs(side) / 58) @ sized(0.13, 0.10, 0.125 + 0.02 * ((k + j) % 3)))
        if k % 3 == 1:
            berries.append(T @ shift(line[k][0], line[k][1] - 0.02, 0.050) @ sized(0.024, 0.024, 0.024))
    R.lay('stone-leaf-olive', leaf, Ts)
    R.lay(fruit, square.made('swag-berry', square.whirl, [(0, -0.98), (0.84, -0.50), (0.90, 0.40), (0, 0.92)], 7, lambda k, a, q, h: (q, h)), berries)
    for u, s in ((u0, -1), (u1, 1)):
        R.put('stone-cloth-violet', *[geo(square.ribbon([(u, y + 0.02, 0.026), (u + s * q, y - 0.11, 0.034), (u + s * q * 0.5, y - 0.23 - 0.05 * k, 0.026)], 0.034, 0.005, (1, 0, 0))) for k, q in enumerate((0.020, 0.055))], T=T)


def fire(R, x, y, z, r, seed, day=True):
    """A bed of coals and the flames over it, alight in both registers: a shop's fire is its trade."""
    rr = tkit.rng(('fire', seed))
    lump = square.made('coal', square.coal)
    spot = lambda q, up: shift(x + r * (2 * rr.random() - 1), y + up, z + 0.6 * r * (2 * rr.random() - 1)) @ rot('y', 360 * rr.random()) @ rot('x', 360 * rr.random()) @ sized(q, q, q)
    R.lay('lit-ember', lump, [spot(0.026 + 0.016 * rr.random(), 0.018) for _ in range(16)])
    R.lay('stone-soot', lump, [spot(0.032 + 0.016 * rr.random(), 0.016) for _ in range(12)])
    f = props.flames(r * 0.62, r * 1.35, 6, seed)
    R.lay('lit-blaze', f.proto, [shift(x, y + 0.01, z) @ T for T in f.mats])


def logs(R, x, y, z, wide, n, long=0.42):
    """Split wood in a heap, its ends to the room."""
    billet = proto('room-billet', lambda: turn(lathe([(0, -0.5), (0.92, -0.5), (1.0, -0.48), (1.0, 0.48), (0.92, 0.5), (0, 0.5)], 7), 'x', 90))
    at, row = [], 0
    while len(at) < n:
        k = int(wide / 0.105) - row % 2
        at += [(x + (j - (k - 1) / 2) * 0.105, y + 0.050 + 0.088 * row) for j in range(k)][:n - len(at)]
        row += 1
    R.lay('stone-bark', billet, [shift(a, b, z - 0.03 * R.r.random()) @ rot('z', 360 * R.r.random()) @ sized(0.046 + 0.008 * R.r.random(), 0.050, long) for a, b in at])


# -- the six rooms

def coppersmith(R):
    """Sooted stone, a brick back wall, a hearth under a copper hood; his tools on a rail."""
    b, x0, x1, z = R.b, 2.22, R.b, -1.94
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    ys = [0, 0.62, 1.3, 2.1, 2.9, TOP]
    for T, a, c in ((R.left, 0.45, 2.6), (R.right, -2.6, -0.45)):
        R.put('stone-tufa', wall(even(a, c, 0.75), ys), T=T)
        R.lay('stone-tufa', proto('room-stone', stone_face), [T @ framed(a + 0.27 + 0.54 * i + 0.13 * (k % 2) - 0.06, 0.18 + 0.31 * k, 0.49 + 0.07 * ((i + k) % 2), 0.29) for k in range(2) for i in range(4)])
    R.put('stone-brick', wall(even(-0.3, b, 0.72), ys), T=R.back)
    R.ground('stone-soot', 'stone-tufa')
    R.stones('stone-basalt', (0.52, 0.66, 0.78), 0.50)
    R.lid('stone-timber-dark')
    R.beams('stone-timber-dark', (-0.95, -1.75, -2.45), 0.20, 0.16)
    # A beam let into the brick, and under it the batten the pans hang on: the rail before that is too thin to last at a few paces.
    R.put('stone-timber', block(-0.3, 2.15, 2.665, 2.735, -2.60, -2.535, bevel=0.008))
    R.put('stone-timber-dark', block(-0.3, 2.15, 2.86, 2.98, -2.60, -2.53, bevel=0.01))

    # the hearth: a store for wood, a slab, a fire between two piers, a beam of iron over it
    G = shift(0, 0, z)
    deep = z - BACK
    R.put('stone-brick', fronted(parts.wall(x1 - x0, 0.0, 0.62, deep, [{'u': mid, 'w': 0.66, 'y0': 0.0, 'y1': 0.24, 'arch': True, 'rise': 0.22}], u0=x0), deep), T=G)
    R.put('stone-soot', wall([mid - 0.33, mid + 0.33], [0, 0.5]), T=shift(0, 0, BACK + 0.10))
    logs(R, mid, 0.03, z - 0.24, 0.62, 9)
    R.put('stone-tufa', block(x0 - 0.05, x1, 0.62, 0.70, BACK, z + 0.07, bevel=0.012))
    for a, c in ((x0, x0 + 0.17), (x1 - 0.17, x1)):
        R.put('stone-brick', block(a, c, 0.70, 1.52, BACK, z - 0.02, bevel=0.0))
    R.put('stone-soot', wall([x0 + 0.17, x1 - 0.17], [0.70, 1.6]), T=shift(0, 0, BACK + 0.02))
    R.put('stone-iron', block(x0 - 0.02, x1, 1.50, 1.56, z - 0.06, z + 0.010, bevel=0.006))
    fire(R, mid, 0.72, z - 0.30, 0.24, 'coppersmith')
    R.light(mid, 1.05, z + 0.42)
    R.put('stone-iron', tube([(x0 + 0.05, 1.30, z - 0.30), (x1 - 0.05, 1.30, z - 0.30)], 0.011, 6), *[tube([(mid + 0.02, 1.30, z - 0.30), (mid + 0.02, 1.16, z - 0.30)], 0.006, 5)])
    R.goods('pail', [shift(mid + 0.02, 0.93, z - 0.30) @ sized(0.92, 0.92, 0.92)])

    # the hood, beaten out of sheet: four sides that flare, a rolled lip, bands with rivets
    def hood(s, t):
        q = 1 - t
        f = 0.36 + 0.64 * q ** 1.7                                    # drawn in quickly, then upright into the flue
        a, c, d = mid - (half + 0.03) * f, mid + half * f, BACK + (deep + 0.05) * (0.42 + 0.58 * q ** 1.5)
        x, v = ((a, BACK + (d - BACK) * s * 4) if s < 0.25 else (a + (c - a) * (s - 0.25) * 2, d) if s < 0.75 else (c, d + (BACK - d) * (s - 0.75) * 4))
        return (x, 1.55 + 1.05 * t, v)
    R.put('stone-copper', skin(hood, 8, 7))
    rim = lambda t, r: tube([hood(s, t) for s in (0.0, 0.25, 0.5, 0.75, 1.0)], r, 6)
    R.put('stone-bronze', rim(0.0, 0.020), rim(0.36, 0.011), rim(1.0, 0.018))
    rivet = proto('room-rivet', lambda: tkit.kit.boss(0.011, 0.008, (0, 0, 0), 'z', 6))
    R.lay('stone-bronze', rivet, [shift(*hood(0.27 + 0.46 * k / 9, t)) @ shift(0, 0.028, 0.004) @ rot('x', -12) for t in (0.02, 0.40) for k in range(10)])
    R.put('stone-brick', detail.seen(geo(block(mid - half * 0.42, mid + half * 0.42, 2.60, TOP, BACK, BACK + 0.32, bevel=0.0)), lambda P: P[:, :, 2].max(axis=1) > BACK + 0.01))

    # his tools on a rail along the right wall, each in its place but one
    T = R.right
    R.put('stone-timber', block(-1.80, -0.62, 1.70, 1.80, 0.0, 0.030, bevel=0.008), T=T)
    hammer = proto('room-hammer', lambda: join(tube([(0, 0.02, 0), (0, -0.32, 0)], [0.010, 0.013], 6)))
    head = proto('room-hammer-head', lambda: join(block(-0.055, 0.03, 0.0, 0.040, -0.018, 0.018, bevel=0.005), tube([(0.03, 0.020, 0), (0.075, 0.012, 0)], [0.016, 0.004], 5)))
    tongs = proto('room-tongs', lambda: join(*[tube([(s * 0.006, 0.0, 0), (s * 0.022, -0.05, 0), (s * 0.006, -0.12, 0.004 * s), (-s * 0.030, -0.30, 0.004 * s), (-s * 0.044, -0.48, 0.004 * s)], [0.006, 0.008, 0.009, 0.006, 0.005], 5) for s in (-1, 1)]))
    us = [-1.70 + 0.155 * k for k in range(7)]
    R.put('stone-iron', *[tube([(u, 1.755, 0.02), (u, 1.752, 0.07), (u, 1.775, 0.078)], 0.005, 4) for u in us], T=T)
    hung = [T @ shift(us[k], 1.745, 0.055) @ rot('z', d) @ sized(q, q, q) for k, d, q in ((0, 2, 1.0), (1, -3, 0.82), (4, 3, 1.15))]
    R.lay('stone-wood-worn', hammer, hung)
    R.lay('stone-iron', head, hung)
    R.lay('stone-iron', tongs, [T @ shift(us[k], 1.74, 0.055) @ rot('z', d) @ sized(q, q, q) for k, d, q in ((3, -2, 1.05), (6, 2, 0.88))])
    charger = proto('room-charger', lambda: lathe([(0, 0.030), (0.026, 0.028), (0.036, 0.010), (0.090, 0.004), (0.118, 0.010), (0.128, 0.026), (0.166, 0.034), (0.174, 0.028), (0.170, 0.010), (0.130, 0.0)], 16))
    R.lay('stone-copper', charger, [R.left @ shift(u, y, 0.012) @ rot('x', 90) @ sized(q * 0.86, 1.2 * q, q * 0.86) for u, y, q in ((0.95, 1.90, 1.5), (1.45, 2.20, 1.15), (1.50, 1.62, 1.25), (0.92, 2.52, 1.0))])      # chargers, each with a boss and a rim
    R.goods('apron', [R.right @ shift(-0.72, 1.60, 0.035)])
    R.S.set('stick', b - 0.20, 0.03, -1.60, 20, (1, 0.9, 1), 'stone-iron', ('z', -4))      # a rake for the fire


def greengrocer(R):
    """Limewash over green boards, a brick floor laid herringbone, a high window with its slats, the house's gods in their niche."""
    b = R.b
    door, win = (2.26, 3.12, 0.0, 2.05), (0.62, 1.72, 2.62, 3.36)
    ys = [0, 1.06, 1.6, 2.05, 2.62, 3.0, 3.36, TOP]
    R.put('stone-plaster', wall([-0.3, 0.15, 0.62, 1.17, 1.72, 2.26, 2.7, 3.12, b], ys, (door, win)), T=R.back)
    for T, a, c in ((R.left, 0.45, 2.6), (R.right, -2.6, -0.45)):
        R.put('stone-plaster', wall(even(a, c, 0.72), ys[1:]), T=T)
        R.put('stone-paint-green', wall([a, c], [0, 1.06]), T=T)
        R.put('stone-paint-green', block(a, c, 2.44, 2.50, 0.0, 0.012, bevel=0.0), T=T)
        R.put('stone-wood-worn', block(a, c, 1.04, 1.10, 0.0, 0.045, bevel=0.010), T=T)
    R.put('stone-paint-green', wall([-0.3, 2.18], [0, 1.06]), T=R.back @ shift(0, 0, 0.012))
    R.put('stone-wood-worn', block(-0.3, 2.18, 1.04, 1.10, 0.0, 0.045, bevel=0.010), T=R.back)
    R.put('stone-paint-green', block(-0.3, b, 2.44, 2.50, 0.0, 0.012, bevel=0.0), T=R.back)
    board = proto('room-board', lambda: detail.seen(geo(block(-0.5, 0.5, 0, 1, 0, 0.022, bevel=0.0)), lambda P: P[:, :, 2].max(axis=1) > 0.001))
    R.lay('stone-paint-green', board, [R.right @ shift(-2.52 + 0.155 * k, 0.03, 0.0) @ sized(0.143, 1.02, 1) for k in range(14)])

    # the floor
    R.ground('stone-tufa', 'stone-travertine')
    Ts, q = [], 0.118
    for i in range(-2, 36):
        for j in range(-14, 22):
            cx, cz = i + 2 * j, i - 2 * j
            for u0, v0, long in ((cx, cz, True), (cx, cz + 1, False)):
                x, z = -0.3 + q * (u0 + (1.0 if long else 0.5)), FRONT - 0.10 - q * (v0 + (0.5 if long else 1.0))
                if 1.90 < x < b - 0.02 and BACK + 0.02 < z < FRONT - 0.10:
                    Ts.append(shift(x, 0.031 - 0.003 * R.r.random(), z) @ rot('y', 0 if long else 90) @ sized(2 * q - 0.010, 1, q - 0.010))
    R.lay('stone-tile', proto('room-flag', flag), Ts)

    # the ceiling: whitened boards on poles with their bark on
    R.lid('stone-paint-cream')
    R.lay('stone-bark', proto('room-pole', lambda: turn(tube([(0, -1.8, 0), (0.0, -0.6, 0.02), (0, 0.7, -0.012), (0, 1.8, 0.0)], [0.075, 0.068, 0.072, 0.062], 8, caps=False), 'z', 90)), [shift(1.5, TOP - 0.05, z) @ rot('y', 180 * (k % 2)) @ rot('x', 80 * k) for k, z in enumerate((-0.72, -1.22, -1.72, -2.22))])

    # the window: a deep reveal, a frame, slats half open with the sky between them
    u0, u1, y0, y1 = win
    W = shift(0, 0, BACK - 0.30)
    R.daylight(W, u0, u1, y0, y1)
    R.put('stone-plaster', wall([0, 0.30], [y0, y1]).xf(shift(u0, 0, BACK) @ rot('y', 90)), wall([-0.30, 0], [y0, y1]).xf(shift(u1, 0, BACK) @ rot('y', -90)), skin(lambda s, t: (u0 + (u1 - u0) * s, y1, BACK - 0.30 + 0.30 * t), 1, 1))
    R.put('stone-travertine', block(u0 - 0.06, u1 + 0.06, y0 - 0.07, y0, BACK - 0.30, BACK + 0.07, bevel=0.012))
    R.put('stone-wood-worn', *[block(a, c, y0, y1, BACK - 0.20, BACK - 0.13, bevel=0.0) for a, c in ((u0, u0 + 0.05), ((u0 + u1) / 2 - 0.03, (u0 + u1) / 2 + 0.03), (u1 - 0.05, u1))], block(u0, u1, y1 - 0.05, y1, BACK - 0.20, BACK - 0.13, bevel=0.0))
    R.lay('stone-paint-green', proto('room-slat', lambda: block(-0.5, 0.5, -0.055, 0.055, -0.006, 0.006, bevel=0)), [shift((u0 + u1) / 2 + s * 0.27, y0 + 0.07 + 0.098 * k, BACK - 0.165) @ rot('x', 38 if s < 0 else 62 if k > 2 else 30) @ sized(0.47, 1, 1) for s in (-1, 1) for k in range(7)])

    # the way out to the yard: the lower half of a door shut, the light of the yard over it
    u0, u1, y0, y1 = door
    R.box(u0, u1, y0, y1, -4.3, 'stone-plaster-ochre', 'stone-tufa', 'stone-timber-dark', end=False)
    R.put('stone-plaster-ochre', wall([u0, u0 + 0.24, u1 - 0.14, u1], [y0, 1.78, y1], ((u0 + 0.24, u1 - 0.14, y0, 1.78),)), T=shift(0, 0, -4.3))
    R.daylight(shift(0, 0, -4.36), u0, u1, y0, y1)
    R.put('stone-timber', *[block(a, c, y0, y1 + 0.10, BACK - 0.06, BACK + 0.05, bevel=0.008) for a, c in ((u0 - 0.10, u0), (u1, u1 + 0.10))], block(u0 - 0.10, u1 + 0.10, y1, y1 + 0.12, BACK - 0.06, BACK + 0.06, bevel=0.008))
    D = shift(u1, 0, BACK - 0.02) @ rot('y', 0)
    R.put('stone-paint-green', *[block(-0.855 + 0.171 * k, -0.689 + 0.171 * k, 0.05, 1.08, -0.018, 0.018, bevel=0.0) for k in range(5)], T=D)
    R.put('stone-paint-green', *[block(-0.84, -0.015, y, y + 0.11, 0.018, 0.038, bevel=0.005) for y in (0.16, 0.86)], block(-0.86, 0, 1.08, 1.12, -0.03, 0.05, bevel=0.008), T=D)
    R.put('stone-iron', *[block(-0.50, 0.0, y, y + 0.04, 0.038, 0.046, bevel=0.0) for y in (0.195, 0.895)], T=D)
    R.S.set('apron', u0 + 0.24, 1.16, BACK + 0.02, 0, (0.95, 0.80, 1.0), 'stone-cloth-brown')
    R.S.set('stick', b - 0.20, 0.03, -2.20, 20, tilt=('z', -5))
    R.S.set('broom', b - 0.20, 0.03, -2.20, 20, tilt=('z', -5))

    # the lararium: a little temple front on a bracket, a niche in it, two spirits either side of the flame
    T, u, y = R.right @ shift(0, 0, 0.0), -1.42, 1.44
    R.put('stone-travertine', block(u - 0.30, u + 0.30, y - 0.05, y, 0, 0.17, bevel=0.010), block(u - 0.27, u + 0.27, y - 0.09, y - 0.05, 0, 0.13, bevel=0.010),
          prism([(u - 0.31, y + 0.56), (u + 0.31, y + 0.56), (u, y + 0.74)], 0.0, 0.13, 'z', 0.006), block(u - 0.30, u + 0.30, y + 0.50, y + 0.56, 0, 0.145, bevel=0.008), T=T)
    R.put('stone-marble', *[geo(lathe([(0.030, 0), (0.024, 0.02), (0.021, 0.40), (0.019, 0.455), (0.034, 0.475), (0.034, 0.50)], 10)).xf(shift(u + s * 0.235, y, 0.085)) for s in (-1, 1)], T=T)
    R.put('stone-dado', wall([u - 0.21, u + 0.21], [y, y + 0.50]), T=T @ shift(0, 0, 0.010))
    lar = proto('room-lar', lambda: join(lathe([(0.020, 0), (0.030, 0.012), (0.018, 0.10), (0.052, 0.105), (0.034, 0.16), (0.020, 0.185), (0.030, 0.215), (0.026, 0.245), (0.010, 0.255)], 10), ball(0.022, (0, 0.275, 0), 1), tube([(0.024, 0.232, 0), (0.070, 0.262, 0.01), (0.064, 0.325, 0.02)], [0.010, 0.008, 0.007], 5), tube([(-0.024, 0.232, 0), (-0.062, 0.205, 0.02), (-0.040, 0.165, 0.045)], [0.010, 0.008, 0.007], 5)))
    R.lay('stone-bronze', lar, [T @ shift(u + s * 0.115, y, 0.060) @ rot('y', 90 - 90 * s) for s in (-1, 1)])
    R.goods('lamp', [T @ shift(u, y, 0.12) @ rot('y', -90) @ sized(0.8, 0.8, 0.8)])
    R.lay('lit-ember', proto('flame', fronts.flame), [T @ shift(u, y + 0.026, 0.195)])
    swag(R, T, u - 0.30, u + 0.30, y + 0.60, 0.13, 8, 'stone-fruit-red')
    R.S.set('basket', b - 0.32, 0.03, -2.30, 0, 0.9)


def eating_house(R):
    """Pompeii's red in black frames, garlands on the frieze, a stair up to the owner's rooms, a floor of tile set with white stones."""
    b = R.b
    # The three jars by the counter stand in a box of sand, as a jar with a point has to.
    R.put('stone-wood-worn', *[block(x0, x1, 0.02, 0.17, z0, z1, bevel=0) for x0, x1, z0, z1 in ((2.38, 3.12, -0.80, -0.77), (2.38, 3.12, -1.46, -1.43), (2.38, 2.41, -1.43, -0.80), (3.09, 3.12, -1.43, -0.80))])
    R.put('stone-straw', skin(lambda s, t: (2.40 + 0.70 * s, 0.135 + 0.014 * math.sin(9 * s + 4 * t), -0.79 - 0.65 * t), 5, 4))
    stair = (2.30, 3.14, 0.0, 2.12)
    ys, low, mid, head = [0, 0.52, 1.2, 1.8, 2.44, 3.2, TOP], 0.52, 1.46, 2.44
    R.put('stone-dado', wall([-0.3, 0.37, 1.15, 1.92, 2.30], [low, 1.2, 1.8, head]), T=R.back)      # the paint draws a line each 1.55 m along the street: a frame stands on each
    R.put('stone-dado', wall([stair[0], stair[1], b], [low, stair[3], head], ((stair[0], stair[1], 0, stair[3]),)), T=R.back)
    R.put('stone-fresco-black', wall([-0.3, stair[0]], [0, low]), wall([stair[1], b], [0, low]), T=R.back)
    R.put('stone-plaster', wall(even(-0.3, b, 0.9), [head, 3.2, TOP]), T=R.back)
    for T, a, c in ((R.left, 0.45, 2.6), (R.right, -2.6, -0.45)):
        R.put('stone-dado', wall(even(a, c, 0.72), [low, 1.2, 1.8, head]), T=T)
        R.put('stone-fresco-black', wall([a, c], [0, low]), T=T)
        R.put('stone-plaster', wall(even(a, c, 1.0), [head, 3.2, TOP]), T=T)
    stile = proto('room-stile', lambda: detail.seen(geo(block(-0.5, 0.5, 0, 1, 0, 0.018, bevel=0.0)), lambda P: P[:, :, 2].max(axis=1) > 0.001))
    line = proto('room-line', lambda: detail.seen(geo(prism([(-0.5, 0), (0.5, 0), (0.0, 0.010)], 0, 1, 'y')), lambda P: P[:, :, 2].max(axis=1) > 0.001))
    up, fine = [], []
    fields = {'back': ((-0.3, 0.37), (0.37, 1.92)), 'left': ((0.45, 1.30), (1.30, 2.60)), 'right': ((-2.60, -1.30), (-1.30, -0.45))}
    for name, spans in fields.items():
        T = getattr(R, name)
        for u0, u1 in spans:
            up += [T @ shift(u, low, 0) @ sized(0.15, head - low, 1) for u in (u0, u1)]
            A, B, C, D = u0 + 0.16, u1 - 0.16, low + 0.12, head - 0.12                          # a yellow line inside each panel
            fine += [T @ shift(u, C, 0) @ sized(0.016, D - C, 1) for u in (A, B)] + [T @ shift(A, y, 0) @ rot('z', -90) @ sized(0.016, B - A, 1) for y in (C, D)]
        a, c = spans[0][0], spans[-1][1] if name != 'back' else b
        R.put('stone-paint-black', block(a, c, head - 0.09, head, 0, 0.018, bevel=0.0), T=T)
        R.put('stone-paper', block(a, c, head, head + 0.05, 0, 0.040, bevel=0.010), block(a, c, low - 0.03, low + 0.02, 0, 0.030, bevel=0.006), T=T) if name != 'back' else R.put('stone-paper', block(a, c, head, head + 0.05, 0, 0.040, bevel=0.010), T=T)
    R.lay('stone-paint-black', stile, up)
    R.lay('stone-petal-gold', line, fine)

    # in the middle of a panel, a picture no bigger than a hand: a jug and two apples; a cockerel would be next door's
    for T, u in ((R.right, -1.95), (R.left, 1.95)):
        R.put('stone-fresco-black', block(u - 0.19, u + 0.19, 1.34, 1.72, 0, 0.012, bevel=0.0), T=T)
        R.put('stone-plaster-ochre' if u < 0 else 'stone-paper', block(u - 0.165, u + 0.165, 1.365, 1.695, 0, 0.018, bevel=0.0), T=T)
        R.lay('stone-glaze-green' if u < 0 else 'stone-clay', proto('room-jug-relief', lambda: fronts.proud(fronts.jar_relief(1))), [T @ shift(u - 0.03, 1.54, 0.018) @ sized(0.72, 0.72, 0.30)])
        R.lay('stone-fruit-red', fronts.goods()['fruit'][1], [T @ shift(u + dx, 1.395, 0.018) @ sized(0.7, 0.7, 0.35) for dx in (0.075, 0.120)])
    for T, a, c in ((R.right, -2.50, -1.52), (R.right, -1.52, -0.54), (R.left, 0.54, 1.52), (R.left, 1.52, 2.50), (R.back, -0.20, 0.86), (R.back, 0.86, 1.92), (R.back, 1.92, 2.98)):
        swag(R, T, a, c, 2.96, 0.24, 11)

    # the stair
    u0, u1, y0, y1 = stair
    for s, x in ((1, u0), (-1, u1)):
        R.put('stone-plaster-ochre', wall([0, 1.2, 2.4] if s > 0 else [-2.4, -1.2, 0], [0, 1.2, 3.2]), T=shift(x, 0, BACK) @ rot('y', 90 * s))
    R.lay('stone-travertine', proto('room-step', lambda: detail.seen(geo(block(-0.5, 0.5, -0.20, 0.0, -0.30, 0.0, bevel=0.012)), lambda P: (P[:, :, 1].max(axis=1) > -0.19) & (P[:, :, 2].max(axis=1) > -0.29))), [shift((u0 + u1) / 2, 0.20 * (k + 1), BACK - 0.03 - 0.25 * k) @ sized(u1 - u0, 1, 1) for k in range(9)])
    R.put('stone-timber-dark', skin(lambda s, t: (u0 + (u1 - u0) * s, y1 + 1.4 * (1 - t), BACK - 2.3 * (1 - t)), 1, 1))
    R.daylight(shift(0, 0, BACK - 2.32), u0, u1, 1.7, 3.6, 'lit-window')
    R.put('stone-timber', *[block(a, c, y0, y1 + 0.12, BACK - 0.05, BACK + 0.055, bevel=0.008) for a, c in ((u0 - 0.10, u0), (u1, u1 + 0.10))], block(u0 - 0.10, u1 + 0.10, y1, y1 + 0.13, BACK - 0.05, BACK + 0.062, bevel=0.008))
    R.put('stone-rope', geo(tube([(u1 - 0.06, 0.98 + 0.80 * t - 0.10 * math.sin(math.pi * ((3 * t) % 1.0)), BACK - 0.06 - 1.55 * t) for t in np.linspace(0, 1, 13)], 0.014, 5)))      # a rope for the hand, slack between its rings

    # the floor: crushed tile in lime, a white stone every span, a border of them
    R.ground('stone-tile', 'stone-marble')
    chip = proto('room-chip', lambda: wall([-0.5, 0.5], [-0.5, 0.5]).xf(rot('x', -90)))
    Ts = [shift(x + 0.10 * (k % 2), 0.0285, -0.68 - 0.12 * k) @ rot('y', 45) @ sized(0.030, 1, 0.030) for k in range(16) for x in np.arange(1.98, b - 0.14, 0.20)]
    Ts += [shift(b - 0.10, 0.0285, -0.60 - 0.055 * k) @ sized(0.030, 1, 0.042) for k in range(35)]
    R.lay('stone-marble', chip, Ts)
    R.lid('stone-timber')
    R.beams('stone-timber-dark', (-0.70, -1.25, -1.80, -2.35), 0.17, 0.13)
    R.S.set('stool', 2.62, 0.03, -2.06, 40)


def apothecary(R):
    """Panelled in dark green to a gilt cornice, a black case behind the glass under a gilded sun, a worn rug, a curtain half drawn."""
    b = R.b
    way = (2.36, 3.10, 0.0, 2.12)
    head = 2.98
    lines = [0, 0.9, 1.8, 2.12, head]
    R.put('stone-paint-green', wall([-0.3, 0.6, 1.5, 2.36, 3.10, b], lines, (way,)), T=R.back)
    field = proto('room-panel', panel)
    Ts = [R.back @ framed((way[0] + way[1]) / 2, 2.58, 0.98, 0.62)]
    for T, a, c in ((R.left, 0.45, 2.6), (R.right, -2.6, -0.45)):
        R.put('stone-paint-green', wall(even(a, c, 0.72), lines), T=T)
        w = (c - a - 0.30) / 3
        Ts += [T @ framed(a + 0.15 + w * (k + 0.5), y, w - 0.07, h) for k in range(3) for y, h in ((0.58, 0.72), (1.90, 1.72))]
        R.put('stone-wood-red', block(a, c, 0.0, 0.17, 0, 0.040, bevel=0.010), block(a, c, 0.96, 1.02, 0, 0.045, bevel=0.012), T=T)
        R.put('stone-wood-red', *[block(u - 0.065, u + 0.065, 0.17, head, 0, 0.055, bevel=0.008) for u in ((a + 0.07, c - 0.07))], T=T)
        R.put('stone-gold', *[block(u - 0.080, u + 0.080, head - 0.16, head - 0.03, 0, 0.075, bevel=0.022) for u in ((a + 0.07, c - 0.07))], T=T)
    R.lay('stone-paint-green', field, Ts)
    crown = [(0, 0), (0.030, 0.0), (0.036, 0.030), (0.080, 0.075), (0.100, 0.080), (0.100, 0.115), (0, 0.115)]
    for T, a, c in ((R.left, 0.45, 2.6), (R.right, -2.6, -0.45), (R.back, -0.3, b)):
        R.put('stone-wood-red', detail.seen(geo(prism([(z, y + head) for z, y in crown], a, c, 'x')), lambda P: P[:, :, 2].max(axis=1) > 0.002), T=T)
        R.put('stone-gold', block(a, c, head - 0.022, head - 0.004, 0, 0.030, bevel=0.006), T=T)
        R.put('stone-paint-cream', wall([a, c] if c - a < 3 else [a, 1.5, c], [head + 0.10, TOP]), T=T)

    # the case the glass stands in, black inside, and the sun over it
    R.put('stone-fresco-black', wall([-0.27, 0.55, 1.35, 2.14], [1.12, 2.0, 2.90]), T=R.back @ shift(0, 0, 0.022))
    mid = 0.94
    bow = lambda q, k: [(mid + q * math.sin(a), 2.62 + k * math.cos(a)) for a in np.linspace(-1.02, 1.02, 13)]
    outer, inner = bow(1.42, 0.98), bow(1.30, 0.86)
    P = shift(0, 0, BACK + 0.20)
    R.put('stone-wood-red', prism([p for p in outer if p[1] > 2.98] + [(outer[-1][0] - 0.06, 2.98), (outer[0][0] + 0.06, 2.98)], -0.14, 0.0, 'z', 0.0), T=P)
    R.put('stone-gold', loft([[(x0, y0, 0.0), (x0, y0, 0.030), (x1, y1, 0.030), (x1, y1, 0.0)] for (x0, y0), (x1, y1) in zip(outer, inner)]), T=P)
    sun = proto('room-sun', lambda: loft([[((0.13 if k % 2 else 0.24) * q * math.sin(TAU * k / 24), (0.13 if k % 2 else 0.24) * q * math.cos(TAU * k / 24), z) for k in range(24)] for q, z in ((1.0, 0.0), (0.92, 0.014), (0.50, 0.030))]))
    R.lay('stone-gold', sun, [P @ shift(mid, 3.28, 0.0)])
    R.put('stone-bronze', geo(turn(lathe([(0.088, 0.026), (0.080, 0.046), (0.040, 0.062), (0, 0.066)], 16), 'x', 90)), T=P @ shift(mid, 3.28, 0.0))
    R.lay('stone-gold', proto('room-gem', stone_face), [P @ shift(mid + s * q, 3.15, 0.0) @ rot('z', 45) @ sized(0.09, 0.09, 0.6) for s in (-1, 1) for q in (0.42, 0.64)])

    # the way to the still-room: an arch of gilt, a violet curtain drawn to one side, a lamp beyond
    u0, u1, y0, y1 = way
    R.box(u0, u1, y0, y1 + 0.2, -4.0, 'stone-plaster-rose', 'stone-wood-red', 'stone-timber-dark')
    R.put('stone-wood-red', *[block(a, c, y0, y1 + 0.02, BACK - 0.05, BACK + 0.060, bevel=0.010) for a, c in ((u0 - 0.11, u0), (u1, u1 + 0.11))], block(u0 - 0.14, u1 + 0.14, y1, y1 + 0.13, BACK - 0.05, BACK + 0.075, bevel=0.014))
    R.put('stone-gold', tube([(u0 - 0.03, 2.05, BACK + 0.095), (u1 + 0.03, 2.05, BACK + 0.095)], 0.013, 8), *[ball(0.026, (x, 2.05, BACK + 0.095), 2) for x in (u0 - 0.05, u1 + 0.05)])
    def curtain(s, t):                                                # gathered to the right, tied back at the height of a hand
        tie = math.exp(-((t - 0.52) / 0.20) ** 2)
        x = u1 + 0.02 - (0.52 - 0.30 * tie - 0.05 * t) * (1 - s)
        return (x, 2.05 - 1.99 * t, BACK + 0.095 + (0.024 + 0.018 * t) * (1 - 0.35 * tie) * math.sin(27 * s + 1.4 * t + 0.6 * math.sin(4 * t)))
    R.put('stone-cloth-violet', fronts.sheet(curtain, 30, 10, 0.008))
    R.put('stone-gold', geo(tube([(u1 - 0.235, 1.03, BACK + 0.10), (u1 - 0.11, 0.99, BACK + 0.155), (u1 + 0.05, 1.04, BACK + 0.09)], 0.012, 6)))
    R.put('stone-wood-red', *[block(u0 + 0.02, u0 + 0.34, y, y + 0.03, -3.99, -3.70, bevel=0.0) for y in (0.95, 1.40)])
    R.goods('jug', [shift(u0 + 0.14, 0.98, -3.86), shift(u0 + 0.20, 1.43, -3.84) @ sized(0.8, 0.8, 0.8)], 'stone-glaze-blue')
    R.lay('lit-ember', proto('flame', fronts.flame), [shift(u0 + 0.28, 1.47, -3.80)], 'night')

    # boards, and a rug worn down its middle with a corner turned up
    R.ground('stone-timber-dark', 'stone-wood-worn')
    R.lay('stone-wood-red', proto('room-flag', flag), [shift(x + long / 2, 0.0305 - 0.002 * R.r.random(), FRONT - 0.17 - 0.176 * k) @ sized(long - 0.006, 1, 0.170) for k in range(12) for x, long in (((-0.3, 1.3 + 0.35 * (k % 3)), (1.0 + 0.35 * (k % 3), 2.3 - 0.35 * (k % 3))))])
    def rug(q, up):
        def at(s, t):
            x, z = (s - 0.5) * q[0], (t - 0.5) * q[1]
            lift = 0.09 * max(0.0, (s + (1 - t)) - 1.72) ** 1.3 / 0.18
            return (x - 0.25 * lift, up + 0.004 * math.sin(9 * t + 5 * s) + lift, -z)
        return at
    G = shift(2.62, 0.040, -1.52) @ rot('y', 4)
    R.put('stone-cloth-red', fronts.sheet(rug((1.02, 1.66), 0.0), 8, 10, 0.008), T=G)
    R.put('stone-cloth-ochre', fronts.sheet(rug((0.80, 1.42), 0.0042), 6, 8, 0.006), T=G)
    R.put('stone-cloth-violet', fronts.sheet(rug((0.66, 1.26), 0.0070), 6, 8, 0.006), T=G)
    R.lay('stone-cloth-ochre', proto('room-lozenge', lambda: skin(lambda s, t: ((s - 0.5) + (t - 0.5), 0, (s - 0.5) - (t - 0.5)), 1, 1).xf(sized(1, 1, 1))), [G @ shift(0, 0.0135, z) @ sized(0.22, 1, 0.17) for z in (-0.42, 0.0, 0.42)])
    R.lay('stone-rope', proto('room-tassels', lambda: merge([geo(tube([(0.075 * k - 0.46, 0.0, 0), (0.075 * k - 0.455, 0.004, 0.05)], 0.004, 3, caps=False)) for k in range(13)])), [G @ shift(0, 0.002, 0.83), G @ rot('y', 180) @ shift(0, 0.002, 0.83)])

    # the ceiling: a coffer over the counter, and a skylight in the corner over the sacks
    R.lid('stone-paint-green')
    R.beams('stone-wood-red', (-0.60, -1.55, -2.48), 0.16, 0.12)
    R.put('stone-wood-red', *[block(x - 0.06, x + 0.06, TOP - 0.13, TOP, BACK, FRONT, bevel=0.01) for x in (0.2, 1.9, 3.1)])
    L = shift(0, 0, 0)
    pane = skin(lambda s, t: (1.98 + 1.04 * s, TOP - 0.03, -2.40 + 0.76 * t), 1, 1)
    R.put(DAYLIGHT, pane, T=L, layer='day')
    R.put('stone-paint-blue', pane, T=L, layer='night')
    R.put('stone-iron', *[block(x - 0.010, x + 0.010, TOP - 0.06, TOP - 0.03, -2.42, -1.62, bevel=0) for x in (2.24, 2.50, 2.76)], block(1.98, 3.02, TOP - 0.06, TOP - 0.03, -2.03, -2.01, bevel=0))


def bakery(R):
    """White tile to the height of a shoulder, a brick oven under a limewashed dome, its mouth alight; flour over everything."""
    b, x0, z = R.b, 2.24, -1.92
    mid, deep, high = (x0 + b) / 2, z - BACK, 1.52
    ys = [high, 2.2, 3.0, TOP]
    R.put('stone-plaster', wall(even(-0.3, b, 0.9), [0] + ys), T=R.back)
    tile = proto('room-stone', stone_face)
    Ts, blue = [], []
    for T, a, c in ((R.left, 0.45, 2.6), (R.right, -2.6, -0.45)):
        R.put('stone-plaster', wall(even(a, c, 0.72), [0] + ys), T=T)
        n = 9
        q = (c - a) / n
        for i in range(n):
            for k in range(6):
                if T is R.right and a + q * i < z - 0.1 and k < 7:
                    continue
                if T is R.left and k < 3:                             # behind the counter and the sacks
                    continue
                (blue if k == 5 else Ts).append(T @ shift(0, 0, -0.006) @ framed(a + q * (i + 0.5), 0.125 + 0.232 * k, q - 0.008, 0.224) @ sized(1, 1, 0.6))
        R.put('stone-glaze-blue', block(a, c, 1.405, 1.440, 0, 0.030, bevel=0.008), T=T)
    R.lay('stone-petal-white', tile, Ts)
    R.lay('stone-glaze-blue', tile, blue[::2])
    R.lay('stone-petal-white', tile, blue[1::2])
    R.ground('stone-soot', 'stone-travertine')
    R.stones('stone-tufa', (0.42, 0.55), 0.42, 0.9)
    R.lid('stone-plaster')
    R.beams('stone-wood-worn', (-0.85, -1.45, -2.05), 0.18, 0.15)

    # the oven
    G = shift(0, 0, z)
    R.put('stone-brick', fronted(parts.wall(b - x0, 0.0, 0.76, deep, [{'u': mid, 'w': 0.56, 'y0': 0.0, 'y1': 0.30, 'arch': True, 'rise': 0.22}], u0=x0), deep), T=G)
    R.put('stone-soot', wall([mid - 0.3, mid + 0.3], [0, 0.56]), T=shift(0, 0, BACK + 0.12))
    logs(R, mid, 0.03, z - 0.24, 0.54, 11)
    R.put('stone-travertine', block(x0 - 0.05, b, 0.76, 0.83, BACK, z + 0.12, bevel=0.014))
    mouth = {'u': mid, 'w': 0.60, 'y0': 0.0, 'y1': 1.02, 'arch': True, 'rise': 0.27}
    R.put('stone-brick', fronted(parts.wall(b - x0, 0.83, 1.66, deep, [mouth], u0=x0), deep), T=G)
    R.put('stone-soot', wall([mid - 0.35, mid + 0.35], [0.83, 1.35]), T=shift(0, 0, BACK + 0.05))
    R.put('stone-travertine', *[geo(v).xf(shift(mid, 0.0, 0)) for v in tkit.voussoirs(0.60, 1.02, 0.12, thick=0.13, n=9, proud=0.028, rise=0.27, key=1.25, bevel=0.0)], T=G)
    soot = [(0.21 * math.sin(a) * (1 + 0.16 * math.sin(5 * a)), 0.17 * math.cos(a) * (1.5 if math.cos(a) > 0 else 0.4)) for a in np.linspace(0, TAU, 19)[:-1]]
    R.put('stone-soot', prism(soot, 0.0, 0.004, 'z'), T=G @ shift(mid, 1.45, 0.0))
    fire(R, mid, 0.84, z - 0.34, 0.20, 'baker')
    R.light(mid, 1.10, z + 0.42)
    R.put('stone-tile', block(x0 - 0.03, b, 1.66, 1.71, BACK, z + 0.04, bevel=0.010))
    R.put('stone-plaster', skin(lambda s, t: (mid - 0.50 * math.cos(math.pi * s) * math.cos(1.5708 * t), 1.71 + 0.86 * math.sin(1.5708 * t), BACK + 0.62 * math.sin(math.pi * s) * math.cos(1.5708 * t)), 16, 7))
    R.put('stone-tile', detail.seen(geo(block(mid - 0.15, mid + 0.15, 2.40, TOP, BACK, BACK + 0.24, bevel=0)), lambda P: P[:, :, 2].max(axis=1) > BACK + 0.01))
    R.S.set('loaf~', x0 + 0.13, 1.71, z - 0.08, size=0.9)
    # its iron door, swung back on two pins, and the peel leaning by it
    D = shift(mid - 0.34, 0.83, z + 0.03) @ rot('y', 112)
    R.put('stone-iron', fronted(prism([(0, 0), (0.60, 0)] + [(0.30 + 0.30 * math.cos(a), 0.19 + 0.27 * math.sin(a)) for a in np.linspace(0, math.pi, 11)], -0.010, 0.010, 'z', 0.0), 9), *[block(0.0, 0.42, y, y + 0.035, -0.018, 0.018, bevel=0) for y in (0.05, 0.20)], tube([(0.44, 0.20, 0.01), (0.44, 0.21, 0.06), (0.54, 0.21, 0.06), (0.54, 0.20, 0.01)], 0.008, 5), T=D)
    peel = [(-0.018, 0.0), (0.018, 0.0), (0.020, 1.30), (0.135, 1.44), (0.140, 1.76), (0.105, 1.86), (-0.105, 1.86), (-0.140, 1.76), (-0.135, 1.44), (-0.020, 1.30)]
    R.put('stone-wood-worn', prism(peel, -0.010, 0.010, 'z', 0.004), T=shift(b - 0.20, 0.03, -1.70) @ rot('z', -4.5) @ rot('y', -62))
    dust = proto('room-dust', lambda: skin(lambda s, t: ((0.02 + 0.98 * t) * (1 + 0.20 * math.sin(3 * TAU * s) + 0.12 * math.sin(7 * TAU * s)) * math.sin(TAU * s) * 0.5, 0.0, (0.02 + 0.98 * t) * (1 + 0.20 * math.sin(3 * TAU * s) + 0.12 * math.sin(7 * TAU * s)) * math.cos(TAU * s) * 0.5), 18, 1).mirrored())
    R.lay('stone-paper', dust, [shift(x, 0.0325, zz) @ rot('y', 70 * k) @ sized(q, 1, q * 0.7) for k, (x, zz, q) in enumerate(((2.95, -1.16, 0.46), (2.38, -1.30, 0.34), (2.20, -0.84, 0.22)))])
    R.goods('apron', [R.right @ shift(-0.80, 2.02, 0.05)], 'stone-cloth-cream')
    R.hook(R.right, -0.80, 2.01)


def cheesemonger(R):
    """A cellar: a barrel vault of cool grey stone on two ribs, a low arch into the dark where the great wheels ripen."""
    b, spring = R.b, 2.20
    mid, half, rise = (b - 0.3) / 2, (b + 0.3) / 2, TOP - 2.20
    way = {'u': 2.72, 'w': 0.92, 'y0': 0.0, 'y1': 1.56, 'arch': True}
    R.put('stone-lead', fronted(parts.wall(b + 0.3, 0.0, spring, 0.30, [way], u0=-0.3), 0.30), T=R.back)
    R.put('stone-lead', skin(lambda s, t: (mid - half * math.cos(math.pi * s), spring + rise * math.sin(math.pi * s) * t, BACK), 12, 1))
    for T, a, c in ((R.left, 0.45, 2.6), (R.right, -2.6, -0.45)):
        R.put('stone-lead', wall(even(a, c, 0.72), [0, 0.7, 1.45, spring]), T=T)
        R.lay('stone-lead', proto('room-stone', stone_face), [T @ framed(a + 0.30 + 0.54 * i, 0.20, 0.52, 0.37) for i in range(4)])
    R.put('stone-lead', skin(lambda s, t: (mid - half * math.cos(math.pi * s), spring + rise * math.sin(math.pi * s), BACK + (FRONT - BACK) * t), 14, 3))
    for z0, z1 in ((-0.86, -0.62), (-1.90, -1.66)):
        arc = [(mid - half * math.cos(math.pi * k / 16), spring + rise * math.sin(math.pi * k / 16), mid - (half - 0.13) * math.cos(math.pi * k / 16), spring + (rise - 0.13) * math.sin(math.pi * k / 16)) for k in range(17)]
        R.put('stone-granite', loft([[(xo, yo, z0), (xi, yi, z0 + 0.02), (xi, yi, z1 - 0.02), (xo, yo, z1)] for xo, yo, xi, yi in arc]))
        R.put('stone-granite', *[block(min(x, x + s * 0.17), max(x, x + s * 0.17), spring - 0.17, spring, z0 - 0.03, z1 + 0.03, bevel=0.020) for x, s in ((-0.3, 1), (b, -1))], *[block(min(x, x + s * 0.12), max(x, x + s * 0.12), 0.0, spring - 0.17, z0, z1, bevel=0.012) for x, s in ((-0.3, 1), (b, -1))])
    R.put('stone-granite', *[geo(v).xf(shift(way['u'], 0, 0)) for v in tkit.voussoirs(way['w'], way['y1'], 0.10, thick=0.17, n=9, proud=0.030, bevel=0.0)], T=R.back)
    R.put('stone-granite', *[block(way['u'] + s * 0.46 - (0.17 if s < 0 else 0), way['u'] + s * 0.46 + (0.17 if s > 0 else 0), y, y + 0.375, -0.10, 0.024, bevel=0.0) for s in (-1, 1) for y in (0.02, 0.405, 0.79, 1.175)], T=R.back)

    # beyond: the wheels on their shelves down both sides, a slit of a window at the end
    u0, u1, z = way['u'] - 0.46, way['u'] + 0.46, -4.6
    for s, x in ((1, u0), (-1, u1)):
        R.put('stone-lead', wall([0.30, 1.1, 2.0] if s > 0 else [-2.0, -1.1, -0.30], [0, 1.1, 2.2]), T=shift(x, 0, BACK) @ rot('y', 90 * s))
    R.put('stone-lead', wall([u0, u0 + 0.35, u1 - 0.35, u1], [0, 1.25, 1.78, 2.2], ((u0 + 0.35, u1 - 0.35, 1.25, 1.78),)), T=shift(0, 0, z))
    R.daylight(shift(0, 0, z - 0.12), u0 + 0.2, u1 - 0.2, 1.15, 1.9)
    R.put('stone-dark', skin(lambda s, t: (u0 + (u1 - u0) * s, 2.2, z + 1.7 * t), 1, 1))
    R.put('stone-basalt', skin(lambda s, t: (u0 + (u1 - u0) * s, 0.029, BACK + (z - BACK) * t), 1, 2))
    shelf = lambda s, y: block(*sorted((u0 if s > 0 else u1, (u0 if s > 0 else u1) + s * 0.25)), y - 0.03, y, z + 0.05, BACK - 0.34, bevel=0.0)
    R.put('stone-wood-worn', *[shelf(s, y) for s in (-1, 1) for y in (0.42, 0.90, 1.38)])
    R.goods('wheel', [shift(x, y + 0.085 * j, zz) @ rot('y', 40 * k) @ sized(0.72, 0.95, 0.72) for s, x in ((1, u0 + 0.125), (-1, u1 - 0.125)) for y in (0.42, 0.90, 1.38) for k, zz in enumerate((-3.10, -3.42, -3.75, -4.1)) for j in range(1 + (k + int(y * 7)) % 2)], 'stone-wax')
    R.lay('lit-ember', proto('flame', fronts.flame), [shift(way['u'] + 0.06, 1.62, -3.5)])
    R.put('stone-iron', tube([(way['u'] + 0.06, 2.2, -3.5), (way['u'] + 0.06, 1.66, -3.5)], 0.004, 4), geo(lathe([(0, 1.585), (0.05, 1.59), (0.062, 1.615), (0.045, 1.606), (0, 1.60)], 10)).xf(shift(way['u'] + 0.06, 0, -3.5)))
    # a gate of iron, stood open against the wall
    D = shift(u1 + 0.02, 0, BACK + 0.05) @ rot('y', 68)
    bars = [(-0.06 - 0.105 * k) for k in range(8)]
    R.lay('stone-iron', square.made('stem', square.stem), [D @ shift(u, 0.10, 0) @ sized(0.008, 1.40 + 0.40 * math.sqrt(max(0.0, 1 - ((u + 0.43) / 0.46) ** 2)), 0.008) for u in bars])
    R.put('stone-iron', *[block(-0.86, 0.0, y, y + 0.035, -0.008, 0.008, bevel=0) for y in (0.12, 0.92, 1.46)], T=D)

    R.ground('stone-soot', 'stone-granite')
    R.stones('stone-granite', (0.60, 0.74, 0.88), 0.52)
    strewn = [shift(1.9 + 1.3 * R.r.random(), 0.034, -0.7 - 1.7 * R.r.random()) @ rot('y', 360 * R.r.random()) @ sized(0.30, 0.6, 0.30) for _ in range(12)]
    R.lay('stone-straw', square.made('straws', square.straws), strewn)
    R.S.set('stick', b - 0.24, 0.03, -2.16, 20, tilt=('z', -3))
    R.S.set('broom', b - 0.24, 0.03, -2.16, 20, tilt=('z', -3))
    R.goods('apron', [R.right @ shift(-1.22, 1.78, 0.05)], 'stone-cloth-blue')
    R.hook(R.right, -1.22, 1.77)


ROOMS = {'bronze': coppersmith, 'fruit': greengrocer, 'oil': eating_house, 'herbs': apothecary, 'loaves': bakery, 'cheese': cheesemonger}


# -- in the place of the plain room

def emptied(m, S):
    """The house less the room parts.dark_room() put behind this arch: its walls, its boards, its door and its floor."""
    inv = np.linalg.inv(S.M)
    for mat in ('stone-room', 'stone-timber', 'stone-timber-dark', 'stone-paving-inset'):
        kept = []
        for g in m.parts.get(('shell', mat), []):
            V = g.V @ inv[:3, :3].T + inv[:3, 3]
            lo, hi = V.min(axis=0), V.max(axis=0)
            if isinstance(g, tkit.Scattered) or lo[0] < -0.45 or hi[0] > S.w + 0.45 or lo[2] < -2.75 or hi[2] > 0.13 or hi[1] > 4.1:
                kept.append(g)
        m.parts[('shell', mat)] = kept


def back(shop):
    """What fronts.py leaves at the back of every shop: in the rooms made here only the lamp, the stool and the cat's dish."""
    was = {k: list(v) for k, v in shop.at.items()}
    _old['back'](shop)
    if shop.kind in ROOMS:
        for key in list(shop.at):
            if key[0] in ('stick', 'broom', 'apron') or key[0] == 'stool' and shop.kind == 'oil' or key[0] in ('bowl', 'grain') and shop.kind not in ('oil', 'fruit'):
                shop.at[key] = was.get(key, [])


def door(shop):
    """The iron on the back door, where there is still such a door."""
    if shop.kind not in ROOMS:
        _old['door'](shop)


def shop_counter(m, M, o, layer='shell', seed=0):
    """fronts.shop_counter() in a room of its own."""
    kind = fronts.TRADE.get((seed[0], seed[1])) if isinstance(seed, tuple) else None
    if kind not in ROOMS or m.name not in detail.FRONTS:
        return _old['shop_counter'](m, M, o, layer, seed)
    S = fronts.Shop(m, M, o, layer, seed)
    emptied(m, S)
    _old['shop_counter'](m, M, o, layer, seed)
    R = Room(S)
    ROOMS[kind](R)
    R.done()
    S.done()
    return None


def install():
    _old.update(shop_counter=buildings.shop_counter, back=fronts.Shop.back, door=fronts.Shop.door)
    fronts.Shop.back, fronts.Shop.door = back, door
    detail.shop_counter = buildings.shop_counter = shop_counter
