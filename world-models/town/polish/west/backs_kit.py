# What the yards behind the taverns and the field are made with: cloth on a line, thatch and shingle, nailed crates, straw, rope, stakes, a hen's
# parts, field stones. Each shape is modelled once and laid many times (square.lay). Lengths in metres, y up.
import math

import bpy  # noqa: F401
import numpy as np

import flora
import sculpt
import tkit
from polish import market, square, walls
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

lay, once, size, span = square.lay, square.made, square.size, square.span
thing, bar, sheet = market.thing, market.bar, market.sheet
WORN, GREY, RED, DARK, IRON, ROPE, STRAW = 'stone-wood-worn', 'stone-wood-grey', 'stone-wood-red', 'stone-timber-dark', 'stone-iron', 'stone-rope', 'stone-straw'


def near(r, a, b):
    return a + (b - a) * r.random()


def gathered(mats, ways=12, grid=128):
    """The same things set down in at most so many ways round, those alike together: a file packs a list whose turns repeat to a third. Where each
    stands is kept, to a part of a metre."""
    if len(mats) < 12:
        return mats
    A = np.array(mats, dtype=np.float64)
    T = A[:, :3, :3].reshape(len(A), 9)
    pick = [0]
    far = np.linalg.norm(T - T[0], axis=1)
    while len(pick) < min(ways, len(A)):
        pick.append(int(np.argmax(far)))
        far = np.minimum(far, np.linalg.norm(T - T[pick[-1]], axis=1))
    near_ = np.argmin(np.linalg.norm(T[:, None, :] - T[pick][None, :, :], axis=2), axis=1)
    A[:, :3, :3] = A[pick][near_][:, :3, :3]
    A[:, :3, 3] = np.round(A[:, :3, 3] * grid) / grid
    return [A[i] for i in np.lexsort((A[:, 2, 3], A[:, 0, 3], near_))]


def lots(m, mat, proto, mats, layer='shell', ways=12, grid=128):
    lay(m, mat, proto, gathered(mats, ways, grid), layer)


class Lay(market.Lay):
    """The market's, which lays what there is much of in a few ways round."""

    def done(self):
        for (layer, mat, what), mats in self.at.items():
            self.m.add(mat, tkit.scatter(market.made(what), mats if what in ('post', 'plank', 'lath', 'cord', 'ring') else gathered(mats, 10)), layer)


def curve(pts, n=3):
    return [tuple(p) for p in sculpt.curve([np.array(p, dtype=float) for p in pts], n)]


# -- cloth on a line: its line is y = 0, along x, and it hangs down

def cloth(f, nu, nv, thick=0.007, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    """A cloth of two faces a thread's breadth apart, shaded round: f(u, v) gives each of its points. Its hem is too thin to have a face of its own."""
    P = np.array([[f(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv) for j in range(nv + 1)] for i in range(nu + 1)], dtype=np.float64)
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    V, L, C = skin((P + n * thick / 2).tolist())
    W = (P - n * thick / 2).reshape(-1, 3)
    A = V[L.reshape(-1, 4)]
    if float((np.cross(A[:, 1] - A[:, 0], A[:, 3] - A[:, 0]) * np.repeat(n[:-1, :-1].reshape(-1, 3), 1, axis=0)).sum()) < 0:
        L = L.reshape(-1, 4)[:, ::-1].ravel()
    back = L.reshape(-1, 4)[:, ::-1].ravel()
    return square.skins([square.soft(tkit.Geo(V, L, C)), square.soft(tkit.Geo(W, back, C))])


def linen(wide, fall, pegs=2, folds=3.0, deep=0.030, seed=0, nu=22, nv=8, wind=0.05, thick=0.007, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    """A cloth pinned along its upper edge: the edge dips from peg to peg, folds run down from the pegs and open toward the hem, and the air leans on it."""
    r = tkit.rng(('linen', seed))
    p = [r.random() * TAU for _ in range(6)]

    def at(u, v):
        s = u * (pegs - 1)
        dip = 4 * (s - math.floor(s)) * (1 - s + math.floor(s))
        held = (1 - dip) ** 3 * (1 - v) ** 2
        pleat = math.sin(TAU * folds * u + p[0] + 0.9 * math.sin(3.0 * u + p[1]) + 0.7 * v) + 0.38 * math.sin(TAU * folds * 2.2 * u + p[2] - 0.6 * v)
        x = (u - 0.5) * wide * (1 - 0.05 * v ** 1.5) + 0.012 * v * math.sin(4 * v + p[3])
        y = 0.012 - 0.030 * dip * (1 - v) - fall * v * (1 + 0.018 * math.sin(5 * u + p[4])) + 0.012 * v * pleat
        return x, y, 0.014 * held + deep * (0.18 + 0.82 * v ** 0.8) * pleat + wind * (v * v + 0.25 * math.sin(math.pi * v)) * (0.7 + 0.3 * math.sin(2 * u + p[5]))
    return cloth(at, nu, nv, thick, u0, u1, v0, v1)


def thrown(wide, front, back, folds=2.6, deep=0.026, seed=0, nu=12, thick=0.010, u0=0.0, u1=1.0, v0=0.0, v1=1.0, nv=7):
    """A blanket thrown over the line, no pegs: it breaks over the rope and hangs down both sides, the back shorter than the front."""
    r = tkit.rng(('thrown', seed))
    p = [r.random() * TAU for _ in range(5)]
    whole = front + back

    def at(u, v):
        d = v * whole - back                                            # along the cloth from the rope, the front's way
        t = abs(d) / max(front, back)
        side = 0.020 * math.tanh(d / 0.03)
        pleat = math.sin(TAU * folds * u + p[0] + 0.8 * math.sin(2.6 * u + p[1])) + 0.35 * math.sin(TAU * folds * 1.9 * u + p[2])
        y = 0.018 - math.sqrt(d * d + 0.0004) * (1 + 0.02 * math.sin(4 * u + p[3])) + 0.02 - 0.05 * u * (1 if d > 0 else -1) * t
        return (u - 0.5) * wide * (1 - 0.06 * t), y, side + (deep * t * pleat + 0.02 * t * t) * (1 if d > 0 else 0.7)
    return cloth(at, nu, nv, thick, u0, u1, v0, v1)


def gown(half, long, sleeve, neck=0.10, seed=0, seg=14, part=None):
    """A tunic pinned by its shoulders: a body with a front and a back, two hanging sleeves, a dipped neck. part: only a stripe of its front, a
    hair proud, as wide as (from, to) of its half width."""
    r = tkit.rng(('gown', seed))
    p = [r.random() * TAU for _ in range(4)]

    def ring(v, proud=0.0):
        w = half * (0.92 + 0.30 * v)
        deep = 0.022 + 0.045 * v
        out = []
        for k in range(seg):
            a = TAU * k / seg
            c, s = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(c) ** 0.7, c)
            fold = 0.020 * v ** 0.7 * math.sin(3.4 * TAU * x / (2 * half) + p[0] + (1.7 if s < 0 else 0.0) + 0.8 * v)
            y = -long * v * (1 + 0.02 * math.sin(3 * x / half + p[1])) - neck * (1 - v) ** 6 * max(0.0, 1 - (x / (0.52 * half)) ** 2) * (1.0 if s > 0 else 0.55)
            out.append((x, y, (deep + proud) * math.copysign(abs(s) ** 0.8, s) + fold + 0.03 * v * v))
        return out
    rows = (0.0, 0.06, 0.20, 0.50, 1.0)
    if part:
        a, b = part
        lines = []
        for v in rows:
            body = [q for q in ring(v, 0.004)[1:seg // 2]][::-1]
            xs, zs, ys = [q[0] for q in body], [q[2] for q in body], [q[1] for q in body]
            lines.append([(x, float(np.interp(x, xs, ys)), float(np.interp(x, xs, zs)) + e) for x, e in ((a * half * (0.92 + 0.30 * v), 0.003), (b * half * (0.92 + 0.30 * v), 0.003), (b * half * (0.92 + 0.30 * v), -0.006), (a * half * (0.92 + 0.30 * v), -0.006))])
        return loft(lines)
    body = loft([ring(v) for v in rows])
    arms = []
    for s in (-1, 1):
        rings = []
        for i in range(2):
            t = i / 1
            x, y = s * (half * 0.86 + sleeve * 0.42 * t), -0.02 - sleeve * 0.94 * t
            rings.append([(x + s * (0.070 + 0.018 * t) * math.cos(a) * 0.9, y + 0.040 * math.cos(a), 0.004 + (0.020 + 0.010 * t) * math.sin(a) + 0.008 * t * math.sin(3 * a + p[2])) for a in [TAU * k / 7 for k in range(7)]])
        arms.append(loft(rings))
    return join(body, *arms)


def sock(leg=0.26, foot=0.17, wide=0.052):
    """A knitted sock hung by its top, flat, its toe turned out along +x."""
    way = curve([(0, 0, 0), (0.002, -leg * 0.55, 0.004), (0.006, -leg * 0.95, 0), (0.05, -leg * 1.16, 0), (foot * 0.75, -leg * 1.22, 0), (foot, -leg * 1.23, 0)], 2)
    n = len(way)
    rings = []
    for i, p in enumerate(way):
        d = np.array(way[min(i + 1, n - 1)]) - np.array(way[max(i - 1, 0)])
        d /= np.linalg.norm(d)
        q = wide * (1.0 + 0.16 * math.sin(math.pi * i / (n - 1)) - (0.45 if i == n - 1 else 0.0) + (0.10 if i == 0 else 0))
        side = np.array([-d[1], d[0], 0])
        rings.append([tuple(np.array(p) + side * q * math.cos(a) + np.array([0, 0, 0.014 * math.sin(a)])) for a in [TAU * k / 10 for k in range(10)]])
    return loft(rings)


def tail_warmer(long=1.05, r=0.075, part=None):
    """What a dragon's tail goes into: a long knitted cone, hung by its mouth. part: its (from, to) alone, a hair wider, for a stripe."""
    a, b = part or (0.0, 1.0)
    rings = []
    for i in range(3 if part else 9):
        t = a + (b - a) * i / (2 if part else 8)
        q = r * (1 - 0.86 * t) * (1.0 + 0.05 * math.sin(9 * t)) + (0.0025 if part else 0)
        rings.append([(q * math.cos(k) + 0.10 * t * t, -long * t, 0.55 * q * math.sin(k) + 0.03 * math.sin(3 * t)) for k in [TAU * j / 12 for j in range(12)]])
    return loft(rings)


def cape(part=None):
    """A small folk's cloak with its hood, pinned by the hood's peak and one shoulder."""
    def skirt(u, v):
        w = (0.10 + 0.24 * v ** 0.7) * (2 * u - 1)
        return w, -0.20 - 0.52 * v - 0.03 * math.cos(2.2 * (2 * u - 1)) * v, 0.028 * (0.3 + v) * math.sin(TAU * 2.6 * u + 1) + 0.03 * v
    if part:
        return sheet(skirt, 14, 1, 0.014, v0=0.93, v1=1.0)
    hood = loft([[(q * math.cos(a) * 0.9 + dx, y + 0.02 * math.cos(a), q * 0.55 * math.sin(a)) for a in [TAU * k / 10 for k in range(10)]] for q, y, dx in ((0.008, 0.01, 0.0), (0.045, -0.035, 0.0), (0.082, -0.10, -0.004), (0.095, -0.17, 0), (0.105, -0.215, 0.0))])
    return tkit.merge([sheet(skirt, 14, 5, 0.008), geo(hood)])


def dolly():
    """A clothes peg split from one stick: a round head, two legs with the line between them at y = 0."""
    legs = [prism([(s * 0.0022, -0.058), (s * 0.0105, -0.054), (s * 0.0100, 0.020), (s * 0.0022, 0.006)], -0.006, 0.006, 'z') for s in (-1, 1)]
    return join(*legs, lathe([(0.0095, 0.014), (0.0095, 0.034), (0, 0.045)], 5))


def wrung(seed, bend=0.6):
    """A cloth wrung out and dropped: a rope of three turns of cloth, bent, its ends sprung open. 0.5 m long."""
    n, seg, rings = 7, 8, []
    r = tkit.rng(('wrung', seed))
    c = [r.random() * TAU for _ in range(2)]
    for i in range(n + 1):
        t = i / n
        a = bend * math.pi * (t - 0.5)
        mid = np.array([0.24 * math.sin(a) / max(0.4, bend) * 1.1, 0.036 + 0.020 * math.sin(5 * t + c[0]), 0.26 * (1 - math.cos(a))])
        d = np.array([math.cos(a), 0, math.sin(a)])
        side = np.array([-d[2], 0, d[0]])
        open_ = 1 + 0.75 * max(0.0, abs(2 * t - 1) - 0.72) / 0.28
        ring = []
        for k in range(seg):
            b = TAU * k / seg
            q = 0.036 * open_ * (1 + 0.26 * math.cos(3 * b + 9.5 * t + c[1]) + (0.12 * math.cos(5 * b) if open_ > 1 else 0))
            ring.append(tuple(mid + side * q * math.cos(b) + np.array([0, q * math.sin(b) * 0.85, 0])))
        rings.append(ring)
    return loft(rings)


def suds():
    """A raft of bubbles on water at y = 0, about 1 m across: half balls, crowded in the middle."""
    r, out = tkit.rng('suds'), []
    for k in range(15):
        d = 0.46 * math.sqrt((k + 0.3) / 15)
        q = (0.19 - 0.20 * d) * near(r, 0.62, 1.15)
        out.append(move(lathe([(q, -0.02), (0.80 * q, 0.60 * q), (0, 0.98 * q)], 6), d * math.sin(2.4 * k), 0, d * math.cos(2.4 * k)))
    return square.soft(geo(join(*out)))


# -- wood

def stick_():
    """A pole 1 m long and 1 m in radius for a matrix to draw out: cut from a hedge, so not quite round nor straight."""
    return loft([[(q * math.sin(a) + 0.3 * math.sin(3 * y), y, q * math.cos(a) + 0.3 * math.sin(5 * y + 1)) for a in [TAU * k / 5 + 0.3 * y for k in range(5)]] for y, q in ((0, 1.05), (0.45, 1.0), (1.0, 0.82))])


def poles(m, mat, pairs, r, layer='shell'):
    """Round sticks from a to b: pairs of points, r one radius or one a stick."""
    lay(m, mat, once('w-stick', stick_), [span(a, b, r if isinstance(r, float) else r[k]) for k, (a, b) in enumerate(pairs)], layer)


def shingle(k):
    """A split shingle, its butt at z = 0 and its head up the roof at -z: thicker at the butt, its end not square, its face riven in a few lines."""
    r = tkit.rng(('shingle', k))
    w, long, cols = 0.5, 1.0, []
    for i in range(6):
        x = -w + 2 * w * i / 5
        e, y = 0.10 * (r.random() - 0.5), 0.060 + 0.022 * (r.random() - 0.5) * 2 * (i % 2)
        cols.append([(x, 0, e), (x, y, e - 0.02), (x, y * 0.55, -long), (x, 0, -long)])
    return loft(cols)


def shingled(m, mats, M, x0, x1, down, wide=0.17, rows=6, seed=0, layer='shell', high=0.42):
    """A slope of shingles in courses. M: the ridge's middle at the origin, the slope falling along +z, x along the ridge."""
    r, laid = tkit.rng(('shingled', seed)), {}
    n = round((x1 - x0) / wide)
    step = (x1 - x0) / n
    for j in range(rows):
        z = down * (j + 1) / rows
        for i in range(n + (j % 2)):
            x = x0 + step * (i + (0.0 if j % 2 else 0.5))
            w = step * near(r, 0.86, 0.97) * (0.55 if j % 2 and i in (0, n) else 1.0)
            x += (0.25 * step if i == 0 else -0.25 * step if i == n else 0) if j % 2 else 0
            slip = 0.10 if j and r.random() < 0.03 else 0.0
            up = min(high, z + 0.01)
            T = M @ shift(x, 0.012 + 0.004 * r.random(), z + 0.02 * r.random() + slip) @ rot('y', near(r, -1.5, 1.5) + 40 * slip) @ rot('x', 3.4) @ size(w, high, up * near(r, 0.94, 1.02))
            laid.setdefault((mats[int(r.random() * len(mats))], int(r.random() * 2)), []).append(T)
    for (mat, k), Ts in laid.items():
        lots(m, mat, once('w-shingle-%d' % k, shingle, k), Ts, layer)


def crate_(w=0.72, h=0.42, d=0.52):
    """A crate nailed up of sawn slats, a finger's gap between them, none quite level: (wood, nail heads, boards of its floor)."""
    r, wood, nails = tkit.rng('w-crate'), [], []
    post = 0.019
    for sx in (-1, 1):
        for sz in (-1, 1):
            wood.append(block(sx * (w / 2 - 0.030) - post, sx * (w / 2 - 0.030) + post, 0.0, h - 0.004, sz * (d / 2 - 0.030) - post, sz * (d / 2 - 0.030) + post, bevel=0))
    for k in range(3):
        y0 = 0.012 + (h - 0.012) * k / 3
        y1 = y0 + h / 3 - 0.020
        for s in (-1, 1):
            a, b = 0.005 * (r.random() - 0.5), 0.005 * (r.random() - 0.5)
            wood.append(loft([[(x, y0 + q, s * d / 2 - 0.007), (x, y1 + q, s * d / 2 - 0.007), (x, y1 + q, s * d / 2 + 0.007), (x, y0 + q, s * d / 2 + 0.007)] for x, q in ((-w / 2 - 0.007, a), (w / 2 + 0.007, b))]))
            wood.append(loft([[(s * w / 2 - 0.007, y0 + q, z), (s * w / 2 - 0.007, y1 + q, z), (s * w / 2 + 0.007, y1 + q, z), (s * w / 2 + 0.007, y0 + q, z)] for z, q in ((-d / 2 + 0.008, b), (d / 2 - 0.008, a))]))
            for x in (-w / 2 + 0.030, w / 2 - 0.030):
                nails += [place(x + 0.006 * (r.random() - 0.5), y0 + (y1 - y0) * t, s * (d / 2 + 0.006), 0 if s > 0 else 180) for t in (0.5,)]
            for z in (-d / 2 + 0.030, d / 2 - 0.030):
                nails += [place(s * (w / 2 + 0.006), y0 + (y1 - y0) * 0.5, z, 90 * s)]
    wood += [block(-w / 2, w / 2, 0.008, 0.020, -d / 2 + d * k / 4 + 0.005, -d / 2 + d * (k + 1) / 4 - 0.005, bevel=0) for k in range(4)]
    head = square.soft(tkit.Geo(np.array([(0.0068, 0, 0), (0, 0.0068, 0), (-0.0068, 0, 0), (0, -0.0068, 0), (0, 0, 0.0038)]), np.array([0, 1, 4, 1, 2, 4, 2, 3, 4, 3, 0, 4]), np.full(4, 3)))
    return geo(join(*wood)), square.skins([head.xf(M) for M in nails])


def crates(m, laid, layer='shell'):
    """Crates: laid is [(material, 4x4)]. Every one the same crate, turned end for end by where it stands."""
    if 'w-crate' not in square._made:
        square._made['w-crate'], square._made['w-crate-nails'] = crate_()
    by = {}
    for mat, M in laid:
        by.setdefault(mat, []).append(M)
    for mat, Ms in by.items():
        lay(m, mat, square._made['w-crate'], Ms, layer)
    lay(m, IRON, square._made['w-crate-nails'], [M for _, M in laid], layer)


def crate_lid(w=0.74, d=0.54):
    """Lying flat, its battens under it."""
    return join(*[block(-w / 2, w / 2, 0.018, 0.031, -d / 2 + d * k / 4 + 0.004, -d / 2 + d * (k + 1) / 4 - 0.004, bevel=0) for k in range(4)], *[block(s * w * 0.36 - 0.03, s * w * 0.36 + 0.03, 0.0, 0.018, -d / 2 + 0.03, d / 2 - 0.03, bevel=0) for s in (-1, 1)])


def stencil(outline, slats=((0.014, 0.128), (0.148, 0.262), (0.281, 0.395))):
    """A mark brushed through a plate on a crate's face, z = 0 the slats' face: outline(y) gives the runs of paint at a height, and none where the
    slats part."""
    out = []
    for lo, hi in slats:
        ys = np.linspace(lo, hi, 5)
        for run in range(max(len(outline(y)) for y in ys)):
            cut = [(y, outline(y)[run]) for y in ys if len(outline(y)) > run]
            if len(cut) > 1:
                out.append(prism([(a, y) for y, (a, _) in cut] + [(b, y) for y, (_, b) in cut[::-1]], 0.0, 0.0012, 'z'))
    return join(*out)


def amphora_mark(y):
    t = (y - 0.075) / 0.27
    if not 0 <= t <= 1:
        return []
    half = float(np.interp(t, (0, 0.10, 0.45, 0.66, 0.76, 0.90, 0.93, 1.0), (0.010, 0.022, 0.062, 0.050, 0.020, 0.018, 0.034, 0.034)))
    if 0.60 < t < 0.90:                                                   # its handles
        return [(-half, half), (half + 0.018, half + 0.030), (-half - 0.030, -half - 0.018)]
    return [(-half, half)]


def ring_mark(y):
    d = (y - 0.205) / 0.105
    if abs(d) >= 1:
        return []
    out, inner = 0.105 * math.sqrt(1 - d * d), 0.075
    e = (y - 0.205) / inner
    return [(-out, -inner * math.sqrt(1 - e * e)), (inner * math.sqrt(1 - e * e), out), (-0.012, 0.012)] if abs(e) < 1 else [(-out, out)]


# -- straw, rope, sacks

def reeds(k):
    """A bundle of thatch as a course is laid with it: its butts at z = 0, ragged, its tops under the course above at -z. 0.46 m broad, 0.6 m long."""
    r, cols, n = tkit.rng(('reeds', k)), [], 8
    for i in range(n + 1):
        x = -0.23 + 0.46 * i / n
        e = 0.060 * (r.random() - 0.5) + 0.020 * math.sin(1.7 * i + k)
        t = 0.084 + 0.014 * (-1) ** i + 0.010 * (r.random() - 0.5) - 0.018 * (abs(2 * i / n - 1) ** 4)
        cols.append([(x, 0.0, e - 0.012), (x, t, e), (x, 0.012, -0.62)])
    return tkit.Geo(*skin(cols))


def skin(cols):
    """Rows of points joined into an open skin: what is under a bundle nobody sees."""
    n = len(cols[0])
    V = np.array([p for c in cols for p in c], dtype=np.float64)
    L = [k for i in range(len(cols) - 1) for j in range(n - 1) for k in (n * i + j, n * i + n + j, n * i + n + j + 1, n * i + j + 1)]
    return V, np.array(L, dtype=np.int64), np.full(len(L) // 4, 4, dtype=np.int64)


def thatched(m, M, x0, x1, down, rows, seed=0, mat=STRAW, layer='shell', thick=1.0, eave=0.05):
    """A slope of thatch in courses. M: the ridge's middle at the origin, the slope falling along +z, x along the ridge."""
    r, laid = tkit.rng(('thatched', seed)), [[], []]
    n = round((x1 - x0) / 0.39)
    for j in range(rows):
        z = down * (j + 1) / rows + (eave if j == rows - 1 else 0)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5 + 0.22 * (r.random() - 0.5)) / n
            laid[int(r.random() * 2)].append(M @ shift(x, 0.020 * r.random(), z + 0.035 * (r.random() - 0.5)) @ rot('y', near(r, -4, 4)) @ rot('x', 4.0 + 2 * r.random()) @ size(near(r, 0.95, 1.12) * (-1 if r.random() < 0.0 else 1), thick * near(r, 0.88, 1.18), near(r, 0.96, 1.1) * min(1.0, (z + 0.06) / 0.62)))
    for k, Ms in enumerate(laid):
        lots(m, mat, once('w-reeds-%d' % k, reeds, k), Ms, layer, 14)


def tuft(seed=0, count=8, long=0.32, high=0.08):
    """A handful of straw fallen anyhow about the origin."""
    r, out = tkit.rng(('tuft', seed)), []
    for _ in range(count):
        a, d, b, ln = r.random() * TAU, 0.45 * long * r.random(), r.random() * TAU, long * near(r, 0.5, 1.0)
        x, z = d * math.sin(a), d * math.cos(a)
        out.append(tube([(x - ln / 2 * math.sin(b), 0.004 + high * 0.6 * r.random(), z - ln / 2 * math.cos(b)), (x + ln / 2 * math.sin(b), 0.004 + high * r.random(), z + ln / 2 * math.cos(b))], 0.0036, 3, caps=False))
    return join(*out)


def strewn(m, spots, layer='shell', mat=STRAW):
    """Straw lying about: spots (x, y, z, size)."""
    r = tkit.rng(('strewn', len(spots), round(spots[0][0], 2)))
    lots(m, mat, once('w-tuft', tuft), [place(x, y, z, 360 * r.random(), (s, s * near(r, 0.7, 1.2), s)) for x, y, z, s in spots], layer)


def straw_bed():
    """What a crate is packed with: a metre each way, humped, its middle at y = 0."""
    b = block(-0.5, 0.5, -0.12, 0, -0.5, 0.5, bevel=0.03)
    tkit.dice(b, 0.34)
    return square.soft(geo(flora.rough(b, 0.075, 6.0, 3)))


def knot():
    """An overhand knot in a rope 1 cm thick, two ends out of it."""
    return tube([(0.028 * (math.sin(t) + 1.6 * math.sin(2 * t)) * 0.45, 0.028 * (math.cos(t) - 1.6 * math.cos(2 * t)) * 0.45, -0.011 * math.sin(3 * t)) for t in np.linspace(0, TAU, 13)], 0.0095, 3, caps=False)


def sack_tied():
    """A sack two thirds full of grain, tied at the neck: it sags on its foot, its corners stand out, pleats run in to the cord."""
    prof = ((0.0, -0.01), (0.22, -0.01), (0.292, 0.10), (0.285, 0.25), (0.205, 0.43), (0.055, 0.558), (0.110, 0.650), (0.0, 0.60))

    def change(k, a, q, y):
        pleat = max(0.0, (y - 0.30) / 0.25) if y < 0.6 else 1.0
        q *= 1 + 0.055 * math.cos(2 * a + 0.5) + 0.030 * math.sin(3 * a + 9 * y) + 0.095 * min(1.0, pleat) * math.cos(9 * a + 2 * math.sin(2 * a))
        y += 0.018 * math.sin(2 * a + 1) * min(1.0, y / 0.2) + (0.022 * math.cos(9 * a) if y > 0.6 else 0)
        return q, y
    return square.soft(square.whirl(prof, 18, change))


def neck_cord():
    """Three turns of twine round a sack's neck and the bow it is tied in."""
    ends = [tube([(0.045, 0.566, 0.02), (0.075 + 0.02 * s, 0.560 + 0.03 * s, 0.05), (0.10, 0.52 - 0.03 * s, 0.045 + 0.02 * s)], 0.0055, 3, caps=False) for s in (-1, 1)]
    return join(*[move(market.torus(0.055, 0.0125, 9, 3), 0, y, 0) for y in (0.565,)], *ends)


def bale_of_goods():
    """Goods sewn in sacking and corded, 0.70 by 0.62 by 0.74: it swells between the cords, its ends folded over."""
    rings, xs = [], (-0.35, -0.335, -0.21, -0.17, -0.13, 0.0, 0.13, 0.17, 0.21, 0.335, 0.35)
    n = len(xs)
    for i, x in enumerate(xs):
        tight = 0.030 * (math.exp(-((x + 0.17) / 0.035) ** 2) + math.exp(-((x - 0.17) / 0.035) ** 2))
        end = 0.055 if i in (0, n - 1) else 0.016 if i in (1, n - 2) else 0.0
        ring = []
        for k in range(16):
            a = TAU * (k + 0.5) / 16
            c, s = math.cos(a), math.sin(a)
            belly = 1 + 0.02 * math.sin(3 * a + 11 * x) + 0.012 * math.sin(7 * a - 17 * x)
            ring.append((x, 0.31 + (0.31 - tight - end) * math.copysign(abs(s) ** 0.42, s) * belly, (0.37 - tight - end) * math.copysign(abs(c) ** 0.42, c) * belly))
        rings.append(ring)
    return square.creased(geo(loft(rings)), 60)


def amphora():
    """An empty wine jar 0.86 m high, pointed at the foot, two handles on its long neck."""
    body = square.soft(square.whirl([(0, 0.0), (0.028, 0.005), (0.032, 0.07), (0.118, 0.24), (0.150, 0.42), (0.128, 0.55), (0.062, 0.63), (0.045, 0.70), (0.044, 0.80), (0.064, 0.82), (0.062, 0.86), (0.036, 0.845), (0, 0.76)], 13, lambda k, a, q, y: (q, y)))
    return square.skins([body, *[square.soft(geo(tube([(s * 0.044, 0.79, 0), (s * 0.095, 0.80, 0), (s * 0.118, 0.73, 0), (s * 0.110, 0.585, 0)], 0.0125, 4, caps=False))) for s in (-1, 1)]])


def jug():
    """A pitcher 0.29 m high, its lip drawn out to pour, a strap of a handle."""
    def lip(k, a, q, y):
        return q * (1 + (0.35 * math.exp(-(math.atan2(math.sin(a), math.cos(a)) / 0.45) ** 2) if y > 0.27 else 0)), y
    body = square.soft(square.whirl([(0, 0), (0.052, 0.002), (0.094, 0.085), (0.096, 0.145), (0.038, 0.232), (0.053, 0.290), (0.030, 0.265), (0, 0.22)], 12, lip))
    return square.skins([body, square.soft(geo(tube([(0, 0.262, -0.036), (0, 0.292, -0.078), (0, 0.255, -0.112), (0, 0.150, -0.090)], 0.0095, 4, caps=False)))])


def pail():
    """A pail of eleven staves, 0.24 m high, hollow."""
    n = 11
    rings = [[(q * math.sin(TAU * k / n), y, q * math.cos(TAU * k / n)) for k in range(n)] for q, y in ((0.110, 0.0), (0.134, 0.235), (0.121, 0.235), (0.100, 0.03))]
    return loft(rings)


def pail_iron():
    """Its two hoops and its bail."""
    n = 11
    hoops = [loft([[(q * math.sin(TAU * k / n), y, q * math.cos(TAU * k / n)) for k in range(n)] for q, y in ((r - 0.004, h - 0.011), (r + 0.004, h - 0.011), (r + 0.004, h + 0.011), (r - 0.004, h + 0.011))], caps=False) for r, h in ((0.115, 0.05), (0.129, 0.19))]
    return join(*hoops, tube([(0.136 * math.cos(a), 0.205 + 0.10 * math.sin(a), 0) for a in np.linspace(0, math.pi, 8)], 0.0060, 3, caps=False))


# -- hay

def hay_bale():
    """Hay tied in a bale, 1.0 by 0.45 by 0.6: drawn in under its two cords."""
    rings, r = [], tkit.rng('hay-bale')
    for x, tight in ((-0.50, 0.03), (-0.27, 0.0), (-0.22, 0.028), (-0.17, 0.0), (0.17, 0.0), (0.22, 0.028), (0.27, 0.0), (0.50, 0.03)):
        ring = []
        for k in range(12):
            a = TAU * (k + 0.5) / 12
            c, s = math.cos(a), math.sin(a)
            j = 0.022 * (r.random() - 0.5)
            ring.append((x + 0.03 * (r.random() - 0.5), 0.225 + (0.225 - tight + j) * math.copysign(abs(s) ** 0.36, s), (0.30 - tight + j) * math.copysign(abs(c) ** 0.36, c)))
        rings.append(ring)
    return square.creased(geo(loft(rings)), 60)


def bale_cords():
    out = []
    for x in (-0.22, 0.22):
        rim = [(0.225 + 0.206 * math.copysign(abs(math.sin(a)) ** 0.36, math.sin(a)), 0.281 * math.copysign(abs(math.cos(a)) ** 0.36, math.cos(a))) for a in [TAU * (k + 0.5) / 12 for k in range(12)]]
        rim.append(rim[0])
        out.append(tkit.Geo(*skin([[(x - 0.010, y, z), (x + 0.010, y, z)] for y, z in rim])))
    g = tkit.merge(out)
    mid = g.V[g.L.reshape(-1, 4)].mean(axis=1) - np.array([0, 0.225, 0])
    A = g.V[g.L.reshape(-1, 4)]
    n = np.cross(A[:, 1] - A[:, 0], A[:, 3] - A[:, 0])
    return g if float((n[:, 1:] * mid[:, 1:]).sum()) > 0 else tkit.Geo(g.V, g.L.reshape(-1, 4)[:, ::-1].ravel(), g.C)


# -- stones and moss

def field_stone(k):
    """A stone out of a field, about a metre each way: seven rough sides, a flat bed and a top the plough has rounded. Nothing under it."""
    r, rings = tkit.rng(('field-stone', k)), []
    out = [near(r, 0.86, 1.10) for _ in range(7)]
    for y, q in ((-0.46, 0.44), (0.10, 0.52), (0.44, 0.34)):
        rings.append([(q * out[j] * near(r, 0.95, 1.06) * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)), y + near(r, -0.05, 0.05), q * out[j] * near(r, 0.95, 1.06) * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a))) for j, a in enumerate([TAU * (i + 0.3 * r.random()) / 7 for i in range(7)])])
    g = geo(loft(rings))
    keep = [i for i, f in enumerate(np.split(g.L, np.cumsum(g.C)[:-1])) if g.V[f][:, 1].max() > -0.3]
    faces = np.split(g.L, np.cumsum(g.C)[:-1])
    return square.creased(tkit.Geo(g.V, np.concatenate([faces[i] for i in keep]), g.C[keep]), 52)


def cushion():
    """Moss in a cushion 1 m across on y = 0, its edge lobed and thin."""
    return square.soft(square.whirl([(0, 0.26), (0.62, 0.19), (1.0, -0.03)], 9, lambda k, a, q, y: (q * (1 + 0.24 * math.sin(3 * a + 1) + 0.10 * math.sin(5 * a)), y)))


# -- a hen

def hen_body(kind=0):
    """A hen's body about her own middle, breast toward +z: a deep breast, a hollow back, a rump that lifts to the tail."""
    rows = ((-0.165, 0.052, 0.020, 0.028), (-0.135, 0.026, 0.050, 0.055), (-0.080, 0.004, 0.078, 0.082), (-0.015, -0.008, 0.092, 0.098), (0.055, -0.006, 0.088, 0.096), (0.110, 0.012, 0.068, 0.078), (0.150, 0.036, 0.036, 0.044), (0.168, 0.050, 0.008, 0.010))
    return square.soft(geo(loft([[(w * math.sin(a), y + (h if math.cos(a) > 0 else h * 1.08) * math.cos(a), z) for a in [TAU * k / 14 for k in range(14)]] for z, y, w, h in rows])))


def feathers(rows, across, long, wide, seed=0, thick=0.0025):
    """Feathers lying lapped on a flat patch in x and z, tips toward -z: a wing's coverts."""
    r, out = tkit.rng(('feathers', seed)), []
    for j in range(rows):
        n = across - (j % 2)
        for i in range(n):
            x, z = wide * ((i + 0.5) / n - 0.5), long * (0.5 - (j + 0.4) / rows)
            w, ln = 0.62 * wide / n, long / rows * 1.6
            lift = 0.004 * (rows - j)
            tip = near(r, 0.9, 1.1)
            out.append(prism([(x - w, z), (x + w, z), (x + 0.75 * w, z - 0.7 * ln * tip), (x, z - ln * tip), (x - 0.75 * w, z - 0.7 * ln * tip)], lift, lift + thick, 'y'))
    return join(*out)


def wing():
    """A folded wing against a hen's side, its shoulder forward and its long feathers crossed over the rump. Its outside is toward +x."""
    out, r = [], tkit.rng('wing')
    lines = [((0.082, -0.002), (0.010, 0.040)), ((0.060, -0.018), (-0.070, 0.036)), ((0.040, -0.028), (-0.110, 0.030)), ((0.020, -0.036), (-0.135, 0.022)), ((0.000, -0.040), (-0.150, 0.012))]      # each long feather, (z, y) from its root to its tip
    for k, ((z0, y0), (z1, y1)) in enumerate(lines):
        w = 0.024 - 0.001 * k
        d = np.array([z1 - z0, y1 - y0])
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        q = lambda t, s: (z0 + d[0] * t + n[0] * w * s, y0 + d[1] * t + n[1] * w * s)
        x = 0.086 - 0.0028 * k
        ring = [q(0, -0.8), q(0.45, -1), q(0.85, -0.7), q(1.0, 0), q(0.85, 0.7), q(0.45, 1), q(0, 0.8)]
        bow = lambda z: x - 1.3 * max(0.0, abs(z + 0.01) - 0.03) ** 2 - 0.10 * max(0.0, -z - 0.06)
        out.append(loft([[(bow(z) + e, y, z) for z, y in ring] for e in (0.0, -0.005)]))
    coverts = lathe([(0, 0), (0.030, 0.002), (0.052, 0.008), (0.040, 0.018), (0, 0.022)], 9)      # the shoulder
    out.append(move(turn(turn(coverts, 'z', -90), 'x', 25), 0.074, 0.006, 0.045))
    return join(*out)


def plumes(tall=1.0, count=6):
    """A tail: feathers in a pointed tent, fanned up and back from its root at the origin."""
    out = []
    for s in (-1, 1):
        for k in range(count):
            a = math.radians(12 + 13 * k)                               # from upright back toward level
            ln, w = 0.150 * (1 - 0.055 * k) * tall, 0.017
            root, x = np.array([-0.004 * k, 0.0]), s * (0.002 + 0.0038 * k)
            d, n = np.array([-math.sin(a), math.cos(a)]), np.array([math.cos(a), math.sin(a)])
            bend = lambda t: 0.040 * t * t * tall * (1.0 if tall > 1.2 else 0.25)
            pts = [(0.0, 0.5), (0.35, 0.9), (0.75, 1.0), (0.95, 0.55), (1.0, 0.0), (0.95, -0.55), (0.75, -1.0), (0.35, -0.9), (0.0, -0.5)]
            ring = [root + d * ln * t + n * w * v - np.array([bend(t), bend(t) * 0.8]) for t, v in pts]
            out.append(loft([[(x + e + s * 0.02 * (q[1] / 0.15), q[1], q[0]) for q in ring] for e in (0.0, 0.0022)]))
    return join(*out)


def hen_neck(way, r0=0.058, r1=0.024):
    """Neck and hackles along a way of points, with the head at its end."""
    pts = curve(way, 3)
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        t = i / (n - 1)
        d = np.array(pts[min(i + 1, n - 1)]) - np.array(pts[max(i - 1, 0)])
        d /= np.linalg.norm(d)
        up = np.cross(d, (1, 0, 0))
        q = r0 + (r1 - r0) * t ** 0.7
        rings.append([tuple(np.array(p) + np.array([1, 0, 0]) * q * 0.92 * math.cos(a) * (1 + 0.05 * (-1) ** k) + up * q * math.sin(a) * (1 + 0.05 * (-1) ** k)) for k, a in enumerate([TAU * j / 12 for j in range(12)])])
    return square.soft(geo(loft(rings)))


def hen_head():
    """A head looking along +z about its own middle: skull and cheeks."""
    return square.soft(geo(loft([[(w * math.sin(a), y + h * math.cos(a), z) for a in [TAU * k / 10 for k in range(10)]] for z, y, w, h in ((-0.030, 0.0, 0.010, 0.012), (-0.018, 0.002, 0.022, 0.025), (0.0, 0.003, 0.0235, 0.026), (0.018, 0.0, 0.017, 0.019), (0.029, -0.003, 0.009, 0.010))])))


def comb(tall=1.0):
    """A comb of five points and two wattles, for hen_head()."""
    pts = [(-0.034, 0.018)]
    for k in range(5):
        z = -0.030 + 0.014 * k
        pts += [(z, 0.024 + (0.022 + 0.008 * math.sin(math.pi * k / 4)) * tall), (z + 0.008, 0.027 + 0.006 * tall)]
    pts += [(0.030, 0.014), (0.0, 0.016)]
    drops = [move(lathe([(0, -0.026 * tall), (0.0075, -0.018 * tall), (0.0050, -0.004), (0, 0)], 6), s * 0.007, -0.014, 0.020) for s in (-1, 1)]
    return join(prism(pts, -0.0032, 0.0032, 'x'), *drops)


def beak():
    return loft([[(w * math.sin(a), y + h * math.cos(a), z) for a in [TAU * k / 6 for k in range(6)]] for z, y, w, h in ((0.026, -0.003, 0.0075, 0.008), (0.038, -0.004, 0.005, 0.0055), (0.050, -0.009, 0.001, 0.001))])


def hen_leg():
    """One leg from under the feathers down to its toes on y = 0; the thigh is feathered: see hen_thigh()."""
    toes = [tube([(0, 0.010, 0.0), (0.020 * math.sin(a) * 1.0, 0.009, 0.020 * math.cos(a)), (0.046 * math.sin(a) * k, 0.002, 0.046 * math.cos(a) * k)], [0.0056, 0.0046, 0.0018], 4) for a, k in ((0, 1.1), (0.75, 1.0), (-0.75, 1.0), (math.pi, 0.7))]
    return join(tube([(0, 0.105, -0.012), (0, 0.055, -0.004), (0, 0.008, 0.0)], [0.0062, 0.0055, 0.0065], 6), *toes)


def hen_thigh():
    return square.soft(geo(lathe([(0, 0), (0.011, 0.004), (0.026, 0.040), (0.036, 0.085), (0.020, 0.120), (0, 0.125)], 9)))


# -- leaves, fruit: few faces, for there are many of them

VINE = ((0.0, 0.0), (0.50, 0.08), (0.34, 0.36), (0.50, 0.70), (0.0, 1.0))
IVY = ((0.0, 0.0), (0.42, 0.10), (0.25, 0.32), (0.40, 0.62), (0.0, 1.0))
OVAL = ((0.0, 0.0), (0.24, 0.24), (0.24, 0.60), (0.0, 1.0))


def balls(spots, long=1.0):
    """Fruit in a bunch or a heap as one shape: spots (x, y, z, radius), each an eight-sided thing shaded as the ball it stands for."""
    one = tkit.Geo(np.array([(1, 0, 0), (0, long, 0), (0, 0, 1), (-1, 0, 0), (0, -long, 0), (0, 0, -1)], dtype=np.float64), np.array([0, 1, 2, 2, 1, 3, 3, 1, 5, 5, 1, 0, 0, 2, 4, 2, 3, 4, 3, 5, 4, 5, 0, 4])[::-1].copy(), np.full(8, 3))
    g = square.soft(one)
    if float((g.N[:3].sum(axis=0) * g.V[g.L[:3]].sum(axis=0)).sum()) < 0:
        g = square.soft(tkit.Geo(one.V, one.L[::-1].copy(), one.C))
    return square.skins([g.xf(shift(x, y, z) @ rot('y', 77 * k) @ rot('x', 31 * k) @ size(q)) for k, (x, y, z, q) in enumerate(spots)])


def heap_of(count, r, q, high=0.12, long=1.0):
    """Fruit heaped in a basket r across half its width, its rim at y = 0."""
    return balls([(r * math.sqrt((k + 0.4) / count) * math.sin(2.4 * k), high * (1 - (k + 0.4) / count) + 0.2 * q * math.sin(5 * k), r * math.sqrt((k + 0.4) / count) * math.cos(2.4 * k), q * (0.9 + 0.2 * math.sin(3 * k) ** 2)) for k in range(count)], long)


def leek():
    """A leek's white and green shank, 0.3 m high."""
    return square.soft(geo(lathe([(0.017, 0.0), (0.016, 0.16), (0.024, 0.30), (0, 0.29)], 5)))


def leek_top():
    """Its leaves: seven straps fanned and bent over, each seen from both sides."""
    out = []
    for k in range(7):
        a, lean, ln = 0.35 * (-1) ** k + math.pi * (k % 2), 0.16 * k + 0.10, 0.30 + 0.05 * (k % 3)
        c, s, w = math.cos(a), math.sin(a), 0.020
        way = [(0.012 * k * 0.4 + ln * t * math.sin(lean * (0.5 + 0.9 * t)), 0.22 + 0.012 * k + ln * t * math.cos(lean * (0.4 + 0.9 * t)), w * (1 - 0.95 * t * t)) for t in (0, 0.5, 1.0)]
        P = [[(d * c - e * s, y, d * s + e * c) for e in (-half, half)] for d, y, half in way]
        V, L, C = skin(P)
        out += [tkit.Geo(V, L, C), tkit.Geo(V, L.reshape(-1, 4)[:, ::-1].ravel(), C)]
    return tkit.merge(out)
