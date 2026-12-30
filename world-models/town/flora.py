# What grows: cypress, stone pine, olive, box, vines, flowers and, after hours, lit mushrooms.
# Each tree is built once per seed and stands in its own frame on y = 0.
#
# A tree at the boards' detail is sculpted (sculpt.py): its crown is a solid, sow() sets leaves over that solid's
# skin as one mesh (Leafage), and its wood is grown to meet them. The form is from photographs: a cypress is many
# upright flames pressed into one, a stone pine flat pads of needles on bare forked limbs, an old olive a bole of
# several twisted stems grown together.
import math

import bpy  # noqa: F401
import bmesh
import numpy as np
from mathutils import Vector, noise

import sculpt
import tkit
from tkit import TAU, ball, geo, join, lathe, loft, move, tube, web


def rough(bm, amount, scale=1.0, seed=0.0):
    seed = seed if isinstance(seed, (int, float)) else tkit.h(seed)
    """Push every vertex along its normal by a noise of where it is: takes the lathe out of a
    lathed shape and gives foliage its lumps."""
    bm.normal_update()
    for v in bm.verts:
        n = noise.noise(Vector((v.co.x * scale + seed * 13.1, v.co.y * scale + seed * 7.3, v.co.z * scale - seed * 3.7)))
        v.co += v.normal * amount * n
    return bm


def clump(points, sub=2, amount=0.18, scale=1.4, seed=0.0):
    seed = seed if isinstance(seed, (int, float)) else tkit.h(seed)
    """Foliage: balls at (x, y, z, radius, squash) roughened into one canopy."""
    parts = []
    for i, (x, y, z, r, sq) in enumerate(points):
        b = ball(r, (0, 0, 0), 1 if web() else sub, (1, sq, 1))
        rough(b, r * amount * 2, scale / max(0.4, r), seed + i)
        parts.append(move(b, x, y, z))
    return join(*parts)


def spray(leaves=6, width=0.3, lean=0.75, seed=0):
    """A tuft of leaves about its own foot, a metre long toward +y (the site's shader lights a leaf by how far up it
    is): each leaf a flat four-sided splinter, so it shows from both sides and a tree's outline is made of leaves."""
    rr = tkit.rng(('spray', leaves, seed))
    V, L = [], []
    for k in range(leaves):
        a = TAU * (k + 0.6 * rr.random()) / leaves
        t = lean * (0.35 + 0.8 * rr.random()) if k else 0.1
        ln, w = 0.7 + 0.3 * rr.random(), width * (0.8 + 0.5 * rr.random())
        d = Vector((math.sin(a) * math.sin(t), math.cos(t), math.cos(a) * math.sin(t)))
        s = d.cross(Vector((math.cos(a), 0.35, -math.sin(a)))).normalized()
        n = d.cross(s)
        b = len(V)
        V += [d * 0.02, d * ln * 0.5 + s * w + n * w * 0.35, d * ln * 0.5 - s * w + n * w * 0.35, d * ln]
        L += [b, b + 1, b + 2, b, b + 3, b + 1, b, b + 2, b + 3, b + 1, b + 3, b + 2]
    return tkit.Geo(np.array([tuple(v) for v in V], dtype=np.float64), np.array(L, dtype=np.int64), np.full(leaves * 4, 3, dtype=np.int64))


def card(w=0.64, n=2):
    """n upright cards crossed on their middle line, a metre tall: what the shader cuts a sprig, a tongue of fire or a thread of
    water out of. Which way across it is, it reads off the card, so two cross square and one lies along x."""
    V, L = [], []
    for k in range(n):
        dx, dz = (w / 2, 0.0) if k == 0 else (0.0, w / 2)
        V += [(-dx, 0, -dz), (dx, 0, dz), (dx, 1, dz), (-dx, 1, -dz)]
        L += [4 * k + i for i in (0, 1, 2, 0, 2, 3)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(2 * n, 3, dtype=np.int64))


def outward(p, n, scale, turn_):
    """The 4x4 that stands a spray at p, its +y along n."""
    n = Vector(n).normalized()
    t = n.orthogonal().normalized()
    b = n.cross(t)
    c, s = math.cos(turn_), math.sin(turn_)
    x, z = (t * c + b * s) * scale, (b * c - t * s) * scale
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, n * scale, z, p
    if np.linalg.det(M[:3, :3]) < 0:
        M[:3, 2] *= -1
    return M


def foliage(crown, count, size=1.0, seed=0, droop=0.0, n=2):
    """Sprays set over a canopy of balls (as clump() takes them): count over them all, by their size, none inside a neighbour."""
    rr, cards = tkit.rng(('foliage', seed)), n
    area = [r * r for *_, r, _ in crown]
    mats, tries = [], 0
    while len(mats) < count and tries < count * 12:
        tries += 1
        x, y, z, r, sq = rr.choices(crown, area)[0]
        u, a = 1.0 - 1.75 * rr.random(), rr.random() * TAU
        c = math.sqrt(max(0.0, 1.0 - u * u))
        n = Vector((c * math.sin(a), u, c * math.cos(a)))
        q_ = 0.56 + 0.42 * rr.random()
        p = Vector((x + n.x * r * q_, y + n.y * r * sq * q_, z + n.z * r * q_))
        if any(((p.x - q[0]) / q[3]) ** 2 + ((p.y - q[1]) / (q[3] * q[4])) ** 2 + ((p.z - q[2]) / q[3]) ** 2 < 0.8 for q in crown):
            continue
        d = Vector((n.x + 0.5 * (rr.random() - 0.5), n.y / sq * 0.6 + 0.25 - droop + 0.5 * (rr.random() - 0.5), n.z + 0.5 * (rr.random() - 0.5)))
        mats.append(outward(p, d, size * (0.7 + 0.7 * rr.random()), rr.random() * TAU))
    return tkit.scatter(card(n=cards), mats)


class Leafage(tkit.Geo):
    """A crown's leaves: cards the site's shader cuts leaves out of, all of one tree in one mesh, so that a tree is laid whole
    and its leaves are fetched once. By triangle corner, N is the way out of the crown there, not the card's own; K is the
    crevice shade, the share of open sky, a tone, and which corner of its card it is with the card's number (corner + 4 * 0..63)."""
    __slots__ = ('N', 'K')

    def __init__(self, V, L, N, K):
        super().__init__(V, L, np.full(len(L) // 3, 3, dtype=np.int64))
        self.N, self.K = N, K

    def xf(self, M):
        M = np.array(M, dtype=np.float64)
        N = self.N @ np.linalg.inv(M[:3, :3])
        return Leafage(self.V @ M[:3, :3].T + M[:3, 3], self.L, N / np.linalg.norm(N, axis=1)[:, None], self.K)


def unit(A):
    return A / np.maximum(np.linalg.norm(A, axis=-1, keepdims=True), 1e-9)


def sow(crown, count, size, way, wide=1.0, seed=0, step=0.16, reach=0.5, sink=0.12, swing=50.0, keep=None):
    """count cards over a crown (a sculpt.Field), each size(point) metres tall and wide times as broad, rooted a little under
    its skin and growing along way(points, normals). swing: how far, in degrees, a card may turn from facing outward.
    keep(points, normals): 0 to 1, how likely leaves are there."""
    r = np.random.default_rng(int(tkit.rng(('sow', seed)).random() * 2 ** 31))
    V, _ = sculpt.nets(crown, step)
    N = unit(sculpt.slope(crown, V, step))
    if keep is not None:
        some = r.random(len(V)) < keep(V, N)
        V, N = V[some], N[some]
    order = np.concatenate([r.permutation(len(V)) for _ in range(count // len(V) + 1)])[:count]
    P, N = V[order] + r.normal(0, step * 0.35, (count, 3)), N[order]
    under = sink * (r.random(count) * 2.2 - 0.7)                         # some stand proud and break the outline, some fill behind
    shade = np.mean([np.clip(crown.d((P + N * d).astype(np.float32)) / d, 0, 1) for d in (0.3 * reach, 0.7 * reach, 1.4 * reach)], axis=0)
    shade = np.clip(shade * (1.0 - 0.9 * np.maximum(under, 0) / max(sink * 1.5, 1e-6) * 0.6), 0.0, 1.0)
    P = P - N * under[:, None]
    up = unit(way(P, N) + r.normal(0, 0.16, (count, 3)))
    side = unit(np.cross(up, N))
    a = np.radians(swing) * (r.random(count) * 2 - 1)
    side = side * np.cos(a)[:, None] + np.cross(up, side) * np.sin(a)[:, None]
    tall = np.array([size(p) for p in P]) * (0.72 + 0.56 * r.random(count))
    X, Y = side * (tall * wide / 2)[:, None], up * tall[:, None]
    C = np.stack([P - X, P + X, P + X + Y, P - X + Y], axis=1).reshape(-1, 3)
    bow = np.stack([unit(N - 0.45 * side), unit(N + 0.45 * side)] * 2, axis=1)[:, [0, 1, 1, 0]].reshape(-1, 3)      # a card takes the light as a rounded tuft would
    K = np.zeros((count * 4, 4))
    K[:, 0] = np.repeat(np.round((0.30 + 0.70 * shade) * 31) * 8, 4)
    K[:, 1] = np.repeat(np.round((0.45 + 0.55 * shade) * 15) * 17, 4)
    K[:, 2] = np.repeat(128 + np.round((r.random(count) - 0.5) * 6) * 8, 4)
    K[:, 3] = np.tile(np.arange(4), count) + 4 * np.repeat(r.integers(0, 64, count), 4)
    L = (np.arange(count)[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])).ravel()
    return Leafage(C, L, bow[L], np.clip(K, 0, 255)[L])


def ruffled(field, deep, size, seed):
    """A crown's skin in lumps."""
    return field.shifted(lambda P: deep * sculpt.noise(P, size, seed) + 0.5 * deep * sculpt.noise(P, size * 0.42, seed + 3))


def bole(path, radii, seed, seg=16, ridges=5, deep=0.12, twist=0.0, flare=0.35, fine=3):
    """An upright trunk: smooth along its path, its sides in ridges that wind round it, its foot spread into roots."""
    s0 = tkit.h(seed) / 15.0
    pts = [np.array(p) for p in sculpt.curve(path, fine)]
    rad = sculpt.along(radii, len(pts))
    rings = []
    for i, (p, r) in enumerate(zip(pts, rad)):
        u = i / (len(pts) - 1)
        ring = []
        for k in range(seg):
            a = TAU * k / seg
            w = a + twist * u + s0
            lobe = math.cos(ridges * w + 0.9 * math.sin(2 * w + s0))
            q = r * (1 + deep * lobe * (1 - 0.35 * u) + 0.5 * deep * noise.noise(Vector((3 * math.sin(a), 6 * u + s0, 3 * math.cos(a)))))
            q += r * flare * max(0.0, 1 - u / 0.22) ** 2 * (0.55 + 0.45 * lobe)
            ring.append((p[0] + q * math.sin(a), p[1], p[2] + q * math.cos(a)))
        rings.append(ring)
    return geo(loft(rings))


def limb(path, radii, seg=6, fine=3):
    """A limb or a twig: a smooth bar through its points, open at both ends, which are inside something."""
    pts = [tuple(p) for p in sculpt.curve(path, fine)]
    return geo(tube(pts, sculpt.along(radii, len(pts)), seg, caps=False))


def trunk_(path, radii, seed, knots=0.03):
    """The web boards' trunk."""
    return rough(tube(path, radii, 11), knots, 2.2, seed)


def cypress(h=9.0, seed=0):
    m = tkit.Model('cypress-%s' % (seed,))
    r = tkit.rng(('cyp', seed))
    w = h * (0.074 + 0.012 * r.random())

    def wide_at(t):
        """The whole tree's half width, t of the way up it: full from a third of the way, drawn out to a point."""
        t = min(1.0, max(0.0, t))
        return w * (0.66 + 0.34 * min(1.0, t / 0.30) ** 0.8) * (1.0 if t < 0.34 else max(0.0, 1.0 - ((t - 0.34) / 0.66) ** 1.9))
    if web():
        n = 6
        body = lathe([(0, h * 0.08)] + [(max(0.02, wide_at(i / n)), h * (0.08 + 0.92 * i / n)) for i in range(n + 1)] + [(0, h * 1.01)], 8)
        m.add('stone-leaf-cypress', rough(body, w * 0.2, 1.1, seed))
        m.add('stone-bark', trunk_([(0, -0.1, 0), (0.0, 0.12, 0), (0.01, h * 0.06, 0), (0.02, h * 0.13, 0)], [w * 0.36, w * 0.24, w * 0.2, w * 0.17], seed))
        return m

    def flame(a, y0, y1, off, thick):
        """One upright flame of the crown, at bearing a, off of the tree's half width out from its middle."""
        pts, rad = [], []
        for k in range(8):
            u = k / 7
            y = y0 + (y1 - y0) * u
            e = wide_at(y / h)
            d = e * off * (0.72 + 0.28 * math.sin(math.pi * min(1.0, u * 1.25)))
            pts.append((d * math.sin(a + 0.25 * u), y, d * math.cos(a + 0.25 * u)))
            rad.append(max(0.035, thick * w * (0.45 + 0.55 * min(1.0, u / 0.35)) * (1 - max(0.0, (u - 0.35) / 0.65) ** 1.7)))
        return sculpt.path(pts, rad)
    flames = [flame(0, h * 0.06, h * 0.985, 0.04, 0.54)]
    n = 13
    for k in range(n):
        u = k / (n - 1)
        y0 = h * (0.022 + 0.53 * u ** 1.15)
        flames.append(flame(k * 2.39996 + 0.5 * r.random(), y0, min(h * 0.95, y0 + h * (0.44 - 0.12 * u + 0.08 * r.random())), 0.60, 0.45 - 0.06 * u))
    crown = ruffled(sculpt.blend(0.07, *flames), 0.045, 0.34, tkit.h(seed)).shifted(lambda P: 0.060 * sculpt.noise(P * np.array([1, 0.14, 1], dtype=np.float32), 0.27, 21))      # furrows, that run up it
    m.add('stone-frond-cypress', sow(crown, 1050, lambda p: h * 0.043 * (1.0 - 0.42 * max(0.0, p[1] / h - 0.35) / 0.65), lambda P, N: np.array([0, 1.0, 0]) + N * [0.24, 0.05, 0.24], wide=0.84, seed=('cyp', seed), step=0.13, reach=0.34, sink=0.07, swing=24))
    m.add('stone-leaf-cypress', sculpt.mould(crown.shifted(lambda P: 0.15 + 0.13 * P[:, 1] / h), 0.17, 760))
    m.add('stone-bark', bole([(0, -0.15, 0), (0.0, h * 0.02, 0), (0.02, h * 0.05, 0), (0.02, h * 0.11, 0)], [w * 0.36, w * 0.29, w * 0.24, w * 0.09], seed, 14, 4, 0.16, 0.8, 0.5, 2))
    return m


def stone_pine(h=11.0, seed=0):
    m = tkit.Model('pine-%s' % (seed,))
    r = tkit.rng(('pine', seed))
    lean = (r.random() - 0.5) * 1.2
    if web():
        pts = [(0, -0.2, 0), (lean * 0.15, h * 0.3, 0.1), (lean * 0.5, h * 0.55, 0.0), (lean, h * 0.72, 0.0)]
        m.add('stone-bark', trunk_([pts[0], (0.02, 0.35, 0), *pts[1:]], [0.62, 0.42, 0.34, 0.28, 0.24], seed))
        top, spread, crown = Vector(pts[-1]), h * 0.34, []
        for k in range(5):
            a, d = TAU * k / 5 + r.random() * 0.4, spread * (0.35 + 0.55 * r.random())
            tip = top + Vector((d * math.sin(a), h * (0.1 + 0.06 * r.random()), d * math.cos(a)))
            m.add('stone-bark', tube([top - Vector((0, 0.3, 0)), top + (tip - top) * 0.5 + Vector((0, h * 0.04, 0)), tip], [0.17, 0.11, 0.05], 7))
            crown.append((tip.x, tip.y + 0.3, tip.z, spread * (0.40 + 0.2 * r.random()), 0.58))
        m.add('stone-leaf-pine', clump([*crown, (top.x, top.y + h * 0.15, top.z, spread * 0.66, 0.6)], 1, 0.16, 1.6, seed))
        return m
    # The bole stands on a foot of roots, leans, and parts into two or three stems a little over half way up; each parts again, and
    # their ends fan out flat under one roof of needles. Grown as one solid, so nothing is a post with sticks in it.
    fork = Vector((lean * 0.75, h * 0.50, 0.10))
    R, pads, twigs, grown = h * 0.38, [], [], []

    def roof(d):
        """The umbrella's height d metres out from its middle."""
        return h * (0.905 - 0.115 * (d / R) ** 2.4)
    way = [(0, -0.25, 0), (0.05, h * 0.06, 0.02), (lean * 0.10, h * 0.20, 0.10), (lean * 0.42, h * 0.37, 0.02), tuple(fork)]
    line = [tuple(p) for p in sculpt.curve(way, 4)]
    grown.append(sculpt.path(line, sculpt.along([0.46, 0.35, 0.305, 0.285, 0.27], len(line))))
    for k in range(6):                                                  # its roots, some short, one long
        a, d = TAU * (k + 0.55 * r.random()) / 6, 0.62 + 0.55 * r.random()
        s, c = math.sin(a), math.cos(a)
        grown.append(sculpt.path([(0.16 * s, 0.62, 0.16 * c), (0.36 * s, 0.20, 0.36 * c), (d * s * 0.8, 0.03, d * c * 0.8), (d * 1.25 * s + 0.1 * c, -0.14, d * 1.25 * c)], [0.20, 0.17, 0.105, 0.05]))
    stems = []
    for k in range(3):
        a = TAU * k / 3 + 0.5 * r.random() + 0.3
        d, low = R * (0.26 + 0.10 * r.random()), Vector((0, -h * 0.045 * k, 0))
        end = Vector((fork.x + d * math.sin(a), h * (0.665 + 0.025 * r.random()), fork.z + d * math.cos(a)))
        mid = (fork + low).lerp(end, 0.45) + Vector((-0.10 * d * math.sin(a), 0.02 * h, -0.10 * d * math.cos(a)))
        stout = (0.205, 0.180, 0.155)[k]
        grown.append(sculpt.path([tuple(p) for p in sculpt.curve([fork + low - Vector((0, 0.35, 0)), fork + low, mid, end], 3)], sculpt.along([stout, stout, stout * 0.86, stout * 0.72], 10)))
        stems.append((end, a, stout * 0.72))
    for k, (end, a, stout) in enumerate(stems):
        for j in range(4):
            b = a + (-0.95, -0.25, 0.42, 1.05)[j] + 0.22 * (r.random() - 0.5)
            out = R * (0.50, 0.80, 0.66, 0.44)[(j + k) % 4] * (0.94 + 0.12 * r.random())
            tier = h * (0.012, -0.034, 0.0, -0.016)[(j + 2 * k) % 4]        # the crown is clouds of needles at several heights, not one lid
            hub = Vector((fork.x + out * math.sin(b), roof(out) - h * 0.078 + tier, fork.z + out * math.cos(b)))
            bend = end.lerp(hub, 0.45) + Vector((0, h * (0.012 - 0.030 * (out / R) ** 2), 0))
            grown.append(sculpt.path([tuple(p) for p in sculpt.curve([end, bend, end.lerp(hub, 0.72) + Vector((0, h * 0.004, 0))], 2)], sculpt.along([stout * 0.92, stout * 0.62, stout * 0.40], 5)))
            twigs.append(limb([end.lerp(hub, 0.66) + Vector((0, h * 0.004, 0)), hub.lerp(end, 0.10), hub + Vector((0, 0.10, 0))], [stout * 0.44, stout * 0.32, stout * 0.16], 5, 2))
            for i in range(4):
                c = b + TAU * (i + 0.4 * r.random()) / 4 + 0.6
                e = R * (0.17 + 0.09 * r.random())
                tip = hub + Vector((e * math.sin(c), 0, e * math.cos(c)))
                tip.y = roof(math.hypot(tip.x - fork.x, tip.z - fork.z)) - h * (0.036 + 0.010 * r.random()) + tier
                twigs.append(limb([hub.lerp(end, 0.12), hub.lerp(tip, 0.55) - Vector((0, 0.09, 0)), tip], [0.058, 0.040, 0.016], 3, 2))
                q = h * (0.066 + 0.026 * r.random())
                pads.append(sculpt.ell((tip.x, tip.y + 0.05, tip.z), (q * 0.94, q * 0.42, q * 0.94)))
            pads.append(sculpt.ell((hub.x, hub.y + h * 0.052, hub.z), (h * 0.084, h * 0.034, h * 0.084)))
    for k in range(5):                                                  # and the middle of the roof, over the fork
        a = TAU * k / 5
        pads.append(sculpt.ell((fork.x + 0.16 * R * math.sin(a), h * (0.872 + 0.014 * (k % 2)), fork.z + 0.16 * R * math.cos(a)), (h * 0.074, h * 0.034, h * 0.074)))
    r2 = tkit.rng(('pine-dead', seed))
    for k in range(9):                                                  # and thin crooked ones under the roof, long bare
        end, a, _ = stems[k % 3]
        b = a + 2.3 * (r2.random() - 0.5)
        foot_ = fork.lerp(end, 0.35 + 0.65 * r2.random())
        d = R * (0.24 + 0.30 * r2.random())
        tip = foot_ + Vector((d * math.sin(b), h * (0.015 + 0.075 * r2.random()), d * math.cos(b)))
        mid = foot_.lerp(tip, 0.5) + Vector((0.16 * r2.gauss(0, 1), -0.10 + 0.12 * r2.gauss(0, 1), 0.16 * r2.gauss(0, 1)))
        twigs.append(limb([foot_, mid, tip], [0.034, 0.021, 0.006], 3, 1))
        side = mid.lerp(tip, 0.3)
        twigs.append(limb([side, side.lerp(tip, 0.8) + Vector((0.22 * r2.gauss(0, 1), 0.16, 0.22 * r2.gauss(0, 1)))], [0.015, 0.004], 3, 1))
    crown = ruffled(sculpt.blend(0.05, *pads), 0.075, 0.46, tkit.h(seed))
    trunk = sculpt.blend(0.17, *grown)
    trunk = trunk.shifted(lambda P: 0.018 * sculpt.noise(P * np.array([1, 0.30, 1], dtype=np.float32), 0.16, 5) + 0.012 * sculpt.noise(P * np.array([1, 0.45, 1], dtype=np.float32), 0.07, 9))      # plates of bark, long ones
    m.add('stone-needle-pine', sow(crown.shifted(lambda P: np.full(len(P), 0.40, dtype=np.float32)), 200, lambda p: 0.66, lambda P, N: N * [0.5, 0.2, 0.5] + np.array([0, 0.45, 0]), wide=1.75, seed=('pine-in', seed), step=0.22, reach=0.40, sink=0.10, swing=80, keep=lambda P, N: np.clip(0.6 + 0.9 * N[:, 1], 0.25, 1.0)))      # what is behind the needles is more of them, larger and dark
    m.add('stone-needle-pine', sow(crown, 900, lambda p: 0.48, lambda P, N: N * [0.62, 0.35, 0.62] + np.array([0, 0.72, 0]), wide=1.28, seed=('pine', seed), step=0.18, reach=0.55, sink=0.13, swing=62, keep=lambda P, N: np.clip(0.92 + 0.55 * N[:, 1], 0.62, 1.0)))
    m.add('stone-bark', sculpt.mould(trunk, 0.058, 1900))
    m.add('stone-bark', tkit.merge(twigs))
    return m


def olive(h=5.5, seed=0, old=False):
    m = tkit.Model('olive-%s' % (seed,))
    r = tkit.rng(('olive', seed))
    girth = 0.5 if old else 0.26 if web() else 0.31
    pts = [(0, -0.2, 0), (0.12, h * 0.12, 0.05), (-0.08, h * 0.26, 0.12), (0.1, h * 0.4, 0.0)]      # a trunk that twists and divides
    fork = Vector(pts[-1])
    crown, wood, boughs = [], [], []
    for k in range(3 if web() else 5):
        a = TAU * k / 5 + r.random() * 0.6
        d = h * (0.26 + 0.16 * r.random())
        mid = fork + Vector((d * 0.5 * math.sin(a), h * 0.16, d * 0.5 * math.cos(a)))
        tip = fork + Vector((d * math.sin(a), h * (0.28 + 0.1 * r.random()), d * math.cos(a)))
        m.anchor('bough%d' % k, tip.x * 0.8, tip.y - 0.5, tip.z * 0.8)
        if web():
            wood.append(geo(tube([fork - Vector((0, 0.2, 0)), mid, tip], [girth * 0.55, girth * 0.34, girth * 0.16], 7)))
        else:                                                       # it leaves the bole low, and never runs straight
            crook = Vector((0.10 * h * math.sin(a + 1.6), 0.0, 0.10 * h * math.cos(a + 1.6))) * (0.5 - r.random()) * 1.2
            way = [fork + Vector((0.3 * girth * math.sin(a), -h * 0.10, 0.3 * girth * math.cos(a))), fork.lerp(mid, 0.55) + crook, mid - crook * 0.6, tip]
            wood.append(limb(way, [girth * 0.58, girth * 0.42, girth * 0.30, girth * 0.12], 8, 3))
            boughs.append(sculpt.path([way[0], way[0].lerp(way[1], 0.55), way[0].lerp(way[1], 0.95)], [girth * 0.66, girth * 0.55, girth * 0.40]))
        for j in range(2 if web() else 3):
            crown.append((tip.x + (r.random() - 0.5) * 1.2, tip.y + 0.2 + 0.5 * r.random(), tip.z + (r.random() - 0.5) * 1.2, h * (0.16 + 0.07 * r.random()), 0.7))
            if not web():                                           # a branch on into each, down to a twig
                x, y, z, q, _ = crown[-1]
                start = mid.lerp(tip, 0.45 + 0.2 * j)
                wood.append(limb([start, start.lerp(Vector((x, y, z)), 0.5) + Vector((0, 0.10, 0)), (x + 0.3 * (x - fork.x) * q, y + 0.30 * q, z + 0.3 * (z - fork.z) * q)], [girth * 0.17, girth * 0.10, 0.010], 4, 2))
    crown.append((fork.x, fork.y + h * 0.42, fork.z, h * 0.24, 0.7))
    if web():
        m.add('stone-bark', trunk_([pts[0], (0.02, 0.3, 0.0), *pts[1:]], [girth * 1.75, girth * 1.25, girth * 1.02, girth * 0.9, girth * 0.74], seed, 0.3 * girth))
        m.add('stone-bark', wood)
        m.add('stone-leaf-olive', clump([(x, y, z, q * 0.62, sq) for x, y, z, q, sq in crown], 1, 0.22, 2.2, seed))
        return m
    # The bole: stems wound round one another and grown together, open between them in places, on a foot of roots.
    stems, count, top = [], 7 if old else 5, h * 0.41
    for k in range(count):
        a0 = TAU * k / count + 0.4
        line, rad = [], []
        for j in range(9):
            u = j / 8
            a = a0 + (3.1 if old else 2.6) * u
            out = girth * (1.02 - 0.62 * math.sin(math.pi * min(1.0, 0.15 + 0.75 * u)) + 0.10 * math.sin(5 * u + 2 * k))
            c = Vector(pts[1]).lerp(Vector(pts[2]), min(1.0, 2 * u)).lerp(fork, max(0.0, 2 * u - 1))
            line.append((c.x + out * math.sin(a), -0.15 + (top + 0.15) * u, c.z + out * math.cos(a)))
            rad.append(girth * ((0.46 if old else 0.52) - 0.17 * u + 0.09 * math.sin(7 * u + 3 * k)))
        stems.append(sculpt.path(line, rad))
        stems.append(sculpt.path([(line[1][0], 0.30 * girth, line[1][2]), (line[0][0] * 2.1, 0.05, line[0][2] * 2.1), (line[0][0] * (3.0 + 0.7 * (k % 3)), -0.14, line[0][2] * (3.0 + 0.7 * (k % 2)))], [girth * 0.40, girth * 0.25, girth * 0.10]))
    trunk = sculpt.blend(girth * 0.075, *stems, *boughs)                 # and its boughs grown out of it
    hole = sculpt.ell((pts[2][0] + girth * 0.95 * math.sin(0.9), h * 0.16, pts[2][2] + girth * 0.95 * math.cos(0.9)), (girth * 0.36, girth * 1.20, girth * 0.60), (0, 52, 14))
    trunk = sculpt.carve(trunk, hole, 0.05).shifted(lambda P: girth * 0.07 * sculpt.noise(P * np.array([1, 0.35, 1], dtype=np.float32), girth * 0.42, 5))
    m.add('stone-bark-olive', sculpt.mould(trunk, 0.045 if old else 0.032, 4000 if old else 1950))
    m.add('stone-bark-olive', tkit.merge(wood))
    solid = ruffled(sculpt.blend(0.045, *[sculpt.ell((x, y, z), (0.95 * q, 0.95 * q * sq, 0.95 * q)) for x, y, z, q, sq in crown]), 0.10, 0.36, tkit.h(seed))      # clumps, with sky between
    m.add('stone-sprig-olive', sow(solid, 1200 if old else 850, lambda p: 0.43, lambda P, N: N * [0.9, 0.6, 0.9] + np.array([0, 0.16, 0]), wide=0.84, seed=('olive', seed), step=0.15, reach=0.45, sink=0.20, swing=70, keep=lambda P, N: np.clip(0.90 + 0.5 * N[:, 1], 0.50, 1.0)))
    return m


def bush(r=0.6, seed=0, mat='stone-leaf-box'):
    rr = tkit.rng(('bush', seed))
    pts = [((rr.random() - 0.5) * r, r * 0.5 + rr.random() * r * 0.3, (rr.random() - 0.5) * r, r * (0.55 + 0.3 * rr.random()), 0.85) for _ in range(2 if web() else 4)]
    return clump(pts, 1, 0.2, 2.0, tkit.h(seed, 97))


def hedge(x0, x1, z0, z1, h=0.5, seed=0):
    """A clipped box hedge: a block with its faces roughened."""
    bm = tkit.block(x0, x1, 0, h, z0, z1, bevel=0.06)
    if not web():
        tkit.dice(bm, 0.25)
        rough(bm, 0.05, 6.0, tkit.h(seed, 31))
    return bm


def vine(path, seed=0, leaves=18):
    """A stem along a path and leaves off it."""
    rr = tkit.rng(('vine', seed))
    stem = tube(path, 0.03, 5)
    lf = []
    pts = [Vector(p) for p in path]
    for k in range(4 if web() else leaves):
        t = rr.random() * (len(pts) - 1)
        i = min(int(t), len(pts) - 2)
        p = pts[i].lerp(pts[i + 1], t - i)
        lf.append((p.x + (rr.random() - 0.5) * 0.3, p.y + (rr.random() - 0.5) * 0.3, p.z + (rr.random() - 0.5) * 0.3, 0.14 + 0.1 * rr.random(), 0.5))
    return stem, clump(lf, 1, 0.3, 3.0, tkit.h(seed, 53))


def mushroom(h=0.5, seed=0):
    """After hours: a cap that glows, on a pale stalk. Gives (stalk, cap, gills)."""
    rr = tkit.rng(('mush', seed))
    bend = (rr.random() - 0.5) * 0.3 * h
    stalk = tube([(0, 0, 0), (bend * 0.6, h * 0.5, 0), (bend, h * 0.9, 0)], [h * 0.11, h * 0.08, h * 0.07], 7)
    r = h * (0.45 + 0.25 * rr.random())
    cap = lathe([(0, h * 0.86), (r * 0.9, h * 0.86), (r, h * 0.9), (r * 0.86, h * 1.08), (r * 0.5, h * 1.22), (0, h * 1.27)], 8 if web() else 14)
    move(cap, bend, 0, 0)
    gills = lathe([(0, h * 0.8), (r * 0.82, h * 0.84), (r * 0.9, h * 0.86), (0, h * 0.86)], 8 if web() else 14)
    move(gills, bend, 0, 0)
    return stalk, cap, gills


def flower_bed(x0, x1, z0, z1, seed=0, register='day'):
    """What a garden bed holds. By day herbs, cabbages and flowers; after hours, mushrooms that give
    their own light. Gives [(material, shape)]."""
    rr = tkit.rng(('bed', seed, register))
    out = []
    n = int((x1 - x0) * (z1 - z0) * (1.2 if web() else 2.6))
    for _ in range(n):
        x, z = x0 + 0.25 + (x1 - x0 - 0.5) * rr.random(), z0 + 0.25 + (z1 - z0 - 0.5) * rr.random()
        if register == 'day':
            kind = rr.random()
            if kind < 0.4:
                out.append(('stone-leaf-box', move(ball(0.16 + 0.12 * rr.random(), (0, 0, 0), 1, (1, 0.7, 1)), x, 0.34, z)))
            elif kind < 0.75:
                hgt = 0.35 + 0.35 * rr.random()
                out.append(('stone-leaf-pine', tube([(x, 0.2, z), (x + 0.03, 0.2 + hgt, z)], 0.015, 4)))
                out.append((rr.choice(('stone-fruit-red', 'stone-fruit-gold', 'stone-fruit-plum', 'stone-cloth-cream')), move(ball(0.07 + 0.04 * rr.random(), (0, 0, 0), 1, (1, 0.6, 1)), x + 0.03, 0.22 + hgt, z)))
            else:
                out.append(('stone-leaf-olive', move(rough(ball(0.22 + 0.1 * rr.random(), (0, 0, 0), 1, (1, 1.1, 1)), 0.05, 5, rr.random() * 9), x, 0.42, z)))
        else:
            if rr.random() < 0.6:
                st, cap, gl = mushroom(0.25 + 0.75 * rr.random() ** 2, (seed, x, z))
                out.append(('stone-fur-white', move(st, x, 0.2, z)))
                out.append((rr.choice(('lit-cyan', 'lit-cyan', 'lit-magenta', 'lit-violet')), move(cap, x, 0.2, z)))
                out.append(('stone-fur-white', move(gl, x, 0.2, z)))
            else:
                out.append(('stone-leaf-box', move(ball(0.14 + 0.1 * rr.random(), (0, 0, 0), 1, (1, 0.6, 1)), x, 0.32, z)))
    return out
