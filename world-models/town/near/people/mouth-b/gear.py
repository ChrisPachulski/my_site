# What the wheelwright wears and holds besides his tunic and sandals, after the smith's (people/talk-b/gear.py), as light shapes with their places on the cloths' sheet: the apron thinned out of the one that fell (apron.py), its pocket, its
# two straps crossed behind, the belt that ties it, a purse, a leather band on each wrist, and his staff.
#   pieces(b, J, share, X, Q, apron, scale, size) -> {name: Piece}      b: body.npz; J: his joints; share(*bones): the skin's weights; X, Q: the tunic as it fell; apron: apron.npz; size: how large he is beside a man of 1.72 m
#   blender --background --factory-startup --python gear.py -- FIGURE.json BODY.npz TUNIC.npz APRON.npz LOOK.png      only to look at them, in grey
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.environ['NEAR_LIBS'])
import bpy                                                   # noqa: E402, F401
import numpy as np                                           # noqa: E402
from mathutils import Vector                                 # noqa: E402
from scipy import ndimage as nd                              # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

import wear                                                  # noqa: E402
from shape import BRONZE, HIDE, ROLL, evened, held, lent     # noqa: E402
from wear import Piece, TAU, joined, rod, smooth, swept, unit      # noqa: E402

# the hide lies where the old man's mantle does on the sheet, larger than it is, for one comes to it with one's nose; all else beside it. (x, y) where a thing begins, metres of sheet
LARGE = 1.6
APRON = (0.62, 0.022)                                        # the middle of the bib's edge
STRAP, BELT, THONG, BAND, POCKET, PURSE, STAFF, RIVET = (1.27, 0.020), (1.27, 0.090), (1.27, 0.170), (1.27, 0.210), (1.27, 0.330), (1.62, 0.330), (1.27, 0.700), (1.27, 0.850)
Y = np.array([0, 1.0, 0])


def hide_at(a, u, v):
    """The fallen hide at places u across and v down it: places, and ways out from him."""
    flat, X = a['flat'], a['X']
    far, i = cKDTree(flat).query(np.stack([np.ravel(u), np.ravel(v)], 1), k=6)
    w = 1 / (far + 0.0015) ** 2
    w /= w.sum(1, keepdims=True)
    N = wear.normals(X, wear.tris(a['quads']))
    N = N * np.sign(N[:, 2].mean())
    return (X[i] * w[..., None]).sum(1), unit((N[i] * w[..., None]).sum(1))


def hide(a, many=5200):
    """The apron: thinned, with the thickness of its cut edge all round."""
    Q, flat = a['quads'], a['flat']
    N = wear.normals(a['X'], wear.tris(Q))
    Q = Q if N[:, 2].mean() > 0 else Q[:, ::-1]
    ids = a['ids']
    rim = np.zeros(len(flat), bool)
    rim[np.r_[ids[0], ids[-1], ids[:, 0], ids[:, -1]]] = True
    p, t, uv, n = wear.thin(a['X'], Q, (flat * LARGE + APRON)[Q], many, rim)
    edge = flat[rim] * LARGE + APRON
    near = cKDTree(edge)
    q = Piece(p, t, uv, n, np.zeros((len(p), 1)), HIDE)
    return wear.rimmed(q, lambda uv_: near.query(uv_)[0] < 0.0012, HIDE)


def pocket(a):
    """A patch sewn on over his left thigh, its mouth pulled open by what has been put in it."""
    n, m = 13, 14
    s, t = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m))
    u = 0.140 + s * (0.082 + 0.006 * t) + 0.004 * t
    v = float(a['bib']) + 0.105 + t * 0.165 + 0.006 * s
    P, N = hide_at(a, u, v)
    inner = np.minimum(1 - np.abs(s), 1 - t).ravel()
    off = 0.0034 + 0.0135 * (np.cos(s * math.pi / 2) ** 0.8).ravel() * smooth(t.ravel(), 0.55, 0.0) + 0.0030 * smooth(inner, 0, 0.3)
    V = P + N * off[:, None]
    I = np.arange(n * m).reshape(m, n)                       # noqa: E741
    a_, b_, c_, d_ = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    T = np.concatenate([np.stack([a_, b_, c_], 1), np.stack([a_, c_, d_], 1)])
    uv = np.stack([POCKET[0] + 0.145 + s.ravel() * 0.140, POCKET[1] + 0.006 + t.ravel() * 0.304], 1)
    f = wear.normals(V, T)
    if (f * N).sum() < 0:
        T = T[:, ::-1]
    q = Piece(V, T, uv, None, np.zeros((len(V), 1)), HIDE)
    return wear.rimmed(q, lambda uv_: (np.abs(np.abs(uv_[:, 0] - POCKET[0] - 0.145) - 0.140) < 0.0005) | (uv_[:, 1] < POCKET[1] + 0.0065) | (uv_[:, 1] > POCKET[1] + 0.3095), HIDE)


def taut(way, on, off, many=110, times=700):
    """A strap's line drawn tight over what is under it, through no point but its two ends: (points, ways out)."""
    way = np.asarray(way, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    P = np.stack([np.interp(np.linspace(0, s[-1], many), s, way[:, k]) for k in range(3)], 1)
    O = np.zeros_like(P)
    for go in range(times):
        P[1:-1] = (P[:-2] + P[2:]) / 2 if go % 2 else (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        for i in range(1, many - 1):
            c, n, _, far = on.find_nearest(Vector(P[i]))
            d = (P[i] - np.array(c)) @ np.array(n)
            if d < off:
                P[i] = P[i] + np.array(n) * (off - d)
            O[i] = n
    for _ in range(3):                                        # leather gives: over the hollow of his back it comes in most of the way
        for i in range(1, many - 1):
            c, n, _, far = on.find_nearest(Vector(P[i]))
            d = (P[i] - np.array(c)) @ np.array(n)
            P[i] = P[i] - np.array(n) * max(0.0, d - off) * 0.55
        for _ in range(6):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    for i in range(1, many - 1):
        c, n, _, far = on.find_nearest(Vector(P[i]))
        P[i] = P[i] + np.array(n) * max(0.0, off - (P[i] - np.array(c)) @ np.array(n))
        O[i] = n
    O[0], O[-1] = O[1], O[-2]
    for _ in range(12):
        O[1:-1] = unit(O[:-2] + 2 * O[1:-1] + O[2:])
    return P, O


def clear(P, O, on, wide, off):
    """The strap P lifted, all of a piece, until neither its middle nor its edges lie in the cloth."""
    side = unit(np.cross(np.gradient(P, axis=0), O)) * wide / 2
    need = np.zeros(len(P))
    for q in (P - side, P, P + side):
        for i, p in enumerate(q):
            c, n, _, far = on.find_nearest(Vector(p))
            n = np.array(n) * np.sign(np.array(n) @ O[i] + 1e-9)
            need[i] = max(need[i], off - (p - np.array(c)) @ n if far < 0.04 else 0)
    need = nd.gaussian_filter1d(nd.maximum_filter1d(need, 7), 3.0, mode='nearest')
    return P + O * need[:, None]


def straps(a, J, X, on, tie, back, real):
    """One over each shoulder, sewn to the bib's corners, crossed between the shoulder blades and put under the belt behind."""
    out, ids = [], a['ids']
    N = wear.normals(a['X'], wear.tris(a['quads']))
    N = N * np.sign(N[:, 2].mean())
    for k, (g, col) in enumerate(((1, -9), (-1, 8))):
        foot, begin, out_ = a['X'][ids[5, col]], a['X'][ids[1, col]], N[ids[2, col]]
        top = X[(np.abs(X[:, 0] - g * 0.105) < 0.012) & (np.abs(X[:, 1] - J['neck01'][1]) < 0.12)]
        top = top[top[:, 1].argmax()] + [0, 0.012, 0]
        blade, low = np.array([0.0, tie + 0.215, back(0.0, tie + 0.215) - 0.012]), np.array([-g * 0.120, tie - 0.001, back(-g * 0.120, tie) - 0.0030])      # under the belt, and not out again below it
        P, O = taut([begin + out_ * 0.004, top, blade, low], on, 0.0035 + 0.0034 * k)
        P[2:-4] = clear(P, O, real, 0.030, 0.0022 + 0.0030 * k)[2:-4]
        P = np.concatenate([[foot + out_ * 0.0036], P])
        O = np.concatenate([[out_], O])
        near = smooth(np.linalg.norm(P - begin, axis=1), 0.05, 0.0)[:, None]
        O = unit(O * (1 - near) + out_ * near)
        w = 0.031 + 0.0016 * np.sin(np.linspace(0, 9, len(P)) + 2 * k)
        out.append(swept(P, O, w, 0.0030, (STRAP[0] + 0.76 * k, STRAP[1]), (0.74, 0.050)))
        at = foot + (begin - foot) * 0.35 + out_ * 0.0068      # a rivet through both
        rings = np.array([0.0062, 0.0058, 0.0038, 0.0004])
        out.append(rod(at + out_ * np.array([0, 0.0012, 0.0026, 0.0031])[:, None], rings, RIVET, (0.03, 0.03), 12, False))
        out[-1].kind[:] = BRONZE
    for p in out:
        p.kind[p.kind == 0] = HIDE
    return joined([q if q.W is not None else with_none(q) for q in out])


def with_none(p):
    p.W = np.zeros((len(p.V), 1))
    return p


def girdle(P, tie):
    """How far all he wears reaches at the height of the belt, each way round from the front by his left; and its middle."""
    near = P[np.abs(P[:, 1] - tie) < 0.018]
    mid = (near.max(0) + near.min(0))[[0, 2]] / 2
    deg = np.linspace(-180, 180, 97)[:-1]
    a, r = np.degrees(np.arctan2(near[:, 0] - mid[0], near[:, 2] - mid[1])), np.hypot(near[:, 0] - mid[0], near[:, 2] - mid[1])
    d = np.abs((a[None] - deg[:, None] + 180) % 360 - 180)
    far = np.array([np.percentile(r[k < 6], 85) if (k < 6).any() else np.nan for k in d])
    far = np.where(np.isfinite(far), far, np.nanmedian(far))
    k = np.exp(-0.5 * (np.arange(-7, 8) / 2.6) ** 2)
    far = np.convolve(np.pad(np.maximum(far, np.convolve(np.pad(far, 7, 'wrap'), k / k.sum(), 'valid')), 7, 'wrap'), k / k.sum(), 'valid')
    return deg, far, mid


def belt(P, tie):
    """A broad strap round apron and tunic, dipping in front, its ends tied behind with a thong: a bow of a loop and a half, and two ends."""
    deg, far, mid = girdle(P, tie)
    dip = lambda d: tie - 0.010 * np.cos(np.radians(d))       # noqa: E731
    on = lambda d, off, dy=0.0: np.array([mid[0] + math.sin(math.radians(d)) * (np.interp(d, deg, far, period=360) + off), dip(d) + dy, mid[1] + math.cos(math.radians(d)) * (np.interp(d, deg, far, period=360) + off)])      # noqa: E731
    ring = np.linspace(-171, 171, 92)                         # it does not quite meet behind
    O = np.stack([np.sin(np.radians(ring)), 0 * ring, np.cos(np.radians(ring))], 1)
    parts = [swept([on(d, 0.0016) for d in ring], O, np.interp(np.abs(ring), [0, 160, 171], [0.040, 0.040, 0.031]), 0.0040, BELT, (1.52, 0.060), bow=0.10)]
    out = np.array([0, 0, -1.0])
    cord = lambda q: parts.append(rod(np.stack([nd.gaussian_filter1d(np.interp(np.linspace(0, len(q) - 1, 30), np.arange(len(q)), np.array(q, float)[:, k]), 1.2, mode='nearest') for k in range(3)], 1), 0.0024, THONG, (0.30, 0.018), 6))      # noqa: E731
    for dy in (-0.009, 0.009):                                # laced from one end's hole to the other's
        cord([on(d, o, dy * (1 if d > 0 else 0.6)) for d, o in ((166, 0.001), (167, 0.0068), (174, 0.0085), (180, 0.0092), (-174, 0.0085), (-167, 0.0068), (-166, 0.001))])
    knot = on(180, 0.0110)
    for q in ([(0, 0, 0), (18, 10, 6), (36, 3, 8), (39, -12, 6), (24, -16, 5), (3, -2, 2)], [(0, 0, 0), (-14, 9, 6), (-27, 1, 7), (-25, -13, 6), (-12, -9, 4), (-1, -1, 2)], [(1, 0, 3), (6, -26, 5), (11, -60, 3), (9, -98, 4), (13, -128, 5)], [(-1, 0, 3), (-9, -22, 6), (-12, -52, 3), (-19, -84, 4)]):
        cord([knot + np.array([-x, y, 0]) / 1000 + out * z / 1000 for x, y, z in q])
    cord([knot + np.array(p) for p in ((-0.004, -0.003, 0), (0, 0.002, -0.006), (0.004, -0.003, -0.001))])
    p = joined([with_none(q) for q in parts])
    p.kind[:] = HIDE
    return p, on


def purse(on, clear):
    """A small gathered bag hung from the belt behind his left hip."""
    d = 128.0
    out = unit((on(d, 0.05) - on(d, 0.0)) * [1, 0, 1])
    side = np.cross(Y, out)
    hang = on(d, 0.030, -0.036)
    m = 57
    th = np.linspace(0, TAU, m)
    rows = [(0.018, 0.017, 1.0), (0.010, 0.0125, 0.9), (0.002, 0.0085, 0.3), (-0.006, 0.0140, 0.9), (-0.020, 0.0270, 1.0), (-0.040, 0.0355, 0.55), (-0.062, 0.0375, 0.20), (-0.080, 0.0300, 0.06), (-0.090, 0.0160, 0.0), (-0.093, 0.0010, 0.0)]
    q = np.array(rows)
    k = np.linspace(0, len(rows) - 1, 25)
    rows = np.stack([nd.gaussian_filter1d(np.interp(k, range(len(q)), q[:, c]), 0.9, mode='nearest') for c in range(3)], 1)      # round, not turned on a wheel
    V, uv = [], []
    for j, (y, r, fold) in enumerate(rows):
        rr = r * (1 + 0.15 * fold * np.sin(8 * th + 0.4 * math.sin(j * 0.4)) + 0.05 * np.sin(2 * th + 1))
        V.append(hang + Y * y + side * (np.cos(th) * rr)[:, None] + out * (np.sin(th) * rr * 0.72)[:, None] + side * 0.004 * smooth(-y, 0, 0.09))
        uv.append(np.stack([PURSE[0] + 0.36 * th / TAU, np.full(m, PURSE[1] + 0.30 * j / (len(rows) - 1))], 1))
    I = np.arange(len(rows) * m).reshape(len(rows), m)      # noqa: E741
    a, b, c, e = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    V, T = np.concatenate(V), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (f * (V[T].mean(1) - hang + Y * 0.05)).sum() < 0:
        T = T[:, ::-1]
    N = wear.normals(V, T)
    N[I[:, 0]] = N[I[:, -1]] = unit(N[I[:, 0]] + N[I[:, -1]])
    bag = Piece(V, T, np.concatenate(uv), N)
    neck = [hang + Y * 0.002 + side * 0.0100 * math.cos(t) + out * 0.0080 * math.sin(t) for t in np.linspace(0, TAU, 13)[:-1]]
    ties = [swept(neck, [unit(p - hang - Y * 0.002) for p in neck], 0.0050, 0.0020, THONG, (0.12, 0.018), True)]
    ties += [rod([hang + side * s * 0.006 + out * 0.006, on(d + s * 2.2, 0.0100, -0.018), on(d + s * 2.2, 0.0085, 0.004), on(d + s * 2.2, 0.0075, 0.021), on(d + s * 2.2, -0.004, 0.026)], 0.0021, THONG, (0.12, 0.018), 6) for s in (-1, 1)]
    p = joined([with_none(q) for q in (bag, *ties)])
    p.kind[:] = HIDE
    return p


def band(skin, J, s, k):
    """A leather band round the wrist: as the arm is under it, 55 mm wide, its ends drawn together inside the wrist with a thong."""
    E, Wr = J['lowerarm01.' + s], J['wrist.' + s]
    way = unit(E - Wr)
    palm = unit(np.cross(way, J[f'finger2-1.{s}'] - J[f'finger5-1.{s}']))
    palm = palm * np.sign(palm @ (J[f'finger3-3.{s}'] - J[f'finger3-1.{s}']))
    u = unit(palm - way * (palm @ way))
    v = np.cross(way, u)
    th = np.linspace(math.radians(9), TAU - math.radians(9), 43)
    along = np.linspace(0.026, 0.080, 6)
    R = np.zeros((len(along), len(th)))
    for j, x in enumerate(along):
        for i, t in enumerate(th):
            o = Wr + way * x + (u * math.cos(t) + v * math.sin(t)) * 0.10
            hit = skin.ray_cast(Vector(o), Vector(Wr + way * x - o).normalized(), 0.10)
            R[j, i] = 0.10 - hit[3] if hit[0] is not None else np.nan
    R = np.where(np.isfinite(R), R, np.nanmedian(R))
    R = nd.gaussian_filter(R, (0.6, 1.2), mode='nearest') + 0.0004 + 0.0007 * (np.abs(np.linspace(-1, 1, len(along)))[:, None] ** 3)      # a little flared at both edges
    D = np.cos(th)[:, None] * u + np.sin(th)[:, None] * v
    rows = [(0, 0.0002)] + [(j, 0.0029) for j in range(len(along))] + [(len(along) - 1, 0.0002)]
    V = np.concatenate([Wr + way * along[j] + D * (R[j] + off)[:, None] for j, off in rows])
    N = np.concatenate([D] * len(rows))
    N[:len(th)] = unit(D * 0.4 - way)
    N[-len(th):] = unit(D * 0.4 + way)
    where = np.concatenate([[0.0], np.linspace(0.05, 0.95, len(along)), [1.0]])
    uv = np.concatenate([np.stack([BAND[0] + 0.52 * k + 0.44 * (th / TAU), np.full(len(th), BAND[1] + 0.092 * w)], 1) for w in where])
    I = np.arange(len(V)).reshape(len(rows), -1)              # noqa: E741
    a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    over = (f * N[T].sum(1)).sum(1) < 0
    T[over] = T[over][:, ::-1]
    parts = [Piece(V, T, uv, N)]
    at = lambda j, t, off: Wr + way * np.interp(j, range(len(along)), along) + (u * math.cos(t) + v * math.sin(t)) * (np.interp(j, range(len(along)), R[:, np.abs(th - t % TAU).argmin()]) + off)      # noqa: E731
    for j in (1.0, 2.5, 4.0):
        parts.append(rod([at(j, t, o) for t, o in ((-0.34, 0.001), (-0.28, 0.0046), (0.0, 0.0050), (0.28, 0.0046), (0.34, 0.001))], 0.0013, THONG, (0.05, 0.018), 5, False))
    p = joined([with_none(q) for q in parts])
    p.kind[:] = HIDE
    return p


def staff(size, J):
    """An ash pole, split and drawn with the knife, straight, its corners taken off: what he will splint an axle with. It leans as the town has it (forecourt.py)."""
    foot, top = np.array([-0.10, 0.004, 0.40]) * size, np.array([-0.06, 1.30, 0.27]) * size      # where the town has it
    low, high = held(J, 'R'), held(J, 'L')
    off = lambda c: np.linalg.norm(np.cross(c - foot, unit(top - foot)))      # noqa: E731
    lean = lambda a: math.degrees(math.acos(min(1.0, abs(float(a @ unit(top - foot))))))      # noqa: E731
    print('STAFF right hand', low[0].round(3), 'off it', off(low[0]).round(4), 'turned', round(lean(low[1]), 1), 'room', np.round(low[2], 4), '| left hand', high[0].round(3), 'off it', off(high[0]).round(4), 'turned', round(lean(high[1]), 1), 'room', np.round(high[2], 4))
    # its foot stays where the town has it, and it goes through the middle between his two fists: a line through both of them, a hand's breadth apart, stood it beside his foot
    mid = (low[0] + high[0]) / 2
    top = foot + (mid - foot) * (top[1] - foot[1]) / (mid[1] - foot[1])
    print('STAFF from the fists', [round(float(np.linalg.norm(np.cross(c[0] - foot, unit(top - foot)))) * 1000, 1) for c in (low, high)], 'mm')
    way = unit(top - foot)
    x = unit(np.cross(way, [0, 0, 1.0]))
    y = np.cross(way, x)
    t = np.concatenate([[0, 0.002, 0.005, 0.010], np.linspace(0.025, 0.975, 43), [0.986, 0.992, 0.9965, 0.999, 1.0]])
    P = foot + (top - foot) * t[:, None] + x * (0.0020 * np.sin(math.pi * t) + 0.0008 * np.sin(7.5 * t + 1))[:, None]
    r = np.interp(t, [0, 0.002, 0.006, 0.5, 0.92, 0.986, 0.992, 0.9965, 0.999, 1.0], [0.0110, 0.0135, 0.0148, 0.0150, 0.0152, 0.0152, 0.0148, 0.0135, 0.0098, 0.0040]) * size
    p = rod(P, r, STAFF, (1.52, 0.130), 14)
    q = p.V[: len(P) * 15]
    c = np.repeat(P, 15, 0)
    turn = np.tile(np.linspace(0, TAU, 15), len(P))
    at = np.repeat(t, 15)
    swell = 1 + 0.045 * np.cos(6 * turn + 0.5 * np.sin(9 * at)) + 0.012 * np.sin(2 * turn + 21 * at)      # the knife's facets
    p.V[: len(P) * 15] = c + (q - c) * swell[:, None]
    n = wear.normals(p.V[: len(P) * 15], p.T[(p.T < len(P) * 15).all(1)])
    n = n * np.sign((n * (q - c)).sum(1))[:, None]
    n[0::15] = n[14::15] = unit(n[0::15] + n[14::15])
    p.N[: len(P) * 15] = n
    p.kind[:] = ROLL
    return p


def pieces(b, J, share, X, Q, a, size):
    V, names = b['V'], [str(n) for n in b['names']]
    W = b['W'].astype(float)
    skin = np.arange(len(V)) < 13380
    tie = float(a['at'])
    row = lambda n: np.eye(len(names))[names.index(n)]        # noqa: E731
    trunk = skin & (share('pelvis', 'spine', 'chest') > 0.9)
    # a taut strap goes over the small folds and not into each
    even = wear.eased(X, wear.edges(Q), 60, 0.5)
    even += wear.normals(X, wear.tris(Q)) * 0.0020
    cloth = wear.tree((even, Q), (V[:13380], b['F'][(share('chest', 'spine', 'pelvis', 'neck')[b['F']] > 0.5).all(1)]))
    back = lambda x, y: X[(np.abs(X[:, 0] - x) < 0.03) & (np.abs(X[:, 1] - y) < 0.03)][:, 2].min()      # noqa: E731
    out = {'apron': hide(a), 'pocket': pocket(a), 'straps': straps(a, J, X, cloth, tie, back, wear.tree((X, Q)))}
    side = a.get('girt', X)                                   # the cloth before tucked.py put some of it behind the belt
    side = side[np.abs(side[:, 0]) < 0.235 * size]            # no sleeve
    under = out['straps'].V[out['straps'].V[:, 2] < 0]
    worn = np.concatenate([side, a['X'], np.repeat(under, 6, 0)])
    out['belt'], on = belt(worn, tie)
    deg, far, mid = girdle(worn, tie)                         # both straps go in behind it: one end had lain over it, the other came through
    S = out['straps'].V
    d, r = np.degrees(np.arctan2(S[:, 0] - mid[0], S[:, 2] - mid[1])), np.hypot(S[:, 0] - mid[0], S[:, 2] - mid[1])
    most = np.interp(d, deg, far, period=360) + 1.4 * np.maximum(S[:, 1] - (tie - 0.010 * np.cos(np.radians(d)) + 0.020), 0)
    go = np.where((S[:, 2] < mid[1]) & (S[:, 1] < tie + 0.07), np.maximum(r - most, 0), 0)
    S[:, [0, 2]] -= (S[:, [0, 2]] - mid) * (go / r)[:, None]
    out['purse'] = purse(on, cloth)
    arms = wear.tree((V[:13380], b['F'][(share('forearm.L', 'hand.L', 'forearm.R', 'hand.R')[b['F']] > 0.3).all(1)]))
    for k, s in enumerate('LR'):
        out['band' + s] = band(arms, J, s, k)
        out['band' + s].W = np.tile(row('forearm.' + s), (len(out['band' + s].V), 1))
    out['staff'] = staff(size, J)
    out['staff'].W = np.tile(row('hand.R'), (len(out['staff'].V), 1))
    legs = [names.index(n + s) for n in ('thigh.', 'shin.', 'foot.') for s in 'LR']
    WA = lent(a['X'], None, V, W, skin & (share('pelvis', 'spine', 'chest', 'thigh.L', 'thigh.R') > 0.95), 10)
    WA[:, names.index('pelvis')] += WA[:, legs].sum(1)
    WA[:, legs] = 0
    WA = evened(WA, wear.edges(a['quads']), 60)
    near = cKDTree(a['X'])
    for n in ('apron', 'pocket'):
        out[n].W = WA[near.query(out[n].V)[1]]
    out['straps'].W = lent(out['straps'].V, None, V, W, trunk, 12)
    out['belt'].W = lent(out['belt'].V, None, V, W, trunk, 12)
    out['purse'].W = np.tile(row('pelvis'), (len(out['purse'].V), 1))
    for n, p in out.items():
        print('GEAR', n, len(p.V), 'corners', len(p.T), 'triangles')
    return out


def main(figure, body_, tunic_, apron_, look):
    import show
    b, t, a = dict(np.load(body_)), np.load(tunic_), dict(np.load(apron_))
    X, Q = (t['X'], t['quads']) if 'X' in t.files else (t['tunic.V'], t['tunic.T'])
    names, W = [str(n) for n in b['names']], b['W']
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    size = dict((n, p) for n, _, p in json.load(open(figure))['bones'])['head'][1] / 1.53
    out = pieces(b, J, lambda *q: W[:, [names.index(i) for i in q]].sum(1), X, Q, a, size)
    grey = {'staff': 0.42, 'straps': 0.24, 'belt': 0.20, 'bandL': 0.22, 'bandR': 0.22, 'purse': 0.26, 'pocket': 0.33}
    things = [dict(V=b['V'][:13380], F=b['F'], color=(0.40,) * 3), dict(V=X, F=Q, color=(0.62,) * 3, rough=0.95)] + [dict(V=p.V, F=p.T, color=(grey.get(n, 0.30),) * 3, rough=0.8) for n, p in out.items()]
    show.shots(things, look, [(10, 2.6, 0.95, 45), (110, 2.6, 0.95, 45), (185, 2.6, 0.95, 45), (12, 1.0, 1.15, 45), (185, 1.0, 1.15, 45), (-20, 0.75, 1.05, 45, -0.05, 0.15)], (900, 900))


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])