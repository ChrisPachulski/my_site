# The litter in the fold after hours: ten hatchlings of one brood. They share one body, sculpted once (hatch-ember's); each has a hide, a crest, a size and a
# way of sitting of its own (figures.js, like.whole). A baby's proportions: a big head on a short neck, big feet, small wings, a tail not yet grown.
#
#   brood(name)  -> (rig, pose, act, more): one of WHO
#
# The body is companions.wyrmling()'s, plain, drawn in by young(). A crest is made about the head as it was sculpted, so young() lets it grow with the head.
# The halves of one hang on the bones ear.L and ear.R, which figures.js twitches. Measures are the rig's own: 1 is a grown dragon's 1.2 m from chest to rump.
import math

import numpy as np
from mathutils import Vector

import cast as C
import companions
import heads
import people as P_
import sculpt
import tkit
from polish.folk import bar, lay

C0 = np.array([0, 1.475, 0.985])                                    # the middle of the head, as companions.py has it
NECK, UP = np.array([0, 0.74, 0.42]), np.array([0, 0.803, 0.596])   # where the neck starts and the way it goes
SHORT, BIG, FEET, WINGS, TAIL = 0.62, 1.55, 1.30, 0.66, 0.74        # what is left of the neck; how much bigger the head and the feet; the wings; the tail

# darkest, middle, light, belly: [by day, after hours]. figures.js tells a ramp by its second colour by day.
# TONES has two more places for each: what its freckles are, and its bands. A hide that goes without one has the middle colour there.
HIDES = {
    'ember': [('#3a0a10', '#380a14'), ('#a83228', '#b03428'), ('#e8804a', '#ec7c44'), ('#f4d9a0', '#f0cc90')],
    'newt': [('#06282c', '#05222c'), ('#1f7f7c', '#1c7c80'), ('#74d0ae', '#6cd0b4'), ('#f0a850', '#f0a24c')],
    'hoopoe': [('#4a2c08', '#3a220c'), ('#c08a26', '#9c6e22'), ('#f0cc6c', '#c8a458'), ('#fbf2d8', '#cdc0a8')],
    'feeler': [('#1c1038', '#180e34'), ('#5a3a94', '#583a9c'), ('#a888dc', '#a486e0'), ('#e4d4f4', '#d8c8f0')],
    'antler': [('#1c2a10', '#18260f'), ('#56702c', '#4a642a'), ('#a0b05c', '#88a050'), ('#efe6bc', '#e6dcb4')],
    'quartz': [('#1c3454', '#142646'), ('#6a94b4', '#44688c'), ('#b8d4e8', '#7c9cb8'), ('#f0f4f8', '#aab8c8')],
    'ram': [('#0c0a10', '#0b0912'), ('#38323e', '#36304a'), ('#746a78', '#6e6488'), ('#e8662c', '#f0682c')],
    'lop': [('#3c1a0c', '#38180e'), ('#a4582c', '#a8582e'), ('#dca070', '#dc9c6c'), ('#f2dcc0', '#ecd2b8')],
    'moth': [('#6c5c50', '#4a4048'), ('#d0bfa6', '#948480'), ('#f0e6d4', '#b8a8a6'), ('#e89aa0', '#d08494')],
    'hatched': [('#54182c', '#4c1630'), ('#d0647c', '#d0608a'), ('#f4b0b0', '#f4a8bc'), ('#fae8dc', '#f4dce0')],
}
TONES = {                                                             # freckles, bands
    'ember': [('#5c1014', '#5a121a'), ('#e8804a', '#ec7c44')],
    'newt': [('#0c3c4c', '#0a3448'), None],
    'hoopoe': [None, ('#5a340c', '#48290f')],
    'feeler': [('#c4a8f0', '#b494ec'), None],
    'antler': [('#d4d88c', '#bcc678'), ('#2c3c14', '#283814')],
    'quartz': [None, ('#2c5480', '#244670')],
    'ram': [None, ('#a43c20', '#ac3e24')],
    'lop': [('#f0d0a8', '#e0b890'), ('#5c2810', '#542614')],
    'moth': [('#8a6c64', '#6c5458'), None],
    'hatched': [('#8c2c50', '#842a54'), None],
}


def hide_of(who):
    return HIDES[who] + [t or HIDES[who][1] for t in TONES[who]]


# root, middle, tip of its fins and wings
SAILS = {
    'ember': [('#5a0c10', '#560c14'), ('#d84a18', '#e04c18'), ('#ffc648', '#ffc648')],
    'newt': [('#0c3850', '#0a3054'), ('#d04a80', '#d8488c'), ('#ffb880', '#ffb480')],
    'hoopoe': [('#7a3c10', '#743814'), ('#ee9a30', '#f0982e'), ('#fff0c0', '#fcecc4')],
    'feeler': [('#200c44', '#1c0a44'), ('#7c48c8', '#7c48d4'), ('#7ce0f0', '#7ce4fc')],
    'antler': [('#3c3410', '#383012'), ('#96922c', '#909030'), ('#ecdc84', '#e4d480')],
    'quartz': [('#244c84', '#204888'), ('#84b8e4', '#80b4ec'), ('#f0fcff', '#ecfaff')],
    'ram': [('#1a0c10', '#180a12'), ('#8c2c18', '#94301c'), ('#ff9c3c', '#ff9c40')],
    'lop': [('#5c2014', '#561e16'), ('#cc7058', '#cc6c5c'), ('#f8c8a4', '#f4c0a4')],
    'moth': [('#8c5c60', '#845468'), ('#e4b4ac', '#e0a8b8'), ('#fff4e4', '#fcf0f0')],
    'hatched': [('#74203c', '#6c1c40'), ('#ec8898', '#ec80a0'), ('#ffe4d0', '#fcdcd8')],
}
IRIS = {                                                              # its folds, its light, the ring round it, the ball: heads.FIRE's places
    'gold': heads.FIRE,
    'green': [('#070505', '#040307'), ('#0c1e08', '#0a1a0a'), ('#3a8430', '#389038'), ('#a8f060', '#a8ff68'), ('#6a8a4a', '#546c50'), ('#a8c080', '#90a880')],
    'sky': [('#050507', '#040307'), ('#081a2c', '#08182c'), ('#2474b4', '#2478c8'), ('#8ce4ff', '#8ce8ff'), ('#4a6a8a', '#40587c'), ('#90b4d0', '#80a0c8')],
    'rose': [('#070507', '#040307'), ('#2c0820', '#280824'), ('#b83080', '#c03090'), ('#ffa0dc', '#ffa0e4'), ('#8a4a70', '#744068'), ('#d090b4', '#b880a8')],
}
HORN = [('#3a3034', '#1c161e'), ('#8a7a68', '#5a4c50'), ('#efe4cc', '#b4a49c')]
SHELL = [('#6c5a4c', '#5e5058'), ('#b8a48c', '#a4949c'), ('#e8dac2', '#d4c6cc')]
FLECK = [('#5c2420', '#54202c'), ('#a04c38', '#a04a48')]


def one(v):
    return v / np.linalg.norm(v)


# -- a baby's proportions

def young(r):
    """The rig and every part of it drawn in: see SHORT, BIG, FEET, WINGS, TAIL."""
    s = r.unit
    J = {b: np.array(at) / s for b, (_, at) in r.bones.items()}

    def neck(p):
        t = (p - NECK) @ UP
        off = p - NECK - np.outer(t, UP)                              # and thicker for its length
        return p - np.outer((1 - SHORT) * np.clip(t, 0, 0.872), UP) + off * 0.26 * np.clip(t / 0.25, 0, 1)[:, None]
    top = neck(J['head'][None])[0]

    def of(bone):
        if bone in ('head', 'jaw', 'ear.L', 'ear.R'):
            return lambda p: top + (p - J['head']) * BIG
        if bone.startswith('neck'):
            return neck
        if bone.startswith('tail'):
            return lambda p: np.stack([p[:, 0], p[:, 1], np.where(p[:, 2] < -0.42, -0.42 + (p[:, 2] + 0.42) * TAIL, p[:, 2])], 1)
        if '-paw' in bone:
            at = J[bone] * [1, 0, 1]
            return lambda p: at + (p - at) * FEET
        if bone.startswith('wing'):
            at = J['wing' + bone[-2:]]
            return lambda p: at + (p - at) * WINGS
        return lambda p: p
    for i, (bone, mat, g) in enumerate(r.parts):
        g.V = of(bone)(np.asarray(g.V, dtype=float) / s) * s
    for b, (up, at) in list(r.bones.items()):
        r.bones[b] = (up, Vector(of(b)(J[b][None])[0] * s) if '-paw' not in b else at)
    return r


def bones(name, size):
    r = C.dragon(name, size)
    r.parts = []
    for side, sg in (('L', 1), ('R', -1)):
        r.bone('ear.' + side, 'head', Vector((C0 + [sg * 0.09, 0.03, -0.05]) * size))
    return r


def toned(r, plain):
    """A second and a third tone on the body, before young() draws it in. The skin goes darker along the back, and in soft rings round the tail and over the back;
    of the scales that are laid on it (heads.pelt(), six faces each) some are freckles and some lie in bands, each of one colour. plain: the ramp it was made with."""
    s = r.unit
    for bone, _, g in r.parts:
        if list(g.ramp) != list(plain):
            continue
        K, N = np.array(g.K, dtype=float).reshape(-1, 3), g.N.reshape(-1, 3, 3)
        A = np.asarray(g.V, dtype=float)[g.L.reshape(-1, 3)] / s
        along = A[:, :, 2] if bone == 'body' or bone.startswith('tail') else (A - NECK) @ UP if bone.startswith('neck') else np.zeros(K.shape)
        ring = np.sin(along * 17)
        flank = K < 1.9                                                # not what is of the belly
        dark = 0.85 * np.clip((N[:, :, 1] - 0.10) / 0.7, 0, 1) + 0.45 * np.clip((ring - 0.2) / 0.5, 0, 1) * (along != 0)
        K = np.where(flank, np.clip(K - dark, 0, None), K)
        if len(K) % 6 == 0 and len(g.V) == len(K) // 6 * 7 and bone != 'jaw':
            P = A.reshape(-1, 6, 3, 3).mean(axis=(1, 2))
            on = K.reshape(-1, 6, 3).mean(axis=(1, 2)) < 1.7
            key = np.random.default_rng(5).uniform(0, 1, len(P))
            band = np.sin((P[:, 2] if bone in ('body', 'head') or bone.startswith('tail') else (P - NECK) @ UP) * 17) > 0.15
            place_ = np.where(on & band, 5.0, np.where(on & (key < 0.42), 4.0, -1.0))
            place_ = np.repeat(place_, 6)[:, None]
            K = np.where(place_ > 0, place_, K)
        g.K, g.ramp = K.ravel(), hide_of('ember')


# -- what grows on a head. h: where, from the middle of the head; the ramp's places run from the root to the tip.

class Crest:
    def __init__(self, r, sails, hide):
        self.r, self.sails, self.hide = r, SAILS[sails], HIDES[hide]
        self.M = np.diag([r.unit] * 3 + [1.0])
        self.M[:3, 3] = C0 * r.unit

    def put(self, bone, mat, g):
        self.r.add(bone, mat, g.xf(self.M))

    def fin(self, bone, roots, tips, spots=None, deep=0.24, ribs=0.0085, ramp=None):
        """A fin of skin between ribs, scalloped from tip to tip. spots(u, v): added to its colour."""
        a, t = np.array(roots, dtype=float), np.array(tips, dtype=float)
        rows = []
        for i in range(len(t) - 1):
            for u in (0.0, 0.5):
                p, w = a[i] + (a[i + 1] - a[i]) * u, t[i] + (t[i + 1] - t[i]) * u
                rows.append((p, w + (p - w) * deep * math.sin(math.pi * u)))
        rows.append((a[-1], t[-1]))
        tint = lambda u, v: 0.1 + 1.85 * v ** 1.3 + (spots(u, v) if spots else 0.0)      # noqa: E731
        self.put(bone, 'stone-membrane', companions.sheet([[p + (w - p) * v for v in np.linspace(0, 1, 5)] for p, w in rows], 0.004, ramp or self.sails, tint))
        for p, w in zip(a, t):
            self.put(bone, 'stone-scale-teal', bar([p, (p + w) / 2, p + (w - p) * 1.10], [ribs, ribs * 0.7, 0.0012], 4, [0.5, 1.2, 2.2], self.hide, 'scale'))


def ruff(k):
    """Flames: a ruff of nine rays round the back of the head, from the brow to under the jaw."""
    for sg, side in ((1, 'L'), (-1, 'R')):
        way = [(82, 0.27), (56, 0.22), (30, 0.29), (4, 0.22), (-22, 0.27), (-48, 0.18)]
        roots = [(sg * 0.098 * math.cos(math.radians(a)), 0.015 + 0.090 * math.sin(math.radians(a)), -0.045) for a, _ in way]
        tips = [(sg * (0.098 + long) * math.cos(math.radians(a)) + sg * 0.01, 0.015 + (0.090 + long) * math.sin(math.radians(a)), -0.125 - 0.10 * long) for a, long in way]
        k.fin('ear.' + side, roots, tips, deep=0.42)


def newt(k):
    """One tall sail from between the eyes to the nape, spotted."""
    way = [(128, 0.07), (108, 0.20), (88, 0.30), (66, 0.35), (44, 0.34), (22, 0.27), (0, 0.17)]
    at = lambda a, q: (0, 0.012 + (0.090 + q) * math.sin(math.radians(a)), -0.010 - (0.108 + q) * math.cos(math.radians(a)))      # noqa: E731
    k.fin('head', [at(a, 0) for a, _ in way], [at(a - 9, long) for a, long in way], spots=lambda u, v: -1.5 * (math.sin(u * 30) * math.sin(v * 12 + 9 * u) > 0.45), deep=0.16)
    for sg, side in ((1, 'L'), (-1, 'R')):
        k.fin('ear.' + side, [(sg * 0.09, 0.03 - 0.03 * i, -0.05) for i in range(4)], [(sg * q[0], q[1], q[2]) for q in ((0.215, 0.085, -0.13), (0.240, 0.010, -0.12), (0.215, -0.060, -0.10), (0.155, -0.105, -0.06))])


def hoopoe(k):
    """Feathers, laid back in a fan along the crown, each with a dark end."""
    n = 11
    a = np.radians(np.linspace(118, 8, n))
    P = np.stack([0.016 * (-1.0) ** np.arange(n), 0.012 + 0.088 * np.sin(a), -0.010 - 0.105 * np.cos(a)], 1)
    way = np.stack([0.34 * (-1.0) ** np.arange(n), np.sin(a - 0.20), -np.cos(a - 0.20)], 1)
    long = np.array([0.16, 0.24, 0.31, 0.36, 0.39, 0.40, 0.38, 0.35, 0.30, 0.24, 0.17])
    side = np.stack([np.ones(n), 0.3 * np.cos(a), 0.6 * np.sin(a)], 1)
    for sg in (1, -1):
        k.put('head', 'stone-membrane', heads.blades(P, way, side * sg, long, 0.088, 0.007, np.linspace(1.0, 1.4, n), [k.sails[1], k.sails[1], k.sails[2]], 'plain', bend=np.array([0, -0.12, -0.02])))
    k.put('head', 'stone-dark', join_balls(P + one_rows(way) * long[:, None] * 0.98 + np.outer(long, [0, -0.115, -0.02]), 0.021))
    for sg, s in ((1, 'L'), (-1, 'R')):
        q = np.linspace(-0.3, 0.9, 4)
        k.put('ear.' + s, 'stone-membrane', heads.blades(np.stack([np.full(4, sg * 0.090), 0.03 - 0.04 * q, np.full(4, -0.05)], 1), np.stack([np.full(4, sg * 0.7), 0.35 - q, np.full(4, -0.9)], 1), np.tile([sg * 0.6, 0.2, 0.6], (4, 1)), 0.13, 0.05, 0.006, 1.4, [k.sails[0], k.sails[1], k.sails[2]], 'plain'))


def one_rows(v):
    return v / np.linalg.norm(v, axis=1)[:, None]


def join_balls(at, r):
    from polish.folk import together
    return together([sculpt.shell(tkit.ball(r, tuple(p), 1, (0.35, 1.0, 1.0)), [('#1c120c', '#1a1018'), ('#3a2418', '#342028')], 'plain', 0.6) for p in at])


def feeler(k):
    """Two long feelers that curl forward, a light at the end of each, and small fins behind the cheeks."""
    for sg, side in ((1, 'L'), (-1, 'R')):
        line = [(sg * 0.050, 0.085, -0.02), (sg * 0.075, 0.20, -0.10), (sg * 0.115, 0.31, -0.10), (sg * 0.150, 0.355, 0.0), (sg * 0.165, 0.315, 0.075), (sg * 0.160, 0.265, 0.055)]
        line = sculpt.curve(line, 3)
        k.put('ear.' + side, 'stone-scale-teal', bar(line, np.interp(np.linspace(0, 1, len(line)), [0, 0.25, 1], [0.017, 0.010, 0.005]), 5, np.linspace(0.4, 2.0, len(line)), k.hide, 'scale'))
        k.put('ear.' + side, 'lit-cyan', sculpt.shell(tkit.ball(0.020, tuple(line[-1]), 2), [('#2c8c9c', '#38b8d0'), ('#7ce0f0', '#8cf0ff')], 'lit', 1.0))
        k.fin('ear.' + side, [(sg * 0.095, 0.03 - 0.026 * i, -0.05) for i in range(4)], [(sg * 0.22, 0.10, -0.13), (sg * 0.245, 0.02, -0.13), (sg * 0.215, -0.06, -0.10), (sg * 0.15, -0.11, -0.05)])


LEAF = [('#1c3410', '#182e12'), ('#4c8428', '#48802c'), ('#b4dc68', '#acd464')]


def antler(k):
    """Its first antlers, in velvet, and a few leaves that have come out on them."""
    VELVET = [('#4a3420', '#443024'), ('#94704a', '#8c6a50'), ('#d8bc8c', '#ccb090')]
    for sg, side in ((1, 'L'), (-1, 'R')):
        m = lambda *q, sg=sg: (sg * q[0], q[1], q[2])                 # noqa: E731
        main = [np.array(p) for p in sculpt.curve([m(0.055, 0.080, -0.03), m(0.090, 0.165, -0.085), m(0.165, 0.255, -0.105), m(0.185, 0.360, -0.060)], 2)]
        k.put('head', 'stone-horn', bar(main, np.linspace(0.021, 0.008, len(main)), 6, np.linspace(0.3, 2.0, len(main)), VELVET, 'hide'))
        for i, end, thick in ((2, m(0.085, 0.250, 0.010), 0.012), (4, m(0.265, 0.300, -0.130), 0.012), (5, m(0.120, 0.345, -0.150), 0.010)):
            a, b = main[i], np.array(end)
            k.put('head', 'stone-horn', bar([a, (a + b) / 2 + [0, -0.012, 0], b], [thick, thick * 0.85, 0.006], 5, [0.6, 1.2, 2.0], VELVET, 'hide'))
        at = np.array([main[-1], m(0.265, 0.300, -0.130), m(0.085, 0.250, 0.010), main[3], m(0.120, 0.345, -0.150)])
        way = np.array([m(0.4, 1.0, 0.5), m(1.0, 0.5, -0.2), m(-0.3, 0.9, 0.8), m(0.9, -0.4, 0.5), m(-0.5, 1.0, -0.6)])
        k.put('head', 'stone-cloth-green', heads.blades(at, way, np.array([m(0.3, 0.6, -1.0)] * 5), 0.085, 0.052, 0.012, 1.1, LEAF, 'plain', bend=np.array([0, -0.18, 0])))
        k.fin('ear.' + side, [m(0.092, 0.03 - 0.030 * i, -0.05) for i in range(3)], [m(0.235, 0.045, -0.10), m(0.225, -0.020, -0.105), m(0.150, -0.060, -0.07)])


def quartz(k):
    """Crystals: six-sided, pointed, clear at the tip, the longest in the middle of the crown."""
    ICE = [('#3c74b0', '#3870b8'), ('#94ccf0', '#90ccfc'), ('#f8ffff', '#f4ffff')]
    for x, y, z, long, thick, lean, back in ((0.0, 0.085, -0.030, 0.30, 0.030, 0.0, 0.75), (0.045, 0.080, -0.045, 0.23, 0.025, 0.42, 0.85), (-0.042, 0.080, -0.040, 0.26, 0.024, -0.38, 0.80), (0.080, 0.050, -0.055, 0.17, 0.021, 0.95, 0.95), (-0.082, 0.050, -0.055, 0.14, 0.021, -1.0, 0.9), (0.0, 0.060, -0.100, 0.20, 0.024, 0.08, 1.5), (0.020, 0.098, 0.040, 0.11, 0.016, 0.2, 0.35)):
        w = one(np.array([lean, 1.0, -back]))
        a = one(np.cross(w, [1.0, 0.1, 0.2]))
        b = np.cross(w, a)
        ring = lambda q, u: [tuple(np.array([x, y, z]) + w * long * u + (a * math.cos(t) + b * math.sin(t)) * thick * q) for t in np.arange(6) * math.pi / 3]      # noqa: E731, B023
        g = sculpt.shell(tkit.loft([ring(0.85, -0.05), ring(1.0, 0.70), ring(0.02, 1.0)]), ICE, 'wet', 1.0, 1.0)
        g.K = np.clip(0.2 + 1.9 * ((g.V @ w) - np.array([x, y, z]) @ w)[g.L] / long, 0, 2)
        k.put('head', 'stone-glaze-blue', g)
    for sg, side in ((1, 'L'), (-1, 'R')):
        k.fin('ear.' + side, [(sg * 0.095, 0.02 - 0.028 * i, -0.05) for i in range(3)], [(sg * 0.215, 0.07, -0.13), (sg * 0.235, -0.01, -0.12), (sg * 0.165, -0.08, -0.07)])


def ram(k):
    """Horns that curl round beside the eyes, ringed."""
    for sg in (1, -1):
        t = np.linspace(1.9, 1.9 - 1.75 * math.pi, 10)                # from the crown back, down, forward under the ear and up beside the cheek
        q = np.linspace(0.105, 0.070, 10)
        line = [(sg * (0.075 + 0.105 * u ** 0.8), 0.010 + d * math.sin(a), -0.075 + d * math.cos(a)) for a, d, u in zip(t, q, np.linspace(0, 1, 10))]
        k.put('head', 'stone-horn', heads.horn(line, 0.047, HORN, 9, 7, tip=0.007))
        k.put('head', 'stone-horn', heads.blades(np.array([(sg * (0.060 + 0.022 * i), 0.105 - 0.008 * i, 0.10 - 0.05 * i) for i in range(3)]), np.array([(sg * 0.4, 1, -0.8)] * 3), np.array([(sg * 0.5, 0.6, 1)] * 3), 0.050, 0.028, 0.010, 1.2, HORN, 'plain'))


def lop(k):
    """Ears of skin too big for it, that hang: of the hide's own brown behind, rosy inside, where the veins show, and thin and pale along the edge."""
    skin = [k.hide[0], k.hide[1], k.sails[1], k.sails[2]]
    across = (-1.0, -0.88, -0.45, 0.0, 0.45, 0.88, 1.0)
    for sg, side in ((1, 'L'), (-1, 'R')):
        def spot(u, v, off=0.0, sg=sg):
            c = np.array([sg * (0.075 + 0.17 * math.sin(u * 1.9)), 0.075 + 0.07 * math.sin(u * 3.0) - 0.30 * u * u, -0.045 - 0.05 * u])
            w = 0.092 * math.sin(math.pi * min(1, 0.14 + 0.82 * u)) ** 0.8 + 0.004
            over = one(np.array([sg * (0.35 + 0.60 * u), 0.85 - 0.75 * u, 0.55]))      # broad side forward
            wave = 0.010 * math.sin(9 * u + 2 * v) * abs(v) ** 3
            return c + over * w * v + np.array([0, 0, 0.030 * (v * v - 1) + wave + off])
        g = companions.sheet([[spot(u, v) for v in across] for u in np.linspace(0, 1, 7)], 0.004, skin, lambda u, v: 1.0)
        A, N = np.asarray(g.V)[g.L.reshape(-1, 3)], g.N.reshape(-1, 3, 3)
        grid = np.array([[spot(u, v) for v in across] for u in np.linspace(0, 1, 7)]).reshape(-1, 3)
        near = np.argmin(((A.reshape(-1, 1, 3) - grid[None]) ** 2).sum(axis=2), axis=1)
        edge, root = np.abs(np.array(across))[near % 7], (near // 7) / 6
        inside = np.repeat(N.mean(axis=1)[:, 2] > 0, 3)
        g.K = np.where(edge > 0.95, 2.95, np.where(inside, 2.15 - 0.55 * (1 - root) + 0.45 * (edge > 0.8), 0.75 + 0.45 * root))
        k.put('ear.' + side, 'stone-membrane', g)
        for v0, v1, u1 in ((0.05, 0.10, 0.93), (-0.10, -0.62, 0.72), (0.14, 0.66, 0.66), (0.08, -0.34, 0.92)):
            line = [(0.06 + (u1 - 0.06) * q, v0 + (v1 - v0) * q ** 1.3) for q in np.linspace(0, 1, 6)]
            P = np.array([[spot(u, v + s * 0.050 * (1 - 0.8 * i / 5), 0.0045) for s in (-1, 1)] for i, (u, v) in enumerate(line)])
            k.put('ear.' + side, 'stone-membrane', lay(P, np.linspace(1.25, 1.75, 6)[:, None] * [1, 1], skin, 'sail', away=P.mean(axis=(0, 1)) - [0, 0, 1]))
    k.put('head', 'stone-membrane', heads.blades(np.array([(0.0, 0.100 - 0.004 * i, 0.03 - 0.045 * i) for i in range(4)]), np.array([(0.25 * (-1) ** i, 1.0, -0.9) for i in range(4)]), np.tile([1.0, 0, 0.2], (4, 1)), [0.07, 0.10, 0.12, 0.10], 0.045, 0.014, 1.2, k.sails, 'plain'))


def moth(k):
    """Combed feelers, broad as leaves, and a collar of down."""
    for sg, side in ((1, 'L'), (-1, 'R')):
        line = np.array(sculpt.curve([(sg * 0.045, 0.085, 0.0), (sg * 0.100, 0.200, -0.03), (sg * 0.185, 0.280, -0.06), (sg * 0.290, 0.300, -0.08)], 4))
        k.put('ear.' + side, 'stone-membrane', bar(line, np.linspace(0.011, 0.004, len(line)), 4, 0.4, k.sails, 'plain'))
        P, u = line[1:], np.linspace(0, 1, len(line) - 1)
        t = one_rows(np.gradient(line, axis=0))[1:]
        out = np.cross(t, [0, 0, 1.0])
        L = 0.030 + 0.075 * np.sin(math.pi * (0.10 + 0.86 * u))
        for s in (1, -1):
            k.put('ear.' + side, 'stone-membrane', heads.blades(P, out * s + t * 0.65, np.tile([0, 0, 1.0], (len(P), 1)), L, 0.020, 0.004, 1.5, k.sails, 'plain'))
    a = np.arange(22) * 2 * math.pi / 22
    P = np.stack([0.088 * np.cos(a), -0.045 + 0.075 * np.sin(a), -0.055 - 0.02 * np.sin(a)], 1)
    k.put('head', 'stone-fur-white', heads.blades(P, np.stack([np.cos(a), np.sin(a), np.full(22, -0.9)], 1), np.tile([0, 0, 1.0], (22, 1)), 0.085 + 0.02 * np.cos(5 * a), 0.042, 0.016, 1.6, k.hide[:3], 'fur'))


def shard(top, ragged, bottom, sides=16, seed=3, r=0.36, high=0.52):
    """Part of an egg's shell from bottom to top (0 to 1 of its height), its upper or lower edge broken: rows of points, inside and out."""
    rr = np.random.default_rng(seed)
    jag = rr.uniform(-0.07, 0.07, sides) + 0.05 * (-1) ** np.arange(sides)
    out = []
    for k, u in enumerate(np.linspace(0, 1, 5)):
        h = bottom + (top - bottom) * u + (jag if (u == 1 and ragged > 0) or (u == 0 and ragged < 0) else 0)
        h = np.clip(np.broadcast_to(h, (sides,)), 0.0, 1.0)
        w = r * np.sqrt(np.maximum(0.0, 1 - (2 * h - 1) ** 2)) * (1.06 - 0.16 * h)
        t = 2 * math.pi * np.arange(sides) / sides
        out.append(np.stack([w * np.cos(t), high * 2 * h, w * np.sin(t)], 1))
    return np.array(out)


def piece():
    """A bit of shell that fell in the straw: a few columns of a shard, both its faces."""
    G = shard(0.62, 1, 0.30, seed=11)[:, 2:7] * 0.33
    G = G - G.mean(axis=(0, 1))
    n, m = G.shape[:2]
    F = np.array([(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)])
    V = np.concatenate([G.reshape(-1, 3), G.reshape(-1, 3) * 0.93 - [0.009, 0, 0.004]])
    F = np.concatenate([F, F[:, ::-1] + n * m])
    turn = np.array([[0, 1.0, 0], [0, 0, 1.0], [1.0, 0, 0]])            # laid on its back
    return tkit.Geo(V @ turn.T, F.ravel(), np.full(len(F), 4))


def shell_skin(G, broken=-1):
    """broken: which of its rows is the broken edge, -1 the last or 0 the first: there the shell shows how thick it is."""
    from polish.folk import together
    mid = G.mean(axis=(0, 1))
    K = 0.95 + 0.75 * np.sin(G[..., 0] * 31) * np.sin(G[..., 1] * 27 + 1) * np.sin(G[..., 2] * 29)
    outer = lay(G, K, SHELL, 'hide', wrap=True, away=mid)
    I = mid + (G - mid) * [0.88, 0.94, 0.88]
    inner = lay(I, np.full(K.shape, 2.0) - 0.5 * np.linspace(1, 0, len(G))[:, None] * (broken == -1), SHELL, 'hide', wrap=True, away=mid)
    inside = sculpt.Skin(inner.V, inner.L.reshape(-1, 3)[:, ::-1], -inner.N.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), inner.K, SHELL, 'hide')
    edge = lay(np.array([G[broken], I[broken]]), np.full((2, G.shape[1]), 2.0), SHELL, 'hide', wrap=True, away=mid + [0, -9 if broken == -1 else 9, 0])
    return together([outer, inside, edge])


def flecks(G, n, seed):
    """Red-brown spots on the outside of a shell."""
    from polish.folk import together
    rr, mid, out = np.random.default_rng(seed), G.mean(axis=(0, 1)), []
    for _ in range(n):
        i, j, u = rr.integers(0, len(G) - 1), rr.integers(0, G.shape[1]), rr.uniform(0.2, 0.8)
        p = G[i, j] * (1 - u) + G[i + 1, j] * u
        q = G[i, (j + 1) % G.shape[1]] * (1 - u) + G[i + 1, (j + 1) % G.shape[1]] * u
        n_, e = one((p - mid) * [1, 0.4, 1]), one(q - p)
        up, big = np.cross(n_, e), 0.009 + 0.026 * rr.uniform(0, 1) ** 2
        ring = [p * 0.5 + q * 0.5 + n_ * 0.004 + (e * math.cos(t) + up * math.sin(t) * 0.8) * big for t in np.arange(5) * 1.2566]
        out.append(lay(np.array([[p * 0.5 + q * 0.5 + n_ * 0.007] * 5, ring]), np.full((2, 5), 0.7), FLECK, 'plain', wrap=True, away=mid))
    return together(out)


def hatched(k):
    """Half out of its egg: the shell round its middle, the top of it still on its head."""
    r = k.r
    grow = np.diag([r.unit] * 3 + [1.0])
    G = shard(0.60, 1, 0.02) * [1.18, 1.0, 1.18] + [0, 0.24, 0.40]
    r.add('body', 'stone-marble', shell_skin(G).xf(grow))
    r.add('body', 'stone-clay', flecks(G, 34, 4).xf(grow))
    cap = shard(0.98, -1, 0.60, 14, 5, 0.175, 0.23)
    cap = cap - [0, cap[0, :, 1].mean(), 0] + [0.012, 0.078, -0.030]
    k.put('head', 'stone-marble', shell_skin(cap, 0))
    k.put('head', 'stone-clay', flecks(cap, 15, 9))
    for sg, side in ((1, 'L'), (-1, 'R')):
        k.fin('ear.' + side, [(sg * 0.095, 0.01 - 0.028 * i, -0.05) for i in range(3)], [(sg * 0.195, 0.03, -0.11), (sg * 0.200, -0.03, -0.11), (sg * 0.145, -0.08, -0.06)])


# -- how each of them is

SHUT = companions.shut_wings()
HALF = dict(C.wing_pose(0.10, 34))                                   # nearly spread: folded half way, its pieces of skin come apart
HUNKER = {'hind.L': (-28, 0, 0), 'hind-low.L': (74, 0, 0), 'hind-paw.L': (-12, 0, 0), 'hind.R': (-28, 0, 0), 'hind-low.R': (74, 0, 0), 'hind-paw.R': (-12, 0, 0)}
SIT = {**SHUT, **HUNKER, 'body': (-34, 0, 0), 'neck0': (6, 0, 0), 'neck2': (28, 0, 0), 'neck3': (8, 0, 0), 'head': (4, 0, 0), 'fore.L': (34, 0, 0), 'fore.R': (34, 0, 0), 'tail0': (30, 0, 0), 'tail1': (8, 30, 0), 'tail2': (0, 36, 0), 'tail3': (0, 36, 0)}
STAND = {**SHUT, 'neck0': (-10, 0, 0), 'neck1': (-6, 0, 0), 'head': (12, 0, 0), 'tail0': (6, 0, 0), 'tail1': (-6, 22, 0), 'tail2': (-4, 26, 0), 'tail3': (0, 26, 0)}
BOW = {**HALF, 'body': (13, 0, 0), 'neck0': (6, 8, 0), 'neck1': (-6, 4, 0), 'neck2': (-14, 0, 0), 'head': (-6, 0, 8), 'jaw': (16, 0, 0), 'fore.L': (-28, 0, 0), 'fore-low.L': (12, 0, 0), 'fore.R': (-20, 0, 0), 'hind.L': (-13, 0, 0), 'hind.R': (-13, 0, 0), 'tail0': (-22, 0, 0), 'tail1': (-14, -16, 0), 'tail2': (-6, -24, 0), 'tail3': (0, -26, 0)}
DRINK = {**SHUT, 'body': (4, 0, 0), 'neck0': (72, 0, 0), 'neck1': (14, 0, 0), 'neck2': (0, 0, 0), 'head': (-48, 0, 0), 'fore.L': (-16, 0, 0), 'fore-low.L': (8, 0, 0), 'fore.R': (14, 0, 0), 'hind.L': (12, 0, 0), 'hind.R': (-10, 0, 0), 'tail0': (6, 14, 0), 'tail1': (8, 20, 0), 'tail2': (0, 24, 0), 'tail3': (0, 24, 0)}
LIE = {**SHUT, 'fore.L': (-62, 0, 0), 'fore-low.L': (-26, 0, 0), 'fore.R': (-62, 0, 0), 'fore-low.R': (-26, 0, 0), 'hind.L': (-58, 0, 0), 'hind-low.L': (136, 0, 0), 'hind-paw.L': (-78, 0, 0), 'hind.R': (-58, 0, 0), 'hind-low.R': (136, 0, 0), 'hind-paw.R': (-78, 0, 0), 'neck0': (-4, 0, 0), 'head': (10, 0, 0), 'tail0': (10, 24, 0), 'tail1': (4, 34, 0), 'tail2': (0, 36, 0), 'tail3': (0, 30, 0)}


def with_(pose, **turns):
    return {**pose, **{k.replace('_', '.'): v for k, v in turns.items()}}


def curled():
    """Asleep like a cat: the legs under it, neck and tail brought round on its left till the nose is on the tail."""
    r = young(bones('curled', 1.0))
    pose = {}
    for side in 'LR':
        pose.update({'fore.' + side: (42, 0, 0), 'fore-low.' + side: (-128, 0, 0), 'fore-paw.' + side: (86, 0, 0), 'hind.' + side: (-58, 0, 0), 'hind-low.' + side: (136, 0, 0), 'hind-paw.' + side: (-78, 0, 0)})
    top = np.array(r.bones['head'][1])
    pose.update(companions.laid(r, ['neck0', 'neck1', 'neck2', 'neck3', 'head'], [24, 46, 66, 82, 98], [0.64, 0.58, 0.54, 0.53, 0.50], tuple(top + [0, -0.05, 0.48])))
    pose.update(companions.laid(r, ['tail0', 'tail1', 'tail2', 'tail3'], [126, 72, 18, -16], [0.48, 0.44, 0.43, 0.43], (0, 0.24, -1.66)))
    return pose


LEGS = ['fore', 'fore-low', 'fore-paw', 'hind', 'hind-low', 'hind-paw']
WHO = {                                                               # size, pose, the other end of what it does, eyes, what it leaves off, how low it lies, how much it looks at a visitor
    'ember': (0.385, BOW, {**C.wing_pose(0.04, 48), 'neck0': (-6, -8, 0), 'neck1': (-10, 0, 0)}, 'gold', (), 0.0, 0.8),
    'newt': (0.402, with_(STAND, neck1=(-12, 14, 0)), {**HALF, 'neck0': (-20, 0, 0), 'neck1': (-14, -10, 0)}, 'gold', (), 0.0, 0.8),
    'hoopoe': (0.380, with_(SIT, head=(2, 14, 14)), {'head': (6, -18, -10), 'neck0': (2, -10, 0)}, 'sky', (), 0.085, 0.8),
    'feeler': (0.402, curled(), None, 'rose', ('upperarm', 'forearm', 'hand'), 0.350, 0.0),
    'antler': (0.397, DRINK, {'neck0': (66, 0, 0), 'head': (-40, 0, 0)}, 'green', (), 0.0, 0.55),
    'quartz': (0.391, with_(STAND, neck0=(-16, 0, 0), neck1=(-10, 0, 0), neck2=(14, 0, 0), head=(10, -10, 0), **{'fore_L': (-46, 0, 0), 'fore-low_L': (62, 0, 0), 'fore-paw_L': (20, 0, 0)}), {**HALF, 'neck0': (-20, 10, 0), 'head': (12, 12, 0)}, 'sky', (), 0.0, 0.8),      # on its feet, on the look-out
    'ram': (0.414, with_(STAND, neck0=(16, 0, 0), neck1=(8, 0, 0), head=(-10, 0, 0)), {'neck0': (24, 6, 0), 'neck1': (10, 6, 0)}, 'gold', (), 0.0, 0.7),
    'lop': (0.362, with_(SIT, head=(0, -8, -24), neck1=(0, 0, -8)), {'head': (0, 10, 18), 'neck1': (0, 0, 6)}, 'green', (), 0.085, 0.8),
    'moth': (0.356, LIE, {'neck0': (-12, 8, 0), 'head': (16, -6, 0)}, 'rose', (), 0.330, 0.8),
    'hatched': (0.330, {**SHUT, 'neck0': (-16, 0, 0), 'neck1': (-6, 0, 0), 'head': (22, 0, 6)}, {'neck0': (-8, 14, 0), 'head': (18, 10, -8)}, 'sky', ('body', 'tail', 'tail2', 'tail0', 'tail3', 'tail4', 'upperarm', 'forearm', 'hand', *LEGS), 0.22, 0.85),
}
CRESTS = {'ember': ruff, 'newt': newt, 'hoopoe': hoopoe, 'feeler': feeler, 'antler': antler, 'quartz': quartz, 'ram': ram, 'lop': lop, 'moth': moth, 'hatched': hatched}


def flat_wings(r, who):
    """A sleeper's wings (companions.wings_on_back()), in its own colours."""
    n = len(r.parts)
    companions.wings_on_back(r, HIDES[who])
    skin = [SAILS[who][0], *SAILS[who][:2], SAILS[who][2]]
    for _, _, g in r.parts[n:]:
        if g.finish == 'sail':
            g.ramp = skin


def bowl(r):
    """The keeper's bowl of milk, on the ground before it: laid by the body, which keeps still while it drinks."""
    import forecourt as F
    s = r.unit
    M = np.linalg.inv(np.array(r.matrices(DRINK)['body'])) @ np.array(tkit.shift(0, 0.004, 1.12 * s))
    size = np.diag([1.35, 1.15, 1.35, 1.0])
    r.add('body', 'stone-clay', P_.shell(F.bowl(), F.CLAY, 'plain', 1.1).xf(M @ size))
    r.add('body', 'stone-fur-white', P_.shell(tkit.cylinder(0.104, 0.004, (0, 0.072, 0), 13, 0), [('#d8d0c0', '#b8b4c8'), ('#f4eee0', '#e4e0f0')], 'wet', 0.9).xf(M @ size))


def brood(name):
    who = name[len('hatch-'):]
    size, pose, act, eyes, less, low, calm = WHO[who]
    if who == 'ember':
        was, companions.HIDE, sculpt.LEVEL = (companions.HIDE, sculpt.LEVEL), HIDES[who], 0.170
        r = companions.wyrmling(name, size, 1.0, 0.8, SAILS[who], True, 0.057, IRIS[eyes])
        companions.HIDE, sculpt.LEVEL = was
        toned(r, HIDES[who])
        for side, sg in (('L', 1), ('R', -1)):
            r.bone('ear.' + side, 'head', Vector((C0 + [sg * 0.09, 0.03, -0.05]) * size))
        more = {}
    else:
        r = bones(name, size)
        dye = [[HIDES['ember'][1][0], hide_of(who)], [SAILS['ember'][1][0], SAILS[who]], [SAILS['ember'][0][0], [SAILS[who][0], *SAILS[who]]], [IRIS['gold'][1][0], IRIS[eyes]]]
        more = {'like': {'whole': 'hatch-ember', 'dye': [[key, [list(c) for c in ramp]] for key, ramp in dye], 'less': ['ear', *less]}}
        if calm == 0:
            more['like']['shut'] = [list(c) for c in HIDES[who][:3]]
    CRESTS[who](Crest(r, who, who))
    young(r)
    if who == 'feeler':
        flat_wings(r, who)
    if who == 'antler':
        bowl(r)
    return r, pose, act if act is not None else {'neck0': tuple(np.array(pose['neck0']) - [2, 0, 0])}, low * size, calm, more
