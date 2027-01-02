# The forecourt's market: three stalls that are three trades, and the cart at the street's mouth.
#
#   0 cream    a lean-to on turned poles. By day a greengrocer who sells cheese; after hours an apothecary.
#   1 red      a ridge tent on a squared frame, over a painted counter with steps. By day a potter who sells glass; after hours lamps and curiosities.
#   2 violet   a pavilion on four painted poles, over a table with a cloth and a stand of three round trays. By day cloth, spices and
#              small wares; after hours tea and potions.
#
# A stall is built facing the side it is first seen from and set down by stall(): 0 and 2 are turned about, for the piazza lies behind
# them. What never changes (frame, table, shelves, the balance, the tray of cards) is 'shell'; cloths and goods are a register's own.
# Small things are modelled once (THINGS) and laid through Lay, varied by size, turn, tilt and material.
import math

import bmesh
import numpy as np
from mathutils import Vector, noise

import flora
import props
import tkit
from polish import square
from tkit import TAU, geo, join, lathe, loft, merge, move, place, rot, scatter, shift, tube, turn

THINGS, MADE = {}, {}


def thing(name, mat):
    """Names a function that models one small thing at true size, standing on y = 0, and what it is usually made of."""
    def keep(fn):
        THINGS[name] = (mat, fn)
        return fn
    return keep


def made(name):
    if name not in MADE:
        MADE[name] = outward(geo(THINGS[name][1]()))
    return MADE[name]


def outward(g):
    """A closed shape with its faces outward: a deep mouth with a narrow way in can be read as the outside (tkit.geo)."""
    turned_, i = 0.0, 0
    for c in g.C:
        f = g.V[g.L[i:i + c]]
        turned_ += sum(np.dot(f[0], np.cross(f[k], f[k + 1])) for k in range(1, c - 1))
        i += c
    return tkit.Geo(g.V, *tkit._flip(g.L, g.C)) if turned_ < 0 else g


class Lay:
    """Things set down in a model: gathered by what they are and what they are made of, and laid together at the end."""

    def __init__(self, m, seed):
        self.m, self.at, self.r = m, {}, tkit.rng(('market', seed))

    def put(self, what, x, y, z, yaw=None, size=1.0, mat=None, layer='day', rx=0.0, rz=0.0, M=None):
        s = (size, size, size) if isinstance(size, (int, float)) else size
        T = place(x, y, z, self.r.random() * 360 if yaw is None else yaw) @ rot('x', rx) @ rot('z', rz) @ np.diag([*s, 1.0])
        self.at.setdefault((layer, mat or THINGS[what][0], what), []).append(T if M is None else M @ T)

    def some(self, a, b):
        return a + (b - a) * self.r.random()

    def build(self, mat, shapes, layer='shell', M=None):
        """Timbers and other shapes of one material: sticks are laid, what is left is joined."""
        rest = []
        for q in shapes:
            if isinstance(q, Stick):
                self.at.setdefault((layer, mat, q.kind), []).append(q.M if M is None else M @ q.M)
            else:
                rest.append(q)
        if rest:
            g = geo(join(*rest))
            self.m.add(mat, g if M is None else g.xf(M), layer)

    def done(self):
        for (layer, mat, what), mats in self.at.items():
            self.m.add(mat, scatter(made(what), mats), layer)


# -- shapes

def bar(p0, p1, w, t, c=0.006, wear=0.0, step=None, seed=0, about=None, square=False):
    """A timber: whole and laid (stick) unless step cuts it."""
    return sawn(p0, p1, w, t, c, wear, step, seed, about, square) if step else stick(p0, p1, w, t, about)


def sawn(p0, p1, w, t, c=0.006, wear=0.0, step=None, seed=0, about=None, square=False):
    """A squared timber from p0 to p1, w across and t thick, its four long arrises planed off by c. wear nicks them; step cuts it, so that
    shade can fall along it. about is the way its thickness faces."""
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    up = Vector(about or ((0, 1, 0) if abs(d.y) < 0.8 else (0, 0, 1)))
    s = d.cross(up).normalized()
    n = s.cross(d)
    r = tkit.rng(('bar', seed, round(a.x, 3), round(a.y, 3), round(a.z, 3)))
    k = max(1, int((b - a).length / step)) if step else 1
    rings = []
    for i in range(k + 1):
        at = a + (b - a) * (i / k)
        ring = []
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            cc = c * (1.0 + wear * r.random())
            one, two = (sx * (w / 2 - cc), sy * t / 2), (sx * w / 2, sy * (t / 2 - min(cc, t * 0.4)))
            ring += [(sx * w / 2, sy * t / 2)] if square else [two, one] if sx * sy > 0 else [one, two]
        rings.append([at + s * u + n * v for u, v in ring])
    return loft(rings)


class Stick:
    """A squared timber that needs no cuts along it: one of two planed pieces a metre long, sized and turned into place (Lay.build)."""

    def __init__(self, M, kind):
        self.M, self.kind = M, kind


def stick(p0, p1, w, t, about=None):
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    s = d.cross(Vector(about or ((0, 1, 0) if abs(d.y) < 0.8 else (0, 0, 1)))).normalized()
    n = s.cross(d)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s * w, b - a, n * t, a
    if np.linalg.det(M[:3, :3]) < 0:
        M[:3, 0] *= -1
    return Stick(M, 'post' if 0.4 < w / t < 2.5 else 'plank' if w > t else 'lath')


def slat(x0, x1, y0, y1, z0, z1):
    return tkit.block(x0, x1, y0, y1, z0, z1, bevel=0)


def boards(x0, x1, z0, z1, y, count, t=0.034, seed=0, step=0.42):
    """A table's top: boards side by side, no two quite as long or as high, their edges worn; y is the upper face."""
    r = tkit.rng(('boards', seed))
    out, z = [], z0
    cut = [0.8 + 0.4 * r.random() for _ in range(count)]
    for k in cut:
        w = (z1 - z0) * k / sum(cut)
        a, b = x0 + 0.03 * r.random(), x1 - 0.03 * r.random()
        out.append(bar((a, y - t / 2 - 0.003 * r.random(), z + w / 2), (b, y - t / 2 - 0.003 * r.random(), z + w / 2), w - 0.004, t, 0.005, 1.6, step, (seed, k), None, k < len(cut) - 1))
        z += w
    return join(*out)


def sheet(f, nu, nv, thick=0.008, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    """Cloth: a surface f(u, v) given a thickness, closed all round."""
    P = np.array([[f(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv) for j in range(nv + 1)] for i in range(nu + 1)], dtype=np.float64)
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    V = np.concatenate([(P + n * thick / 2).reshape(-1, 3), (P - n * thick / 2).reshape(-1, 3)])
    m, L = (nu + 1) * (nv + 1), []
    at = lambda i, j: i * (nv + 1) + j
    for i in range(nu):
        for j in range(nv):
            q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            L += [q, [m + k for k in q[::-1]]]
    rim = [at(i, 0) for i in range(nu)] + [at(nu, j) for j in range(nv)] + [at(i, nv) for i in range(nu, 0, -1)] + [at(0, j) for j in range(nv, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        L.append([b, a, m + a, m + b])
    return geo(tkit.to_bm(tkit.Geo(V, np.array(L, dtype=np.int64).ravel(), np.full(len(L), 4, dtype=np.int64))))


def ribbed(profile, seg, wave):
    """A turned shape whose radius also changes round it: wave(angle, ring)."""
    rings = [[(r * wave(TAU * k / seg, i) * math.sin(TAU * k / seg), y, r * wave(TAU * k / seg, i) * math.cos(TAU * k / seg)) for k in range(seg)] for i, (r, y) in enumerate(profile)]
    return loft(rings)


def torus(R, r, seg=20, sides=5, at=(0, 0, 0)):
    return move(loft([[((R + r * math.cos(TAU * j / sides)) * math.sin(TAU * i / seg), r * math.sin(TAU * j / sides), (R + r * math.cos(TAU * j / sides)) * math.cos(TAU * i / seg)) for j in range(sides)] for i in range(seg)], loop=True), *at)


def sector(r, h, a0, a1, n, round_=0.012):
    """A wheel with a slice out of it, from a0 to a1 degrees."""
    edge = [(round_ * math.sin(a), round_ * math.cos(a)) for a in (math.pi * j / 6 for j in range(4))]                     # pressed in a hoop and turned on a shelf: soft edges, sides that swell a little
    prof = [(0, 0)] + [(r - 0.004 - round_ + s, round_ - c) for s, c in edge] + [(r, h / 2)] + [(r - 0.004 - round_ + c, h - round_ + s) for s, c in edge] + [(0, h + 0.003)]
    rings = [[(q * math.sin(a), y, q * math.cos(a)) for q, y in prof] for a in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1))]
    return loft(rings)


# -- small things both registers use

def planed(cx, cz):
    """A metre of timber standing on y = 0, a metre across: laid at its true section. Its arrises are planed off by cx and cz of that."""
    ring = []
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        pair = [(sx * 0.5, sz * (0.5 - cz)), (sx * (0.5 - cx), sz * 0.5)]
        ring += pair if sx * sz > 0 else pair[::-1]
    return loft([[(x, y, z) for x, z in ring] for y in (0.0, 1.0)])


@thing('post', 'stone-timber')
def _():
    return planed(0.13, 0.13)


@thing('plank', 'stone-timber')
def _():
    return planed(0.035, 0.22)


@thing('lath', 'stone-timber')
def _():
    return planed(0.22, 0.035)


@thing('cord', 'stone-rope')
def _():
    """A rope a metre long and a metre thick from y = 0, hanging a little to +z: laid at its true size."""
    return loft([[(0.5 * math.sin(TAU * j / 3), k / 5, 0.5 * math.cos(TAU * j / 3) + 12 * (k / 5) * (1 - k / 5)) for j in range(3)] for k in range(6)], caps=False)


@thing('wire', 'stone-bronze')
def _():
    return torus(1.0, 0.014, 26, 3)


@thing('apron', 'stone-cloth-brown')
def _():
    return sheet(lambda u, v: ((0.05 + 0.20 * min(1.0, v * 2.6) ** 0.8) * (2 * u - 1) * (1 - 0.05 * v), 0.015 - 0.66 * v - 0.03 * math.sin(math.pi * u) * (v > 0.9), -0.042 - (0.010 + 0.022 * v) * math.sin(u * 15 + 2 * v)), 12, 3, 0.004)

@thing('foot', 'stone-travertine')
def _():
    b = tkit.block(-0.13, 0.13, 0, 0.15, -0.13, 0.13, bevel=0.018)
    return flora.rough(b, 0.012, 9.0, 4)


def fieldstone():
    """A stone out of a field, longer than broad and lying on its flat: an egg with a blunt end, and nothing turned about it."""
    g = geo(tkit.ball(1.0, (0, 0, 0), 3))
    x, y, z = g.V.T
    blunt = 1 - 0.16 * x
    V = np.stack([0.158 * x, 0.070 + 0.070 * np.clip(y, -0.80, 1) * blunt, 0.108 * z * blunt + 0.014 * x * x], 1)
    dents = np.array([noise.noise(Vector(p * 13.0) + Vector((4.1, 0.7, 2.3))) + 0.45 * noise.noise(Vector(p * 31.0)) for p in V])
    g.V = V * (1 + 0.11 * dents[:, None] * np.array([1, 0.8, 1])) - np.array([0, 0.014, 0])
    return g


@thing('weight', 'stone-tufa')
def _():
    return fieldstone()


@thing('tied', 'stone-rope')
def _():
    """The rope about that stone: twice round its girth, once along it, and the knot where they cross. Laid on the stone as it is, not on the egg it was made of."""
    g = fieldstone()
    mid = np.array([0.0, 0.058, 0.0])
    A, B, C = (g.V[g.L.reshape(-1, 3)[:, k]] - mid for k in range(3))
    away = np.cross(B - A, C - A)

    def skin(d):
        """How far off the stone's skin is from its middle, that way."""
        t = (A * away).sum(1) / np.where(np.abs(away @ d) < 1e-12, 1e-12, away @ d)
        p = d * t[:, None]
        sides = [(np.cross(q - o, p - o) * away).sum(1) >= -1e-12 for o, q in ((A, B), (B, C), (C, A))]
        return float(t[sides[0] & sides[1] & sides[2] & (t > 0)].max())

    def round_it(way, lean):
        pts = []
        for a in np.linspace(0, TAU, 17):
            d = np.array([0, math.cos(a), 0]) + np.array(way) * math.sin(a)
            d /= np.linalg.norm(d)
            pts.append(mid + d * (skin(d) + 0.004) + np.array([lean * math.sin(a), 0, 0]))
        return tube([tuple(p) for p in pts], 0.0075, 5, caps=False)
    top = mid[1] + skin(np.array([0.0, 1.0, 0.0]))
    knot = [tube([(s * 0.020, top + 0.006, -0.010), (s * 0.006, top + 0.020, 0.014), (-s * 0.018, top + 0.015, 0.006), (-s * 0.010, top + 0.005, -0.016)], 0.0075, 6) for s in (-1, 1)]
    return join(round_it((0.10, 0, 0.995), 0.012), round_it((-0.12, 0, 0.993), -0.014), round_it((0.995, 0, 0.10), 0.0), *knot)


@thing('ring', 'stone-iron')
def _():
    return turn(torus(0.034, 0.0065, 11, 3), 'x', 90)


@thing('lashing', 'stone-rope')
def _():
    return lathe([(0.040 + (0.010 if k % 2 else 0.0), -0.034 + 0.068 * k / 6) for k in range(7)], 7)


@thing('pole', 'stone-timber')
def _():
    return lathe([(0.046, 0), (0.046, 0.032), (0.038, 0.045), (0.046, 0.060), (0.036, 0.085), (0.030, 0.93), (0.036, 0.945), (0.028, 0.962), (0.026, 1.0)], 14)


@thing('baluster', 'stone-bronze')
def _():
    return lathe([(0.0058, 0), (0.0026, 0.012), (0.0048, 0.026), (0.0034, 0.044)], 5)


@thing('basket', 'stone-wicker')
def _():
    """Woven wider as it goes up, a thick round at its foot and a plait of two withies along its lip."""
    return square.woven([(0.104, 0.0), (0.120, 0.005), (0.120, 0.019), (0.142, 0.060), (0.161, 0.108), (0.176, 0.158)],
                        [(0.165, 0.160), (0.142, 0.090), (0.108, 0.024), (0.004, 0.020)], (0.177, 0.163), 16, 7, 0.0102, 3)


@thing('hoop', 'stone-wicker')
def _():
    return tube([(0.18 * math.cos(math.pi * k / 10), 0.30 * math.sin(math.pi * k / 10), 0.004 * (k % 2)) for k in range(11)], 0.010, 6)


@thing('straw', 'stone-straw')
def _():
    r, out = tkit.rng('straw'), []
    for k in range(7):
        a, d, b = r.random() * TAU, 0.07 * r.random(), r.random() * TAU
        x, z, ln = d * math.sin(a), d * math.cos(a), 0.07 + 0.07 * r.random()
        out.append(tube([(x, 0.004, z), (x + ln * 0.5 * math.sin(b), 0.012 + 0.035 * r.random(), z + ln * 0.5 * math.cos(b)), (x + ln * math.sin(b + 0.3), 0.004 + 0.03 * r.random(), z + ln * math.cos(b + 0.3))], 0.0024, 3, caps=False))
    return join(*out)


@thing('coin', 'stone-gold')
def _():
    return lathe([(0.012, 0), (0.0115, 0.0026), (0, 0.0026)], 11)


@thing('card', 'stone-paper')
def _():
    return tkit.block(-0.032, 0.032, 0, 0.0012, -0.045, 0.045, bevel=0)


@thing('mark', 'stone-paint-red')
def _():
    """The back of a card: a plain field and a lozenge, a hair above it."""
    return join(tkit.block(-0.027, 0.027, 0.0012, 0.0016, -0.040, 0.040, bevel=0), tkit.prism([(0, -0.022), (0.015, 0), (0, 0.022), (-0.015, 0)], 0.0016, 0.0021, 'y'))


@thing('lozenge', 'stone-gold')
def _():
    return tkit.prism([(0, -0.026), (0.018, 0), (0, 0.026), (-0.018, 0)], 0.0016, 0.0020, 'y')


@thing('candle', 'stone-wax')
def _():
    """Burnt down unevenly, its wax run over the dish."""
    return ribbed([(0.030, 0), (0.027, 0.004), (0.014, 0.013), (0.0130, 0.074), (0.010, 0.080), (0.002, 0.074)], 12, lambda a, i: 1.0 + (0.22 if i < 3 else 0.05) * math.cos(3 * a + i * 0.5))


@thing('flame', 'lit-ember')
def _():
    return lathe([(0, 0), (0.0045, 0.005), (0.0055, 0.012), (0.0035, 0.022), (0, 0.034)], 9)


@thing('pan', 'stone-bronze')
def _():
    return lathe([(0, 0), (0.055, 0.004), (0.105, 0.036), (0.099, 0.037), (0.053, 0.010), (0, 0.007)], 18)


@thing('chain', 'stone-bronze')
def _():
    """Three cords from a pan's edge to one ring, a metre high."""
    return join(*[tube([(0.104 * math.sin(a), 0.036, 0.104 * math.cos(a)), (0.0, 0.40, 0.0)], 0.0018, 4, caps=False) for a in (0.3, 0.3 + TAU / 3, 0.3 + 2 * TAU / 3)])


@thing('ballast', 'stone-bronze')
def _():
    return lathe([(0, 0), (0.0195, 0), (0.0210, 0.003), (0.0210, 0.013), (0.0195, 0.016), (0, 0.016)], 12)


@thing('sack', 'stone-rope')
def _():
    return flora.rough(ribbed([(0.150, 0), (0.192, 0.025), (0.208, 0.08), (0.205, 0.17), (0.182, 0.26), (0.150, 0.32), (0.172, 0.378), (0.192, 0.380), (0.150, 0.315), (0.02, 0.300)], 20, lambda a, i: 1.0 + 0.045 * math.cos(5 * a + i * 0.8)), 0.02, 6.0, 3)


# -- what the greengrocer sells

def bulb(n):
    return ribbed([(0.014, 0.001), (0.031, 0.011), (0.039, 0.028), (0.036, 0.044), (0.017, 0.061), (0.003, 0.090)], n, lambda a, i: 1.0)


@thing('onion', 'stone-fruit-gold')
def _():
    return bulb(14)


@thing('shallot', 'stone-fruit-gold')
def _():
    """An onion for where it is not looked at close."""
    return bulb(10)


@thing('fig', 'stone-fruit-plum')
def _():
    return ribbed([(0.012, 0.001), (0.024, 0.015), (0.021, 0.031), (0.003, 0.058)], 10, lambda a, i: 1.0)


def pome(n):
    return join(lathe([(0.012, 0.002), (0.034, 0.018), (0.036, 0.042), (0.024, 0.062), (0.008, 0.062), (0, 0.054)], n), tube([(0, 0.054, 0), (0.004, 0.074, 0)], 0.0018, 3, caps=False))


@thing('apple', 'stone-fruit-red')
def _():
    return pome(14)


@thing('pippin', 'stone-fruit-red')
def _():
    """An apple for a shelf or a cart."""
    return pome(8)


@thing('cabbage', 'stone-fruit-green')
def _():
    """A tight head: three leaves wrapped over it, three outside them with their rims turned back and ruffled."""
    out = [lathe([(0, 0.010), (0.066, 0.045), (0.078, 0.085), (0.052, 0.140), (0, 0.160)], 12)]
    for k in range(6):
        outer = k >= 3

        def leaf(u, v):
            w = 2 * u - 1
            a = TAU * k / 3 + (0.9 if outer else 0) + w * (1.12 if outer else 1.25) * math.sin(math.pi * (0.22 + (0.52 if outer else 0.66) * v))
            up = ((-1.15 + 1.95 * v) if outer else (-0.55 + 2.12 * v)) - (0.62 if outer else 0.12) * v * w * w
            q = 0.083 + 0.003 * (k % 3) + (0.008 if outer else 0) + (0.034 if outer else 0.007) * max(0.0, (v - 0.45) / 0.55) ** 2 + 0.006 * v * w * w * math.sin(8 * u + 2 * k)
            return (q * math.cos(up) * math.sin(a), 0.082 + 0.96 * q * math.sin(up), q * math.cos(up) * math.cos(a))
        out.append(tkit.to_bm(sheet(leaf, 4, 3, 0.0025)))
    return join(*out)


@thing('head', 'stone-fruit-green')
def _():
    """A cabbage for the middle of a heap: its head, and two leaves turned back from it."""
    def leaf(k):
        def at(u, v):
            a, up = TAU * k / 2 + (2 * u - 1) * 1.25 * math.sin(math.pi * (0.22 + 0.52 * v)), -1.10 + 1.75 * v - 0.5 * v * (2 * u - 1) ** 2
            q = 0.086 + 0.030 * max(0.0, (v - 0.45) / 0.55) ** 2
            return (q * math.cos(up) * math.sin(a), 0.082 + 0.96 * q * math.sin(up), q * math.cos(up) * math.cos(a))
        return tkit.to_bm(sheet(at, 3, 2, 0.0025))
    return join(ribbed([(0.030, 0.008), (0.074, 0.050), (0.076, 0.100), (0.050, 0.142), (0.016, 0.158)], 9, lambda a, i: 1.0 + 0.05 * math.cos(3 * a + i)), leaf(0), leaf(1))


@thing('citron', 'stone-fruit-gold')
def _():
    """A lemon for a heap: the same in fewer faces."""
    return square.soft(geo(lathe([(0, -0.046), (0.022, -0.036), (0.036, -0.006), (0.015, 0.034), (0.0085, 0.046), (0, 0.052)], 8)))


@thing('leek', 'stone-petal-white')
def _():
    return lathe([(0, 0), (0.018, 0.004), (0.0195, 0.016), (0.0150, 0.040), (0.0140, 0.10), (0, 0.10)], 9)


@thing('shank', 'stone-fruit-green')
def _():
    """Where a leek turns from white to green and begins to open."""
    return lathe([(0.0141, 0.094), (0.0146, 0.150), (0.0170, 0.200), (0.0205, 0.226), (0, 0.212)], 9)


@thing('leektop', 'stone-leaf-box')
def _():
    """The green of a leek: straps folded down their middle, fanned and bent over."""
    out = []
    for k, (lean, ln, dy) in enumerate(((-0.55, 0.20, 0), (-0.28, 0.27, 0.01), (0.02, 0.30, 0.015), (0.30, 0.26, 0.008), (0.58, 0.19, 0))):
        rings = []
        for i in range(5):
            t = i / 4
            a = lean * (0.35 + 0.9 * t)
            w = 0.017 * (1.0 - 0.75 * t ** 2.5)
            x, y, z = ln * t * math.sin(a), 0.20 + dy + ln * t * math.cos(a) * (1 - 0.18 * t * t), 0.006 * (k % 2) - 0.05 * t * t * (1 if k % 2 else -1)
            c, s = math.cos(a), math.sin(a)
            rings.append([(x + w * c, y - w * s, z + 0.007), (x, y, z), (x - w * c, y + w * s, z + 0.007), (x, y, z - 0.004)])
        out.append(loft(rings))
    return join(*out)


@thing('cheese', 'stone-cheese')
def _():
    return sector(0.165, 0.105, 62, 360, 20, 0.030)


@thing('rind', 'stone-rind')
def _():
    return sector(0.170, 0.110, 63.2, 358.8, 20, 0.033)


@thing('wedge', 'stone-cheese')
def _():
    return sector(0.165, 0.105, -28, 28, 5, 0.030)


@thing('truckle', 'stone-cheese')
def _():
    return lathe([(0.055, 0), (0.071, 0.009), (0.0755, 0.028), (0.070, 0.048), (0.054, 0.0565), (0, 0.057)], 12)


@thing('knife', 'stone-iron')
def _():
    return tkit.prism([(0, 0), (0.19, 0.004), (0.215, 0.018), (0.19, 0.034), (0, 0.036)], 0, 0.0025, 'y')


@thing('haft', 'stone-wood-red')
def _():
    return turn(lathe([(0, 0), (0.011, 0), (0.013, 0.02), (0.010, 0.06), (0.014, 0.10), (0.010, 0.108), (0, 0.108)], 9), 'z', 90)


@thing('stroke', 'stone-petal-white')
def _():
    return tube([(0, 0, 0), (0.002, 0.5, 0), (0, 1, 0)], 0.028, 4)


@thing('lemon', 'stone-fruit-gold')
def _():
    """A lemon about its own middle, its stalk end down the y axis."""
    return lathe([(0, -0.045), (0.015, -0.042), (0.029, -0.031), (0.037, -0.008), (0.032, 0.019), (0.014, 0.037), (0.0085, 0.048), (0, 0.054)], 14)


@thing('honey', 'stone-glaze-honey')
def _():
    return lathe([(0, 0), (0.040, 0), (0.054, 0.018), (0.058, 0.060), (0.046, 0.092), (0.038, 0.100), (0.044, 0.110), (0, 0.112)], 16)


@thing('cap', 'stone-cloth-cream')
def _():
    """A scrap of cloth tied over a jar's mouth."""
    return ribbed([(0.056, 0.090), (0.047, 0.102), (0.048, 0.116), (0.030, 0.126), (0.004, 0.128)], 20, lambda a, i: 1.0 + (0.13 if i == 0 else 0.02) * math.cos(9 * a))


# -- what the potter sells

@thing('jug', 'stone-glaze-green')
def _():
    body = [(0, 0), (0.053, 0), (0.080, 0.054), (0.092, 0.110), (0.080, 0.166), (0.042, 0.216), (0.037, 0.258), (0.053, 0.300), (0.030, 0.262), (0, 0.25)]
    b = lathe(body, 15)
    for v in b.verts:                                                   # the lip drawn out to pour
        if v.co.y > 0.27:
            v.co.x -= 0.022 * max(0.0, -v.co.x / 0.05) ** 2
    grip = [(0.044, 0.285, 0), (0.082, 0.292, 0), (0.108, 0.262, 0), (0.112, 0.215, 0), (0.100, 0.165, 0), (0.082, 0.140, 0)]
    return join(b, tube(grip, [0.010, 0.009, 0.009, 0.008, 0.009, 0.013], 5, caps=False))


@thing('vase', 'stone-glaze-blue')
def _():
    grips = [tube([(s * 0.030, 0.300, 0), (s * 0.062, 0.306, 0), (s * 0.082, 0.270, 0), (s * 0.074, 0.215, 0)], 0.007, 5, caps=False) for s in (-1, 1)]
    return join(lathe([(0, 0), (0.041, 0), (0.032, 0.018), (0.062, 0.075), (0.083, 0.155), (0.072, 0.213), (0.030, 0.258), (0.027, 0.308), (0.044, 0.342), (0.020, 0.305), (0, 0.300)], 15), *grips)


@thing('crock', 'stone-glaze-honey')
def _():
    return join(lathe([(0, 0), (0.062, 0), (0.088, 0.034), (0.100, 0.090), (0.094, 0.138), (0.074, 0.166), (0.079, 0.178), (0, 0.180)], 15),
                lathe([(0, 0.176), (0.075, 0.178), (0.077, 0.186), (0.052, 0.207), (0.012, 0.220), (0.020, 0.237), (0, 0.250)], 12))


@thing('bowl', 'stone-glaze-red')
def _():
    return lathe([(0.036, 0.0), (0.036, 0.014), (0.076, 0.042), (0.098, 0.076), (0.092, 0.075), (0.066, 0.046), (0, 0.022)], 14)


@thing('stripe', 'stone-paint-cream')
def _():
    return torus(1.0, 0.045, 22, 3)


@thing('plate', 'stone-glaze-blue')
def _():
    return lathe([(0, 0), (0.072, 0), (0.141, 0.021), (0.140, 0.026), (0.108, 0.022), (0.090, 0.010), (0, 0.008)], 20)


@thing('cup', 'stone-glaze-green')
def _():
    return join(lathe([(0, 0), (0.026, 0), (0.037, 0.030), (0.040, 0.069), (0.036, 0.068), (0.032, 0.030), (0, 0.014)], 14), tube([(0.038, 0.056, 0), (0.060, 0.056, 0), (0.063, 0.034, 0), (0.037, 0.024, 0)], 0.0048, 4, caps=False))


@thing('dolium', 'stone-clay')
def _():
    b = lathe([(0.10, -0.01), (0.142, 0.07), (0.169, 0.125), (0.192, 0.20), (0.206, 0.31), (0.200, 0.39), (0.184, 0.445), (0.158, 0.495), (0.132, 0.525), (0.122, 0.543), (0.151, 0.565), (0.150, 0.590), (0.106, 0.545), (0, 0.42)], 24)
    return join(b, torus(0.199, 0.009, 24, 3, (0, 0.250, 0)))


# -- what the cloth seller sells

@thing('bolt', 'stone-cloth-blue')
def _():
    """A length rolled on a stick, lying along x, its loose end over the front."""
    roll = [(0.057 + 0.0035 * (k / 14)) if k < 14 else 0.066 for k in range(15)]
    ring = lambda x, s: [(x, 0.066 + s * roll[k] * math.cos(TAU * k / 15 + 2.6), s * roll[k] * math.sin(TAU * k / 15 + 2.6)) for k in range(15)]
    return join(loft([ring(-0.292, 0.88), ring(-0.30, 1.0), ring(0.30, 1.0), ring(0.290, 0.86)]), tube([(-0.335, 0.066, 0), (0.335, 0.066, 0)], 0.013, 6))


@thing('roll', 'stone-cloth-blue')
def _():
    """A roll of cloth about the x axis: its windings show at the +x end, and its last edge has come away."""
    n = 18
    ring = lambda x, s: [(x, s * (0.056 + 0.006 * k / (n - 1)) * math.cos(TAU * k / n), s * (0.056 + 0.006 * k / (n - 1)) * math.sin(TAU * k / n)) for k in range(n)]
    wound = []
    for i in range(31):
        a, q = i * 0.55, 0.047 - 0.038 * i / 30
        wound.append([(x, r * math.cos(a), r * math.sin(a)) for x, r in ((0.303, q + 0.0022), (0.303, q - 0.0022), (0.262, q))])
    edge = lambda u, v: (-0.297 + 0.594 * u, 0.0605 * math.cos(-0.35 + 0.35 * v) + 0.001 + (0.010 + 0.007 * math.sin(9 * u + 1)) * v * v, 0.0605 * math.sin(-0.35 + 0.35 * v) + 0.030 * v)
    return join(loft([ring(-0.30, 1.0), ring(0.30, 1.0), ring(0.300, 0.88), ring(0.262, 0.86)]), loft(wound), tkit.to_bm(sheet(edge, 6, 2, 0.0025)))


@thing('folded', 'stone-cloth-ochre')
def _():
    """Folded twice and laid down: its folds show at the front as round edges, one on another."""
    front = []
    for k in range(4):
        front += [(0.128 + 0.012 * math.sin(math.pi * j / 4) - 0.004 * k, 0.004 + 0.0155 * k + 0.0150 * j / 4) for j in range(5)]
    back = [(-0.125, 0.064), (-0.134, 0.046), (-0.130, 0.020), (-0.134, 0.004)]
    return loft([[(x, y * s, z) for z, y in front + back] for x, s in ((-0.185, 0.93), (-0.06, 1.0), (0.07, 0.985), (0.185, 0.94))])


@thing('hanging', 'stone-cloth-red')
def _():
    """A length of cloth over a rail at y = 0, a metre down and half a metre wide: folds that begin at the rail and open toward the hem."""
    def f(u, v):
        fold = math.sin(u * 21.0 + 0.7 * math.sin(3.1 * u)) * (0.4 + 0.6 * abs(math.sin(5.0 * u + 1.0)))
        y, z, deep, slim = ((-0.10, -0.030, 0.004, 1.0), (0.022, -0.023, 0.002, 1.0), (0.022, 0.024, 0.003, 1.0), (-0.48, 0.038, 0.026, 0.91), (-1.0, 0.048, 0.038, 0.97))[round(v * 4)]
        return 0.25 * (2 * u - 1) * slim, y + (0.012 * math.sin(6.0 * u + 0.5) if v == 1.0 else 0), z + fold * deep
    return sheet(f, 14, 4, 0.005)


@thing('spice', 'stone-petal-gold')
def _():
    """A heap with its top slumped, and a bite out of it where the scoop went in."""
    heap_ = flora.rough(lathe([(0.076, 0), (0.069, 0.018), (0.051, 0.041), (0.030, 0.060), (0.012, 0.070), (0, 0.072)], 12), 0.007, 26.0, 2)
    for v in heap_.verts:
        near = 0.040 - (v.co - Vector((0.034, 0.060, 0.004))).length
        if near > 0:
            v.co.y -= 0.95 * near
            v.co.x -= 0.25 * near
    return heap_


@thing('scoop', 'stone-wood-worn')
def _():
    return join(lathe([(0, 0), (0.014, 0.003), (0.021, 0.014), (0.022, 0.022), (0.019, 0.022), (0.012, 0.008), (0, 0.006)], 12), tube([(0.019, 0.018, 0), (0.060, 0.028, 0), (0.105, 0.034, 0)], [0.004, 0.0045, 0.006], 6))


@thing('comb', 'stone-horn')
def _():
    return join(tkit.block(-0.045, 0.045, 0.026, 0.040, 0, 0.004, bevel=0.0012), *[slat(-0.043 + 0.0092 * k, -0.0381 + 0.0092 * k, 0, 0.027, 0.0008, 0.0032) for k in range(10)])


@thing('purse', 'stone-leather')
def _():
    b = ribbed([(0.010, 0.0), (0.043, 0.005), (0.052, 0.028), (0.043, 0.056), (0.020, 0.075), (0.034, 0.100), (0.010, 0.088)], 16, lambda a, i: 1.0 + (0.03 + 0.014 * i) * math.cos(8 * a) * (i > 2))
    return join(b, torus(0.021, 0.004, 10, 3, (0, 0.076, 0)))


@thing('mirror', 'stone-bronze')
def _():
    disc = turn(lathe([(0, 0), (0.080, 0), (0.088, 0.006), (0.080, 0.011), (0.076, 0.007), (0, 0.0075)], 24), 'x', 90)
    return join(move(disc, 0, 0.20, 0), tube([(0, 0.115, 0.004), (0, 0.095, 0.004), (0, 0.070, 0.004), (0, 0.03, 0.004), (0, 0.0, 0.004)], [0.009, 0.013, 0.008, 0.010, 0.013], 10))


@thing('bead', 'stone-glaze-blue')
def _():
    return lathe([(0, 0), (0.009, 0.004), (0.009, 0.010), (0, 0.014)], 7)


# -- glass: each flask is one piece from its foot up, so that its paint knows how high its liquid stands

NECK, PHIALS = {}, {}


def phial(name, profile, neck, tag, seg=16, wave=None, label=None):
    """neck (radius, height) is where its stopper goes; label (radius, middle, height) where paper lies on its side, if it is straight."""
    NECK[name] = neck
    PHIALS[name] = (tag, label)
    THINGS[name] = ('stone-glass', (lambda: ribbed(profile, seg, wave)) if wave else (lambda: lathe([(0, profile[0][1])] + profile + [(0, profile[-1][1])], seg)))


phial('round', [(0.036, 0), (0.060, 0.018), (0.071, 0.052), (0.062, 0.092), (0.040, 0.116), (0.017, 0.132), (0.014, 0.186), (0.022, 0.193)], (0.0145, 0.196), (0.0155, 0.158), 18)
phial('tall', [(0.031, 0), (0.035, 0.006), (0.035, 0.132), (0.016, 0.155), (0.0145, 0.180), (0.021, 0.190)], (0.0145, 0.192), (0.0165, 0.165), 13, None, (0.0355, 0.065, 0.062))
phial('flask', [(0.062, 0), (0.067, 0.010), (0.040, 0.085), (0.018, 0.145), (0.0145, 0.186), (0.022, 0.197)], (0.0145, 0.199), (0.0175, 0.160), 15)
phial('gourd', [(0.034, 0), (0.052, 0.010), (0.063, 0.036), (0.057, 0.064), (0.030, 0.095), (0.042, 0.122), (0.040, 0.146), (0.013, 0.178), (0.0125, 0.212), (0.020, 0.221)], (0.0125, 0.223), (0.0145, 0.192), 13)
phial('squat', [(0.048, 0), (0.066, 0.016), (0.069, 0.042), (0.056, 0.070), (0.037, 0.086), (0.043, 0.106)], (0.034, 0.108), (0.038, 0.090), 17)
phial('faceted', [(0.036, 0), (0.047, 0.008), (0.048, 0.106), (0.040, 0.128), (0.019, 0.144), (0.017, 0.166), (0.025, 0.172), (0.023, 0.180)], (0.016, 0.180), (0.019, 0.152), 8)
phial('footed', [(0.038, 0), (0.011, 0.020), (0.042, 0.058), (0.055, 0.103), (0.047, 0.148), (0.016, 0.210), (0.013, 0.245), (0.021, 0.254)], (0.013, 0.256), (0.0155, 0.222), 14)


@thing('cork', 'stone-wood-worn')
def _():
    return lathe([(0.94, -0.4), (1.18, 1.0), (1.06, 1.16), (0, 1.18)], 10)


@thing('stopper', 'stone-glass')
def _():
    return lathe([(0.95, -0.3), (1.5, 0.22), (0.58, 0.60), (1.35, 1.45), (1.40, 2.35), (0, 3.20)], 10)


@thing('lid', 'stone-copper')
def _():
    return lathe([(1.24, -0.1), (1.32, 0.10), (0.42, 0.62), (0.20, 0.80), (0.34, 1.04), (0, 1.26)], 11)


@thing('seal', 'stone-paint-red')
def _():
    """Wax over a stopper, run down the neck in drips."""
    b = ribbed([(1.18, -1.15), (1.62, 0.0), (1.38, 0.68), (0.1, 1.15)], 12, lambda a, i: 1.0 + (0.06 if i < 2 else 0.02) * math.cos(3 * a + 1))
    for v in b.verts:
        if v.co.y < -0.9:
            v.co.y += 0.75 * math.cos(3 * math.atan2(v.co.x, v.co.z) + 0.6) + 0.3
    return b


@thing('collar', 'stone-gold')
def _():
    return torus(1.0, 0.17, 11, 3)


@thing('label', 'stone-paper')
def _():
    """Paper pasted round the front of a flask of radius 1, a corner of it lifting."""
    f = lambda u, v: ((1.012 + 0.10 * max(0.0, u + v - 1.72) ** 1.5) * math.sin((u - 0.5) * 1.75), v, (1.012 + 0.10 * max(0.0, u + v - 1.72) ** 1.5) * math.cos((u - 0.5) * 1.75))
    return sheet(f, 5, 1, 0.02)


@thing('crest', 'stone-paint-red')
def _():
    """What is printed on a label: a rule above, a rule below, a ring between, and no letters."""
    on = lambda a0, a1, y0, y1, r=1.034: loft([[(q * math.sin(a), y, q * math.cos(a)) for q, y in ((r - 0.02, y0), (r, y0), (r, y1), (r - 0.02, y1))] for a in (a0 + (a1 - a0) * k / 4 for k in range(5))])
    ring = []
    for i in range(12):
        t = TAU * i / 12
        ring.append([((1.036) * math.sin(0.44 * q * math.sin(t)), 0.5 + 0.21 * q * math.cos(t), 1.036 * math.cos(0.44 * q * math.sin(t))) for q in (1.0, 0.72)] + [((1.015) * math.sin(0.44 * 0.86 * math.sin(t)), 0.5 + 0.21 * 0.86 * math.cos(t), 1.015 * math.cos(0.44 * 0.86 * math.sin(t)))])
    return join(on(-0.68, 0.68, 0.87, 0.91), on(-0.68, 0.68, 0.09, 0.13), loft(ring, loop=True))


@thing('tag', 'stone-paper')
def _():
    """A ticket on a thread round a neck of radius 1, hanging before it."""
    f = lambda u, v: ((u - 0.5) * 2.3, -0.75 - 1.95 * v, 1.30 + 1.75 * v + 0.16 * math.sin(u * 3.0 + v * 2))
    return merge([sheet(f, 2, 1, 0.07), geo(tube([(-0.9, 0.05, 0.7), (-0.3, -0.4, 1.2), (0.0, -0.95, 1.52), (0.3, -0.4, 1.2), (0.9, 0.05, 0.7)], 0.08, 3))])


# -- what the animal folk sell

@thing('scroll', 'stone-paper')
def _():
    """Rolled, lying along x, its last turn standing off."""
    n = 12
    q = lambda k: 0.0165 + 0.0045 * k / n
    ring = lambda x, s: [(x, 0.021 + s * q(k) * math.cos(TAU * k / n), s * q(k) * math.sin(TAU * k / n)) for k in range(n)]
    return loft([ring(-0.112, 0.55), ring(-0.130, 1.0), ring(0.130, 1.0), ring(0.112, 0.55)])


@thing('band', 'stone-cloth-red')
def _():
    return turn(torus(0.0215, 0.0036, 11, 3), 'z', 90)


@thing('book', 'stone-leather')
def _():
    """Boards, a round back with two raised bands. Lies flat, its back toward -x."""
    back = [(-0.070 - 0.012 * math.sin(math.pi * k / 6), 0.040 * k / 6) for k in range(7)]
    poly = back + [(0.074, 0.040), (0.074, 0.0355), (-0.064, 0.0355), (-0.064, 0.0045), (0.074, 0.0045), (0.074, 0.0)]
    ribs = [tkit.prism([(-0.070 - 0.0145 * math.sin(math.pi * k / 6), 0.0402 * k / 6 - 0.0001) for k in range(7)], z - 0.004, z + 0.004, 'z') for z in (-0.05, 0.05)]
    return join(tkit.prism(poly, -0.10, 0.10, 'z'), *ribs)


@thing('leaves', 'stone-paper')
def _():
    return tkit.block(-0.064, 0.068, 0.0045, 0.0355, -0.095, 0.095, bevel=0)


@thing('stalks', 'stone-straw')
def _():
    """A bundle hung head down from y = 0: a thread, a binding, stalks that spread."""
    r = tkit.rng('stalks')
    out = [tube([(0, 0, 0), (0, -0.07, 0)], 0.0025, 4), lathe([(0, -0.075), (0.013, -0.075), (0.018, -0.092), (0.013, -0.110)], 10)]
    for k in range(5):
        a, d = 2.4 * k, 0.012 + 0.052 * math.sqrt((k + 0.5) / 5)
        out.append(tube([(0.008 * math.sin(a), -0.045 - 0.01 * r.random(), 0.008 * math.cos(a)), (0.010 * math.sin(a), -0.10, 0.010 * math.cos(a)), (d * math.sin(a), -0.27, d * math.cos(a))], 0.0028, 3, caps=False))
    return join(*out)


@thing('heads', 'stone-petal-violet')
def _():
    """The flowers of such a bundle: small spikes."""
    out = []
    for k in range(8):
        a, d = 2.4 * k, 0.056 * math.sqrt((k + 0.5) / 8)
        b = lathe([(0, 0), (0.0120, 0.026), (0, 0.076)], 5)
        turn(b, 'x', 180 - 260 * d)
        turn(b, 'y', math.degrees(a))
        out.append(move(b, d * math.sin(a), -0.225 - 0.02 * (k % 3), d * math.cos(a)))
    return join(*out)


@thing('stalk', 'stone-petal-white')
def _():
    b = tube([(0, 0, 0), (0.011, 0.030, 0.003), (0.004, 0.066, 0.006), (0.0, 0.10, 0)], [0.0165, 0.0095, 0.0080, 0.0085], 8, caps=False)
    return join(b, lathe([(0.010, 0.070), (0.025, 0.058), (0.010, 0.066)], 11))


@thing('bonnet', 'lit-cap-magenta')
def _():
    """A small one's cap, 0.12 m across: gills that rise to the stalk, a thin waved rim, a low crown."""
    return ribbed([(0.009, 0.104), (0.034, 0.093), (0.061, 0.078), (0.0645, 0.083), (0.057, 0.103), (0.038, 0.124), (0.016, 0.136), (0.001, 0.138)], 16, lambda a, i: 1.0 + (0.060 * math.cos(3 * a + 1) + 0.035 * math.cos(5 * a) if i in (2, 3) else 0.02 * math.cos(3 * a + 1)))


@thing('gem', 'lit-phial-violet')
def _():
    """A cluster of six-sided crystals, the tallest leaning."""
    out = []
    for x, z, h, r, lean, a in ((0, 0, 0.170, 0.021, 6, 0), (0.028, 0.010, 0.115, 0.015, 18, 100), (-0.024, 0.014, 0.090, 0.013, 24, 220), (0.004, -0.026, 0.100, 0.014, 20, 320), (0.014, 0.030, 0.055, 0.011, 34, 30)):
        c = lathe([(0, 0), (r * 0.9, 0), (r, h * 0.74), (0, h)], 6)
        turn(c, 'z', -lean)
        turn(c, 'y', a)
        out.append(move(c, x, 0, z))
    return join(*out)


@thing('matrix', 'stone-tufa')
def _():
    return flora.rough(lathe([(0, 0), (0.050, 0), (0.056, 0.012), (0.040, 0.026), (0, 0.028)], 14), 0.014, 22.0, 5)


@thing('orb', 'lit-phial-violet')
def _():
    return lathe([(0, 0)] + [(0.062 * math.sin(math.pi * k / 9), 0.062 - 0.062 * math.cos(math.pi * k / 9)) for k in range(1, 9)] + [(0, 0.124)], 20)


@thing('stand', 'stone-bronze')
def _():
    feet = [tube([(0.036 * math.sin(a), 0.046, 0.036 * math.cos(a)), (0.052 * math.sin(a), 0.028, 0.052 * math.cos(a)), (0.040 * math.sin(a), 0.012, 0.040 * math.cos(a)), (0.056 * math.sin(a), 0.003, 0.056 * math.cos(a))], [0.005, 0.006, 0.006, 0.009], 3, caps=False) for a in (0, TAU / 3, 2 * TAU / 3)]
    return join(torus(0.038, 0.006, 15, 3, (0, 0.047, 0)), *feet)


@thing('sphere', 'stone-bronze')
def _():
    """What the rings stand on: a turned foot and the axis through the middle, a ball on it."""
    return join(lathe([(0.052, 0), (0.050, 0.007), (0.012, 0.030), (0.016, 0.050), (0.008, 0.068), (0.013, 0.096), (0.007, 0.110)], 12), tube([(-0.055, 0.128, 0), (0.055, 0.264, 0)], 0.0022, 3), move(lathe([(0, -0.018), (0.013, -0.013), (0.018, 0), (0.013, 0.013), (0, 0.018)], 12), 0, 0.196, 0))


@thing('oil', 'stone-bronze')
def _():
    """An oil lamp with a long nose and a ring to hold it by."""
    b = lathe([(0.027, 0), (0.050, 0.022), (0.052, 0.034), (0.036, 0.046), (0, 0.040)], 14)
    return join(b, tube([(0.040, 0.026, 0), (0.080, 0.032, 0), (0.104, 0.040, 0)], [0.020, 0.013, 0.014], 10), move(turn(torus(0.017, 0.005, 11, 3), 'x', 90), -0.064, 0.040, 0))


@thing('globe', 'lit-lamp')
def _():
    return lathe([(0, 0), (0.030, 0.0), (0.056, 0.022), (0.064, 0.052), (0.058, 0.086), (0.040, 0.112), (0.030, 0.118), (0, 0.118)], 18)


@thing('cage', 'stone-bronze')
def _():
    """A lamp's metal: a dish, a pierced cap with a ring over it, six ribs swelling round the glass and a hoop about them."""
    ribs = [tube([(q * math.sin(a), y, q * math.cos(a)) for q, y in ((0.044, -0.004), (0.069, 0.028), (0.071, 0.078), (0.044, 0.118))], 0.0038, 3, caps=False) for a in (TAU * k / 6 for k in range(6))]
    dish = lathe([(0, -0.044), (0.012, -0.032), (0.052, -0.009), (0.050, 0.001), (0, 0.001)], 14)
    cap = lathe([(0, 0.116), (0.056, 0.118), (0.031, 0.150), (0.026, 0.168), (0.031, 0.174), (0, 0.200)], 14)
    return join(dish, cap, *ribs, torus(0.0735, 0.0034, 15, 3, (0, 0.054, 0)), move(turn(torus(0.016, 0.0036, 10, 3), 'x', 90), 0, 0.212, 0))


@thing('cagelet', 'stone-bronze')
def _():
    """The same for a lamp a hand high."""
    ribs = [tube([(q * math.sin(a), y, q * math.cos(a)) for q, y in ((0.044, -0.004), (0.074, 0.054), (0.044, 0.118))], 0.0045, 3, caps=False) for a in (TAU * k / 5 for k in range(5))]
    return join(*ribs, lathe([(0, -0.036), (0.052, -0.009), (0.050, 0.002), (0, 0.002)], 11), lathe([(0, 0.116), (0.058, 0.118), (0.030, 0.152), (0.026, 0.176), (0, 0.196)], 11), move(turn(torus(0.016, 0.004, 9, 3), 'x', 90), 0, 0.208, 0))


@thing('globelet', 'lit-lamp')
def _():
    return lathe([(0, 0), (0.034, 0.0), (0.063, 0.036), (0.060, 0.080), (0.032, 0.117), (0, 0.117)], 13)


@thing('cauldron', 'stone-iron')
def _():
    """Cast round, on three feet, its lip rolled over, a ring at either side."""
    b = lathe([(0, 0.045), (0.080, 0.052), (0.155, 0.092), (0.202, 0.165), (0.204, 0.235), (0.166, 0.306), (0.160, 0.322), (0.184, 0.342), (0.178, 0.352), (0.156, 0.345), (0.146, 0.322), (0.172, 0.270), (0, 0.240)], 26)
    feet = [tube([(0.115 * math.sin(a), 0.085, 0.115 * math.cos(a)), (0.150 * math.sin(a), 0.040, 0.150 * math.cos(a)), (0.158 * math.sin(a), 0.0, 0.158 * math.cos(a))], [0.026, 0.017, 0.021], 10, caps=False) for a in (0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3)]
    ears = [move(turn(torus(0.040, 0.0075, 14, 3), 'z', 90 + s * 14), s * 0.196, 0.262, 0) for s in (-1, 1)]
    return join(b, torus(0.206, 0.006, 26, 3, (0, 0.215, 0)), *feet, *ears)


@thing('brew', 'lit-cyan')
def _():
    """Its surface turning, higher at the wall."""
    rings = [[(q * math.sin(TAU * k / 28), 0.292 + 0.010 * (q / 0.172) ** 2 + 0.004 * math.sin(3 * TAU * k / 28 + q * 40), q * math.cos(TAU * k / 28)) for k in range(28)] for q in (0.004, 0.06, 0.110, 0.152)]
    return loft([[(q * math.sin(TAU * k / 28), 0.270, q * math.cos(TAU * k / 28)) for k in range(28)] for q in (0.150,)] + rings[::-1])


@thing('bubble', 'lit-cyan')
def _():
    return lathe([(0.016, 0), (0.012, 0.0115), (0, 0.016)], 10)


@thing('pot', 'stone-copper')
def _():
    """A teapot, beaten."""
    b = lathe([(0.052, 0), (0.078, 0.034), (0.084, 0.064), (0.070, 0.098), (0.046, 0.113), (0.044, 0.122), (0.012, 0.136), (0.008, 0.144), (0.014, 0.155), (0, 0.166)], 18)
    spout = tube([(0.070, 0.044, 0), (0.108, 0.058, 0), (0.122, 0.092, 0), (0.144, 0.116, 0)], [0.019, 0.013, 0.010, 0.0085], 10)
    grip = tube([(-0.058, 0.104, 0), (-0.100, 0.122, 0), (-0.128, 0.090, 0), (-0.110, 0.050, 0), (-0.078, 0.040, 0)], 0.0075, 3, caps=False)
    return join(b, spout, grip)


@thing('mortar', 'stone-marble')
def _():
    return join(lathe([(0.046, 0), (0.044, 0.010), (0.036, 0.022), (0.058, 0.064), (0.062, 0.094), (0.050, 0.090), (0.040, 0.056), (0, 0.040)], 16), tube([(0.010, 0.05, 0), (0.050, 0.120, 0.012), (0.066, 0.150, 0.016)], [0.016, 0.010, 0.013], 10))


# -- setting things down

PAINTS = {'c': 'lit-phial-cyan', 'm': 'lit-phial-magenta', 'a': 'lit-phial-amber', 'g': 'lit-phial-green', 'v': 'lit-phial-violet'}
TOPS = {'cork': None, 'stopper': None, 'lid': None, 'seal': ('stone-paint-red', 'stone-wax')}


def bottle(b, kind, x, y, z, size=1.0, mat='lit-phial-cyan', top='cork', paper=True, yaw=0.0, layer='night', lean=0.0):
    """A flask with what closes it, a collar at its neck, and a label on its side or a ticket on a thread."""
    sx, sy = size if isinstance(size, tuple) else (size, size)
    (nr, nh), (tag, label) = NECK[kind], PHIALS[kind]
    M = place(x, y, z, yaw + b.some(-16, 16)) @ rot('z', lean)
    b.put(kind, 0, 0, 0, 0, (sx, sy, sx), mat, layer, M=M)
    if top:
        b.put(top, 0, nh * sy, 0, None, nr * sx * (1.0 if nr < 0.02 else 0.98), b.r.choice(TOPS[top]) if TOPS[top] else None, layer, M=M)
    if label and paper:
        q, mid, high = label
        s = (q * sx, high * sy, q * sx)
        b.put('label', 0, (mid - high / 2) * sy, 0, 0, s, None, layer, M=M)
        b.put('crest', 0, (mid - high / 2) * sy, 0, 0, s, 'stone-soot', layer, M=M)
    if tag and not (paper and not label and tag[0] < 0.03):
        b.put('collar', 0, tag[1] * sy, 0, 0, tag[0] * sx, None, layer, M=M)
    elif tag:
        b.put('tag', 0, tag[1] * sy, 0, b.some(-20, 20), tag[0] * sx * 0.92, None, layer, M=M)


def rail(b, x0, x1, y, z, layer='shell', high=0.044):
    """The small brass rail along a shelf's edge."""
    n = max(2, round((x1 - x0) / 0.24))
    for k in range(n + 1):
        b.put('baluster', x0 + (x1 - x0) * k / n, y, z, 0, (1.0, high / 0.044, 1.0), None, layer)
    b.m.add('stone-bronze', tube([(x0 - 0.008, y + high, z), (x1 + 0.008, y + high, z)], 0.0042, 3), layer)


def lantern(b, x, y, z, size=1.5, watts=60.0, hang=0.1, layer='night'):
    """A caged lamp hung by a chain hang long from (x, y, z), and the stall's one light in it."""
    foot_ = y - hang - 0.228 * size
    b.put('globe', x, foot_, z, 0, size, None, layer)
    b.put('cage', x, foot_, z, 0, size, None, layer)
    b.m.add('stone-iron', tube([(x, y, z), (x, y - hang, z)], 0.005, 5), layer)
    if watts:
        b.m.light((x, foot_ + 0.055 * size, z), 'lit-lamp', watts, 0.08, layer)


def crate(b, x, z, yaw=0.0, w=0.56, h=0.30, d=0.38, mat='stone-wood-worn', y=0.0, tilt=0.0):
    """Of thin sawn slats with daylight between them, one a little askew."""
    out = [slat(-w / 2, w / 2, 0.012, 0.024, -d / 2, d / 2)]
    for k in range(3):
        y0 = 0.018 + (h - 0.075) * k / 2
        out += [slat(-w / 2, w / 2, y0 + 0.002, y0 + 0.070, s * d / 2 - 0.006, s * d / 2 + 0.006) for s in (-1, 1)]
        out += [slat(s * w / 2 - 0.006, s * w / 2 + 0.006, y0, y0 + 0.070, -d / 2, d / 2) for s in (-1, 1)]
    out += [slat(sx * (w / 2 - 0.022) - 0.015, sx * (w / 2 - 0.022) + 0.015, 0, h + 0.006, sz * (d / 2 - 0.022) - 0.015, sz * (d / 2 - 0.022) + 0.015) for sx in (-1, 1) for sz in (-1, 1)]
    b.m.add(mat, geo(join(*out)).xf(place(x, y, z, yaw) @ rot('x', tilt)), 'shell')


def stood_on(m, M, w, h, d, seed=0, layer='night'):
    """A chest of old boards somebody short stands on, its top h over the ground at M: three boards a side nailed to posts in its corners, four across the top. No two
    boards are one width, one length or one colour, and light falls in between them. It is the town's and not the figure's: a figure's wood has no grain."""
    r, by, nails = tkit.rng(('stood on', seed)), {}, []
    size = square.size
    board = square.made('old-board', lambda: geo(planed(0.045, 0.20)))
    stuffs = ('stone-wood-worn', 'stone-wood-grey', 'stone-wood-worn', 'stone-timber')
    for face in range(4):
        G = rot('y', 90 * face)
        long, out = (w, d / 2) if face % 2 == 0 else (d - 0.050, w / 2)
        y, left = 0.004, h - 0.030
        for k in range(3):
            high = (left - y) / (3 - k) * (1.0 + 0.10 * (r.random() - 0.5) if k < 2 else 1.0)
            L = long - 0.010 * r.random()
            at = G @ shift(0.004 * (r.random() - 0.5), y + high / 2, out - 0.011) @ rot('z', 0.9 * (r.random() - 0.5))
            by.setdefault(stuffs[int(4 * r.random())], []).append(at @ rot('z', -90) @ shift(0, -L / 2, 0) @ size(high - 0.007, L, 0.020))
            nails += [at @ shift(s * (L / 2 - 0.030), e * 0.22 * high, 0.010) @ rot('x', 90) @ size(0.0065) for s in (-1, 1) for e in (-1, 1)]
            y += high
    across = (d + 0.022) / 4
    for k in range(4):
        L = w + 0.026 - 0.016 * r.random()
        at = shift(0.006 * (r.random() - 0.5), h - 0.014, across * (k - 1.5)) @ rot('y', 0.9 * (r.random() - 0.5))
        by.setdefault(stuffs[(k + 1) % 4], []).append(at @ rot('z', -90) @ shift(0, -L / 2, 0) @ rot('y', 90) @ size(across - 0.006, L, 0.022))
        nails += [at @ shift(s * (w / 2 - 0.022), 0.0105, e * 0.25 * across) @ size(0.0065) for s in (-1, 1) for e in (-1, 1)]
    by.setdefault('stone-timber-dark', []).extend(shift(sx * (w / 2 - 0.042), 0, sz * (d / 2 - 0.042)) @ size(0.040, h - 0.028, 0.040) for sx in (-1, 1) for sz in (-1, 1))
    for mat, at in by.items():
        square.lay(m, mat, board, [M @ q for q in at], layer)
    square.lay(m, 'stone-iron', square.made('old-nail', lambda: geo(lathe([(1.0, 0), (0.8, 0.35), (0, 0.5)], 6))), [M @ q for q in nails], layer)


def slip(b, x, y, z, yaw, size=1.0, tally=3, layer='day', lean=-12):
    """A price board: black, framed, a few chalk strokes and a ring on it; no letters."""
    M = place(x, y, z, yaw) @ rot('x', lean)
    b.m.add('stone-soot', geo(slat(-0.075 * size, 0.075 * size, 0, 0.105 * size, -0.004, 0.004)).xf(M), layer)
    edge = [((-0.08, 0.0), (0.08, 0.0)), ((-0.08, 0.108), (0.08, 0.108)), ((-0.078, 0.0), (-0.078, 0.108)), ((0.078, 0.0), (0.078, 0.108))]
    b.build('stone-wood-worn', [bar((p[0] * size, p[1] * size, 0.001), (q[0] * size, q[1] * size, 0.001), 0.012, 0.014, about=(0, 0, 1)) for p, q in edge], layer, M)
    for k in range(tally):
        b.put('stroke', (-0.050 + 0.018 * k) * size, 0.030 * size, 0.0045, 0, (0.052 * size, 0.046 * size, 0.02), None, layer, rz=b.some(-9, 9), M=M)
    b.put('stroke', -0.056 * size, 0.040 * size, 0.0050, 0, (0.050 * size, 0.018 * tally * size + 0.01, 0.02), None, layer, rz=-62, M=M) if tally > 3 else None
    b.m.add('stone-petal-white', geo(move(turn(torus(0.019 * size, 0.0016, 14, 3), 'x', 90), 0.042 * size, 0.056 * size, 0.0045)).xf(M), layer)


def heap(b, what, x, y, z, r, count, size=1.0, mats=(None,), layer='day', high=0.05, rx=40):
    """Round things in a basket: a first layer to its edge, the rest on it."""
    for k in range(count):
        t = k / count
        d = r * math.sqrt((k + 0.4) / (count * 0.62)) if t < 0.62 else r * 0.62 * math.sqrt((t - 0.62) / 0.38)
        b.put(what, x + d * math.sin(2.4 * k), y + (high * size * 0.9 if t >= 0.62 else 0) + b.some(0, 0.006) + 0.05 * size * (1 - min(1.0, d / r)), z + d * math.cos(2.4 * k), None, size * b.some(0.88, 1.12), mats[k % len(mats)], layer, b.some(-rx, rx), b.some(-rx, rx))


def guy(m, b, top, at, slack=0.04, layer='shell'):
    """A rope from a pole's head to a stone on the paving, its end tied round the stone."""
    wide, yaw = b.some(0.95, 1.2), b.some(0, 360)
    a, c = Vector(top), Vector((at[0], 0.136 * wide, at[1]))
    d = c - a
    s = d.cross(Vector((0, 1, 0))).normalized()
    down = s.cross(d.normalized())
    down = down if down.y < 0 else -down
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s * 0.014, d, down * 0.014, a
    b.at.setdefault((layer, 'stone-rope', 'cord'), []).append(M if np.linalg.det(M[:3, :3]) > 0 else M @ np.diag([-1.0, 1.0, 1.0, 1.0]))
    b.some(0, 1)                                                     # a third number, as there was for a ring: what the stall is laid with after this stays where it was
    for what in ('weight', 'tied'):
        b.put(what, at[0], -0.004, at[1], yaw, wide, None, layer)


@thing('moss', 'stone-leaf-box')
def _():
    """What fills a basket under mushrooms: a cushion of moss, of radius 1."""
    return flora.rough(lathe([(0.96, -0.30), (1.0, -0.06), (0.90, 0.06), (0.62, 0.16), (0.30, 0.20), (0, 0.21)], 20), 0.16, 5.0, 2)


def mushrooms(b, spots, y, mats=('m', 'c', 'v'), layer='night'):
    for k, (x, z, s) in enumerate(spots):
        yaw, lean = b.some(0, 360), b.some(-9, 9)
        M = place(x, y, z, yaw) @ rot('z', lean)
        wide = b.some(0.8, 1.25)
        b.put('stalk', 0, 0, 0, 0, (s, s, s), None, layer, M=M)
        b.put('bonnet', 0.002 * s, 0, 0, 0, (s * wide, s, s * wide), {'c': 'lit-cap-cyan', 'm': 'lit-cap-magenta', 'v': 'lit-cap-violet'}[mats[k % len(mats)]], layer, M=M)


def bundle(b, x, y, z, size=1.0, mat='stone-petal-violet', layer='night', green=True):
    M = place(x, y, z, b.some(0, 360)) @ rot('z', b.some(-5, 5))
    b.put('stalks', 0, 0, 0, 0, size, None, layer, M=M)
    b.put('heads', 0, 0, 0, 0, size, mat, layer, M=M)
    if green:
        cards = [M @ np.diag([size, size, size, 1.0]) @ shift(0.02 * math.sin(k * 2.1), -0.09, 0.02 * math.cos(k * 2.1)) @ rot('y', 71 * k) @ rot('z', 180 + 13 * math.sin(k * 2.0)) @ np.diag([0.15, 0.20, 0.15, 1.0]) for k in range(4)]
        b.m.add('stone-sprig-olive', scatter(flora.card(1.0, 2), cards), layer)


def book(b, x, y, z, yaw, size=1.0, mat='stone-leather', layer='night', M=None, **k):
    b.put('book', x, y, z, yaw, size, mat, layer, M=M, **k)
    b.put('leaves', x, y, z, yaw, size, None, layer, M=M, **k)


def open_book(b, x, y, z, yaw, layer='night'):
    """Lying open, its leaves risen either side of the back, a ribbon across it, a drawing of three rings and a rule."""
    M = place(x, y, z, yaw)
    page = lambda s: sheet(lambda u, v: (s * (0.003 + 0.150 * u), 0.012 + 0.020 * math.sin(math.pi * min(1.0, u * 1.25)) ** 0.8 * (1 - 0.35 * u), 0.105 - 0.21 * v), 7, 1, 0.010)
    b.m.add('stone-paper', merge([page(-1), page(1)]).xf(M), layer)
    b.m.add('stone-leather', geo(tkit.block(-0.160, 0.160, 0, 0.006, -0.112, 0.112, bevel=0.002)).xf(M), layer)
    ink = [torus(q, 0.0015, 14, 3) for q in (0.036,)]
    b.m.add('stone-paint-blue', geo(join(*[move(i, 0.082, 0.0365, -0.030) for i in ink])).xf(M), layer)
    b.m.add('stone-soot', geo(join(*[slat(-0.135, -0.135 + ln, 0.0335, 0.0350, zz, zz + 0.003) for zz, ln in ((-0.07, 0.10), (-0.045, 0.085), (-0.02, 0.10), (0.005, 0.07), (0.03, 0.095), (0.055, 0.04))])).xf(M), layer)
    b.m.add('stone-cloth-red', sheet(lambda u, v: (0.012 * (u - 0.5) + 0.004 + 0.012 * v, 0.030 - 0.004 * v - (0.022 if v > 0.86 else 0), -0.10 + 0.26 * v), 1, 8, 0.0015).xf(M), layer)


def keeper(b, z, what):
    """What a seller hangs behind, each on its own peg, facing -z."""
    for x, y, kind in what:
        b.m.add('stone-timber-dark', tube([(x, y, z + 0.01), (x, y + 0.012, z - 0.055)], [0.009, 0.012], 7), 'shell')
        if kind == 'apron':
            b.put('apron', x, y, z, 0, 1.0, None, 'shell')
        elif kind == 'coil':
            pts = [(x + (0.075 + 0.006 * math.sin(k * 1.7)) * math.sin(TAU * k / 13), y - 0.115 + (0.125 + 0.010 * math.sin(k * 0.9)) * math.cos(TAU * k / 13), z - 0.030 - 0.010 * (k // 13) + 0.004 * math.sin(k)) for k in range(27)]
            b.m.add('stone-rope', tube(pts, 0.0085, 3), 'shell')
        elif kind == 'sieve':
            b.m.add('stone-wood-worn', move(turn(lathe([(0.150, 0), (0.158, 0), (0.158, 0.060), (0.150, 0.060), (0.150, 0)], 26), 'x', -90), x, y - 0.145, z - 0.006), 'shell')
            b.m.add('stone-rope', move(turn(lathe([(0, 0), (0.151, 0), (0.151, 0.003), (0, 0.003)], 20), 'x', -90), x, y - 0.145, z - 0.020), 'shell')
        else:
            b.m.add('stone-wood-worn', tube([(x + 0.10, 0.22, z - 0.12), (x + 0.02, y + 0.10, z - 0.035)], 0.0125, 8), 'shell')
            twigs = [tube([(x + 0.10, 0.27, z - 0.12), (x + 0.108 + 0.030 * math.sin(2.4 * k), 0.13, z - 0.128 + 0.022 * math.cos(2.4 * k)), (x + 0.112 + 0.085 * math.sin(2.4 * k), 0.004, z - 0.130 + 0.050 * math.cos(2.4 * k))], [0.012, 0.012, 0.006], 3, caps=False) for k in range(12)]
            b.m.add('stone-straw', join(*twigs), 'shell')
            b.put('lashing', x + 0.098, 0.245, z - 0.121, 0, (0.75, 0.7, 0.75), None, 'shell')


# -- the cream stall: greengrocer and cheese, apothecary

@thing('scallop', 'stone-cloth-cream')
def _():
    f = lambda u, v: ((u - 0.5) * 0.224, 0.012 - v * (0.092 + 0.098 * math.sin(math.pi * u) ** 0.65), 0.016 * math.sin(math.pi * u) * v)
    return sheet(f, 7, 2, 0.007)


@thing('piping', 'stone-cloth-ochre')
def _():
    return tube([((u - 0.5) * 0.224, 0.012 - (0.092 + 0.098 * math.sin(math.pi * u) ** 0.65), 0.016 * math.sin(math.pi * u)) for u in (k / 7 for k in range(8))], 0.0070, 4, caps=False)


def roof(x, v):
    """The cream stall's cloth, one piece sewn of thirteen breadths: its height x along the rails and v of the way from its back hem to its front one. It lies
    on the rails, hangs between them, most in the middle, and falls away past the one in front."""
    t = (-0.18 + 1.92 * v) / 1.46
    slack = 0.10 + 1.02 * math.cos(math.pi / 2 * min(1.0, abs(x) / 1.31)) ** 0.7
    low = 0.085 * math.sin(math.pi * t) * slack if 0 < t < 1 else 0.0
    return 2.467 - 0.315 * (-0.90 + 1.92 * v) - low - 4.5 * max(0.0, t - 1.095) ** 2 - 1.2 * max(0.0, -t) ** 2


def breadth(k):
    """The kth of the cloth's strips: both its faces, and its hems at the back and the front. Its long sides are its neighbours'."""
    nu, nv, thick = 1, 7, 0.007
    P = np.array([[(-1.456 + 0.224 * (k + i / nu), roof(-1.456 + 0.224 * (k + i / nu), j / nv), -0.90 + 1.92 * j / nv) for j in range(nv + 1)] for i in range(nu + 1)])
    n, w = (nu + 1) * (nv + 1), nv + 1
    V = np.concatenate([P.reshape(-1, 3) + [0, thick / 2, 0], P.reshape(-1, 3) - [0, thick / 2, 0]])
    F = []
    for i in range(nu):
        for j in range(nv):
            q = (i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j)
            F += [q, tuple(n + c for c in q[::-1])]
        a, b, c, d = i * w, (i + 1) * w, i * w + nv, (i + 1) * w + nv
        F += [(a, b, n + b, n + a), (d, c, n + c, n + d)]
    return tkit.Geo(V, np.array(F, dtype=np.int64).ravel(), np.full(len(F), 4, dtype=np.int64))


for k_ in range(13):
    MADE['breadth-%d' % k_] = breadth(k_)


def cream(b, colours, night):
    m = b.m
    wood, case_ = 'stone-timber', 'stone-wood-worn'
    for sx in (-1, 1):
        for z, high in ((-0.72, 2.66), (0.74, 2.20)):
            b.put('foot', sx * 1.27, 0, z, 90 * sx + b.some(-6, 6), 1.0, None, 'shell')
            b.put('pole', sx * 1.27, 0.09, z, None, (1.0, high - 0.09, 1.0), None, 'shell')
            b.put('lashing', sx * 1.27, high - 0.055, z, 0, 1.0, None, 'shell')
    rails = [tube([(-1.40, 2.625, -0.76), (0.1, 2.63, -0.76), (1.41, 2.62, -0.76)], 0.028, 10), tube([(-1.41, 2.165, 0.78), (0.0, 2.150, 0.78), (1.40, 2.165, 0.78)], 0.028, 10)]
    rails += [tube([(sx * 1.31, 2.655, -0.84), (sx * 1.31, 2.140, 0.90)], 0.024, 10) for sx in (-1, 1)] + [tube([(-1.38, 2.235, 0.34), (1.38, 2.235, 0.34)], 0.022, 10)]
    b.build(wood, rails)
    for sx in (-1, 1):
        b.put('lashing', sx * 1.31, 2.27, 0.34, 0, (0.95, 1.0, 0.95), None, 'shell')
        guy(m, b, (sx * 1.27, 2.60, -0.76), (sx * 1.36, -1.16))
    # the table, on two trestles, and the shelves that stand at its back
    top = 0.80
    m.add('stone-wood-worn', boards(-1.19, 1.19, -0.44, 0.62, top, 4, 0.034, 'cream', 0.6), 'shell')
    legs = []
    for x in (-0.86, 0.86):
        legs.append(bar((x, 0.735, -0.42), (x, 0.735, 0.58), 0.06, 0.06, 0.006))
        for sx in (-1, 1):
            legs += [bar((x + sx * 0.03, 0.74, z), (x + sx * 0.19, 0.0, z + dz), 0.05, 0.036, 0.005) for z, dz in ((-0.32, -0.06), (0.48, 0.06))]
        legs += [bar((x - 0.12, 0.34, z), (x + 0.12, 0.34, z), 0.045, 0.022, 0.003) for z in (-0.345, 0.505)]
    legs.append(bar((-0.86, 0.35, 0.08), (0.86, 0.35, 0.08), 0.05, 0.03, 0.004))
    b.build('stone-timber', legs)
    x0, x1, z0, z1 = -1.12, 0.52, -0.43, -0.17
    mid = (x0 + x1) / 2
    case = [bar((x, top, (z0 + z1) / 2), (x, 1.93, (z0 + z1) / 2), z1 - z0, 0.026, 0.004, about=(1, 0, 0)) for x in (x0, mid, x1)]
    case += [bar((x0, y, (z0 + z1) / 2), (x1, y, (z0 + z1) / 2), z1 - z0, 0.024, 0.004, step=0.55, square=True) for y in (1.170, 1.530)]
    case += [bar((x0 - 0.04, 1.935, (z0 + z1) / 2), (x1 + 0.04, 1.935, (z0 + z1) / 2), z1 - z0 + 0.07, 0.030, 0.010), bar((x0 - 0.02, 1.905, z1 + 0.004), (x1 + 0.02, 1.905, z1 + 0.004), 0.034, 0.020, 0.006, about=(0, 0, 1))]
    b.build(case_, case)
    n = 8
    b.build('stone-timber', [bar((x0 + (x1 - x0) * (k + 0.5) / n, top, z0 - 0.004), (x0 + (x1 - x0) * (k + 0.5) / n, 1.92, z0 - 0.004), (x1 - x0) / n - 0.0004, 0.014, 0.003, about=(0, 0, 1)) for k in range(n)])
    V, F = [], []                                                       # by day the case's back is limewashed, so that what stands before it is seen in the awning's shade
    for a, c in ((x0 + 0.014, mid - 0.014), (mid + 0.014, x1 - 0.014)):
        for lo, hi in ((top, 1.157), (1.183, 1.517), (1.543, 1.918)):
            o = len(V)
            V += [(a + (c - a) * i / 4, lo + (hi - lo) * j / 3, z0 + 0.007) for j in range(4) for i in range(5)]
            F += [(o + 5 * j + i, o + 5 * j + i + 1, o + 5 * j + i + 6, o + 5 * j + i + 5) for j in range(3) for i in range(4)]
    m.add('stone-paint-cream', tkit.Geo(np.array(V), np.array(F).ravel(), np.full(len(F), 4)), 'day')
    b.build('stone-timber', [bar((x0 + 0.01, y, z0 - 0.018), (x1 - 0.01, y, z0 - 0.018), 0.065, 0.020, about=(0, 0, 1)) for y in (1.02, 1.72)])
    keeper(b, z0 - 0.030, ((-0.80, 1.74, 'coil'), (0.10, 1.74, 'sieve')))
    cells = [(a, y) for y in (top, 1.182, 1.542) for a in (x0 + 0.02, mid + 0.02)]
    for a, y in cells:
        rail(b, a + 0.005, a + (x1 - x0) / 2 - 0.045, y, z1 - 0.014)
    # the balance, from the front rail, one pan down under its weights
    bx, bz = -0.13, 0.50
    m.add('stone-bronze', join(tube([(bx, 2.23, 0.34), (bx, 1.70, bz)], 0.0050, 3), tube([(bx - 0.235, 1.675, bz), (bx - 0.12, 1.700, bz), (bx, 1.690, bz), (bx + 0.12, 1.672, bz), (bx + 0.235, 1.625, bz)], [0.005, 0.007, 0.010, 0.007, 0.005], 10), move(turn(torus(0.024, 0.0050, 13, 3), 'x', 90), bx, 1.712, bz), tube([(bx, 1.69, bz + 0.012), (bx + 0.012, 1.80, bz + 0.012)], [0.004, 0.0015], 3)), 'shell')
    for s, y in ((-1, 1.675), (1, 1.625)):
        for what in ('pan', 'chain'):
            b.put(what, bx + s * 0.235, y - 0.40, bz, 40 * s, 1.0, None, 'shell')
    for k, (dx, dz) in enumerate(((0.02, 0.02), (-0.03, 0.0), (0.012, -0.03))):
        b.put('ballast', bx + 0.235 + dx, 1.232, bz + dz, None, 1.1 - 0.25 * k, None, 'shell')
    # on the paving before it: a crate and a basket that are filled with one thing by day and another after hours
    crate(b, -0.62, 0.93, 8, 0.60, 0.27, 0.42, tilt=0)
    b.put('basket', 0.56, 0, 0.90, 20, (1.15, 1.75, 1.15), None, 'shell')
    b.put('basket', 0.05, 0, 0.80, 20, (0.95, 0.9, 0.95), None, 'shell')
    b.put('basket', -0.90, top, 0.30, 0, (1.08, 0.75, 1.08), None, 'shell')
    for x, z in ((-0.95, 0.80), (0.84, 0.66), (0.20, 1.12)):
        b.put('straw', x, 0, z, None, 1.2, None, 'shell')
    for layer, one, two, trim in (('day', colours[0], 'stone-cloth-ochre', 'stone-cloth-ochre'), ('night', night, 'stone-cloth-violet', 'stone-gold')):
        for k in range(13):
            x = -1.344 + 0.224 * k
            y, z = roof(x, 1.0), 1.02
            mat = ((one, one, two) if layer == 'day' else (one, two))[k % (3 if layer == 'day' else 2)]
            b.put('breadth-%d' % k, 0, 0, 0, 0, 1.0, mat, layer)
            for what, stuff in (('scallop', mat), ('piping', trim)):
                b.put(what, x, y, z, 0, 1.0, stuff, layer, rx=-4 + 5 * math.sin(1.7 * k), rz=0)

    # by day
    b.put('cheese', 0.86, top, 0.26, 285, (1.12, 1.15, 1.12))
    b.put('rind', 0.86, top, 0.26, 285, (1.12, 1.15, 1.12))
    b.put('wedge', 0.66, top, 0.50, 230, (0.95, 1.0, 0.95))
    M = place(0.38, top + 0.001, 0.52, 14)
    b.put('knife', 0, 0, 0, 0, M=M)
    b.put('haft', 0.012, 0.010, 0.018, 0, M=M)
    for x, y, z, s in ((0.93, top + 0.121, 0.20, 1.0), (0.80, top + 0.121, 0.17, 0.9), (0.87, top + 0.178, 0.185, 0.85)):
        b.put('truckle', x, y, z, None, s, b.r.choice(('stone-cheese', 'stone-rind')))
    b.put('basket', 0.36, top, 0.16, 0, (0.95, 0.52, 0.95))
    heap(b, 'fig', 0.36, top + 0.055, 0.16, 0.130, 12, 1.18, ('stone-cloth-brown', 'stone-fruit-plum', 'stone-cloth-brown', 'stone-fruit-green'), high=0.032)
    b.put('basket', -0.44, top, 0.36, 0, (1.12, 0.85, 1.12))
    heap(b, 'onion', -0.44, top + 0.085, 0.36, 0.15, 11, 1.22, ('stone-bread', 'stone-bread', 'stone-wax'), high=0.045, rx=70)
    heap(b, 'apple', -0.90, top + 0.080, 0.30, 0.140, 11, 1.18, ('stone-fruit-red', 'stone-fruit-rose', 'stone-fruit-red', 'stone-fruit-green'), high=0.055)
    for x, z, s in ((-0.78, 0.92, 1.15), (-0.45, 0.94, 1.10)):
        b.put('cabbage', x, 0.10, z, None, s, None, rx=b.some(-20, 20), rz=b.some(-20, 20))
    b.put('cabbage', -0.58, 0.22, 0.95, None, 0.98, None, rx=18)
    b.put('cabbage', 0.05, 0.05, 0.80, None, 1.05, None, rx=10)
    for k in range(8):
        a, d = 2.4 * k, 0.047 * math.sqrt(k)
        M = place(0.56 + d * math.sin(a), 0.13 + 0.01 * (k % 3), 0.90 + d * math.cos(a), b.some(0, 360)) @ rot('z', b.some(6, 17) * (1 if k else 0))
        s = b.some(1.0, 1.2)
        b.put('leek', 0, 0, 0, 0, s, M=M)
        b.put('shank', 0, 0, 0, 0, s, M=M)
        b.put('leektop', 0, 0, 0, 0, s, b.r.choice(('stone-leaf-box', 'stone-leaf-olive')), M=M)
    for k in range(5):
        x = x0 + 0.12 + 0.145 * k
        s = b.some(0.92, 1.15)
        b.put('honey', x, 1.182, -0.29 + b.some(-0.02, 0.02), None, s, 'stone-glaze-honey' if k != 2 else 'stone-clay')
        b.put('cap', x, 1.182, -0.29, None, s, ('stone-cloth-cream', 'stone-cloth-red', 'stone-cloth-cream', 'stone-cloth-cream', 'stone-cloth-blue')[k])
    for k, x in enumerate((-0.18, -0.01, 0.17, 0.36)):
        for j in range((3, 1, 3, 1)[k]):
            b.put('truckle', x + b.some(-0.006, 0.006), 1.182 + 0.055 * j, -0.30, None, b.some(0.98, 1.06), ('stone-cheese', 'stone-rind', 'stone-cheese')[(k + j) % 3])
    for k in range(5):
        b.put('pippin', x0 + 0.14 + 0.13 * k, 1.542, -0.29 + 0.03 * (k % 2), None, 1.0, 'stone-fruit-green' if k % 3 else 'stone-fruit-gold', rz=b.some(-20, 20))
    for x, y in ((-0.18, 0), (-0.02, 0), (-0.10, 0.056)):
        b.put('truckle', x, 1.542 + y, -0.30, None, 1.05, 'stone-rind' if y else 'stone-cheese')
    b.put('jug', 0.18, 1.542, -0.30, 200, 0.80, 'stone-glaze-green')
    b.put('honey', 0.37, 1.542, -0.30, None, 1.25, 'stone-glaze-green')
    for k, x in enumerate((-0.98, -0.72, -0.47)):
        b.put('shallot', x, top, -0.30 + 0.02 * (k % 2), None, 1.35, 'stone-cloth-red')
    b.put('sack', 0.08, 0, 0.02, None, 1.0, None, 'shell')
    b.put('basket', -0.80, 1.950, -0.30, 0, (1.0, 0.8, 1.0))
    heap(b, 'shallot', -0.80, 2.035, -0.30, 0.12, 6, 1.2, ('stone-cloth-red',), rx=70)
    m.add('stone-rope', tube([(1.06, 2.17, 0.77), (1.063, 1.95, 0.772), (1.06, 1.70, 0.77)], 0.004, 4), 'day')    # lemons down a cord
    for k in range(5):
        a = 2.3 * k + 0.5
        b.put('lemon', 1.06 + 0.036 * math.sin(a), 1.985 - 0.060 * k, 0.77 + 0.036 * math.cos(a), math.degrees(a), b.some(0.97, 1.10), None, rx=b.some(18, 48))
    for x, y, n in ((-1.02, 2.12, 7), (-0.86, 2.13, 4)):                     # plaited by their necks, down a cord
        b.put('stroke', x, y - 0.06 * n - 0.02, 0.78, 0, (0.35, 0.06 * n + 0.04, 0.35), 'stone-straw')
        for k in range(n):
            a = 2.2 * k
            b.put('shallot', x + 0.024 * math.sin(a), y - 0.10 - 0.052 * k, 0.78 + 0.024 * math.cos(a), math.degrees(a), 0.92, 'stone-fruit-gold' if x < -1 else 'stone-petal-white', rx=112)
    slip(b, -0.44, top + 0.14, 0.27, 14, 1.0, 3)
    slip(b, 0.38, top + 0.11, 0.06, 20, 0.9, 5)
    slip(b, 1.08, top, 0.50, 52, 1.1, 4)

    # after hours: six cells of flasks, and at the table's front what they are made with
    rows = [
        ('round', 'm', 'cork', 1.0), ('tall', 'g', 'stopper', 1.05), ('flask', 'a', 'cork', 0.95), ('gourd', 'v', 'stopper', 1.0),
        ('squat', 'a', 'lid', 1.05), ('footed', 'c', 'stopper', 0.98), ('faceted', 'v', 'lid', 1.12), ('round', 'c', 'seal', 0.86),
        ('flask', 'a', 'stopper', 1.05), ('squat', 'm', 'lid', 0.92), ('tall', 'g', 'seal', 1.22), ('round', 'c', 'cork', 1.05),
        ('gourd', 'a', 'cork', 1.05), ('faceted', 'v', 'stopper', 1.05), ('tall', 'c', 'lid', 0.95), ('footed', 'c', 'stopper', 0.95),
        ('footed', 'c', 'stopper', 1.0), ('round', 'm', 'cork', 1.0), ('squat', 'a', 'lid', 0.95), ('tall', 'g', 'cork', 1.12),
        ('faceted', 'v', 'seal', 1.08), ('gourd', 'a', 'stopper', 1.02), ('flask', 'v', 'cork', 0.92), ('squat', 'm', 'lid', 1.10)]
    for k, (kind, paint, stop, s) in enumerate(rows):
        a, y = cells[k // 4]
        if k in (7, 14):                                                    # sold
            continue
        bottle(b, kind, a + 0.11 + 0.182 * (k % 4) + b.some(-0.012, 0.012), y, -0.30 + b.some(-0.022, 0.030), (s * b.some(0.97, 1.03), s), PAINTS[paint], stop, True, 14)
    bottle(b, 'round', 0.92, top, 0.18, 1.45, PAINTS['c'], 'seal', True, 40)
    bottle(b, 'flask', 0.70, top, 0.05, 1.25, PAINTS['v'], 'cork', True, 30)
    bottle(b, 'squat', 1.03, top, 0.42, 1.0, PAINTS['a'], 'lid', False, 40)
    b.put('mortar', 0.62, top, 0.36, 150, 1.15, None, 'night')
    open_book(b, 0.16, top, 0.36, -14)
    b.put('candle', -0.10, top, 0.20, None, 1.2, None, 'night')
    b.put('flame', -0.10, top + 0.096, 0.20, 0, 1.2, None, 'night')
    for k, (x, y, z, w) in enumerate(((-0.60, 0, 0.30, 8), (-0.585, 0.041, 0.31, -10), (-0.61, 0.082, 0.30, 20))):
        book(b, x, top + y, z, w, (1.0, 1.02, 1.0 - 0.06 * k), ('stone-leather', 'stone-paint-green', 'stone-paint-red')[k])
    for k in range(7):
        M = place(-0.90 + 0.075 * math.sin(2.4 * k), top + 0.10, 0.30 + 0.075 * math.cos(2.4 * k), 50 * k) @ rot('z', 62 + 8 * (k % 3))
        b.put('scroll', 0.06, 0, 0, 0, b.some(0.85, 1.05), None, 'night', M=M)
        b.put('band', 0.06, 0.021, 0, 0, 1.0, 'stone-cloth-red', 'night', M=M)
    for k, (x, y, z) in enumerate(((1.04, 2.14, 0.78), (0.80, 2.13, 0.78), (-0.50, 2.13, 0.78), (-0.74, 2.13, 0.78), (-1.02, 2.14, 0.78), (1.0, 2.21, 0.34), (-0.86, 2.21, 0.34), (-0.42, 2.21, 0.34))):
        bundle(b, x, y, z, b.some(0.9, 1.2), ('stone-petal-violet', 'stone-petal-gold', 'stone-petal-red')[k % 3], 'night', (True, 'grey', False)[k % 3])
    b.put('moss', 0.56, 0.215, 0.90, None, (0.152, 0.17, 0.152), None, 'night')
    mushrooms(b, ((0.50, 0.88, 1.3), (0.62, 0.95, 1.0), (0.60, 0.82, 0.8), (0.48, 1.00, 0.75)), 0.225, ('m', 'c'))
    mushrooms(b, ((-0.80, 0.90, 0.95), (-0.70, 1.00, 0.70)), 0.10, ('c',))
    for k, (x, z) in enumerate(((-0.56, 0.86), (-0.44, 0.98))):
        bottle(b, ('round', 'gourd')[k], x, 0.05, z, (1.5, 1.35), PAINTS['cv'[k]], 'cork', False, 0, lean=(6, -8)[k])
    for x, z in ((-0.60, 0.92), (-0.75, 0.95), (-0.48, 0.90)):
        b.put('straw', x, 0.09, z, None, 1.3, None, 'night')
    b.put('honey', 0.03, 0.10, 0.78, None, 1.2, 'stone-glaze-blue', 'night')
    for x, z, g in ((0.10, 0.87, 'stone-glaze-green'), (-0.03, 0.88, 'stone-glaze-honey')):
        b.put('honey', x, 0.075, z, None, 0.85, g, 'night')
        b.put('cap', x, 0.075, z, None, 0.85, 'stone-cloth-cream', 'night')
    b.put('cap', 0.03, 0.10, 0.78, None, 1.2, 'stone-cloth-violet', 'night')
    b.put('orb', -0.85, 1.990, -0.30, 0, 1.0, PAINTS['v'], 'night')
    b.put('stand', -0.85, 1.947, -0.30, 0, 1.0, None, 'night')
    b.put('crock', -0.42, 1.950, -0.30, None, 0.95, 'stone-glaze-blue', 'night')
    b.put('matrix', -0.10, 1.950, -0.30, 30, 1.1, None, 'night')
    b.put('gem', -0.10, 1.960, -0.30, 80, 1.0, PAINTS['c'], 'night')
    b.put('crock', 0.28, 1.950, -0.30, 30, 0.72, 'stone-glaze-blue', 'night')
    lantern(b, 0.36, 2.225, 0.34, 1.45, 60.0, 0.06)

    # and by day all of the table and the shelves taken up. (Last, so that nothing before it is set down otherwise for it.)
    for x, y, z, s in ((0.84, top, -0.20, 2.30), (0.86, top + 0.104, -0.19, 2.02), (1.03, top, 0.02, 1.30)):      # whole cheeses behind the cut one
        b.put('truckle', x, y, z, None, (s, 1.85 if s > 2 else 1.25, s), 'stone-rind')
    for j, (x, z) in enumerate([(-0.10 + 0.105 * i, 0.38 + 0.080 * q) for q in range(3) for i in range(3)] + [(-0.05 + 0.105 * i, 0.42 + 0.080 * q) for q in range(2) for i in range(2)] + [(0.0, 0.46)]):      # lemons in a heap on the bare board
        b.put('citron', x, top + 0.036 + 0.052 * ((j > 8) + (j > 12)), z, b.some(-25, 25), b.some(0.94, 1.06), None, rz=90 + b.some(-8, 8))
    for x, z, s in ((-1.00, 0.00, 0.92), (-0.79, -0.03, 1.02), (-0.57, 0.01, 0.95)):
        b.put('head', x, top - 0.006, z, None, s, None, rx=b.some(-10, 10))
    for j in range(4):                                                  # leeks tied and laid down
        M = place(-0.41, top + 0.020 + 0.034 * (j > 2), -0.045 + 0.040 * j - 0.100 * (j > 2), 90 + b.some(-3, 3)) @ rot('x', 90)
        for what in ('leek', 'shank', 'leektop'):
            b.put(what, 0, 0, 0, 60 * j, 0.96, M=M)
    for x, y, z, s, mat in ((-0.44, 0.158, 0.36, 1.2, 'stone-bread'), (-0.50, 0.150, 0.30, 1.1, 'stone-bread'), (-0.37, 0.150, 0.33, 1.15, 'stone-wax'), (-0.43, 0.150, 0.43, 1.1, 'stone-bread')):
        b.put('shallot', x, top + y, z, None, s, mat, rx=b.some(-60, 60))
    for x, y, z, s in ((-0.90, 0.170, 0.30, 1.15), (-0.97, 0.155, 0.27, 1.1), (-0.84, 0.155, 0.25, 1.1), (-0.89, 0.155, 0.38, 1.12), (-0.68, 0.0, 0.52, 1.1)):
        b.put('pippin', x, top + y, z, None, s, 'stone-fruit-red', rx=b.some(-14, 14))
    for j, (x, z) in enumerate(((0.36, 0.16), (0.30, 0.20), (0.42, 0.13))):
        b.put('fig', x, top + 0.095 + 0.018 * (j == 0), z, None, 1.2, 'stone-fruit-plum', rx=b.some(-40, 40))
    for j, x in enumerate((-0.18, -0.01, 0.17, 0.36)):                  # shelf by shelf
        for i in range((0, 1, 0, 2)[j]):
            b.put('truckle', x, 1.182 + 0.057 * (i + 1), -0.30, None, 1.0, ('stone-rind', 'stone-cheese')[(i + j) % 2])
        b.put('honey', x + 0.02, top, -0.30, None, (1.7, 1.2, 1.55, 1.35)[j], ('stone-clay', 'stone-glaze-honey', 'stone-glaze-green', 'stone-clay')[j])
        if j != 1:
            b.put('cap', x + 0.02, top, -0.30, None, (1.7, 0, 1.55, 1.35)[j], 'stone-cloth-cream')
    for j in range(8):
        b.put('pippin', x0 + 0.10 + 0.075 * j + 0.03 * (j > 4) - 0.38 * (j > 4), 1.542 + 0.058 * (j > 4), -0.33 + 0.05 * (j % 2), None, 0.98, 'stone-fruit-red' if j % 3 else 'stone-fruit-green', rz=b.some(-20, 20))
    for x, z, s in ((-0.24, 0.55, 1.05), (-0.16, 0.50, 0.95), (-0.31, 0.49, 1.0), (-0.20, 0.57, 0.9), (-0.10, 0.56, 1.0)):      # onions that rolled
        b.put('shallot', x, top, z, None, s, 'stone-cloth-red' if s < 1 else 'stone-bread', rx=b.some(-70, 70))
    b.put('wedge', 0.60, top, 0.24, 40, (0.80, 0.86, 0.80), 'stone-cheese')
    for x, s, mat in ((-0.30, 1.35, 'stone-clay'), (0.27, 0.95, 'stone-glaze-honey')):
        b.put('honey', x, 1.542, -0.30, None, s, mat)
        b.put('cap', x, 1.542, -0.30, None, s, 'stone-cloth-cream')
    for x, y, z, s in ((-0.86, 0.0, -0.30, 0.90), (-0.60, 0.0, -0.29, 0.90)):
        b.put('head', x, top + y, z, None, s, None)
    for x, y, z, s in ((-0.66, 0.225, 0.88, 0.95), (-0.42, 0.215, 0.88, 0.9), (0.00, 0.075, 0.88, 0.62), (0.13, 0.080, 0.78, 0.66)):
        b.put('head', x, y, z, None, s, None, rx=b.some(-20, 20))


# -- the red stall: potter and glass seller, lamps and curiosities

@thing('fringe', 'stone-cloth-ochre')
def _():
    """A hand's breadth of knotted fringe under a woven head."""
    out = [slat(-0.101, 0.101, -0.022, 0.012, -0.005, 0.005)]
    for k in range(7):
        x = -0.087 + 0.029 * k
        out.append(tube([(x, -0.020, 0), (x + 0.004 * ((k * 5) % 3 - 1), -0.100 - 0.006 * (k % 2), 0.004 * (k % 2))], [0.0060, 0.0105], 3, caps=False))
    return join(*out)


@thing('width', 'stone-cloth-red')
def _():
    """One strip of the ridge tent, over the ridge and down both sides."""
    return sheet(lambda u, v: ((u - 0.5) * 0.330, ridge(-1.02 + 2.04 * v), -1.02 + 2.04 * v), 1, 10, 0.009)


def ridge(z):
    t = abs(z) / 1.02
    return -0.62 * t - 0.070 * math.sin(math.pi * t) - 0.012 * (1 - t)


def tent(k):
    """The kth of its nine strips."""
    M = shift(-1.271 + 0.3178 * k, 2.77 - 0.012 * math.sin(math.pi * (k + 0.5) / 9) + 0.0045 * (k % 2), 0)
    M[1, 1] = 0.985 + 0.035 * math.sin(math.pi * (k + 0.5) / 9)
    return M


def red(b, colours, night):
    m = b.m
    frame = [bar((sx * 1.25, 0, z), (sx * 1.25, 2.20, z), 0.068, 0.068, 0.010) for sx in (-1, 1) for z in (-0.78, 0.78)]
    frame += [bar((-1.40, 2.185, z), (1.40, 2.185, z), 0.055, 0.070, 0.008) for z in (-0.80, 0.80)]
    frame += [bar((sx * 1.25, 2.10, -0.80), (sx * 1.25, 2.10, 0.80), 0.045, 0.060, 0.006) for sx in (-1, 1)]
    frame += [bar((sx * 1.25, 2.10, z * 0.86), (sx * 1.25, 2.68, 0), 0.045, 0.045, 0.006) for sx in (-1, 1) for z in (-1, 1)]
    frame += [bar((-1.42, 2.685, 0), (1.42, 2.685, 0), 0.060, 0.060, 0.008), bar((-1.25, 2.10, 0.30), (1.25, 2.10, 0.30), 0.040, 0.040, 0.005)]
    frame += [bar((sx * 1.25, 1.72, z), (sx * 0.86, 2.15, z), 0.045, 0.036, 0.005, about=(0, 0, 1)) for sx in (-1, 1) for z in (-0.79, 0.79)]
    b.build('stone-wood-grey', frame)
    m.add('stone-iron', join(*[tkit.block(sx * 1.25 - 0.040, sx * 1.25 + 0.040, 0, 0.10, z - 0.040, z + 0.040, bevel=0.004) for sx in (-1, 1) for z in (-0.78, 0.78)]), 'shell')
    for sx in (-1, 1):
        if sx > 0:
            guy(m, b, (sx * 1.33, 2.17, 0.84), (sx * 1.50, 1.09), 0.03)
        guy(m, b, (sx * 1.33, 2.17, -0.84), (sx * 1.50, -1.09), 0.03)
    # a counter, its front and ends framed and painted, a step of three shelves on it
    top, x0, x1, z0, z1 = 0.84, -1.10, 1.10, -0.56, 0.60
    m.add('stone-wood-worn', boards(x0 - 0.05, x1 + 0.05, 0.02, z1 + 0.05, top, 3, 0.036, 'red', 0.6), 'shell')
    stiles, panels = [], []
    for k in range(5):
        x = x0 + 0.035 + (x1 - x0 - 0.07) * k / 4
        stiles.append(bar((x, 0.0, z1 - 0.012), (x, top - 0.038, z1 - 0.012), 0.070, 0.028, 0.004, 1.0, about=(0, 0, 1)))
        if k < 4:
            w = (x1 - x0 - 0.07) / 4
            panels.append(bar((x + w / 2, 0.12, z1 - 0.026), (x + w / 2, top - 0.10, z1 - 0.026), w - 0.055, 0.022, 0.012, about=(0, 0, 1)))
    stiles += [bar((x0, y, z1 - 0.010), (x1, y, z1 - 0.010), 0.075, 0.030, 0.004, about=(0, 0, 1)) for y in (0.085, top - 0.078)]
    for sx, x in ((-1, x0), (1, x1)):
        stiles += [bar((x, 0, z), (x, top - 0.038, z), 0.028, 0.070, 0.004, 1.0, about=(0, 0, 1)) for z in (z0 + 0.035, 0.02, z1 - 0.045)]
        stiles += [bar((x, y, z0), (x, y, z1 - 0.02), 0.028, 0.075, 0.004, 1.0) for y in (0.085, top - 0.078)]
        panels += [bar((x - sx * 0.012, 0.12, (a + c) / 2), (x - sx * 0.012, top - 0.10, (a + c) / 2), 0.022, c - a - 0.02, 0.008, about=(0, 0, 1)) for a, c in ((z0 + 0.06, -0.005), (0.045, z1 - 0.07))]
    b.build('stone-paint-blue', stiles)
    b.build('stone-paint-cream', panels)
    treads = [(top + 0.16, 0.02, -0.18), (top + 0.36, -0.17, -0.37), (top + 0.60, -0.36, -0.58)]
    out = []
    for k, (y, za, zb) in enumerate(treads):
        low = (treads[k - 1][0] if k else top) - 0.012                       # each riser stands on the shelf below it
        out.append(bar((x0, y - 0.013, (za + zb) / 2), (x1, y - 0.013, (za + zb) / 2), abs(za - zb), 0.026, 0.005, 1.2, 0.55, y, None, True))
        out.append(bar((x0 + 0.02, (low + y - 0.02) / 2, za - 0.022), (x1 - 0.02, (low + y - 0.02) / 2, za - 0.022), y - 0.02 - low, 0.012, 0.002, about=(0, 0, 1)))
    for x in (x0 + 0.012, x1 - 0.012):
        out.append(tkit.prism([(0.0, top - 0.02), (0.0, top + 0.134), (-0.19, top + 0.134), (-0.19, top + 0.334), (-0.38, top + 0.334), (-0.38, top + 0.574), (-0.57, top + 0.574), (-0.57, top - 0.02)], x - 0.010, x + 0.010, 'x'))
    b.build('stone-timber', out)
    for y, za, zb in treads:
        rail(b, x0 + 0.03, x1 - 0.03, y, za - 0.012, high=0.036)
    n = 7                                                                   # its back, boarded, two of the boards mended, and the potter's own things on it
    b.build('stone-wood-grey', [bar((x0 + (x1 - x0) * (k + 0.5) / n, 0.02 + 0.01 * (k % 3), z0 - 0.004), (x0 + (x1 - x0) * (k + 0.5) / n, top + 0.56 + 0.012 * (k % 2), z0 - 0.004), (x1 - x0) / n - 0.005, 0.016, about=(0, 0, 1)) for k in range(n)])
    b.build('stone-timber', [bar((x0 + 0.02, y, z0 - 0.022), (x1 - 0.02, y, z0 - 0.022), 0.070, 0.022, about=(0, 0, 1)) for y in (0.30, 1.16)] + [bar((-0.92, 0.33, z0 - 0.022), (0.88, 1.13, z0 - 0.022), 0.060, 0.020, 0.004, about=(0, 0, 1))])
    keeper(b, z0 - 0.034, ((-0.70, 1.18, 'apron'), (0.05, 1.18, 'coil'), (0.55, 1.18, 'broom')))
    # the tray of cards: three rows standing on edge between partitions, five fanned before it, and tokens in a dish
    tx, tz = -0.70, 0.37
    M = place(tx, top, tz, 7)
    walls = [slat(-0.20, 0.20, 0, 0.008, -0.13, 0.13)] + [slat(x - 0.004, x + 0.004, 0.006, 0.052, -0.13, 0.13) for x in (-0.20, -0.067, 0.067, 0.20)] + [slat(-0.204, 0.204, 0.0, 0.056, z - 0.005, z + 0.005) for z in (-0.13, 0.13)]
    m.add('stone-wood-red', geo(join(*walls)).xf(M), 'shell')
    for row in range(3):
        n = (13, 9, 11)[row]
        for k in range(n):
            lean = 62 + 10 * math.sin(k * 1.3 + row)
            N = M @ place(-0.133 + 0.133 * row + b.some(-0.004, 0.004), 0.050 + (0.012 if (k * 7 + row) % 6 == 0 else 0), 0.100 - 0.0165 * k, 0) @ rot('x', lean)
            b.put('card', 0, 0, 0, 0, 1.0, None, 'shell', M=N)
            if k == 0 or (k * 7 + row) % 6 == 0:
                b.put('mark', 0, 0, 0, 0, 1.0, ('stone-paint-red', 'stone-paint-blue', 'stone-paint-green')[row], 'shell', M=N)
    for k in range(5):
        N = place(-0.30, top + 0.001 + 0.0014 * k, 0.50, 26 - 15 * k) @ shift(0, 0, -0.10)
        b.put('card', 0, 0, 0, 0, 1.0, None, 'shell', M=N)
        b.put('mark', 0, 0, 0, 0, 1.0, ('stone-paint-red', 'stone-paint-green', 'stone-paint-blue', 'stone-cloth-violet', 'stone-paint-black')[k], 'shell', M=N)
        b.put('lozenge', 0, 0.0006, 0, 0, 0.62, None, 'shell', M=N)
    for k in range(10):
        b.put('coin', -0.97 + 0.030 * math.sin(2.4 * k) * (k > 3), top + 0.003 + 0.0028 * (k if k < 4 else 0), 0.52 + 0.034 * math.cos(2.4 * k) * (k > 3), None, 1.25, ('stone-gold', 'stone-gold', 'stone-copper')[k % 3], 'shell')
    crate(b, -0.55, 0.92, -9, 0.58, 0.26, 0.40, 'stone-wood-grey')
    for k, (x, z) in enumerate(((-0.70, 0.90), (-0.42, 0.94), (-0.56, 1.00), (-0.26, 0.76))):
        b.put('straw', x, 0.14 if k < 3 else 0, z, None, 1.35, None, 'shell')
    for x, z, s_ in ((0.42, 0.92, 1.0), (0.86, 0.86, 0.78), (1.20, 0.42, 0.60)):
        b.put('dolium', x, 0.038, z, None, s_, None, 'shell')
        b.build('stone-wood-grey', [bar((x - 0.17 * s_ - 0.03, 0.019, z + dz * s_), (x + 0.17 * s_ + 0.03, 0.019, z + dz * s_), 0.170 * s_, 0.038) for dz in (-0.09, 0.09)])
    # a side cloth rolled up under the back eave and tied
    roll = [[(-1.22 + 2.44 * i / 16, 2.075 + (0.052 + 0.006 * math.sin(i * 2.3)) * math.cos(TAU * j / 10) - 0.018 * abs(math.sin(i * math.pi / 4)), -0.86 + (0.050 + 0.006 * math.sin(i * 1.7 + j)) * math.sin(TAU * j / 10)) for j in range(10)] for i in range(17)]
    for layer, one, two in (('day', colours[0], colours[1]), ('night', night, 'stone-cloth-violet')):
        two_ = two if layer == 'day' else 'stone-cloth-ochre'
        for k in range(9):
            b.put('width', 0, 0, 0, 0, 1.0, (one, two_)[k % 2], layer, M=tent(k))
        m.add(one, loft(roll), layer)
        for k in range(5):
            b.put('lashing', -1.0 + 0.5 * k, 2.066, -0.86, 0, (1.42, 0.5, 1.42), None, layer, rz=90)
        for s in (0, 1):
            for k in range(14):
                x, z = -1.43 + 2.86 * (k + 0.5) / 14, 1.02 * (2 * s - 1)
                y = (tent(min(8, int((x + 1.43) / 0.3178))) @ np.array([0, ridge(z), z, 1.0]))[1]
                b.put('fringe', x, y, z, 0, 1.0, 'stone-cloth-ochre' if layer == 'day' else 'stone-gold', layer, rx=b.some(-3, 6))

    # by day: glazed ware on the steps, glass above it, straw everywhere
    glaze = ('stone-glaze-green', 'stone-glaze-honey', 'stone-glaze-blue', 'stone-glaze-red')
    y1, y2, y3 = (t[0] for t in treads)
    for k, (x, n, g) in enumerate(((-0.96, 3, 3), (-0.72, 3, 1), (0.14, 3, 0), (0.40, 1, 3))):
        for j in range(n):
            b.put('bowl', x + b.some(-0.004, 0.004), y1 + 0.022 * j, -0.085, None, b.some(0.80, 0.84), glaze[(g + (j > 2)) % 4])
    for k in range(8):
        b.put('cup', (-0.54 + 0.105 * k) if k < 5 else 0.60 + 0.115 * (k - 5), y1, -0.085 + 0.025 * math.sin(k * 2.0), None, b.some(0.92, 1.1), glaze[(k * 3) % 4])
    for k, (x, what, g, s_) in enumerate(((-0.95, 'vase', 2, 0.60), (-0.76, 'jug', 1, 0.66), (-0.55, 'crock', 0, 0.74), (-0.32, 'vase', 3, 0.56), (-0.13, 'jug', 1, 0.60), (0.08, 'crock', 2, 0.70), (0.31, 'jug', 0, 0.68), (0.53, 'vase', 2, 0.62), (0.74, 'jug', 1, 0.62), (0.95, 'crock', 0, 0.72))):
        b.put(what, x, y2, -0.27 + b.some(-0.015, 0.015), b.some(-50, 230), s_, glaze[g])
    for k, (x, what, mat, s_) in enumerate(((-0.95, 'round', 'stone-glass', (1.1, 1.0, 1.1)), (-0.76, 'gourd', 'stone-glaze-blue', (0.85, 1.1, 0.85)), (-0.58, 'faceted', 'stone-glass', (1.1, 1.1, 1.1)), (-0.41, 'faceted', 'stone-glaze-green', (0.72, 1.25, 0.72)), (-0.20, 'gourd', 'stone-glass', (1.05, 1.05, 1.05)), (0.02, 'round', 'stone-glass', (1.15, 0.66, 1.15)), (0.20, 'faceted', 'stone-glass', (0.85, 1.30, 0.85)), (0.39, 'gourd', 'stone-glaze-blue', (1.1, 0.80, 1.1)), (0.60, 'round', 'stone-glass', (0.80, 0.95, 0.80)), (0.78, 'faceted', 'stone-glaze-green', (1.15, 0.80, 1.15)), (0.96, 'gourd', 'stone-glass', (0.80, 0.95, 0.80)))):
        b.put(what, x, y3, -0.47 + b.some(-0.02, 0.02), None, s_, mat)
    b.put('jug', 0.10, top, 0.44, 200, 1.0, 'stone-glaze-honey')
    b.put('vase', 0.34, top, 0.24, 40, 1.0, 'stone-glaze-red')
    b.put('crock', 0.56, top, 0.42, None, 1.0, 'stone-glaze-blue')
    for x, y, z, q, mat in ((0.10, 0.108, 0.44, 0.0915, 'stone-paint-cream'), (0.10, 0.060, 0.44, 0.0815, 'stone-glaze-red'), (0.34, 0.155, 0.24, 0.0825, 'stone-glaze-honey'), (0.34, 0.214, 0.24, 0.0710, 'stone-paint-cream'), (0.56, 0.100, 0.42, 0.0990, 'stone-paint-cream'), (0.56, 0.136, 0.42, 0.0945, 'stone-glaze-honey')):
        b.put('stripe', x, top + y, z, 0, (q, 0.024, q), mat)               # lines painted round it on the wheel
    for x, y, z, q, mat in ((-0.28, 0.135, 0.075, 0.095, 'stone-paint-cream'), (0.02, 0.120, 0.080, 0.084, 'stone-glaze-green')):
        for w_ in (1.28, 0.60):
            b.put('stripe', x, top + y, z, 0, (q * w_, 0.022, q * w_), mat, M=place(x, top + y, z) @ rot('x', 76) @ shift(0, 0.15 * q if w_ < 1 else 0.215 * q, 0) @ shift(-x, -top - y, -z))
    for j in range(5):
        b.put('plate', 0.90, top + 0.0085 * j, 0.36, None, 1.0 - 0.012 * j, glaze[(2, 2, 1, 2, 2)[j]])
    b.put('bowl', 0.90, top + 0.056, 0.36, None, 1.0, 'stone-glaze-red')
    b.put('plate', -0.28, top + 0.135, 0.075, 0, 0.95, 'stone-glaze-blue', rx=76)
    b.put('plate', 0.02, top + 0.120, 0.080, 0, 0.84, 'stone-glaze-honey', rx=76)
    for k, (x, y, z, rx) in enumerate(((-0.70, 0.16, 0.90, 70), (-0.55, 0.15, 0.98, 80), (-0.40, 0.17, 0.88, 64), (-0.52, 0.22, 0.84, 30))):
        b.put('bowl', x, y, z, None, 1.05, glaze[k], rx=rx)
    b.put('jug', -0.38, 0.16, 1.00, 60, 0.85, 'stone-glaze-green', rx=64)
    b.put('plate', 0.42, 0.626, 0.92, None, 1.12, 'stone-wood-worn')
    b.put('cup', 0.47, 0.643, 0.92, None, 1.0, 'stone-glaze-red')
    b.put('straw', 0.10, top, 0.30, None, 0.9)
    slip(b, 0.32, top, 0.55, -8, 1.0, 5)
    slip(b, -1.02, top, 0.20, -30, 0.9, 2)

    # after hours: what glows, what turns, what tells the hour
    rows = [('tall', 'v', 'cork', 0.78), ('round', 'a', 'stopper', 0.66), ('squat', 'c', 'lid', 0.80), ('gourd', 'm', 'cork', 0.68), ('faceted', 'g', 'lid', 0.80), ('round', 'a', 'seal', 0.70), ('squat', 'c', 'lid', 0.74), ('tall', 'v', 'stopper', 0.72), ('gourd', 'm', 'cork', 0.60)]
    for k, (kind, paint, stop, s_) in enumerate(rows):
        bottle(b, kind, -0.98 + 0.165 * k + (0.13 if k > 3 else 0) + b.some(-0.012, 0.012), y1, -0.085 + b.some(-0.015, 0.015), s_, PAINTS[paint], stop, k % 3 != 2, -18)
    b.put('candle', 0.64, y1, -0.08, None, 1.0, None, 'night')
    b.put('flame', 0.64, y1 + 0.080, -0.08, 0, 1.0, None, 'night')
    b.put('oil', 0.86, y1, -0.09, 200, 0.95, None, 'night')
    b.put('stand', -0.94, y2, -0.27, 0, 1.1, None, 'night')
    b.put('orb', -0.94, y2 + 0.048, -0.27, 0, 1.1, PAINTS['v'], 'night')
    bottle(b, 'footed', -0.70, y2, -0.27, 0.80, PAINTS['a'], 'stopper', False, 0)
    b.put('matrix', -0.46, y2, -0.27, 0, 1.2, None, 'night')
    b.put('gem', -0.46, y2 + 0.012, -0.27, 30, 1.0, PAINTS['v'], 'night')
    b.put('oil', -0.22, y2, -0.27, 150, 1.05, None, 'night')
    b.put('matrix', 0.02, y2, -0.27, 90, 1.0, None, 'night')
    b.put('gem', 0.02, y2 + 0.010, -0.27, 160, 0.85, PAINTS['v'], 'night')
    for k in range(4):
        book(b, 0.27 + 0.044 * k, y2 + 0.0, -0.27, 0, (1.0, 1.0, 0.9 - 0.08 * (k % 2)), ('stone-paint-red', 'stone-leather', 'stone-paint-green', 'stone-paint-blue')[k], M=place(0.27 + 0.046 * k, y2 + 0.082, -0.27, 0) @ shift(-0.27 - 0.044 * k, -y2, 0.27) @ shift(0.27 + 0.044 * k, y2, -0.27) @ rot('z', 90) @ shift(-0.27 - 0.044 * k, -y2, 0.27))
    b.put('squat', 0.90, y2, -0.27, 0, 1.15, PAINTS['c'], 'night')
    b.put('lid', 0.90, y2 + 0.1265, -0.27, 0, 0.038, None, 'night')
    for k, (x, s_) in enumerate(((-0.86, 1.05), (-0.22, 0.86), (0.50, 1.15))):       # lamps for sale, standing on the top step
        b.put('globelet', x, y3 + 0.038 * s_, -0.47, 0, s_, None, 'night')
        b.put('cagelet', x, y3 + 0.038 * s_, -0.47, 30 * k, s_, 'stone-copper' if k == 1 else 'stone-bronze', 'night')
    b.put('sphere', -0.54, y3, -0.47, 20, 1.0, None, 'night')
    for q, ax, az in ((0.088, 90, 0), (0.081, 24, 60), (0.075, 60, -40)):
        b.put('wire', -0.54, y3 + 0.196, -0.47, 20, (q, q * 2.6, q), 'stone-bronze', 'night', rx=ax, rz=az)
    b.put('crock', 0.14, y3, -0.47, 70, 0.80, 'stone-glaze-blue', 'night')
    b.put('footed', 0.84, y3, -0.47, 0, 1.0, PAINTS['a'], 'night')
    b.put('stopper', 0.84, y3 + 0.258, -0.47, 0, 0.013, None, 'night')
    book(b, 0.16, top, 0.38, 24, 1.15, 'stone-paint-green')
    book(b, 0.17, top + 0.047, 0.385, 6, 1.0, 'stone-leather')
    b.put('scroll', 0.17, top + 0.088, 0.385, 40, 0.9, None, 'night')
    b.put('stand', 0.62, top, 0.36, 0, 1.45, None, 'night')
    b.put('orb', 0.62, top + 0.063, 0.36, 0, 1.45, PAINTS['v'], 'night')
    for k, (x, z, w) in enumerate(((0.88, 0.40, 60), (0.94, 0.38, 72), (0.91, 0.39, 64))):
        y = top + (0.041 if k == 2 else 0)
        b.put('scroll', x, y, z, w, 1.0, None, 'night')
        b.put('band', x, y + 0.021, z, w, 1.0, 'stone-cloth-red', 'night')
    for k, (x, z) in enumerate(((-0.70, 0.92), (-0.52, 0.86), (-0.42, 0.98))):
        bottle(b, ('gourd', 'round', 'faceted')[k], x, 0.13, z, 1.15, PAINTS['mag'[k]], ('cork', 'seal', 'cork')[k], False, 0, lean=(7, -5, 9)[k])
    b.put('moss', 0.42, 0.538, 0.92, None, (0.118, 0.11, 0.118), None, 'night')
    mushrooms(b, ((0.40, 0.90, 1.5), (0.47, 0.95, 1.0), (0.36, 0.98, 0.9)), 0.543, ('c', 'm'))
    mushrooms(b, ((1.12, 1.00, 1.1), (1.22, 0.94, 0.8)), 0.0, ('m', 'c'))
    for k, x in enumerate((-1.02, -0.62, 0.52, 0.98)):                      # small lamps along the front beam, unlit by any light of their own
        b.m.add('stone-iron', tube([(x, 2.15, 0.80), (x, 2.02, 0.80)], 0.003, 4), 'night')
        b.put('globelet', x, 1.875, 0.80, 0, 0.62, None, 'night')
        b.put('cagelet', x, 1.875, 0.80, 20 * k, 0.62, 'stone-copper' if k % 2 else 'stone-bronze', 'night')
    for k, x in enumerate((-0.30, 0.76)):
        bundle(b, x, 2.08, 0.30, 0.9, ('stone-petal-gold', 'stone-petal-violet')[k], 'night', 'grey')
    lantern(b, 0.10, 2.08, 0.30, 1.35, 60.0, 0.04)


# -- the violet stall: cloth, spices and small wares, tea and potions

@thing('dag', 'stone-cloth-violet')
def _():
    """A tongue of the pavilion's border: drawn in at the head, swelling, and brought to a point."""
    w = lambda v: 0.129 * (1.0 if v < 0.45 else max(0.03, math.cos((v - 0.45) / 0.55 * math.pi / 2) ** 0.75))
    return sheet(lambda u, v: ((2 * u - 1) * w(v), 0.012 - 0.215 * v, 0.018 * math.sin(math.pi * u) * v), 4, 3, 0.007)


@thing('drop', 'stone-gold')
def _():
    return lathe([(0, -0.046), (0.012, -0.030), (0.006, -0.012), (0, 0)], 8)


HALF = (1.40, 0.92)


def pavilion(u, v):
    """Round its border by u, from its peak to its border by v."""
    a, c = HALF
    s = (u % 1.0) * 16
    if s < 5:
        x, z, t = -a + 2 * a * s / 5, c, s / 5
    elif s < 8:
        x, z, t = a, c - 2 * c * (s - 5) / 3, (s - 5) / 3
    elif s < 13:
        x, z, t = a - 2 * a * (s - 8) / 5, -c, (s - 8) / 5
    else:
        x, z, t = -a, -c + 2 * c * (s - 13) / 3, (s - 13) / 3
    dip = math.sin(math.pi * t)
    k = 1.0 - 0.055 * dip * v
    return (x * v * k, 2.215 + 0.70 * (1 - v) ** 1.75 - 0.075 * dip * v ** 1.5 + 0.008 * math.sin(s * 5.0) * v, z * v * k)


def drape(x0, x1, z0, z1, y, hem, seed=0, clear=()):
    """A cloth over a table: flat above, falling in folds all round and deepest at the corners."""
    n = 84
    a, c = (x1 - x0) / 2, (z1 - z0) / 2
    edge = []
    per = 4 * (a + c)
    for k in range(n):
        s = per * k / n
        for lx, sx, sz, dx, dz in ((2 * a, -a, c, 1, 0), (2 * c, a, c, 0, -1), (2 * a, a, -c, -1, 0), (2 * c, -a, -c, 0, 1)):
            if s < lx:
                break
            s -= lx
        x, z = sx + dx * s, sz + dz * s
        out = Vector((-dz, 0, dx))
        near = min(s, lx - s)
        if near < 0.12:                                                     # round the corner, not square to either side
            out = (out + Vector((dx, 0, dz)) * (1 - near / 0.12) * (-1 if s < lx / 2 else 1)).normalized()
        edge.append((x, z, out, max(0.0, 1.0 - near / 0.16), s))
    rings = []
    for t, y_ in ((0, y), (0.0, y - 0.012), (0.18, y - 0.10), (0.45, y - 0.24), (1.0, hem), (0.9, hem + 0.06)):
        ring = []
        for k, (x, z, out, corner, s) in enumerate(edge):
            fold = math.sin(s * 17.0 + 1.3 * math.sin(s * 5.0 + seed)) * (0.55 + 0.45 * math.sin(s * 3.1 + seed))
            q = (0.004 if y_ == y else 0.014) + t * (0.034 + 0.050 * fold + 0.055 * corner)
            if y_ == hem + 0.06:
                q -= 0.02
            ring.append((x + out.x * q, y_ + (0.010 * math.sin(s * 6) - 0.07 * corner if t >= 0.9 else 0), z + out.z * q))
        rings.append(ring)
    cloth = loft(rings)
    for x in clear:                                                          # the top cut beside what lies on it, so the dark under that stays under it
        flat = [f for f in cloth.faces if all(abs(v.co.y - y) < 1e-5 for v in f.verts)]
        bmesh.ops.bisect_plane(cloth, geom=list(dict.fromkeys(g for f in flat for g in (f, *f.edges, *f.verts))), plane_co=(x, y, 0), plane_no=(1, 0, 0), dist=1e-5)
    return cloth


@thing('tray', 'stone-wood-red')
def _():
    """A round shelf of radius 1 and height 1: laid at any width."""
    return lathe([(0, 0), (0.96, 0), (1.0, 0.45), (0.965, 1.0), (0, 1.0)], 28)


def violet(b, colours, night):
    m = b.m
    for sx in (-1, 1):
        for z in (-0.76, 0.76):
            b.put('foot', sx * 1.24, 0, z, None, (0.80, 0.55, 0.80), 'stone-lead', 'shell')
            b.put('pole', sx * 1.24, 0.07, z, None, (0.86, 2.17, 0.86), 'stone-paint-green', 'shell')
            for k in range(3):
                b.put('collar', sx * 1.24, 0.62 + 0.62 * k, z, None, 0.0300, 'stone-gold', 'shell')
            if sx < 0 or z < 0:
                guy(m, b, (sx * 1.24, 2.20, z), (sx * 1.49, math.copysign(1.08, z)), 0.05)
    rails = [tube([(-1.30, 2.165, z), (1.30, 2.165, z)], 0.020, 10) for z in (-0.76, 0.76)] + [tube([(sx * 1.24, 2.19, -0.80), (sx * 1.24, 2.19, 0.80)], 0.018, 10) for sx in (-1, 1)]
    rails += [tube([(lambda p: (p[0], p[1] - 0.032, p[2]))(pavilion(c / 16, v)) for v in (0.88, 0.60, 0.32, 0.04)], 0.016, 3, caps=False) for c in (0, 5, 8, 13)] + [tube([(-1.24, 1.93, -0.70), (1.24, 1.93, -0.70)], 0.017, 10)]
    b.build('stone-paint-green', rails)
    m.add('stone-gold', lathe([(0, 2.86), (0.075, 2.875), (0.082, 2.89), (0.045, 2.925), (0.018, 2.95), (0.040, 2.985), (0.044, 3.01), (0.020, 3.045), (0.008, 3.07), (0, 3.12)], 16), 'shell')
    # a table under a cloth, its legs turned, with a runner across it
    top = 0.80
    m.add('stone-cloth-blue', drape(-1.10, 1.10, -0.50, 0.54, top - 0.004, 0.30, 2, (-1.01, 0.41)), 'shell')
    b.build('stone-timber-dark', [bar((x, 0, z), (x, 0.60, z), 0.075, 0.075) for x in (-0.95, 0.95) for z in (-0.38, 0.42)])
    # level on the table, over its edge clear of the cloth's folds, and hanging
    lie = {0: (-0.118, -0.572), 1: (0.004, -0.530), 9: (0.004, 0.558), 10: (-0.118, 0.594)}
    def run(u, v):
        dy, z = lie.get(round(v * 10), (0.003 + 0.0025 * math.sin(u * 13 + v * 9), -0.50 + 1.04 * (v - 0.10) / 0.80))
        return -0.98 + 1.36 * u + 0.012 * math.sin(v * 9), top + dy, z
    m.add('stone-cloth-ochre', sheet(run, 6, 10, 0.004), 'shell')
    for k in range(7):
        b.put('fringe', -0.88 + 0.194 * k, 0.690, 0.596, 0, (0.96, 0.62, 1.0), 'stone-cloth-cream', 'shell')
    # three round trays on a turned post, each with its rail
    cx, cz = 0.70, 0.10
    tiers = ((0.815, 0.310), (1.120, 0.245), (1.400, 0.175))
    m.add('stone-timber', move(lathe([(0, 0.80), (0.10, 0.80), (0.105, 0.812), (0.034, 0.835), (0.022, 0.87), (0.030, 0.92), (0.018, 0.97), (0.026, 1.03), (0.017, 1.09), (0.040, 1.12), (0.030, 1.15), (0.018, 1.20), (0.026, 1.27), (0.016, 1.34), (0.034, 1.398), (0.015, 1.46), (0.026, 1.53), (0, 1.60)], 11), cx, 0, cz), 'shell')
    for y, r_ in tiers:
        b.put('tray', cx, y - 0.018, cz, None, (r_, 0.022, r_), 'stone-timber', 'shell')
        b.put('wire', cx, y + 0.044, cz, None, (r_ - 0.016, 0.26, r_ - 0.016), None, 'shell')
        n = round(r_ * 24)
        for k in range(n):
            b.put('baluster', cx + (r_ - 0.016) * math.sin(TAU * k / n), y + 0.004, cz + (r_ - 0.016) * math.cos(TAU * k / n), 0, 1.0, None, 'shell')
    b.put('basket', 0.42, 0, 0.92, 0, (1.2, 1.5, 1.2), None, 'shell')
    chest = [bar((-0.55, 0.13, 0.90), (-0.55, 0.13, 1.18), 0.52, 0.24, 0.014, 1.0, 0.1, about=(0, 1, 0)) ]
    b.build('stone-wood-worn', chest)
    lid_ = tkit.prism([(0.88 + 0.16 * (1 - math.cos(math.pi * k / 8)), 0.255 + 0.085 * math.sin(math.pi * k / 8)) for k in range(9)], -0.82, -0.28, 'x', 0.004)
    m.add('stone-wood-worn', lid_, 'shell')
    straps = []
    for x in (-0.72, -0.38):
        arc = [(0.876 + 0.164 * (1 - math.cos(math.pi * k / 5)), 0.253 + 0.097 * math.sin(math.pi * k / 5)) for k in range(6)]
        straps.append(tkit.prism(arc, x - 0.018, x + 0.018, 'x'))
        straps.append(slat(x - 0.018, x + 0.018, 0.012, 0.252, 1.178, 1.186))
    m.add('stone-iron', join(*straps, tkit.block(-0.585, -0.515, 0.19, 0.27, 1.176, 1.190, bevel=0.003), move(torus(0.022, 0.004, 14, 5), -0.55, 0.17, 1.20)), 'shell')
    for layer, one, two, trim in (('day', colours[0], colours[1], 'stone-gold'), ('night', 'stone-cloth-violet', night, 'stone-gold')):
        for k in range(16):
            g = lambda u, v: (lambda p: (p[0], p[1] + (0.004 if k % 2 else -0.004), p[2]))(pavilion(u, v))
            m.add((one, two)[k % 2], sheet(g, 1, 5, 0.009, (k - 0.04) / 16, (k + 1.04) / 16, 0.03, 1.0), layer)
            for j in (0.25, 0.75):
                x, y, z = pavilion((k + j) / 16, 1.0)
                yaw = 0 if k < 5 else 90 if k < 8 else 180 if k < 13 else 270
                b.put('dag', x, y, z, yaw, 1.0 if k < 5 or 8 <= k < 13 else (1.10, 1.0, 1.0), (one, two)[k % 2], layer, rx=b.some(-4, 5))
                b.put('drop', x, y - 0.200, z, 0, 1.0, trim, layer)

    # by day
    dyes = ('stone-cloth-red', 'stone-cloth-blue', 'stone-cloth-ochre', 'stone-cloth-green', 'stone-cloth-violet', 'stone-cloth-teal', 'stone-cloth-cream')
    for k, (x, w, h) in enumerate(((-0.96, 0.95, 0.98), (-0.50, 0.85, 0.90), (-0.07, 0.86, 1.00), (0.36, 0.80, 0.86), (0.74, 0.74, 0.96), (1.05, 0.52, 0.80))):
        b.put('hanging', x, 1.948, -0.70, 0, (w, h, 0.85), dyes[(0, 6, 5, 2, 4, 3)[k]])
    for k, (x, y, z) in enumerate(((-0.68, 0.0, -0.36), (-0.68, 0.0, -0.215), (-0.66, 0.0, -0.07), (-0.70, 0.114, -0.288), (-0.65, 0.114, -0.143), (-0.68, 0.228, -0.215))):
        b.put('bolt', x, top + 0.006 + y, z, b.some(-3, 3), 1.0, dyes[(1, 3, 0, 2, 4, 6)[k]])
    for k in range(4):
        b.put('folded', -0.80 + b.some(-0.008, 0.008), top + 0.006 + 0.064 * k, 0.28, b.some(-4, 4), b.some(0.95, 1.0), dyes[(5, 2, 0, 1)[k]])
    for k in range(3):
        b.put('folded', -0.38 + b.some(-0.008, 0.008), top + 0.006 + 0.064 * k, 0.12, 6 + b.some(-4, 4), 0.86, dyes[(6, 4, 3)[k]])
    spices = ('stone-petal-gold', 'stone-petal-red', 'stone-cloth-ochre', 'stone-cloth-brown', 'stone-leaf-olive', 'stone-cloth-red', 'stone-fruit-gold', 'stone-fur-white', 'stone-leather', 'stone-petal-gold', 'stone-petal-red')
    k = 0
    for (y, r_), n, s_ in zip(tiers, (6, 4, 1), (0.86, 0.80, 0.95)):
        for j in range(n):
            a = TAU * j / n + 0.4 * n
            d = (r_ - 0.108) if n > 1 else 0.075
            x, z = cx + d * math.sin(a), cz + d * math.cos(a)
            b.put('bowl', x, y, z, None, s_, ('stone-wood-worn', 'stone-copper', 'stone-glaze-green')[k % 3])
            w = b.some(200, 340)
            b.put('spice', x, y + 0.055 * s_, z, w, (0.95 * s_, b.some(0.85, 1.25) * s_, 0.95 * s_), spices[k % len(spices)])
            if k in (1, 4, 8):
                b.put('scoop', x + 0.030 * s_ * math.cos(math.radians(w)), y + 0.088 * s_, z - 0.030 * s_ * math.sin(math.radians(w)), w, 0.8, rz=12)
            k += 1
    b.put('mirror', -0.42, top + 0.026, 0.42, 12, 1.0, None, rx=-14)
    b.put('book', -0.42, top, 0.385, 90, (0.5, 0.9, 0.8), 'stone-wood-red')
    for k, (x, z, w) in enumerate(((-0.20, 0.42, 20), (-0.12, 0.46, 34), (-0.05, 0.40, 5))):
        b.put('comb', x, top + 0.007, z, w, 1.0, ('stone-horn', 'stone-wood-red', 'stone-horn')[k], rx=-90)
    for k, (x, z) in enumerate(((0.10, 0.42), (0.23, 0.46), (0.17, 0.32))):
        b.put('purse', x, top + 0.004, z, None, 1.0, ('stone-leather', 'stone-cloth-red', 'stone-leather')[k])
    for j, (r_, mat) in enumerate(((0.070, 'stone-glaze-blue'), (0.055, 'stone-gold'))):
        for k in range(11 if j == 0 else 9):
            a = TAU * k / (11 if j == 0 else 9)
            b.put('bead', 0.02 + 0.30 * j + r_ * math.sin(a), top + 0.004, 0.21 - 0.04 * j + 0.8 * r_ * math.cos(a), None, 1.75, mat)
    for k, (ln, wide, lean, dye) in enumerate(((0.86, 0.95, 80, 5), (0.98, 0.80, 84, 0), (0.80, 1.00, 77, 2), (0.92, 0.86, 82, 6))):
        a = 0.35 + TAU * k / 4 + b.some(-0.1, 0.1)
        b.put('roll', 0.42 + 0.088 * math.sin(a), 0.085 + 0.30 * ln, 0.92 + 0.088 * math.cos(a), math.degrees(a) - 90, (ln, wide, wide), dyes[dye], rz=lean)
    b.put('sack', -1.0, 0, 0.62, None, 0.85, None, 'shell')
    b.put('spice', -1.0, 0.270, 0.62, 200, (1.55, 1.0, 1.55), 'stone-petal-gold')
    slip(b, 0.30, top + 0.004, 0.47, 18, 0.9, 5)

    # after hours: the kettle in the middle, cups before it, flasks round the stand
    kx, kz = -0.50, 0.06
    m.add('stone-tufa', move(lathe([(0, 0), (0.26, 0), (0.27, 0.012), (0.255, 0.030), (0, 0.032)], 22), kx, top + 0.004, kz), 'night')
    b.put('cauldron', kx, top + 0.034, kz, 24, 1.0, None, 'night')
    b.put('brew', kx, top + 0.034, kz, 0, 1.0, None, 'night')
    for k in range(7):
        a, d = 2.4 * k, 0.045 * math.sqrt(k + 0.4)
        b.put('bubble', kx + d * math.sin(a), top + 0.324, kz + d * math.cos(a), None, b.some(0.6, 1.7), None, 'night')
    m.add('stone-copper', tube([(kx + 0.03, top + 0.30, kz), (kx + 0.13, top + 0.42, kz + 0.02), (kx + 0.24, top + 0.60, kz + 0.04), (kx + 0.262, top + 0.605, kz + 0.044), (kx + 0.264, top + 0.585, kz + 0.044)], [0.008, 0.0065, 0.0075, 0.006, 0.004], 7), 'night')
    for k in range(5):                                                      # embers kept under it
        b.put('bubble', kx + 0.05 * math.sin(2.4 * k) * (0.4 + 0.3 * k), top + 0.036, kz + 0.05 * math.cos(2.4 * k) * (0.4 + 0.3 * k), None, 1.7, 'lit-ember', 'night')
    ring = [[('round', 'm', 'stopper', 0.98), ('faceted', 'c', 'cork', 1.0), ('squat', 'a', 'lid', 0.95), ('tall', 'v', 'stopper', 1.1), ('round', 'g', 'cork', 0.9), ('footed', 'm', 'stopper', 0.88), ('gourd', 'c', 'seal', 1.0), ('squat', 'a', 'lid', 0.88)],
            [('footed', 'm', 'stopper', 0.86), ('round', 'g', 'cork', 0.86), ('gourd', 'c', 'cork', 0.88), ('tall', 'v', 'seal', 0.95), ('faceted', 'c', 'lid', 0.95)],
            [('round', 'm', 'stopper', 0.72), ('squat', 'a', 'lid', 0.74), ('tall', 'v', 'cork', 0.78)]]
    for (y, r_), row in zip(tiers, ring):
        for j, (kind, paint, stop, s_) in enumerate(row):
            a = 360 * j / len(row) + 25 + b.some(-5, 5)
            d = r_ - (0.078 if r_ < 0.2 else 0.092)
            bottle(b, kind, cx + d * math.sin(math.radians(a)), y + 0.004, cz + d * math.cos(math.radians(a)), s_, PAINTS[paint], stop, True, a)
    b.put('pot', -0.08, top + 0.006, 0.30, 205, 1.05, None, 'night')
    for k, (x, z, g) in enumerate(((0.10, 0.44, 'stone-glaze-green'), (0.21, 0.37, 'stone-glaze-green'), (0.02, 0.47, 'stone-glaze-honey'), (-0.86, 0.40, 'stone-glaze-honey'))):
        b.put('cup', x, top + 0.005, z, None, 0.9, g, 'night')
    for k, (x, z, s_) in enumerate(((-0.92, -0.30, 1.0), (-0.70, -0.38, 0.84), (-0.95, -0.08, 0.72))):
        b.put('crock', x, top + 0.004, z, None, s_, ('stone-glaze-green', 'stone-glaze-honey', 'stone-glaze-green')[k], 'night')
    b.put('bowl', -0.84, top + 0.005, 0.20, None, 1.05, 'stone-wood-worn', 'night')
    b.put('spice', -0.84, top + 0.062, 0.20, None, (1.05, 0.7, 1.05), 'stone-leaf-olive', 'night')
    b.put('scoop', -0.82, top + 0.10, 0.21, 40, 0.9, None, 'night')
    b.put('mortar', 0.06, top + 0.004, 0.02, 60, 1.0, None, 'night')
    b.put('mortar', 0.36, top + 0.004, -0.34, 200, 0.8, 'stone-copper', 'night')
    b.put('candle', 0.27, top + 0.004, 0.50, None, 1.0, None, 'night')
    b.put('flame', 0.27, top + 0.084, 0.50, 0, 1.0, None, 'night')
    book(b, 0.10, top + 0.004, -0.26, 70, 1.0, 'stone-paint-green')
    b.put('moss', 0.42, 0.185, 0.92, None, (0.160, 0.16, 0.160), None, 'night')
    mushrooms(b, ((0.36, 0.86, 1.35), (0.50, 0.96, 1.7), (0.42, 1.03, 0.9), (0.55, 0.84, 0.8)), 0.195, ('c', 'v'))
    mushrooms(b, ((-1.02, 0.60, 1.3), (-0.93, 0.66, 0.9)), 0.255, ('v', 'c'))
    for k, x in enumerate((-1.06, -0.84, -0.62, -0.38, -0.16, 0.08, 0.32, 0.56, 0.80, 1.04)):
        bundle(b, x, 1.918, -0.70, b.some(1.0, 1.45), ('stone-petal-violet', 'stone-petal-gold', 'stone-petal-red')[(k * 2) % 3], 'night', (True, False, 'grey')[k % 3])
    b.put('scroll', -0.55, 0.336, 1.05, 14, 1.2, None, 'night')
    b.put('band', -0.55, 0.361, 1.05, 14, 1.2, None, 'night')
    m.add('stone-rope', tube([(0.02, 2.84, 0.0), (0.05, 2.45, 0.05), (0.06, 2.10, 0.07)], 0.005, 5), 'night')
    lantern(b, 0.06, 2.12, 0.07, 1.45, 60.0, 0.05)


# -- the cart

@thing('jar', 'stone-clay')
def _():
    """An amphora for the road: long in the body, stopped with pitch."""
    body = lathe([(0, 0), (0.026, 0.002), (0.040, 0.05), (0.110, 0.18), (0.158, 0.36), (0.162, 0.47), (0.128, 0.58), (0.056, 0.665), (0.050, 0.77), (0.071, 0.79), (0.068, 0.828), (0, 0.822)], 14)
    return join(body, *[tube([(s * 0.050, 0.765, 0), (s * 0.110, 0.775, 0), (s * 0.140, 0.735, 0), (s * 0.132, 0.64, 0), (s * 0.112, 0.585, 0)], [0.016, 0.015, 0.015, 0.015, 0.020], 3, caps=False) for s in (-1, 1)])


@thing('bung', 'stone-soot')
def _():
    return lathe([(0.054, 0.822), (0.050, 0.842), (0.030, 0.850), (0, 0.852)], 12)


@thing('felloe', 'stone-timber-dark')
def _():
    """A fifth of a wheel's rim, about the axle at nought, which runs along x."""
    return loft([[(x, q * math.sin(a), q * math.cos(a)) for q, x in ((0.482, -0.028), (0.490, -0.034), (0.551, -0.034), (0.551, 0.034), (0.490, 0.034), (0.482, 0.028))] for a in (TAU * (0.006 + 0.988 * i / 7) / 5 for i in range(8))])


@thing('strake', 'stone-iron')
def _():
    """The iron over it."""
    return loft([[(x, q * math.sin(a), q * math.cos(a)) for q, x in ((0.548, -0.037), (0.562, -0.037), (0.566, 0.0), (0.562, 0.037), (0.548, 0.037))] for a in (TAU * i / 35 for i in range(8))])


@thing('spoke', 'stone-timber-dark')
def _():
    return tube([(0, 0, q) for q in (0.075, 0.18, 0.32, 0.486)], [0.028, 0.018, 0.025, 0.020], 10, caps=False)


@thing('hub', 'stone-timber-dark')
def _():
    return turn(lathe([(0.056, -0.128), (0.060, -0.07), (0.095, -0.040), (0.095, 0.040), (0.062, 0.07), (0.056, 0.134), (0, 0.137)], 14), 'z', 90)


def wheel(b, x, y, facing, at):
    """Ten turned spokes in five felloes, tyred with iron and bound at the hub."""
    A = place(x, y, 0, 0 if facing > 0 else 180) @ rot('x', at)
    b.put('hub', 0, 0, 0, 0, 1.0, 'stone-wood-grey', 'shell', M=A)
    for k in range(10):
        b.put('spoke', 0, 0, 0, 0, 1.0, 'stone-wood-grey', 'shell', rx=36 * k + 18, M=A)
        if k % 2:
            b.put('felloe', 0, 0, 0, 0, 1.0, 'stone-wood-grey', 'shell', rx=36 * k, M=A)
    for k in range(5):
        b.put('strake', 0, 0, 0, 0, 1.0, None, 'shell', rx=72 * k + 30, M=A)
    for q, x_ in ((0.063, 0.078), (0.063, -0.078), (0.060, 0.125)):
        b.put('wire', x_, 0, 0, 0, (q, q * 6, q), 'stone-iron', 'shell', rz=90, M=A)


@thing('osier', 'stone-wicker')
def _():
    """The basket a great flask travels in: rods and two hoops, open above."""
    rods = [tube([(0.158 * math.sin(a), 0, 0.158 * math.cos(a)), (0.202 * math.sin(a), 0.10, 0.202 * math.cos(a)), (0.188 * math.sin(a), 0.215, 0.188 * math.cos(a))], 0.0085, 3, caps=False) for a in (TAU * k / 9 for k in range(9))]
    return join(*rods, *[torus(q, t, 14, 3, (0, y, 0)) for q, y, t in ((0.204, 0.10, 0.010), (0.190, 0.208, 0.014))])


def roped(load, a, b, foot=0.95, thick=0.0095, slack=0.055, n=9):
    """A rope thrown over a load from rail to rail, a to b: it lies on what stands highest under it and hangs between. load: [(shape, matrix)], each taken for
    a turned one about its own y axis."""
    solid = []
    for g, M in load:
        q, ys = np.hypot(g.V[:, 0], g.V[:, 2]), np.round(g.V[:, 1], 3)
        rows = sorted({float(v) for v in ys})
        solid.append((np.linalg.inv(M), np.array(rows), np.array([np.median(q[ys == v]) for v in rows])))
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    ts, up = np.linspace(0, 1, 57), np.arange(foot, 1.75, 0.006)

    def high(t):
        x, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t
        P = np.stack([np.full(len(up), x), up, np.full(len(up), z), np.ones(len(up))])
        top = foot
        for inv, rows, wide in solid:
            q = inv @ P
            r = np.hypot(q[0], q[2])
            under = (q[1] > rows[0]) & (q[1] < rows[-1]) & (r < np.interp(q[1], rows, wide))
            top = max(top, float(up[under].max()) if under.any() else foot)
        return top + thick
    floor = np.array([a[1], *[high(t) for t in ts[1:-1]], b[1]])
    held = [0]                                                          # drawn tight it would touch only these
    while held[-1] < len(ts) - 1:
        i = held[-1]
        held.append(max(range(i + 1, len(ts)), key=lambda j: ((floor[j] - floor[i]) / (ts[j] - ts[i]), j)))
    path = np.interp(ts, ts[held], floor[held])
    for i, j in zip(held, held[1:]):                                    # and slack it hangs from one to the next, but not into what is there
        for m in range(i + 1, j):
            s = (m - i) / (j - i)
            path[m] = max(floor[m], path[m] - 4 * slack * s * (1 - s) * min(1.0, 2.2 * (ts[j] - ts[i])))
    keep = sorted({0, len(ts) - 1, *sorted(range(1, len(ts) - 1), key=lambda m: -abs(path[m - 1] - 2 * path[m] + path[m + 1]))[:(n - 2) // 2], *[round(v) for v in np.linspace(0, len(ts) - 1, n - (n - 2) // 2)]})
    return tube([(a[0] + (b[0] - a[0]) * ts[m], path[m], a[2] + (b[2] - a[2]) * ts[m]) for m in keep], thick, 5)


def cart():
    """A two-wheeled cart, shafts toward +z, which what stands between them carries (districts/south_beasts.py); a wheel chocked. Jars and a sack in straw by day; great flasks after hours."""
    m = tkit.Model('cart')
    b = Lay(m, 'cart')
    r = tkit.rng('cart-boards')
    planks_ = [bar((-0.60 + 0.20 * k + 0.10, 0.655 + 0.003 * r.random(), -0.98 - 0.02 * r.random()), (-0.60 + 0.20 * k + 0.10, 0.655, 0.98), 0.194, 0.030) for k in range(6)]
    b.build('stone-wood-grey', planks_)
    body = [bar((sx * 0.46, 0.605, -1.0), (sx * 0.46, 0.605, 1.0), 0.07, 0.075, 0.008) for sx in (-1, 1)]
    body += [bar((-0.62, 0.61, z), (0.62, 0.61, z), 0.07, 0.06, 0.006) for z in (-0.88, 0.88)] + [bar((-0.66, 0.56, 0), (0.66, 0.56, 0), 0.085, 0.085, 0.010)]
    for sx in (-1, 1):
        for z in (-0.95, -0.32, 0.32, 0.95):
            lean = 0.05 if abs(z) < 0.5 else 0.04
            body.append(bar((sx * 0.612, 0.62, z), (sx * (0.612 + lean), 1.05, z), 0.050, 0.034, 0.006, about=(1, 0, 0)))
        body += [bar((sx * (0.625 + 0.02 * k), y, -1.0), (sx * (0.625 + 0.02 * k), y, 1.0), 0.020, w, 0.004, 1.0, 2.0, k, None, True) for k, (y, w) in enumerate(((0.755, 0.115), (0.895, 0.105), (1.012, 0.050)))]
        shaft = [(sx * 0.50, 0.615, 0.80), (sx * 0.47, 0.66, 1.30), (sx * 0.40, 0.76, 1.85), (sx * 0.38, 0.78, 2.34)]
        body.append(tube(shaft, [0.040, 0.038, 0.032, 0.026], 10))
        body.append(bar((sx * 0.440, 0.628, 1.44), (sx * 0.452, 0.545, 0.82), 0.045, 0.036, 0.005))      # the prop, up while there is a beast between them
    body += [bar((-0.60, y, z), (0.60, y, z), 0.022, w, 0.004, 1.0, 2.0, 0, None, True) for y, w in ((0.75, 0.13), (0.90, 0.12)) for z in (-0.985, 0.985)]
    body += [bar((-0.46, 0.560, 0.95), (0.46, 0.560, 0.95), 0.035, 0.030, 0.004), tube([(-0.49, 0.645, 1.12), (0.49, 0.645, 1.12)], 0.022, 10)]
    b.build('stone-wood-grey', body)
    pins = [slat(sx * 0.875 - 0.006, sx * 0.875 + 0.006, 0.51, 0.62, -0.008, 0.008) for sx in (-1, 1)] + [turn(torus(0.034, 0.006, 13, 4), 'x', 90)]
    move(pins[2], 0.38, 0.82, 2.30)
    m.add('stone-iron', join(*pins, *[tube([(sx * 0.66, 0.56, 0), (sx * 0.885, 0.56, 0)], 0.026, 10) for sx in (-1, 1)]), 'shell')
    for sx in (-1, 1):
        wheel(b, sx * 0.755, 0.56, sx, 11 if sx > 0 else 40)
    m.add('stone-wood-worn', join(*[tkit.prism([(s * 0.13, 0), (s * 0.40, 0), (s * 0.385, 0.105), (s * 0.350, 0.110)], -0.82, -0.69, 'x', 0.005) for s in (-1, 1)]), 'shell')
    # straw under the load, some of it over the side
    bed = tkit.block(-0.585, 0.585, 0.665, 0.735, -0.94, 0.94, bevel=0.02)
    tkit.dice(bed, 0.32)
    m.add('stone-straw', flora.rough(bed, 0.035, 7.0, 6), 'shell')
    for k in range(5):
        b.put('straw', b.some(-0.50, 0.50), 0.735, b.some(-0.74, 0.74), None, b.some(1.3, 1.9), None, 'shell')
    for x, z in ((-0.75, -1.05), (0.60, -1.10)):
        b.put('straw', x, 0.0, z, None, 1.5, None, 'shell')
    # by day
    heaped = tkit.block(-0.575, 0.575, 0.70, 0.925, -0.93, 0.40, bevel=0.03)
    tkit.dice(heaped, 0.28)
    m.add('stone-straw', flora.rough(heaped, 0.13, 5.5, 4), 'day')
    load = {'day': [], 'night': []}
    # leaning back on the tailboard and on one another, from three or four kilns
    for k, (x, z, s_, lean, side) in enumerate(((-0.36, -0.60, 0.98, 13, 3), (0.02, -0.58, 0.92, 16, -4), (0.38, -0.61, 0.88, 12, -6), (-0.19, -0.24, 0.96, 21, 5), (0.20, -0.21, 1.02, 20, -3), (-0.36, 0.11, 0.86, 29, 7), (0.06, 0.15, 0.93, 27, -5))):
        M = shift(x, 0.695, z) @ rot('x', -lean) @ rot('z', side) @ rot('y', b.some(0, 360))
        load['day'].append((made('jar'), M @ np.diag([s_, s_, s_, 1.0])))
        b.put('jar', 0, 0, 0, 0, s_, M=M, mat=('stone-clay-buff', 'stone-clay', 'stone-clay-ochre')[(k * 2 + k // 3) % 3])
        b.put('bung', 0, 0, 0, 0, s_, ('stone-soot', 'stone-wax', 'stone-soot')[k % 3], M=M)
    b.put('sack', 0.33, 0.72, 0.62, 20, 0.95, None, 'shell')
    b.put('basket', -0.22, 0.72, 0.68, 0, (0.95, 0.9, 0.95))
    heap(b, 'pippin', -0.22, 0.80, 0.68, 0.12, 8, 1.1, ('stone-fruit-gold', 'stone-fruit-red'), high=0.04)
    q = Lay(m, 'cart-straw')
    for k in range(5):                                                  # wisps of it stuffed between the jars and hanging through the slats
        edge = k % 4 == 3
        q.put('straw', q.some(-0.46, 0.46) if not edge else (-0.60 if k % 8 == 3 else 0.60), 0.80 + q.some(0, 0.05) if not edge else 0.82, q.some(-0.80, 0.34), None, q.some(1.4, 2.1), None, 'day', q.some(-25, 25), q.some(-25, 25))
    q.done()
    # after hours
    for k, (x, z, s_, p) in enumerate(((-0.33, -0.66, 1.08, 'c'), (0.18, -0.68, 0.92, 'm'), (0.35, -0.20, 1.0, 'c'), (-0.24, -0.16, 0.88, 'a'), (-0.34, 0.32, 1.05, 'm'), (0.12, 0.26, 0.90, 'a'))):
        M = place(x, 0.725, z, b.some(0, 360)) @ rot('z', b.some(-6, 6))
        load['night'].append((made('round'), M @ shift(0, 0.008, 0) @ np.diag([s_ * 2.60, s_ * 2.30, s_ * 2.60, 1.0])))
        b.put('round', 0, 0.008, 0, 0, (s_ * 2.60, s_ * 2.30, s_ * 2.60), PAINTS[p], 'night', M=M)
        b.put('osier', 0, 0, 0, 0, s_, None, 'night', M=M)
        b.put('cork' if k % 2 else 'seal', 0, 0.460 * s_, 0, None, 0.038 * s_, 'stone-wood-worn' if k % 2 else 'stone-paint-red', 'night', M=M)
        b.put('tag', 0, 0.385 * s_, 0, 0, 0.038 * s_, None, 'night', M=M)
    mushrooms(b, ((-0.30, 0.74, 1.6), (-0.18, 0.82, 1.1), (-0.40, 0.84, 0.9), (-0.06, 0.70, 0.8)), 0.72, ('m', 'c'))
    for layer in ('day', 'night'):                                          # the load roped down
        for z, dz in ((-0.42, 0.10), (0.05, -0.12)):
            m.add('stone-rope', roped(load[layer], (-0.672, 1.00, z), (0.672, 1.00, z + dz)), layer)
    for z in (-0.42, 0.05):
        for x in (-0.672, 0.672):
            b.put('lashing', x, 0.995, z if x < 0 else z + (0.10 if z < 0 else -0.12), 0, (0.72, 1.0, 0.72), None, 'shell', rx=90)
    b.done()
    m.light((0, 1.4, 0), 'lit-cyan', 60.0, 0.3, 'night')
    m.anchor('hitch', 0, 0, 2.5, 0)
    m.anchor('driver', -1.4, 0, 1.6, 0)
    return m


STALLS = {0: (cream, 180), 1: (red, 0), 2: (violet, 180)}


def stall(seed=0, cloth='stone-cloth-violet', night_cloth='stone-cloth-teal'):
    """One of the three, in the frame layout.py sets it down in."""
    build, yaw = STALLS[seed % 3]
    inner = tkit.Model('inner')
    b = Lay(inner, seed)
    build(b, (cloth, 'stone-cloth-cream'), night_cloth)
    b.done()
    m = tkit.Model('stall-%s' % (seed,))
    m.take(inner, place(0, 0, 0, yaw))
    m.anchor('seller', 0, 0, -1.2, 0)
    m.anchor('customer', 0.4, 0, 1.5, 180)
    return m


def install():
    props.stall = stall
    props.cart = cart
