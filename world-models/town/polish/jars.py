# The forecourt's jars and planters, over square.py's: four amphora shapes and a flat-footed one, a store jar, clays of several colours,
# lips that are pieces of their own (whole, chipped, or black with pitch), stoppers of cork, wax and cloth; planters of four makes.
import math

import numpy as np

import props
import sculpt
import tkit
from tkit import TAU, block, geo, lathe, merge, rot, shift, tube
from polish import square
from polish.square import BED, creased, lay, made, size, skins, soft

# (not stone-tile: export_site.py takes what is laid in it for a roof's, and leaves out all but its upper side)
CLAY, TILE, BUFF, OCHRE, ROSE, PALE = 'stone-clay', 'stone-clay-red', 'stone-clay-buff', 'stone-clay-ochre', 'stone-clay-rose', 'stone-clay-pale'
SEEDS = {TILE: 'stone-skin-deep', BUFF: 'stone-tufa', OCHRE: 'stone-plaster-ochre', ROSE: 'stone-plaster-rose', PALE: 'stone-cloth-cream'}      # what a jar says was drawn by its paint's first name: it goes on saying it

# the wall from the foot up to under the lip; a handle's path; how wide and thick it is and whether it is two rods; the lip and its height
JARS = {
    'dressel1': ([(0.024, 0.0), (0.034, 0.016), (0.036, 0.105), (0.086, 0.195), (0.124, 0.315), (0.137, 0.450), (0.134, 0.555), (0.126, 0.588), (0.090, 0.622), (0.062, 0.655), (0.053, 0.705), (0.050, 0.826)],
                 [(0.046, 0.782), (0.088, 0.800), (0.111, 0.772), (0.114, 0.690), (0.110, 0.598)], (0.036, 0.018, False), ('collar', 0.052, 0.820)),
    'dressel2': ([(0.016, 0.0), (0.024, 0.014), (0.027, 0.085), (0.068, 0.185), (0.102, 0.320), (0.114, 0.460), (0.114, 0.566), (0.106, 0.600), (0.072, 0.624), (0.046, 0.650), (0.040, 0.710), (0.040, 0.846)],
                 [(0.036, 0.806), (0.080, 0.820), (0.101, 0.796), (0.102, 0.700), (0.099, 0.604)], (0.036, 0.019, True), ('bead', 0.041, 0.842)),
    'dressel20': ([(0.020, 0.0), (0.056, 0.008), (0.142, 0.080), (0.212, 0.195), (0.234, 0.325), (0.214, 0.445), (0.186, 0.498), (0.145, 0.543), (0.084, 0.582), (0.063, 0.604), (0.062, 0.640)],
                  [(0.056, 0.624), (0.104, 0.640), (0.146, 0.612), (0.164, 0.560), (0.168, 0.516)], (0.044, 0.034, False), ('bead', 0.063, 0.636)),
    'rhodian': ([(0.016, 0.0), (0.023, 0.014), (0.026, 0.075), (0.088, 0.180), (0.141, 0.330), (0.152, 0.450), (0.130, 0.550), (0.086, 0.602), (0.052, 0.636), (0.042, 0.700), (0.041, 0.832)],
                [(0.036, 0.786), (0.076, 0.836), (0.116, 0.876), (0.126, 0.826), (0.124, 0.700), (0.117, 0.566)], (0.030, 0.021, False), ('bead', 0.042, 0.828)),
    'gaul': ([(0.068, 0.0), (0.067, 0.020), (0.057, 0.036), (0.108, 0.130), (0.158, 0.270), (0.170, 0.370), (0.146, 0.455), (0.100, 0.492), (0.058, 0.512), (0.047, 0.560)],
             [(0.044, 0.540), (0.082, 0.562), (0.116, 0.546), (0.132, 0.506), (0.136, 0.466)], (0.038, 0.017, False), ('bead', 0.048, 0.556)),
}
HELD = {'dressel1': 0.27, 'dressel2': 0.27, 'rhodian': 0.25}          # how high an iron ring holds each


def turned(prof):
    """A turned wall with twice the sides where it is wide: 32 round a belly, 16 round a neck, the sag of each about a millimetre."""
    rows, at, V, L, C = [32 if r > 0.075 else 16 for r, _ in prof], [], [], [], []
    for n, (r, y) in zip(rows, prof):
        at.append(len(V))
        V += [(r * math.sin(TAU * j / n), y, r * math.cos(TAU * j / n)) for j in range(n)]
    for i, (n, k) in enumerate(zip(rows, rows[1:])):
        a, b = at[i], at[i + 1]
        if n == k:
            faces = [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
        elif n < k:
            faces = [f for j in range(n) for f in ((a + j, b + 2 * j + 1, b + 2 * j), (a + j, a + (j + 1) % n, b + 2 * j + 1), (a + (j + 1) % n, b + (2 * j + 2) % k, b + 2 * j + 1))]
        else:
            faces = [f for j in range(k) for f in ((a + 2 * j, a + 2 * j + 1, b + j), (a + 2 * j + 1, b + (j + 1) % k, b + j), (a + 2 * j + 1, a + (2 * j + 2) % n, b + (j + 1) % k))]
        L += [i for f in faces for i in f]
        C += [len(f) for f in faces]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.array(C))


def strap(pts, wide, thick, double):
    """A handle: a smooth ribbon of eight points across (or two rods run together), spread where it leaves the neck and pressed flat by a thumb on the shoulder."""
    n, rings = 8, 9
    line = np.array([tuple(p) for p in sculpt.curve([np.array((x, y, 0.0)) for x, y in pts], 8)])
    step = np.diff(line, axis=0)
    turn = np.unwrap(np.arctan2(step[:, 1], step[:, 0]))              # more rings where it bends than where it runs straight
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(step, axis=1) + 0.055 * np.abs(np.gradient(turn)))])
    line = np.stack([np.interp(np.linspace(0, way[-1], rings), way, line[:, i]) for i in range(3)], axis=1)
    V = []
    for i, p in enumerate(line):
        d = line[min(i + 1, rings - 1)] - line[max(i - 1, 0)]
        out = np.cross((0, 0, 1.0), d / np.linalg.norm(d))
        w, t = {0: (1.45, 1.1), rings - 2: (1.25, 0.72), rings - 1: (1.75, 0.95)}.get(i, (1.0, 1.0))
        for j in range(n):
            a = TAU * j / n
            c, s = math.cos(a), math.sin(a)
            pinch = 0.40 + 0.75 * abs(c) if double else 1.0
            V.append(p + np.array((0, 0, 1.0)) * c * wide * w / 2 + out * s * pinch * thick * t / 2)
    L = [i for r in range(rings - 1) for j in range(n) for i in (n * r + j, n * r + (j + 1) % n, n * r + n + (j + 1) % n, n * r + n + j)]
    g = tkit.Geo(np.array(V), np.array(L), np.full(n * (rings - 1), 4))
    Q = g.V[g.L.reshape(-1, 4)]
    if float((np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]) * (Q.mean(axis=1) - np.repeat((line[1:] + line[:-1]) / 2, n, axis=0))).sum()) < 0:
        g = tkit.Geo(g.V, g.L.reshape(-1, 4)[:, ::-1].ravel(), g.C)
    return soft(g)


def rounder(prof, more=1):
    """The wall with a row more in the middle of its longest wide stretches, on the curve through its neighbours."""
    for _ in range(more):
        gaps = [(b[1] - a[1] if min(a[0], b[0]) > 0.08 else 0.0) for a, b in zip(prof, prof[1:])]
        i = int(np.argmax(gaps))
        a, b, c, d = (np.array(prof[min(max(j, 0), len(prof) - 1)]) for j in (i - 1, i, i + 1, i + 2))
        prof = [*prof[:i + 1], tuple((9 * (b + c) - a - d) / 16), *prof[i + 1:]]
    return prof


def finger():
    """A ridge the potter's finger left, 1 m in radius."""
    return soft(square.whirl([(0.985, -0.5), (1.0, 0.0), (0.985, 0.5)], 32, lambda k, a, r, y: (r, y)))


def cord():
    """A thick rope laid in a ring of 1 m radius: square in section and twisted, which reads as its strands."""
    n, V, L = 20, [], []
    for j in range(n):
        a = TAU * j / n
        for s in range(4):
            b = TAU * (s / 4 + 7 * j / (4 * n) * 2)
            q = 1 + 0.12 * math.cos(b)
            V.append((q * math.sin(a), 0.12 * math.sin(b), q * math.cos(a)))
    for j in range(n):
        for s in range(4):
            p, o = 4 * j, 4 * ((j + 1) % n)
            t = (14 if j == n - 1 else 0)                             # the twist has gone round by whole quarters where the ring closes
            L += [p + s, p + (s + 1) % 4, o + (s + 1 + t) % 4, o + (s + t) % 4]
    return tkit.Geo(np.array(V), np.array(L)[::1], np.full(4 * n, 4))


def body(kind):
    prof, path, (wide, thick, double), _ = JARS[kind]
    prof = rounder(prof)
    g = strap(path, wide, thick, double)
    return skins([creased(turned(prof)), g, g.xf(rot('y', 180))])


def lip(style, chipped=False):
    """A rolled lip on a neck of 1 m radius, and the throat inside it; chipped, a bite is out of its edge."""
    prof = {'collar': [(1.0, -0.10), (1.40, 0.06), (1.44, 1.02), (1.30, 1.22), (0.98, 1.14), (0.80, 0.20)],
            'bead': [(1.0, -0.16), (1.36, 0.02), (1.50, 0.26), (1.34, 0.50), (1.00, 0.46), (0.78, -0.20)]}[style]

    def bite(k, a, r, y):
        if chipped and k in (2, 3, 4):
            b = max(0.0, 1 - ((a - 1.1) / 0.55) ** 2) * (1 + 0.25 * math.sin(17 * a))
            r, y = r - (0.34 if k == 2 else 0.12) * b, y - 0.42 * b
        return r, y
    return creased(square.whirl([*prof, (0, prof[-1][1] - 0.35)], 20, bite), 50)


def cork():
    return lathe([(0.84, -0.1), (0.88, 0.34), (0.80, 0.42), (0, 0.42)], 14)


def wax():
    """Wax or pitch poured over a stopper, run down past the lip."""
    def run(k, a, r, y):
        return r, y - (0.70 * max(0.0, math.sin(2 * a + 0.6)) ** 3 + 0.35 * max(0.0, math.sin(5 * a)) ** 2 if k == 0 else 0.0)
    return creased(square.whirl([(1.56, -0.12), (1.54, 0.10), (1.18, 0.34), (0.60, 0.46), (0, 0.48)], 20, run), 60)


LETTERS = {                                                        # each in strokes (x0, y0, x1, y1), a letter one high, and how wide it is
    'A': ([(0, 0, .30, 1), (.30, 1, .60, 0)], .60), 'C': ([(.42, .95, .06, .5), (.06, .5, .42, .05)], .45), 'E': ([(0, 0, 0, 1), (.20, 0, .20, 1)], .22), 'F': ([(0, 0, 0, 1), (0, 1, .34, .92)], .34),
    'G': ([(.42, .95, .06, .5), (.06, .5, .40, .05), (.40, .05, .46, .45)], .48), 'I': ([(0, 0, 0, 1)], .03), 'L': ([(0, 1, .04, 0), (.04, 0, .38, -.12)], .36), 'M': ([(0, 0, .12, 1), (.12, 1, .32, .3), (.32, .3, .52, 1), (.52, 1, .64, 0)], .64),
    'N': ([(0, 0, .06, 1), (.06, 1, .42, 0), (.42, 0, .48, 1)], .48), 'O': ([(.25, 1, .02, .5), (.02, .5, .25, 0), (.25, 0, .48, .5), (.48, .5, .25, 1)], .50), 'R': ([(0, 0, 0, 1), (0, 1, .34, .75), (.34, .75, 0, .5), (0, .5, .40, 0)], .40),
    'S': ([(.36, .95, .04, .72), (.04, .72, .34, .30), (.34, .30, .02, .02)], .36), 'V': ([(0, 1, .24, 0), (.24, 0, .48, 1)], .48), 'X': ([(0, 0, .48, 1), (0, 1, .48, 0)], .48), ' ': ([], .16),
}
SAID = ('MARC XII', 'GAR FLOR', 'VIN XVII', 'OLEVM IX', 'FALERN L', 'CN LVC F')      # an owner, the flower of the fish sauce, wine, oil, a good year, another owner


def strokes(which):
    return written(SAID[which])


def written(words):
    """A line of a merchant's hand, 1 m long, facing +z: thin and raised, and bent back at its ends as a jar is."""
    seg, at = [], 0.0
    for c in words:
        lines, wide = LETTERS[c]
        seg += [(at + a, b, at + c_, d) for a, b, c_, d in lines]
        at += wide + 0.20
    long = at - 0.20
    seg = [(a / long, b, c / long, d) for a, b, c, d in seg]
    V, L = [], []
    for x0, y0, x1, y1 in seg:
        d = np.array((x1 - x0, 0.30 * (y1 - y0)))
        nx, ny = np.array((-d[1], d[0])) / np.linalg.norm(d) * 0.011
        k = len(V)
        V += [(x - 0.5 + s * nx, 0.30 * y + s * ny, -0.46 * (x - 0.5) ** 2) for x, y, s in ((x0, y0, 1), (x0, y0, -1), (x1, y1, -1), (x1, y1, 1))]
        L += [k, k + 1, k + 2, k + 3]
    return tkit.Geo(np.array(V), np.array(L), np.full(len(seg), 4))


def wall(kind, y):
    prof = JARS[kind][0]
    return float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof]))


def ring():
    """A ring of straw rope as thick as a wrist, two strands of it, for a round jar to sit in."""
    n = 16
    strand = lambda s: geo(tube([((0.138 + 0.013 * math.cos(3 * TAU * j / n + s)) * math.sin(TAU * j / n), 0.018 + 0.013 * math.sin(3 * TAU * j / n + s), (0.138 + 0.013 * math.cos(3 * TAU * j / n + s)) * math.cos(TAU * j / n)) for j in range(n + 2)], 0.021, 4, caps=False))      # one step past its own start, or the seam shows
    return merge([strand(0.0), strand(math.pi)])


def set_jar(m, kind, x, z, clay=CLAY, k=1.0, yaw=0.0, lean=(0.0, 0.0), y=0.0, stand=None, shut=None, pitch=False, chip=False, text=None, sling=False, mended=False, M=None):
    """One jar where it stands. shut: cork, wax, pitch or cloth; text: the paint of its inscription; M: a place of its own, for one that lies."""
    style, nr, ny = JARS[kind][3]
    if stand == 'iron':
        up = HELD[kind] * k
        r = wall(kind, HELD[kind] + 0.015) * k
        lay(m, 'stone-iron', made('tripod', square.tripod_ring), shift(x, BED, z) @ rot('y', yaw * 1.7) @ size(r, up, r))
        y += 0.03
    elif stand == 'rope':
        lay(m, 'stone-rope', made('jar-ring', ring), [shift(x, BED + 0.014, z) @ size(k)])
        y -= 0.010
        y += 0.004
    if M is None:
        M = shift(x, BED + y, z) @ rot('x', lean[0]) @ rot('z', lean[1]) @ rot('y', yaw) @ size(k)
    lay(m, clay, made('body-' + kind, body, kind), M)
    hs = {'dressel20': (0.470,), 'gaul': (0.424,)}.get(kind, (0.540,))
    lay(m, clay, made('finger', finger), [M @ shift(0, h, 0) @ size(wall(kind, h) + 0.0028, 0.009, wall(kind, h) + 0.0028) for h in hs])
    T = M @ shift(0, ny, 0) @ size(nr)
    lay(m, 'stone-soot' if pitch else clay, made('lip-%s%s' % (style, '-chip' * chip), lip, style, chip), T)
    top = T @ shift(0, 1.10 if style == 'collar' else 0.40, 0)
    if shut == 'cork':
        lay(m, 'stone-bark', made('cork', cork), top)
    elif shut in ('wax', 'pitch'):
        lay(m, 'stone-wax' if shut == 'wax' else 'stone-soot', made('wax', wax), top)
    elif shut == 'cloth':
        lay(m, 'stone-cloth-cream' if clay != PALE else 'stone-cloth-blue', made('bonnet', square.bonnet), top)
        lay(m, 'stone-rope', made('plait', square.plaited), top @ shift(0, -0.42, 0) @ size(1.56, 0.9, 1.56))
    else:
        lay(m, 'stone-dark', made('well', lambda: lathe([(0.84, 0), (0, 0.02)], 16)), T @ shift(0, 0.12, 0))
    if text:
        h = {'dressel20': 0.40, 'gaul': 0.36}.get(kind, 0.47)
        w = wall(kind, h + 0.02) * 0.92
        said = tkit.h(('said', kind, SEEDS.get(clay, clay), round(x, 2), round(z, 2)), len(SAID))
        slope = math.degrees(math.atan2(wall(kind, h) - wall(kind, h + 0.05), 0.05))
        lay(m, text, made(('strokes', said), strokes, said), M @ shift(0, h, wall(kind, h) + 0.0030) @ rot('x', -slope) @ size(w))
    if sling:                                                         # two rounds of rope and four falls between them, tied over the neck
        lo, hi = 0.24, 0.47
        lay(m, 'stone-rope', made('cord', cord), [M @ shift(0, h, 0) @ size(wall(kind, h) + 0.004, 0.075, wall(kind, h) + 0.004) for h in (lo, hi)])
        for j in range(4):
            a = TAU * (j + 0.5) / 4
            path = [((wall(kind, h) + 0.006) * math.sin(a + t), h, (wall(kind, h) + 0.006) * math.cos(a + t)) for h, t in zip(np.linspace(lo, JARS[kind][3][2] - 0.02, 9), (0, 0.06, 0.08, 0.05, 0, -0.05, -0.06, 0, 0.1))]
            m.add('stone-rope', geo(tube(path, 0.0065, 5)).xf(M))
    if mended:                                                        # a crack down the belly, drawn together with staples of lead
        line = [(0.95 + 0.10 * math.sin(2.3 * j), 0.22 + 0.050 * j) for j in range(6)]
        P = lambda a, h, o: ((wall(kind, h) + o) * math.sin(a), h, (wall(kind, h) + o) * math.cos(a))
        m.add('stone-soot', geo(tube([P(a, h, 0.0) for a, h in line], 0.003, 4)).xf(M))
        for j in range(1, 6):
            a, h = (np.array(line[j]) + np.array(line[j - 1])) / 2
            m.add('stone-lead', geo(tube([P(a - 0.19, h, -0.003), P(a - 0.17, h, 0.005), P(a, h, 0.007), P(a + 0.17, h, 0.005), P(a + 0.19, h, -0.003)], 0.0055, 5)).xf(M))
    return M


def lying(m, kind, x, z, clay, k, yaw, **kw):
    """One on its side, its belly on the stones, a wedge to keep it."""
    r = max(p[0] for p in JARS[kind][0]) * k
    M = shift(x, BED + r - 0.004, z) @ rot('y', yaw) @ rot('x', 88) @ rot('y', 55) @ size(k) @ shift(0, -0.44, 0)
    set_jar(m, kind, x, z, clay, M=M, **kw)
    for s in (-1, 1):
        m.add('stone-wood-worn', geo(block(-0.04, 0.04, 0, 0.045, -0.022, 0.022, bevel=0.004)).xf(shift(x, BED, z) @ rot('y', yaw + 90) @ shift(0, 0, s * r * 0.72)))


def store_jar():
    p = [(0.120, 0.0), (0.130, 0.030), (0.196, 0.170), (0.246, 0.330), (0.258, 0.376), (0.270, 0.392), (0.260, 0.412), (0.262, 0.440), (0.252, 0.560), (0.214, 0.665), (0.174, 0.716), (0.206, 0.734), (0.214, 0.756), (0.198, 0.778), (0.164, 0.770), (0.160, 0.700), (0.200, 0.62)]
    return creased(turned(p))


def pithos(m, x, z, clay, k=1.0, lid=True):
    M = shift(x, BED, z) @ size(k)
    lay(m, clay, made('store', store_jar), M)
    if lid:
        lay(m, 'stone-wood-worn', made('store-lid', lambda: lathe([(0, 0), (0.200, 0), (0.200, 0.022), (0.05, 0.026), (0.034, 0.062), (0, 0.068)], 24)), M @ shift(0, 0.778, 0) @ rot('z', 2))
    else:
        lay(m, 'stone-soot', made('oil', lambda: lathe([(0.205, 0), (0, 0.001)], 24)), M @ shift(0, 0.64, 0))
    return M


def amphorae(n=3, seed=0, lean=True):
    """A group of jars before a front, inside half a metre of its middle, no two groups alike."""
    m = tkit.Model('amphorae-%s' % (seed,))
    jug = lambda x, z, paint, k, yaw: square.jug(m, shift(x, BED, z) @ rot('y', yaw), paint, k)
    J = lambda *a, **kw: set_jar(m, *a, **kw)
    if seed == 0:
        J('dressel1', -0.20, -0.24, TILE, 1.0, 62, (2, 1), stand='iron', shut='pitch', text='stone-paper')
        J('dressel2', -0.20, 0.14, OCHRE, 1.0, 70, (-1, 2), stand='iron', shut='cork')
        J('gaul', 0.20, -0.02, BUFF, 0.86, 30, shut='cloth')
        jug(0.26, 0.31, 'stone-glaze-red', 0.9, 40)
    elif seed == 1:
        M = pithos(m, -0.13, -0.13, CLAY, lid=False)
        square.dipper(m, M @ shift(0.100, 0.520, 0.030) @ rot('y', -14) @ rot('z', -4))
        J('rhodian', -0.16, 0.31, PALE, 0.92, 20, (-2, 3), stand='iron', shut='cork')
        J('gaul', 0.24, 0.20, ROSE, 0.66, 70, shut='wax')
    elif seed == 2:
        J('dressel20', -0.18, -0.20, BUFF, 1.0, 75, (0, 3), stand='rope', text='stone-soot', pitch=True)
        J('dressel2', -0.24, 0.24, TILE, 1.0, 100, (2, 3), stand='iron', shut='wax')
        lying(m, 'gaul', 0.22, 0.13, OCHRE, 0.74, 15, chip=True)
    elif seed == 3:
        J('rhodian', -0.20, 0.20, OCHRE, 1.0, 60, (1, 3), stand='iron', shut='pitch', text='stone-dado')
        J('dressel20', 0.02, -0.20, CLAY, 0.94, 15, (2, -2), stand='rope', mended=True, chip=True)
        J('gaul', 0.24, 0.21, 'stone-glaze-green', 0.64, 20)
    elif seed == 4:
        J('dressel20', -0.17, 0.18, PALE, 0.98, 20, (-3, 2), stand='rope', shut='cloth')
        J('dressel1', -0.18, -0.24, CLAY, 0.98, 80, (2, 2), stand='iron', sling=True, shut='cork')
        jug(0.20, -0.10, 'stone-glaze-honey', 1.1, 70)
        jug(0.25, 0.18, BUFF, 0.8, 160)
    elif seed == 5:
        J('dressel2', -0.22, -0.26, BUFF, 1.0, 72, (1, 2), stand='iron', pitch=True, text='stone-dado')
        J('gaul', -0.14, 0.18, TILE, 1.0, 65, shut='cork', sling=True)
        lying(m, 'dressel2', 0.24, 0.0, ROSE, 0.86, 4, shut='wax')
    elif seed == 9:
        J('dressel20', 0.10, 0.18, OCHRE, 0.96, 250, (2, -2), stand='rope', shut='wax', text='stone-soot')
        J('dressel1', 0.16, -0.25, BUFF, 0.98, 200, (-1, -2), stand='iron', shut='cork')
    elif seed == 10:
        J('gaul', 0.16, 0.20, CLAY, 1.0, 120, shut='cloth')
        J('rhodian', 0.18, -0.20, ROSE, 1.0, 200, (-2, -2), stand='iron', chip=True, pitch=True)
        lying(m, 'gaul', -0.20, 0.0, BUFF, 0.70, 170, shut='cork')
    elif seed == 11:
        pithos(m, -0.08, 0.10, BUFF, 0.92)
        J('gaul', 0.20, -0.22, TILE, 0.80, 60, mended=True)
    elif seed == 12:
        J('dressel1', 0.20, 0.22, ROSE, 1.0, 265, (-2, -1), stand='iron', shut='wax', text='stone-soot')
        J('dressel20', 0.06, -0.21, TILE, 0.92, 140, (1, 1), stand='rope', sling=True, shut='cork')
        jug(-0.24, 0.18, 'stone-glaze-blue', 1.0, 200)
    elif seed == 13:
        J('dressel20', 0.0, 0.05, PALE, 1.0, 285, (0, -2), stand='rope', shut='pitch', text='stone-dado')
        jug(-0.28, -0.20, CLAY, 0.95, 230)
    elif seed == 14:
        J('rhodian', -0.20, -0.18, CLAY, 1.0, 30, (2, 2), stand='iron', shut='cloth')
        J('gaul', 0.10, 0.18, PALE, 0.94, 60, shut='pitch', text='stone-dado')
    elif seed == 15:
        pithos(m, 0.02, -0.20, TILE, 0.84)
        J('dressel2', -0.24, 0.20, PALE, 1.0, 35, (-2, 3), stand='iron', shut='cork', text='stone-dado')
        J('gaul', 0.20, 0.25, OCHRE, 0.78, 60, sling=True, shut='wax')
    else:
        kinds, clays = list(JARS), (OCHRE, CLAY, BUFF, TILE, PALE, ROSE)
        for k in range(n):
            a, kind = TAU * (k + 0.17 * seed) / max(1, n), kinds[(seed + 2 * k) % 5]
            J(kind, 0.26 * math.sin(a), 0.26 * math.cos(a), clays[(seed + k) % 6], 0.9, 70 * k + 31 * seed, stand='iron' if kind in HELD else None, shut=('cork', 'wax', None, 'cloth')[(seed + k) % 4])
    return m


# -- planters

def box_tub(m):
    """A square tub of oak boards on four posts, tied round with two iron bands and their rivets."""
    m.add('stone-wood-worn', [geo(block(-0.232 + 0.156 * j, -0.080 + 0.156 * j, 0.055, 0.500, 0.216, 0.240, bevel=0.004)).xf(rot('y', 90 * s)) for s in range(4) for j in range(3)])
    m.add('stone-timber', [block(sx * 0.236 - 0.030, sx * 0.236 + 0.030, 0.0, 0.535, sz * 0.236 - 0.030, sz * 0.236 + 0.030, bevel=0.007) for sx in (-1, 1) for sz in (-1, 1)])
    m.add('stone-timber', [geo(block(-0.210, 0.210, 0.496, 0.526, 0.206, 0.262, bevel=0.005)).xf(rot('y', 90 * s)) for s in range(4)])
    for y in (0.120, 0.390):
        m.add('stone-iron', [geo(block(-0.272, 0.272, y, y + 0.034, 0.264, 0.271, bevel=0.0)).xf(rot('y', 90 * s)) for s in range(4)])
        lay(m, 'stone-iron', made('rivet', lambda: lathe([(1, 0), (0.7, 0.6), (0, 0.8)], 6)), [rot('y', 90 * s) @ shift(x, y + 0.017, 0.271) @ rot('x', 90) @ size(0.009) for s in range(4) for x in (-0.236, 0.236)])


def glazed(m):
    """A blue urn on a bare clay foot: a rolled rim, a waist, the glaze stopping in runs."""
    prof = [(0.120, 0.062), (0.132, 0.078), (0.196, 0.170), (0.244, 0.290), (0.252, 0.350), (0.254, 0.400), (0.253, 0.425), (0.270, 0.450), (0.298, 0.470), (0.304, 0.490), (0.288, 0.506), (0.260, 0.500), (0.244, 0.440)]
    m.add('stone-glaze-blue', creased(square.whirl(prof, 36, lambda k, a, r, y: (r, y - (0.014 * math.sin(3 * a) ** 2 + 0.010 * math.sin(8 * a) if k == 0 else 0)))))
    m.add(CLAY, lathe([(0.150, 0.0), (0.156, 0.018), (0.112, 0.034), (0.108, 0.050), (0.150, 0.100)], 28))
    g = strap([(0.236, 0.425), (0.292, 0.420), (0.306, 0.360), (0.276, 0.300), (0.236, 0.285)], 0.044, 0.024, True)
    m.add('stone-glaze-blue', skins([g, g.xf(rot('y', 180))]))


def cut_down(m):
    """An oil jar with its shoulders sawn off, its edge uneven, sat in a ring of rope; its merchant's hand still on it."""
    p = JARS['dressel20'][0]
    prof = [(1.18 * r, 1.18 * y) for r, y in p[:5]] + [(0.266, 0.440), (0.246, 0.440), (0.246, 0.36)]
    m.add(OCHRE, creased(square.whirl(prof, 36, lambda k, a, r, y: (r, y + (0.010 * math.sin(3 * a + 1) + 0.006 * math.sin(11 * a) if k in (5, 6) else 0)))).xf(shift(0, 0.012, 0)))
    lay(m, 'stone-rope', made('cord', cord), [shift(0, 0.020, 0) @ size(0.165), shift(0, 0.056, 0) @ rot('y', 25) @ size(0.188)])
    lay(m, 'stone-soot', made(('strokes', 3), strokes, 3), rot('y', 55) @ shift(0, 0.315, 0.273) @ rot('x', 6) @ size(0.25))


def swagged(m):
    """A moulded terracotta: a banded foot, a thick rolled rim, four swags hung between bosses."""
    prof = [(0.158, 0.0), (0.164, 0.026), (0.150, 0.040), (0.186, 0.170), (0.214, 0.280), (0.228, 0.292), (0.222, 0.306), (0.246, 0.326), (0.256, 0.350), (0.246, 0.374), (0.222, 0.372), (0.208, 0.310)]
    m.add(TILE, creased(square.whirl(prof, 36, lambda k, a, r, y: (r, y))))
    skin = lambda y: float(np.interp(y, [0.04, 0.17, 0.28], [0.150, 0.186, 0.214]))
    path = [(TAU * t / 32, 0.250 - 0.075 * math.sin(math.pi * t / 8)) for t in range(9)]
    swag = made('swag', lambda: tube([(skin(y) * math.sin(a), y, skin(y) * math.cos(a)) for a, y in path], [0.007, 0.011, 0.015, 0.018, 0.019, 0.018, 0.015, 0.011, 0.007], 6))
    lay(m, TILE, swag, [rot('y', 90 * s) for s in range(4)])
    lay(m, TILE, made('boss', lambda: lathe([(1, 0), (0.95, 0.35), (0.5, 0.45), (0.3, 0.8), (0, 0.9)], 10)), [rot('y', 90 * s) @ shift(0, 0.252, skin(0.252) - 0.002) @ rot('x', 82) @ size(0.024) for s in range(4)])


def stalks(m, y, n, r, tall, seed, paint='stone-bark'):
    """Bare stems that fork up from the soil into a bush."""
    q = tkit.rng(('stalks', seed))
    for k in range(n):
        a = TAU * k / n + 0.5 * q.random()
        s, c = math.sin(a), math.cos(a)
        m.add(paint, tube([(0.3 * r * s, y - 0.01, 0.3 * r * c), (0.45 * r * s, y + 0.45 * tall, 0.45 * r * c), (r * s, y + tall * (0.9 + 0.2 * q.random()), r * c)], [0.0085, 0.0065, 0.004], 5))


def pot_plant(seed=0, h=0.5, which=None):
    """0 a bay in a banded tub, 1 an orange in a glazed urn, 2 lavender in a cut-down jar, 3 a geranium in terracotta with swags, 4 herbs."""
    which = seed % 5 if which is None else which
    if which > 3:
        return was['pot_plant'](seed, h, which)
    m = tkit.Model('pot-%s' % (seed,))
    if which == 0:
        box_tub(m)
        m.add('stone-leather', block(-0.215, 0.215, 0.44, 0.480, -0.215, 0.215, bevel=0.0))
        square.soil(m, 0.205, 0.482, 0)
        square.bay(m, 0.490)
        stalks(m, 0.94, 5, 0.13, 0.20, 'bay')
    elif which == 1:
        glazed(m)
        square.soil(m, 0.244, 0.462, 1)
        square.orange_tree(m, 0.472)
    elif which == 2:
        cut_down(m)
        square.soil(m, 0.250, 0.395, 2)
        square.lavender(m, 0.400)
    else:
        swagged(m)
        square.soil(m, 0.214, 0.335, 3)
        stalks(m, 0.345, 7, 0.13, 0.17, 'geranium', 'stone-leaf-box')
        square.geranium(m, 0.395)
    return m


was = {}


def install():
    was.update(amphorae=square.amphorae, pot_plant=square.pot_plant)
    for mod in (props, square):                                       # square's own names too: the yards and the garden ask it for pots
        mod.amphorae, mod.pot_plant = amphorae, pot_plant
