# The forecourt's cast at arm's length: better heads of hair, hands, cloth and leather for the seven Romans and the seven animal
# folk (forecourt.py, people.py, heads.py), the things of their trades on them, and the drake asleep on the hoard.
#
# What hangs or lies is laid as a grid that follows its folds (lay()) and not thinned from a solid, so a hem is a line, a fold
# keeps its crest and a lock of hair its point, at a few hundred triangles each. Where cloth lies on a body it is dropped onto
# the body's own distance field (onto(), inward()), so nothing under it comes through.
#
# Poses, hand positions, acts and stands are forecourt.py's and are not touched.
import math

import numpy as np

import cast as C
import forecourt
import heads
import people as P_
import tkit
from people import CLOTH, mat, turns
from sculpt import F32, Field, Skin, along, blend, both, carve, curve, ell, mirrored, mould, noise, path, slope, within
from tkit import block, join

TAU = 2 * math.pi
WAS = {}                                                              # the functions these take the place of
SEEN = []                                                             # the heads made so far: no two are combed alike


# -- grids, ribbons, bars

def unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def skin(P, T, N, K, ramp, finish):
    """Corners given one by one (N and K a corner), the triangles that are nothing left out."""
    P, T = np.asarray(P, dtype=float), np.asarray(T, dtype=np.int64).reshape(-1, 3)
    A = P[T]
    keep = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) > 1e-10
    return Skin(P, T[keep], np.asarray(N, dtype=float).reshape(-1, 3, 3)[keep].reshape(-1, 3), np.asarray(K, dtype=float).reshape(-1, 3)[keep].ravel(), ramp, finish)


def together(parts):
    """Skins of one ramp and one finish as one."""
    off = np.cumsum([0] + [len(g.V) for g in parts[:-1]])
    return Skin(np.concatenate([g.V for g in parts]), np.concatenate([g.L.reshape(-1, 3) + o for g, o in zip(parts, off)]), np.concatenate([g.N for g in parts]), np.concatenate([g.K for g in parts]), parts[0].ramp, parts[0].finish)


def lay(G, K, ramp, finish, wrap=False, thick=0.0, inner=0, away=None, bands=()):
    """Rows of points as cloth. K: each point's place on the ramp. wrap: the last column meets the first. inner: how many rows,
    from the last up, have an inside too, thick metres behind. away: what the outside faces away from (its rows' middles).
    bands: [(first row, last row, place)]: rows of one colour, with a clean edge."""
    G, K = np.asarray(G, dtype=float), np.asarray(K, dtype=float)
    n, m = G.shape[:2]
    P = G.reshape(-1, 3)
    i, j = [a.ravel() for a in np.meshgrid(np.arange(n - 1), np.arange(m if wrap else m - 1), indexing='ij')]
    j1 = (j + 1) % m
    a, b, c, d = i * m + j, i * m + j1, (i + 1) * m + j1, (i + 1) * m + j
    T = np.stack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)], 1).reshape(-1, 3)
    row = np.repeat(i, 2)
    A = P[T]
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, T[:, k], face)
    N = unit(N)
    for r in np.flatnonzero(np.ptp(G, axis=1).max(axis=1) < 1e-7):     # a row drawn to a point is one corner
        N[r * m:(r + 1) * m] = unit(N[r * m:(r + 1) * m].sum(axis=0))
    from_ = np.repeat(G.mean(axis=1), m, axis=0) if away is None else np.broadcast_to(np.asarray(away, dtype=float).reshape(-1, 3), P.shape)
    if float((N * (P - from_)).sum()) < 0:
        N, T = -N, T[:, ::-1]
    k = K.ravel()[T].astype(float)
    for lo, hi, place in bands:
        k[(row >= lo) & (row < hi)] = place
    Ps, Ts, Ns, Ks = [P], [T], [N[T].reshape(-1, 3)], [k.ravel()]
    if inner:
        Q = P - N * thick
        keep = row >= n - 1 - inner
        Ti = T[keep][:, ::-1]
        Ps.append(Q)
        Ts.append(Ti + len(P))
        Ns.append(-N[Ti].reshape(-1, 3))
        Ks.append(np.clip(K.ravel()[Ti] - 0.35, 0, None).ravel())
        across = np.arange(m if wrap else m - 1)
        edges = [((n - 1) * m + across, (n - 1) * m + (across + 1) % m, unit(P[(n - 1) * m:] - P[(n - 2) * m:(n - 1) * m]), bands[-1][2] if bands else None)]
        if not wrap:
            for col, by in ((0, 1), (m - 1, m - 2)):
                r = np.arange(n - 1 - inner, n - 1)
                o = unit(P[np.arange(n) * m + col] - P[np.arange(n) * m + by])
                edges.append((r * m + col, (r + 1) * m + col, o, None))
        for u, v, o, place in edges:
            ou, ov = (o[u % m], o[v % m]) if len(o) == m and u[0] >= (n - 1) * m else (o[u // m], o[v // m])
            o4 = np.stack([ou, ov, ov, ou], 1)
            o = ou
            quad = np.stack([P[u], P[v], Q[v], Q[u]], 1)
            over = (np.cross(quad[:, 1] - quad[:, 0], quad[:, 2] - quad[:, 0]) * o).sum(axis=1) < 0
            q = np.arange(len(u) * 4).reshape(-1, 4) + sum(len(p) for p in Ps)
            t = np.stack([np.stack([q[:, 0], q[:, 1], q[:, 2]], 1), np.stack([q[:, 0], q[:, 2], q[:, 3]], 1)], 1)
            t[over] = t[over][:, :, ::-1]
            corner = o4.reshape(-1, 3)[(t - q[0, 0]).reshape(-1)]
            Ps.append(quad.reshape(-1, 3))
            Ts.append(t.reshape(-1, 3))
            Ns.append(corner)
            Ks.append(np.full(len(u) * 6, place if place is not None else float(K.mean()) * 0.8))
    return skin(np.concatenate(Ps), np.concatenate(Ts), np.concatenate(Ns), np.concatenate(Ks), ramp, finish)


def bar(pts, radii, sides=6, place=0.5, ramp=None, finish='plain', flat=None):
    """A round bar through points, its ends rounded over. place: one, or one a point. flat: (way, k), as sculpt.path()."""
    pts = np.asarray([list(p) for p in pts], dtype=float)
    r = np.array([radii] * len(pts) if isinstance(radii, (int, float)) else radii, dtype=float)
    way = unit(np.gradient(pts, axis=0))
    n = np.cross(way[0], [0.0, 1.0, 0.0])
    n = unit(n if np.linalg.norm(n) > 1e-3 else np.cross(way[0], [1.0, 0.0, 0.0]))
    rows = [np.repeat(pts[:1] - way[:1] * r[0] * 0.55, sides, axis=0)]
    for p, w, q in zip(pts, way, r):
        n = unit(n - w * (n @ w))
        b = np.cross(w, n)
        ring = np.stack([n * math.cos(TAU * k / sides) + b * math.sin(TAU * k / sides) for k in range(sides)]) * q
        if flat is not None:
            f = unit(flat[0])
            ring = ring - np.outer(ring @ f, f) * (1 - flat[1])
        rows.append(p + ring)
    rows.append(np.repeat(pts[-1:] + way[-1:] * r[-1] * 0.55, sides, axis=0))
    k = np.asarray(place, dtype=float).reshape(-1, 1) if np.ndim(place) else np.full((len(pts), 1), float(place))
    return lay(rows, np.repeat(np.concatenate([k[:1], k, k[-1:]]), sides, axis=1), ramp, finish, wrap=True)


def ribbon(pts, out, wide, thick, ramp, finish, place=0.8, edge=0.35, loop=False):
    """A strap along points, its face toward out (one a point), with square edges: wide (one, or one a point) and thick."""
    pts, out = np.asarray([list(p) for p in pts], dtype=float), np.asarray(out, dtype=float)
    if loop:
        pts, out = np.concatenate([pts, pts[:1]]), np.concatenate([out, out[:1]])
    m = len(pts)
    way = unit(np.gradient(pts, axis=0))
    if loop:
        way[0] = way[-1] = unit(pts[1] - pts[-2])
    out = unit(out - way * (out * way).sum(axis=1)[:, None])
    side = np.cross(way, out)
    w = np.broadcast_to(np.asarray(wide, dtype=float).reshape(-1, 1), (m, 1)) / 2
    k = np.broadcast_to(np.asarray(place, dtype=float).reshape(-1), (m,))
    a, b = pts - side * w, pts + side * w
    A, B_ = a + out * thick + side * 0.0006, b + out * thick - side * 0.0006
    Ps, Ts, Ns, Ks = [], [], [], []
    for p, q, n, kk in ((A, B_, out, k), (a, A, unit(out - side), np.full(m, edge)), (B_, b, unit(out + side), np.full(m, edge))):
        P = np.stack([p, q], 1).reshape(-1, 3)
        i = np.arange(m - 1) * 2
        T = np.stack([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)], 1).reshape(-1, 3)
        N = np.repeat(n, 2, axis=0)
        E = P[T]
        over = (np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0]) * N[T[:, 0]]).sum(axis=1) < 0
        T[over] = T[over][:, ::-1]
        Ts.append(T + sum(len(x) for x in Ps))
        Ps.append(P)
        Ns.append(N[T].reshape(-1, 3))
        Ks.append(np.repeat(kk, 2)[T].ravel())
    return skin(np.concatenate(Ps), np.concatenate(Ts), np.concatenate(Ns), np.concatenate(Ks), ramp, finish)


def onto(f, P, lift=0.0, tries=7):
    """Points moved along f's slope until they are lift from its surface; and which way is out there."""
    P = np.asarray(P, dtype=float)
    for _ in range(tries):
        g = slope(f, P, 0.004)
        P = P - g * ((f.d(P.astype(F32)) - lift) / np.maximum((g ** 2).sum(axis=1), 0.2))[:, None]
    return P, unit(slope(f, P, 0.006))


def inward(f, middle, way, far, tries=44):
    """How far from middle along way f's surface is, looked for from far out."""
    middle, way = np.asarray(middle, dtype=float), np.asarray(way, dtype=float)
    t = np.full(len(way), float(far))
    for _ in range(tries):
        t = np.maximum(t - 0.85 * f.d((middle + way * t[:, None]).astype(F32)).astype(float), 0.0)
    return t


def frame(p, bone):
    """A bone's own frame at 1.72 m, as it is in the pose."""
    return turns(p.rig, p.pose)[bone] @ np.diag([p.s, p.s, p.s, 1.0])


def through(M, P):
    return np.asarray(P, dtype=float) @ M[:3, :3].T + M[:3, 3]


# -- hair: locks, each a pointed strip with a ridge, combed from the crown

def sown(f, middle, n, seed=0):
    """About n spots spread evenly over a solid's skin."""
    k = np.arange(n) + 0.5
    y = 1 - 2 * k / n
    a = math.pi * (1 + 5 ** 0.5) * k + seed
    r = np.sqrt(1 - y * y)
    way = np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)
    return middle + way * inward(f, np.array(middle), way, 0.25)[:, None]


def among(f, middle, wanted, n, seed):
    """About n spots over f of those that wanted(points) is true of."""
    share = wanted(sown(f, middle, 700, seed)).mean()
    spots = sown(f, middle, int(n / max(share, 0.02)), seed)
    return spots[wanted(spots)]


def locks(f, roots, flow, long, wide, high, curl, ramp, seed=0, steps=4, tone=0.0):
    """Locks from roots over the solid f: flow(points) the way they are combed, curl how far (degrees) each turns to one side as it
    goes. Each lies with its root under the ones above it and its point on the ones below."""
    rr = np.random.default_rng(seed)
    n = len(roots)
    P, N = onto(f, roots, 0.0)
    t = flow(P) + 0.26 * rr.normal(size=(n, 3))
    size = rr.uniform(0.75, 1.2, n)
    side = np.where(P[:, 0] + 0.012 * rr.normal(size=n) > 0, 1.0, -1.0) * rr.uniform(0.5, 1.3, n)
    u = np.linspace(0, 1, steps + 1) if steps > 2 else np.array([0, 0.48, 1.0])
    ws = np.interp(u, [0, 0.3, 0.65, 1], [0.62, 1.0, 0.80, 0.03]) * wide / 2
    hs = np.interp(u, [0, 0.35, 0.7, 1], [0.10, 0.95, 1.0, 0.04]) * high
    ks = np.interp(u, [0, 0.4, 1], [0.14, 0.52, 0.78])
    G, K = np.zeros((n, steps + 1, 3, 3)), np.zeros((n, steps + 1, 3))      # the last row is the point: its middle alone is used
    dark = rr.uniform(-0.13, 0.13, n) + tone
    for i in range(steps + 1):
        t = unit(t - N * (t * N).sum(axis=1)[:, None])
        b = np.cross(N, t)
        w = (ws[i] * size)[:, None]
        up = (hs[i] * size * rr.uniform(0.85, 1.15, n))[:, None]
        G[:, i, 0], G[:, i, 1], G[:, i, 2] = P - b * w - N * 0.0042, P + N * up, P + b * w - N * 0.0042
        K[:, i, 0], K[:, i, 1], K[:, i, 2] = ks[i] - 0.24 + dark, ks[i] + 0.12 + dark, ks[i] - 0.24 + dark
        a = np.radians(curl * side / steps)[:, None]
        t = t * np.cos(a) + np.cross(N, t) * np.sin(a)
        P, N = onto(f, P + t * (long * size / steps)[:, None], 0.0, 3)
    i, j = [a.ravel() for a in np.meshgrid(np.arange(steps), np.arange(2), indexing='ij')]
    a, b, c, d = i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3
    T = np.stack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)], 1).reshape(-1, 3)
    T = np.where(T >= steps * 3, steps * 3 + 1, T)
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]
    T = (T[None] + np.arange(n)[:, None, None] * (steps + 1) * 3).reshape(-1, 3)
    V = G.reshape(-1, 3)
    A = V[T]
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    Nv = np.zeros_like(V)
    for k in range(3):
        np.add.at(Nv, T[:, k], face)
    out = unit(slope(f, V, 0.006))
    if float((Nv * out).sum()) < 0:
        Nv, T = -Nv, T[:, ::-1]
    Nv = unit(unit(Nv) + 0.25 * out)
    return skin(V, T, Nv[T].reshape(-1, 3), np.clip(K, 0, 1).reshape(-1)[T].ravel(), ramp, 'hair')


CROWN = np.array([0.006, 0.206, -0.052])
CUTS = {
    # a cut: how many locks, how long, wide and high each is, how far it curls; the same for the row along its edge
    'crop': ((108, 0.047, 0.0200, 0.0062, 42), (92, 0.0300, 0.0140, 0.0042, 34)),
    'curls': ((96, 0.042, 0.0225, 0.0115, 150), (74, 0.0300, 0.0150, 0.0075, 130)),
    'boy': ((76, 0.058, 0.0245, 0.0074, 28), (76, 0.0380, 0.0150, 0.0046, 24)),
}


def hairs(hair, cut, beard, wide, jaw, brow, old):
    """heads.hairs() in locks: a thin dark cap, the locks over it, and along the brow, the temples and the nape a row of small ones
    whose points lie on the skin."""
    name = 'stone-hair-grey' if hair in ('grey', 'white') else 'stone-hair'
    ramp = heads.HAIRS[hair]
    scalp = blend(0.03, ell((0, 0.119, -0.016), (0.081, 0.084, 0.100)), ell((0, 0.075, -0.045), (0.072, 0.065, 0.066)))
    SEEN.append(cut)
    seed = len(SEEN)
    middle = (0, 0.10, -0.02)
    laid = []
    if cut in CUTS:
        line = heads.GROWS if cut != 'boy' else heads.GROWS_LOW
        ragged = line.shifted(lambda P: 0.0050 * noise(P, 0.014, seed))
        big, small = CUTS[cut]
        puff = 0.0062 if cut == 'curls' else 0.0034
        laid.append((name, mould(within(scalp.fat(puff + 0.0014), ragged.fat(-0.0050), 0.004), 0.0050, 430, ramp, 'hair', lambda P: np.full(len(P), 0.14))))
        for (n, long, w, high, curl), edge in ((big, False), (small, True)):
            inside = lambda P, edge=edge: (lambda d: (d < 0.0010) & (d > -0.0075) if edge else d < -0.0070)(ragged.d(P.astype(F32)))      # noqa: E731
            roots = among(scalp, middle, inside, n, seed)
            flow = lambda P: unit(unit(P - CROWN) + np.array([0, -0.35, 0.10]))                                     # noqa: E731
            laid.append((name, locks(scalp.fat(0.0006 if edge else puff), roots, flow, long, w, high, curl, ramp, seed + edge, 3 if cut == 'curls' and not edge else 2)))
    elif cut == 'fringe':                                                 # bald on top: a wreath of it from ear to ear
        ring = blend(0.02, ell((0, 0.066, -0.095), (0.130, 0.050, 0.075), (14, 0, 0)), both(ell((0.085, 0.092, -0.012), (0.030, 0.030, 0.034))))
        laid.append((name, mould(within(scalp.fat(0.0022), ring, 0.010), 0.0045, 330, ramp, 'hair', lambda P: np.full(len(P), 0.30))))
        roots = among(scalp, middle, lambda P: ring.d(P.astype(F32)) < 0.002, 66, seed)
        laid.append((name, locks(scalp.fat(0.0016), roots, lambda P: unit(unit(P - CROWN) + np.array([0, -0.5, 0.25])), 0.036, 0.0165, 0.0064, 60, ramp, seed, 2, 0.10)))
    # the brows: short hairs in a row, each lying out along it
    line = np.array(curve([(0.0095, 0.1040, 0.0975), (0.028, 0.1110, 0.0965), (0.0505 * wide, 0.1040, 0.0765)], 6))
    rr = np.random.default_rng(seed)
    G = []
    for sg in (-1, 1):
        for k in range(0, 11, 2):
            t = unit(line[k + 1] - line[max(0, k - 1)] + np.array([0, 0.0022 * (1.5 - k * 0.22), 0]))
            n_ = unit([0.55 * k / 11, 0.25, 1.0])
            b = np.cross(n_, t)
            L, w, high = 0.0165 * rr.uniform(0.85, 1.2), 0.0040 * brow * (1.1 - 0.05 * k), (0.0019 + 0.0016 * old) * brow
            c = line[k] + b * 0.0008 * rr.normal() + n_ * 0.0018
            rows = [[c + t * L * u - b * w * q, c + t * L * u + n_ * high * q, c + t * L * u + b * w * q] for u, q in ((0, 0.75), (0.5, 1.0), (1.0, 0.05))]
            G.append(lay(np.array(rows) * [sg, 1, 1], np.array([[0.05, 0.35, 0.05]] * 3) + 0.35 * old, ramp, 'hair', away=(0, 0.1, 0)))
    laid.append((name, together(G)))
    if beard in ('full', 'short'):
        laid += [(name, g) for g in beard_of(beard, wide, jaw, ramp, seed)]
    return laid


def solid(c, r, turn=None):
    """sculpt.ell(), but for the nostrils of heads.human(): cut from below, where from the side one saw through the nose."""
    if r == (0.0034, 0.0042, 0.0052):
        c, r = (c[0], c[1] - 0.0022, c[2] - 0.0020), (0.0030, 0.0028, 0.0045)
    return ell(c, r, turn)


def bridged(pts, radii, flat=None):
    """sculpt.path(), but the nose of heads.human() has its bone behind it: it stood off the face, and from the side one saw
    daylight between them."""
    f = path(pts, radii, flat)
    if tuple(pts[0]) == (0, 0.102, 0.086):
        f = blend(0.006, f, path([(0, 0.100, 0.074), (0, 0.078, 0.083), (0, 0.060, 0.089)], [0.0095, 0.0120, 0.0135]))
    return f


def beard_of(beard, wide, jaw, ramp, seed):
    deep = 0.014 if beard == 'full' else 0.0055
    chin = blend(0.02, ell((0, 0.018, 0.034), (0.051 * wide * jaw + deep * 0.5, 0.040, 0.050 + deep * 0.7)), ell((0, -0.014 - deep * 0.5, 0.062), (0.032 * jaw + deep * 0.5, 0.024 + deep * 0.6, 0.026 + deep * 0.4)), both(path([(0.0645 * wide, 0.075, 0.016), (0.0600 * wide * jaw, 0.048, 0.024), (0.0530 * wide * jaw, 0.022, 0.036)], 0.0105 + deep * 0.3)))
    lip = both(path(curve([(0.002, 0.0405, 0.1010), (0.015, 0.0375, 0.0965), (0.0285, 0.020, 0.0830)], 4), along([0.0040, 0.0060, 0.0050], 9)))
    full = carve(blend(0.010, chin, lip), ell((0, 0.075, 0.095), (0.047, 0.032, 0.05)), 0.010)      # the cheeks and the nose stand clear
    full = blend(0.004, carve(full, ell((0, 0.0245, 0.102), (0.0215, 0.0085, 0.022)), 0.004), lip)
    rough = full.shifted(lambda P: 0.0030 * (np.abs(noise(P * np.array([1.0, 0.62, 1.0], dtype=F32), 0.0125, 6)) - 0.35))
    out = [mould(rough, 0.0036, 620, ramp, 'hair', lambda P: np.clip(0.28 + 0.4 * noise(P, 0.014, 7), 0, 1))]
    clear = blend(0.004, ell((0, 0.030, 0.105), (0.036, 0.022, 0.030)), ell((0, 0.075, 0.095), (0.049, 0.036, 0.05)))
    roots = among(full, (0, 0.022, 0.030), lambda P: (clear.d(P.astype(F32)) > 0.002) & (P[:, 2] > 0.004) & (P[:, 1] < 0.078), 60 if beard == 'full' else 46, seed + 3)
    flow = lambda P: unit(np.stack([-0.35 * P[:, 0] / 0.05, np.full(len(P), -1.0), 0.25 + 0 * P[:, 0]], 1))          # noqa: E731
    long, w, high, turn_ = (0.034, 0.0170, 0.0075, 85) if beard == 'full' else (0.0220, 0.0125, 0.0032, 50)
    out.append(locks(full, roots, flow, long, w, high, turn_, ramp, seed + 5, 2))
    line = np.array(curve([(0.003, 0.0420, 0.1055), (0.016, 0.0395, 0.1010), (0.0300, 0.0250, 0.0870)], 10))
    rows = []
    for sg in (-1, 1):                                                    # the moustache: from under the nose out and down
        for k in range(4):
            i = int((0.1 + 0.23 * k) * 12)
            a, m, b = line[i], line[min(20, i + 4)], line[min(20, i + 8)] + [0.002, -0.004, 0.0]
            rows.append(lay(np.array([[c + [0, 0.0050 * u, -0.0012], c + [0.0006, 0, 0.0032 * u], c + [0, -0.0050 * u, -0.0012]] for c, u in ((a, 0.7), (m, 1.0), (b, 0.05))]) * [sg, 1, 1], np.array([[0.2, 0.6, 0.2]] * 3) + 0.03 * k, ramp, 'hair', away=(0, 0.03, 0.02)))
    return [*out, together(rows)]


# -- hands and arms

# Each kind's forelimb: the forearm's radii at the elbow, a third down and at the wrist; how thick its toes are and how long, against a man's; where its paw is on
# the coat's ramp, if it wears a stocking.
LIMBS = {'mouse': (0.0270, 0.0265, 0.0180, 1.12, 0.62, None), 'cat': (0.0305, 0.0310, 0.0215, 1.42, 0.50, 1.45), 'fox': (0.0315, 0.0305, 0.0205, 1.30, 0.56, 0.16), 'raccoon': (0.0325, 0.0330, 0.0225, 1.12, 0.70, 0.25),
         'badger': (0.0375, 0.0405, 0.0300, 1.52, 0.50, None), 'boar': (0.0385, 0.0415, 0.0285, 1.50, 0.48, 0.30), 'goat': (0.0310, 0.0300, 0.0210, 1.40, 0.48, 0.30), 'web': (0.0300, 0.0290, 0.0190, 0.98, 0.94, None), 'wing': (0.0300, 0.0270, 0.0200, 1.0, 0.95, None)}
PLAIN = (0.0335, 0.0340, 0.0245, 1.45, 0.52, None)


def hand_parts(shape, paw=False, limb=PLAIN):
    """The left hand off its wrist: the palm with the roots of its fingers (a Field), and each finger and the thumb as points and
    radii: a ring either side of every joint, the joint a little thicker than the bone."""
    bends, thumb = P_.HAND[shape]
    fat, long = (limb[3], max(limb[4], 0.62 if shape == 'pinch' else 0)) if paw else (0.95, 1.0)                      # a paw's toes are short and round, all of them nearly as thick at the end
    palm = blend(0.016, path([(0, 0.010, 0), (0, -0.020, 0.002)], [0.0275, 0.0270], ((1, 0, 0), 0.78)), ell((-0.001, -0.052, 0.002), (0.0145 * fat, 0.045, 0.0385)), ell((-0.008, -0.036, 0.022), (0.0135, 0.026, 0.017)), ell((-0.006, -0.050, -0.022), (0.0125, 0.030, 0.013)))
    roots = [(0.0290, -0.084), (0.0100, -0.090), (-0.0090, -0.087), (-0.0265, -0.078)]
    bones = [(0.040, 0.025, 0.020), (0.045, 0.028, 0.021), (0.041, 0.026, 0.020), (0.032, 0.020, 0.017)]
    bars, closed = [], shape in ('grip', 'fist')
    for (z, y), ls, r, bend in zip(roots, bones, (0.0086, 0.0090, 0.0085, 0.0074), bends):
        q, a = np.array([-0.001, y + 0.014, z]), 0.0
        pts, rad = [q], [r * fat * 1.10]
        for k, (d, b) in enumerate(zip(ls, bend)):
            a += b * tkit.RAD
            step = np.array([-math.sin(a), -math.cos(a), (0.0 if closed else 0.05) * z / 0.03 * (0.3 if k else 0.6)]) * (d * long + (0.014 if k == 0 else 0))
            if k < 2:
                pts += [q + step * 0.5, q + step * 0.98]
                rad += [r * fat * (1.02, 0.93)[k], r * fat * (1.08, 1.00)[k]]
            else:
                pts += [q + step * 0.55, q + step]
                rad += [r * fat * (1.0 if paw else 0.88), r * fat * (0.84 if paw else 0.60)]
            q = q + step
        palm = blend(0.0045 if not paw else 0.0100, palm, path([(-0.001, y + 0.020, z), pts[1 if not paw else 2]], [r * fat * (1.12 if not paw else 1.24), r * fat * (0.94 if not paw else 1.16)]))      # a paw's toes are one with it to their first joint
        bars.append((pts, rad))
    a, b, c = [np.array(v) for v in ((-0.004, -0.018, 0.024), *thumb)]
    if paw and shape != 'pinch':                                          # its first toe, short and close
        b, c = a + (b - a) * 0.86, a + (b - a) * 0.86 + (c - b) * 0.55
    palm = blend(0.012, palm, path([a, a + (b - a) * 0.8], [0.0150, 0.0112 * fat]))
    if paw:                                                               # the pad
        palm = blend(0.010, palm, ell((-0.012, -0.056, 0.004), (0.0125, 0.027, 0.029)), path([(0, 0.030, 0.0), (0, 0.004, 0.001)], [limb[2] * 1.06, limb[2] * 1.18]))      # and the wrist, or it gaped where it is bent
    else:                                                                 # the web from the thumb to the first finger
        palm = blend(0.010, palm, path([a + (b - a) * 0.62, (-0.003, -0.060, 0.030)], [0.0068, 0.0060]))
    bars.append(([a + (b - a) * 0.55, b, b + (c - b) * 0.6, c], [0.0122 * fat, 0.0114 * fat, 0.0104 * fat, 0.0076 * fat]))
    return palm, bars


def nail(q, w, r):
    """A finger's nail: a small curved plate on the back of its last bone, w the way that points."""
    back = unit(np.array([-w[1], w[0], 0.0]))
    side = np.cross(w, back)
    rows = [[q + w * t + back * (r * up * math.cos(a)) + side * r * wide * math.sin(a) for a in (-1.05, -0.4, 0.4, 1.05)] for t, up, wide in ((-0.0085, 0.96, 0.86), (-0.0035, 1.02, 0.92), (0.0022, 0.98, 0.84), (0.0042, 0.84, 0.62))]
    return np.array(rows), back


def forelimb(a, b, radii, shade, flesh, finish, seed=0, close=False):
    """A beast's arm from a to b (the left one, at rest), no man's muscles on it: its coat lies down it, longer along the outer edge, where it stands off in steps, and pale
    inside. shade(t, P): its place on the ramp at t of the way."""
    way = unit(b - a)
    front = unit(np.array([0.0, 0.0, 1.0]) - way * way[2])
    out = np.cross(front, way)
    out = out if out[0] > 0 else -out
    long = float(np.linalg.norm(b - a))
    plain = close or finish != 'fur'                                       # scales have no steps
    ts = [-0.06, 0.0, 0.45, 0.80, 1.0, 1.06] if close else [-0.10, -0.02, 0.18, 0.36, 0.68, 1.0] if plain else [-0.10, -0.02, 0.18, 0.44, 0.45, 0.74, 0.75, 1.0]
    tips = () if plain else (3, 5)
    th = np.arange(8) * TAU / 8
    c, s_ = np.cos(th), np.sin(th)
    G, K = [], []
    for n, t in enumerate(ts):
        r = float(np.interp(t, (0, 0.33, 1.0), radii)) * (0.55 if n == 0 or (close and n == len(ts) - 1) else 1.0)
        step = 0.07 if n in tips else 0.0                                 # the tips of one row over the roots of the next, along the outer edge alone
        ring = r * (1 + step * np.clip(-s_, 0, 1) ** 2)
        P = a + way * long * t + np.outer(c * ring, out) + np.outer(s_ * ring * 1.04, front)
        G.append(P)
        K.append(np.clip(shade(t, P) + 0.42 * np.clip(-c, 0, 1) - (0.08 if n - 1 in tips else 0.0) * np.clip(-s_, 0, 1), 0, 3))
    return lay(G, K, flesh, finish, wrap=True)


def feather(q, back, across, long, wide, place, flesh, barred=0.0):
    """A flight feather along points q, drawn on past the last of them to long: a round vane with its shaft raised on the back of it."""
    q = np.asarray(q, dtype=float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    way = unit(q[-1] - q[-2])
    G, K = [], []
    for n, (t, w) in enumerate(((0.0, 0.42), (0.28, 0.90), (0.62, 1.0), (0.88, 0.72), (1.0, 0.12))):
        u = t * long
        at = np.array([np.interp(u, d, q[:, k]) for k in range(3)]) + way * max(0.0, u - d[-1])
        G.append([at - across * wide * w, at + back * 0.0032 * (1.2 - t), at + across * wide * w, at - back * 0.0012])
        k = place - barred * (n % 2) + (0.45 if n == 4 else 0.0)
        K.append([k - 0.25, k + 0.40, k - 0.10, k - 0.45])
    return lay(G, np.clip(K, 0, 3), flesh, 'fur', wrap=True)


def wing_hand(p, side, hands, flesh, material, tint, M, S):
    """A bird's hand: a feather for each finger, bent as the finger is, so that it holds what a hand holds; the short one of the thumb; and behind them the first flight
    feathers of the wing, folded back along the outer edge."""
    palm, bars = hand_parts(hands[side], True, LIMBS['wing'])
    back, barred = np.array([1.0, 0.0, 0.0]), 0.55 if tint > 0.71 else 0.0
    for i, (pts, _) in enumerate(bars):
        q = through(M, pts)
        along = unit(q[-1] - q[0])
        up = unit(back - along * (back @ along)) if abs(along[0]) < 0.94 else unit(np.array([0.0, 1.0, 0.0]) - along * along[1])
        reach = float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())
        p.rest('hand.' + side, material, feather(q, up, unit(np.cross(along, up)), reach * (1.35 if i < 4 else 1.10), 0.0125 if i < 4 else 0.0100, tint + 0.10 * i, flesh, barred).xf(S))
    for i in range(4):
        root = np.array([0.004 + 0.0022 * i, -0.004 + 0.016 * i, -0.0225 - 0.003 * i])
        way = unit(np.array([0.05, -1.0, -0.30 - 0.20 * i]))
        q = through(M, [root, root + way * 0.05, root + way * 0.10])
        p.rest('hand.' + side, material, feather(q, back, unit(np.cross(way, back)), 0.150 + 0.010 * i, 0.0150, tint + 0.15 - 0.10 * i, flesh, barred).xf(S))
    return palm


def arms(p, flesh, finish, material, hands, girth=1.0, tint=1.0, bare=True, paw=False):
    """The arm with its muscle, the wrist's two bones, the back of the hand with its cords and knuckles, fingers round at every joint, and nails; or
    a beast's, slim, that goes over into a paw with its claws (paw: True, 'web' for a frog's long fingers, 'wing' for a bird)."""
    much = P_.RICH / LEVEL()                                              # triangles as they are asked for here are what is made
    sides = 7 if P_.RICH > 0.8 else 6
    limb = LIMBS.get(paw if isinstance(paw, str) else heads.kind_of(flesh), PLAIN)
    sock = limb[5]
    for side in 'LR':
        flip = (lambda f: f) if side == 'L' else mirrored
        S = np.diag([1.0 if side == 'L' else -1.0, 1.0, 1.0, 1.0])
        sh, el, wr = [np.array([abs(v[0]), v[1], v[2]]) for v in (p.j('upperarm.' + side), p.j('forearm.' + side), p.j('hand.' + side))]
        g = girth
        size = 1.0 + 0.10 * (g - 1.0)
        M = np.diag([size, size, size, 1.0])
        M[:3, 3] = wr
        if paw:
            thick = 1.0 + 0.45 * (g - 1.0)

            def coat(t, P):                                               # darker toward the paw where the kind has a stocking
                k = tint + 0.20 * noise(np.asarray(P, dtype=F32), 0.022, 2)
                return k if sock is None else k + (sock - tint) * np.clip((t - 0.30) / 0.45, 0, 1)
            if bare:
                p.rest('upperarm.' + side, material, forelimb(sh + (el - sh) * 0.34, el, [v * thick for v in (limb[0] * 1.16, limb[0] * 1.12, limb[0])], lambda t, P: coat(0.0, P), flesh, finish, close=True).xf(S))
            p.rest('forearm.' + side, material, forelimb(el, wr, [v * thick for v in limb[:3]], coat, flesh, finish).xf(S))
            if paw == 'wing':
                palm = wing_hand(p, side, hands, flesh, material, tint, M, S).through(M)
                bars = []
            else:
                palm, bars = hand_parts(hands[side], paw, limb)
                palm = palm.through(M)
        else:
            k = lambda P: np.clip(tint + 0.18 * noise(P, 0.05, 2), 0, 2)                                            # noqa: E731
            up = blend(0.03, path([sh + (el - sh) * 0.34, sh + (el - sh) * 0.55, el], [0.040 * g, 0.045 * g, 0.0350 * g]), ell(sh + (el - sh) * 0.58 + [0, 0, 0.012], (0.036 * g, 0.066, 0.042 * g)))
            fore = blend(0.02, path([el, el + (wr - el) * 0.28, el + (wr - el) * 0.75, wr], [0.0380 * g, 0.0410 * g, 0.0300 * g, 0.0250 * g]), ell(el + (wr - el) * 0.24 + [0.010, 0, 0.006], (0.034 * g, 0.066, 0.041 * g)), ell(el + (wr - el) * 0.30 + [-0.010, 0, 0.006], (0.029 * g, 0.062, 0.035 * g)))
            fore = blend(0.008, fore, ell(wr + [0.015, 0.016, -0.018], (0.0085, 0.0110, 0.0085)), ell(wr + [0.006, 0.010, 0.022], (0.0090, 0.0120, 0.0085)))
            palm, bars = hand_parts(hands[side])
            for pts, rad in bars[:4]:                                     # a cord over the back of the hand to each knuckle, and the knuckle
                q = np.array(pts[0]) + [0.0, 0.004, 0.0]
                palm = blend(0.0060, palm, path([(0.0085, -0.018, q[2] * 0.42), (0.0135, (q[1] - 0.018) / 2, q[2] * 0.75), q + [0.0070, 0.0, 0.0]], [0.0028, 0.0030, 0.0040]))
                palm = blend(0.0050, palm, ell(q + [0.0068, -0.0060, 0.0], (0.0076, 0.0088, 0.0074)))
            wrist = path([(0, 0.016, 0), (0, -0.012, 0.001)], [0.0268 * g / size, 0.0262 * g / size])      # over the forearm's end, however thick the arm
            palm = blend(0.012, palm, wrist).through(M)
            whole = blend(0.03, up, fore, palm)                           # what the skin is shaded by: one arm, not its parts
            if bare:
                p.rest('upperarm.' + side, material, mould(flip(up), 0.007, 120 * much, flesh, finish, k, light=flip(whole)))
            p.rest('forearm.' + side, material, mould(flip(fore), 0.0055, 230 * much, flesh, finish, k, light=flip(whole), eps=0.004))
        roots = [through(M, pts[:1])[0] for pts, _ in bars[:4]]
        at = sock if paw and sock is not None else tint

        def warm(P):                                                      # knuckles and finger ends carry more blood; between two fingers it is dark
            Q = np.abs(P) * [1, 0, 0] + P * [0, 1, 1]
            k = at + (0.10 if paw else 0.18) * np.clip((-P[:, 1] + wr[1] - 0.075) / 0.05, 0, 1) + 0.12 * noise(P, 0.012, 3)
            if not paw:
                for r in roots:
                    k = k + 0.55 * np.exp(-(np.linalg.norm(Q - r - [0.012, -0.002, 0.0], axis=1) / 0.0085) ** 2)
                for a, b in zip(roots[:-1], roots[1:]):
                    k = k - 0.75 * np.exp(-(np.linalg.norm((Q - (a + b) / 2 - [0.0, -0.014, 0.0]) / [1.6, 1.8, 0.55], axis=1) / 0.0075) ** 2)
            return np.clip(k, 0, 3 if paw else 2)
        lit = None if paw else flip(blend(0.012, palm, fore))
        p.rest('hand.' + side, material, mould(flip(palm), 0.0026, (370 if not paw else 200) * much, flesh, finish, warm, light=lit, eps=0.0022))
        for i, (pts, rad) in enumerate(bars):
            q, r = through(M, pts), np.array(rad) * size
            if not paw:                                                   # thicker at each joint, waisted between, its end round
                r = r * np.array([1.0, 0.95, 1.05, 0.95, 1.03, 0.98, 1.0])[:len(r)]
                q = np.concatenate([q, q[-1:] + unit(q[-1] - q[-2]) * r[-1] * 0.45])
                r = np.append(r * np.append(np.ones(len(r) - 1), 1.22), r[-1] * 0.80)
            elif paw == 'web':                                            # a frog's end in a disc
                r[-1] *= 1.55
            joint = np.array([n in (2, 4) for n in range(len(q))])
            spot = np.clip(at + (0.10 if paw else 0.10 + 0.42 * joint + 0.20 * (np.arange(len(q)) >= len(q) - 2)) + 0 * joint, 0, 3 if paw else 2)
            p.rest('hand.' + side, material, bar(q, r, sides if not paw else 5, spot, flesh, finish).xf(S))
            if paw and paw != 'web':                                      # a claw on each
                w, r1 = unit(q[-1] - q[-2]), rad[-1]
                p.rest('hand.' + side, 'stone-horn', bar([q[-1], q[-1] + w * 0.014 + [0, -0.004, 0]], [r1 * 0.62, r1 * 0.05], 3, 0.5, [('#4a4048', '#3a3040'), ('#cfc2b0', '#a89a9e')], 'plain').xf(S))
            elif not paw and i < 4:
                rows, back = nail(q[-2], unit(q[-2] - q[-3]), float(r[-2]) * 1.04)
                p.rest('hand.' + side, material, lay(rows, np.array([[1.25] * 4, [1.45] * 4, [1.35] * 4, [0.75] * 4]), flesh, 'nail' if finish == 'skin' else finish, away=q[-2] - back).xf(S))


def LEVEL():
    import sculpt
    return sculpt.LEVEL


# -- cloth

def pipes(P, size, deep, seed=0, way=(1.0, 0.18, 1.0)):
    """people.creases() the other way out: round folds with a narrow hollow between them, as heavy wool hangs."""
    q = P * np.array(way, dtype=F32)
    bend = 0.35 * size * noise(P, size * 3.1, seed + 5)[:, None]
    a = np.abs(noise((q + bend).astype(F32), size * 1.05, seed))
    b = noise((q - bend).astype(F32), size * 2.3, seed + 9)
    return 1.35 * deep * (1.75 * np.minimum(a, 0.62) ** 0.62 - 0.92 + 0.35 * b)


def tunic_top(p, cloth, trunk, stripes=False, **k):
    """people.tunic_top() with triangles enough that the band at its neck has an edge. The clavi are left out: too narrow for its triangles, they
    came out in shards."""
    toga = p.rig.name in ('watcher-d', 'client-d')                        # under a toga it lies close, or its folds come through
    wide, deep = (1.4, 0.8) if seated(p) else (1.0, 0.45 if toga else 1.0)
    was, P_.mould, P_.creases = P_.mould, lambda f, step, tris, *a, **q: worked(mould(f, step, tris * 1.15, *a, **q)), lambda P, size, d, *a: pipes(P, size * wide, d * deep, *a)
    try:
        WAS['tunic_top'](p, cloth, trunk, **k)
    finally:
        P_.mould, P_.creases = was, pipes


def worked(g):
    """Sculpted cloth with its shading nearer the faces it has (a normal turned from the eye takes the whole of the rim light), and its
    hollows darker."""
    T = g.L.reshape(-1, 3)
    A = g.V[T]
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    N = np.zeros_like(g.V)
    for k in range(3):
        np.add.at(N, T[:, k], face)
    face = np.repeat(unit(face), 3, axis=0)
    N = unit(0.4 * g.N + 0.6 * unit(N)[g.L])
    N = unit(N + face * np.clip(0.50 - (N * face).sum(axis=1), 0, 1)[:, None])
    K = np.where(g.K <= 1.0, np.clip((g.K - 0.72) * 1.45 + 0.68, 0, 1), g.K)
    return Skin(g.V, T, N, K, g.ramp, g.finish)


def one_piece(g):
    """A Skin without the crumbs a carving left beside it."""
    T = g.L.reshape(-1, 3)
    of = np.arange(len(g.V))
    while True:
        low = of[T].min(axis=1)
        new = of.copy()
        for k in range(3):
            np.minimum.at(new, T[:, k], low)
        if (new == of).all():
            break
        of = new
    names, count = np.unique(of[T[:, 0]], return_counts=True)
    keep = np.isin(of[T[:, 0]], names[count >= 24])
    return Skin(g.V, T[keep], g.N.reshape(-1, 3, 3)[keep].reshape(-1, 3), g.K.reshape(-1, 3)[keep].ravel(), g.ramp, g.finish)


def lap(p, *a, **k):
    """people.lap() with triangles enough for its folds."""
    was, P_.mould, P_.creases = P_.mould, lambda f, step, tris, *b, **q: worked(one_piece(mould(f, step, tris * 1.25, *b, **q))), lambda P, size, d, *c: pipes(P, size * 1.6, d * 0.80, *c)
    try:
        WAS['lap'](p, *a, **k)
    finally:
        P_.mould, P_.creases = was, pipes


def drape(p, cloth, trunk, **k):
    """people.drape(), lighter, and a rolled fold along its upper edge from the hip over the back to the shoulder, where it met the
    tunic in teeth."""
    was, P_.mould = P_.mould, lambda *b, **q: worked(mould(*b, **q))
    try:
        WAS['drape'](p, cloth, trunk, tris=4600, **k)
    finally:
        P_.mould = was
    b, T = p.b, frame(p, 'spine')
    x = np.linspace(-0.150, 0.085, 8)
    line = [(-0.150 * b, 1.055, 0.075), (-0.176 * b, 1.075, 0.020), *[(v * b, 1.092 + (v * b + 0.19) * 1.24, -0.075 - 0.05 * math.sin((v + 0.150) / 0.235 * math.pi)) for v in x], (0.130 * b, 1.462, -0.030)]
    q, out = onto(trunk, through(T, line), 0.036 * p.s)
    q = np.array(curve(q, 2))
    p.hang('spine', mat(cloth), bar(q, [0.014 * p.s] + [0.0215 * p.s * (1 + 0.10 * math.sin(i * 1.7)) for i in range(len(q) - 2)] + [0.014 * p.s], 7, 0.66 + 0.16 * np.sin(np.arange(len(q)) * 1.9), CLOTH[cloth], 'weave'))


def tail(p, kind, ramp, material):
    """people.tail(); the badger's, which lay flush with his tunic like a patch, stands out from under it as a brush."""
    if kind == 'mouse':                                                   # hidden to the hem, then out from under it; it goes with the hips, so it cannot swing through the cloth
        low = p.rig.name in ('watcher-n', 'mouse-laundress')
        q = np.array(curve([(0, 0.32, -0.150), (0.010, 0.100, -0.235), (0.045, 0.045, -0.370), (0.170, 0.040, -0.480), (0.320, 0.100, -0.470), (0.385, 0.250, -0.410)] if low else [(0, 0.64, -0.130), (0.010, 0.455, -0.205), (0.035, 0.375, -0.330), (0.130, 0.320, -0.460), (0.270, 0.340, -0.500), (0.370, 0.460, -0.460)], 4))
        if p.rig.name == 'mouse-laundress':                               # out from under a hem at her ankles, and down behind the crates she stands on
            q = np.array(curve([(0, 0.30, -0.150), (0.010, 0.120, -0.225), (0.030, 0.040, -0.330), (0.060, -0.120, -0.390), (0.090, -0.330, -0.370), (0.160, -0.470, -0.400), (0.250, -0.450, -0.440)], 5))
        p.rest('pelvis', 'stone-skin', bar(q, np.interp(np.linspace(0, 1, len(q)), (0, 0.3, 1), (0.021, 0.0165, 0.0035)), 8, 0.75, heads.PINK, 'skin'))
        return None
    if kind in ('cat', 'boar'):                                  # one smooth line, ringed closely where it turns, thickest at its root
        a, b = [np.array(p.rig.bones[n][1]) / p.s for n in ('tail', 'tail2')]
        turns_ = {'cat': ((0.03, -0.22, -0.12), (0.12, -0.36, -0.24), (0.26, -0.30, -0.30), (0.30, -0.14, -0.28)), 'boar': ((0.01, -0.12, -0.02), (0.0, -0.22, 0.0))}[kind]
        n = 5 if kind != 'boar' else 4
        q = np.array(curve([a + [0, 0, 0.05], (a + b) / 2 + [0, 0.03, 0.0], b, *[b + v for v in turns_]], n))
        u = np.linspace(0, 1, len(q))
        r = np.interp(u, *{'cat': ((0, 0.85, 1), (0.034, 0.026, 0.015)), 'boar': ((0, 0.75, 0.88, 1), (0.024, 0.012, 0.024, 0.010))}[kind])
        k = {'cat': 0.95 - 0.6 * (np.arange(len(q)) % 3 == 0), 'boar': 0.6 - 0.4 * (u > 0.8)}[kind]
        for bone, part in (('tail', slice(0, 2 * n + 1)), ('tail2', slice(2 * n, None))):
            p.rest(bone, material, bar(q[part], r[part], 8, k[part], ramp, 'fur'))
        return None
    # a brush: the badger's short, the fox's and the raccoon's long, each a core with its guard hairs laid along it
    a, b = [np.array(p.rig.bones[n][1]) / p.s for n in ('tail', 'tail2')]
    root = a + [0, 0, 0.05]
    if kind == 'badger':
        parts = [('tail', curve([(0, 0.90, -0.13), (0, 0.83, -0.265), (0.012, 0.73, -0.335), (0.026, 0.60, -0.345)], 4), (0.030, 0.040, 0.038, 0.010), 64, 0.062)]
    else:
        parts = [('tail', curve([root, (root + b) / 2 + [0, 0.0, -0.02], b], 4), (0.034, 0.046, 0.058), 40, 0.070), ('tail2', curve([b, b + [0.02, -0.20, -0.14], b + [0.06, -0.40, -0.20], b + [0.12, -0.56, -0.16]], 5), (0.058, 0.074, 0.054, 0.012), 96, 0.085)]
    end = np.array(parts[-1][1][-1])

    def paint(P):
        far = np.linalg.norm(P - root.astype(F32), axis=1)
        if kind == 'raccoon':
            k = 1.7 - 1.7 * heads.ease(-0.15, 0.25, np.sin(far * 62))
        elif kind == 'fox':
            k = 0.95 + 1.6 * heads.ease(0.17, 0.10, np.linalg.norm(P - end.astype(F32), axis=1))
        else:
            k = 1.3 + 0.9 * heads.ease(0.72, 0.62, P[:, 1])
        return np.clip(k + 0.15 * noise(P, 0.02, 1), 0, len(ramp) - 1)
    for bone, line, r, n, long in parts:
        line = np.array(line)
        f = path(line, np.interp(np.linspace(0, len(r) - 1, len(line)), range(len(r)), r).tolist())
        g = mould(f, 0.0080, 260 if bone == 'tail' else 420, ramp, 'fur', lambda P: paint(P) - 0.5)
        way = unit(np.gradient(line, axis=0))
        at = lambda P, line=line: np.argmin(((np.asarray(P, dtype=float)[:, None] - line[None]) ** 2).sum(axis=2), axis=1)      # noqa: E731
        p.rest(bone, material, g)
        p.rest(bone, material, heads.pelt(g, f, int(n * (0.4 + 0.6 * P_.RICH)), lambda P, long=long: np.full(len(P), long), lambda P, way=way, at=at: way[at(P)], paint, ramp, 'fur', 7, 0.26, 0.05, 0.16, 0.10))


def hem_band(rows, n=1):
    return [(rows - 1 - n, rows - 1, 2.0)]


def fall(p, belt_y, hem, flare):
    """The cloth of a skirt before its folds: from the belt out over the hips; and the same with the thighs in it."""
    s, b = p.s, p.b
    y0, y1 = hem * s, belt_y * s
    ax0, az0 = 0.150 * b * s, 0.118 * b * s
    grow = (0.045 + 0.10 * (belt_y - hem)) * flare * s

    def d(P):
        t = np.clip((y1 - P[:, 1]) / (y1 - y0), 0, 1)
        hip = np.clip(t * (belt_y - hem) / 0.12, 0, 1)
        ax, az = ax0 + 0.022 * s * hip + grow * t, az0 + 0.022 * s * hip + grow * t * 0.9
        return (np.sqrt((P[:, 0] / ax) ** 2 + (P[:, 2] / az) ** 2) - 1) * np.minimum(ax, az) * 0.8
    m = ax0 + grow + 0.12 * s
    cone = Field(d, [-m, y0 - 0.03, -m], [m, y1 + 0.03, m])
    knees = blend(0.0, *[path([p.at('thigh.' + side), p.at('shin.' + side), p.at('shin.' + side, 0, -0.10, 0)], 0.078 * s * b ** 0.5) for side in 'LR'])
    return cone, Field(blend(0.06 * s, cone, knees).d, cone.lo, cone.hi)


def flutes(n, seed):
    """Folds round a figure, uneven: the angles of 4 columns a fold (crest, flank, hollow, flank), and how proud each is."""
    fine = np.linspace(-math.pi, math.pi, 4001)
    c = n * fine / TAU + 0.16 * np.sin(2 * fine + seed) + 0.13 * np.sin(3 * fine + 1.9 * seed)
    k = np.arange(n * 4) / 4.0
    return np.interp(c[0] + k, c, fine), np.cos(TAU * k)


def skirt(p, cloth, hem, trunk, belt_y=1.05, flare=1.0, folds=0.028, stripes=False, tris=1300, border=0.021):
    """Standing: from the belt to the hem, in folds that open as they fall, tight where a thigh presses."""
    s = p.s
    long = belt_y - hem > 0.7
    seed = tkit.h(p.rig.name) / 10.0
    cone, base = fall(p, belt_y, hem, flare)
    a, wave = flutes(11 if long else 10, seed)
    ts = [0.0, 0.07, 0.22, 0.45, 0.72] if long else [0.0, 0.10, 0.34, 0.66]
    ts = ts + [1.0 - border / (belt_y - hem), 1.0]
    size = 0.72 + 0.42 * np.sin(2.3 * a + seed) * np.cos(1.1 * a)
    G, K = [], []
    for t in ts:
        b = a + (0.05 * np.sin(3 * a + seed) + 0.05) * t * t
        way = np.stack([np.sin(b), 0 * b, np.cos(b)], 1)
        y = (belt_y + (hem - belt_y) * t) * s + (0.010 * np.sin(2 * a + seed) - 0.004 * wave) * s * t ** 3
        mid = np.stack([0 * a, y, 0 * a], 1)
        r, r0 = inward(base, mid, way, 0.62 * s * p.b), inward(cone, mid, way, 0.62 * s * p.b)
        tight = 1.0 - 0.62 * np.clip((r - r0) / (0.030 * s), 0, 1)
        deep = folds * s * (0.13 + 0.92 * t ** 0.8) * size * tight
        G.append(mid + way * (r + deep * np.where(wave < 0, 1.25 * wave, wave))[:, None])
        K.append(np.clip(0.60 + 0.42 * wave * (0.40 + 0.60 * t ** 0.5) + 0.10 * np.sin(1.7 * a + 5 * t + seed) - 0.16 * np.clip((t - 0.8) / 0.2, 0, 1), 0, 1))
    p.hang('pelvis', mat(cloth), lay(G, K, CLOTH[cloth], 'weave', wrap=True, thick=0.0060 * s, inner=1, bands=hem_band(len(ts)) if border else ()))


def sleeve(p, side, cloth, end=0.66, wide=1.0, border=True, tris=430):
    """Wide cloth over the arm: close along the top of it, hanging in folds beneath, open at its end."""
    s = p.s
    a, e, w = p.at('upperarm.' + side), p.at('forearm.' + side), p.at('hand.' + side)
    g = 1.0 + (wide - 1.0) * 2.0                                          # wide follows the girth of the arm
    spans = [('upperarm.', a, a + (e - a) * end, 0.056 * g, 0.052 * g, 0.024, True)] if end <= 1 else [('upperarm.', a, e, 0.056 * g, 0.051 * g, 0.016, False), ('forearm.', e, e + (w - e) * (end - 1), 0.056 * g, 0.055 * g, 0.042, True)]
    seed = tkit.h(p.rig.name + side) / 9.0
    for bone, q0, q1, r0, r1, hang, last in spans:
        way = unit(q1 - q0)
        long = float(np.linalg.norm(q1 - q0))
        down = np.array([0.0, -1.0, 0.0]) + way * way[1]
        lies = min(1.0, float(np.linalg.norm(down)) * 1.3)                # how level the arm is: how much hangs from it
        down = unit(down) if lies > 0.16 else unit(np.cross(way, [1.0, 0, 0]))
        b = np.cross(way, down)
        n, m = (6, 24) if last and end <= 1 else (4, 16)
        th = np.arange(m) * TAU / m
        dirs = np.outer(np.cos(th), down) + np.outer(np.sin(th), b)
        under = (0.5 + 0.5 * np.cos(th)) ** 1.4 * lies + 0.30 * (1 - lies)
        wave = np.cos(n * th + seed + 0.9 * np.sin(2 * th + seed))
        G, K = [], []
        rows = [(-0.050, 0.05), (-0.030, 0.72), (0.08, 0.93), (0.45, 1.0)] + ([] if end <= 1 else [(0.70, 1.0)] if last else [(0.66, 1.0), (0.84, 1.0)]) + ([(1.0 - 0.017 * s / long, 1.0), (1.0, 1.0)] if last else [(1.0, 1.0), (1.09, 0.80), (1.15, 0.10)])
        for t, f in rows:
            u = min(1.0, max(0.0, t))
            at = q0 + way * (t * s if t < 0 else t * long if t <= 1 else long + (t - 1) * 0.36 * s)
            deep = (0.0035 + (0.0105 if end <= 1 else 0.0200) * u) * ((0.45 if end <= 1 else 0.85) + 0.75 * under)
            crease = np.sin(t * 17 + 2 * np.sin(th + seed))
            bent = np.zeros(m)                                            # the inside of the elbow: pushed into cross folds, and dark
            if end > 1:
                near = math.exp(-((float(np.linalg.norm(at - e)) / (0.085 * s)) ** 2))
                bent = near * np.clip(dirs @ unit(unit(a - e) + unit(w - e)), 0, 1)
                crease = crease * (1 + 2.2 * near)
            r = (r0 + (r1 - r0) * u) * f + min(1, f) * (hang * u ** 1.1 * under + 0.004 + deep * wave + 0.0035 * crease * (under if end <= 1 else 0.6 + under))
            G.append(at + dirs * (r * s)[:, None] + (way * (0.010 * s * u * np.sin(th * 2 + seed))[:, None] if last else 0))
            K.append(np.clip((0.66 if end <= 1 else 0.60) + (0.30 if end <= 1 else 0.40) * wave * (0.3 + 0.7 * u) + 0.10 * crease - 0.75 * bent, 0, 1))
        p.hang(bone + side, mat(cloth), lay(G, K, CLOTH[cloth], 'weave', wrap=True, thick=0.0050 * s, inner=1 if last else 0, bands=hem_band(len(rows)) if border and last else ()))


BRONZE = [('#4a3216', '#3c2c22'), ('#b08440', '#94703e'), ('#e2c07c', '#c8a468')]
LEATHER = CLOTH['leather']


def seated(p):
    return p.pose.get('thigh.L', (0, 0, 0))[0] < -45


def round_waist(p, trunk, y, angles, lift):
    """Spots on the clothed waist at height y, by angle from the front; and the ways out of it."""
    T = frame(p, 'spine')
    mid = through(T, [[0, y, 0]])[0]
    way = unit(np.stack([np.sin(angles), 0 * angles, np.cos(angles)], 1) @ T[:3, :3].T)
    return mid + way * (inward(trunk, mid, way, 0.45 * p.s) + lift * p.s)[:, None], way


def belt(p, trunk, y=1.045, kind='leather', r=0.020, knot=True):
    """A strap with edges: leather with a bronze buckle and its end hanging, or cloth tied in a knot with two ends."""
    s = p.s
    ang = np.arange(18) * TAU / 18
    pts, out = round_waist(p, trunk, y, ang, 0.0235)
    pts[:, 1] += 0.004 * s * np.sin(2 * ang + 1.0)
    ramp, cloth = CLOTH[kind], kind != 'leather'
    p.hang('spine', mat(kind), ribbon(pts, out, 2 * r * s * (1.25 if cloth else 1.0), 0.0042 * s, ramp, 'weave' if cloth else 'hide', 0.85 + 0.25 * np.sin(np.append(ang, 0) * 3), 0.2, loop=True))
    if not knot:
        return
    T = frame(p, 'spine')
    at = lambda *q: through(T, [q])[0]                                                                              # noqa: E731
    z = float(np.linalg.norm(pts[0] - at(0, y, 0))) / s + 0.006
    if cloth:
        p.hang('spine', mat(kind), bar([at(-0.016, y + 0.004, z + 0.004), at(0.004, y + 0.007, z + 0.014), at(0.026, y - 0.003, z + 0.005)], [0.013 * s, 0.018 * s, 0.013 * s], 7, 0.9, ramp, 'weave'))
        ends = [((0.004, y - 0.004, z + 0.008), (-0.026, y - 0.050, z + 0.022), (-0.030, y - 0.135, z + 0.030)), ((0.012, y - 0.004, z + 0.008), (0.034, y - 0.045, z + 0.024), (0.044, y - 0.105, z + 0.030))]
        for q in ends if not seated(p) else [((0.0, y, z + 0.008), (-0.030, y - 0.018, z + 0.024), (-0.046, y - 0.030, z + 0.050))]:
            line = [at(*v) for v in curve(q, 3)]
            p.hang('spine', mat(kind), ribbon(line, [T[:3, 2]] * len(line), np.linspace(0.018, 0.034, len(line)) * s, 0.003 * s, ramp, 'weave', np.linspace(0.6, 1.0, len(line)), 0.3))
        return
    loop = [at(0.024 * math.cos(a), y + 0.025 * math.sin(a), z + 0.003) for a in np.linspace(0, TAU, 11)[:-1]]
    p.hang('spine', 'stone-bronze', ribbon(loop, [T[:3, 2]] * 10, 0.0075 * s, 0.005 * s, BRONZE, 'metal', 1.5, 0.7, loop=True))
    p.hang('spine', 'stone-bronze', bar([at(-0.024, y, z + 0.007), at(0.026, y + 0.001, z + 0.010)], 0.0026 * s, 4, 1.4, BRONZE, 'metal'))
    if not seated(p):
        line = [at(*v) for v in curve([(0.020, y, z + 0.003), (0.044, y - 0.006, z + 0.012), (0.056, y - 0.055, z + 0.024), (0.052, y - 0.150, z + 0.036)], 3)]
        p.hang('spine', mat(kind), ribbon(line, [T[:3, 2]] * len(line), [0.030 * s] * (len(line) - 1) + [0.012 * s], 0.0035 * s, ramp, 'hide', 0.9, 0.25))


def apron(p, cloth, trunk, hem=0.50, tris=900):
    """Leather, from the breast to the knee: a bib, a skirt with a pocket, straps crossed on the back and strings tied over them.
    Each part lies clear of the tunic by the depth of its folds. Sparks have marked it."""
    s, b = p.s, p.b
    ramp, seed = CLOTH[cloth], tkit.h(p.rig.name)
    T = frame(p, 'chest')
    over = lambda y: (0.0165 + 0.0135 * np.clip((1.40 - y) / 0.25, 0.25, 1) + 0.024 * np.exp(-((y - 1.09) / 0.045) ** 2)) * s                                       # noqa: E731

    def worn(G):
        q = np.asarray(G).reshape(-1, 3).astype(F32)
        k = 0.72 + 0.35 * noise(q, 0.055, seed) + 0.15 * noise(q, 0.016, seed + 2)
        return np.clip(np.where(noise(q, 0.030, seed + 7) > 0.52, 0.04, k), 0, 1).reshape(np.asarray(G).shape[:2])
    G = []
    for y, half in ((1.352, 0.080), (1.338, 0.084), (1.25, 0.101), (1.15, 0.126), (1.10, 0.140), (1.055, 0.150)):
        x = np.linspace(-1, 1, 8) * half * b
        mid = through(T, np.stack([x, 0 * x + y, 0 * x - 0.02], 1))
        way = np.broadcast_to(unit(T[:3, 2]), mid.shape)
        G.append(mid + way * (inward(trunk, mid, way, 0.4 * s) + over(y) + (0.007 + 0.012 * np.abs(x / (half * b)) ** 2 * (y < 1.2)) * s + 0.003 * s * np.sin(x * 60 / b + y * 20))[:, None])
    p.hang('chest', mat(cloth), lay(G, worn(G), ramp, 'hide', thick=0.0045 * s, inner=0, away=T[:3, 3] + T[:3, 1] * 1.2, bands=((0, 1, 1.4),)))
    base = fall(p, 1.05, hem, 1.0)[1]
    G, wide = [], 1.12
    for t in (0.0, 0.10, 0.22, 0.42, 0.70, 0.975, 1.0):
        a = np.linspace(-1, 1, 14) * wide * (1.0 - 0.10 * t)
        way = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
        mid = np.stack([0 * a, (1.062 + (hem - 1.050) * t + 0.045 * np.clip(np.abs(a) - 0.85, 0, 1) * t) * s, 0 * a], 1)
        r = inward(base, mid, way, 0.62 * s * b) + (0.028 * (0.13 + 0.92 * t ** 0.8) * 1.12 + 0.012 + 0.014 * (1 - t) ** 2 + 0.009 * t * np.sin(a * 6.5 + seed)) * s
        G.append(mid + way * r[:, None])
    p.hang('pelvis', mat(cloth), lay(G, worn(G), ramp, 'hide', thick=0.0050 * s, inner=2, away=(0, 0.8 * s, 0), bands=((5, 6, 1.35),)))
    # the pocket, and what is kept in it
    G = np.array(G)
    off = lambda q: unit(q * [1, 0, 1])                                                                             # noqa: E731
    patch = [[G[i, j] + off(G[i, j]) * (0.0075 if 0 < k < 3 and 2 < j < 6 else 0.001) * s + np.array([0, 0.004 * s * (k == 0), 0]) for j in range(2, 7)] for k, i in enumerate((2, 2, 3, 3))]
    p.hang('pelvis', mat(cloth), lay(patch, np.full((4, 5), 0.52), ramp, 'hide', away=(0, 0.8 * s, 0), bands=((0, 1, 1.4),)))
    for j, iron, up, lean in ((3, True, 0.060, 0.010), (4, False, 0.085, -0.006), (5, True, 0.045, 0.004)):
        q = G[2, j] + off(G[2, j]) * 0.004 * s
        p.hang('pelvis', 'stone-iron' if iron else 'stone-timber', bar([q - [0, 0.02 * s, 0], q + [lean * s, up * 0.5 * s, 0.003 * s], q + [lean * 1.6 * s, up * s, 0.004 * s]], np.array([0.0048, 0.0052, 0.0058 if iron else 0.0080]) * s, 5, 0.7, P_.IRON if iron else P_.WOOD, 'metal' if iron else 'wood'))
    # over the shoulders and crossed behind, then the strings round the waist, tied in a bow
    for sg, up in ((-1, 0.0), (1, 0.0045)):
        line = np.array(curve([(sg * 0.070 * b, 1.335, 0.13), (sg * 0.082 * b, 1.42, 0.085), (sg * 0.088 * b, 1.485, 0.0), (sg * 0.070 * b, 1.41, -0.095), (0.0, 1.24, -0.130), (-sg * 0.105 * b, 1.036, -0.105)], 3))
        q, out = onto(trunk, through(T, line), 0.0)
        p.hang('chest', mat(cloth), ribbon(q + out * (over(line[:, 1]) + (up - 0.002) * s)[:, None], out, 0.031 * s, 0.0045 * s, ramp, 'hide', 0.62 + 0.2 * np.sin(np.arange(len(q)) * 1.3), 0.15))
    q, out = round_waist(p, trunk, 1.052, np.linspace(wide * 0.94, TAU - wide * 0.94, 11), 0.052)
    p.hang('spine', mat(cloth), ribbon(q, out, 0.020 * s, 0.004 * s, ramp, 'hide', 0.7, 0.2))
    T = frame(p, 'spine')
    side, high, back = unit(T[:3, 0]), unit(T[:3, 1]), unit(out[5])
    for sg in (-1, 1):
        for line in ([(0, 0, 0.004), (sg * 0.035, 0.022, 0.016), (sg * 0.066, 0.004, 0.020), (sg * 0.036, -0.014, 0.014), (0, 0, 0.006)], [(0, 0, 0.004), (sg * 0.020, -0.045, 0.018), (sg * 0.034, -0.125, 0.026)]):
            pts = np.array([q[5] + (side * x + high * y + back * (z + 0.006)) * s for x, y, z in curve(line, 2)])
            p.hang('spine', mat(cloth), ribbon(pts, [back + high * 0.3] * len(pts), 0.013 * s, 0.003 * s, ramp, 'hide', 0.75, 0.2))


def cloak(p, cloth, hem=0.36, tris=2600, hood=True):
    """On the shoulders and down the back in flutes that open as they fall, its hem swinging out, its edges pinned with a chain."""
    s, b = p.s, p.b
    T = frame(p, 'chest')
    ramp = CLOTH[cloth]

    def d(P):
        t = np.clip((1.40 - P[:, 1] / s) / (1.40 - hem), 0, 1)
        ax, az = (0.196 * b + 0.085 * t) * s, (0.128 * b + 0.125 * t) * s
        return (np.sqrt((P[:, 0] / ax) ** 2 + ((P[:, 2] + 0.02 * s) / az) ** 2) - 1) * np.minimum(ax, az) * 0.85
    m = 0.55 * s
    cone = Field(d, [-m, 0, -m], [m, 1.6 * s, m])
    al, el, ar, er = [p.at(n) for n in ('upperarm.L', 'forearm.L', 'upperarm.R', 'forearm.R')]
    j1, j2 = [through(turns(p.rig, p.pose)[n], [p.rig.bones[n][1]])[0] for n in ('tail', 'tail2')]
    brush = path([j1, j2, j2 + np.array([0.02, -0.20, -0.14]) * s, j2 + np.array([0.06, -0.40, -0.18]) * s], np.array([0.060, 0.090, 0.128, 0.140]) * s)
    base = blend(0.07 * s, cone, path([al, al + (el - al) * 0.3], [0.080 * s, 0.066 * s]), path([ar, ar + (er - ar) * 0.42], [0.088 * s, 0.074 * s]))
    base = blend(0.16 * s, base, brush)                                   # it lies over the tail's root
    over = blend(0.04 * s, P_.body(p, 0.0).fat(0.026 * s), path([al, el], 0.080 * s), path([ar, er], 0.080 * s), p.u('neck', path([(0, 1.44, -0.012), (0, 1.56, 0.0)], 0.074)))
    fine = np.linspace(-2.2, 2.2, 3001)
    c = 7 * fine / 4.4 + 0.20 * np.sin(1.7 * fine + 0.8) + 0.12 * np.sin(3.1 * fine + 2.0)
    k = np.arange(int((c[-1] - c[0]) * 4) + 1) / 4.0
    u = np.interp(c[0] + k, c, fine) / 2.2                                # -1 the right edge, 1 the left
    wave = np.cos(TAU * k)
    big = 0.8 + 0.35 * np.sin(5 * u + 1.0)
    G, K = [], []
    for q in (0.0, 0.45, 1.0):                                       # over the shoulders
        a = u * 2.15
        rear = np.maximum(np.cos(a), 0)
        ring = np.stack([np.sin(a) * (0.086 + (0.196 * b - 0.086) * q), 1.468 - (0.095 + 0.03 * rear) * q ** 1.6 - 0.024 * (1 - rear) * (np.cos(a) < 0), -np.cos(a) * (0.082 + (0.125 * b - 0.082) * q) - 0.012], 1)
        P, out = onto(over, through(T, ring), 0.010 * s)
        G.append(P + out * (0.0085 * q * wave * s)[:, None])
        K.append(np.clip(0.62 + 0.22 * wave * q, 0, 1))
    for y in (1.25, 1.12, 0.95, 0.72, 0.50, hem + 0.024, hem):
        t = (1.40 - y) / (1.40 - hem)
        a = u * np.interp(y, [hem, 0.7, 1.02, 1.16, 1.27], [1.50, 1.36, 1.22, 1.36, 2.00]) + 0.10 * t * t + 0.05 * t * np.sin(4 * u + 0.6)
        way = np.stack([np.sin(a), 0 * a, -np.cos(a)], 1)
        mid = np.stack([0 * a, (y + (0.020 * np.sin(3.3 * u + 0.4) + 0.030 * u ** 2 - 0.010 * wave) * t ** 3) * s, 0 * a], 1)
        deep = (0.010 + 0.040 * t ** 0.9) * big
        r, r0 = inward(base, mid, way, 0.85 * s), inward(cone, mid, way, 0.85 * s)
        slack = 1.0 - 0.85 * np.clip((r - r0) / (0.05 * s), 0, 1)           # tight where the tail is under it
        r = r + (0.010 + deep * np.where(wave < 0, 1.15 * wave * slack, wave * (0.5 + 0.5 * slack)) + 0.022 * max(0.0, t - 0.86) / 0.14) * s
        G.append(mid + way * r[:, None] + np.array([0.030, 0, -0.045]) * s * t ** 2.6)
        K.append(np.clip(0.60 + 0.38 * wave * (0.35 + 0.65 * t) - 0.18 * max(0.0, (t - 0.85) / 0.15), 0, 1))
    p.hang('chest', mat(cloth), lay(G, K, ramp, 'weave', thick=0.0075 * s, inner=4, bands=hem_band(len(G))))
    if hood:                                                              # thrown back: a cowl round the nape
        fold = lambda P: np.sin(P[:, 1] * 120 / s - 90 * np.abs(P[:, 0]) / s)                                         # noqa: E731
        cowl = blend(0.03 * s, p.u('chest', path(curve([(-0.112, 1.462, 0.040), (-0.098, 1.492, -0.055), (0, 1.478, -0.128), (0.098, 1.492, -0.055), (0.112, 1.462, 0.040)], 5), along([0.012, 0.026, 0.033, 0.026, 0.012], 21))), p.u('chest', both(path(curve([(0.088, 1.470, -0.085), (0.060, 1.385, -0.140), (0, 1.300, -0.172)], 5), along([0.030, 0.034, 0.026], 11)))))
        p.hang('chest', mat(cloth), mould(cowl.shifted(lambda P: -0.0035 * s * fold(P)), 0.0075 * s, 800, ramp, 'weave', lambda P: np.clip(0.62 + 0.45 * fold(P), 0, 1)))
    left, right = G[1][-1] * 0.5 + G[2][-1] * 0.5, G[1][0] * 0.5 + G[2][0] * 0.5
    line = np.array(curve([right, (left + right) / 2 + T[:3, 2] * 0.045 - np.array([0, 0.040, 0]) * s, left], 6))
    p.hang('chest', 'stone-gold', bar(line, 0.0042 * s, 5, 0.75 + 0.25 * np.cos(np.arange(len(line)) * math.pi), P_.GOLD, 'metal'))
    middle = through(T, [[0, 1.40, 0]])[0]
    for q in (left, right):
        o = unit(q - middle)
        p.hang('chest', 'stone-gold', bar([q - o * 0.004 * s, q + o * 0.003 * s, q + o * 0.009 * s, q + o * 0.013 * s], np.array([0.026, 0.026, 0.017, 0.006]) * s, 9, [0.5, 1.0, 0.5, 1.0], P_.GOLD, 'metal'))


# -- the things of their trades

def purse(p, bone, at, out, size=1.0, ramp=LEATHER):
    """A drawstring purse, its mouth at a spot."""
    k = p.s * size
    ys, rs = [0.012, 0.0, -0.014, -0.040, -0.068, -0.084], [0.020, 0.0105, 0.023, 0.0375, 0.0350, 0.0100]
    p.hang(bone, 'stone-cloth-brown', bar([at + np.array([0.002 * i, y, 0]) * k for i, y in enumerate(ys)], np.array(rs) * k, 8, [0.9, 0.1, 0.5, 0.9, 0.9, 0.5], ramp, 'hide', (out, 0.66)))
    side = unit(np.cross(out, [0, 1.0, 0]))
    p.hang(bone, 'stone-cloth-brown', bar([at + (side * 0.013 * math.cos(a) + out * 0.010 * math.sin(a)) * k for a in np.linspace(0, TAU, 7)], 0.0028 * k, 3, 0.2, LEATHER, 'hide'))


def pouch(p, trunk, angle, size=1.0, ramp=LEATHER):
    """A purse on a loop at the belt."""
    s = p.s
    top, out = round_waist(p, trunk, 1.035, np.array([angle]), 0.034)
    top, out = top[0], unit(out[0] * [1, 0, 1])
    q = top + out * (0.030 if seated(p) else 0.018) * s - np.array([0, 0.030, 0]) * s
    purse(p, 'spine', q, out, size, ramp)
    p.hang('spine', 'stone-cloth-brown', ribbon([top + [0, 0.018 * s, 0], top + out * 0.007 * s, q + [0, 0.010 * s, 0]], [out] * 3, 0.012 * s, 0.003 * s, LEATHER, 'hide', 0.5, 0.2))


def keys(p, trunk, angle):
    """A ring of keys at the belt."""
    s = p.s
    top, out = round_waist(p, trunk, 1.030, np.array([angle]), 0.036)
    out, high = unit(out[0] * [1, 0, 1]), np.array([0, 1.0, 0])
    side = np.cross(high, out)
    c = top[0] + (out * 0.012 - high * 0.030) * s
    p.hang('spine', 'stone-iron', bar([c + (side * math.cos(a) + high * math.sin(a)) * 0.026 * s for a in np.linspace(0, TAU, 9)], 0.0026 * s, 3, 0.8, P_.IRON, 'metal'))
    for i, (x, long, tilt) in enumerate(((-0.014, 0.074, -0.22), (0.002, 0.092, 0.05), (0.016, 0.066, 0.30))):
        w = unit(side * tilt - high)
        b = np.cross(out, w)
        q = c + (side * x + out * 0.004 * (i - 1) - high * 0.022) * s
        name, ramp = ('stone-bronze', BRONZE) if i == 1 else ('stone-iron', P_.IRON)
        p.hang('spine', name, bar([q + ((b * math.cos(a) + w * math.sin(a)) * 0.011 + w * 0.010) * s for a in np.linspace(0, TAU, 7)], 0.0026 * s, 3, 0.9, ramp, 'metal'))
        p.hang('spine', name, bar([q + w * 0.020 * s, q + w * long * s], 0.0036 * s, 4, 0.9, ramp, 'metal'))
        for t in (0.72, 0.92):
            p.hang('spine', name, bar([q + w * long * t * s, q + (w * long * t + b * 0.015) * s], 0.0036 * s, 3, 0.9, ramp, 'metal', (out, 0.5)))


def cuff(p, side, at, wide, ramp, material, finish, girth, metal=False):
    """A band round the forearm, at how far down it."""
    el, wr = p.j('forearm.' + side), p.j('hand.' + side)
    way = unit(wr - el)
    b = unit(np.cross(way, [0, 0, 1.0]))
    r = (np.interp(at, [0, 0.28, 0.75, 1.0], [0.0390, 0.0425, 0.0325, 0.0275]) + (0.004 if metal else 0.0025)) * girth
    a = np.arange(11) * TAU / 11
    out = np.outer(np.cos(a), b) + np.outer(np.sin(a), np.cross(way, b))
    p.rest('forearm.' + side, material, ribbon(el + (wr - el) * at + out * r, out, wide, 0.0035, ramp, finish, 0.9 + (0.0 if metal else 0.25) * np.append(np.sin(a * 3), 0), 0.25, loop=True))


def on_head(p, size, material, g):
    s = p.s * size
    M = np.diag([s, s, s, 1.0])
    M[:3, 3] = p.J['head']
    p.rig.add('head', material, g.xf(M))


def stylus(p, size, beast=False):
    """Bronze, behind the ear: a point before it, the flat end that rubs out behind."""
    pts = [(-0.070, 0.128, 0.086), (-0.084, 0.136, 0.030), (-0.086, 0.137, -0.020), (-0.080, 0.134, -0.070)] if beast else [(-0.079, 0.099, 0.078), (-0.0865, 0.106, 0.020), (-0.0885, 0.106, -0.020), (-0.083, 0.101, -0.066)]
    on_head(p, size, 'stone-bronze', bar(pts, [0.0012, 0.0030, 0.0030, 0.0026], 5, 1.3, BRONZE, 'metal'))
    a, b = np.array(pts[-1]), unit(np.array(pts[-1]) - np.array(pts[-2]))
    on_head(p, size, 'stone-bronze', bar([a, a + b * 0.010, a + b * 0.016], [0.0030, 0.0075, 0.0070], 6, 1.5, BRONZE, 'metal', ((1, 0, 0), 0.3)))


def finger_ring(p, side, shape, which, paw=False):
    pts, rad = hand_parts(shape, paw)[1][which]
    x, y, z = p.j('hand.' + side)
    w = unit(np.array(pts[2]) - pts[0])
    b = unit(np.cross(w, [0, 0, 1.0]))
    q = np.cross(w, b)
    ring = bar([np.array([abs(x), y, z]) + pts[1] + (b * math.cos(a) + q * math.sin(a)) * (rad[1] + 0.0012) for a in np.linspace(0, TAU, 7)], 0.0017, 3, 0.9, P_.GOLD, 'metal')
    p.rest('hand.' + side, 'stone-gold', ring.xf(np.diag([1.0 if side == 'L' else -1.0, 1, 1, 1])))


def in_fist(p, side, size=1.0):
    """A purse hung from the hand by its string."""
    s, sg = p.s, 1 if side == 'L' else -1
    q = p.at('hand.' + side, sg * -0.034, -0.090, 0.0)
    out = unit(np.array([0.25 * sg, 0, 1.0]))
    at = q + (out * 0.034 - np.array([0, 0.085, 0])) * s
    for x in (-0.006, 0.006):
        p.hang('hand.' + side, 'stone-cloth-brown', bar([q + out * 0.020 * s, q + (out * 0.036 - np.array([x, 0.030, 0])) * s, at + np.array([x, 0, 0]) * s], 0.0022 * s, 4, 0.4, LEATHER, 'hide'))
    purse(p, 'hand.' + side, at, out, size)


def hoop(p, size, at, r, way):
    """A gold ring through an ear or a nose."""
    b = unit(np.cross(unit(way), [0, 1.0, 0]))
    c = np.cross(unit(way), b)
    on_head(p, size, 'stone-gold', bar([np.array(at) + (b * math.cos(a) + c * math.sin(a)) * r for a in np.linspace(0.3, 0.3 + TAU, 15)], 0.0022, 3, 0.95, P_.GOLD, 'metal'))


def bristles(p, size):
    """The boar's crest: stiff hairs along the skull, over the solid one."""
    rr = np.random.default_rng(3)
    line = np.array(curve([(0, 0.196, 0.052), (0, 0.228, 0.000), (0, 0.216, -0.062), (0, 0.130, -0.130)], 9))
    out = unit(np.stack([0 * line[:, 0], line[:, 1] - 0.10, line[:, 2] + 0.03], 1))
    G = []
    for i in range(len(line)):
        for x in ((-0.010, 0.010)[i % 2],):
            q = line[i] - out[i] * 0.022 + [x + 0.004 * rr.normal(), 0, 0.004 * rr.normal()]
            w = unit(out[i] + [x * 16 + 0.14 * rr.normal(), 0.0, -0.85])
            L = 0.048 * rr.uniform(0.75, 1.25)
            G.append(bar([q, q + w * L * 0.55, q + w * L + [0, 0, -0.012]], [0.0120, 0.0085, 0.0008], 3, [0.15, 0.4 + 0.2 * rr.uniform(), 0.9], heads.FUR['boar'], 'fur'))
    on_head(p, size, 'stone-fur-black', together(G))


def trade(p, trunk, hands, girth, head):
    """What each carries of its work."""
    name, side = p.rig.name, math.pi / 2
    if name in ('caster', 'badger-smith'):
        for sd in 'LR':
            cuff(p, sd, 0.80, 0.050, LEATHER, 'stone-cloth-brown', 'hide', girth)
        pouch(p, trunk, 2.25, 0.95)
    elif name in ('changer', 'raccoon-banker'):
        stylus(p, head, name != 'changer')
        keys(p, trunk, side * 0.92)
        pouch(p, trunk, -side * 0.92, 1.0, CLOTH['red'])
        finger_ring(p, 'L', hands['L'], 1 if name == 'changer' else 2, name != 'changer')
    elif name in ('client-d', 'client-n'):
        in_fist(p, 'L', 1.05)
    elif name == 'watcher-d':
        finger_ring(p, 'R', hands['R'], 2)
    elif name == 'caster-boy':
        pouch(p, trunk, 0.95, 0.85)
        cuff(p, 'L', 0.84, 0.012, CLOTH['cream'], 'stone-cloth-cream', 'weave', girth)
    elif name == 'player-d1':
        pouch(p, trunk, side, 1.0)
        finger_ring(p, 'R', hands['R'], 2)
    elif name == 'player-d0':
        cuff(p, 'R', 0.78, 0.046, LEATHER, 'stone-cloth-brown', 'hide', girth)
        pouch(p, trunk, 2.4, 0.95)
    elif name == 'player-n1':
        hoop(p, head, (0.076, 0.176, 0.006), 0.0105, (0.4, 0, 1))
        for k in (0.80, 0.88):
            cuff(p, 'R', k, 0.0065, P_.GOLD, 'stone-gold', 'metal', girth * 1.08, True)
    elif name == 'player-n0':
        bristles(p, head)
        hoop(p, head, (0, 0.040, 0.206), 0.0130, (0, 0, 1))
        cuff(p, 'R', 0.78, 0.050, LEATHER, 'stone-cloth-brown', 'hide', girth * 1.06)
        pouch(p, trunk, side, 1.0)
    elif name in ('watcher-n', 'bellows-mouse'):
        pouch(p, trunk, 1.0 if name == 'watcher-n' else -0.8, 1.15)


# people.py's own parts that show least (the neck's root, the shins, a sandal's straps), by the triangles they ask for: what share they keep
LESS = {420: 0.66, 340: 0.78, 330: 0.85}


def person(p, who, hands, dress, cloth, girth=1.0, belly=0.0, **k):
    was, P_.mould = P_.mould, lambda f, step, tris, *a, **q: mould(f, step, tris * LESS.get(tris, 1.0), *a, **q)
    try:
        out = WAS['person'](p, who, hands, dress, cloth, girth=girth, belly=belly, **k)
    finally:
        P_.mould = was
    trade(p, P_.body(p, belly), hands, girth, k.get('head_size', 1.0))
    if who[0] == 'human':                                                 # what the shader draws of a face, and where (figures.js, face())
        from polish import faces
        p.rig.face = {**faces.card(who[1], p.rig.name), 'head': [round(float(v), 4) for v in (*p.J['head'], p.s * k.get('head_size', 1.0))]}
    return out


def bellows_mouse(M):
    """forecourt.bellows_mouse() on a taller box: from the old one her hand closed 36 to 59 mm short of the bellows' pole. Her right arm's angles were looked for as the boy's were: her fist stays on the pole all through the pull."""
    box = 0.48
    p = P_.Person('bellows-mouse', h=1.0, lift=box)
    forecourt.pump(p, M, 0.06, 0.02, 8, 16, arm=({'upperarm.R': (27.2, 33.7, -99.8), 'forearm.R': (-7.2, -83.9, 0), 'hand.R': (33.5, 40.0, 23.9)}, {'upperarm.R': (28.2, 7.8, -99.7), 'forearm.R': (-4.0, -63.3, 0), 'hand.R': (-3.0, 31.1, -15.0)}))
    person(p, ('mouse', dict(coat='hazel')), {'L': 'relax', 'R': 'grip'}, 'tunic', 'ochre', girth=0.92, head_size=1.42, sash='red')
    high = (box - 0.028) / 3
    at = [(-box + 0.006 + high * k, -box + high - 0.004 + high * k) for k in range(3)]
    sides = [block(-0.24, 0.24, lo, hi, sz * 0.17 - 0.011, sz * 0.17 + 0.011, bevel=0.004) for lo, hi in at for sz in (-1, 1)]
    ends = [block(sx * 0.225 - 0.011, sx * 0.225 + 0.011, lo, hi, -0.16, 0.16, bevel=0.004) for lo, hi in at for sx in (-1, 1)]
    top = [block(-0.245, 0.245, -0.024, -0.004, -0.180 + 0.092 * k, -0.092 + 0.092 * k, bevel=0.004) for k in range(4)]
    p.rig.add('pelvis', 'stone-timber', P_.shell(join(*sides, *ends, *top), P_.WOOD, 'wood', 0.75, 25))
    return p


# -- the drake on the hoard

SPINE = [(0.235, 0.112, -0.025, 0.122), (0.12, 0.130, -0.120, 0.130), (-0.07, 0.140, -0.135, 0.143), (-0.225, 0.130, -0.045, 0.120), (-0.290, 0.116, 0.060, 0.082), (-0.255, 0.112, 0.150, 0.064), (-0.170, 0.112, 0.200, 0.055), (-0.100, 0.110, 0.214, 0.052)]
TAIL = [(0.235, 0.112, -0.025, 0.122), (0.325, 0.090, 0.065, 0.086), (0.345, 0.068, 0.175, 0.062), (0.275, 0.052, 0.285, 0.045), (0.130, 0.044, 0.350, 0.032), (-0.050, 0.040, 0.372, 0.022), (-0.200, 0.042, 0.345, 0.014), (-0.285, 0.050, 0.290, 0.008)]
HOARD, SIZE = 0.665, 1.05                                             # how high the coins under it are, in the table's own frame; how big it is


def thin(v):
    return v / 0.37                                                   # triangles as laid: sculpt.LEVEL undone


def line_of(rows, n):
    """A line with a thickness, evenly: points, radii, the way along, the way up and the way out of the curl."""
    q = np.array(curve([np.array(r[:3]) for r in rows], 14))
    r = np.interp(np.linspace(0, len(rows) - 1, len(q)), range(len(rows)), [v[3] for v in rows])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    at = np.linspace(0, d[-1], n)
    q, r = np.stack([np.interp(at, d, q[:, i]) for i in range(3)], 1), np.interp(at, d, r)
    way = unit(np.gradient(q, axis=0))
    out = unit(np.cross(way, [0, 1.0, 0]))
    out = out * np.sign((out * (q - np.array([0.02, 0, 0.10]))).sum(axis=1))[:, None]
    up = np.cross(out, way)
    return q, r, way, unit(up * np.sign(up[:, 1:2])), out


def axes(at, x, y, z, size):
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.asarray(x) * size[0], np.asarray(y) * size[1], np.asarray(z) * size[2], at
    return M


def scute():
    """One scale of the back: a keeled shield, +z the way it points, its point lifted, standing on y = 0."""
    V = np.array([(-0.42, 0.0, -0.45), (0.42, 0.0, -0.45), (-0.52, 0.02, 0.05), (0.52, 0.02, 0.05), (0, 0.16, 0.72), (0, 0.20, -0.45), (0, 0.34, 0.10), (0, 0.0, 0.62)])
    T = [(0, 2, 6), (0, 6, 5), (1, 6, 3), (1, 5, 6), (2, 4, 6), (3, 6, 4), (2, 7, 4), (3, 4, 7)]
    return tkit.Geo(V, np.array(T).ravel(), np.full(len(T), 3))


def drake():
    """A young dragon curled asleep on the coins, its head on its foreclaws toward the piazza, its tail round before it, its wings
    folded along its back. +z is toward the piazza; the coins are y = 0."""
    m = tkit.Model('hoard-drake')
    q, r, way, up, out = line_of(SPINE, 46)
    tq, tr, tw, tu, to = line_of(TAIL, 46)
    haunch = blend(0.03, ell((0.255, 0.098, 0.030), (0.080, 0.092, 0.108), (0, 25, 0)), path([(0.262, 0.060, 0.095), (0.195, 0.034, 0.140)], [0.050, 0.030]))
    arm_l = path([(-0.215, 0.110, 0.010), (-0.170, 0.050, 0.095), (-0.020, 0.036, 0.190)], [0.062, 0.038, 0.027])
    arm_r = path([(-0.330, 0.085, 0.010), (-0.325, 0.040, 0.150), (-0.115, 0.034, 0.285)], [0.054, 0.036, 0.027])
    hide = blend(0.035, path(q, r.tolist()), path(tq, tr.tolist()), haunch, arm_l, arm_r)
    hide = hide.shifted(lambda P: 0.0022 * noise(P, 0.045, 3))
    m.add('stone-scale-gold', mould(hide, 0.0095, thin(1780)), 'night')
    # the paws: two under the chin, one hind foot before the haunch
    for (x, y, z), yaw, k in (((-0.005, 0.036, 0.200), 62, 1.08), ((-0.095, 0.032, 0.292), 68, 1.05), ((0.185, 0.030, 0.150), -40, 1.12)):
        M = tkit.place(x, y, z, yaw, k)
        toes = [[(0.013 * t, 0.0, 0.012), (0.021 * t, 0.010, 0.044), (0.025 * t, -0.002, 0.072)] for t in (-1.4, -0.45, 0.45, 1.4)]
        m.add('stone-scale-gold', mould(blend(0.008, ell((0, 0, 0), (0.030, 0.020, 0.032)), *[path(t[:2], [0.0135, 0.0105]) for t in toes]).through(M), 0.0042, thin(170)), 'night')
        for t in toes:
            a = np.array(t[-1])
            mid = (np.array(t[1]) + a) / 2 + [0, 0.004, 0]
            m.add('stone-scale-gold', bar([t[0], t[1], mid, a], [0.0120, 0.0140, 0.0115, 0.0100], 7).xf(M), 'night')
            m.add('stone-horn', bar([a + [0, 0.003, 0.002], a + [0, 0.007, 0.018], a + [0, -0.004, 0.034]], [0.0072, 0.0052, 0.0010], 4).xf(M), 'night')
    # scales in rows along the back and the tail, smaller as it thins
    rows, spines = [], []
    rr = np.random.default_rng(4)
    for Q, R, W, U, O, step in ((q, r, way, up, out, -1), (tq, tr, tw, tu, to, 1)):
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        d, k = 0.0, 0
        while d < L[-1] - 0.02:
            at = np.array([np.interp(d, L, Q[:, i]) for i in range(3)])
            i = min(len(Q) - 1, int(np.searchsorted(L, d)))
            size = 0.018 + 0.215 * R[i]
            each = size * 0.92 / max(R[i], 0.01)
            for a in np.arange(-3, 4) * each + (0.5 * each if k % 2 else 0):
                if abs(a) < 1.22 and not (step < 0 and abs(a) > 0.5 and 2 < i < 27):      # none where a wing lies on them
                    n = U[i] * math.cos(a) + O[i] * math.sin(a)
                    rows.append((at + n * R[i], W[i] * step, size * rr.uniform(0.88, 1.12)))
            d, k = d + size * 0.86, k + 1
        for i in range(2, len(Q) - 2, 3):                                 # the crest: a spine every few rows, tall over the shoulders
            high, z = 0.020 + 0.26 * R[i], W[i] * -step
            spines.append(axes(Q[i] + U[i] * (R[i] + 0.002), np.cross(U[i], z), U[i], z, (high * 0.8, high, high)))
    for limb, radii in (([(-0.215, 0.110, 0.010), (-0.170, 0.050, 0.095), (-0.035, 0.036, 0.180)], (0.062, 0.038, 0.027)), ([(-0.330, 0.085, 0.010), (-0.325, 0.040, 0.150), (-0.130, 0.034, 0.278)], (0.054, 0.036, 0.027)), ([(0.262, 0.075, 0.085), (0.205, 0.036, 0.135)], (0.050, 0.032))):
        line = np.array(curve(limb, 4))                                   # down the legs, lapped like the back's
        for i, z in enumerate(unit(np.gradient(line, axis=0))):
            high = unit(np.array([0, 1.0, 0]) - z * z[1])
            for v in (-1.0, 0.0, 1.0) if i % 2 else (-0.5, 0.5):
                wide = float(np.interp(i / (len(line) - 1), np.linspace(0, 1, len(radii)), radii))
                rows.append((line[i] + (high * math.cos(v) + np.cross(high, z) * math.sin(v)) * (wide + 0.004), z, 0.018 + 0.42 * wide))
    P, N = onto(hide, [v[0] for v in rows], -0.0015)                    # on the haunch and the shoulder too, where they stand out from the line
    laid = []
    for p, n, (_, z, s) in zip(P, N, rows):
        z = unit(z - n * (z @ n))
        laid.append(axes(p, np.cross(n, z), n, z, (s, s * rr.uniform(0.8, 1.2), s * 1.15)))
    m.add('stone-scale-gold', tkit.scatter(scute(), laid + drake_head(m)), 'night')
    fin = bar([(0, -0.1, 0.10), (0, 0.45, 0.0), (0, 1.0, -0.42)], [0.26, 0.17, 0.02], 6, flat=((1, 0, 0), 0.42))
    m.add('stone-horn', tkit.scatter(tkit.Geo(fin.V, fin.L, fin.C), spines), 'night')
    # the belly's ridge: broad plates lapped along the inside of the curl and under the throat
    for i in range(6, 43, 3):
        a = np.linspace(-0.95, 0.85, 5)
        side = unit(-out[i] * 0.86 - up[i] * 0.52)
        ring = np.outer(np.cos(a), side) + np.outer(np.sin(a), unit(np.cross(way[i], side)))
        wide = float(np.linalg.norm(q[min(45, i + 1)] - q[i - 2])) * 1.12
        m.add('stone-scale-red', ribbon(q[i] + ring * (r[i] + 0.002), ring + way[i] * 0.12, wide * (0.72 + 0.28 * np.cos(a)), 0.0055, None, 'plain'), 'night')
    for sg, reach in ((1, 1.0), (-1, 0.82)):
        wing(m, sg, reach, q, r, way, up, out)
    blade = [[tq[-1] + tw[-1] * t + to[-1] * w * v + tu[-1] * (0.004 - 0.010 * abs(v)) for v in (-1, -0.5, 0, 0.5, 1)] for t, w in ((-0.01, 0.006), (0.020, 0.034), (0.050, 0.040), (0.085, 0.022), (0.120, 0.002))]
    m.add('stone-membrane', lay(blade, np.zeros((5, 5)), None, 'plain', thick=0.005, inner=4, away=tq[-1] - [0, 1, 0]), 'night')
    return m


def drake_head(m):
    """+z its snout: lids shut, nostrils, the line of its mouth, two pairs of horns and a spine behind the jaw, fangs over the lip.
    Gives where the scales of its brow and its snout lie, for scute()."""
    M = tkit.place(-0.050, 0.112, 0.228, 66, 0.53) @ tkit.rot('x', 8) @ tkit.rot('z', -5)
    e = np.array([0.074, 0.030, 0.075])
    f = blend(0.05, ell((0, 0.008, -0.010), (0.100, 0.092, 0.125)), path([(0, -0.012, 0.08), (0, -0.034, 0.20), (0, -0.040, 0.315)], [0.080, 0.058, 0.046], ((0, 1, 0), 0.80)), both(ell((0.028, -0.014, 0.325), (0.023, 0.021, 0.030))))
    f = blend(0.02, f, both(path([(0.026, 0.040, 0.225), (0.052, 0.074, 0.140), (0.094, 0.080, 0.060), (0.104, 0.062, -0.020)], [0.009, 0.016, 0.024, 0.018])), both(ell((0.082, -0.036, 0.0), (0.040, 0.040, 0.060))), path([(0, 0.020, 0.10), (0, 0.004, 0.24)], [0.030, 0.014]))
    f = blend(0.010, f, both(ell(e, (0.031, 0.027, 0.044))))
    f = carve(f, both(path(curve([(0.090, 0.022, 0.030), (0.110, 0.010, 0.075), (0.084, 0.014, 0.122)], 5), 0.0022)), 0.004)      # the shut eye
    f = carve(f, both(ell((0.034, -0.004, 0.350), (0.008, 0.007, 0.013))), 0.006)
    f = blend(0.008, f, path([(0, -0.078, -0.010), (0, -0.086, 0.150), (0, -0.076, 0.300)], [0.058, 0.046, 0.030], ((0, 1, 0), 0.60)))
    f = carve(f, both(path(curve([(0.0, -0.062, 0.352), (0.034, -0.060, 0.325), (0.054, -0.060, 0.200), (0.078, -0.046, 0.075)], 5), 0.0032)), 0.008)
    f = f.shifted(lambda P: -0.0030 * np.abs(np.sin(P[:, 2] * 105 + P[:, 0] * 60) * np.sin(P[:, 0] * 95 - P[:, 2] * 40)) * np.clip((0.20 - P[:, 2]) / 0.1, 0, 1))
    near = both(ell(e, 0.045))
    m.add('stone-scale-gold', mould(f, 0.0085, thin(1000), dear=lambda P: 0.8 * np.clip(1 - near.d(P) / 0.03, 0, 1)).xf(M), 'night')
    for sg in (-1, 1):
        for pts, rad in (([(0.050, 0.078, -0.060), (0.078, 0.130, -0.140), (0.098, 0.165, -0.235), (0.096, 0.215, -0.330)], [0.028, 0.023, 0.015, 0.002]), ([(0.090, 0.030, -0.070), (0.128, 0.045, -0.140), (0.152, 0.078, -0.205)], [0.019, 0.013, 0.002]), ([(0.090, -0.040, -0.035), (0.130, -0.050, -0.090), (0.148, -0.038, -0.140)], [0.016, 0.010, 0.002])):
            line = np.array(curve([(sg * x, y, z) for x, y, z in pts], 3))
            ridged = np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(rad)), rad) * (1 + 0.09 * np.cos(np.arange(len(line)) * math.pi))
            m.add('stone-horn', bar(line, ridged, 7).xf(M), 'night')
        for k in range(2):
            m.add('stone-horn', bar([(sg * (0.040 - 0.006 * k), -0.052, 0.290 - 0.050 * k), (sg * (0.043 - 0.006 * k), -0.082, 0.292 - 0.050 * k)], [0.0085, 0.0010], 5).xf(M), 'night')
    spots = [(x, float(np.interp(z, (0.0, 0.10, 0.20, 0.30), (0.105, 0.055, 0.026, 0.014))), z, 0.066 - 0.090 * z) for z, across in ((-0.045, (-0.032, 0.032)), (-0.005, (-0.062, 0, 0.062)), (0.035, (-0.032, 0.032)), (0.075, (0,)), (0.110, (-0.024, 0.024)), (0.145, (0,)), (0.175, (-0.020, 0.020)), (0.205, (0,)), (0.235, (-0.017, 0.017)), (0.262, (0,)), (0.288, (-0.015, 0.015))) for x in across]
    P, N = onto(f, [v[:3] for v in spots], -0.0008)
    back = unit(np.array([0, 0.15, -1.0]) - N * (N @ np.array([0, 0.15, -1.0]))[:, None])
    return [M @ axes(p, np.cross(n, z), n, z, (v[3], v[3] * 0.8, v[3])) for p, n, z, v in zip(P, N, back, spots)]


def wing(m, sg, reach, q, r, way, up, out):
    """A wing shut: the arm back to the elbow, the forearm forward to the wrist, four ribs laid back along the flank, skin slack
    between them. sg 1: the one on the outside of the curl."""
    L = np.linspace(0, 1, len(q))

    def at(u, a, lift):
        """Over the body: u along it (0 the hips, 1 the head), a round it from the spine, lift off its hide."""
        u, a, lift = [np.atleast_1d(np.asarray(v, dtype=float)) for v in (u, a, lift)]
        P, U, O = [np.stack([np.interp(u, L, X[:, i]) for i in range(3)], -1) for X in (q, up, out)]
        n = U * np.cos(a)[:, None] + sg * O * np.sin(a)[:, None]
        return P + n * (np.interp(u, L, r) + lift)[:, None]
    t = np.linspace(0, 1, 9)
    ribs = []
    for k, (a1, u1) in enumerate(((0.34, 0.020), (0.72, -0.005), (1.10, 0.035), (1.46, 0.110))):
        u = 0.62 + 0.012 * k + (u1 - 0.60) * t
        a = 0.40 + 0.05 * k + (a1 * reach - 0.40) * np.sin(t * math.pi / 2) ** 0.8
        ribs.append(at(np.clip(u, 0, 1), a, 0.026 + 0.016 * np.sin(t * math.pi) - 0.006 * k * t))
    G = []
    for i, v in enumerate(t):
        row = []
        for k in range(3):
            A, B = ribs[k][i], ribs[k + 1][i]
            n = unit(A - at(0.62 - 0.58 * v, 0, 0)[0] + np.array([0, 0.10, 0]))
            row += [A, A * 0.66 + B * 0.34 - n * 0.013 * v, A * 0.33 + B * 0.67 - n * 0.015 * v]
        G.append(row + [ribs[3][i]])
    G = np.array(G)
    G[-1] = G[-1] + (G[-2] - G[-1]) * np.array([0, 0.85, 0.85, 0, 0.9, 0.9, 0, 0.8, 0.8, 0])[:, None]         # its edge hangs in between the ribs
    m.add('stone-membrane', lay(G, np.zeros(G.shape[:2]), None, 'plain', thick=0.003, inner=8 if sg > 0 else 2, away=q[14]), 'night')
    for line in ribs:
        m.add('stone-scale-gold', bar(line, np.interp(t, [0, 0.35, 1], [0.0105, 0.0075, 0.0028]) * (1 + 0.16 * np.isin(np.arange(9), (3, 6))), 5), 'night')
        m.add('stone-horn', bar([line[-1], line[-1] + unit(line[-1] - line[-2]) * 0.020], [0.0034, 0.0006], 4), 'night')
    one = lambda *v: at(*v)[0]                                                                                      # noqa: E731
    elbow, hand = one(0.36, 0.30, 0.046), one(0.62, 0.40, 0.030)
    m.add('stone-scale-gold', bar(curve([one(0.60, 0.55, -0.02), one(0.48, 0.46, 0.026), elbow], 3), np.linspace(0.027, 0.015, 7), 7), 'night')
    m.add('stone-scale-gold', bar(curve([elbow, one(0.50, 0.28, 0.056), hand], 3), [0.0160, 0.0162, 0.0145, 0.0125, 0.0120, 0.0125, 0.0145], 7), 'night')
    m.add('stone-horn', bar([hand, hand + way[28] * 0.012 + [0, 0.022, 0], hand + way[28] * 0.034 + [0, 0.034, 0]], [0.0095, 0.0065, 0.0008], 6), 'night')


def settled(m):
    """The drake let down over the heap's slope (polish/trades.py hoard()), so its tail lies on the strongbox's rim."""
    away = lambda P: ((P[..., 0] * SIZE / 0.374) ** 4 + (P[..., 2] * SIZE / 0.320) ** 4) ** 0.25                    # noqa: E731
    drop = lambda P: -0.135 / SIZE * heads.ease(0.62, 1.16, away(P))                                                # noqa: E731
    for key, geos in m.parts.items():
        out = []
        for g in geos:
            if isinstance(g, tkit.Scattered):
                g = tkit.scatter(g.proto, [tkit.shift(0, float(drop(M[:3, 3])), 0) @ M for M in g.mats])
            else:
                g.V = g.V + np.stack([0 * g.V[:, 0], drop(g.V), 0 * g.V[:, 0]], 1)
            out.append(g)
        m.parts[key] = out
    return m


def dragon(name, *a, **k):
    """cast.dragon(), but the one on the hoard is drake()'s, set down with the anchor's height and turn (props.counting_table()) taken out."""
    rig = WAS['dragon'](name, *a, **k)
    if name == 'hoard-drake':
        rig.pose = lambda *_, **__: tkit.Model('hoard-drake').take(settled(drake()), tkit.place(0, HOARD - 0.95, 0, -200, SIZE))
    return rig


def install():
    if WAS:
        return
    WAS.update(person=P_.person, tunic_top=P_.tunic_top, lap=P_.lap, drape=P_.drape, tail=P_.tail, dragon=C.dragon)
    heads.hairs, heads.ell, heads.path = hairs, solid, bridged
    P_.arms, P_.skirt, P_.sleeve, P_.belt, P_.apron, P_.cloak, P_.creases = arms, skirt, sleeve, belt, apron, cloak, pipes
    P_.tunic_top, P_.lap, P_.drape, P_.tail = tunic_top, lap, drape, tail
    P_.SOLES = [('#1c110b', '#17101a'), ('#42241a', '#3a2830')]
    P_.person = forecourt.person = person
    C.dragon = dragon
    forecourt.NIGHT['bellows-mouse'] = (forecourt.NIGHT['bellows-mouse'][0], bellows_mouse)
    from polish import faces
    faces.install()
    from polish import cloth                                              # what they wear (it is made of this file's grids, so it comes after them)
    cloth.install()
