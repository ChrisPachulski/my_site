# What stands in the open square: the fountain and what is left on its rim, two benches, four braziers, the clusters of jars along
# the fronts, five plants in five pots, and what lies on the paving: leaves in drifts, straw, crumbs, feathers, a drain.
#
# install() sets these over the boards' generators for the forecourt alone. Two things that layout.py asks for once and sets down
# several times (the brazier, the bench) and the pots, which it asks for by fours, are made one a place: see each_its_own().
#
# A shape that is laid three times or more is made once here (made()) and laid by matrix, so a jar costs its bytes once
# however many stand about. Everything is in metres and stands on y = 0; a cluster of jars alone stands on BED, since
# export_site.py lays those 5 cm down.
import math

import bpy  # noqa: F401
import numpy as np

import civic
import detail
import flora
import layout
import props
import sculpt
import tkit
from tkit import TAU, ball, block, geo, join, lathe, loft, merge, move, place, prism, rot, scatter, shift, tube, turn

BED = 0.038                                                           # a centimetre into the paving, whose slabs lie a little under y = 0
STONE = 'stone-travertine'
_old = {}
_made = {}


# -- hands' tools

def made(key, fn, *a):
    """A shape made once under a key: the same arrays each time, so export_site.py knows it for the same piece."""
    if key not in _made:
        _made[key] = geo(fn(*a))
    return _made[key]


class Alone(list):
    """One matrix, in a list that says it has two: export_site.py lays by matrix only what a model has more than one of, and bakes the
    rest where it stands, so the same jar in eight clusters would be fetched eight times."""
    def __len__(self):
        return 2


def lay(m, mat, proto, mats, layer='shell'):
    g = scatter(proto, mats if isinstance(mats, list) else [mats])
    if list.__len__(g.mats) == 1:
        g.mats = Alone(g.mats)
    m.add(mat, g, layer)


def size(*k):
    k = k * 3 if len(k) == 1 else k
    return np.diag([*k, 1.0])


def smooth(pts, n=3):
    """The points on a curve through them (Catmull-Rom), n a stretch; a turned profile never crosses its axis."""
    return [tuple(max(0.0, v) if i == 0 else v for i, v in enumerate(p)) for p in sculpt.curve([np.array(p, dtype=float) for p in pts], n)]


def soft(g):
    """A shape shaded round all over: each corner's normal is the mean of the faces that meet there, so an egg needs few of them."""
    T, k = [], 0
    for c in g.C:
        T += [(g.L[k], g.L[k + i], g.L[k + i + 1]) for i in range(1, c - 1)]
        k += c
    T = np.array(T, dtype=np.int64)
    A = g.V[T]
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    _, same = np.unique(np.round(g.V, 5), axis=0, return_inverse=True)
    N = np.zeros((same.max() + 1, 3))
    for i in range(3):
        np.add.at(N, same.ravel()[T[:, i]], face)
    N = N[same.ravel()[T]]
    N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    return sculpt.Skin(g.V, T, N.reshape(-1, 3), np.zeros(len(T) * 3), None, None)


def creased(g, degrees=38.0):
    """A shape shaded round where its faces meet at less than an angle, and sharp elsewhere, as export_site.py does it, with its normals its own."""
    s = soft(g)
    T = s.L.reshape(-1, 3)
    A = s.V[T]
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    unit = face / np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-12)
    at = {}
    for i, t in enumerate(T):
        for v in t:
            at.setdefault(int(v), []).append(i)
    least, N = math.cos(math.radians(degrees)), np.zeros((len(T), 3, 3))
    for i, t in enumerate(T):
        for k, v in enumerate(t):
            near = at[int(v)]
            N[i, k] = face[[j for j in near if unit[j] @ unit[i] > least] or [i]].sum(axis=0)
    N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    s.N = N.reshape(-1, 3)
    return s


def skins(parts):
    """Several shapes with normals of their own as one."""
    off = np.cumsum([0] + [len(p.V) for p in parts[:-1]])
    return sculpt.Skin(np.concatenate([p.V for p in parts]), np.concatenate([p.L + o for p, o in zip(parts, off)]).reshape(-1, 3), np.concatenate([p.N for p in parts]), np.zeros(sum(len(p.L) for p in parts)), None, None)


def whirl(profile, seg, change):
    """A lathe whose points change(k of the profile, angle, r, y) may move: a rim out of true, a broken edge, a wall in lobes. The
    first and last points of the profile are on the axis."""
    rows = []
    for k, (r, y) in enumerate(profile):
        if r < 1e-6:
            rows.append([(0.0, y, 0.0)])
            continue
        row = []
        for j in range(seg):
            a = TAU * j / seg
            r2, y2 = change(k, a, r, y)
            row.append((r2 * math.sin(a), y2, r2 * math.cos(a)))
        rows.append(row)
    V, at = [], []
    for row in rows:
        at.append(len(V))
        V += row
    L, C = [], []
    for k in range(len(rows) - 1):
        a, b = at[k], at[k + 1]
        for j in range(seg):
            i = (j + 1) % seg
            if len(rows[k]) == 1:
                f = (a, b + i, b + j)
            elif len(rows[k + 1]) == 1:
                f = (a + j, a + i, b)
            else:
                f = (a + j, a + i, b + i, b + j)
            L += f
            C.append(len(f))
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.array(C, dtype=np.int64))


def stem():
    """A bar 1 m long and 1 m in radius, for a matrix to draw out."""
    return tube([(0, 0, 0), (0, 1, 0)], 1.0, 4, caps=False)


def span(a, b, r):
    """The 4x4 that draws stem() out from a to b, r thick."""
    d = np.array(b) - np.array(a)
    n = np.linalg.norm(d)
    y = d / n
    x = np.cross(y, (0, 0, 1) if abs(y[2]) < 0.9 else (1, 0, 0))
    x = x / np.linalg.norm(x)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x * r, d, np.cross(x, y) * r, a
    return M


def ribbon(path, wide, thick, across=(0, 0, 1), ridge=0.0):
    """A strap along a path: a jar's handle, a scroll of stone. Its section is a flat oval, wide along across, with a ridge down its back."""
    pts = [np.array(p, dtype=float) for p in path]
    s = np.array(across, dtype=float)
    n = len(pts)
    w = wide if isinstance(wide, (list, tuple)) else [wide] * n
    t = thick if isinstance(thick, (list, tuple)) else [thick] * n
    rings = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        out = np.cross(s, d / np.linalg.norm(d))
        a, b = w[i] / 2, t[i] / 2
        rings.append([tuple(p + s * u * a + out * v * b) for u, v in ((-1, 0.0), (-0.62, 0.95), (0, 1.0 + ridge), (0.62, 0.95), (1, 0.0), (0, -1))])
    return loft(rings)


def spiral(cx, cy, r0, r1, a0, turns, n=18):
    """Points of a curl in a plane, from r0 out to r1."""
    out = []
    for k in range(n + 1):
        t = k / n
        a, r = a0 + turns * TAU * t, r0 + (r1 - r0) * t ** 1.15
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def plate(x, z, rows, across=9, deep=4, change=None):
    """A slab x by z with a moulded edge all round: rows of (how far out, y) up its side and in over its top. change(P) may wear it."""
    def side(u0, u1, n):
        """Closer together near the corners, where an edge goes first."""
        return [u0 + (u1 - u0) * (0.5 - 0.5 * math.cos(math.pi * (0.16 + 0.84 * (k / n)))) if k else u0 for k in range(n)]
    rings = []
    for o, y in rows:
        a, b = x / 2 + o, z / 2 + o
        ring = [(u, y, -b) for u in np.linspace(-a, a, across + 1)[:-1]] + [(a, y, v) for v in np.linspace(-b, b, deep + 1)[:-1]]
        ring += [(u, y, b) for u in np.linspace(a, -a, across + 1)[:-1]] + [(-a, y, v) for v in np.linspace(b, -b, deep + 1)[:-1]]
        rings.append(ring)
    g = geo(loft(rings))
    if change is not None:
        g.V = change(g.V)
    return g


def wobble(P, big, amount, seed=0):
    return amount * sculpt.noise(np.asarray(P, dtype=np.float32), big, seed)


def drape(path, wide, folds=5, deep=0.02, seed=0, thick=0.007, n=13, lie=None):
    """A cloth laid over something. path is (y, z) along its fall; it is wide across x, gathered into folds that grow as it hangs.
    lie(i / its rows) gives 0 where it lies flat, 1 where it hangs free."""
    rr = tkit.rng(('drape', seed))
    ph = [rr.random() * TAU for _ in range(4)]
    pts = [np.array(p, dtype=float) for p in path]
    k = len(pts)
    top, low = [], []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        out = np.array([d[1], -d[0]])                                 # to the cloth's upper side
        free = lie(i / (k - 1)) if lie else 1.0
        a_, b_ = [], []
        for j in range(n):
            u = 2 * j / (n - 1) - 1
            x = u * wide / 2 * (1 - 0.16 * free) + 0.012 * math.sin(3 * i / k * TAU + ph[0]) + 0.02 * u * math.sin(i * 0.9 + ph[3])
            f = math.sin(folds * math.pi * u + ph[1] + 0.5 * math.sin(2.2 * i / k + ph[2])) + 0.30 * math.sin(folds * 1.6 * math.pi * u + ph[3])
            lift = deep * (0.22 + 0.78 * free) * (f + 1.45) * 0.5
            q = p + out * (lift + thick * (2.6 if i in (0, k - 1) else 1.0))                         # a hem, turned up double
            drop = 0.018 * free * math.sin(2.3 * u + ph[2]) if i in (0, k - 1) else 0.0
            a_.append((x, q[0] + drop, q[1]))
            q = p + out * lift
            b_.append((x, q[0] + drop, q[1]))
        top.append(a_)
        low.append(b_)
    return loft([a + b[::-1] for a, b in zip(top, low)])


def stone_edge(P, seed, amount=0.0025):
    """Stone that has been out of doors: nothing on it quite straight."""
    for i in range(3):
        P[:, i] += wobble(P + i * 3.1, 0.16, amount, seed + i)
    return P


# -- what is laid many times

def egg():
    """An egg in its shell: one step, 0.11 m long, of the moulding under a rim. It faces +z, on z = 0."""
    def sheet(rows):
        n = len(rows[0])
        L = [i for k in range(len(rows) - 1) for j in range(n - 1) for i in (n * k + j, n * k + n + j, n * k + n + 1 + j, n * k + 1 + j)]
        return soft(facing(tkit.Geo(np.array([p for row in rows for p in row]), np.array(L), np.full(len(L) // 4, 4)), 'z'))
    oval = sheet([[(0.027 * math.sin(t) * math.cos(a), 0.038 * math.cos(t), 0.030 * math.sin(t) * math.sin(a)) for a in np.linspace(0, math.pi, 5)] for t in (0.15, 0.95, 1.85, 2.95)])
    rind = sheet([[(q * math.sin(a), 0.004 - q * 1.30 * math.cos(a), z) for a in np.linspace(-2.6, 2.6, 7)] for q, z in ((0.0325, 0.0), (0.0425, 0.020), (0.0525, 0.0))])
    return sculpt.Skin(np.concatenate([oval.V, rind.V]), np.concatenate([oval.L, rind.L + len(oval.V)]).reshape(-1, 3), np.concatenate([oval.N, rind.N]), np.zeros(len(oval.L) + len(rind.L)), None, None)


def pearl():
    """Half an egg on z = 0 and nothing round it, 0.045 m wide: for a moulding too high up, or too small, to show more."""
    rows = [[(0.0225 * math.sin(t) * math.cos(a), 0.033 * math.cos(t), 0.022 * math.sin(t) * math.sin(a)) for a in np.linspace(0, math.pi, 5)] for t in (0.25, 1.0, 1.9, 2.9)]
    L = [i for k in range(3) for j in range(4) for i in (5 * k + j, 5 * k + 5 + j, 5 * k + 6 + j, 5 * k + 1 + j)]
    return soft(facing(tkit.Geo(np.array([p for row in rows for p in row]), np.array(L), np.full(12, 4)), 'z'))


def facing(g, axis):
    """An open sheet with its faces turned to look along +axis."""
    i = 'xyz'.index(axis)
    out, k = [], 0
    for c in g.C:
        f = list(g.L[k:k + c])
        k += c
        P = g.V[f]
        n = np.cross(P[1] - P[0], P[2] - P[0]) + (np.cross(P[2] - P[0], P[3] - P[0]) if c == 4 else 0)
        out += f if n[i] >= 0 else f[::-1]
    return tkit.Geo(g.V, np.array(out, dtype=np.int64), g.C)


def leaf(curl=0.12, fold=0.12):
    """A leaf or a petal a metre long, from its foot toward +z, its face up, folded along its rib and lifted at its tip."""
    V = [(0, 0, 0), (0.15, fold, 0.42), (-0.15, fold, 0.42), (0, curl * 0.4, 0.48), (0, curl * 2.0, 1.0)]
    return facing(tkit.Geo(np.array(V, dtype=np.float64), np.array([0, 3, 1, 0, 2, 3, 1, 3, 4, 3, 2, 4]), np.full(4, 3)), 'y')


def leaves():
    """Five leaves as they lie together, some over others, 1 m across: a drift is laid by the handful."""
    f = leaf()
    return merge([f.xf(shift(x, y, z) @ rot('y', a) @ rot('x', b) @ rot('z', c) @ size(0.44 * q, 0.36 * q, 0.38 * q)) for x, y, z, a, b, c, q in
                  ((-0.32, 0.03, -0.10, 20, -8, 10, 1.0), (0.05, 0.05, -0.38, 130, -14, -16, 0.86), (0.22, 0.03, 0.12, 250, 4, 12, 1.1), (-0.12, 0.10, 0.10, 310, -20, 8, 0.92), (0.38, 0.03, -0.30, 75, -6, -20, 0.78))])


def straws():
    """Seven stalks fallen across each other, 1 m across."""
    s = facing(tkit.Geo(np.array([(-0.7, 0, -0.5), (0.7, 0, -0.5), (0, 1.2, -0.48), (-0.7, 0, 0.5), (0.7, 0, 0.5), (0, 1.2, 0.48)], dtype=np.float64), np.array([0, 2, 5, 3, 2, 1, 4, 5]), np.array([4, 4])), 'y')
    return merge([s.xf(shift(x, 0, z) @ rot('y', a) @ size(0.007, 0.007 + 0.006 * (k % 3), q)) for k, (x, z, a, q) in
                  enumerate(((0, 0, 10, 0.9), (0.2, -0.2, 65, 0.55), (-0.3, 0.1, 120, 0.7), (0.1, 0.35, 160, 0.4), (-0.15, -0.35, 35, 0.6), (0.38, 0.22, 95, 0.45), (-0.4, -0.12, 78, 0.35)))])


def paw():
    """A lion's foot, its heel at the origin and its toes toward +z: 0.11 m wide, cut off at the ankle 0.13 m up."""
    ell, path, blend = sculpt.ell, sculpt.path, sculpt.blend
    toes = [ell((x, 0.030, z), (0.0205, 0.031, 0.032), (0, w, 0)) for x, z, w in ((-0.047, 0.056, -20), (-0.017, 0.074, -5), (0.017, 0.074, 5), (0.047, 0.056, 20))]
    body = blend(0.03, ell((0, 0.046, 0.016), (0.056, 0.046, 0.050)), path([(0, 0.05, 0.012), (0, 0.10, -0.006), (0, 0.15, -0.012)], [0.040, 0.034, 0.032]))
    foot = blend(0.007, body, *toes)
    claws = [path([(x * 1.06, 0.026, z + 0.026), (x * 1.12, 0.008, z + 0.038)], [0.0075, 0.0025]) for x, z in ((-0.047, 0.056), (-0.017, 0.074), (0.017, 0.074), (0.047, 0.056))]
    f = sculpt.within(blend(0.002, foot, *claws), sculpt.slab((-0.1, 0.0, -0.1), (0.1, 0.13, 0.2)))
    return sculpt.mould(f, 0.0055, 860, eps=0.004)


def dolphin():
    """A dolphin as a Roman carver cut one, in relief on z = 0, swimming toward +x: a great brow and beak, the back arched, the tail thrown up."""
    ell, path, blend, carve = sculpt.ell, sculpt.path, sculpt.blend, sculpt.carve
    spine = sculpt.curve([(0.215, -0.035, 0.012), (0.12, 0.045, 0.016), (0.0, 0.075, 0.016), (-0.115, 0.03, 0.014), (-0.185, -0.05, 0.012), (-0.255, -0.045, 0.012), (-0.285, 0.035, 0.012)], 5)
    body = path(spine, sculpt.along([0.052, 0.080, 0.076, 0.056, 0.036, 0.025, 0.017], len(spine)))
    head = blend(0.02, body, ell((0.185, -0.005, 0.020), (0.066, 0.060, 0.056), (0, 0, -34)), path([(0.225, -0.045, 0.022), (0.290, -0.090, 0.020)], [0.028, 0.012]), path([(0.215, -0.068, 0.020), (0.262, -0.107, 0.018)], [0.020, 0.009]))
    fins = [path([(-0.02, 0.135, 0.012), (-0.055, 0.180, 0.012), (-0.092, 0.192, 0.010)], [0.026, 0.017, 0.005]), path([(0.115, -0.015, 0.050), (0.080, -0.075, 0.040), (0.035, -0.105, 0.024)], [0.018, 0.020, 0.005]),
            path([(-0.285, 0.030, 0.014), (-0.245, 0.085, 0.014), (-0.195, 0.105, 0.010)], [0.014, 0.020, 0.005]), path([(-0.285, 0.030, 0.014), (-0.325, 0.085, 0.014), (-0.372, 0.100, 0.010)], [0.014, 0.020, 0.005]), path([(-0.285, 0.035, 0.014), (-0.285, 0.115, 0.012)], [0.014, 0.006])]
    f = blend(0.010, head, *fins)
    f = blend(0.002, carve(f, ell((0.196, 0.006, 0.070), (0.017, 0.013, 0.014), (0, 0, -30)), 0.006), ell((0.196, 0.005, 0.066), (0.0085, 0.0085, 0.0085)))
    f = carve(f, path([(0.200, -0.058, 0.060), (0.285, -0.104, 0.036)], [0.004, 0.004]), 0.004)
    f = sculpt.within(f, sculpt.slab((-0.5, -0.5, 0.0), (0.5, 0.5, 0.2)))
    return detail.seen(sculpt.mould(f, 0.0065, 1080, eps=0.005), lambda P: P[:, :, 2].max(axis=1) > 0.003)


def wave():
    """One curl of a running wave, 0.10 m long, cut 0.014 m proud of z = 0."""
    curl = [(0.0, 0.0), (0.10, 0.0), (0.098, 0.012), (0.082, 0.016), (0.067, 0.040), (0.078, 0.058), (0.092, 0.050), (0.092, 0.068), (0.064, 0.074), (0.044, 0.056), (0.034, 0.030)]
    g = geo(prism(curl, -0.004, 0.014, 'z'))
    return detail.seen(g, lambda P: P[:, :, 2].max(axis=1) > 0)


def laurel():
    """A wreath in relief on z = 0: a thick round of bound laurel, its small leaves lying half sunk in it and lapping over each other, tied at
    its foot, the ribbon's two ends flying out."""
    def at(a, q):
        return np.array([q * 1.16 * math.sin(a), 0.004 - q * math.cos(a)])
    n, V, L = 16, [], []
    for j in range(n):
        a = TAU * j / n
        V += [(*at(a, 0.111 + o), z) for o, z in ((-0.026, 0.0), (-0.012, 0.022), (0.012, 0.022), (0.026, 0.0))]
        L += [i for k in range(3) for i in (4 * j + k, 4 * ((j + 1) % n) + k, 4 * ((j + 1) % n) + k + 1, 4 * j + k + 1)]
    out = [soft(facing(tkit.Geo(np.array(V), np.array(L), np.full(3 * n, 4)), 'z'))]
    for half in (-1, 1):
        for j in range(8):
            for q, splay in ((0.120, 0.42), (0.102, -0.36)):
                a = half * (0.20 + 2.72 * (j + (0.35 if splay < 0 else 0.0)) / 7.6)
                c, b = at(a, q), a + half * (math.pi / 2 - splay)       # along the round, turned a little out of it
                d = np.array([math.sin(b), -math.cos(b)])
                s = np.array([-d[1], d[0]])
                pad = [(*(c + d * u * 0.056 + s * v * 0.0135), z) for u, v, z in ((0, 0, 0.012), (0.45, 1, 0.012), (0.45, -1, 0.012), (0.48, 0, 0.032), (1, 0, 0.014))]
                out.append(soft(facing(tkit.Geo(np.array(pad), np.array([0, 3, 1, 0, 2, 3, 1, 3, 4, 3, 2, 4]), np.full(4, 3)), 'z')))
        strip = [(half * (0.012 + 0.066 * k), -0.124 - 0.014 * math.sin(k * 1.5) + o * (0.6 + 0.12 * k), z) for k in range(5) for o, z in ((-0.012, 0.0), (0.0, 0.012), (0.012, 0.0))]
        out.append(soft(facing(tkit.Geo(np.array(strip), np.array([i for k in range(4) for e in range(2) for i in (3 * k + e, 3 * k + 3 + e, 3 * k + 4 + e, 3 * k + 1 + e)]), np.full(8, 4)), 'z')))
    out.append(soft(geo(ball(1.0, (0, 0, 0), 1)).xf(shift(0, -0.116, 0.016) @ size(0.024, 0.017, 0.018))))
    return skins(out)


def leaf_up(half, high, out):
    """An acanthus leaf standing up a vase or a leg: lobed at its edge, its midrib proud, its tip turned over. half its width, out how far
    from the axis each of its seven rows stands."""
    V = []
    for (t, k), z in zip(((0.0, 0.86), (0.20, 1.0), (0.40, 0.78), (0.58, 0.88), (0.76, 0.56), (0.93, 0.44), (0.90, 0.14)), out):
        V += [(half * k * x, high * t, z + f * half) for x, f in ((-1.0, -0.10), (-0.50, 0.05), (0.0, 0.16), (0.50, 0.05), (1.0, -0.10))]
    L = [i for r in range(6) for j in range(4) for i in (5 * r + j, 5 * r + j + 1, 5 * r + j + 6, 5 * r + j + 5)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.full(24, 4))


def frame(w, h, proud=0.022):
    """A raised moulding round a sunk panel w by h, on z = 0."""
    prof = [(0.0, 0.0), (0.0, proud), (-0.007, proud + 0.004), (-0.014, proud), (-0.018, proud * 0.55), (-0.026, proud * 0.5), (-0.032, 0.0)]
    rings = [[(sx * (w / 2 + o), sy * (h / 2 + o), z) for o, z in prof] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return loft(rings, loop=True)


# -- the fountain

R = 3.55                                                              # the basin's corners, as civic.py has them
FACE = R * math.cos(TAU / 16)                                         # from the middle to the middle of a side


def one_side(profile, r, along, wear):
    """One of eight sides of a moulding whose corners lie on a circle r, its face toward +z: profile is a closed ring of (out from the
    face, y), along the places along it, 0 to 1. The eight are one piece laid round."""
    away = r * math.cos(TAU / 16)
    rings = []
    for t in along:
        ring = []
        for o, y in profile:
            half = (away + o) * math.tan(TAU / 16)
            p = np.array([(2 * t - 1) * half, y, away + o])
            if t in (0.0, 1.0):                                       # the corner itself is knocked round, and goes a little way into the next side's: a built file's places are to a millimetre or two, and end to end the sides stood open there
                p *= (1 - 0.012 / (away + o), 1, 1 - 0.012 / (away + o))
                p[0] += 0.0012 * (2 * t - 1)
            ring.append(tuple(wear(p, o, t)))
        rings.append(ring)
    g = geo(loft(rings, caps=False))
    P = g.V[g.L.reshape(-1, 4)]
    out = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])
    mid = np.array([0, np.mean([y for _, y in profile]), away + np.mean([o for o, _ in profile])])
    if float((out * (P.mean(axis=1) - mid)).sum()) < 0:
        g = tkit.Geo(g.V, g.L.reshape(-1, 4)[:, ::-1].ravel(), g.C)
    return g


def rim_worn(p, o, t):
    """Where people sit the rim has sunk a centimetre, a little to one side of the spout."""
    if p[1] > 1.12:
        p[1] -= 0.012 * math.exp(-((t - 0.36) / 0.14) ** 2)
    if p[1] > 1.0 and 0 < t < 1:
        n = float(sculpt.noise(np.array([p], dtype=np.float32), 0.21, 5)[0])
        p[1] += 0.003 * n
        p[2] += 0.004 * n
    return p


def step_worn(p, o, t):
    """A tread is hollowed where feet come up to the spouts, and its nosing uneven."""
    if p[1] > 0.1 and 0 < t < 1:
        n = float(sculpt.noise(np.array([p], dtype=np.float32), 0.34, 9)[0])
        p[1] += -0.009 * math.exp(-((t - 0.5) / 0.20) ** 2) * (1 if o > -0.20 else 0.4) + 0.0022 * n
        p[2] += 0.006 * n
    return p


def ribs(profile, n, wide, high):
    """One lobe of a gadrooned bowl: a rib up the profile, (r, y) from its foot out, as wide as its share of the circle there."""
    rings = []
    k = len(profile)
    for i, (r, y) in enumerate(profile):
        a, b = profile[max(0, i - 1)], profile[min(k - 1, i + 1)]
        d = np.array([b[0] - a[0], b[1] - a[1]])
        d = d / np.linalg.norm(d)
        out = np.array([d[1], -d[0]])
        t = i / (k - 1)
        up = high * math.sin(math.pi * min(1.0, 0.12 + 0.98 * t)) ** 0.6 if i < k - 1 else 0.0
        half = math.pi * r * wide / n * (1.0 if 0 < i < k - 1 else 0.55)
        row = []
        for u, v in ((-1, -0.15), (-0.72, 0.62), (0, 1.0), (0.72, 0.62), (1, -0.15)):
            q = np.array([r, y]) + out * up * v
            row.append((half * u, q[1], q[0]))
        rings.append(row)
    V, L = [p for row in rings for p in row], [i for r_ in range(k - 1) for j in range(4) for i in (5 * r_ + j, 5 * r_ + j + 1, 5 * r_ + j + 6, 5 * r_ + j + 5)]
    g = tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.full(len(L) // 4, 4))
    P = g.V[g.L.reshape(-1, 4)]
    n_ = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]).sum(axis=0)
    mid = np.array([0, profile[-1][1] - profile[0][1], profile[-1][0] - profile[0][0]])
    way = np.array([0, -mid[2], mid[1]])                              # to the right of the way it climbs: outward and down
    return g if float(n_ @ way) > 0 else tkit.Geo(g.V, g.L.reshape(-1, 4)[:, ::-1].ravel(), g.C)


def bowl_under(p0, p1, belly, n=8):
    """The underside of a bowl from its stem to its lip, as (r, y): out flat and then up."""
    out = []
    for k in range(n + 1):
        t = k / n
        out.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * (t ** belly)))
    return out


def fountain():
    """The fountain over its own footprint, treads and water: what holds the water is new."""
    m = _old['fountain']()
    water = m.parts[('shell', 'lit-water')]
    m.parts = {('shell', 'lit-water'): water}
    # two steps, each a ring of long stones with a rounded nosing, over a bed nobody sees
    round_ = [rot('y', 45.0 * k) for k in range(8)]
    for r, r_in, y0, y1 in ((5.0, 4.25, -0.05, 0.16), (4.4, 3.45, 0.16, 0.34)):
        d = (r - r_in) * math.cos(TAU / 16)
        prof = [(-d, y1), (-0.30, y1), (-0.045, y1), (-0.020, y1 - 0.005), (-0.004, y1 - 0.020), (0.0, y1 - 0.045), (-0.006, y1 - 0.075), (-0.012, y0 + 0.02), (-0.010, y0 - 0.03), (-d, y0 - 0.03)]
        tread = one_side(prof, r, (0.0, 0.03, 0.18, 0.36, 0.5, 0.64, 0.82, 0.97, 1.0), step_worn)
        inner = r * math.cos(TAU / 16) - d + 0.002
        lay(m, STONE, _made.setdefault('step%.1f' % r, detail.seen(tread, lambda P: (P[:, :, 1].max(axis=1) > y0 - 0.028) & (P[:, :, 2].max(axis=1) > inner))), round_)      # less its back and its bed
    m.add(STONE, prism([((R - 0.25) * math.sin(TAU * (k + 0.5) / 8), (R - 0.25) * math.cos(TAU * (k + 0.5) / 8)) for k in range(8)], 0.3, 0.5, 'y', 0))
    # the basin's wall: a rolled foot, a hollow, the die, a band, the rim swelling over it and turned down into the water
    wall = [(0.172, 0.300), (0.179, 0.360), (0.174, 0.392), (0.146, 0.416), (0.122, 0.446), (0.104, 0.480), (0.100, 0.950), (0.112, 0.962), (0.112, 0.974),
            (0.132, 0.990), (0.168, 1.040), (0.186, 1.056), (0.214, 1.066), (0.236, 1.082), (0.243, 1.108), (0.236, 1.134), (0.214, 1.152), (0.180, 1.160), (0.0, 1.157), (-0.225, 1.160), (-0.268, 1.152), (-0.292, 1.130), (-0.300, 1.095), (-0.300, 0.340)]
    lay(m, 'stone-marble', made('wall', one_side, wall, R, (0.0, 0.03, 0.18, 0.38, 0.62, 0.82, 0.97, 1.0), rim_worn), round_)
    ova = made('egg', egg)
    side = 2 * (FACE + 0.13) * math.tan(TAU / 16)
    n = 12
    eggs = [place(0, 0, 0, 45.0 * k) @ shift((j - (n - 1) / 2) * side / n, 1.014, FACE + 0.142) @ rot('x', 32) @ size(side / n / 0.11, 0.80, 0.9) for k in range(8) for j in range(n)]
    panel = made('frame', frame, 0.80, 0.34)
    fish, crest = made('dolphin', dolphin), made('wave', wave)
    frames, fishes, crests, wreaths = [], [], [], []
    for k in range(8):
        for s in (-1, 1):
            G = place(0, 0, 0, 45.0 * k) @ shift(s * 0.735, 0.725, FACE + 0.100)
            frames.append(G)
            if k % 2 == 0:
                fishes.append(G @ shift(0.02 * s, 0.032, 0.0) @ size(1.02, 1.0, 0.82))
                crests += [G @ shift(-0.368 + 0.146 * j, -0.154, 0.0) @ size(1.46, 1.35, 2.2) for j in range(5)]
            else:
                wreaths.append(G)
    # the corners: a slim shaft in each, on a foot, under a cap
    post = made('post', lathe, [(0, 0.40), (0.062, 0.40), (0.062, 0.470), (0.050, 0.490), (0.042, 0.516), (0.036, 0.880), (0.048, 0.898), (0.056, 0.940), (0.056, 0.962)], 10)
    post = _made.setdefault('post-front', detail.seen(post, lambda P: P[:, :, 2].max(axis=1) > -0.020))      # its back is in the wall
    lay(m, 'stone-marble', post, [place(0, 0, 0, 45.0 * k + 22.5) @ shift(0, 0, R + 0.090) for k in range(8)])
    # the baluster, a vase in a calyx of leaves, and the two bowls
    low = [(0, 0.40), (0.715, 0.40), (0.715, 1.050), (0.740, 1.072), (0.738, 1.112), (0.680, 1.140), (0.636, 1.184), (0.664, 1.236), (0.660, 1.282), (0.600, 1.308),
           (0.560, 1.318), (0.455, 1.360), (0.380, 1.470), (0.350, 1.620), (0.372, 1.800), (0.425, 1.965), (0.440, 2.070), (0.395, 2.185), (0.318, 2.262),
           (0.306, 2.285), (0.350, 2.312), (0.346, 2.348), (0.280, 2.390), (0.275, 2.440), (0.340, 2.505), (0.470, 2.548)]
    under = bowl_under((0.56, 2.572), (1.900, 2.925), 1.75, 5)
    lip = [(1.940, 2.940), (1.945, 2.956), (1.968, 2.970), (2.006, 3.032), (2.060, 3.050), (2.082, 3.080), (2.072, 3.114), (2.040, 3.130), (1.940, 3.122), (1.850, 3.020), (0, 2.850)]
    m.add('stone-marble', [lathe(low + [(0, 2.548)], 26), lathe([(0, 2.540), (0.470, 2.546)] + under + lip, 48)])
    lobe = made('lobe', ribs, [(0.60, 2.572), *bowl_under((0.70, 2.584), (1.875, 2.912), 1.85, 4)], 28, 0.86, 0.034)
    lay(m, 'stone-marble', lobe, [place(0, 0, 0, 360.0 * (k + 0.5) / 28) for k in range(28)])
    pearls = [place(0, 0, 0, 9.0 * k) @ shift(0, 3.000, 1.984) @ rot('x', 30) @ size(5.2, 0.95, 1.0) for k in range(40)]
    top = [(0, 2.850), (0.300, 2.850), (0.300, 3.014), (0.318, 3.046), (0.286, 3.084), (0.232, 3.116), (0.186, 3.230), (0.196, 3.400), (0.240, 3.590), (0.236, 3.700), (0.186, 3.790),
           (0.216, 3.834), (0.176, 3.880), (0.200, 3.945), (0.290, 3.975)]
    under2 = bowl_under((0.350, 3.988), (1.040, 4.232), 1.7, 4)
    lip2 = [(1.066, 4.244), (1.096, 4.262), (1.134, 4.318), (1.172, 4.336), (1.184, 4.366), (1.166, 4.406), (1.090, 4.410), (1.020, 4.330), (0, 4.210)]
    m.add('stone-marble', [lathe(top + [(0, 3.975)], 22), lathe([(0, 3.960), (0.290, 3.972)] + under2 + lip2, 42)])
    lobe2 = made('lobe2', ribs, [(0.36, 3.985), *bowl_under((0.42, 3.994), (1.030, 4.224), 1.8, 3)], 28, 0.86, 0.022)
    lay(m, 'stone-marble', lobe2, [place(0, 0, 0, 360.0 * (k + 0.5) / 28) for k in range(28)])
    lay(m, 'stone-marble', ova, eggs)
    lay(m, 'stone-marble', made('pearl', pearl), pearls)
    calyx = made('calyx', leaf_up, 0.150, 0.46, (0.480, 0.432, 0.385, 0.372, 0.400, 0.452, 0.474))
    ring = [place(0, 0, 0, 36.0 * k + 18) @ shift(0, 1.330, 0) @ size(0.94, 1.22, 0.97) for k in range(10)]
    ring += [place(0, 0, 0, 36.0 * k) @ shift(0, 1.325, 0) for k in range(10)]
    ring += [place(0, 0, 0, 45.0 * k) @ shift(0, 3.090, 0) @ size(0.66, 0.62, 0.52) for k in range(8)]
    lay(m, 'stone-marble', calyx, ring)
    lay(m, 'stone-marble', panel, frames)
    lay(m, 'stone-marble', fish, fishes)
    lay(m, 'stone-marble', crest, crests)
    lay(m, 'stone-marble', made('laurel', laurel), wreaths)
    pine_cone(m, calyx)
    rim_things(m)
    return m


def pine_cone(m, calyx):
    """The bronze cone: each scale with a keel and a hooked tip, smaller as they climb, over a collar of leaves."""
    m.add('stone-bronze', lathe([(0, 4.24), (0.150, 4.24), (0.160, 4.300), (0.120, 4.340), (0.105, 4.420), (0.135, 4.470), (0.150, 4.500), (0.205, 4.560), (0.262, 4.680), (0.280, 4.820), (0.262, 4.980), (0.205, 5.160), (0.120, 5.330), (0.040, 5.440), (0, 5.450)], 20))
    edge = [(0, -0.075), (0.048, -0.040), (0.066, 0.012), (0.044, 0.062), (0, 0.098), (-0.044, 0.062), (-0.066, 0.012), (-0.048, -0.040)]
    rows = [[(x, y, -0.030 + 0.022 * (y > 0.04)) for x, y in edge], [(x * 0.78, 0.004 + y * 0.80, 0.026 + 0.010 * (y > 0.04)) for x, y in edge]]
    V = [p for row in rows for p in row] + [(0, 0.052, 0.062)]
    L = [i for j in range(8) for i in (j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j)] + [i for j in range(8) for i in (8 + j, 8 + (j + 1) % 8, 16)]
    scale = tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.array([4] * 8 + [3] * 8))
    laid = []
    for row in range(11):
        t = row / 10
        r = 0.060 + 0.236 * math.sin(math.pi * min(1.0, 0.27 + 0.70 * t)) ** 0.85
        n = 11 if row < 8 else 8 if row < 10 else 5
        s = min(1.05, 0.40 + r * 2.35)
        laid += [place(0, 0, 0, 360.0 * (k + 0.5 * (row % 2)) / n) @ shift(0, 4.545 + 0.086 * row, r) @ rot('x', 26 - 74 * t) @ size(s) for k in range(n)]
    lay(m, 'stone-bronze', scale, laid)
    lay(m, 'stone-bronze', calyx, [place(0, 0, 0, 45.0 * k) @ shift(0, 4.345, 0) @ size(0.72, 0.50, 0.42) for k in range(8)])


def on_rim(side, u, out=0.0, yaw=0.0):
    """A place on the basin's rim: u metres along a side from its middle, out from the rim's own middle."""
    return place(0, 0, 0, 45.0 * side) @ shift(u, 1.158, FACE - 0.03 + out) @ rot('y', yaw)


def coin():
    return lathe([(0, 0), (1.0, 0.0), (0.98, 0.18), (0, 0.24)], 9)


def jug(m, M, mat, k=1.0):
    """A pitcher: pinched lip, strap handle, a foot."""
    prof = [(0, 0.0), (0.052, 0.0), (0.056, 0.010), (0.048, 0.020), (0.060, 0.032), (0.094, 0.090), (0.097, 0.142), (0.068, 0.196), (0.037, 0.236), (0.050, 0.282), (0.054, 0.290), (0.050, 0.295), (0.032, 0.262), (0.028, 0.225), (0, 0.20)]
    lip = len(prof) - 7

    def change(i, a, r, y):
        if i >= lip and i < lip + 3:                                  # drawn out over +z to pour, pinched either side of it
            r *= 1 + 0.42 * math.exp(-(math.atan2(math.sin(a), math.cos(a)) / 0.42) ** 2) - 0.20 * math.exp(-((abs(math.atan2(math.sin(a), math.cos(a))) - 0.95) / 0.35) ** 2)
            y += 0.016 * math.exp(-(math.atan2(math.sin(a), math.cos(a)) / 0.5) ** 2)
        return r, y
    def whole():
        body = whirl(prof[1:], 21, change)
        return skins([creased(body), rod([(0, 0.262, -0.040), (0, 0.300, -0.075), (0, 0.268, -0.118), (0, 0.200, -0.118), (0, 0.150, -0.092)], 0.022, 0.014, (1, 0, 0))])
    lay(m, mat, made('jug', whole), M @ size(k))


def wreath(m, M, r=0.13, seed=0, flowers='stone-petal-white'):
    """A wreath somebody took off: laurel on a bent withy, a few flowers in it, a ribbon."""
    rr = tkit.rng(('wreath', seed))
    m.add('stone-bark', geo(tube([(r * math.sin(a), 0.014, r * math.cos(a)) for a in np.linspace(0, TAU, 17)], 0.006, 5)).xf(M))
    fronds = []
    for j in range(46):
        a = TAU * j / 46 + 0.06 * rr.random()
        fronds.append(M @ rot('y', math.degrees(a)) @ shift(0, 0.014 + 0.012 * rr.random(), r) @ rot('y', 90 + rr.uniform(-46, 46)) @ rot('x', rr.uniform(-34, 8)) @ rot('z', rr.uniform(-50, 50)) @ size(0.075, 0.075, 0.060 + 0.025 * rr.random()))
    lay(m, 'stone-leaf-olive', made('leaf', leaf), fronds)
    lay(m, flowers, made('floret', floret), [M @ rot('y', 360 * rr.random()) @ shift(0, 0.028, r) @ rot('x', rr.uniform(-40, 40)) @ size(0.022 + 0.008 * rr.random()) for _ in range(9)])


def floret():
    """A flower of five petals, a metre across its own radius, open upward."""
    V, L = [(0, 0.10, 0)], []
    for k in range(5):
        a = TAU * k / 5
        b = len(V)
        for u, q, y in ((-0.55, 0.55, 0.22), (-0.30, 1.0, 0.36), (0.30, 1.0, 0.36), (0.55, 0.55, 0.22)):
            V.append((q * math.sin(a + u), y, q * math.cos(a + u)))
        L += [0, b, b + 1, 0, b + 1, b + 2, 0, b + 2, b + 3]
    return facing(tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.full(15, 3)), 'y')


def bucket(m, M):
    """A well bucket: staves, two hoops, a bail and its rope lying over the edge."""
    def stave():
        return prism([(-0.0335, 0.108), (0.0335, 0.108), (0.036, 0.121), (-0.036, 0.121)], 0.0, 0.24, 'y', 0.0)
    s = geo(stave())
    s.V[:, [0, 2]] *= (1 + 0.55 * s.V[:, 1:2])
    r = tkit.rng('bucket')
    lay(m, 'stone-wood-worn', s, [M @ rot('y', 360.0 * k / 10) @ size(1, 1 + 0.05 * (r.random() - 0.5), 1) for k in range(10)])
    m.add('stone-timber-dark', geo(lathe([(0, 0.012), (0.110, 0.012), (0.110, 0.030), (0, 0.030)], 14)).xf(M))
    hoop = made('hoop', lathe, [(0.992, -0.10), (1.025, -0.10), (1.03, 0.10), (0.992, 0.10), (0.992, -0.10)], 24)
    lay(m, 'stone-iron', hoop, [M @ shift(0, y, 0) @ size(0.1225 * (1 + 0.55 * y)) for y in (0.045, 0.19)])
    bail = [(0.140 * math.cos(a), 0.235 + 0.135 * math.sin(a) * 0.55, 0.135 * math.sin(a) * 0.80) for a in np.linspace(0, math.pi, 11)]
    m.add('stone-iron', geo(tube(bail, 0.005, 6)).xf(M))
    rope = sculpt.curve([(0.03, 0.305, 0.104), (0.05, 0.25, 0.155), (0.08, 0.10, 0.165), (0.12, 0.010, 0.20), (0.26, 0.010, 0.17), (0.27, 0.010, 0.02), (0.18, 0.012, -0.05), (0.20, 0.010, 0.10), (0.33, 0.010, 0.12)], 2)
    m.add('stone-rope', geo(tube([tuple(p) for p in rope], 0.0085, 6)).xf(M))


def rim_things(m):
    """What people have left: a jug and a wreath on the side toward the Workshop, a cloth drying on the next, a cup and coins by
    the spout, a bucket on the step, petals on the water."""
    r = tkit.rng('rim')
    jug(m, on_rim(4, 0.86, 0.02, 60), 'stone-clay', 0.92)
    wreath(m, on_rim(4, -0.62, 0.03, 20) @ rot('x', 2), 0.125, 1)
    jug(m, on_rim(0, 0.92, -0.05, -140), 'stone-glaze-green', 0.80)
    wreath(m, on_rim(6, 0.55, 0.0, 0), 0.115, 2, 'stone-petal-red')
    hang = [(0.74, FACE + 0.246), (0.85, FACE + 0.254), (0.97, FACE + 0.256), (1.10, FACE + 0.252), (1.158, FACE + 0.215), (1.166, FACE + 0.10), (1.164, FACE - 0.10), (1.160, FACE - 0.262), (1.120, FACE - 0.308), (1.00, FACE - 0.312)]
    cloth = geo(drape(hang[::-1], 0.52, 4, 0.022, 'rim', lie=lambda t: min(1.0, max(0.2, (t - 0.50) * 3.0))))
    m.add('stone-cloth-blue', cloth.xf(place(0, 0, 0, 45.0 * 7) @ shift(0.72, 0, 0)))
    coins = [on_rim(0, 0.28 + 0.30 * r.random(), 0.04 + 0.10 * (r.random() - 0.5), 360 * r.random()) @ rot('x', 3 * r.random()) @ size(0.0125) for _ in range(6)]
    coins += [on_rim(4, 0.14 + 0.12 * r.random(), -0.06 * r.random(), 360 * r.random()) @ size(0.0125) for _ in range(4)]
    coins += [on_rim(4, 0.20, -0.03) @ shift(0.002 * k, 0.0031 * k, 0.001) @ size(0.0125) for k in range(3)]
    lay(m, 'stone-gold', made('coin', coin), coins[:6])
    lay(m, 'stone-bronze', made('coin', coin), coins[6:])
    bucket(m, place(4.62 * math.sin(-0.36), 0.157, 4.62 * math.cos(-0.36), 40))
    petals = []
    for _ in range(28):
        a, d = r.random() * TAU, 2.55 + 0.36 * r.random()
        petals.append(place(d * math.sin(a), 0.986, d * math.cos(a), 360 * r.random()) @ rot('x', 8 * (r.random() - 0.5)) @ size(0.034, 0.02, 0.026 + 0.014 * r.random()))
    lay(m, 'stone-petal-red', made('leaf', leaf), petals[:16])
    lay(m, 'stone-petal-white', made('leaf', leaf), petals[16:])


# -- the benches

def seat(chip):
    """A bench's slab, 1.82 by 0.44 m: a bead, a hollow and a round nosing under a top that sitting has dished. chip: which corner is off, and how much."""
    def worn(P):
        top = P[:, 1] > 0.50
        P[top, 1] -= 0.006 * np.exp(-(P[top, 0] / 0.45) ** 2) * np.exp(-(P[top, 2] / 0.16) ** 2)
        for sx, sz, deep, turn_ in chip:
            n = np.array([sx * math.cos(turn_), 0.55, sz * math.sin(turn_)])
            n /= np.linalg.norm(n)
            d = (P - np.array([sx * 0.91, 0.53, sz * 0.22])) @ n + deep + wobble(P, 0.035, 0.006, 3)
            P = P - np.maximum(d, 0)[:, None] * n
        return stone_edge(P, 7, 0.0016)
    rows = [(-0.050, 0.420), (-0.040, 0.426), (-0.040, 0.442), (-0.022, 0.458), (-0.003, 0.476), (0.000, 0.500), (-0.009, 0.522), (-0.026, 0.530), (-0.120, 0.530)]
    return plate(1.82, 0.44, rows, 11, 4, worn)


def lion_leg():
    """A table leg as marble cutters had it: a lion's foot, the shank, and the haunch turned into a leaf that curls under the slab. 0.42 m."""
    ell, path, blend = sculpt.ell, sculpt.path, sculpt.blend
    toes = [ell((x, 0.056, z), (0.021, 0.028, 0.040), (0, w, 0)) for x, z, w in ((-0.050, 0.105, -12), (-0.017, 0.124, -3), (0.017, 0.124, 3), (0.050, 0.105, 12))]
    line = sculpt.curve([(0, 0.075, 0.045), (0, 0.130, 0.020), (0, 0.205, 0.004), (0, 0.290, 0.030), (0, 0.365, 0.062), (0, 0.425, 0.066)], 4)
    shank = path(line, sculpt.along([0.052, 0.042, 0.043, 0.056, 0.064, 0.058], len(line)))
    tendons = [path([(x, 0.10, 0.072), (x * 0.8, 0.20, 0.046), (x * 0.9, 0.29, 0.086)], [0.010, 0.008, 0.004]) for x in (-0.026, 0.0, 0.026)]
    curls = [path([(0, 0.02 * math.sin(a) * (1 - a / 9) + 0.352, 0.118 + 0.026 * math.cos(a) * (1 - a / 9)) for a in np.linspace(0, 5.6, 12)], 0.011, ((1, 0, 0), 3.6))]
    foot = blend(0.008, blend(0.028, shank, ell((0, 0.066, 0.052), (0.060, 0.044, 0.068))), *toes)
    f = blend(0.008, foot, *tendons, *curls, ell((0, 0.27, -0.030), (0.052, 0.13, 0.035)))
    base = sculpt.slab((-0.075, 0.0, -0.075), (0.075, 0.034, 0.165), 0.006)
    f = sculpt.within(blend(0.003, f, base), sculpt.slab((-0.1, 0.0, -0.1), (0.1, 0.424, 0.2)))
    return sculpt.mould(f, 0.0075, 1150, eps=0.005)


def console():
    """The other bench's support: one S of stone, curled under the slab at the top and out along the ground at its foot, 0.16 m broad."""
    line = spiral(0.118, 0.350, 0.010, 0.066, 0.628, -1.35, 13)
    low = spiral(0.128, 0.066, 0.010, 0.060, -1.2, 1.30, 13)
    mid = sculpt.curve([(*line[-1], 0), (0.062, 0.268, 0), (0.040, 0.205, 0), (0.066, 0.146, 0), (0.120, 0.130, 0), (*low[-1], 0)], 2)[1:-1]
    pts = [(z, y) for z, y in line] + [(p[0], p[1]) for p in mid] + [(z, y) for z, y in low[::-1]]
    n = len(pts)
    thick = [0.016 + 0.024 * math.sin(math.pi * i / (n - 1)) ** 0.7 for i in range(n)]
    return ribbon([(0, y, z) for z, y in pts], 0.17, thick, (1, 0, 0), 0.0)


def bench(w=1.8, which=0):
    m = tkit.Model('bench')
    if which % 2 == 0:
        m.add(STONE, seat([(1, -1, 0.052, 0.8), (-1, 1, 0.012, 0.7)]))
        leg = made('lion-leg', lion_leg)
        lay(m, STONE, leg, [place(sx * 0.62, 0, sz * 0.045, 0 if sz > 0 else 180) for sx in (-1, 1) for sz in (-1, 1)])
        m.add(STONE, [block(sx * 0.62 - 0.050, sx * 0.62 + 0.050, 0.05, 0.42, -0.055, 0.055, bevel=0.006) for sx in (-1, 1)])
        m.add(STONE, tkit.dice(block(-0.571, 0.571, 0.13, 0.205, -0.026, 0.026, bevel=0.010), 0.3))          # its ends stop short of the legs: a corner inside them would be black, and the bar with it
        left_cloak(m)
    else:
        m.add(STONE, seat([(-1, -1, 0.034, 0.6), (1, 1, 0.020, 1.0)]))
        s = made('console', console)
        lay(m, STONE, s, [place(sx * 0.60, 0, 0, 0 if sz > 0 else 180) for sx in (-1, 1) for sz in (-1, 1)])
        m.add(STONE, [block(sx * 0.60 - 0.062, sx * 0.60 + 0.062, 0.0, 0.42, -0.046, 0.046, bevel=0.008) for sx in (-1, 1)])
        m.add(STONE, [block(sx * 0.60 - 0.095, sx * 0.60 + 0.095, 0.0, 0.030, -0.205, 0.205, bevel=0.007) for sx in (-1, 1)])
        left_basket(m)
    return m


def left_cloak(m):
    """A cloak thrown over the bench, and a scroll read half through."""
    path = [(0.36, 0.247), (0.44, 0.250), (0.520, 0.230), (0.538, 0.17), (0.536, 0.0), (0.538, -0.17), (0.520, -0.234), (0.44, -0.252), (0.34, -0.256), (0.24, -0.254), (0.145, -0.250)]
    g = geo(drape([(y, -z) for y, z in path], 0.62, 3.6, 0.030, 'cloak', 0.009, 17, lie=lambda t: min(1.0, 0.14 + abs(t - 0.36) * 2.1) if t > 0.36 else min(0.7, 0.14 + abs(t - 0.36) * 1.9)))
    m.add('stone-cloth-red', g.xf(place(-0.42, 0, 0, 180)))
    roll = [(0, -0.140), (0.0055, -0.140), (0.0055, -0.122), (0.017, -0.120), (0.0185, -0.112), (0.0185, 0.112), (0.017, 0.120), (0.0055, 0.122), (0.0055, 0.140), (0, 0.140)]
    G = place(-0.56, 0.550, 0.02, 14)                                  # on the cloak, clear of the two who sit there
    m.add('stone-paper', [geo(turn(lathe(roll, 14), 'x', 90)).xf(G @ shift(x, 0.0185 * k, 0) @ size(k, k, 1)) for x, k in ((-0.085, 1.0), (0.088, 1.35))])
    page = [(-0.085, 0.036), (-0.066, 0.030), (-0.045, 0.010), (-0.020, 0.0035), (0.030, 0.0030), (0.058, 0.010), (0.075, 0.030), (0.088, 0.050)]
    m.add('stone-paper', geo(loft([[(x, y, -0.110), (x, y, 0.110), (x, y + 0.0016, 0.110), (x, y + 0.0016, -0.110)] for x, y in page])).xf(G))
    lay(m, 'stone-timber-dark', made('bead', lathe, [(0, -1.0), (0.86, -0.50), (0.86, 0.50), (0, 1.0)], 6), [G @ shift(x, 0.0185 * k, s * 0.142) @ size(0.009) for x, k in ((-0.085, 1.0), (0.088, 1.35)) for s in (-1, 1)])


def hoop_of_withy(full=0.038, wave=0.035):
    """One round of a basket's weave: a withy in and out of the stakes, its circle 1 m across the middle radius."""
    n = 18
    V, L = [], []
    for j in range(n):
        a, r = TAU * j / n, 1 + wave * (-1) ** j
        V += [((r + o) * math.sin(a), y, (r + o) * math.cos(a)) for o, y in ((-0.012, -0.040), (full, 0.0), (-0.012, 0.040))]
        b, c = 3 * j, 3 * ((j + 1) % n)
        L += [b, c, c + 1, b + 1, b + 1, c + 1, c + 2, b + 2]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.full(2 * n, 4))


def plaited():
    """A rope of two strands laid round a circle of 1 m radius."""
    def strand(s):
        n = 12
        return geo(tube([((1 + 0.035 * math.cos(4 * TAU * j / n + s)) * math.sin(TAU * j / n), 0.035 * math.sin(4 * TAU * j / n + s), (1 + 0.035 * math.cos(4 * TAU * j / n + s)) * math.cos(TAU * j / n)) for j in range(n + 1)], 0.046, 3, caps=False))
    return merge([strand(0.0), strand(math.pi)])


def woven(out, inside, rim, sides=22, turns=8, strand=0.054, steps=3):
    """A basket in one closed skin, for the drawn weave (finish.js, wicker) to lie on: up its outside by out, [(radius, height)], over the lip and
    down its inside to its floor. Round the lip, a circle rim = (radius, height), goes a plait of two withies."""
    wall = [[(q * math.sin(TAU * k / sides), y, q * math.cos(TAU * k / sides)) for k in range(sides)] for q, y in [*out, *inside]]
    n, lift = turns * steps, 0.62 * strand

    def withy(s):
        at = [(rim[0] + lift * math.cos(TAU * j / steps + s), rim[1] + lift * math.sin(TAU * j / steps + s), TAU * j / n) for j in range(n + 1)]
        return tube([(q * math.sin(a), y, q * math.cos(a)) for q, y, a in at], strand, 3, caps=False)
    return soft(geo(join(loft(wall), withy(0.0), withy(math.pi))))


def wide(t, belly):
    """How far out a basket's wall is at t of its height, of 1 at its lip."""
    return 0.80 + (belly - 0.80) * math.sin(math.pi * min(1.0, 0.10 + 0.72 * t))


def bellied(belly):
    """The basket basket() lays, 1 m across half its width and 1 m high: a belly, a floor hidden under what lies in it."""
    foot, lip = wide(0, belly), wide(1, belly)
    return woven([(foot * 0.95, 0.0), (foot * 1.05, 0.03), *[(wide(t, belly), t) for t in (0.14, 0.34, 0.56, 0.78)], (lip, 0.97)],
                 [(lip * 0.93, 0.97), (wide(0.60, belly) * 0.92, 0.60), (0.004, 0.60)], (lip * 0.985, 0.985), turns=11)


def tray(belly, tall):
    """The same, but tall metres high for each metre of half its width: so near the ground its weave is seen as withies, five rounds of them in and out of the
    stakes before a dark wall, each over where the last went under."""
    y = lambda t: t * tall                                               # noqa: E731
    at = [(k + 0.5) / 5 * 0.90 for k in range(5)]
    wall = [[(q * math.sin(TAU * k / 12), h, q * math.cos(TAU * k / 12)) for k in range(12)] for q, h in
            ((wide(0, belly) * 0.96, 0.0), (wide(0.45, belly) * 0.935, y(0.45)), (wide(1, belly) * 0.97, y(0.96)), (0.84, y(0.60)))]
    n, lift, strand, lip = 33, 0.034, 0.054, wide(1, belly) * 0.985

    def withy(s):
        go = [(lip + lift * math.cos(TAU * j / 3 + s), y(0.98) + lift * math.sin(TAU * j / 3 + s), TAU * j / n) for j in range(n + 1)]
        return tube([(q * math.sin(a), h, q * math.cos(a)) for q, h, a in go], strand, 3, caps=False)
    rounds = [hoop_of_withy(0.016, 0.014).xf(shift(0, y(t), 0) @ rot('y', 20 * (k % 2)) @ size(wide(t, belly) * (0.95 if k == 4 else 0.965))) for k, t in enumerate(at)]
    return soft(merge([geo(loft(wall)), *rounds, geo(join(withy(0.0), withy(math.pi)))])).xf(size(1, 1 / tall, 1))


def basket(m, M, r, h, belly=1.12, handle=True, rounds=8, mat='stone-wicker'):
    """A basket of withies: a closed wall of them, a plait along its lip, two twisted together for its handle. rounds is of the days when each was laid."""
    shape = made(('tray', 0.5), tray, 1.12, 0.5) if h < 0.7 * r else made('woven', bellied, 1.12)
    lay(m, mat, whole(shape), M @ size(r * belly / 1.12, h, r * belly / 1.12))
    if handle:
        top = r * wide(1, 1.12) * belly / 1.12
        lay(m, mat, whole(made('bail', bail)), M @ shift(0, h * 0.92, 0) @ size(top, h * 1.02, top))


def whole(g):
    """What the street's thrift is to leave as it is: it has few faces for what it shows."""
    from polish import south
    return south.whole(g)


def bail():
    """A basket's handle over a rim 1 m in radius: two withies wound round each other, both ends pushed down into the weave."""
    def withy(s):
        n, out = 15, []
        for j in range(n + 1):
            a, turn_ = math.pi * j / n, 4.5 * TAU * j / n + s
            q = 1 + 0.040 * math.cos(turn_)
            out.append((0.97 * q * math.cos(a), q * math.sin(a) ** 0.9 if 0 < j < n else -0.10, 0.040 * math.sin(turn_)))
        return tube(out, 0.042, 3, caps=False)
    return soft(geo(join(withy(0.0), withy(math.pi))))


def fig_():
    return lathe([(0, 0), (0.60, 0.20), (0.62, 0.62), (0.24, 1.06), (0, 1.40)], 10)


def left_basket(m):
    """A basket of figs under a cloth, one fig out on the stone, and a flat loaf broken in two."""
    M = place(0.36, 0.527, 0.0, 35)
    from polish import fronts                                           # the shops' basket, which the piazza has a dozen of: one of its own would be fetched for itself
    wares = fronts.goods()
    for what in ('basket', 'hoop'):
        lay(m, 'stone-wicker', wares[what][1], M @ size(0.75, 0.88, 0.75))
    r = tkit.rng('figs')
    figs = [M @ shift(0.085 * math.sin(a) * q, 0.088 + 0.016 * r.random() + 0.014 * (1 - q), 0.085 * math.cos(a) * q) @ rot('y', 360 * r.random()) @ rot('z', 70 * (r.random() - 0.3)) @ size(0.034) for a, q in [(k * 2.4, 0.95 if k < 7 else 0.4) for k in range(11)]]
    figs += [place(0.10, 0.546, 0.13, 40) @ rot('z', 78) @ size(0.033)]
    lay(m, 'stone-fruit-plum', made('fig', fig_), figs)
    lay(m, 'stone-leaf-olive', made('leaf', leaf), [M @ shift(0.07 * math.sin(k * 1.9), 0.122, 0.07 * math.cos(k * 1.9)) @ rot('y', 70 * k) @ rot('x', -8) @ size(0.10, 0.09, 0.085) for k in range(5)])
    over = [(0.040, 0.176), (0.090, 0.174), (0.140, 0.162), (0.160, 0.128), (0.152, 0.06), (0.146, 0.0)]
    m.add('stone-cloth-blue', geo(drape([(y, -z) for y, z in over][::-1], 0.23, 3, 0.018, 'figs', 0.005, 11, lie=lambda t: 0.25 + 0.6 * t)).xf(M @ rot('y', 205)))
    half = whirl([(0, 0), (0.090, 0.0), (0.108, 0.012), (0.104, 0.034), (0.070, 0.050), (0, 0.054)], 16, lambda k, a, q, y: (q * (1.0 if math.cos(a) > -0.15 else 0.16 / max(0.16, -math.cos(a)) * (1 + 0.12 * math.sin(9 * a))), y))
    m.add('stone-bread', half.xf(place(-0.12, 0.529, -0.04, 200) @ size(0.92)))


# -- the braziers

def coal():
    """A lump of charcoal: a broken end of a stick."""
    P = np.array(geo(ball(1.0, (0, 0, 0), 1)).V)
    g = geo(ball(1.0, (0, 0, 0), 1))
    g.V = P * np.array([1.0, 0.72, 0.8]) * (1 + 0.28 * np.sin(P[:, :1] * 5.1 + P[:, 2:] * 7.3 + 1.0))
    return g


def hoof():
    """A goat's foot: two toes and the pastern over them."""
    out = []
    for s in (-1, 1):
        out.append(geo(loft([[(s * (0.004 + x * k) + s * 0.001, y, z * k + dz) for x, z in ((0, -0.030), (0.020, -0.024), (0.026, 0.004), (0.016, 0.034), (0, 0.040))] for y, k, dz in ((0.0, 1.0, 0.008), (0.012, 1.02, 0.006), (0.042, 0.72, -0.004))])))
    out.append(geo(lathe([(0, 0.034), (0.022, 0.036), (0.028, 0.050), (0.024, 0.066), (0.016, 0.085), (0, 0.090)], 10)))
    return merge(out)


def ring_handle():
    """A boss on the bowl's side and the ring that hangs from it, at the origin, facing +z."""
    ring = [(0.036 * math.sin(a), -0.036 + 0.036 * math.cos(a), 0.022 + 0.010 * (1 - math.cos(a)) * 0.4) for a in np.linspace(0, TAU, 14)]
    return join(turn(lathe([(0, -0.012), (0.024, -0.008), (0.026, 0.005), (0.015, 0.016), (0, 0.020)], 10), 'x', 90), tube(ring, 0.0060, 3, caps=False))


def fire_bowl():
    """The bowl of a brazier, black with use, up to where its rim begins."""
    return lathe([(0, 1.030), (0.040, 1.032), (0.110, 1.058), (0.190, 1.100), (0.250, 1.168), (0.282, 1.245), (0.290, 1.296)], 28)


def fire_rim():
    """Its rim, 0.68 m across and rolled at the edge: hands and the wind keep the metal bare."""
    return lathe([(0.290, 1.296), (0.334, 1.314), (0.341, 1.328), (0.330, 1.341), (0.276, 1.336), (0.262, 1.250)], 28)


def soot_in():
    """Soot on the inside of the bowl: thick at the bed, in tongues toward the rim."""
    def tongues(k, a, q, y):
        if k < 2:
            t = min(1.0, max(0.0, 0.45 + 0.35 * math.sin(3 * a) + 0.28 * math.sin(8 * a + 2)))
            return 0.259 + (q - 0.259) * t, 1.301 + (y - 1.301) * t
        return q, y
    return whirl([(0.276, 1.3375), (0.2660, 1.3270), (0.259, 1.300), (0.255, 1.262), (0, 1.250)], 28, tongues)


def ash_heap():
    """Ash in a heap, 1 m in radius and as high as its bed is deep, not quite round."""
    return whirl([(0, -0.03), (1, -0.03), (0.98, 0.004), (0.70, 0.020), (0.36, 0.036), (0, 0.040)], 18, lambda k, a, q, h: (q, h + (0.013 * math.sin(3 * a) + 0.008 * math.sin(7 * a)) * (1 if 1 < k < 5 else 0)))


def fire_bed(m, y, r, seed):
    """What is in the bowl: by day a heap of ash with the ends of the sticks in it, after hours coals under the flames."""
    rr = tkit.rng(('bed', seed))
    lay(m, 'stone-ash', made('ash', ash_heap), shift(0, y, 0) @ rot('y', 80 * seed) @ size(r, 1, r), 'day')
    lump = made('coal', coal)

    def spot(q, lift):
        a, d = rr.random() * TAU, r * 0.92 * math.sqrt(rr.random())
        return shift(d * math.sin(a), y + lift + 0.062 * (1 - (d / r) ** 2), d * math.cos(a)) @ rot('y', 360 * rr.random()) @ rot('x', 360 * rr.random()) @ size(q * (0.75 + 0.6 * rr.random()))
    lay(m, 'stone-soot', lump, [spot(0.026, 0.004) for _ in range(20)], 'day')
    lay(m, 'lit-ember', lump, [spot(0.031, 0.022) for _ in range(34)], 'night')
    lay(m, 'stone-soot', lump, [spot(0.028, 0.026) for _ in range(12)], 'night')
    stick = made('stick', lathe, [(0, -0.5), (0.80, -0.49), (1.0, -0.42), (0.98, 0.46), (0, 0.49)], 6)
    for k in range(3):
        a = 120 * k + 50 * rr.random()
        S = shift(0, y + 0.082 + 0.012 * k, 0) @ rot('y', a) @ shift(0.04 * (rr.random() - 0.5), 0, r * 0.56) @ rot('x', 80 + 7 * rr.random())
        lay(m, 'lit-char', stick, S @ size(0.025, 0.27, 0.025))               # its inner end in the fire (finish.js, char)


def torch(which=0):
    """A brazier: a tripod of bronze on lion's feet, or one of iron on a goat's, its bowl deep, with a rim, rings to lift it by and a
    grate; ash and charred wood in it by day, coals and a fire after hours."""
    m = tkit.Model('brazier')
    own = rot('y', (15, 62, 100, 38)[which % 4])
    even = which % 2 == 0
    thirds = [own @ rot('y', 120.0 * k) for k in range(3)]
    ring = made('ring-handle', ring_handle)
    if even:
        leg = made('leg-lion', lambda: tube([tuple(p) for p in sculpt.curve([(0, 0.075, 0.262), (0, 0.17, 0.246), (0, 0.33, 0.196), (0, 0.52, 0.170), (0, 0.74, 0.186), (0, 0.94, 0.216), (0, 1.09, 0.226), (0, 1.185, 0.262)], 2)], [0.021, 0.020, 0.018, 0.0155, 0.0145, 0.014, 0.014, 0.014, 0.0145, 0.015, 0.016, 0.017, 0.018, 0.018, 0.016], 10))
        lay(m, 'stone-bronze', leg, thirds)
        lay(m, 'stone-bronze', made('paw', paw), [T @ shift(0, 0, 0.268) @ size(0.76) for T in thirds])
        curl = made('leg-leaf', leaf_up, 0.036, 0.16, (0.010, 0.014, 0.017, 0.022, 0.032, 0.050, 0.058))
        lay(m, 'stone-bronze', curl, [T @ shift(0, 1.035, 0.228) @ size(0.9, 0.9, 0.62) for T in thirds])
        stay = made('stay-lion', lambda: tube([tuple(p) for p in sculpt.curve([(0, 0.52, 0.172), (0, 0.560, 0.120), (0, 0.548, 0.070), (0, 0.500, 0.036), (0, 0.480, 0.0)], 3)], 0.0085, 6))
        lay(m, 'stone-bronze', stay, thirds)
        m.add('stone-bronze', lathe([(0, 0.430), (0.012, 0.436), (0.020, 0.456), (0.034, 0.474), (0.036, 0.490), (0.022, 0.506), (0.016, 0.530), (0.022, 0.548), (0.012, 0.572), (0, 0.580)], 14))
        lay(m, 'stone-bronze', ring, [T @ rot('y', 60) @ shift(0, 1.252, 0.288) for T in thirds])
    else:
        leg = made('leg-goat', lambda: join(tube([(0, 0.075, 0.296), (0, 0.30, 0.268), (0, 1.12, 0.168), (0, 1.21, 0.190)], [0.013, 0.0145, 0.013, 0.010], 10), *[move(turn(lathe([(0.012, -0.020), (0.023, -0.008), (0.023, 0.008), (0.012, 0.020)], 10), 'x', -7), 0, y, 0.2683 - (y - 0.30) * 0.122) for y in (0.32, 0.72, 1.06)]))
        lay(m, 'stone-iron', leg, thirds)
        lay(m, 'stone-iron', made('hoof', hoof), [T @ shift(0, 0, 0.302) for T in thirds])
        bars, pins = [], []
        for k in range(3):                                            # between each two legs a pair of bars, pinned where they cross
            p = [np.array((0.2683 * math.sin(TAU * (k + j) / 3), 0.34, 0.2683 * math.cos(TAU * (k + j) / 3))) for j in (0, 1)]
            q = [np.array((0.176 * math.sin(TAU * (k + j) / 3), 1.05, 0.176 * math.cos(TAU * (k + j) / 3))) for j in (0, 1)]
            bars += [(p[0], q[1]), (p[1], q[0])]
            t = 0.2683 / (0.2683 + 0.176)
            pin = p[0] + (q[1] - p[0]) * t
            out = np.array([pin[0], 0, pin[2]]) / np.hypot(pin[0], pin[2])
            pins.append(own @ shift(*(pin + out * 0.006)) @ size(0.015))
        lay(m, 'stone-bronze', made('knob', ball, 1.0, (0, 0, 0), 2), pins)
        lay(m, 'stone-iron', made('stem', stem), [own @ span(a, b, 0.0075) for a, b in bars])
        m.add('stone-iron', lathe([(0.158, 1.108), (0.176, 1.108), (0.178, 1.122), (0.176, 1.136), (0.158, 1.136), (0.158, 1.108)], 24))
        lay(m, 'stone-iron', ring, [own @ rot('y', 60 + 180 * k) @ shift(0, 1.262, 0.272) for k in range(2)])
        lay(m, 'stone-bronze', made('leg-leaf', leaf_up, 0.036, 0.16, (0.010, 0.014, 0.017, 0.022, 0.032, 0.050, 0.058)), [T @ shift(0, 1.110, 0.172) @ size(0.8) for T in thirds])
    lay(m, 'stone-sooty', made('bowl', fire_bowl), own)
    lay(m, 'stone-bronze' if even else 'stone-copper', made('bowl-rim', fire_rim), own)
    lay(m, 'stone-soot', made('soot', soot_in), own)
    r = 0.252                                                         # the grate
    lay(m, 'stone-iron', made('grate-bar', block, -0.006, 0.006, -0.5, 0.5, -0.004, 0.004, 0.001), [own @ shift(x, 1.262, 0) @ rot('x', 90) @ size(1, 2 * math.sqrt(r * r - x * x), 1) for x in (-0.19, -0.095, 0.0, 0.095, 0.19)])
    fire_bed(m, 1.276, 0.250, which)
    m.add('lit-blaze', props.flames(0.22, 0.56, 7, 'brazier', heap=0.05).xf(shift(0, 1.290, 0)), 'night')
    m.light((0, 1.8, 0), 'lit-fire', 260.0, 0.25, 'night')
    return m


# -- the jars

def rod(pts, wide, thick, across):
    """A round handle along a curve through points: ten rings an even way apart, an oval in section, wide along across, thicker where it joins."""
    line = np.array([tuple(p) for p in sculpt.curve([np.array(p, dtype=float) for p in pts], 8)])
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    line = np.stack([np.interp(np.linspace(0, way[-1], 10), way, line[:, i]) for i in range(3)], axis=1)
    s, V = np.array(across, dtype=float), []
    for i, p in enumerate(line):
        d = line[min(i + 1, 9)] - line[max(i - 1, 0)]
        out = np.cross(s, d / np.linalg.norm(d))
        k = 1.25 if i in (0, 9) else 1.0
        V += [tuple(p + s * wide * k / 2 * math.cos(TAU * j / 6) + out * thick * k / 2 * math.sin(TAU * j / 6)) for j in range(6)]
    L = [i for r in range(9) for j in range(6) for i in (6 * r + j, 6 * r + (j + 1) % 6, 6 * r + 6 + (j + 1) % 6, 6 * r + 6 + j)]
    g = tkit.Geo(np.array(V), np.array(L), np.full(54, 4))
    Q = g.V[g.L.reshape(-1, 4)]
    n = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])
    if float((n * (Q.mean(axis=1) - np.repeat((line[1:] + line[:-1]) / 2, 6, axis=0))).sum()) < 0:
        g = tkit.Geo(g.V, g.L.reshape(-1, 4)[:, ::-1].ravel(), g.C)
    return soft(g)


def ear(pts, wide=0.030, thick=0.021):
    """Two handles, one either side, from (r, y) at the neck to (r, y) on the shoulder."""
    g = rod([(x, y, 0) for x, y in pts], wide, thick, (0, 0, 1))
    return [g, g.xf(rot('y', 180))]


# (the profile, the handles' path, where its shoulder is for a stamp (r, y, the slope there), its neck's inside radius and top, its widest radius and how high, how high it is held)
JARS = {
    'wine': ([(0, 0.0), (0.030, 0.0), (0.031, 0.075), (0.092, 0.200), (0.128, 0.330), (0.136, 0.460), (0.128, 0.560), (0.116, 0.588), (0.076, 0.632), (0.054, 0.680), (0.048, 0.820), (0.070, 0.836), (0.071, 0.882), (0.060, 0.892), (0.044, 0.880), (0, 0.800)],
             [(0.050, 0.800), (0.086, 0.812), (0.112, 0.786), (0.120, 0.700), (0.116, 0.588)], (0.098, 0.612, 46), (0.045, 0.892), (0.136, 0.46), 0.27),
    'rhodes': ([(0, 0.0), (0.021, 0.0), (0.024, 0.065), (0.105, 0.210), (0.158, 0.370), (0.160, 0.480), (0.130, 0.565), (0.090, 0.610), (0.056, 0.640), (0.043, 0.690), (0.041, 0.798), (0.057, 0.812), (0.056, 0.843), (0.036, 0.840), (0, 0.775)],
               [(0.043, 0.772), (0.074, 0.812), (0.112, 0.816), (0.134, 0.772), (0.136, 0.690), (0.122, 0.572)], (0.112, 0.588, 42), (0.036, 0.848), (0.160, 0.46), 0.26),
    'oil': ([(0, 0.0), (0.030, 0.008), (0.140, 0.095), (0.212, 0.215), (0.232, 0.335), (0.205, 0.460), (0.135, 0.545), (0.070, 0.590), (0.064, 0.622), (0.086, 0.638), (0.086, 0.670), (0.070, 0.680), (0.054, 0.666), (0, 0.600)],
            [(0.066, 0.612), (0.104, 0.632), (0.142, 0.610), (0.158, 0.560), (0.156, 0.528)], (0.165, 0.516, 48), (0.055, 0.680), (0.232, 0.33), 0.10),
    'gaul': ([(0, 0.0), (0.068, 0.0), (0.066, 0.022), (0.056, 0.036), (0.108, 0.130), (0.158, 0.270), (0.170, 0.370), (0.144, 0.455), (0.098, 0.492), (0.056, 0.510), (0.046, 0.550), (0.069, 0.564), (0.066, 0.588), (0.040, 0.582), (0, 0.520)],
             [(0.048, 0.545), (0.080, 0.566), (0.114, 0.548), (0.128, 0.508), (0.132, 0.466)], (0.124, 0.474, 36), (0.040, 0.590), (0.170, 0.36), 0.0),
    'pithos': ([(0, 0.0), (0.120, 0.0), (0.130, 0.030), (0.196, 0.170), (0.246, 0.330), (0.256, 0.374), (0.269, 0.392), (0.258, 0.412), (0.262, 0.440), (0.252, 0.560), (0.214, 0.665), (0.186, 0.706), (0.172, 0.722), (0.210, 0.738), (0.212, 0.768), (0.194, 0.780), (0.160, 0.774), (0.160, 0.720), (0.215, 0.58), (0, 0.560)],
               None, (0.232, 0.622, 22), (0.158, 0.780), (0.268, 0.39), 0.0),
    'hydria': ([(0, 0.0), (0.074, 0.0), (0.074, 0.016), (0.048, 0.034), (0.112, 0.120), (0.146, 0.206), (0.146, 0.270), (0.112, 0.345), (0.050, 0.388), (0.044, 0.445), (0.080, 0.482), (0.076, 0.495), (0.036, 0.450)],
               [(0.046, 0.440), (0.092, 0.462), (0.130, 0.440), (0.142, 0.380), (0.134, 0.312)], (0.110, 0.342, 40), (0.040, 0.490), (0.148, 0.24), 0.0),
}


def jar(kind):
    prof, handles, *_ = JARS[kind]
    if kind == 'hydria':                                              # its foot is bare clay, a piece by itself: see set_jar()
        prof = prof[2:]
    parts = [creased(whirl(prof[1:], 24 if kind == 'hydria' else 21, lambda k, a, r, y: (r, y)))]      # no underside: it is in the ground
    if handles:
        parts += ear(handles, *((0.022, 0.016) if kind == 'hydria' else (0.030, 0.021)))
    if kind == 'pithos':                                              # four lugs for a rope, and a cord pressed round the shoulder
        parts += [soft(geo(move(ball(0.030, (0, 0, 0), 1, (1.1, 0.62, 0.8)), 0, 0.585, 0.244))).xf(rot('y', 90.0 * k)) for k in range(4)]
    return skins(parts)


def bung():
    """A stopper of clay pressed into a neck of 1 m radius, a thumb's mark in it, pitch run down over the lip."""
    def run(k, a, r, y):
        if k in (0, 1):
            y -= 0.50 * max(0.0, math.sin(3 * a + 0.6)) ** 3 + 0.22 * max(0.0, math.sin(7 * a)) ** 2
            r += 0.02 * math.sin(5 * a)
        return r, y
    return whirl([(1.60, -0.26), (1.60, 0.02), (1.12, 0.26), (0.96, 0.56), (0, 0.62)], 14, run)


def bonnet():
    """A cloth tied down over a mouth of 1 m radius: tight on top, a cord, a skirt in pleats."""
    def pleat(k, a, r, y):
        w = (0.17, 0.10, 0.02, 0.02, 0.0, 0.0, 0.0)[k]
        return r * (1 + w * math.sin(7 * a) + 0.4 * w * math.sin(4 * a + 1)), y + 0.5 * w * math.sin(5 * a + 0.7)
    return whirl([(1.86, -1.05), (1.72, -0.66), (1.50, -0.40), (1.56, -0.16), (1.52, 0.06), (0.98, 0.16), (0, 0.12)], 21, pleat)


def stamp():
    """A maker's seal pressed on a shoulder: a ring round a star, 1 m in radius, facing +z."""
    V = [(0, 0, 0.30)] + [((0.62 if k % 2 == 0 else 0.26) * math.sin(TAU * k / 12), (0.62 if k % 2 == 0 else 0.26) * math.cos(TAU * k / 12), 0.10 if k % 2 == 0 else 0.06) for k in range(12)]
    star = facing(tkit.Geo(np.array(V), np.array([i for k in range(12) for i in (0, 1 + k, 1 + (k + 1) % 12)]), np.full(12, 3)), 'z')
    return merge([star, geo(turn(lathe([(0.78, -0.1), (1.0, -0.1), (1.0, 0.20), (0.78, 0.20)], 9), 'x', 90))])


def tripod_ring():
    """An iron stand for a pointed jar: a ring at 1 m on three legs with turned-out feet, a smaller ring to tie them. 1 m in radius, 1 m high."""
    legs = [tube([(1.50 * math.sin(a), 0.03, 1.50 * math.cos(a)), (1.34 * math.sin(a), 0.03, 1.34 * math.cos(a)), (1.22 * math.sin(a), 0.16, 1.22 * math.cos(a)), (1.06 * math.sin(a), 0.98, 1.06 * math.cos(a))], [0.055, 0.062, 0.060, 0.055], 4) for a in (0.4, 0.4 + TAU / 3, 0.4 + 2 * TAU / 3)]
    rings = [lathe([(r - 0.05, y), (r + 0.06, y), (r + 0.06, y + 0.10), (r - 0.05, y)], 16) for r, y in ((1.02, 0.92), (1.08, 0.40))]
    return join(*legs, *rings)


def sherd():
    """A piece out of a jar's wall, curved, its broken edges showing, about a metre across, lying hollow down."""
    edge = [(-0.50, -0.22), (-0.18, -0.46), (0.30, -0.36), (0.52, 0.04), (0.16, 0.44), (-0.28, 0.30)]
    V = [(x, 0.20 - 0.42 * x * x + 0.09, z) for x, z in edge] + [(x * 0.96, 0.20 - 0.42 * x * x, z * 0.96) for x, z in edge] + [(0, 0.30, 0), (0, 0.20, 0)]
    L = [i for k in range(6) for i in (12, (k + 1) % 6, k)] + [i for k in range(6) for i in (13, 6 + k, 6 + (k + 1) % 6)] + [i for k in range(6) for i in (k, (k + 1) % 6, 6 + k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k)]
    g = tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.full(24, 3))
    return geo(tkit.to_bm(g))


def broken_oil():
    """The round oil jar with its neck and a piece of its shoulder gone: a hollow one, its broken edge as thick as its wall."""
    out = [(r, y) for r, y in JARS['oil'][0] if y < 0.53 and r > 0]
    k0 = len(out)
    rs, ys = [p[0] for p in out], [p[1] for p in out]
    prof = [(0, 0), *out, (0.140, 0.542), (0.124, 0.536), *[(r - 0.024, y) for r, y in out[:3:-1]], (0, 0.06)]

    def snapped(k, a, r, y):
        if y > 0.30:
            over = 0.055 * math.sin(2 * a + 0.8) + 0.026 * math.sin(5 * a) - 0.035
            most = 0.505 + over
            if y > most:
                inside = k > k0 + 1
                r, y = float(np.interp(most, ys, rs)) - 0.024 * inside, most - 0.007 * inside
        return r, y
    return whirl(prof, 24, snapped)


def rope_ring():
    """A ring of twisted straw that a round jar sits in."""
    return plaited()


def dipper(m, M):
    """A ladle on a long handle, its hook over the rim."""
    m.add('stone-bronze', [geo(lathe([(0, 0.0), (0.028, 0.004), (0.040, 0.024), (0.043, 0.046), (0.039, 0.046), (0.030, 0.016), (0, 0.010)], 16)).xf(M),
                           geo(ribbon(sculpt.curve([(0.040, 0.040, 0), (0.046, 0.16, 0), (0.044, 0.30, 0), (0.030, 0.345, 0), (0.008, 0.335, 0), (0.004, 0.31, 0)], 3), 0.013, 0.005)).xf(M)])


def tagged(m, M, kind):
    """A label tied to a handle."""
    r, y = JARS[kind][3]
    top = M @ shift(r + 0.062, y - 0.115, 0.022)
    m.add('stone-paper', geo(block(-0.020, 0.020, -0.120, -0.035, -0.0012, 0.0012, 0.0)).xf(top @ rot('x', 10) @ rot('z', 6)))
    m.add('stone-rope', geo(tube([(0, -0.040, 0.0), (0.002, 0.0, -0.004), (0.014, 0.026, -0.012), (0.020, 0.028, -0.04)], 0.002, 4)).xf(top))


def set_jar(m, kind, x, z, y=0.0, k=1.0, yaw=0.0, lean=(0.0, 0.0), mat='stone-clay', stand=None, shut=None, sealed=True, sleeve=False, tag=False):
    """One jar where it stands: k its size, lean in degrees round x and z, stand what holds it, shut what is in its mouth."""
    _, _, (sr, sy, slope), (nr, ny), (wr, wy), held = JARS[kind]
    M = shift(x, BED + y, z) @ rot('x', lean[0]) @ rot('z', lean[1]) @ rot('y', yaw) @ size(k)
    if stand == 'iron':
        up = held * k * 0.94
        r = float(np.interp(held + 0.02, [p[1] for p in JARS[kind][0][:12]], [p[0] for p in JARS[kind][0][:12]])) * k
        lay(m, 'stone-iron', made('tripod', tripod_ring), shift(x, BED, z) @ rot('y', yaw * 1.7) @ size(r, up + 0.02, r))
        M = shift(0, 0.03, 0) @ M
    elif stand == 'rope':
        lay(m, 'stone-rope', made('plait', plaited), [shift(x, BED + 0.028, z) @ size(0.135 * k, 0.45 * k, 0.135 * k), shift(x, BED + 0.066, z) @ rot('y', 20) @ size(0.142 * k, 0.45 * k, 0.142 * k)])
        M = shift(0, 0.022, 0) @ M
    lay(m, mat, made('jar-' + kind, jar, kind), M)
    if kind == 'hydria':
        lay(m, 'stone-clay', made('foot', whirl, JARS[kind][0][1:4], 24, lambda k, a, r, y: (r, y)), M)
    if sealed:
        lay(m, mat, made('stamp', stamp), M @ rot('y', 62) @ shift(0, sy + 0.002, sr + 0.003) @ rot('x', slope - 90) @ size(0.024, 0.024, 0.014))
    if shut == 'bung':
        lay(m, 'stone-glaze-honey', made('bung', bung), M @ shift(0, ny - 0.002, 0) @ size(nr))
    elif shut == 'cloth':
        lay(m, 'stone-cloth-cream' if (kind == 'oil') else 'stone-cloth-ochre', made('bonnet', bonnet), M @ shift(0, ny, 0) @ rot('y', 40) @ size(nr * 1.06))
        lay(m, 'stone-rope', made('plait', plaited), M @ shift(0, ny - nr * 0.42, 0) @ size(nr * 1.58, nr * 0.9, nr * 1.58))
    if sleeve:                                                        # a coat of wicker from the foot to the shoulder
        prof = [p for p in JARS[kind][0] if p[0] > 0][:16]
        ys, rs = [p[1] for p in prof], [p[0] for p in prof]
        n = 8
        rounds = []
        for j in range(n):
            h = wy * (0.10 + 1.12 * j / (n - 1))
            r = float(np.interp(h, ys, rs)) + 0.010
            rounds.append(M @ shift(0, h, 0) @ rot('y', 20.0 * (j % 2)) @ size(r, 0.62, r))
        lay(m, 'stone-wicker', made('withy', hoop_of_withy), rounds)
        lay(m, 'stone-wicker', made('plait', plaited), [M @ shift(0, h, 0) @ size(float(np.interp(h, ys, rs)) + 0.012, 0.22, float(np.interp(h, ys, rs)) + 0.012) for h in (wy * 1.24,)])
    if tag:
        tagged(m, M, kind)
    return M


def rack(m, z0, z1, x=0.0):
    """A timber frame along z that three pointed jars stand in: two rails, feet, a board their points go through."""
    W = 0.165
    for s in (-1, 1):
        m.add('stone-timber', block(x + s * W - 0.020, x + s * W + 0.020, BED + 0.270, BED + 0.335, z0 - 0.02, z1 + 0.03, bevel=0.005))
        for z in (z0 + 0.03, z1 - 0.03):
            m.add('stone-timber', block(x + s * W - 0.026, x + s * W + 0.026, BED, BED + 0.365, z - 0.026, z + 0.026, bevel=0.005))
    for z in (z0 + 0.03, z1 - 0.03, (z0 + z1) / 2 + 0.145, (z0 + z1) / 2 - 0.145):
        m.add('stone-timber', block(x - W - 0.03, x + W + 0.03, BED + 0.285, BED + 0.322, z - 0.016, z + 0.016, bevel=0.004))
    m.add('stone-timber', block(x - 0.10, x + 0.10, BED + 0.030, BED + 0.055, z0 + 0.0, z1, bevel=0.004))


def bin_of_straw(m, x0, x1, z0, z1, h=0.20):
    """A low bin of boards full of straw, for jars that lean: the straw stands up out of it."""
    r = tkit.rng('bin')
    for i in range(2):
        y0, y1 = BED + 0.012 + i * h / 2, BED + (i + 1) * h / 2 + 0.004 * r.random()
        m.add('stone-wood-grey', [block(x0, x1, y0, y1, z - 0.009, z + 0.009, bevel=0.003) for z in (z0, z1)] + [block(x - 0.009, x + 0.009, y0, y1, z0 + 0.012, z1 - 0.012, bevel=0.003) for x in (x0, x1)])
    m.add('stone-wood-grey', [block(x - 0.018, x + 0.018, BED, BED + h + 0.022, z - 0.018, z + 0.018, bevel=0.004) for x in (x0 + 0.02, x1 - 0.02) for z in (z0 + 0.02, z1 - 0.02)])
    m.add('stone-straw', block(x0 + 0.01, x1 - 0.01, BED + 0.02, BED + h * 0.76, z0 + 0.01, z1 - 0.01, bevel=0.0))
    out = []
    for _ in range(12):
        x, z = r.uniform(x0 + 0.05, x1 - 0.05), r.uniform(z0 + 0.05, z1 - 0.05)
        out.append(shift(x, BED + h * (0.74 + 0.16 * r.random()), z) @ rot('y', 360 * r.random()) @ rot('x', r.uniform(-28, 10)) @ size(0.0026, 0.0026, 0.05 + 0.06 * r.random()))
    lay(m, 'stone-straw', made('straw', straw), out)


def straw():
    """One stalk, a metre long and a metre thick, for a matrix to draw out."""
    return tube([(0, 1, -0.5), (0.4, 1.3, 0.0), (0, 1, 0.5)], 1.0, 3, caps=False)


def amphorae(n=3, seed=0, lean=True):
    """A cluster of jars before a front, within half a metre of its middle; the street is toward +x in the west row. Eight of them, no two alike."""
    m = tkit.Model('amphorae-%s' % (seed,))
    lid = made('lid', lathe, [(0, -0.02), (0.96, -0.02), (0.96, 0.08), (0.24, 0.15), (0.16, 0.30), (0, 0.36)], 16)
    if seed == 0:                                                     # wine for the day: three in a frame, a painted jug before them
        rack(m, -0.44, 0.44, -0.14)
        for k, z in enumerate((-0.29, 0.0, 0.29)):
            set_jar(m, 'wine', -0.14, z, 0.052, (0.98, 0.94, 0.99)[k], (84, 100, 71)[k], ((-2, 1), (1, -3), (2, 2))[k], shut=('bung', None, 'bung')[k], tag=k == 2)
        set_jar(m, 'hydria', 0.26, 0.17, 0, 0.88, 40, mat='stone-glaze-red', sealed=False)
    elif seed == 1:                                                   # a great jar with a dipper in it, and what is filled from it
        M = set_jar(m, 'pithos', -0.12, -0.12, 0, 1.0, 20)
        m.add('stone-glaze-honey', geo(lathe([(0, 0.640), (0.196, 0.640), (0.196, 0.655), (0, 0.655)], 18)).xf(M))
        dipper(m, M @ shift(0.100, 0.520, 0.030) @ rot('y', -14) @ rot('z', -4))
        lay(m, 'stone-wood-worn', lid, shift(0.196, BED + 0.143, -0.120) @ rot('z', -65) @ rot('y', 30) @ size(0.165, 0.10, 0.165))
        set_jar(m, 'gaul', 0.10, 0.30, 0, 0.84, 70, shut='cloth')
        set_jar(m, 'gaul', -0.28, 0.33, 0, 0.66, 15, shut='bung')
    elif seed == 2:                                                   # pointed ones leaning in a bin of straw, a green pitcher
        bin_of_straw(m, -0.32, 0.10, -0.43, 0.43)
        set_jar(m, 'rhodes', -0.10, -0.24, 0.05, 1.0, 100, (4, -9), shut='bung')
        set_jar(m, 'rhodes', -0.13, 0.05, 0.04, 0.97, 60, (-7, 5), tag=True)
        set_jar(m, 'wine', -0.10, 0.27, 0.04, 0.92, 84, (8, 3), shut='bung')
        jug(m, shift(0.31, BED, 0.16) @ rot('y', 60), 'stone-glaze-green', 1.05)
        jug(m, shift(0.30, BED, -0.12) @ rot('y', 150), 'stone-clay', 0.80)
    elif seed == 3:                                                   # one fallen and broken, its oil on the stones
        G = shift(0.10, BED + 0.205, 0.10) @ rot('y', 22) @ rot('x', 97) @ rot('y', 200)
        m.add('stone-clay', made('broken', broken_oil).xf(G @ shift(0, -0.26, 0)))
        r = tkit.rng('sherds')
        lay(m, 'stone-clay', made('sherd', sherd), [shift(0.13 + 0.21 * (r.random() - 0.4), BED + 0.002, 0.40 + 0.13 * (r.random() - 0.5)) @ rot('y', 360 * r.random()) @ rot('z', 24 * (r.random() - 0.5)) @ size(0.045 + 0.075 * r.random()) for _ in range(9)])
        m.add('stone-clay', geo(turn(lathe([(0.050, 0.0), (0.064, 0.0), (0.064, 0.022), (0.078, 0.034), (0.088, 0.052), (0.086, 0.070), (0.072, 0.080), (0.055, 0.068), (0.050, 0.0)], 22), 'x', 84)).xf(shift(0.33, BED + 0.088, 0.27) @ rot('y', 130)))
        set_jar(m, 'oil', -0.20, -0.21, 0, 0.98, 60, (2, 3), stand='rope', shut='cloth')
        set_jar(m, 'gaul', 0.24, -0.30, 0, 0.72, 110, sleeve=True, shut='bung', sealed=False)
    elif seed == 4:                                                   # the potter's own: glazed, in three sizes
        set_jar(m, 'gaul', -0.20, -0.18, 0, 1.18, 74, sealed=True, shut='cloth')
        set_jar(m, 'hydria', 0.16, -0.27, 0, 1.0, 20, mat='stone-glaze-honey', sealed=False)
        set_jar(m, 'hydria', 0.20, 0.10, 0, 0.72, 95, mat='stone-glaze-blue', sealed=False)
        set_jar(m, 'wine', -0.16, 0.26, 0, 0.97, 40, (-2, -2), stand='iron', shut='bung')
        jug(m, shift(0.17, BED, 0.36) @ rot('y', 20), 'stone-glaze-red', 0.7)
    elif seed == 5:
        M = set_jar(m, 'pithos', -0.14, 0.16, 0, 0.98, 50)
        lay(m, 'stone-timber', lid, M @ shift(0.012, 0.785, 0) @ rot('z', 3) @ size(0.206, 0.14, 0.206))
        m.add('stone-travertine', geo(ball(1.0, (0, 0, 0), 2)).xf(M @ shift(0.09, 0.826, 0.05) @ size(0.050, 0.032, 0.042)))
        set_jar(m, 'rhodes', 0.20, -0.10, 0, 0.98, 30, (2, 3), stand='iron', shut='bung', tag=True)
        set_jar(m, 'rhodes', -0.17, -0.31, 0, 0.92, 100, (-3, 1), stand='iron')
    elif seed == 10:                                                  # by the baker's: oil, and the street is toward -x
        set_jar(m, 'oil', 0.12, -0.22, 0, 1.0, 120, (-2, 2), stand='rope', shut='cloth')
        set_jar(m, 'oil', 0.16, 0.26, 0, 0.90, 30, (3, -2), stand='rope', shut='bung')
        set_jar(m, 'hydria', -0.26, 0.05, 0, 0.90, 80, mat='stone-glaze-green', sealed=False)
        basket(m, shift(-0.29, BED, -0.28), 0.115, 0.15)
        lay(m, 'stone-fruit-green', made('fig', fig_), [shift(-0.29 + 0.060 * math.sin(2.4 * k), BED + 0.105 + 0.006 * (k % 3), -0.28 + 0.060 * math.cos(2.4 * k)) @ rot('x', 80 * math.sin(k)) @ size(0.026) for k in range(8)])
    elif seed == 15:
        set_jar(m, 'wine', -0.21, 0.13, 0, 1.0, 20, (-3, 6), stand='iron', shut='bung', tag=True)
        set_jar(m, 'gaul', 0.15, 0.24, 0, 1.0, 60, sleeve=True, shut='bung', sealed=False)
        set_jar(m, 'pithos', 0.08, -0.22, 0, 0.78, 100, sealed=False)
        lay(m, 'stone-wood-worn', lid, shift(0.332, BED + 0.006, -0.05) @ rot('y', 20) @ size(0.090, 0.08, 0.090))
    else:                                                             # along the street, beyond what is built here
        for k in range(n):
            a = TAU * k / max(1, n)
            set_jar(m, ('rhodes', 'wine', 'gaul')[k % 3], 0.27 * math.sin(a), 0.27 * math.cos(a), 0, 0.95, 70 * k, stand=(None if k % 3 == 2 else 'iron'))
    return m


def amphora_shape(h=0.9):
    """A jar h high that stands by itself, for a shelf or a cart."""
    g = made('jar-gaul', jar, 'gaul')
    return tkit.to_bm(g.xf(size(h / 0.592)))


# -- the plants in their pots

def heaped():
    """The earth in a pot 1 m in radius, its top at y = 0 at the edge."""
    return whirl([(0, -0.05), (1, -0.05), (1, 0), (0.62, 0.016), (0.24, 0.030), (0, 0.034)], 16, lambda k, a, q, h: (q, h + (0.007 * math.sin(3 * a) + 0.005 * math.sin(8 * a)) * (1 if 1 < k < 5 else 0)))


def soil(m, r, y, seed, x=0.0, z=0.0):
    """Earth in a pot, heaped to the stem, with a few stones on it."""
    rr = tkit.rng(('soil', seed))
    lay(m, 'stone-leather', made('soil', heaped), shift(x, y, z) @ rot('y', 70 * seed) @ size(r, 1, r))
    lay(m, 'stone-tufa', made('coal', coal), [shift(x + r * 0.8 * (rr.random() - 0.5) * 1.6, y + 0.014, z + r * 0.8 * (rr.random() - 0.5) * 1.6) @ rot('y', 360 * rr.random()) @ size(0.012 + 0.010 * rr.random(), 0.010, 0.012) for _ in range(4)])


def crown(balls, count, tall, seed, mat='stone-sprig-box', droop=0.0, inner=0.45):
    """A bush of leaf cards alone: a coat over the balls, and smaller ones within so that no light shows through its middle."""
    coat = flora.foliage(balls, count, tall, (seed, 'coat'), droop=droop).mats
    core = flora.foliage([(x, y, z, r * 0.62, q) for x, y, z, r, q in balls], int(count * inner), tall * 0.9, (seed, 'core'), droop=droop).mats
    return mat, scatter(flora.card(1.0), coat + core)


def urn(m):
    """A stone urn on a square foot: a gadrooned cup, a band, a turned-out lip with eggs under it, two scrolled ears."""
    m.add(STONE, block(-0.20, 0.20, 0.0, 0.068, -0.20, 0.20, bevel=0.007))
    prof = [(0, 0.060), (0.150, 0.060), (0.156, 0.090), (0.092, 0.112), (0.067, 0.150), (0.074, 0.184), (0.096, 0.200), (0.092, 0.216),
            (0.150, 0.244), (0.206, 0.294), (0.232, 0.390), (0.245, 0.405), (0.226, 0.428), (0.226, 0.490), (0.256, 0.534), (0.300, 0.560), (0.298, 0.582), (0.254, 0.584), (0.222, 0.540), (0, 0.500)]
    m.add(STONE, lathe(prof, 24))
    rib = made('urn-rib', ribs, [(0.112, 0.224), (0.150, 0.240), (0.188, 0.266), (0.212, 0.300), (0.227, 0.340), (0.231, 0.376)], 18, 0.84, 0.015)
    lay(m, STONE, rib, [rot('y', 20.0 * k) for k in range(18)])
    lay(m, STONE, made('pearl', pearl), [rot('y', 15.0 * k) @ shift(0, 0.530, 0.249) @ rot('x', 40) @ size(1.25, 0.46, 0.6) for k in range(24)])
    for s in (0, 180):
        pts = sculpt.curve([(0, 0.315, 0.205), (0, 0.300, 0.262), (0, 0.345, 0.300), (0, 0.415, 0.296), (0, 0.470, 0.262), (0, 0.535, 0.262)], 3)
        m.add(STONE, geo(ribbon(pts, 0.044, 0.018, (1, 0, 0), 0.3)).xf(rot('y', s)))


def bay(m, y):
    """A bay clipped to a ball on a bare stem."""
    m.add('stone-bark', tube([(0, y, 0), (0.012, y + 0.20, 0.006), (-0.004, y + 0.42, 0.0), (0.004, y + 0.60, 0.004)], [0.021, 0.016, 0.015, 0.012], 8))
    m.add(*crown([(0, y + 0.70, 0, 0.27, 1.0)], 104, 0.20, 'bay', inner=0.4))


def orange_tree(m, y):
    """A young orange, its fruit ripe, two of them down on the soil and the stones."""
    r = tkit.rng('orange')
    m.add('stone-bark', [geo(tube([(0, y, 0), (0.015, y + 0.22, 0.008), (0.0, y + 0.46, 0.0)], [0.026, 0.020, 0.018], 9))]
          + [geo(tube([(0, y + 0.40, 0), (0.10 * math.sin(a), y + 0.58, 0.10 * math.cos(a)), (0.21 * math.sin(a), y + 0.78, 0.21 * math.cos(a))], [0.014, 0.010, 0.006], 6)) for a in (0.5, 2.6, 4.4)])
    balls = [(0.14, y + 0.76, 0.05, 0.22, 0.9), (-0.13, y + 0.74, 0.12, 0.22, 0.9), (-0.02, y + 0.72, -0.15, 0.23, 0.9), (0.02, y + 0.95, 0.0, 0.21, 0.95)]
    m.add(*crown(balls, 100, 0.25, 'orange', droop=0.12, inner=0.3))
    fruit = made('orange', whirl, [(0, -0.98), (0.62, -0.80), (0.96, -0.30), (0.96, 0.30), (0.62, 0.76), (0, 0.92)], 10, lambda k, a, q, h: (q, h))
    hung = []
    for k in range(15):
        bx, by, bz, br, _ = balls[k % 4]
        a, u = r.random() * TAU, 0.75 - 1.35 * r.random()
        c = math.sqrt(1 - u * u)
        hung.append(shift(bx + br * 1.14 * c * math.sin(a), by + br * 1.0 * u, bz + br * 1.14 * c * math.cos(a)) @ rot('y', 360 * r.random()) @ size(0.031 + 0.007 * r.random()))
    hung += [shift(0.12, y + 0.046, 0.10) @ rot('x', 70) @ size(0.034), shift(0.33, 0.033, 0.16) @ rot('x', 110) @ size(0.034)]
    lay(m, 'stone-fruit-gold', fruit, hung)


def spike():
    """A head of lavender, a metre long: florets in rings, thinner to the top."""
    return lathe([(0, 0), (0.18, 0.16), (0.09, 0.40), (0.15, 0.58), (0, 1.0)], 4)


def lavender(m, y):
    r = tkit.rng('lavender')
    heads, stems, tufts = [], [], []
    for k in range(42):
        a, q = r.random() * TAU, math.sqrt(r.random())
        foot_ = np.array([0.15 * q * math.sin(a), y, 0.15 * q * math.cos(a)])
        lean = 8 + 34 * q * (0.8 + 0.4 * r.random())
        S = shift(*foot_) @ rot('y', math.degrees(a)) @ rot('x', lean)
        tall = 0.30 + 0.14 * r.random()
        stems.append(S @ size(0.0022, tall, 0.0022))
        heads.append(S @ shift(0, tall - 0.01, 0) @ size(0.055, 0.062 + 0.03 * r.random(), 0.055))
        if k < 40:
            tufts.append(S @ rot('y', 360 * r.random()) @ size(0.15, 0.20 + 0.10 * r.random(), 0.15))
    lay(m, 'stone-leaf-olive', made('stem', stem), stems)
    lay(m, 'stone-petal-violet', made('spike', spike), heads)
    m.add('stone-blade-grass', scatter(flora.card(1.0), tufts))


def tub(m):
    """A tub of oak staves with two hoops and two staves left long for handles."""
    r = tkit.rng('tub')
    n = 14
    w = math.pi / n
    s = geo(prism([(-0.240 * math.tan(w) * 0.97, 0.240), (0.240 * math.tan(w) * 0.97, 0.240), (0.268 * math.tan(w) * 0.97, 0.268), (-0.268 * math.tan(w) * 0.97, 0.268)], 0.0, 0.40, 'y', 0.0))
    s.V[:, [0, 2]] *= 1 + 0.42 * s.V[:, 1:2]
    lay(m, 'stone-wood-worn', s, [rot('y', 360.0 * k / n) @ size(1, (1.24 if k in (3, 10) else 1.0) + 0.02 * r.random(), 1) for k in range(n)])
    hoop = made('hoop', lathe, [(0.992, -0.10), (1.025, -0.10), (1.03, 0.10), (0.992, 0.10), (0.992, -0.10)], 24)
    lay(m, 'stone-iron', hoop, [shift(0, y, 0) @ size(0.273 * (1 + 0.42 * y), 0.17, 0.273 * (1 + 0.42 * y)) for y in (0.075, 0.300)])


def geranium(m, y):
    r = tkit.rng('geranium')
    balls = [(0.08, y + 0.11, 0.05, 0.18, 0.8), (-0.10, y + 0.12, 0.03, 0.17, 0.8), (0.0, y + 0.10, -0.11, 0.17, 0.8)]
    m.add(*crown(balls, 62, 0.19, 'geranium', droop=0.05, inner=0.3))
    stems, blooms = [], []
    for k in range(8):
        a = TAU * k / 8 + 0.5 * r.random()
        S = shift(0.09 * math.sin(a), y + 0.06, 0.09 * math.cos(a)) @ rot('y', math.degrees(a)) @ rot('x', 12 + 34 * r.random())
        tall = 0.24 + 0.09 * r.random()
        stems.append(S @ size(0.003, tall, 0.003))
        for j in range(8):
            b, u = j * 2.4, 1 - 1.25 * j / 8
            c = math.sqrt(max(0.0, 1 - u * u))
            blooms.append(S @ shift(0.030 * c * math.sin(b), tall + 0.026 * u, 0.030 * c * math.cos(b)) @ rot('y', math.degrees(b)) @ rot('x', math.degrees(math.acos(u))) @ size(0.0195))
    lay(m, 'stone-leaf-box', made('stem', stem), stems)
    lay(m, 'stone-petal-red', made('floret', floret), blooms)
    fallen = [shift(0.30 * math.sin(k * 1.7 + 0.4), 0.004, 0.30 * math.cos(k * 1.7 + 0.4)) @ rot('y', 77 * k) @ size(0.022, 0.018, 0.018) for k in range(9)]
    lay(m, 'stone-petal-red', made('leaf', leaf), fallen)


def cracked(m):
    """A clay pot that has split and been wired together, in its saucer."""
    prof = [(0, 0.022), (0.152, 0.022), (0.158, 0.030), (0.196, 0.180), (0.222, 0.300), (0.250, 0.308), (0.256, 0.366), (0.244, 0.378), (0.224, 0.370), (0.212, 0.300), (0, 0.280)]
    m.add('stone-clay', lathe(prof, 26))
    m.add('stone-clay', lathe([(0, 0.0), (0.185, 0.0), (0.226, 0.040), (0.216, 0.043), (0.196, 0.022), (0, 0.018)], 24))
    r = tkit.rng('crack')
    line = [(0.55 + 0.11 * (r.random() - 0.5) + 0.10 * k, 0.374 - 0.040 * k) for k in range(8)]
    def skin(y):
        return float(np.interp(y, [0.03, 0.18, 0.30, 0.306, 0.322, 0.376], [0.158, 0.196, 0.222, 0.232, 0.254, 0.254]))
    m.add('stone-soot', tube([((skin(y) + 0.0005) * math.sin(a), y, (skin(y) + 0.0005) * math.cos(a)) for a, y in line], [0.0035, 0.0032, 0.003, 0.0032, 0.0026, 0.0022, 0.0018, 0.001], 5))
    lay(m, 'stone-copper', made('hoop', lathe, [(0.992, -0.10), (1.025, -0.10), (1.03, 0.10), (0.992, 0.10), (0.992, -0.10)], 24), [shift(0, y, 0) @ rot('x', t) @ size(skin(y) + 0.0005, 0.018, skin(y) + 0.0005) for y, t in ((0.120, 0.6), (0.255, -0.5), (0.263, 0.4))])
    m.add('stone-copper', tube([(0.225 * math.sin(0.98), 0.262, 0.225 * math.cos(0.98)), (0.240 * math.sin(1.02), 0.275, 0.240 * math.cos(1.02)), (0.246 * math.sin(1.0), 0.250, 0.246 * math.cos(1.0)), (0.236 * math.sin(0.95), 0.235, 0.236 * math.cos(0.95))], 0.003, 5))


def big_glazed(m):
    """A pot of green glaze, ringed by the potter's fingers, a swag laid on it, the glaze stopping short of its foot."""
    prof = [(0, 0.045), (0.148, 0.045), *smooth([(0.156, 0.056), (0.204, 0.160), (0.246, 0.300), (0.262, 0.400)], 2), (0.274, 0.412), (0.264, 0.434), (0.290, 0.458), (0.305, 0.482), (0.290, 0.504), (0.262, 0.500), (0.250, 0.460), (0, 0.430)]
    m.add('stone-glaze-green', whirl(prof, 26, lambda k, a, r, y: (r * (1 + 0.005 * math.sin(k * 2.1)), y - (0.016 * math.sin(4 * a) ** 2 + 0.010 * math.sin(9 * a) if k in (1, 2) else 0.0))))
    m.add('stone-clay', lathe([(0, 0.0), (0.160, 0.0), (0.146, 0.022), (0.158, 0.070), (0, 0.070)], 24))
    swag = []
    for k in range(4):
        for j in range(9):
            t = (j - 4) / 4
            a, y = TAU * k / 4 + t * 0.70, 0.352 - 0.080 * (1 - t * t)
            swag.append(rot('y', math.degrees(a)) @ shift(0, y, float(np.interp(y, [0.16, 0.30, 0.40], [0.204, 0.246, 0.262])) + 0.002) @ rot('x', 78) @ rot('y', -90 * (1 if t > 0 else -1) - 40 * t) @ size(0.080, 0.05, 0.058))
    lay(m, 'stone-glaze-green', made('leaf', leaf), swag)


def herbs(m):
    """Three pots of herbs in a painted trough, a fourth on the ground: thyme, sage, marjoram, onions gone to flower."""
    m.add('stone-paint-blue', [block(-0.34, 0.34, 0.05, 0.215, s * 0.135 - 0.010, s * 0.135 + 0.010, bevel=0.003) for s in (-1, 1)] + [block(s * 0.335 - 0.010, s * 0.335 + 0.010, 0.035, 0.230, -0.143, 0.143, bevel=0.003) for s in (-1, 1)])
    m.add('stone-wood-grey', [block(-0.33, 0.33, 0.050, 0.068, -0.125, 0.125, bevel=0.002)] + [block(s * 0.25 - 0.022, s * 0.25 + 0.022, 0.0, 0.050, -0.15, 0.15, bevel=0.004) for s in (-1, 1)])
    small = made('small-pot', lathe, [(0, 0.0), (0.056, 0.0), (0.084, 0.130), (0.098, 0.138), (0.096, 0.170), (0.082, 0.170), (0, 0.128)], 14)
    places = [(-0.215, 0.068, 0.0, 1.0), (0.0, 0.068, 0.008, 0.95), (0.212, 0.068, -0.006, 1.04), (0.10, 0.0, 0.262, 0.86)]
    for k, (x, y, z, q) in enumerate(places):
        lay(m, 'stone-clay' if k != 1 else 'stone-glaze-honey', small, shift(x, y, z) @ rot('x', 2 * k - 2) @ size(q))
        soil(m, 0.080 * q, y + 0.140 * q, k, x, z)
    m.add(*crown([(-0.215, 0.27, 0.0, 0.105, 0.9)], 26, 0.12, 'thyme'))
    m.add(*crown([(0.0, 0.285, 0.008, 0.115, 1.0)], 26, 0.14, 'sage', 'stone-sprig-olive'))
    m.add(*crown([(0.10, 0.20, 0.262, 0.095, 0.8)], 24, 0.11, 'marjoram'))
    r = tkit.rng('onions')
    S = [shift(0.212 + 0.04 * (r.random() - 0.5), 0.205, 0.05 * (r.random() - 0.5)) @ rot('y', 360 * r.random()) @ rot('x', 16 * r.random()) for _ in range(5)]
    lay(m, 'stone-leaf-box', made('stem', stem), [T @ size(0.004, 0.34, 0.004) for T in S])
    heads = []
    for T in S:
        for j in range(9):
            u, b = 1 - 1.8 * j / 9, 2.4 * j
            c = math.sqrt(max(0.0, 1 - u * u))
            heads.append(T @ shift(0.020 * c * math.sin(b), 0.34 + 0.020 * u, 0.020 * c * math.cos(b)) @ rot('y', math.degrees(b)) @ rot('x', math.degrees(math.acos(u))) @ size(0.0145))
    lay(m, 'stone-petal-violet', made('floret', floret), heads)
    m.add('stone-blade-grass', scatter(flora.card(1.0), [T @ rot('y', 50 * k) @ size(0.13, 0.22, 0.13) for k, T in enumerate(S)]))


def pot_plant(seed=0, h=0.5, which=None):
    """A plant in its pot. which: 0 a bay in a stone urn, 1 an orange in green glaze, 2 lavender in a tub, 3 a geranium in a mended pot, 4 herbs."""
    m = tkit.Model('pot-%s' % (seed,))
    which = seed % 5 if which is None else which
    if which == 0:
        urn(m)
        soil(m, 0.232, 0.545, 0)
        bay(m, 0.555)
    elif which == 1:
        big_glazed(m)
        soil(m, 0.254, 0.468, 1)
        orange_tree(m, 0.480)
    elif which == 2:
        tub(m)
        soil(m, 0.268, 0.345, 2)
        lavender(m, 0.360)
    elif which == 3:
        cracked(m)
        soil(m, 0.216, 0.335, 3)
        geranium(m, 0.350)
    else:
        herbs(m)
    return m


# -- what lies on the paving

def feather():
    """A pigeon's feather a metre long, curved, its shaft along +z."""
    V = [(0, 0.0, 0), (0.0, 0.05, 0.22), (0.105, 0.035, 0.34), (0.13, 0.06, 0.66), (0.05, 0.13, 0.95), (0, 0.16, 1.0), (-0.06, 0.13, 0.94), (-0.09, 0.06, 0.62), (-0.07, 0.035, 0.34), (0, 0.09, 0.64)]
    L = [0, 1, 2, 0, 8, 1, 1, 9, 2, 2, 9, 3, 3, 9, 4, 4, 9, 5, 5, 9, 6, 6, 9, 7, 7, 9, 8, 8, 9, 1]
    return facing(tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.full(10, 3)), 'y')


def drain(m, x, z, yaw):
    """An iron grating let into a worn stone, at the low place by the fountain. Nothing of it stands 1 cm over the paving."""
    G = place(x, 0, z, yaw)
    m.add('stone-basalt', geo(plate(0.86, 0.68, [(0.004, -0.05), (0.0, 0.001), (-0.006, 0.0035), (-0.05, 0.0035)], 8, 6, lambda P: np.stack([stone_edge(P.copy(), 3, 0.004)[:, 0], P[:, 1], stone_edge(P.copy(), 5, 0.004)[:, 2]], axis=1))).xf(G))
    m.add('stone-dark', geo(block(-0.31, 0.31, -0.02, 0.0045, -0.22, 0.22, bevel=0)).xf(G))
    m.add('stone-iron', [geo(block(*b, bevel=0.002)).xf(G) for b in ((-0.34, 0.34, 0, 0.0085, -0.25, -0.215), (-0.34, 0.34, 0, 0.0085, 0.215, 0.25), (-0.34, -0.305, 0, 0.0085, -0.22, 0.22), (0.305, 0.34, 0, 0.0085, -0.22, 0.22), (-0.31, 0.31, 0, 0.0078, -0.012, 0.012))])
    lay(m, 'stone-iron', made('drain-bar', block, -0.010, 0.010, 0.0, 0.0072, -0.5, 0.5, 0.0018), [G @ shift(-0.264 + 0.048 * k, 0, 0) @ size(1, 1, 0.44) for k in range(12)])
    r = tkit.rng('drain')
    lay(m, 'stone-straw', made('leaf', leaf), [G @ shift(r.uniform(-0.36, 0.36), 0.009, r.uniform(-0.30, 0.30)) @ rot('y', 360 * r.random()) @ size(0.05, 0.03, 0.05 + 0.03 * r.random()) for _ in range(9)])


def weeds():
    """What grows and lies on the ground: the boards' grass and stones, the tufts at the fountain's foot gathered into a few clumps, and what
    the day has dropped."""
    m = _old['weeds']()
    r = tkit.rng('litter')
    key = ('shell', 'stone-blade-grass')
    grass, *rest = m.parts[key]                                       # the tufts by the walls and the fountain; the open ground's own are laid as they come
    kept = [M for M in grass.mats if not (abs(M[0, 3]) < 5.6 and abs(M[2, 3] - 55.0) < 5.6)]
    for a, n in ((0.42, 6), (1.35, 4), (2.02, 7), (2.75, 3), (3.70, 6), (4.45, 5), (5.35, 7), (6.05, 3)):      # in the joints of the lowest step, more to the shade side
        for _ in range(n):
            b = a + 0.10 * (r.random() + r.random() - 1)
            f = (b - TAU / 16) % (TAU / 8) - TAU / 16
            d = 5.0 * math.cos(TAU / 16) / math.cos(f) + 0.015 + 0.03 * r.random()
            q = 0.07 + 0.13 * r.random() ** 1.6
            kept.append(place(d * math.sin(b), 0, 55 + d * math.cos(b), r.random() * 360) @ size(q * 1.2, q, q * 1.2))
    m.parts[key] = [scatter(grass.proto, kept), *rest]

    key = ('shell', 'stone-tufa')                                         # the ground's smallest stones, two in three: they lie far off the paving
    m.parts[key] = [scatter(g.proto, g.mats[::3]) if len(g.mats) > 200 else g for g in m.parts[key]]

    # leaves: they drift against what stops them
    piles = {'stone-leaf-olive': [], 'stone-straw': [], 'stone-bark': [], 'stone-petal-gold': []}

    def drop(x, z):
        mat = r.choice(('stone-leaf-olive', 'stone-straw', 'stone-straw', 'stone-bark', 'stone-petal-gold'))
        q = 0.15 + 0.08 * r.random()
        piles[mat].append(place(x, 0.001 + (PORCH if on_porch(x, z) else 0.0), z, 360 * r.random()) @ rot('z', r.uniform(-3, 3)) @ size(q * (0.8 + 0.4 * r.random()), q * 0.9, q))

    def drift(x, z, long, deep, yaw, n):
        """n leaves thick against a line through (x, z) and thinning away from it; yaw is the way they lie out from it."""
        G = place(x, 0, z, yaw)
        for _ in range((n + 1) // 2):
            p = G @ np.array([long * (r.random() + r.random() - 1.0), 0, deep * r.random() ** 2.4, 1.0])
            drop(p[0], p[2])
    for x, z, long, deep, yaw, n in ((-26.30, 40.4, 1.2, 0.55, 90, 15), (-26.35, 53.75, 0.8, 0.45, 90, 10), (-26.35, 66.2, 0.9, 0.5, 90, 11), (-26.2, 35.2, 0.9, 0.6, 90, 13), (26.35, 37.6, 0.9, 0.7, 270, 14), (26.40, 51.9, 0.7, 0.5, 270, 10), (26.35, 64.2, 0.6, 0.5, 270, 9),
                                     (-20.5, 32.82, 2.6, 0.6, 0, 15), (18.8, 32.82, 2.4, 0.6, 0, 14), (9.6, 32.62, 1.5, 0.5, 0, 9), (-10.2, 32.62, 1.4, 0.5, 0, 8), (-21.0, 79.2, 1.6, 0.7, 180, 11), (7.2, 79.0, 1.7, 1.3, 180, 18), (-19.0, 79.75, 0.5, 0.4, 180, 6)):
        drift(x, z, long, deep, yaw, n)
    for a, n in ((0.40, 9), (2.75, 11), (3.55, 8), (5.10, 10)):           # and in the angle of the fountain's step
        turn_ = round(a / (TAU / 8)) * 45.0
        drift(4.66 * math.sin(math.radians(turn_)), 55 + 4.66 * math.cos(math.radians(turn_)), 0.8, 0.45, turn_, n)
    for _ in range(14):                                                   # a few blown over the open stones
        x, z = r.uniform(-24, 24), r.uniform(34, 78)
        if math.hypot(x, z - 55) > 5.7:
            drop(x, z)
    proto = made('leaves', leaves)
    for mat, mats in piles.items():
        lay(m, mat, proto, mats)

    # straw: at the stalls' feet, by the bakery and where the cart stands
    stalks = []
    for x, z, wide, n in ((-14.7, 46.3, 1.1, 9), (-13.9, 63.8, 1.0, 7), (14.1, 64.9, 1.1, 7), (22.4, 67.6, 0.8, 7), (3.0, 82.2, 0.9, 7)):
        for _ in range(n):
            a, d = r.random() * TAU, wide * (r.random() ** 0.8)
            stalks.append(place(x + d * math.sin(a), 0.0, z + d * math.cos(a), 360 * r.random()) @ size(0.14 + 0.13 * r.random()))
    lay(m, 'stone-straw', made('straws', straws), stalks)

    lay(m, 'stone-fruit-plum', made('fig', fig_), [place(-13.75, 0.021, 46.75, 40) @ rot('z', 82) @ size(0.032), place(-13.35, 0.020, 46.25, 160) @ rot('z', 96) @ size(0.030), place(-14.05, 0.012, 47.05, 210) @ rot('z', 85) @ size(0.031, 0.034, 0.017)])
    lay(m, 'stone-bread', made('coal', coal), [place(21.95 + 0.42 * (r.random() + r.random() - 1), 0.004, 69.35 + 0.8 * (r.random() + r.random() - 1), 360 * r.random()) @ size(0.004 + 0.010 * r.random() ** 2) for _ in range(34)])
    plumes = [(6.3, 58.9), (7.9, 60.2), (9.9, 57.6), (10.8, 60.6), (8.7, 58.3), (5.7, 60.4), (4.9, 50.6), (-6.4, 57.9), (2.6, 60.9), (11.5, 58.5)]
    quills = [place(x, 0.004, z, 360 * r.random()) @ rot('z', r.uniform(-14, 14)) @ size(0.11 + 0.04 * r.random(), 0.09, 0.085 + 0.055 * r.random()) for x, z in plumes]
    lay(m, 'stone-fur-grey', made('feather', feather), quills[:6])
    lay(m, 'stone-fur-white', made('feather', feather), quills[6:])
    drain(m, 3.62, 60.72, 28)
    return m


# -- one of its own for each place

PORCH = 0.36                                                          # the library's floor, over the paving: layout.py sets what stands there on the paving

SUNK = -0.008                                                         # the paving's slabs lie up to 6 mm under y = 0


def on_porch(x, z):
    return -26.6 < x < -5.4 and z > 76.9


def raised(m, y):
    """A model lifted by y, each piece still laid by matrix."""
    out = tkit.Model(m.name)
    out.lights = [(layer, (x, h + y, z), *rest) for layer, (x, h, z), *rest in m.lights]
    for (layer, mat), geos in m.parts.items():
        for g in geos:
            h = g.xf(shift(0, y, 0))
            if isinstance(g, tkit.Scattered) and isinstance(g.mats, Alone):
                h.mats = Alone(h.mats)
            out.add(mat, h, layer)
    return out


def each_its_own(old):
    """layout.once(), but for what it would build once and set down in several places: those are made one a place. layout.town() is asked
    for more than once in a build, so the count goes round."""
    rounds = {'brazier': (4, lambda k: raised(torch(k), SUNK)), 'bench': (4, lambda k: raised(bench(which=k), SUNK)), 'pot': (10, lambda k: raised(pot_plant(k, which=k - 5), PORCH if k < 7 else SUNK) if k >= 5 else _old['pot_plant'](k))}
    count = {k: 0 for k in rounds}

    def once(key, fn):
        if key == 'amph15':                                            # the cluster in the porch's corner
            return old(key, lambda: raised(fn(), PORCH))
        kind = 'pot' if key[:3] == 'pot' and key[3:].isdigit() else key
        if kind not in rounds:
            return old(key, fn)
        n, make = rounds[kind]
        k = count[kind] % n
        count[kind] += 1
        return old('%s-%d-own' % (kind, k), lambda: make(k))
    return once


def install():
    _old.update(fountain=civic.fountain, weeds=detail.weeds, pot_plant=props.pot_plant)
    civic.fountain, detail.weeds = fountain, weeds
    props.torch, props.bench, props.amphorae, props.amphora_shape, props.pot_plant = torch, bench, amphorae, amphora_shape, pot_plant
    layout.once = each_its_own(layout.once)
