# The south gate, the toll before it, the watch's gear, and the dovecote that is the town's post, made to be walked up to.
#
# civic.gate() and places.dovecote() still build the masses and the lamps; gate() and dovecote() here take out what was flat in them and set
# worked things in its place: bossed stone, a moulded arch, a portcullis of shod oak, cloth that hangs, nests with a depth. own() is what
# south_street.py's doves(), toll() and guardroom() were.
#
# What is laid more than twice is a shape in SHAPES, made once and set down by matrix (Put). Hands and feet of the figures are set to the toll's
# table (0.80 over the footway), its ledger, its stool, the crier's block (0.44) and the post's counter (1.03): those heights are theirs.
import functools
import math

import bpy  # noqa: F401
import numpy as np

import civic
import detail
import flora
import layout
import parts
import places
import props
import sculpt
import tkit
from polish import fronts, library, market, square, trades, walls
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, merge, move, place, prism, rot, scatter, shift, tube, turn

GONE = ('detail-doves', 'detail-toll', 'detail-guardroom')
FOOT = 0.14
STONE = 'stone-travertine'
TOWN = place(0, 0, 0, 180)                                          # the gate's frame turned to the town: +z is toward whoever comes down the street
WAS = {}
cache = functools.lru_cache(maxsize=None)


def size(*k):
    k = k * 3 if len(k) == 1 else k
    return np.diag([*k, 1.0])


def smooth(pts, n=4):
    return [tuple(p) for p in sculpt.curve([np.array(p, dtype=float) for p in pts], n)]


SHAPES = {}


def shape(name):
    """Names a function that makes one thing, laid many times."""
    def keep(fn):
        SHAPES[name] = fn
        return fn
    return keep


@cache
def made(name):
    g = SHAPES[name]()
    return g if isinstance(g, tkit.Geo) else geo(g)


class Put:
    """Shapes set down in a model, gathered by what they are and laid together at the end."""

    def __init__(self, m, seed):
        self.m, self.at, self.r = m, {}, tkit.rng(('gate', seed))

    def set(self, name, mat, M, layer='shell'):
        self.at.setdefault((layer, mat, name), []).extend([np.array(q, dtype=float) for q in M] if isinstance(M, list) else [np.array(M, dtype=float)])

    def wood(self, mat, a, b, w, t, layer='shell', M=None, about=None):
        """A squared timber from a to b, its arrises planed: w across, t thick."""
        q = market.stick(a, b, w, t, about).M
        self.set('timber', mat, q if M is None else M @ q, layer)

    def nail(self, M, r=0.014, mat='stone-iron', layer='shell'):
        self.set('nail', mat, M @ size(r / 0.02), layer)

    def done(self):
        uses = {}
        for (layer, _, name), Ms in self.at.items():
            uses[(layer, name)] = uses.get((layer, name), 0) + len(Ms)
        for (layer, mat, name), Ms in self.at.items():
            if uses[(layer, name)] == 2 and 60 <= made(name).tris <= 420:      # a pair is fetched twice and three are fetched once: the third lies in the first
                Ms, uses[(layer, name)] = [*Ms, Ms[0]], 3
            if len(Ms) == 1 and uses[(layer, name)] > 2:                # one of its paint, others of another: laid all the same, or it is fetched again
                Ms = Ms * 2
            self.m.add(mat, scatter(made(name), Ms) if len(Ms) > 1 else made(name).xf(Ms[0]), layer)
        self.at = {}


SHAPES['timber'] = lambda: market.planed(0.09, 0.09)
SHAPES['nail'] = lambda: walls.nail(0.02, 0.014, 8)


# -- the gate's stone

LEVELS = (0.0, 0.016, 0.019, 0.044, 0.060)


def boss(seed, plain=False):
    """A block as it was left by the mason: a drafted margin round it and the middle rough. 0.86 by 0.50, its face out along +z, standing on y = 0."""
    if plain:
        xs, lx = (-0.43, -0.424, -0.36, 0.0, 0.36, 0.424, 0.43), (0, 1, 3, 4, 3, 1, 0)
        ys, ly = (0.0, 0.006, 0.07, 0.43, 0.494, 0.50), (0, 1, 3, 3, 1, 0)
    else:
        xs, lx = (-0.43, -0.424, -0.390, -0.350, -0.13, 0.12, 0.350, 0.390, 0.424, 0.43), (0, 1, 2, 3, 4, 4, 3, 2, 1, 0)
        ys, ly = (0.0, 0.006, 0.038, 0.078, 0.25, 0.422, 0.462, 0.494, 0.50), (0, 1, 2, 3, 4, 3, 2, 1, 0)
    r = tkit.rng(('boss', seed))
    V = []
    for x, a in zip(xs, lx):
        for y, b in zip(ys, ly):
            k = min(a, b)
            out = LEVELS[k] + (0.030 * (r.random() - 0.45) if k >= 3 else 0.0)
            in_ = 0.008 * (r.random() - 0.5) if k in (2, 3) else 0.0
            V.append((x + in_, y + in_, out))
    n = len(ys)
    L = [i for a in range(len(xs) - 1) for b in range(n - 1) for i in (a * n + b, a * n + n + b, a * n + n + 1 + b, a * n + 1 + b)]
    return tkit.Geo(np.array(V, dtype=float), np.array(L), np.full(len(L) // 4, 4))


for _k in range(4):
    SHAPES['boss%d' % _k] = functools.partial(boss, _k)
for _k in range(2):
    SHAPES['block%d' % _k] = functools.partial(boss, 9 + _k, True)


def coursed(p, F, u0, u1, y0, rows, high=0.512, mat=STONE, fine=99, gap=0.011):
    """Courses of bossed blocks on a face F from u0 to u1, breaking joint, no two of a length; above row fine they are plainer."""
    r, w = p.r, u1 - u0
    for j in range(rows):
        cuts, x = [u0], u0 + (0.52 if j % 2 else 0.88) * (0.9 + 0.2 * r.random())
        while x < u1 - 0.42:
            cuts.append(x)
            x += 0.62 + 0.52 * r.random()
        cuts.append(u1)
        if w < 1.3 and len(cuts) > 2:
            cuts = [u0, u0 + w * (0.38 if j % 2 else 0.62), u1]
        for a, b in zip(cuts, cuts[1:]):
            name = 'boss%d' % int(4 * r.random()) if j < fine else 'block%d' % int(2 * r.random())
            flip = -1.0 if r.random() < 0.5 and j < fine else 1.0
            M = F @ shift((a + b) / 2, y0 + j * high, -0.004 * r.random()) @ size((b - a - gap) / 0.86, (high - gap) / 0.50, 0.85 + 0.3 * r.random())
            p.set(name, mat, M @ rot('z', 180) @ shift(0, -0.5, 0) if flip < 0 else M)


SHAPES['jamb'] = lambda: walls.without(geo(block(-0.135, 0.135, 0, 0.548, -0.9, 0.0, bevel=0.016)), lambda P: P[:, 2].max() < -0.88 or P[:, 1].max() < 0.001)


SHAPES['kerb'] = lambda: walls.stone(1.0, 0.405, 0.075, 40, n=3, wear=1.4, dip=0.014)
SHAPES['corner0'] = lambda: walls.corner_stone(0.29, 0.50, 0)
SHAPES['corner1'] = lambda: walls.corner_stone(0.50, 0.29, 0)


@shape('voussoir')
def _():
    h = 2.3 * math.tan(math.pi / 34)
    k = 2.82 * math.tan(math.pi / 34)
    return prism([(-h + 0.006, 2.3), (h - 0.006, 2.3), (k - 0.007, 2.82), (-k + 0.007, 2.82)], -1.2, 0.055, 'z', 0.020)


def arch(m, p, F):
    """The town's side of the gateway: cut voussoirs that go through the wall, a moulded band over them, a keystone with a rosette, imposts."""
    c = F @ shift(0, 3.6, 0)
    p.set('voussoir', STONE, [c @ rot('z', 180.0 / 17 * (k - 8)) for k in range(17) if k != 8])
    m.add(STONE, geo(prism([(-0.235, 2.27), (0.235, 2.27), (0.33, 3.05), (-0.33, 3.05)], -1.2, 0.15, 'z', 0.025)).xf(c))
    R = c @ shift(0, 2.68, 0.15)                                         # and on the keystone a rosette: two rounds of leaves about a boss
    p.set('laurel', 'stone-marble', [R @ rot('z', 45 * k + 22.5 * j) @ shift(0, 0.035, 0.004 + 0.022 * j) @ size(1.02 - 0.32 * j, 1.0 - 0.30 * j, 1.3) for j in (0, 1) for k in range(8)])
    m.add('stone-marble', geo(turn(lathe([(0, 0.078), (0.032, 0.070), (0.052, 0.040), (0.050, 0.0)], 14), 'x', 90)).xf(R))
    band = [(0.525, -0.02), (0.525, 0.060), (0.550, 0.072), (0.555, 0.092), (0.590, 0.100), (0.612, 0.132), (0.650, 0.140), (0.655, 0.158), (0.690, 0.158), (0.700, -0.02)]
    SHAPES['band'] = lambda: walls.without(geo(loft([[(-(2.3 + d) * math.sin(a), (2.3 + d) * math.cos(a), z) for d, z in band] for a in np.radians((-10.46, -3.5, 3.5, 10.46))])), lambda P: P[:, 2].max() < -0.019)
    p.set('band', STONE, [c @ rot('z', s * (16.6 + 20.9 * k)) for s in (-1, 1) for k in range(4)])
    for s in (-1, 1):
        x0, x1 = (2.16, 2.72) if s > 0 else (-2.72, -2.16)
        cap = [(-1.2, 0.0), (0.030, 0.0), (0.034, 0.030), (0.075, 0.050), (0.090, 0.085), (0.125, 0.096), (0.130, 0.170), (0.115, 0.180), (-1.2, 0.180)]
        m.add(STONE, geo(walls.bar(cap, [x0, x0 + 0.02, (x0 + x1) / 2, x1 - 0.02, x1], 'x', 0.006, s)).xf(F @ shift(0, 3.42, 0)))
        for j in range(6):                                              # the jamb: long and short stones, rubbed by axles
            p.set('jamb', STONE, F @ shift(s * 2.445, 0.06 + 0.56 * j, 0.030) @ size(0.29 / 0.27, 1.0, 1.22 / 0.9))


def passage(m, p):
    """Under the towers: a brick vault with a slot left in it for the portcullis, the stones it runs between, a sill worn by wheels."""
    for z0, z1 in ((0.05, 1.78), (-1.78, -0.62)):
        for k in range(6):
            A = TOWN @ shift(0, 3.70, z0) @ rot('z', 30.0 * k - 75)
            p.set('vault', 'stone-brick', A @ size(1, 1, z1 - z0))
            p.set('rib', STONE, A)
    for s in (-1, 1):
        for z in (-0.52, -0.08):
            for j in range(6):
                p.wood(STONE, (s * 2.535, 0.02 + 0.98 * j, z), (s * 2.535, 0.99 + 0.98 * j, z), 0.17, 0.20, M=TOWN, about=(0, 0, 1))
        m.add('stone-dark', geo(block(*sorted((s * 2.592, s * 2.61)), 0.0, 5.9, -0.45, -0.15, bevel=0)).xf(TOWN))
    r = tkit.rng('sill')
    xs = [-2.45, -1.52, -0.50, 0.62, 1.60, 2.45]
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        p.set('sill', 'stone-granite', TOWN @ shift((a + b) / 2, -0.10, -0.62) @ size(b - a - 0.012, 1, 1))
    p.set('sett', 'stone-basalt', [TOWN @ shift(x, -0.008 * r.random(), 0.02) for x in np.arange(-2.35, 2.3, 0.588)])
    p.set('socket', 'stone-dark', [TOWN @ shift(x, 0, -0.30) for x in UPRIGHTS])


def sector(r0, r1, z1, n=4):
    """Thirty degrees of a ring about +y, from z = 0 to z1: what shows of it from inside and from its ends."""
    a = np.radians(np.linspace(-15, 15, n + 1))
    g = geo(prism([(r0 * math.sin(t), r0 * math.cos(t)) for t in a] + [(r1 * math.sin(t), r1 * math.cos(t)) for t in a[::-1]], 0.0, z1, 'z'))
    return walls.without(g, lambda P: np.hypot(P[:, 0], P[:, 1]).min() > r1 - 0.03 or np.ptp(np.hypot(P[:, 0], P[:, 1])) > 0.05 and len(P) == 4)


SHAPES['vault'] = lambda: sector(2.56, 2.72, 1.0)
SHAPES['rib'] = lambda: sector(2.46, 2.565, 0.22)
SHAPES['sill'] = lambda: walls.stone(1.0, 0.155, 0.62, 21, n=5, wear=1.6, dip=0.018)
SHAPES['sett'] = lambda: walls.without(geo(block(0.006, 0.58, -0.10, 0.028, 0.0, 0.54, bevel=0.014)), lambda P: P[:, 1].max() < 0.01)
SHAPES['socket'] = lambda: block(-0.062, 0.062, 0.030, 0.0575, -0.062, 0.062, bevel=0)
UPRIGHTS = [-2.35 + 0.47 * k for k in range(11)]
RAILS = [0.66 + 0.62 * k for k in range(9)]


@shape('spike')
def _():
    ring = lambda a, b, y: [(a, y, b), (-a, y, b), (-a, y, -b), (a, y, -b)]      # noqa: E731
    return loft([ring(0.046, 0.036, 0.36), ring(0.050, 0.040, 0.355), ring(0.050, 0.040, 0.315), ring(0.045, 0.035, 0.31), ring(0.047, 0.037, 0.18), ring(0.003, 0.003, 0.0)])


def portcullis(m, p):
    """Down: oak uprights shod in iron, rails across them strapped and riveted at every crossing, and two chains to lift it by."""
    Z = -0.30
    for x in UPRIGHTS:
        p.wood('stone-wood-grey', (x, 0.27, Z), (x, 6.3, Z), 0.084, 0.064, M=TOWN)
        p.set('spike', 'stone-iron', TOWN @ shift(x, 0.012, Z))
    for y in RAILS:
        p.wood('stone-wood-grey', (-2.5, y, Z + 0.058), (2.5, y, Z + 0.058), 0.092, 0.050, M=TOWN)
        p.wood('stone-iron', (-2.5, y, Z + 0.087), (2.5, y, Z + 0.087), 0.046, 0.010, M=TOWN)
        for x in UPRIGHTS:
            p.set('stud', 'stone-iron', TOWN @ shift(x, y, Z + 0.091))
    by = {}
    for x in (-1.41, 1.41):
        trades.chain(by, (x, 3.80, Z + 0.125), (x, 6.3, Z + 0.125), 0.105)
        p.set('ring', 'stone-iron', TOWN @ shift(x, 3.79, Z + 0.115))
    for (mat, name), Ms in by.items():
        m.add(mat, scatter(trades.piece(name), [TOWN @ M for M in Ms]))


SHAPES['stud'] = lambda: walls.nail(0.027, 0.020, 8)
SHAPES['ring'] = lambda: fronts.torus(0.052, 0.012, 16, 6)


# -- the banners

WIDE = 0.90


def cloth_z(x, y):
    """How far the banner stands off the wall: it is flat along its pole and falls into folds that lean with its weight."""
    t = np.clip((10.2 - y) / 4.6, 0, 1.1)
    return 0.20 + (0.012 + 0.085 * t) * np.sin(6.6 * x + 1.4 * np.sin(1.3 * t + 0.6)) + 0.035 * t * np.sin(13.0 * x + 2.2 * t) + 0.05 * t * t


def lifted(shape_, off, step=0.16):
    """A flat figure laid on the banner's cloth: cut small and bent with it."""
    bm = tkit.dice(shape_, step) or shape_
    for v in bm.verts:
        v.co.z += float(cloth_z(v.co.x, v.co.y)) + off
    return geo(bm)


@shape('banner')
def _():
    low = lambda x: 5.18 + 0.75 * abs(x) / WIDE + 0.05 * math.sin(5 * x)      # noqa: E731
    return fronts.sheet(lambda s, t: ((s - 0.5) * 2 * WIDE * (1 - 0.05 * math.sin(math.pi * t)), 10.24 + (low((s - 0.5) * 2 * WIDE) - 10.24) * t, float(cloth_z((s - 0.5) * 2 * WIDE, 10.24 + (low((s - 0.5) * 2 * WIDE) - 10.24) * t))), 20, 14, 0.014)


@shape('banner-border')
def _():
    low = lambda x: 5.18 + 0.75 * abs(x) / WIDE + 0.05 * math.sin(5 * x)      # noqa: E731

    def at(s, t, d=0.0):
        x = (s - 0.5) * 2 * WIDE
        y = 10.24 + (low(x) - 10.24) * t
        return (x * (1 - 0.05 * math.sin(math.pi * t)), y, float(cloth_z(x, y)))
    out = [fronts.sheet(at, 1, 14, 0.026, s=q, t=(0.05, 0.975)) for q in ((0.035, 0.075), (0.925, 0.965))]
    out += [fronts.sheet(at, 18, 1, 0.026, s=(0.035, 0.965), t=q) for q in ((0.945, 0.972), (0.055, 0.075), (0.090, 0.098))]
    return merge(out)


@shape('tassel')
def _():
    return lathe([(0, 0), (0.010, -0.004), (0.016, -0.018), (0.010, -0.034), (0.028, -0.150), (0, -0.146)], 6)


@shape('loop')
def _():
    ring = [(0.062 * math.cos(a), 0.070 * math.sin(a)) for a in np.linspace(-0.4 * math.pi, 1.4 * math.pi, 11)]
    return prism([(z, y) for z, y in ring] + [(z * 0.88, y * 0.88) for z, y in reversed(ring)], -0.055, 0.055, 'x')


def on_cloth(x, y, turn_=0.0, s=1.0):
    """Where something lies on the banner: flat on its cloth at (x, y)."""
    e = 0.02
    n = np.array([-(float(cloth_z(x + e, y)) - float(cloth_z(x - e, y))) / (2 * e), 0.0, 1.0])
    n /= np.linalg.norm(n)
    u = np.cross((0, 1.0, 0), n)
    u /= np.linalg.norm(u)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, np.cross(n, u), n, (x, y, float(cloth_z(x, y)) + 0.030)
    return M @ rot('z', turn_) @ size(s)


def flat(outline):
    """One face looking out along +z."""
    return tkit.Geo(np.array([(x, y, 0.0) for x, y in outline], dtype=float), np.arange(len(outline)), np.array([len(outline)]))


def draped(strips):
    """Bands of cloth of gold on the banner: each a list of (left, right) pairs of points, followed over the folds."""
    V, L = [], []
    for pairs in strips:
        n = max(1, round(max(math.dist(a, b) for a, b in pairs) / 0.06))       # as many across as the folds ask for
        b = len(V)
        for a, c in pairs:
            for x, y in np.linspace(a, c, n + 1):
                V.append((x, y, float(cloth_z(x, y)) + 0.030))
        for k in range(len(pairs) - 1):
            for j in range(n):
                i = b + (n + 1) * k + j
                (ax, ay, _), (bx, by, _), (cx, cy, _) = V[i], V[i + 1], V[i + n + 1]
                f = (i, i + 1, i + n + 2, i + n + 1)
                L += f if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0 else f[::-1]
    return tkit.Geo(np.array(V, dtype=float), np.array(L), np.full(len(L) // 4, 4))


SHAPES['oak'] = lambda: flat([(0, -0.125), (0.022, -0.085), (0.060, -0.050), (0.040, -0.018), (0.070, 0.030), (0.036, 0.062), (0.040, 0.100), (0, 0.138), (-0.040, 0.100), (-0.036, 0.062), (-0.070, 0.030), (-0.040, -0.018), (-0.060, -0.050), (-0.022, -0.085)])
SHAPES['star'] = lambda: flat([((1.0 if k % 2 == 0 else 0.38) * -math.sin(math.pi * k / 5), (1.0 if k % 2 == 0 else 0.38) * math.cos(math.pi * k / 5)) for k in range(10)])


@shape('tower')
def _():
    y = 7.85
    walls_ = [[(-w, y + v), (w, y + v)] for w, v in ((0.17, -0.25), (0.155, -0.10), (0.145, 0.05), (0.19, 0.10), (0.19, 0.17))]
    teeth = [[[(a, y + 0.165), (a + 0.075, y + 0.165)], [(a, y + 0.26), (a + 0.075, y + 0.26)]] for a in (-0.19, -0.0375, 0.115)]
    tails = [[[(-0.03 * s, y - 0.46), (0.05 * s, y - 0.50)], [(0.10 * s, y - 0.62), (0.18 * s, y - 0.60)], [(0.12 * s, y - 0.78), (0.24 * s, y - 0.74)]] for s in (-1, 1)]
    return draped([walls_, *teeth, *tails])


@shape('moon')
def _():
    y, pairs = 7.85, []
    for t in np.linspace(0, 1, 14):
        a = 0.62 + (TAU - 1.24) * t
        w = 0.135 * math.sin(math.pi * t) ** 0.75
        pairs.append([(0.46 * math.sin(a), y + 0.46 * math.cos(a)), ((0.46 - w) * math.sin(a), y + 0.02 * math.sin(math.pi * t) + (0.46 - w) * math.cos(a))])
    return draped([pairs])


def emblem(p, F, layer):
    """By day a wreath of oak round a tower, tied with a ribbon; after hours a moon and the stars about it."""
    y0 = 7.85
    if layer == 'day':
        p.set('tower', 'stone-gold', F, layer)
        for s in (-1, 1):
            for k in range(8):
                a = 0.30 + 2.42 * k / 7
                for q, lean in ((0.42, 24), (0.50, -30)):
                    x, y = -s * q * math.sin(a), y0 - q * math.cos(a)
                    p.set('oak', 'stone-gold', F @ on_cloth(x, y, math.degrees(s * a) + s * (90 + lean) + (0 if s < 0 else 180) * 0, 0.92), layer)
    else:
        p.set('moon', 'stone-gold', F, layer)
        for x, y, q in ((0.02, 0.10, 0.17), (0.40, 0.74, 0.10), (-0.46, 0.80, 0.08), (0.0, -0.92, 0.11), (-0.42, -0.95, 0.07), (0.44, -0.80, 0.07)):
            p.set('star', 'stone-gold', F @ on_cloth(x, y0 + y, 8, q), layer)


@shape('banner-pole')
def _():
    pole = turn(tube([(0, -1.18, 0), (0, 1.18, 0)], 0.036, 12), 'z', 90)
    knob = [(0, -0.02), (0.045, -0.02), (0.050, 0.0), (0.034, 0.018), (0.058, 0.060), (0.050, 0.105), (0.020, 0.135), (0.014, 0.200), (0, 0.235)]
    return join(pole, *[move(turn(lathe(knob, 12), 'z', -90 * s), s * 1.18, 0, 0) for s in (-1, 1)])


SHAPES['pole-hook'] = lambda: join(tube([(0, 10.62, 0.0), (0, 10.64, 0.12), (0, 10.44, 0.20), (0, 10.24, 0.20), (0, 10.22, 0.28), (0, 10.32, 0.30)], 0.014, 5), block(-0.05, 0.05, 10.52, 10.74, -0.01, 0.02, bevel=0))


def banners(m, p):
    for s in (-1, 1):
        F = TOWN @ shift(6.2 * s, 0, 4.0)
        p.set('banner-pole', 'stone-wood-red', F @ shift(0, 10.30, 0.20))
        p.set('loop', 'stone-leather', [F @ shift(x, 10.30, 0.20) for x in (-0.78, -0.47, -0.16, 0.16, 0.47, 0.78)])
        p.set('pole-hook', 'stone-iron', [F @ shift(x, 0, 0) for x in (-1.0, 1.0)])
        for layer, mat in (('day', 'stone-cloth-red'), ('night', 'stone-cloth-violet')):
            p.set('banner', mat, F, layer)
            p.set('banner-border', 'stone-cloth-ochre' if layer == 'day' else 'stone-cloth-cream', F, layer)
            emblem(p, F, layer)
        for k in range(15):
            x = WIDE * (2 * (k + 0.5) / 15 - 1) * 0.985
            y = 5.18 + 0.75 * abs(x) / WIDE + 0.05 * math.sin(5 * x)
            p.set('tassel', 'stone-cloth-ochre', F @ shift(x, y + 0.012, float(cloth_z(x, y))))


# -- fire on the wall

def cresset(m, p, F, seed):
    """An iron basket on a scrolled bracket: billets in it, soot up the wall behind, and after hours a fire."""
    SHAPES['cresset-arm'] = lambda: (join(block(-0.055, 0.055, -0.66, 0.10, -0.005, 0.022, bevel=0.007), tube(smooth([(0, -0.58, 0.02), (0, -0.50, 0.16), (0, -0.30, 0.30), (0, -0.06, 0.34)]), [0.017] * 6 + [0.015] * 7, 6),
                                 tube(fronts.spiral(0.155, -0.235, 0.115, 0.020, 200, 1.35, 11), 0.011, 4), tube([(0, 0.02, 0.01), (0, 0.02, 0.27)], 0.013, 8), tube([(0, -0.04, 0.34), (0, 0.10, 0.34)], [0.026, 0.040], 10)))
    p.set('cresset-arm', 'stone-iron', F)
    B = F @ shift(0, 0.06, 0.34)
    p.set('cresset-rib', 'stone-iron', [B @ rot('y', 36.0 * k) for k in range(10)])
    for y, q in ((0.07, 0.128), (0.18, 0.172), (0.30, 0.196)):
        p.set('cresset-hoop', 'stone-iron', B @ shift(0, y, 0) @ size(q, 1.0, q))
    for name, (y, tilt, yaw) in zip(('wood-a', 'wood-b', 'wood-a', 'wood-b'), ((0.06, 62, 20), (0.08, 70, 140), (0.10, 58, 250), (0.05, 86, 310))):
        q = trades.piece(name)
        s = 0.36 / float(np.ptp(q.V, axis=0).max())
        for piece, mat in ((q, 'stone-timber'), (trades.piece(name.replace('wood', 'bark')), 'stone-soot')):
            m.add(mat, piece.xf(B @ shift(0, y, 0) @ rot('y', yaw) @ rot('x', tilt - 90) @ size(s)))
    m.add('lit-blaze', props.flames(0.15, 0.50, 7, ('cresset', seed)).xf(B @ shift(0, 0.12, 0)), 'night')


@shape('cresset-rib')
def _():
    return tube(smooth([(0, 0.0, 0.03), (0, 0.03, 0.10), (0, 0.10, 0.145), (0, 0.22, 0.182), (0, 0.33, 0.200), (0, 0.365, 0.215)], 2), [0.010] * 9 + [0.006, 0.004], 5)


@shape('cresset-hoop')
def _():
    return lathe([(1.0, -0.011), (1.045, -0.011), (1.045, 0.011), (1.0, 0.011), (1.0, -0.011)], 24)


def growth(m, seed, spots, tufts):
    """What has rooted in the joints: capers hanging from the string courses, grass along the plinths."""
    r, out = tkit.rng(('growth', seed)), []
    for F, x, y, z, n, q in spots:
        for _ in range(n):
            d = np.array([r.gauss(0, 0.8), -0.9 + r.gauss(0, 0.45), 0.35 + 0.25 * r.random()])
            d /= np.linalg.norm(d)
            nrm = np.array([0.15 * r.gauss(0, 1), 0.35, 1.0])
            nrm = nrm - d * (nrm @ d)
            nrm /= np.linalg.norm(nrm)
            s = q * (0.6 + 0.7 * r.random())
            T = np.eye(4)
            T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = np.cross(d, nrm) * s, d * s, nrm * s, (x + 0.16 * r.gauss(0, 1), y + 0.03 * r.random(), z + 0.03 * r.random())
            out.append(F @ T)
    m.add('stone-sprig-box', scatter(flora.card(0.95, 1), out))
    m.add('stone-blade-grass', scatter(flora.card(1.0), [F @ place(x, y - 0.25 * q, z, 360 * r.random(), q * (0.7 + 0.6 * r.random())) for F, x, y, z, q in tufts]))


@shape('laurel')
def _():
    """One leaf of the carved wreath, its rib standing up: base at the origin, tip along +y."""
    V = [(0, 0, 0), (0.030, 0.050, 0), (0.036, 0.105, 0), (0.0, 0.185, 0.010), (-0.036, 0.105, 0), (-0.030, 0.050, 0), (0, 0.045, 0.030), (0, 0.115, 0.034)]
    F = [(0, 1, 6), (1, 2, 7), (1, 7, 6), (2, 3, 7), (3, 4, 7), (4, 5, 6), (4, 6, 7), (5, 0, 6)]
    return tkit.Geo(np.array(V, dtype=float), np.array(F).ravel(), np.full(len(F), 3))


SHAPES['round-shield'] = lambda: turn(lathe([(0, 0.200), (0.115, 0.085), (0.315, 0.040), (0.345, 0.090), (0.430, 0.0)], 16), 'x', 90)
SHAPES['panel-ribbon'] = lambda: join(*[tube([(s * 0.02, -0.43, 0.050), (s * 0.15, -0.50, 0.050), (s * 0.27, -0.61, 0.035), (s * 0.40, -0.57, 0.020)], [0.046, 0.036, 0.034, 0.010], 3) for s in (-1, 1)])


def panel(m, p, C):
    """What is carved over the arch: a wreath of laurel, tied, between two shields. Laid leaf by leaf, and each shield in few enough faces to be left whole."""
    p.set('panel-ribbon', 'stone-marble', C)
    for s in (-1, 1):
        m.add('stone-marble', geo(made('round-shield')).xf(C @ shift(s * 1.04, 0, 0) @ size(0.88, 1.18, 1.0)))
        for k in range(11):
            a = 0.16 + 2.66 * k / 10                                    # from the knot up its side
            up = math.degrees(math.atan2(-s * math.cos(a), math.sin(a)))
            for q, lean, z in ((0.385, -20, 0.022), (0.455, 26, 0.008)):
                p.set('laurel', 'stone-marble', C @ shift(s * q * math.sin(a), -q * math.cos(a), z) @ rot('z', up - s * lean) @ size(1.05))


def gate():
    m = WAS['gate']()
    p = Put(m, 'gate')
    library.take_out(m, 'shell', 'stone-marble', lambda lo, hi: lo[1] > 7.0 and hi[1] < 8.42)
    panel(m, p, TOWN @ shift(0, 7.75, 3.03))
    for key in (('day', 'stone-cloth-red'), ('night', 'stone-cloth-violet'), ('day', 'stone-gold'), ('night', 'stone-gold'), ('night', 'lit-blaze'), ('shell', 'stone-iron')):
        m.parts.pop(key, None)
    library.take_out(m, 'shell', 'stone-timber', lambda lo, hi: lo[1] > 10.0)
    library.take_out(m, 'shell', STONE, lambda lo, hi: hi[2] < -1.7 and lo[1] > 3.4 and hi[1] < 7.0 and hi[0] < 2.96 and lo[0] > -2.96)
    for mat in ('stone-dark', STONE):                                    # the first coat's arrow loops stood behind the banners
        library.take_out(m, 'shell', mat, lambda lo, hi: hi[2] < -3.7 and lo[1] > 5.3 and hi[1] < 11.0 and hi[0] - lo[0] < 0.7 and 5.8 < abs(lo[0] + hi[0]) / 2 < 6.6)
    for key in [k for k in m.parts if k[0] == 'shell']:                  # the guard-room doors under the towers: one made, both laid
        library.take_out(m, *key, lambda lo, hi: hi[1] < 2.75 and 2.2 < abs(lo[0] + hi[0]) / 2 < 3.1 and hi[0] - lo[0] < 0.9 and -1.4 < (lo[2] + hi[2]) / 2 < -1.0 and hi[2] - lo[2] < 1.9)
    one = tkit.Model('guard-door')
    parts.door(one, np.eye(4), 0, 1.2, 2.3, thick=0.1, studs=False)
    for (_, mat), geos in one.parts.items():
        SHAPES['guard-' + mat] = functools.partial(lambda gs: merge(gs), geos)
        p.set('guard-' + mat, mat, [place(s * 2.6, 0, -1.2, -90 * s) for s in (-1, 1, 1)])
    for key in (('night', 'stone-iron'), ('night', 'lit-fire')):
        m.parts.pop(key, None)
    for s in (-1, 1):                                                   # a fire on each tower, in an iron bowl on three legs
        B = place(6.2 * s, 12.2, 0, 40 * s)
        p.set('beacon', 'stone-iron', [B] * (1 if s < 0 else 2), 'night')
        m.add('lit-blaze', props.flames(0.34, 1.05, 8, ('beacon', s)).xf(B @ shift(0, 1.02, 0)), 'night')
        m.light((s * 4.8, 8.0, -8.2), 'lit-window', 130.0, 0.1, 'day')     # the sunlit street's light up the towers' shaded fronts
    F = TOWN @ shift(0, 0, 3.0)
    arch(m, p, F)
    passage(m, p)
    portcullis(m, p)
    banners(m, p)
    for s in (-1, 1):
        cx = 6.2 * s
        T = TOWN @ shift(cx, 0, 4.0)
        coursed(p, T, -3.6, 3.6, 0.93, 7, 0.512, fine=4)
        for x in (-2.15, 2.15):
            p.set('arrow-loop', STONE, T @ shift(x, 6.05, 0))
            p.set('arrow-slit', 'stone-dark', T @ shift(x, 6.05, 0))
        side = TOWN @ place(s * 2.6, 0, 3.5, -90 * s)
        coursed(p, side, -0.50, 0.50, 0.93, 7, 0.512, fine=4)
        cresset(m, p, TOWN @ shift(s * 3.15, 3.15, 4.055), s)
        p.set('bollard', 'stone-granite', TOWN @ place(s * 2.44, -0.04, 3.02, 40 * s))
    r = tkit.rng('gate weeds')
    spots = [(TOWN, 3.9, 4.86, 4.22, 9, 0.30), (TOWN, -8.2, 4.86, 4.22, 11, 0.34), (TOWN, -4.6, 8.86, 4.22, 8, 0.36), (TOWN, 7.6, 8.86, 4.22, 9, 0.34), (TOWN, 1.9, 9.72, 3.2, 8, 0.34), (TOWN, -5.4, 1.96, 4.05, 5, 0.18), (TOWN, 8.4, 0.92, 4.08, 5, 0.20)]
    tufts = [(TOWN, r.choice((-1, 1)) * r.uniform(2.75, 9.6), 0.89, 4.06 + 0.05 * r.random(), 0.10 + 0.08 * r.random()) for _ in range(16)]
    tufts += [(TOWN, r.choice((-1, 1)) * r.uniform(4.4, 9.6), 0.0, 4.20 + 0.10 * r.random(), 0.14 + 0.12 * r.random()) for _ in range(30)]
    growth(m, 'gate', spots, tufts)
    L = TOWN @ shift(0, 5.05, 1.15)                                      # a lantern on a chain under the vault: it shows a visitor the way ends in a gate
    m.add('stone-iron', geo(join(tube([(0, 0, 0), (0, 1.25, 0)], 0.008, 5), lathe([(0, 1.18), (0.07, 1.18), (0.05, 1.22), (0, 1.23)], 12))).xf(L))
    fronts.lantern(m, L, 'night', 150.0, size=1.25, kind=1)
    p.done()
    trades.finished(m)
    return m


SHAPES['beacon'] = lambda: join(lathe([(0, 0.86), (0.16, 0.88), (0.36, 1.00), (0.50, 1.20), (0.54, 1.21), (0.55, 1.26), (0.49, 1.26), (0.34, 1.08), (0, 0.98)], 16),
                                *[tube([(0.62 * math.sin(a), 0.0, 0.62 * math.cos(a)), (0.44 * math.sin(a), 0.55, 0.44 * math.cos(a)), (0.47 * math.sin(a), 1.16, 0.47 * math.cos(a))], 0.026, 5) for a in (0.0, TAU / 3, 2 * TAU / 3)])
SHAPES['arrow-loop'] = lambda: join(*[prism([(s * 0.075, -0.02), (s * 0.30, -0.02), (s * 0.30, 0.44), (s * 0.24, 0.44), (s * 0.24, 0.96), (s * 0.30, 0.96), (s * 0.30, 1.42), (s * 0.075, 1.42)][::s], -0.04, 0.050, 'z', 0.012) for s in (-1, 1)],
                                    block(-0.34, 0.34, 1.42, 1.66, -0.04, 0.062, bevel=0.014), prism([(0.0, -0.20), (0.085, -0.20), (0.115, -0.17), (0.115, -0.09), (0.0, -0.02)], -0.36, 0.36, 'x', 0.006))
SHAPES['arrow-slit'] = lambda: block(-0.080, 0.080, -0.03, 1.43, -0.05, 0.010, bevel=0)


@shape('bollard')
def _():
    return flora.rough(lathe([(0, 0), (0.185, 0), (0.190, 0.10), (0.175, 0.42), (0.150, 0.62), (0.10, 0.73), (0, 0.76)], 18), 0.020, 6.0, 3)


# -- the watch

def scutum(s, t, off=0.0):
    a = (s - 0.5) * 1.62
    return ((0.42 + off) * math.sin(a), 0.03 + 1.06 * t, (0.42 + off) * math.cos(a) - 0.30)


@shape('scutum')
def _():
    return fronts.sheet(scutum, 14, 1, 0.014)


@shape('scutum-rim')
def _():
    path = [scutum(k / 12, 0) for k in range(12)] + [scutum(1, k / 5) for k in range(5)] + [scutum(1 - k / 12, 1) for k in range(12)] + [scutum(0, 1 - k / 5) for k in range(5)]
    return tube(path + [path[0]], 0.0125, 6, caps=False)


@shape('scutum-bolts')
def _():
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ways = [[(0.10, 0.06), (0.20, 0.17), (0.17, 0.20), (0.33, 0.36), (0.30, 0.39), (0.44, 0.47)], [(0.04, 0.12), (0.06, 0.27), (0.02, 0.29), (0.05, 0.46)]]
            for way in ways:
                pts = [scutum(0.5 + sx * a, 0.5 + sy * b, 0.008) for a, b in way]
                out.append(tube(pts, [0.013] * (len(pts) - 1) + [0.003], 4, caps=False))
        for k in range(4):
            out.append(tube([scutum(0.5 + sx * (0.12 + 0.31 * u), 0.5 + (0.025 + 0.028 * k) * (1 if k % 2 else -1) * (0.6 + 1.5 * u), 0.008) for u in np.linspace(0, 1 - 0.13 * k, 4)], [0.011, 0.012, 0.009, 0.003], 4, caps=False))
    return merge([geo(g) for g in out])


@shape('scutum-boss')
def _():
    plate = fronts.sheet(lambda s, t: scutum(0.40 + 0.20 * s, 0.40 + 0.20 * t, 0.010), 4, 1, 0.008)
    dome = move(turn(lathe([(0, 0), (0.100, 0), (0.103, 0.006), (0.088, 0.012), (0.084, 0.034), (0.062, 0.062), (0.030, 0.078), (0, 0.082)], 22), 'x', 90), 0, 0.56, 0.130)
    return merge([plate, geo(dome)])


@shape('pilum-shaft')
def _():
    return lathe([(0, 0.06), (0.011, 0.06), (0.0145, 0.12), (0.0155, 0.70), (0.0145, 1.22), (0.020, 1.24), (0.024, 1.30), (0.021, 1.37), (0, 1.385)], 10)


@shape('pilum-iron')
def _():
    head = lathe([(0, 2.02), (0.012, 2.035), (0.0165, 2.06), (0, 2.15)], 4)
    return join(lathe([(0, 1.36), (0.011, 1.36), (0.0065, 1.43), (0.0055, 2.03), (0, 2.03)], 8), head, lathe([(0, 0.0), (0.004, 0.0), (0.012, 0.06), (0.0135, 0.11), (0, 0.11)], 8), lathe([(0.022, 1.245), (0.0265, 1.245), (0.0265, 1.262), (0.022, 1.262)], 10))


def watch(m, p):
    """Outside the west tower: the rack with the turn's javelins, two shields and a third against its end, a sword and a helmet hung up; the fire the
    watch keeps, its bench with a game left on it, a jar of water, split wood."""
    F = place(-4.75, 0, 147.55, 180)
    oak, r = 'stone-timber', p.r
    for x in (-0.86, 0.86):
        p.wood(oak, (x, 0, -0.04), (x, 1.36, -0.04), 0.084, 0.084, M=F)
        p.wood(oak, (x, 0.05, -0.26), (x, 0.05, 0.30), 0.09, 0.075, M=F, about=(0, 1, 0))
        p.wood(oak, (x, 0.09, 0.24), (x, 0.52, -0.01), 0.055, 0.045, M=F, about=(1, 0, 0))
        p.set('cap', 'stone-bronze', F @ shift(x, 1.36, -0.04))
    p.wood(oak, (-0.95, 1.13, 0.012), (0.95, 1.13, 0.012), 0.085, 0.060, M=F)
    p.wood(oak, (-0.95, 0.12, 0.17), (0.95, 0.12, 0.17), 0.030, 0.14, M=F, about=(0, 1, 0))
    p.wood(oak, (-0.84, 0.60, -0.05), (0.84, 0.60, -0.05), 0.06, 0.035, M=F)
    for k in range(5):
        x = -0.72 + 0.155 * k
        p.wood(oak, (x + 0.078, 1.13, 0.04), (x + 0.078, 1.13, 0.125), 0.022, 0.030, M=F, about=(0, 1, 0))
        J = F @ shift(x, 0.135, 0.165) @ rot('x', -4.6 + 0.6 * r.random()) @ rot('z', 1.2 * (r.random() - 0.5)) @ rot('y', 72 * k)
        p.set('pilum-shaft', 'stone-wood-worn', J)
        p.set('pilum-iron', 'stone-iron', J)
    for k, (x, z, yaw, lean) in enumerate(((0.33, 0.26, 4, -9), (0.80, 0.34, -7, -11), (1.24, 0.05, 28, -13))):
        S = F @ place(x, 0.135 if k < 2 else 0.0, z, yaw) @ rot('x', lean) @ size(0.92)
        p.set('scutum', 'stone-paint-red', S, 'day')
        p.set('scutum', 'stone-paint-blue', S, 'night')
        p.set('scutum-rim', 'stone-bronze', S)
        p.set('scutum-bolts', 'stone-gold', S)
        p.set('scutum-boss', 'stone-bronze', S)
    cap, crest = trades.helmet()
    H = F @ place(-0.86, 1.415, -0.03, 14) @ size(1.05)
    m.add('stone-bronze', geo(cap).xf(H))
    m.add('stone-cloth-red', geo(crest).xf(H))
    B = F @ shift(-0.40, 1.08, 0.062) @ rot('z', 7)                     # a short sword in its scabbard, by its belt
    m.add('stone-leather', geo(join(loft([[(-0.034 * k, y, -0.010), (0.034 * k, y, -0.010), (0.034 * k, y, 0.010), (-0.034 * k, y, 0.010)] for y, k in ((-0.16, 1.0), (-0.60, 0.92), (-0.72, 0.30))]), tube([(-0.03, -0.20, 0), (-0.10, -0.02, 0.0), (0.0, 0.055, 0.01), (0.09, -0.05, 0.0), (0.035, -0.26, 0)], 0.007, 5))).xf(B))
    m.add('stone-bronze', geo(join(*[block(-0.040, 0.040, y, y + 0.022, -0.014, 0.014, bevel=0.003) for y in (-0.20, -0.34)], move(lathe([(0, 0), (0.016, 0.006), (0.010, 0.020), (0.016, 0.036), (0, 0.044)], 10), 0, -0.755, 0), move(turn(lathe([(0, -0.032), (0.014, -0.026), (0.020, 0), (0.014, 0.026), (0, 0.032)], 10), 'z', 90), 0, 0.0, 0))).xf(B))
    m.add('stone-wood-red', geo(join(lathe([(0, -0.155), (0.034, -0.150), (0.036, -0.128), (0.014, -0.118), (0.018, -0.09), (0.014, -0.07), (0.018, -0.045), (0.014, -0.02), (0, -0.018)], 12))).xf(B))
    # the fire, the bench, the wood
    W = place(-7.05, 0, 147.42, 200)
    fire = square.torch(1)
    m.take(fire, W @ size(0.80))
    S = place(-8.45, 0, 147.50, 180)
    p.wood('stone-wood-worn', (-0.72, 0.435, 0.0), (0.72, 0.435, 0.0), 0.30, 0.052, M=S, about=(0, 1, 0))
    for x in (-0.55, 0.55):
        for z, s in ((-0.10, -1), (0.10, 1)):
            p.wood(oak, (x * 1.06, 0.0, z + 0.05 * s), (x, 0.42, z), 0.048, 0.048, M=S)
        p.wood(oak, (x, 0.20, -0.12), (x, 0.20, 0.12), 0.05, 0.028, M=S, about=(0, 1, 0))
    top = S @ shift(0.12, 0.462, 0)
    m.add('stone-paint-black', scatter(made('chip'), [top @ shift(0.20 * math.cos(k), 0.0, 0.09 * math.sin(k)) for k in (0.3, 1.9, 3.1, 4.4, 5.3)]))
    m.add('stone-paint-cream', scatter(made('chip'), [top @ shift(0.11 * math.cos(k), 0.0, 0.05 * math.sin(k)) for k in (0.9, 2.5, 3.9, 5.8)]))
    by = {('stone-wax', 'die'): [top @ shift(0, 0.008, 0) @ place(-0.27, 0.0, 0.03, 20) @ size(0.008), top @ shift(0, 0.008, 0) @ place(-0.31, 0.0, -0.03, 55) @ size(0.008)], ('stone-copper', 'beaker'): [top @ shift(-0.44, 0, 0.0)]}
    trades.lay(m, 'shell', by)
    m.add('stone-cloth-red', geo(square.drape([(0.03, -0.17), (0.055, -0.15), (0.060, 0.0), (0.058, 0.13), (0.03, 0.165), (-0.10, 0.175), (-0.24, 0.17)], 0.42, 3, 0.022, 'cloak', lie=lambda t: 0.15 if t < 0.62 else 1.0)).xf(S @ shift(-0.42, 0.44, 0)))
    logs = [(k * 0.135 - 0.40 + 0.068 * j, 0.062 + 0.112 * j) for j, n in enumerate((7, 6, 4)) for k in range(n)]
    L = place(-9.95, 0, 147.62, 180)
    for n, (x, y) in enumerate(logs):
        name = 'ab'[n % 2]
        q = trades.piece('wood-' + name)
        s = 0.44 / float(np.ptp(q.V, axis=0).max())
        way = int(np.argmax(np.ptp(q.V, axis=0)))
        A = L @ shift(x, y, 0.02 * (n % 3)) @ rot('z', 77 * n) @ (rot('y', 90) if way == 0 else rot('x', 90) if way == 1 else np.eye(4)) @ size(s)
        p.at.setdefault(('shell', 'stone-wood-worn', 'log-' + name), []).append(A)
        p.at.setdefault(('shell', 'stone-bark', 'bark-' + name), []).append(A)
    M = place(-7.62, 0, 147.02, 30)
    square.bucket(m, M @ size(0.92))


for _k in 'ab':
    SHAPES['log-' + _k] = functools.partial(lambda n: trades.piece('wood-' + n), _k)
    SHAPES['bark-' + _k] = functools.partial(lambda n: trades.piece('bark-' + n), _k)


@shape('chip')
def _():
    return lathe([(0, 0), (0.017, 0), (0.019, 0.003), (0.017, 0.007), (0, 0.0075)], 14)


@shape('cap')
def _():
    return lathe([(0, 0), (0.062, 0), (0.064, 0.012), (0.040, 0.022), (0.022, 0.034), (0.034, 0.055), (0.022, 0.082), (0, 0.090)], 14)


# -- the toll

def scales(M, k):
    """trades.balance() by itself, its pans on cords that are drawn here: laid as sticks a millimetre thick, the site's file rounds them to nothing."""
    sub = tkit.Model('scale')
    trades.balance(sub, 0, 0, 0)
    trades.finished(sub)
    thin = lambda g: isinstance(g, tkit.Scattered) and min(np.linalg.norm(np.array(A)[:3, 0]) for A in g.mats) < 0.003      # noqa: E731
    sub.parts = {key: [g for g in geos if not thin(g)] for key, geos in sub.parts.items()}
    cords = [tube([(sx * 0.215, y - 0.004, 0.014), (sx * 0.215 + 0.082 * math.sin(a), y - 0.284, 0.014 + 0.082 * math.cos(a))], 0.0022, 3, caps=False) for sx, y in ((-1, 0.408), (1, 0.440)) for a in (0.4, 0.4 + TAU / 3, 0.4 + 2 * TAU / 3)]
    sub.add('stone-bronze', join(*cords))
    return sub, M @ size(k)


def toll(m, p):
    """The toll at the gate: a table under a green cloth with its ledger, dishes of coin, a balance and a tally; its chest, shut by day and open after
    hours on what came in; and the bar, up for now."""
    from districts.south_street import QUAD, strokes
    F = place(3.36, FOOT, 144.75, 270)
    r = p.r
    for k, (z, w) in enumerate(((-0.232, 0.212), (-0.012, 0.222), (0.215, 0.226))):      # the top: three boards, their ends uneven
        m.add('stone-wood-red', geo(market.sawn((-0.735 + 0.012 * k, 0.7775, z), (0.735 - 0.010 * (2 - k), 0.7775, z), w, 0.044, 0.006, 1.2, 0.30, ('toll', k))).xf(F))
    for z in (-0.29, 0.29):
        p.wood('stone-timber-dark', (-0.60, 0.695, z), (0.60, 0.695, z), 0.115, 0.026, M=F, about=(0, 0, 1))
    for s in (-1, 1):
        p.wood('stone-timber-dark', (s * 0.62, 0.695, -0.27), (s * 0.62, 0.695, 0.27), 0.115, 0.026, M=F, about=(1, 0, 0))
        p.wood('stone-timber-dark', (s * 0.62, 0.115, -0.27), (s * 0.62, 0.115, 0.27), 0.05, 0.040, M=F, about=(0, 1, 0))
        for z in (-0.28, 0.28):
            p.set('leg', 'stone-timber-dark', F @ shift(s * 0.62, 0, z))
    p.wood('stone-timber-dark', (-0.62, 0.115, 0), (0.62, 0.115, 0), 0.055, 0.040, M=F, about=(0, 1, 0))
    # the cloth: laid flat, and hanging to the street in folds
    lie = [(0.8045, -0.345), (0.8050, 0.06), (0.8045, 0.336), (0.768, 0.362), (0.590, 0.369), (0.40, 0.374)]

    def fold(s, t):
        q = t * (len(lie) - 1)
        i = min(len(lie) - 2, int(q))
        y, z = (np.array(lie[i]) + (np.array(lie[i + 1]) - lie[i]) * (q - i))
        free = max(0.0, (t - 0.50) / 0.5)
        x = (s - 0.5) * 0.98
        return (x * (1 - 0.035 * free), y - 0.030 * free * abs(math.sin(4 * math.pi * s)) ** 2, z + free * (0.040 + 0.042 * math.sin(6 * math.pi * s + 0.6) + 0.014 * math.sin(13 * s)))

    def cut(s, t, n=12):
        """The cloth as it is made, straight between its n folds: what is sewn to it lies on that."""
        i = min(n - 1, int(s * n))
        a, b = np.array(fold(i / n, t)), np.array(fold((i + 1) / n, t))
        return tuple(a + (b - a) * (s * n - i))
    skin = fronts.sheet(fold, 12, 5, 0.006)
    m.add('stone-cloth-green', walls.without(skin, lambda P: P[:, 1].max() < 0.8045 and P[:, 2].max() < 0.30).xf(F))
    m.add('stone-cloth-ochre', merge([fronts.sheet(fold, 12, 1, 0.0160, t=(0.935, 0.980)), *[fronts.sheet(cut, 1, 5, 0.0190, s=q, t=(0.0, 0.99)) for q in ((0.022, 0.040), (0.960, 0.978))]]).xf(F))
    p.set('fringe', 'stone-cloth-ochre', [F @ shift(*cut((k + 0.5) / 44, 1.0)) for k in range(44)])
    # the ledger, open where the hands are; its page is ruled and half written
    lay_ = lambda x: 0.8185 + 0.0165 * math.sin(math.pi * min(1.0, abs(x) / 0.205) ** 0.62)      # noqa: E731
    m.add('stone-leather', geo(block(-0.222, 0.222, 0.8055, 0.8125, -0.318, -0.002, bevel=0.003)).xf(F))
    for s in (-1, 1):
        pages = [(s * 0.205 * k / 8, lay_(0.205 * k / 8)) for k in range(9)]
        m.add('stone-paper', geo(prism(pages + [(s * 0.205, 0.8125), (0, 0.8125)], -0.306, -0.014, 'z')).xf(F))
        Q = F @ shift(s * 0.030 + (-0.150 if s < 0 else 0), 0.8355, -0.285) @ rot('x', 90) @ np.diag([1, -1, 1, 1.0])
        Q = F @ shift(s * 0.105 - 0.075, 0.8365, -0.290) @ rot('x', -90) @ shift(0, 0, 0)
        m.add('stone-dark', scatter(QUAD, [Q @ S for S in strokes(9 if s < 0 else 5, 0.145, 0.028, ('ledger', s))]))
    m.add('stone-cloth-red', geo(tube([(0.0, 0.822, -0.30), (0.004, 0.826, -0.01), (0.012, 0.812, 0.030), (0.020, 0.808, 0.085)], 0.0045, 5)).xf(F))
    # dishes, coins, the balance, weights, ink, a purse, wax tablets, a seal
    for k, (x, z, n) in enumerate(((0.36, 0.13, 16), (0.585, 0.02, 13), (0.40, -0.10, 9))):
        p.set('dish', 'stone-bronze' if k != 1 else 'stone-copper', F @ shift(x, 0.8055 if abs(x) < 0.47 else 0.8000, z))
        for i in range(n):
            a, d = 2.39996 * i, 0.062 * math.sqrt((i + 0.4) / n)
            p.set('coin', 'stone-gold' if (i * 7 + k) % 5 else 'stone-copper', F @ place(x + d * math.sin(a), 0.8175 + 0.0035 * (n - i) / 2.2, z + d * math.cos(a), 40 * i) @ rot('x', 22 * (r.random() - 0.5)) @ size(1.45))
    for k in range(5):
        for j in range((7, 4, 9, 2, 6)[k]):
            p.set('coin', 'stone-gold', F @ place(-0.20 + 0.050 * k + 0.002 * r.random(), 0.8055 + 0.0040 * j, 0.175 + 0.002 * r.random(), 50 * j) @ size(1.5))
    m.take(*scales(F @ place(-0.48, 0.800, 0.135, 14), 0.86))
    by = {('stone-bronze', 'weight'): [F @ shift(-0.66 + 0.045 * k, 0.80, -0.03 + 0.01 * k) @ size(0.7 + 0.28 * k) for k in range(3)]}
    trades.lay(m, 'shell', by)
    ink = F @ shift(-0.30, 0.8055, -0.245)
    m.add('stone-glaze-blue', geo(lathe([(0, 0), (0.028, 0), (0.031, 0.006), (0.030, 0.034), (0.018, 0.044), (0.020, 0.052), (0.013, 0.050), (0, 0.040)], 18)).xf(ink))
    m.add('stone-fur-white', square.made('feather', square.feather).xf(ink @ shift(0, 0.046, 0) @ rot('y', 200) @ rot('x', -64) @ size(0.13, 0.13, 0.20)))
    m.add('stone-leather', geo(flora.rough(lathe([(0, 0.0), (0.045, 0.002), (0.062, 0.022), (0.056, 0.056), (0.026, 0.080), (0.020, 0.088), (0.034, 0.104), (0.028, 0.106), (0, 0.092)], 18), 0.010, 14.0, 5)).xf(F @ shift(0.62, 0.80, -0.21)))
    m.add('stone-rope', geo(lathe([(0.019, 0.080), (0.026, 0.080), (0.026, 0.090), (0.019, 0.090)], 14)).xf(F @ shift(0.62, 0.80, -0.21)))
    for k, (x, z, yaw) in enumerate(((-0.62, -0.235, 12), (-0.60, -0.215, -14))):
        A = F @ place(x, 0.800 + 0.014 * k, z, yaw)
        p.set('tablet', 'stone-timber-dark', A)
        p.set('tablet-wax', 'stone-wax', A)
    # his lamp: a double-spouted bronze one on a foot, which lights the page
    lamp = F @ place(-0.415, 0.8055, -0.075, 40)
    m.add('stone-bronze', geo(join(lathe([(0, 0), (0.052, 0), (0.056, 0.006), (0.030, 0.014), (0.013, 0.026), (0.011, 0.120), (0.020, 0.132), (0.040, 0.138), (0.060, 0.154), (0.058, 0.172), (0.034, 0.184), (0.012, 0.186), (0.016, 0.200), (0, 0.206)], 20),
                                   *[tube([(s * 0.045, 0.156, 0), (s * 0.085, 0.160, 0), (s * 0.104, 0.170, 0)], [0.020, 0.015, 0.013], 10) for s in (-1, 1)])).xf(lamp))
    for s in (-1, 1):
        p.set('flame', 'lit-fire', lamp @ shift(s * 0.102, 0.176, 0), 'night')
    # the stool, a mat on it
    by = {}
    trades.stool(by, 2, F @ place(0, 0, -0.765, 0) @ size(1.02, 0.952, 1.02))
    trades.lay(m, 'shell', by)
    # his reckoning on the wall behind, and a cloak and a lantern hook by it
    walls.tally(m, place(4.285, FOOT + 1.62, 143.98, 270))
    # the chest
    sub = tkit.Model('chest')
    trades.strongbox(sub)
    trades.finished(sub)
    remap = {'stone-wood-red': 'stone-timber'}
    sub.parts = {(lay, remap.get(mat, mat)): v for (lay, mat), v in sub.parts.items()}
    C = place(3.62, FOOT, 143.35, 270)
    m.take(sub, C @ size(1.0, 0.88, 0.74) @ shift(-1.6, 0, 0))
    heap = lambda a, f: (0.355 * f * math.sin(a), 0.235 * f * math.cos(a))      # noqa: E731
    m.add('stone-gold', geo(loft([[(*(heap(TAU * i / 20, f)[:1]), 0.30 + 0.13 * (1 - f * f) + 0.012 * math.sin(3 * i + 5 * f), heap(TAU * i / 20, f)[1]) for i in range(20)] for f in (1.0, 0.8, 0.55, 0.3, 0.02)])).xf(C), 'night')
    for k in range(64):
        a, f = TAU * r.random(), math.sqrt(r.random()) * 0.96
        x, z = heap(a, f)
        p.set('coin', 'stone-gold' if k % 6 else 'stone-copper', C @ place(x, 0.302 + 0.13 * (1 - f * f), z, 360 * r.random()) @ rot('x', 34 * (r.random() - 0.5)) @ rot('z', 34 * (r.random() - 0.5)) @ size(1.7), 'night')
    for x, z, k in ((-0.17, 0.05, 1.5), (0.20, -0.07, 1.3)):
        m.add('stone-leather', geo(flora.rough(lathe([(0, 0.0), (0.045, 0.002), (0.062, 0.022), (0.056, 0.056), (0.026, 0.080), (0.020, 0.088), (0.034, 0.104), (0.028, 0.106), (0, 0.092)], 16), 0.010, 14.0, 7)).xf(C @ shift(x, 0.385, z) @ rot('z', 24 * k) @ size(k)), 'night')
    # the bar on its post
    post = place(2.63, 0, 146.40)
    m.add('stone-timber', geo(market.sawn((0, 0.10, 0), (0, 1.17, 0), 0.215, 0.215, 0.018, 1.0, 0.36, 'bar post')).xf(post))
    m.add('stone-granite', geo(flora.rough(tkit.dice(block(-0.165, 0.165, 0.02, 0.27, -0.165, 0.165, bevel=0.03), 0.16), 0.014, 8.0, 4)).xf(post))
    m.add('stone-iron', geo(join(*[tkit.ring_moulding([(0, y), (0.010, y), (0.010, y + 0.045), (0, y + 0.045)], -0.108, 0.108, -0.108, 0.108) for y in (0.36, 1.08)], *[block(-0.050, 0.050, 0.92, 1.30, z - 0.007, z + 0.007, bevel=0.004) for z in (-0.121, -0.243)], block(-0.05, 0.05, 0.90, 0.935, -0.25, -0.11, bevel=0.004), turn(cylinder(0.026, 0.19, (0, 0, 0), 16, 0.004), 'x', 90, (0, 0, 0)))).xf(post @ shift(0, 0, 0)) if False else
          geo(join(*[tkit.ring_moulding([(0, y), (0.010, y), (0.010, y + 0.045), (0, y + 0.045)], -0.108, 0.108, -0.108, 0.108) for y in (0.36, 1.08)], *[block(-0.050, 0.050, 0.90, 1.16, z - 0.007, z + 0.007, bevel=0.004) for z in (-0.118, -0.246)], block(-0.05, 0.05, 0.885, 0.915, -0.253, -0.108, bevel=0.004), move(turn(cylinder(0.024, 0.17, (0, 0, 0), 16, 0.004), 'x', 90), 0, 1.02, -0.182))).xf(post))
    m.add('stone-bronze', geo(join(tkit.ring_moulding([(0, 1.17), (0.022, 1.17), (0.024, 1.20), (0.012, 1.215), (0, 1.22)], -0.108, 0.108, -0.108, 0.108), block(-0.110, 0.110, 1.17, 1.22, -0.110, 0.110, bevel=0.006), move(lathe([(0, 0), (0.060, 0), (0.030, 0.016), (0.052, 0.050), (0.034, 0.085), (0, 0.095)], 18), 0, 1.22, 0))).xf(post))
    P = place(2.63, 1.02, 146.22, 0) @ rot('z', -64)
    cuts = [0.42, 0.0, -0.45, -0.9, -1.35, -1.8, -2.25, -2.7, -3.07]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):                     # painted in bands, so that a driver sees it
        ra, rb = 0.050 - 0.0052 * (0.42 - a), 0.050 - 0.0052 * (0.42 - b)
        m.add(('stone-paint-red', 'stone-paint-cream')[k % 2], geo(tube([(a, 0, 0), (b, 0, 0)], [ra, rb], 14)).xf(P))
    for x, q in ((0.40, 0.056), (0.0, 0.054), (-2.98, 0.040)):
        m.add('stone-iron', geo(tube([(x, 0, 0), (x - 0.075, 0, 0)], q, 14)).xf(P))
    m.add('stone-tufa', geo(flora.rough(tkit.dice(block(0.16, 0.47, -0.36, -0.075, -0.135, 0.135, bevel=0.035), 0.11), 0.016, 9.0, 6)).xf(P))
    m.add('stone-iron', geo(join(*[tkit.ring_moulding([(0, -0.02), (0.008, -0.02), (0.008, 0.02), (0, 0.02)], 0.155, 0.475, -0.14, 0.14)], *[block(x - 0.018, x + 0.018, -0.372, 0.06, z - 0.004, z + 0.004, bevel=0) for x in (0.22, 0.41) for z in (-0.143, 0.143)], *[block(x - 0.018, x + 0.018, -0.376, -0.364, -0.143, 0.143, bevel=0) for x in (0.22, 0.41)], *[block(x - 0.018, x + 0.018, 0.050, 0.060, -0.143, 0.143, bevel=0) for x in (0.22, 0.41)])).xf(P @ shift(0, 0, 0)))
    by = {}
    tip = (P @ np.array([-0.72, -0.045, 0, 1]))[:3]
    trades.chain(by, tuple(tip), (2.66, 0.62, 146.285), 0.052, 0.10)
    trades.lay(m, 'shell', by)
    m.add('stone-iron', geo(join(tube([(-0.05, 0.62, -0.112), (-0.05, 0.62, -0.145), (0.05, 0.62, -0.145), (0.05, 0.62, -0.112)], 0.009, 6))).xf(post))
    # the crier's block, up the street: a corner of an old cornice set down, its top trodden
    K = place(3.05, 0, 103.3)
    m.add('stone-granite', geo(tkit.dice(block(-0.36, 0.36, 0.10, 0.215, -0.36, 0.36, bevel=0.020), 0.24)).xf(K))
    m.add(STONE, geo(block(-0.322, 0.322, 0.205, 0.345, -0.322, 0.322, bevel=0.004)).xf(K))
    m.add(STONE, geo(flora.rough(tkit.dice(block(-0.366, 0.366, 0.362, 0.440, -0.366, 0.366, bevel=0.020), 0.36), 0.005, 9.0, 8)).xf(K))
    ring = tkit.ring_moulding([(-0.004, 0.300), (0.006, 0.306), (0.010, 0.326), (0.026, 0.344), (0.034, 0.366), (-0.004, 0.366)], -0.322, 0.322, -0.322, 0.322)
    m.add(STONE, geo(ring).xf(K))
    m.light((2.2, 1.9, 144.9), 'lit-window', 55.0, 0.1, 'day')         # off the paving, on a front that stands in its own shade


SHAPES['leg'] = lambda: trades.turned_leg(0.755, 0.044, 16)
SHAPES['tablet'] = lambda: join(block(-0.078, 0.078, 0, 0.013, -0.056, 0.056, bevel=0.003), tube([(-0.078, 0.006, -0.03), (-0.088, 0.010, -0.03), (-0.078, 0.016, -0.03)], 0.002, 4))
SHAPES['tablet-wax'] = lambda: block(-0.064, 0.064, 0.0128, 0.0136, -0.043, 0.043, bevel=0)
SHAPES['coin'] = lambda: lathe([(0.0117, 0), (0.0119, 0.0024), (0.0098, 0.0027), (0.0088, 0.0019), (0, 0.0021)], 9)
SHAPES['dish'] = lambda: lathe([(0, 0), (0.044, 0), (0.046, 0.006), (0.078, 0.020), (0.094, 0.036), (0.098, 0.038), (0.094, 0.040), (0.074, 0.026), (0.042, 0.012), (0, 0.011)], 24)
SHAPES['flame'] = lambda: lathe([(0, 0), (0.0085, 0.010), (0.0100, 0.022), (0.0062, 0.044), (0, 0.072)], 10)
SHAPES['fringe'] = lambda: lathe([(0, 0.004), (0.0055, 0.0), (0.0075, -0.034), (0, -0.032)], 4)


# -- the post

def dove(kind):
    """A dove on a ledge, facing +z, its feet at the origin: alert (0), asleep with its head drawn in (1), or pecking (2). (body, wings, bill and feet, eyes)"""
    e, q, b = sculpt.ell, sculpt.path, sculpt.blend
    body = b(0.05, e((0, 0.108, 0.0), (0.060, 0.064, 0.108), (-20 if kind != 2 else 6, 0, 0)), e((0, 0.122 if kind != 2 else 0.104, 0.058), (0.053, 0.060, 0.056)))
    if kind == 0:
        body = b(0.022, body, q([(0, 0.150, 0.070), (0, 0.186, 0.084), (0, 0.214, 0.092)], [0.042, 0.029, 0.024]))
        head, look = np.array([0, 0.228, 0.102]), 0.0
    elif kind == 1:
        body = b(0.022, body, e((0, 0.166, 0.060), (0.046, 0.034, 0.044)))
        head, look = np.array([0, 0.186, 0.074]), -14.0
    else:
        body = b(0.022, body, q([(0, 0.128, 0.086), (0, 0.108, 0.128), (0, 0.078, 0.150)], [0.040, 0.029, 0.024]))
        head, look = np.array([0, 0.060, 0.164]), -52.0
    H = shift(*head) @ rot('x', -look)
    skull = b(0.012, e((0, 0, 0), (0.0245, 0.0250, 0.0290)), e((0, -0.004, 0.020), (0.013, 0.012, 0.018))).through(H)
    tail = q([(0, 0.088, -0.080), (0, 0.066, -0.150), (0, 0.054, -0.200)], [0.034, 0.040, 0.046], ((0, 1, 0.28), 0.17))
    whole = b(0.020, b(0.010, body, skull), tail)
    wing = b(0.004, e((0.054, 0.118, -0.018), (0.015, 0.046, 0.088), (-16, 7, 0)), *[q([(0.060 - 0.004 * k, 0.126 - 0.016 * k, -0.040), (0.040 - 0.004 * k, 0.104 - 0.012 * k, -0.120 - 0.030 * (2 - k)), (0.022, 0.096 - 0.010 * k, -0.150 - 0.034 * (2 - k))], [0.014, 0.011, 0.004], ((1, 0.25, 0), 0.45)) for k in range(3)])
    legs = sculpt.both(b(0.0, q([(0.021, 0.050, 0.010), (0.023, 0.008, 0.016)], [0.0065, 0.0050]), *[q([(0.023, 0.006, 0.016), (0.023 + 0.016 * s, 0.004, 0.046 - 0.006 * abs(s))], [0.0050, 0.0030]) for s in (-1, 0, 1)], q([(0.023, 0.006, 0.016), (0.023, 0.004, -0.006)], [0.0045, 0.0030])))
    bill = q([(0, -0.004, 0.034), (0, -0.007, 0.052), (0, -0.012, 0.060)], [0.0066, 0.0048, 0.0022]).through(H)
    eyes = merge([geo(move(turn(lathe([(0.0052, 0), (0.0036, 0.0028), (0, 0.0040)], 6), 'z', -90 * s), s * 0.0212, 0.0045, 0.0105)).xf(H) for s in (-1, 1)])
    return sculpt.mould(whole, 0.0080, 900, eps=0.005), sculpt.mould(sculpt.both(wing), 0.0075, 620, eps=0.004), sculpt.mould(b(0.0, bill, legs), 0.0042, 330), eyes


@cache
def dove_parts(kind):
    return dove(kind)


for _k in range(3):
    for _n, _part in enumerate(('body', 'wings', 'bill', 'eyes')):
        SHAPES['dove-%s%d' % (_part, _k)] = functools.partial(lambda k, n: dove_parts(k)[n], _k, _n)


def bird(p, kind, M, coat=0, layer='shell'):
    body, wings = (('stone-fur-white', 'stone-fur-white'), ('stone-fur-white', 'stone-fur-grey'), ('stone-fur-grey', 'stone-fur-grey'), ('stone-fur-tan', 'stone-fur-white'))[coat]
    p.set('dove-body%d' % kind, body, M, layer)
    p.set('dove-wings%d' % kind, wings, M, layer)
    p.set('dove-bill%d' % kind, 'stone-fruit-rose', M, layer)
    p.set('dove-eyes%d' % kind, 'stone-eye', M, layer)


def nest(n, section):
    """The clay mouth of a nest: an arched sleeve standing 0.1 m out of the wall, its lip rolled. Open where it meets the wall."""
    r, spring = 0.150, 0.175
    path = [(-r, 0.0, 180)] + [(r * math.cos(a), spring + r * math.sin(a), math.degrees(a)) for a in np.linspace(math.pi, 0, n)] + [(r, 0.0, 0)]
    V = [(x + d * math.cos(math.radians(a)), y + d * math.sin(math.radians(a)), z) for x, y, a in path for d, z in section]
    k = len(section)
    L = [i for a in range(len(path) - 1) for b in range(k - 1) for i in (a * k + b, a * k + k + b, a * k + k + b + 1, a * k + b + 1)]
    return tkit.Geo(np.array(V, dtype=float), np.array(L), np.full(len(L) // 4, 4))


SHAPES['nest'] = lambda: nest(6, [(0.0, 0.0), (0.004, 0.106), (0.050, 0.098), (0.046, 0.0)])      # under fifty faces: what is over head height is laid with fewer (thrifty()), and a ring this thin does not stand it
SHAPES['nest-far'] = SHAPES['nest']


def arched(r, spring, z, n=9, y0=0.0):
    """One face, an arch's opening, looking out along +z."""
    pts = [(-r, y0), (r, y0)] + [(r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    return tkit.Geo(np.array([(x, y, z) for x, y in pts], dtype=float), np.arange(len(pts)), np.array([len(pts)]))


SHAPES['nest-dark'] = lambda: arched(0.156, 0.175, 0.008)
SHAPES['nest-lit'] = lambda: arched(0.128, 0.160, 0.012, y0=0.018)
SHAPES['ledge'] = lambda: walls.bar([(-0.01, -0.085), (0.215, -0.085), (0.250, -0.058), (0.296, -0.048), (0.300, -0.012), (0.286, 0.0), (-0.01, 0.0)], walls.spread(-2.7, 2.7, 6), 'x', 0.012, 'ledge')
SHAPES['corbel'] = lambda: walls.scroll_bracket(0.20, 0.17, 0.085, fine=False)


@shape('streak')
def _():
    r, left, right = tkit.rng('streak'), [], []
    for k in range(7):
        t = k / 6
        w = 0.5 * (1 - 0.75 * t) * (0.7 + 0.6 * r.random())
        left.append((-w, -t))
        right.append((w * 0.9, -t))
    return prism(left + right[::-1], 0.0, 1.0, 'z')


def rolled(n):
    """A letter rolled, its end toward +z: the last turn stands off, and the spiral of it shows."""
    ring = lambda q, z, e=0.0: [((q + e * k / n) * math.sin(TAU * k / n), (q + e * k / n) * math.cos(TAU * k / n), z) for k in range(n)]      # noqa: E731
    g = geo(loft([ring(0.030, -0.24, 0.004), ring(0.030, 0.0, 0.004), ring(0.0245, -0.001, 0.004), ring(0.0165, -0.010, 0.003), ring(0.0105, -0.002, 0.002)]))
    return walls.without(g, lambda P: P[:, 2].max() < -0.20)


SHAPES['roll'] = lambda: rolled(12)
SHAPES['roll-near'] = lambda: rolled(20)
SHAPES['tie'] = lambda: turn(lathe([(0.0320, -0.007), (0.0368, 0.0), (0.0320, 0.007)], 11), 'x', 90)
SHAPES['wax'] = lambda: turn(flora.rough(lathe([(0, 0.036), (0.013, 0.036), (0.016, 0.039), (0.013, 0.043), (0.009, 0.041), (0, 0.042)], 12), 0.002, 60.0, 1), 'x', 90)
SHAPES['label'] = lambda: block(-0.030, 0.030, -0.016, 0.016, 0.0, 0.0022, bevel=0)
SHAPES['ink'] = lambda: merge([geo(block(a, b, y - 0.0016, y + 0.0016, 0.0022, 0.0027, bevel=0)) for a, b, y in ((-0.022, 0.018, 0.006), (-0.022, 0.006, -0.004))])


def letter(p, M, seed, near=False):
    r = tkit.rng(('letter', seed))
    p.set('roll-near' if near else 'roll', 'stone-paper' if r.random() < 0.8 else 'stone-cloth-cream', M)
    if r.random() < 0.7 or near:
        z = -0.07 - 0.05 * r.random()
        p.set('tie', r.choice(('stone-cloth-red', 'stone-cloth-red', 'stone-cloth-blue', 'stone-cloth-violet')), M @ shift(0, 0, z))
        if near:                                                        # and sealed where the tape crosses
            p.set('wax', 'stone-paint-red', M @ shift(0, 0, z) @ rot('z', 25 * (r.random() - 0.5)))


def post_sign(kind='scroll'):
    """The post's sign: a dove with a letter, cut out and painted on both faces of an oval board."""
    m = tkit.Model('sign-post')
    fronts.sign_arm(m, np.eye(4))
    link = fronts.proto('link', lambda: fronts.torus(0.016, 0.0052, 6, 3, 1.7))
    fronts.lay(m, 'stone-iron', link, [shift(0, -0.054 - 0.040 * k, z) @ rot('y', 90 * (k % 2)) for z in (0.32, 0.78) for k in range(4)])
    G = shift(0, -0.44, 0.55) @ rot('x', 1.0) @ rot('y', -90)
    oval = fronts.circle(0.33, 0.255, 32)
    m.add('stone-paint-cream', geo(prism(oval, -0.018, 0.018, 'z', 0.0)).xf(G))
    m.add('stone-paint-blue', geo(fronts.rim(oval, 0.030, 0.056)).xf(G))
    flying = [(-0.255, 0.010), (-0.170, 0.035), (-0.095, 0.050), (-0.075, 0.130), (-0.005, 0.185), (0.055, 0.180), (0.020, 0.120), (0.030, 0.060), (0.095, 0.070), (0.125, 0.100), (0.165, 0.098), (0.180, 0.072), (0.215, 0.058), (0.178, 0.046), (0.150, 0.000), (0.085, -0.050), (0.000, -0.062), (-0.080, -0.035), (-0.150, -0.022), (-0.240, -0.040), (-0.205, -0.012)]
    wing = [(0.000, 0.030), (-0.050, 0.060), (-0.070, 0.115), (-0.010, 0.165), (0.030, 0.160), (0.000, 0.110), (0.020, 0.055)]
    for f in (-1, 1):
        A = G @ (np.eye(4) if f > 0 else rot('y', 180))
        q = lambda pts, a, b: geo(prism(pts, a, b, 'z')).xf(A)      # noqa: E731
        m.add('stone-paint-blue', q(flying, 0.018, 0.030))
        m.add('stone-petal-white', q(wing, 0.030, 0.036))
        m.add('stone-paint-red', q([(0.150, 0.020), (0.255, 0.015), (0.258, -0.055), (0.153, -0.050)], 0.018, 0.034))
        m.add('stone-petal-white', q([(0.200, -0.012), (0.212, -0.024), (0.200, -0.036), (0.188, -0.024)], 0.034, 0.037))
        m.add('stone-gold', geo(tube([(0.215, 0.056, 0.030), (0.205, 0.020, 0.036)], 0.004, 5)).xf(A))
    return m


def dovecote():
    was = props.hanging_sign, parts.bracket_lantern
    props.hanging_sign, parts.bracket_lantern = post_sign, fronts.bracket_lantern
    m = WAS['dovecote']()
    props.hanging_sign, parts.bracket_lantern = was
    p = Put(m, 'dovecote')
    W, H, hx = 6.2, 9.6, 3.1
    for g in m.parts.get(('shell', 'stone-paving-inset'), []):          # the shop's floor ran out under the kerb: a black slot along its foot
        g.V[g.V[:, 2] > hx + 0.05, 2] = hx + 0.03
    k, x = 0, -hx - 0.06
    while x < hx:                                                       # the kerb: stones of three lengths, trodden before the counter
        long = min((0.95, 1.25, 0.70, 1.10)[k % 4], hx + 0.07 - x)
        p.set('kerb', STONE, shift(x + long / 2, 0, hx + 0.045) @ size(long - 0.012, 1, 1))
        k, x = k + 1, x + long
    for key in (('day', 'stone-dark'), ('night', 'stone-dark'), ('shell', 'stone-brick'), ('shell', 'stone-cloth-cream'), ('day', 'stone-bronze'), ('night', 'lit-violet')):
        m.parts.pop(key, None)
    library.take_out(m, 'shell', STONE, lambda lo, hi: lo[1] > 4.2 and hi[1] - lo[1] < 0.12)
    library.take_out(m, 'shell', 'stone-bronze', lambda lo, hi: lo[1] < 1.2)
    # the counter and the rack are the first coat's timber: all of what stands below 2.9 m and before the back door's wall
    library.take_out(m, 'shell', 'stone-timber', lambda lo, hi: hi[1] < 2.85 and (hi[2] > 2.5 or hi[2] < 1.45 and lo[0] < -1.1 and hi[0] > 1.1))
    r = tkit.rng('nests')
    sides = [('front', np.eye(4)), ('right', rot('y', 90)), ('back', rot('y', 180)), ('left', rot('y', 270))]
    for name, G in sides:
        near = name == 'front'
        if name == 'back':                                              # it looks on nothing but the yard behind the houses: its ledges are enough
            p.set('ledge', STONE, [G @ shift(0, 4.4 + 0.95 * j, hx) for j in range(5)])
            continue
        for j in range(5):
            y = 4.4 + 0.95 * j
            A = G @ shift(0, y, hx)
            p.set('ledge', STONE, A @ size(1, 1, 1) @ rot('y', 0))
            if near or name == 'left':
                p.set('corbel', STONE, [A @ shift(x, -0.082, 0) for x in (-2.35, -0.8, 0.8, 2.35)])
            for i in range(5):
                u = -hx + W * (i + 0.5) / 5 + (0.25 if j % 2 else 0.0)
                N = A @ shift(u, 0, 0)
                p.set('nest' if near else 'nest-far', 'stone-clay', N)
                p.set('nest-dark', 'stone-dark', N)
                if r.random() < 0.24:
                    p.set('nest-lit', 'lit-violet', N, 'night')
                if near or name == 'left' and r.random() < 0.5:
                    for _ in range(int(2.6 * r.random())):
                        p.set('straw', 'stone-straw', N @ place(0.10 * (r.random() - 0.5), 0.012, 0.09, 40 * (r.random() - 0.5), 0.8 + 0.4 * r.random()) @ rot('x', 12 * r.random()))
                    for _ in range(int(3.2 * r.random())):
                        x = 0.34 * (r.random() - 0.5)
                        if r.random() < 0.5:
                            p.set('streak', 'stone-ash', N @ shift(x, -0.006, 0.2985) @ size(0.030 + 0.03 * r.random(), 0.05 + 0.03 * r.random(), 0.003))
                        else:
                            p.set('streak', 'stone-ash', N @ shift(x, -0.088, 0.0) @ size(0.035 + 0.05 * r.random(), 0.16 + 0.35 * r.random(), 0.004))
    # corners of cut stone up to the string course, and a kerb of real stones along the front
    for yaw, (cx, cz) in ((0, (hx, hx)), (270, (-hx, hx))):
        m.add('stone-tufa', geo(block(-0.0215, 0.262, 0.4, 3.62, -0.0215, 0.262, bevel=0)).xf(place(cx, 0, cz, yaw) @ place(0, 0, 0, 0, (-1, 1, -1))))
        for k in range(8):
            p.set('corner%d' % (k % 2), STONE, (place(cx, 0.4 + k * 0.38, cz, yaw) @ place(0, 0.006 * r.random(), 0, 0, (-1, 1.0 + 0.045 * r.random(), -1))))
    F0 = shift(-hx, 0, hx)
    counter(m, p, F0)
    # by day a gilt dove turns on the roof's point; after hours the spire's lantern has its frame and panes
    top = H + 0.36 + (hx + 0.5) * math.tan(math.radians(30))
    m.add('stone-bronze', geo(lathe([(0, -0.1), (0.14, -0.1), (0.13, 0.04), (0.055, 0.10), (0.035, 0.26), (0.085, 0.34), (0.120, 0.44), (0.085, 0.54), (0.030, 0.60), (0.018, 0.72), (0.018, 1.05), (0, 1.06)], 20)).xf(shift(0, top, 0)), 'day')
    vane = [(-0.42, 0.02), (-0.27, 0.05), (-0.14, 0.08), (-0.11, 0.22), (0.02, 0.33), (0.10, 0.31), (0.05, 0.20), (0.06, 0.10), (0.16, 0.12), (0.21, 0.17), (0.28, 0.165), (0.305, 0.12), (0.36, 0.095), (0.30, 0.075), (0.25, 0.0), (0.14, -0.08), (0.0, -0.10), (-0.13, -0.055), (-0.25, -0.035), (-0.40, -0.07), (-0.34, -0.02)]
    m.add('stone-gold', geo(prism(vane, -0.012, 0.012, 'z')).xf(shift(0, top + 1.14, 0) @ rot('y', 35)), 'day')
    ring = [(0.44 * math.sin(TAU * (k + 0.5) / 8), 0.44 * math.cos(TAU * (k + 0.5) / 8)) for k in range(8)]
    m.add('lit-violet', geo(lathe([(0, H + 6.72), (0.38, H + 6.72), (0.42, H + 7.55), (0.26, H + 7.80), (0, H + 7.82)], 8)), 'night')
    m.add('stone-iron', geo(join(*[tube([(x * 0.93, H + 6.70, z * 0.93), (x, H + 7.56, z), (x * 0.60, H + 7.84, z * 0.60)], 0.020, 5) for x, z in ring], *[lathe([(0.40, y), (0.45, y), (0.45, y + 0.035), (0.40, y + 0.035), (0.40, y)], 8) for y in (H + 6.70, H + 7.12, H + 7.55)])), 'night')
    p.done()
    trades.finished(m)
    return m


@shape('straw')
def _():
    out = []
    rr = tkit.rng('nest straw')
    for _ in range(4):
        a, b = 0.10 * (rr.random() - 0.5), 0.12 * (rr.random() - 0.5)
        out.append(tube([(a, 0.004 * rr.random(), -0.03), (a + b * 0.5, 0.008, 0.05), (a + b, -0.02 * rr.random(), 0.11 + 0.04 * rr.random())], 0.0028, 3))
    return join(*out)


def counter(m, p, F0):
    """The post's counter under its arch, and the room behind it as far as the street sees: a rack of pigeonholes with a name under each, letters
    sorted and unsorted, a balance to weigh them by, wax and seal, a bell for whoever waits."""
    r = tkit.rng('post office')
    top = [(-0.50, 0.952), (0.228, 0.952), (0.246, 0.964), (0.250, 0.985), (0.247, 1.012), (0.232, 1.029), (-0.50, 1.030)]
    m.add('stone-wood-worn', geo(walls.bar(top, walls.spread(1.835, 4.365, 9), 'x', 0.008, 'counter')).xf(F0))
    m.add('stone-timber-dark', geo(block(1.86, 4.34, 0.0, 0.95, -0.40, -0.36, bevel=0)).xf(F0))
    for y0, y1 in ((0.40, 0.50), (0.86, 0.952)):
        p.wood('stone-paint-green', (1.86, (y0 + y1) / 2, -0.345), (4.34, (y0 + y1) / 2, -0.345), y1 - y0, 0.05, M=F0)
    for k in range(6):
        x = 1.90 + 0.480 * k
        p.wood('stone-paint-green', (x, 0.40, -0.345), (x, 0.95, -0.345), 0.075, 0.05, M=F0)
        p.set('console', 'stone-paint-green', F0 @ shift(x, 0.952, -0.32))
        if k < 5:
            m.add('stone-wood-worn', geo(prism([(x + 0.06, 0.52), (x + 0.42, 0.52), (x + 0.42, 0.84), (x + 0.06, 0.84)], -0.36, -0.335, 'z', 0.012)).xf(F0))
    # the rack
    X0, X1, Y0, dz = 1.86, 4.34, 1.16, 0.31
    m.add('stone-timber-dark', geo(block(X0, X1, 0.03, 2.80, -2.14, -2.11, bevel=0)).xf(F0))
    for k in range(6):
        p.wood('stone-wood-red', (X0 - 0.02, Y0 + dz * k, -1.955), (X1 + 0.02, Y0 + dz * k, -1.955), 0.31, 0.024, M=F0, about=(0, 1, 0))
    for i in range(9):
        p.wood('stone-wood-red', (X0 + dz * i, 0.05 if i in (0, 8) else Y0, -1.955), (X0 + dz * i, Y0 + dz * 5, -1.955), 0.022, 0.31, M=F0, about=(0, 0, 1))
    m.add('stone-wood-red', geo(walls.bar([(-2.12, 0), (-1.785, 0), (-1.775, 0.018), (-1.750, 0.030), (-1.735, 0.060), (-1.720, 0.066), (-1.720, 0.085), (-2.12, 0.085)], [X0 - 0.05, X1 + 0.05], 'x', 0.0, 1)).xf(F0 @ shift(0, Y0 + dz * 5 + 0.012, 0)))
    for i in range(4):                                                   # drawers under it, with a ring on each
        for y in (0.56, 0.86):
            x = X0 + 0.31 + 0.62 * i
            m.add('stone-wood-red', geo(prism([(x - 0.295, y - 0.135), (x + 0.295, y - 0.135), (x + 0.295, y + 0.135), (x - 0.295, y + 0.135)], -1.82, -1.795, 'z', 0.010)).xf(F0))
            p.set('pull', 'stone-bronze', F0 @ shift(x, y + 0.02, -1.790))
    for k in range(5):
        for i in range(8):
            x, y = X0 + dz * (i + 0.5), Y0 + dz * k + 0.012
            p.set('label', 'stone-paper', F0 @ shift(x, y - 0.012, -1.7995) @ rot('z', 5 * (r.random() - 0.5)))
            p.set('ink', 'stone-dark', F0 @ shift(x, y - 0.012, -1.7993))
            n = r.choice((0, 0, 1, 2, 2, 3, 5))
            for j, (dx, dy) in enumerate(((-0.075, 0.033), (0.000, 0.033), (0.074, 0.034), (-0.036, 0.092), (0.038, 0.091))[:n]):
                letter(p, F0 @ place(x + dx, y + dy, -1.835 + 0.045 * r.random(), 6 * (r.random() - 0.5)) @ rot('z', 360 * r.random()) @ size(1.0, 1.0, 0.95), (k, i, j))
            if n == 0 and r.random() < 0.6:                             # or a pair of tablets, tied
                p.set('tablets', 'stone-wood-worn', F0 @ shift(x + 0.05, y, -1.90) @ rot('z', -14))
    # on the counter
    B = F0 @ place(2.14, 1.030, -0.10)
    square.basket(m, B, 0.175, 0.16, handle=False, rounds=6)
    for k in range(13):
        a, d = 2.39996 * k, 0.115 * math.sqrt((k + 0.3) / 13)
        letter(p, B @ place(d * math.sin(a), 0.205 + 0.05 * r.random(), d * math.cos(a), 66 * k) @ rot('x', -(62 + 24 * r.random())) @ size(1, 1, 0.72), ('basket', k), True)
    T = F0 @ place(2.72, 1.030, -0.05, -3)                              # the sorting tray
    m.add('stone-wood-red', geo(join(block(-0.27, 0.27, 0, 0.012, -0.17, 0.17, bevel=0.002), *[block(x - 0.006, x + 0.006, 0, 0.062, -0.17, 0.17, bevel=0.002) for x in (-0.27, -0.09, 0.09, 0.27)], *[block(-0.276, 0.276, 0, 0.066, z - 0.006, z + 0.006, bevel=0.002) for z in (-0.17, 0.17)])).xf(T))
    for i in range(3):
        for j in range((3, 4, 2)[i]):
            letter(p, T @ place(-0.18 + 0.18 * i + 0.052 * (j % 2) - 0.026, 0.045 + 0.030 * (j // 2), 0.13 - 0.02 * r.random(), 5 * (r.random() - 0.5)) @ size(0.86), ('tray', i, j), True)
    from districts.south_street import QUAD, strokes
    S = F0 @ place(3.27, 1.0305, 0.03, 7)                               # an address half written
    m.add('stone-paper', fronts.sheet(lambda s, t: ((s - 0.5) * 0.24, 0.004 + 0.016 * max(0.0, abs(t - 0.5) * 2 - 0.8) * 5 * (s + 0.3), (t - 0.5) * 0.30), 3, 8, 0.0016).xf(S))
    m.add('stone-dark', scatter(QUAD, [S @ shift(-0.095, 0.0062, -0.095) @ rot('x', -90) @ A for A in strokes(4, 0.18, 0.026, 'address')]))
    ink = F0 @ shift(3.50, 1.030, -0.09)
    m.add('stone-glaze-green', geo(lathe([(0.032, 0), (0.034, 0.030), (0.017, 0.045), (0.021, 0.055), (0.0, 0.049)], 10)).xf(ink))
    m.add('stone-fur-grey', square.made('feather', square.feather).xf(ink @ shift(0, 0.050, 0) @ rot('y', 150) @ rot('x', -62) @ size(0.13, 0.13, 0.21)))
    sub = tkit.Model('candle')
    trades.candle(sub, 0, 0, 0, 0.13)
    trades.finished(sub)
    m.take(sub, F0 @ place(3.66, 1.030, -0.24, 0))
    m.add('stone-paint-red', geo(join(block(-0.055, 0.055, 0, 0.012, -0.009, 0.009, bevel=0.003), block(-0.045, 0.05, 0.0, 0.012, 0.018, 0.036, bevel=0.003))).xf(F0 @ place(3.60, 1.030, 0.10, 24)))
    m.add('stone-bronze', geo(join(lathe([(0, 0), (0.017, 0), (0.018, 0.010), (0.008, 0.016)], 14), lathe([(0.008, 0.014), (0.0125, 0.040), (0.010, 0.066), (0, 0.074)], 12))).xf(F0 @ shift(3.76, 1.030, 0.07)))
    bell = F0 @ place(3.96, 1.030, -0.02)
    m.add('stone-bronze', geo(lathe([(0.064, 0.002), (0.052, 0.020), (0.041, 0.056), (0.030, 0.084), (0, 0.096)], 12)).xf(bell))
    m.add('stone-wood-red', geo(lathe([(0, 0.090), (0.009, 0.092), (0.013, 0.112), (0.010, 0.130), (0.016, 0.158), (0.012, 0.180), (0, 0.186)], 14)).xf(bell))
    fronts.lantern(m, F0 @ place(3.1, 2.90, -0.95, 22), 'night', 0, size=0.92, kind=1)
    m.add('stone-iron', geo(tube([(3.1, 2.90, -0.95), (3.1, 3.35, -0.95)], 0.007, 5)).xf(F0))
    # pegs on the wall by the arch: two satchels and a horn
    p.wood('stone-wood-red', (4.86, 1.92, 0.014), (5.72, 1.92, 0.014), 0.085, 0.028, M=F0)
    for k, x in enumerate((4.98, 5.29, 5.60)):
        p.set('peg', 'stone-wood-worn', F0 @ shift(x, 1.915, 0.026))
        if k < 2:
            A = F0 @ place(x, 1.905, 0.060, (6, -8)[k]) @ (np.eye(4) if k == 0 else size(0.86, 1.13, 0.9))
            for name, mat in (('satchel', 'stone-leather'), ('satchel-flap', 'stone-leather' if k else 'stone-wood-red'), ('satchel-strap', 'stone-leather'), ('satchel-buckle', 'stone-bronze')):
                p.set(name, mat, A)
    horn = smooth([(0, 0, 0), (0.05, -0.10, 0.02), (0.02, -0.21, 0.03), (-0.08, -0.27, 0.03), (-0.16, -0.23, 0.03)], 2)
    m.add('stone-horn', geo(tube(horn, [0.010 + 0.030 * (k / (len(horn) - 1)) ** 1.5 for k in range(len(horn))], 10)).xf(F0 @ shift(5.60, 1.80, 0.040)))
    m.add('stone-leather', geo(tube([(5.60, 1.80, 0.040), (5.585, 1.90, 0.070), (5.60, 1.935, 0.075), (5.615, 1.88, 0.070), (5.50, 1.57, 0.075)], 0.004, 4)).xf(F0))


SHAPES['console'] = lambda: walls.scroll_bracket(0.52, 0.26, 0.055, fine=False)
SHAPES['pull'] = lambda: join(turn(lathe([(0, 0), (0.024, 0), (0.024, 0.005), (0, 0.009)], 12), 'x', 90), tkit.to_bm(fronts.torus(0.024, 0.0036, 14, 5).xf(shift(0, -0.022, 0.010))))
SHAPES['tablets'] = lambda: join(block(-0.055, 0.055, 0.0, 0.16, -0.010, 0.010, bevel=0.003), block(-0.055, 0.055, 0.0, 0.16, 0.013, 0.031, bevel=0.003), block(-0.057, 0.057, 0.070, 0.082, -0.012, 0.033, bevel=0.0))
SHAPES['peg'] = lambda: turn(lathe([(0, 0), (0.012, 0), (0.011, 0.060), (0.018, 0.074), (0.013, 0.088), (0, 0.090)], 12), 'x', 80)


@shape('satchel')
def _():
    ring = lambda x, z0, z1, y: [(-x, y, z0), (x, y, z0), (x, y, z1), (x * 0.6, y, z1 + 0.018), (-x * 0.6, y, z1 + 0.018), (-x, y, z1)]      # noqa: E731
    return loft([ring(0.112, -0.030, 0.030, -0.640), ring(0.124, -0.036, 0.042, -0.615), ring(0.126, -0.036, 0.044, -0.520), ring(0.118, -0.034, 0.030, -0.415)])


@shape('satchel-flap')
def _():
    lie = [(-0.405, -0.036), (-0.398, 0.0), (-0.408, 0.040), (-0.450, 0.066), (-0.520, 0.076), (-0.575, 0.070)]

    def at(s, t):
        q = t * (len(lie) - 1)
        i = min(len(lie) - 2, int(q))
        y, z = np.array(lie[i]) + (np.array(lie[i + 1]) - lie[i]) * (q - i)
        return ((s - 0.5) * 0.262 * (1 - 0.10 * t), y - 0.030 * t * math.sin(math.pi * s), z - 0.018 * (2 * s - 1) ** 2 * t)
    return fronts.sheet(at, 8, 5, 0.008)


SHAPES['satchel-strap'] = lambda: join(*[tube([(s * 0.012, 0.012, -0.015), (s * 0.070, -0.18, -0.010), (s * 0.116, -0.42, 0.0), (s * 0.128, -0.56, 0.004)], 0.0085, 5) for s in (-1, 1)], tube([(-0.012, 0.012, -0.015), (0, 0.022, -0.015), (0.012, 0.012, -0.015)], 0.0085, 5), *[block(x - 0.010, x + 0.010, -0.625, -0.52, 0.056, 0.082, bevel=0.002) for x in (-0.055, 0.055)])
SHAPES['satchel-buckle'] = lambda: merge([fronts.torus(0.015, 0.0035, 10, 4).xf(shift(x, -0.575, 0.086)) for x in (-0.055, 0.055)])


# -- the birds, their ladder and their cages

# A travelling cage of withies: a flat bottom, uprights bent in to a ring at the top, hoops round it. Its withies are laid one by one: a cage in one piece is
# thinned with the rest (thrifty()), and a withy does not stand that.
SHAPES['withy-up'] = lambda: tube([(0, 0.02, 0.205), (0, 0.17, 0.212), (0, 0.295, 0.188), (0, 0.378, 0.118), (0, 0.402, 0.040)], 0.0058, 3, caps=False)
SHAPES['withy-hoop'] = lambda: tube([(math.sin(a), 0, math.cos(a)) for a in np.linspace(0, TAU / 4, 7)], 0.032, 3, caps=False)
SHAPES['cage-ring'] = lambda: join(tkit.to_bm(fronts.torus(0.045, 0.0085, 7, 3).xf(shift(0, 0.402, 0) @ rot('x', 90))))
SHAPES['cage-bail'] = lambda: tube([(0.045 * math.cos(a), 0.402 + 0.070 * math.sin(a), 0) for a in np.linspace(0, math.pi, 7)], 0.0075, 3, caps=False)


def cage(p, H):
    p.set('withy-up', 'stone-wicker', [H @ rot('y', 22.5 * k) for k in range(16)])
    p.set('withy-hoop', 'stone-wicker', [H @ shift(0, y, 0) @ rot('y', 90 * k) @ size(q) for y, q in ((0.030, 0.206), (0.150, 0.215), (0.262, 0.203)) for k in range(4)])
    p.set('cage-ring', 'stone-wicker', H)
    p.set('cage-bail', 'stone-wicker', H)
    p.set('cage-floor', 'stone-wood-worn', H)


SHAPES['cage-floor'] = lambda: lathe([(0, 0.004), (0.214, 0.004), (0.222, 0.014), (0.218, 0.032), (0.204, 0.034), (0.200, 0.024), (0, 0.022)], 26)
SHAPES['rung'] = lambda: turn(lathe([(0, -0.225), (0.012, -0.225), (0.0135, -0.19), (0.0165, 0.0), (0.0135, 0.19), (0.012, 0.225), (0, 0.225)], 9), 'z', 90)
SHAPES['bind'] = lambda: lathe([(0.027 + (0.006 if k % 2 else 0.0), -0.030 + 0.060 * k / 6) for k in range(7)], 10)


def birds(m, p):
    """The town's post at home: doves on the ledges and in the nests' mouths, one on the counter, some about the ground by day; the ladder to them,
    the cages they travel in, their grain and what they drop."""
    M = layout.place(-9.6, 0, 143.0, 90)
    r, hx = tkit.rng('doves'), 3.1
    for name, yaw in (('front', 0), ('left', 270), ('right', 90)):
        G = M @ place(0, 0, 0, yaw)
        for j in range(5):
            for i in range(5):
                if r.random() < (0.44 if name == 'front' else 0.18):
                    u = -hx + 6.2 * (i + 0.5) / 5 + 0.25 * (j % 2)
                    kind = r.choice((0, 0, 1))
                    home = r.random() < 0.35
                    x = u + (0.02 if home else r.choice((-0.33, -0.27, 0.27, 0.33)))
                    bird(p, 1 if home else kind, G @ place(max(-2.6, min(2.6, x)), 4.4 + 0.95 * j, hx + (0.105 if home else 0.19), (r.uniform(-20, 20) if home else r.uniform(-110, 110)), 0.95 + 0.15 * r.random()), r.choice((0, 0, 0, 1, 1, 2, 3)))
    bird(p, 0, M @ place(1.12, 1.030, hx + 0.10, 28), 0)
    bird(p, 0, M @ place(-1.52, 4.40, hx + 0.19, -20), 1)
    grain = []
    for k in range(6):
        x, z = -4.95 + 0.42 * math.sin(2.4 * k), 142.55 + 0.52 * math.cos(2.4 * k) + 0.27 * k
        bird(p, (2, 0, 2, 0, 2, 0)[k], place(x, -0.012, z, 137 * k), (0, 1, 0, 2, 0, 3)[k], 'day')
    for k in range(34):
        a, d = TAU * r.random(), 0.75 * r.random() ** 0.7
        grain.append(place(-4.95 + d * math.sin(a), -0.020, 143.1 + 1.2 * d * math.cos(a), 360 * r.random()) @ size(0.0062, 0.0040, 0.0042))
    m.add('stone-petal-gold', scatter(geo(ball(1.0, (0, 0.6, 0), 1)), grain))
    m.add('stone-fur-white', scatter(square.made('feather', square.feather), [place(-5.0 + r.gauss(0, 0.55), -0.022, 143.2 + r.gauss(0, 1.1), 360 * r.random()) @ size(0.09, 0.09, 0.11 + 0.05 * r.random()) for _ in range(13)]))
    m.add('stone-paper', scatter(trades.piece('fleck'), [place(-6.22 + 0.42 * r.random(), -0.026, 140.2 + 4.0 * r.random(), 360 * r.random(), (q := 0.005 + 0.012 * r.random() ** 2, 1.0, q * 0.8)) for _ in range(30)]))
    # the ladder: ash poles, rungs let in, the top and the foot bound
    L = M @ place(-1.90, 0, hx + 0.62, 0) @ rot('x', -7.5)
    for s in (-1, 1):
        m.add('stone-wood-worn', geo(tube([(s * 0.215, -0.02, 0), (s * 0.200, 1.5, 0.010), (s * 0.186, 3.1, 0.004), (s * 0.172, 4.66, 0)], [0.029, 0.027, 0.0245, 0.021], 12)).xf(L))
        p.set('bind', 'stone-rope', [L @ shift(s * 0.210, 0.30, 0), L @ shift(s * 0.1755, 4.28, 0) @ size(0.86)])
    p.set('rung', 'stone-timber', [L @ shift(0, 0.32 + 0.33 * k, 0.004) @ rot('x', 40 * k) @ size(1.0 - 0.0135 * k, 1, 1) for k in range(13)])
    # the cages, one on another
    homes = [(place(-6.22, -0.02, 145.42, 20), 1, 0), (place(-6.10, -0.02, 144.90, 70), 0, 1), (place(-6.17, 0.392, 145.24, 130) @ rot('z', 4) @ size(0.94), 1, 0)]
    for n, (H, kind, coat) in enumerate(homes):
        cage(p, H)
        bird(p, kind, H @ place(0.02, 0.030, -0.01, 80 * n + 20, 0.94), coat)
        p.set('straw', 'stone-straw', [H @ place(0.06 * math.sin(2 * k), 0.034, 0.06 * math.cos(2 * k), 100 * k) for k in range(3)])
    sack = market.outward(made('grain-sack')).xf(place(-6.10, -0.02, 146.02, 10))
    m.add('stone-rope', sack)
    m.add('stone-petal-gold', geo(lathe([(0, 0.30), (0.150, 0.285), (0.10, 0.325), (0, 0.345)], 18)).xf(place(-6.10, -0.02, 146.02)))
    m.light((M @ np.array([0, 1.95, hx - 1.0, 1.0]))[:3], 'lit-window', 125.0, 0.1, 'night')
    m.light((M @ np.array([0, 1.95, hx - 1.0, 1.0]))[:3], 'lit-window', 80.0, 0.1, 'day')


SHAPES['grain-sack'] = lambda: flora.rough(market.ribbed([(0.02, 0), (0.150, 0.004), (0.196, 0.035), (0.206, 0.12), (0.190, 0.22), (0.176, 0.285), (0.196, 0.330), (0.212, 0.322), (0.206, 0.300), (0.150, 0.270)], 16, lambda a, i: 1.0 + (0.05 if i > 4 else 0.02) * math.cos(5 * a + i)), 0.016, 8.0, 3)


def own():
    """[(Model, 4x4, layer or None, group)] for districts/south.py."""
    out = []
    for name, fns, group in (('post', (birds,), 'dovecote'), ('tollgate', (toll, watch), 'gate-gear')):
        m = tkit.Model('detail-' + name)
        p = Put(m, name)
        for fn in fns:
            fn(m, p)
        p.done()
        trades.finished(m)
        out.append((m, np.eye(4), None, group))
    return out


def install():
    WAS.update(gate=civic.gate, dovecote=places.dovecote)
    civic.gate, places.dovecote = gate, dovecote
