# What water leaves on stone, and what the tank with the four lions is made of: moss, lime, wet, lions of two hands, the shells over them, a trough
# whose lip is worn, lead pipe with its seam, a rope of water. Every piece is made once and laid; water runs down -y and off a wall that looks to +z.
import math

import numpy as np

import detail
import sculpt
import tkit
from polish import market, square, trades
from tkit import TAU, ball, block, geo, join, lathe, loft, move, prism, rot, shift, tube, turn

lay, size, made, soft = square.lay, square.size, square.made, square.soft
WET = 'stone-glass'                                                     # a skin of water: dark, and the sky in it


# -- what grows and what runs

def cushion(seed):
    """A cushion of moss, 1 m in radius, half as high as it is wide at most."""
    g = geo(ball(1.0, (0, 0, 0), 2, (1.0, 0.46, 1.0)))
    g.V[:, 1] = np.maximum(g.V[:, 1], -0.10)
    return soft(tkit.Geo(g.V * (1 + square.wobble(g.V, 0.7, 0.34, seed)[:, None] + square.wobble(g.V, 0.28, 0.12, seed + 3)[:, None]), g.L, g.C))


def streak(seed):
    """What has run down a wall from y = 0, a metre long: broad where it starts, in fingers where it dries."""
    r = tkit.rng(('streak', seed))
    rows, V, L = 9, [], []
    lean = 0.10 * (r.random() - 0.5)
    for i in range(rows):
        t = i / (rows - 1)
        half = 0.105 * (1 - t) ** 0.55 * (0.75 + 0.5 * r.random()) + 0.004
        mid = lean * t + 0.018 * (r.random() - 0.5)
        V += [(mid - half, -t, -0.003), (mid - half * 0.45, -t, 0.0045), (mid + half * 0.5, -t, 0.0045), (mid + half, -t, -0.003)]
    for i in range(rows - 1):
        L += [k for j in range(3) for k in (4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j)]
    return square.facing(tkit.Geo(np.array(V), np.array(L), np.full(3 * (rows - 1), 4)), 'z')


def patch(seed):
    """A stain about a metre across lying on y = 0, its edge ragged and gone into what it lies on."""
    return trades.sheet(lambda u, v: ((u, 0.0, v), (0, 1, 0)), lambda a: 1.0, seed, (0.55, 0.88, 1.0), 20, 0.55, 0.012)


def moss(m, spots, seed=0, mats=('stone-leaf-box', 'stone-grass', 'stone-leaf-box')):
    """Cushions at each (x, y, z, how wide, how high), turned and tinted by chance; on a wall give a matrix instead of x, y, z."""
    r = tkit.rng(('moss', m.name, seed))
    by = {}
    for i, spot in enumerate(spots):
        if i % 5 in (0, 1, 3) and len(spots) > 6:                           # two in five are enough to say damp
            continue
        M = spot[0] if len(spot) == 3 else shift(*spot[:3])
        w, h = spot[-2:]
        by.setdefault((mats[int(len(mats) * r.random())], 0), []).append(M @ rot('y', 360 * r.random()) @ size(w * (0.8 + 0.4 * r.random()), h, w * (0.7 + 0.4 * r.random())))
    for (mat, k), mats_ in by.items():
        lay(m, mat, made('cushion-%d' % k, cushion, k), mats_)


def runs(m, mat, spots, seed=0):
    """Streaks at each (4x4 whose +z looks out of the wall, how wide, how long)."""
    r = tkit.rng(('runs', m.name, mat, seed))
    by = {}
    for M, w, h in spots:
        by.setdefault(0 * int(3 * r.random()), []).append(M @ size(w / 0.2 * (-1 if r.random() < 0.5 else 1), h, 1.0))
    for k, mats in by.items():
        mats = [M if np.linalg.det(M[:3, :3]) > 0 else M @ size(-1, 1, 1) for M in mats]
        lay(m, mat, made('streak-%d' % k, streak, k), mats)


def patches(m, mat, spots):
    """Stains at each (4x4 whose +y looks out of what they lie on, half length, half width)."""
    for k in range(2):
        mats = [M @ size(a, 1.0, b) for i, (M, a, b) in enumerate(spots) if i % 2 == k]
        if mats:
            lay(m, mat, made('patch-%d' % k, patch, 3 * k + 1), mats)


# -- the lions

def lion_head():
    """A lion's mask cut in large forms, half a metre high, looking to +z off z = 0: a brow over deep eyes, a broad nose, a mouth open round the spout,
    and a mane of two rings of thick locks. No lock is thinner than the net it is cast in: thinner ones tore, and there was no face left."""
    ell, path, both, carve, blend = sculpt.ell, sculpt.path, sculpt.both, sculpt.carve, sculpt.blend
    face = blend(0.040, ell((0, 0.030, 0.040), (0.140, 0.142, 0.095)), both(ell((0.084, -0.030, 0.082), (0.050, 0.058, 0.052))), ell((0, -0.140, 0.092), (0.056, 0.038, 0.052)))
    face = blend(0.016, face, path([(0, 0.105, 0.112), (0, 0.045, 0.158), (0, 0.004, 0.192)], [0.026, 0.028, 0.032]), both(ell((0.043, -0.036, 0.166), (0.050, 0.037, 0.046))))
    face = carve(face, both(ell((0.064, 0.044, 0.158), (0.037, 0.025, 0.036), (0, 0, -14))), 0.010)
    face = blend(0.008, face, both(path([(0.018, 0.078, 0.162), (0.056, 0.092, 0.160), (0.108, 0.070, 0.112)], [0.018, 0.021, 0.014])))
    face = blend(0.003, face, both(ell((0.061, 0.042, 0.122), (0.025, 0.018, 0.024))))
    face = blend(0.006, face, ell((0, 0.006, 0.218), (0.042, 0.021, 0.019)))
    face = carve(face, path([(0, -0.022, 0.226), (0, -0.056, 0.214)], [0.009, 0.011]), 0.005)
    face = carve(face, both(ell((0.026, -0.006, 0.232), (0.010, 0.008, 0.012))), 0.003)
    face = carve(face, blend(0.014, ell((0, -0.092, 0.180), (0.052, 0.027, 0.080)), both(path([(0.034, -0.088, 0.180), (0.076, -0.104, 0.130)], [0.018, 0.012]))), 0.005)
    face = carve(face, both(path([(0.018, 0.140, 0.140), (0.014, 0.102, 0.160)], [0.010, 0.009])), 0.008)
    face = face.through(np.diag([1.10, 1.10, 1.10, 1.0]))
    ears = both(carve(ell((0.138, 0.146, 0.092), (0.042, 0.045, 0.028), (0, 18, -28)), ell((0.140, 0.144, 0.122), (0.025, 0.028, 0.024), (0, 18, -28)), 0.005))
    r = tkit.rng('lion-head')
    locks = []
    for row, (n, r0, r1, z0, z1, thick) in enumerate(((13, 0.152, 0.222, 0.092, 0.070, 0.030), (15, 0.186, 0.252, 0.042, 0.022, 0.032))):
        for k in range(n):
            a = TAU * (k + 0.5 * row) / n
            s = 1.0 if math.sin(a) >= 0 else -1.0
            long = 0.94 + 0.16 * r.random() + 0.12 * max(0.0, -math.cos(a))
            line = []
            for j in range(5):
                u = j / 4
                b = a + s * 0.34 * u * u * (0.35 + 0.65 * abs(math.sin(a)))
                q = r0 + (r1 - r0) * u * long
                line.append((q * math.sin(b), 0.004 + q * math.cos(b), z0 + (z1 - z0) * u + 0.020 * math.sin(math.pi * u)))
            locks.append(path(line, [thick * f for f in (0.80, 1.0, 0.95, 0.72, 0.40)]))
    head = blend(0.008, blend(0.012, face, ears), blend(0.005, *locks), ell((0, 0.0, 0.0), (0.210, 0.215, 0.050)))
    head = sculpt.within(head, sculpt.slab((-0.4, -0.4, -0.02), (0.4, 0.4, 0.4)))
    return detail.seen(sculpt.mould(head, 0.0060, 8600, eps=0.0050), lambda P: P[:, :, 2].max(axis=1) > -0.012)


def lion(kind):
    """A lion's mask half a metre high, looking to +z off z = 0. 0 is lion_head(); 1 an old one by another hand: a long heavy face, lids half shut,
    the mane in rows of thick straight locks and a beard."""
    if kind == 0:
        return lion_head()
    ell, path, both, carve, blend = sculpt.ell, sculpt.path, sculpt.both, sculpt.carve, sculpt.blend
    face = blend(0.05, ell((0, 0.040, 0.046), (0.130, 0.150, 0.088)), both(ell((0.080, -0.046, 0.076), (0.048, 0.072, 0.054))), ell((0, -0.166, 0.092), (0.054, 0.050, 0.058)))
    face = blend(0.018, face, both(path([(0.014, 0.104, 0.150), (0.058, 0.106, 0.156), (0.112, 0.060, 0.112)], [0.020, 0.027, 0.020])), path([(0, 0.110, 0.128), (0, 0.040, 0.160), (0, -0.014, 0.204)], [0.030, 0.036, 0.038]),
                 both(ell((0.046, -0.066, 0.170), (0.054, 0.042, 0.054), (0, 14, -10))))
    face = blend(0.008, face, ell((0, -0.020, 0.226), (0.050, 0.026, 0.020)), both(ell((0.040, -0.026, 0.208), (0.020, 0.018, 0.022))))
    face = carve(face, both(ell((0.064, 0.050, 0.156), (0.038, 0.021, 0.032), (0, 0, 12))), 0.010)
    face = blend(0.003, face, both(ell((0.062, 0.048, 0.122), (0.030, 0.021, 0.024))), both(path([(0.028, 0.046, 0.140), (0.054, 0.062, 0.150), (0.080, 0.054, 0.142), (0.098, 0.034, 0.120)], [0.007, 0.012, 0.011, 0.006])),
                 both(path([(0.034, 0.034, 0.142), (0.060, 0.024, 0.142), (0.088, 0.030, 0.124)], [0.006, 0.009, 0.006])))
    face = carve(face, both(ell((0.058, 0.044, 0.150), (0.010, 0.007, 0.016))), 0.001)
    face = carve(face, path([(0, -0.046, 0.232), (0, -0.092, 0.212)], [0.0070, 0.0090]), 0.006)
    face = carve(face, path([(0, 0.150, 0.150), (0, 0.100, 0.166)], [0.012, 0.007]), 0.012)
    face = carve(face, both(path([(0.030, 0.128, 0.152), (0.072, 0.128, 0.140), (0.106, 0.100, 0.112)], [0.004, 0.005, 0.003])), 0.006)
    face = carve(face, blend(0.012, ell((0, -0.116, 0.180), (0.048, 0.026, 0.090)), both(path([(0.034, -0.112, 0.176), (0.078, -0.140, 0.120)], [0.015, 0.008]))), 0.005)
    beard = [path([(x, -0.160, 0.128 - abs(x)), (x * 1.2, -0.205, 0.120 - abs(x)), (x * 1.05, -0.250 + 0.5 * abs(x), 0.090 - abs(x))], [0.019, 0.017, 0.004]) for x in (-0.050, -0.018, 0.018, 0.050)]
    face = blend(0.004, blend(0.006, face, path([(-0.048, -0.142, 0.132), (0, -0.154, 0.162), (0.048, -0.142, 0.132)], [0.011, 0.016, 0.011])), *beard)
    rows, bend, tail = ((13, 0.146, 0.206, 0.088, 0.070, 0.0300), (17, 0.172, 0.250, 0.036, 0.014, 0.0275)), 0.10, 0.02
    face = face.through(np.diag([1.13, 1.13, 1.13, 1.0]))
    ears = both(carve(ell((0.142, 0.150, 0.080), (0.040, 0.044, 0.030), (0, 18, -28)), ell((0.142, 0.147, 0.110), (0.024, 0.029, 0.026), (0, 18, -28)), 0.005))
    r = tkit.rng(('lion', kind))
    locks = []
    for row, (n, r0, r1, z0, z1, thick) in enumerate(rows):
        for k in range(n):
            a = TAU * (k + 0.5 * (row % 2)) / n
            s = 1.0 if math.sin(a) >= 0 else -1.0
            long = 0.90 + 0.22 * r.random() + 0.10 * max(0.0, -math.cos(a))
            line = []
            for j in range(6):
                u = j / 5
                b = a + s * (bend * u * u - tail * math.sin(math.pi * u)) * (0.4 + 0.6 * abs(math.sin(a)))
                q = r0 + (r1 - r0) * u * long
                line.append((q * math.sin(b) * 0.98, 0.004 + q * math.cos(b), z0 + (z1 - z0) * u + 0.026 * math.sin(math.pi * u)))
            locks.append(path(line, [thick * k_ for k_ in (0.75, 0.95, 1.0, 0.98, 0.86, 0.40)]))
    head = blend(0.006, blend(0.010, face, ears), blend(0.0025, *locks), ell((0, 0.0, 0.0), (0.205, 0.210, 0.045)))
    head = sculpt.within(head, sculpt.slab((-0.4, -0.4, -0.02), (0.4, 0.4, 0.4)))
    return detail.seen(sculpt.mould(head, 0.0060, 2500, eps=0.0040, dear=lambda P: np.clip(1.3 - np.hypot(P[:, 0], P[:, 1]) / 0.17, 0, 1)), lambda P: P[:, :, 2].max(axis=1) > -0.012)


def spout():
    """The bronze the water leaves by: a short pipe along +z from the origin with a rolled lip, hollow as far as one sees."""
    return turn(lathe([(0.021, -0.16), (0.021, -0.012), (0.027, -0.006), (0.028, 0.004), (0.022, 0.008), (0.017, 0.002), (0.015, -0.050), (0, -0.052)], 18), 'x', 90)


def fall_at(v, t):
    return -4.905 * t * t, v * t


def jet(v=1.26, drop=0.82):
    """A rope of water leaving the origin along +z at v metres a second and falling drop: it draws together and twists as it goes."""
    end = math.sqrt(drop / 4.905)
    rings, n, k = [], 11, 12
    for i in range(k + 1):
        t = end * (i / k) ** 0.8
        y, z = fall_at(v, t)
        d = np.array([0, -9.81 * t, v])
        d = d / np.linalg.norm(d)
        up = np.array([0, d[2], -d[1]])
        q = 0.0165 * (1 + 3.6 * t) ** -0.42 * (1 + 0.10 * math.sin(9 * i))
        rings.append([tuple(np.array([0, y, z]) + q * (1 + 0.20 * math.cos(2 * (a + 0.55 * i))) * (np.array([1.0, 0, 0]) * math.cos(a) + up * math.sin(a))) for a in (TAU * j / n for j in range(n))])
    return loft(rings)


# -- the tank's front

def shell():
    """A scallop for a niche's head: its hinge at the origin, 0.57 m in radius, hollow, thirteen ribs, its edge coming forward 0.27 m."""
    a_, t_ = 53, (0.0, 0.10, 0.28, 0.50, 0.74, 0.93, 1.0)
    V, L = [], []
    for t in t_:
        for i in range(a_):
            a = math.pi * i / (a_ - 1)
            rib = 0.5 - 0.5 * math.cos(13 * 2 * a)
            q = 0.570 * t * (1 - 0.035 * (1 - rib) * (t > 0.9))
            V.append((q * math.cos(a), q * math.sin(a), 0.27 * (1 - math.sqrt(max(0.0, 1 - (0.96 * t) ** 2))) + 0.034 * t * rib))
    for j in range(len(t_) - 1):
        for i in range(a_ - 1):
            L += [a_ * j + i, a_ * j + i + 1, a_ * (j + 1) + i + 1, a_ * (j + 1) + i]
    return soft(square.facing(tkit.Geo(np.array(V), np.array(L), np.full(len(L) // 4, 4)), 'z'))


def plaque():
    """The slab a lion looks out of: a raised edge, a sunk field, on z = 0 and 0.70 m square, its corners gone soft."""
    return join(block(-0.33, 0.33, -0.33, 0.33, -0.05, 0.018, bevel=0.006), move(square.frame(0.60, 0.62, 0.030), 0, 0, 0.012))


def column_():
    """A little column with its base and its capital of leaves, 1.60 m: (shaft, the marble parts)."""
    shaft = lathe([(0.066, 0.110), (0.070, 0.13), (0.071, 0.50), (0.066, 1.02), (0.060, 1.345), (0.066, 1.355), (0.066, 1.37)], 20)
    foot = join(block(-0.095, 0.095, 0, 0.042, -0.095, 0.095, bevel=0.006), lathe([(0.0, 0.042), (0.090, 0.042), (0.096, 0.056), (0.088, 0.070), (0.076, 0.076), (0.074, 0.086), (0.082, 0.094), (0.080, 0.106), (0.066, 0.114), (0, 0.114)], 20))
    bell = lathe([(0.058, 1.365), (0.060, 1.45), (0.072, 1.52), (0.094, 1.556), (0, 1.556)], 16)
    leaves = [geo(square.leaf_up(0.034, 0.105 if k % 2 else 0.150, (0.062, 0.066, 0.068, 0.072, 0.086, 0.108, 0.112))).xf(rot('y', 45 * k) @ shift(0, 1.372, 0)) for k in range(8)]
    top = block(-0.098, 0.098, 1.552, 1.60, -0.098, 0.098, bevel=0.007)
    return geo(shaft), tkit.merge([geo(foot), geo(bell), geo(top), *leaves])


def bricked(by, face, y0, y1, gaps, x0, x1, seed, row=0.066):
    """Bricks over a wall from y0 to y1 but for what gaps(y) gives as [(from, to)]: laid in bond, cut where they meet an opening."""
    r = tkit.rng(('bricked', seed))
    n = round((y1 - y0) / row)
    for k in range(n):
        y = y0 + (y1 - y0) * (k + 0.5) / n
        stops = [x0, *[v for g in sorted(gaps(y)) for v in g], x1]
        for a, b in zip(stops[::2], stops[1::2]):
            if b - a < 0.03:
                continue
            c = max(1, round((b - a) / 0.262 + (0.5 if k % 2 and b - a > 0.4 else 0.0)))
            cuts = [a + (b - a) * i / c for i in range(c + 1)]
            if k % 2 and c > 1:
                cuts = [a, *[v - (b - a) / c / 2 for v in cuts[1:]], b]
            for u, v in zip(cuts, cuts[1:]):
                M = face @ shift((u + v) / 2, y, 0.003 * int(3 * r.random()) - (0.007 if r.random() < 0.09 else 0.0)) @ rot('z', 0.5 * (r.random() - 0.5)) @ size((v - u - 0.010) / trades.BRICK[0], ((y1 - y0) / n - 0.011) / trades.BRICK[1], 1.0)
                by.setdefault((('stone-clay', 'stone-brick', 'stone-clay', 'stone-leather', 'stone-brick', 'stone-clay', 'stone-dado')[int(7 * r.random())], 'brick'), []).append(M)


def worn_rim(prof, x0, x1, z0, z1, dips, seed=0):
    """A trough's wall run round a rectangle, its front lip hollowed at each (x, how deep, how wide) where jars are set down, all of it a little out of true."""
    xs = np.linspace(x0, x1, 27)[1:-1]
    round_ = [(x0, z1, -1, 1)] + [(x, z1, 0, 1) for x in xs] + [(x1, z1, 1, 1), (x1, (z0 + z1) / 2, 1, 0), (x1, z0, 1, -1)] + [(x, z0, 0, -1) for x in np.linspace(x1, x0, 9)[1:-1]] + [(x0, z0, -1, -1), (x0, (z0 + z1) / 2, -1, 0)]
    top = max(y for _, y in prof)
    rings = []
    for x, z, sx, sz in round_:
        low = sum(d * math.exp(-((x - at) / w) ** 2) for at, d, w in dips) if sz == 1 else 0.0
        n = 0.004 * float(square.wobble(np.array([[x, 0, z]]), 0.4, 1.0, seed)[0])
        rings.append([(x + sx * o, y - (low + n) * (y > top - 0.03) - low * 0.6 * (top - 0.06 < y <= top - 0.03), z + sz * (o + n)) for o, y in prof])
    return loft(rings, loop=True)


# -- lead

def lead(path, rad=0.062, seg=14):
    """A pipe as plumbers made it, a sheet of lead bent round a rod: not quite round, and where its edges meet on top a seam run with lead."""
    pts = [np.array(p, dtype=float) for p in path]
    rings = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        side = np.cross([0, 1.0, 0], d)
        side = side / np.linalg.norm(side) if np.linalg.norm(side) > 1e-3 else np.array([1.0, 0, 0])
        up = np.cross(d, side)
        ring = []
        for j in range(seg):
            a = TAU * j / seg
            c = abs((a + math.pi) % TAU - math.pi)
            q = rad * (1 + (0.24 if j == 0 else 0.03 if c < 0.6 else 0.0)) * (1 - 0.05 * abs(math.sin(a)))
            ring.append(tuple(p + side * q * math.sin(a) + up * q * math.cos(a)))
        rings.append(ring)
    return loft(rings)


def wiped():
    """A joint wiped with a cloth while the solder was soft: an egg of metal round the pipe, along z, for a pipe 0.062 in radius."""
    g = geo(turn(lathe([(0.060, -0.105), (0.068, -0.098), (0.083, -0.062), (0.094, -0.020), (0.095, 0.022), (0.082, 0.064), (0.068, 0.098), (0.060, 0.105)], 20), 'x', 90))
    g.V *= 1 + square.wobble(g.V, 0.05, 0.030, 4)[:, None]
    return soft(g)


def collar():
    """A plate cast on the pipe with the maker's mark: a raised frame with a star in it, lying on top, along z."""
    band = turn(lathe([(0.060, -0.055), (0.071, -0.052), (0.071, 0.052), (0.060, 0.055)], 18), 'x', 90)
    plate = join(block(-0.036, 0.036, 0.062, 0.077, -0.095, 0.095, bevel=0.003), *[block(x0, x1, 0.077, 0.081, z0, z1, bevel=0) for x0, x1, z0, z1 in ((-0.033, 0.033, -0.092, -0.086), (-0.033, 0.033, 0.086, 0.092), (-0.033, -0.027, -0.086, 0.086), (0.027, 0.033, -0.086, 0.086))],
                 *[move(lathe([(0.011, 0), (0.007, 0.004), (0, 0.005)], 8), 0, 0.077, z) for z in (-0.055, -0.018, 0.018, 0.055)])
    return join(band, plate)


def trestle(m, M, wide=0.36, high=0.80, spread=0.30, seed=0):
    """A trestle: a beam worn hollow where pipes have lain, four legs let into it and pegged, a stretcher either end and one along."""
    r = tkit.rng(('trestle', seed))
    beam = [((x, y - 0.012 * math.exp(-(x / 0.07) ** 2) * (y > high - 0.02), z)) for x in np.linspace(-wide / 2, wide / 2, 7) for y, z in ((high - 0.085, -0.043), (high - 0.085, 0.043), (high - 0.008, 0.043), (high, 0.034), (high, -0.034), (high - 0.008, -0.043))]
    m.add('stone-wood-grey', geo(loft([beam[6 * i:6 * i + 6] for i in range(7)])).xf(M))
    b = market.Lay(m, ('trestle', seed))
    legs = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            legs.append(market.stick((sx * (wide / 2 - 0.055), high - 0.03, sz * 0.024), (sx * (wide / 2 - 0.02 + 0.03 * r.random()), -0.03, sz * spread), 0.052, 0.045, (0, 0, 1)))
        y = high * 0.36
        legs.append(market.stick((sx * (wide / 2 - 0.036), y, -spread * 0.68), (sx * (wide / 2 - 0.036), y + 0.01, spread * 0.68), 0.045, 0.024))
    legs.append(market.stick((-wide / 2 + 0.03, high * 0.36 + 0.03, 0.0), (wide / 2 - 0.03, high * 0.36 + 0.03, 0.0), 0.05, 0.026))
    b.build('stone-timber', legs, 'shell', M)
    b.done()
    lay(m, 'stone-wood-worn', made('peg', lathe, [(0, 0), (0.010, 0.0), (0.009, 0.016), (0, 0.020)], 7), [M @ shift(sx * (wide / 2 - 0.05), high - 0.045, sz * 0.043) @ rot('x', 90 * sz) for sx in (-1, 1) for sz in (-1, 1)])


def shears(m, M):
    """A plumber's shears lying open: two blades on a rivet, their grips bent apart. 0.42 m."""
    def half():
        return join(prism([(0, 0), (0.016, 0.01), (0.020, 0.09), (0.004, 0.155), (-0.004, 0.06)], 0, 0.006, 'y', 0.0015), tube([(0.006, 0.004, 0.005), (0.030, 0.006, -0.06), (0.036, 0.007, -0.16), (0.020, 0.007, -0.235), (0.028, 0.007, -0.262)], [0.009, 0.0085, 0.0075, 0.0085, 0.007], 7))
    g = made('shears', half)
    m.add('stone-iron', [g.xf(M @ rot('y', 9)), g.xf(M @ shift(0, 0.018, 0) @ rot('z', 180) @ rot('y', 9)), geo(lathe([(0, 0), (0.010, 0), (0.008, 0.022), (0, 0.024)], 9)).xf(M)])


def mallet(m, M, k=1.0):
    """A wooden mallet lying: its head along x at the origin, its handle to +z."""
    m.add('stone-wood-red', geo(turn(lathe([(0, -0.085), (0.046, -0.082), (0.052, -0.066), (0.055, 0.0), (0.052, 0.066), (0.046, 0.082), (0, 0.085)], 18), 'z', 90)).xf(M @ shift(0, 0.053 * k, 0) @ size(k)))
    m.add('stone-wood-worn', geo(tube([(0, 0.053, -0.07), (0, 0.050, 0.06), (0, 0.030, 0.20), (0, 0.018, 0.30)], [0.013, 0.013, 0.015, 0.017], 10)).xf(M @ size(k)))


def drip():
    """A splash of lead gone hard on the ground, 1 m across, thick at its middle."""
    return square.whirl([(1.0, -0.02), (0.9, 0.10), (0.55, 0.16), (0, 0.13)], 14, lambda k, a, q, y: (q * (1 + 0.34 * math.sin(3 * a + 1) + 0.18 * math.sin(7 * a)) if k < 3 else q, y))
