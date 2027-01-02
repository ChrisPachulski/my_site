# Who is met in the south: at Office hours a legionary at the gate, the man who takes the toll, a lad of the post with a dove, a gardener, a
# mother at the round door, a crier, and a cat asleep on the garden's bench; after hours a guard of the dragons' kin, an owl at the toll, a crow of
# the post, a hedgehog gardening, a mouse with her child, a frog crying the news, and a small red drake where the cat was.
#
# Bodies, clothes and hands are people.py's and most human faces heads.py's. The heads here are this district's own: kin, owl, crow,
# hedgehog, frog; and what people.py has no word for: a veil, a helmet, a cuirass, a hat, a shield, a child in its bands.
# Where each stands is AT, which src/world/village/districts/south.js has too (tests/unit/village-south.test.mjs holds them together).
import math

import numpy as np

import cast as C
import companions
import heads
import people as P_
import sculpt
import tkit
import forecourt as F_
from forecourt import both_ends, rests, seated, somebody
from heads import ease, ear_leaf, eye, lids
from districts import south_beasts as beasts
from people import CLOTH, GOLD, GRIP, PINCH, WOOD, Person, held
from polish import cloth as wear
from sculpt import F32, Skin, along, blend, both, carve, curve, ell, mould, noise, path, shell, slab, within
from tkit import join, lathe, place, prism, tube, turn

AT = {                                                              # x, z, and what each faces
    'guard': (-3.35, 146.6, 0.0, 142.0), 'toll': (4.10, 144.75, 0.0, 144.75), 'postmaster': (-5.35, 141.0, 0.0, 138.6), 'gardener': (21.75, 129.70, 21.05, 130.05),
    'mother': (-3.45, 111.75, 0.0, 109.6), 'crier': (3.05, 103.3, 0.0, 100.2), 'sleeper': (24.7, 128.0, 20.0, 128.0),
}
SHARE = {'day': (0.185, 0.31), 'night': (0.157, 0.215)}  # of the triangles a part asks for, a body's and a head's: under the forecourt's 0.37, for the district's bytes; night has more else to fetch
FACE = [0.32]                                            # the head's share while a register is made
STEEL = [('#3a3a40', '#22222e'), ('#8a8c92', '#62647a'), ('#d4d6da', '#a4a6c0')]
STRAW = [('#7a5a26', '#4e3e34'), ('#cfa458', '#8c7456'), ('#ecd08c', '#b09a78')]
CREAM = [('#8f8264', '#6a6480'), ('#efe6cf', '#c8c0d4')]


def fronted(who):
    x, z, a, b = AT[who]
    return place(x, 0.0, z, math.degrees(math.atan2(a - x, b - z)))


def about_head(p, size=1.0):
    s = p.s * size
    M = np.diag([s, s, s, 1.0])
    M[:3, 3] = p.J['head']
    return M


def fine(make):
    """A head, made at a head's share of its triangles."""
    def made(*a, **k):
        was, sculpt.LEVEL = sculpt.LEVEL, FACE[0]
        try:
            return make(*a, **k)
        finally:
            sculpt.LEVEL = was
    return made


# -- people of no kind people.py knows

def folk(p, skin, head, hands, dress, cloth, girth=1.0, belly=0.0, cape=None, leather=None, sash='leather', head_size=1.0, sleeves=0.66, hem=None, hood=True, shoe=None, foot=None):
    """people.person() for a creature with its own head: skin = (ramp, finish, material, where arms and feet are on the ramp, the breast)."""
    flesh, finish, material, tint, breast = skin
    trunk = P_.body(p, belly)
    M = about_head(p, head_size)
    for m, g in head:
        for x in g if isinstance(g, list) else [g]:
            p.rig.add('head', m, x.xf(M))
    P_.bust(p, flesh, finish, material, trunk, breast, finish == 'fur')
    P_.arms(p, flesh, finish, material, hands, girth, tint, sleeves < 1, {'bird': 'wing', 'web': 'web'}.get(foot[0], True) if foot else True)
    P_.legs(p, flesh, finish, material, girth ** 0.5, tint, shoe, True, dress != 'long', foot=foot)
    for side in 'LR':
        P_.sleeved(p, side, sleeves)
        P_.sleeve(p, side, cloth, sleeves, 1.0 + 0.4 * (girth - 1))
    P_.tunic_top(p, cloth, trunk)
    if dress == 'lap':
        P_.lap(p, cloth, hem or 0.62)
    else:
        P_.skirt(p, cloth, hem or {'tunic': 0.50, 'long': 0.13}[dress], trunk, tris=1500 if dress == 'tunic' else 2100)
    P_.belt(p, trunk, kind=sash)
    if leather:
        P_.apron(p, leather, trunk)
    if cape:
        mantle(p, cape, hood)
    return trunk


def mantle(p, cloth, hood=True):
    """people.py's cloak, a size larger: it goes over what else is on the shoulders."""
    b, p.b = p.b, p.b * 1.06
    try:
        P_.cloak(p, cloth, hood=hood)
    finally:
        p.b = b


def quills(roots, ways, long, wide, ramp, seed, finish='plain'):
    """Spines or stiff feathers: three-sided, in two lengths, so that a ramp of four colours bands them from the root to the point."""
    r = tkit.rng(('quills', seed))
    V, N, K = [], [], []
    top = float(len(ramp) - 1)
    for p, w in zip(roots, ways):
        w = np.array(w, dtype=float) / np.linalg.norm(w)
        a = np.cross(w, (0.31, 0.2, 0.93))
        a /= np.linalg.norm(a)
        b = np.cross(w, a)
        size = long * (0.75 + 0.5 * r.random())
        side = [a * math.cos(t) + b * math.sin(t) for t in (0.3, 2.394, 4.489)]
        low, mid = ([np.array(p) + w * size * u + s * wide * q for s in side] for u, q in ((0.0, 1.0), (0.62, 0.62)))
        tip = np.array(p) + w * size
        for i in range(3):
            j = (i + 1) % 3
            n = side[i] + side[j]
            for tri, ks in (((low[i], low[j], mid[j]), (0.0, 0.0, 0.68)), ((low[i], mid[j], mid[i]), (0.0, 0.68, 0.68)), ((mid[i], mid[j], tip), (0.68, 0.68, 1.0))):
                V += tri
                N += [n * 0.6 + w * 0.4] * 3
                K += [k * top for k in ks]
    N = np.array(N)
    return Skin(np.array(V), np.arange(len(V)).reshape(-1, 3), N / np.linalg.norm(N, axis=1)[:, None], np.array(K), ramp, finish)


KIN = [('#2a0f2c', '#190a24'), ('#7c2f52', '#5a2662'), ('#b8647a', '#8a5088'), ('#dcb868', '#a8874e')]
KIN_SKIN = (KIN, 'scale', 'stone-scale-teal', 1.15, 2.6)


@fine
def kin():
    """Dragon-kin: a long jaw, a heavy brow, horns swept back, a frill behind the cheek; its hide in plates lapped back from the snout,
    small on the face and broad on the crown and the throat."""
    e, er = (0.050, 0.108, 0.058), 0.0190
    f = blend(0.04, ell((0, 0.100, -0.018), (0.086, 0.084, 0.092)), path([(0, 0.096, 0.040), (0, 0.075, 0.120), (0, 0.064, 0.178)], [0.056, 0.038, 0.029], ((0, 1, 0), 0.86)), both(ell((0.058, 0.060, 0.000), (0.036, 0.040, 0.050))))
    f = blend(0.012, f, both(path([(0.018, 0.128, 0.094), (0.048, 0.139, 0.064), (0.076, 0.132, 0.006)], [0.009, 0.0165, 0.012])), both(ell((0.0175, 0.082, 0.184), (0.0135, 0.0135, 0.0165))), path([(0, 0.020, 0.020), (0, 0.026, 0.110), (0, 0.031, 0.164)], [0.034, 0.026, 0.0185]), path([(0, 0.112, 0.100), (0, 0.094, 0.160)], [0.0085, 0.0065]))
    f = carve(f, both(path([(0.0215, 0.092, 0.201), (0.0265, 0.086, 0.190)], [0.0042, 0.0030])), 0.003)

    def tint(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        k = 1.35 - 0.85 * ease(0.120, 0.165, y) + 1.5 * ease(0.056, 0.030, y + 0.1 * np.maximum(z - 0.05, 0)) + 0.35 * noise(P, 0.03, 3) + 0.45 * ease(0.10, 0.18, z)
        return k - 0.9 * ease(0.012, 0.004, np.abs(y - 0.104 + 0.35 * (x - 0.06))) * ease(0.062, 0.072, x) - 1.6 * np.clip(1 - np.linalg.norm((np.stack([x, y, z], 1) - [0.0235, 0.090, 0.198]) / [0.0075, 0.0065, 0.011], axis=1), 0, 1)
    long = lambda P: (0.0085 + 0.0085 * ease(0.10, 0.02, P[:, 2]) + 0.006 * ease(0.06, 0.0, P[:, 1])) * ease(0.178, 0.150, P[:, 2]) + 0.0 * P[:, 0]      # noqa: E731
    away = lambda P: heads.one(P - np.array([0, 0.075, 0.20])) + [0, 0, -0.35]      # noqa: E731
    out = heads.creature(KIN, 'stone-scale-teal', f, tint, e, er, (30, 0.0098, 0.0172), None, [], long, away, [(0, 0.0460, 0.200), (0.017, 0.0445, 0.186), (0.034, 0.0455, 0.130), (0.052, 0.0590, 0.066)], n=430, finish='scale', seed=3, neck=(0.060, 0.062), ear=(), rough=0, thick=0.86, jitter=0.05, stand=0.10, fall=0.0, wide=1.0, pupil=0.42, slit=0.36, out_=15, heavy=1.5, bib=None, jowl=None, ringed=heads.FIRE)
    HORN = [('#2c2024', '#171018'), ('#7a6658', '#4c3e44'), ('#e8d8b8', '#a8968e')]
    SAIL = [('#3a1048', '#220a30'), ('#8a3a7a', '#6c2a62'), ('#d878a8', '#b05a90')]
    from polish.folk import bar
    for sg in (-1, 1):
        out.append(('stone-horn', heads.horn([(sg * 0.044, 0.152, -0.026), (sg * 0.064, 0.206, -0.090), (sg * 0.078, 0.262, -0.160), (sg * 0.070, 0.330, -0.200)], 0.0200, HORN, 10, 7)))
        out.append(('stone-horn', heads.horn([(sg * 0.076, 0.108, -0.046), (sg * 0.110, 0.122, -0.100), (sg * 0.128, 0.156, -0.150)], 0.0135, HORN, 6, 6)))
        for k, (y, z) in enumerate(((0.040, 0.030), (0.030, 0.006), (0.026, -0.020))):
            out.append(('stone-horn', heads.horn([(sg * (0.066 + 0.004 * k), y, z), (sg * (0.083 + 0.005 * k), y - 0.010, z - 0.018), (sg * (0.094 + 0.007 * k), y - 0.008, z - 0.044)], 0.0062 + 0.0014 * k, HORN, 2, 5)))
        out.append(('stone-horn', heads.horn([(sg * 0.026, 0.046, 0.172), (sg * 0.0285, 0.034, 0.175), (sg * 0.0275, 0.024, 0.171)], 0.0046, HORN[1:], 1, 5)))      # a fang over the lip
        rows = []
        for k in range(6):
            a = -0.35 + 1.55 * k / 5
            root_ = np.array([sg * 0.072, 0.105 - 0.018 * k, -0.030 - 0.006 * k])
            way = np.array([sg * 0.108 * math.cos(a * 0.5), 0.060 * math.cos(a * 1.5), -0.055])
            rows.append([root_ + way * v for v in np.linspace(0, 1, 5)])
            out.append(('stone-scale-teal', bar([root_ + way * v + [0, 0, 0.003] for v in (0, 0.5, 1.06)], [0.0042, 0.0030, 0.0006], 4, [0.6, 1.0, 2.2], KIN, 'scale')))
            if k < 5:                                                 # the skin between two ribs falls short of their points
                a2 = -0.35 + 1.55 * (k + 0.5) / 5
                r2 = np.array([sg * 0.072, 0.105 - 0.018 * (k + 0.5), -0.034 - 0.006 * k])
                rows.append([r2 + np.array([sg * 0.078 * math.cos(a2 * 0.5), 0.044 * math.cos(a2 * 1.5), -0.052]) * v for v in np.linspace(0, 1, 5)])
        out.append(('stone-membrane', companions.sheet(rows, 0.003, SAIL, lambda u, v: 0.2 + 1.7 * v * (0.55 + 0.45 * abs(math.sin(u * 15.7))))))
    for k in range(6):                                               # the crest, tallest over the crown
        y, z = 0.178 - 0.0042 * k * k, 0.022 - 0.028 * k
        h = 0.040 + 0.010 * math.sin(k * 0.7)
        blade = [[(0, y - 0.012, z + 0.016), (0, y - 0.012, z - 0.012)], [(0, y + h * 0.45, z - 0.004), (0, y + h * 0.40, z - 0.022)], [(0, y + h, z - 0.034), (0, y + h * 0.98, z - 0.036)]]
        out.append(('stone-membrane', companions.sheet(blade, 0.006, SAIL, lambda u, v: 0.3 + 1.6 * u)))
    return out


def kin_tail(p):
    a, b = (np.array(p.rig.bones[q][1]) / p.s for q in ('tail', 'tail2'))
    t0 = a + [0, 0.02, 0.05]
    line = curve([b, b + [0.02, -0.34, -0.16], b + [0.10, -0.66, -0.26], b + [0.30, -0.745, -0.28], b + [0.50, -0.730, -0.16]], 6)
    rad = np.interp(np.linspace(0, 1, len(line)), [0, 0.5, 1], [0.062, 0.042, 0.008])
    back = lambda P: np.clip(1.2 + 0.4 * noise(P, 0.04, 2), 0, 3)      # noqa: E731
    for bone, pts, r, n, size in (('tail', [t0, (t0 + b) / 2 + [0, 0.0, -0.01], b], [0.085, 0.076, 0.062], 44, 0.050), ('tail2', line, rad.tolist(), 96, 0.044)):
        f = path(pts, r)
        g = mould(f, 0.0085, 380 if bone == 'tail' else 640, KIN, 'scale', lambda P: back(P) - 0.5)
        p.rest(bone, 'stone-scale-teal', g)
        ends = np.array(pts)
        way = heads.one(np.gradient(ends, axis=0))
        near_ = lambda P: np.argmin(((np.asarray(P)[:, None] - ends[None]) ** 2).sum(axis=2), axis=1)      # noqa: E731
        size_ = lambda P: 1.16 * size * np.interp(near_(P), range(len(r)), np.asarray(r) / max(r)) + 0.006      # noqa: E731
        p.rest(bone, 'stone-scale-teal', heads.pelt(g, f, int(n * (0.4 + 0.6 * P_.RICH) * 0.72), size_, lambda P: way[near_(P)], back, KIN, 'scale', 4, 0.10, 0.0, 0.86, 0.05))
    pts = [line[i] for i in range(2, len(line) - 2, 3)]
    p.rest('tail2', 'stone-membrane', quills([q + [0, 0.02, -0.02] for q in pts], [(0, 0.35, -1)] * len(pts), 0.085, 0.020, [('#3a1048', '#220a30'), ('#d878a8', '#b05a90')], 'tail'))


OWL = [('#2e2018', '#150f13'), ('#8a6440', '#4c3630'), ('#d8bd94', '#7a6660'), ('#f3ead8', '#a89c9c')]
OWL_SHANK = [('#4a3420', '#2c2220'), ('#a8804c', '#66504a'), ('#d8b47c', '#8e746a')]
OWL_SKIN = (OWL, 'fur', 'stone-fur-brown', 0.72, 2.0)


@fine
def owl():
    """An owl: two dished discs of fine feathers round the eyes, ear tufts, barred feathers lapped from the brow to the breast."""
    e, er = (0.0420, 0.098, 0.0610), 0.0260
    disc = both(ell((0.044, 0.092, 0.036), (0.056, 0.066, 0.040), (0, 24, 10)))
    f = blend(0.05, ell((0, 0.104, -0.020), (0.106, 0.096, 0.094)), ell((0, 0.030, -0.010), (0.090, 0.060, 0.080)), ell((0, -0.026, -0.010), (0.078, 0.040, 0.070)))
    f = blend(0.018, f, disc)
    f = carve(f, both(ell((0.044, 0.096, 0.094), (0.040, 0.044, 0.026), (0, 18, 6))), 0.016)
    f = blend(0.010, f, path([(0, 0.158, 0.060), (0, 0.112, 0.078), (0, 0.084, 0.080)], [0.014, 0.013, 0.012]), both(path([(0.010, 0.128, 0.078), (0.040, 0.150, 0.066), (0.074, 0.166, 0.030)], [0.008, 0.012, 0.010])))
    round_ = lambda P: np.sqrt(((np.abs(P[:, 0]) - 0.045) / 0.052) ** 2 + ((P[:, 1] - 0.094) / 0.062) ** 2)      # noqa: E731

    def tint(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        r = round_(P)
        face = ease(1.05, 0.92, r) * ease(0.02, 0.05, z)
        ring = ease(0.88, 0.98, r) * ease(1.20, 1.08, r) * ease(0.0, 0.04, z)
        bars = 0.75 * np.sin(y * 190 + 3 * noise(P, 0.03, 4)) * (1 - face)
        k = (1.20 + bars) * (1 - face) + face * (2.35 - 0.75 * np.abs(np.sin(np.arctan2(y - 0.094, x - 0.045) * 11)) * ease(0.35, 0.9, r)) - 1.6 * ring
        return k + 1.0 * ease(0.020, 0.010, x) * ease(0.135, 0.120, y) * ease(0.05, 0.07, z)

    def flow(P):                                                     # out from the eye on the discs, down and back elsewhere
        s = np.sign(P[:, 0])
        rays = np.stack([P[:, 0] - s * 0.044, P[:, 1] - 0.096, 0 * s - 0.01], axis=1)
        on = ease(1.10, 0.95, round_(P)) * ease(0.02, 0.05, P[:, 2])
        return heads.one(rays) * on[:, None] + (heads.one(P - np.array([0, 0.13, 0.12])) * [1, 1, 1] + [0, -0.8, -0.3]) * (1 - on)[:, None]
    long = lambda P: 0.0155 + 0.013 * ease(0.09, 0.0, P[:, 1]) * ease(0.95, 1.1, round_(P)) - 0.002 * ease(0.04, 0.07, P[:, 2])      # noqa: E731
    out = heads.creature(OWL, 'stone-fur-brown', f, tint, e, er, (14, 0.0200, 0.0232), None, [], long, flow, None, n=430, seed=7, ear=(), rough=0.002, thick=0.40, jitter=0.07, stand=0.20, wide=1.10, pupil=0.50, out_=4, look=(0, -2), heavy=1.2, bib=(0.082, 0.084, 5, 30), jowl=None, ringed=heads.FIRE, neck=(0.060, 0.070))
    rr = np.random.default_rng(6)
    for sg in (-1, 1):                                               # the tufts that look like ears, and hairs by the bill
        n = 13
        u = np.linspace(0, 1, n)
        roots = np.stack([sg * (0.034 + 0.046 * u), 0.158 + 0.012 * np.sin(u * 3), 0.040 - 0.030 * u], 1)
        ways = np.stack([sg * (0.32 + 0.25 * u), np.ones(n), -0.30 - 0.1 * u], 1) + rr.normal(size=(n, 3)) * 0.06
        out.append(('stone-fur-brown', heads.blades(roots, ways, np.tile([0, 0.2, 1.0], (n, 1)), 0.050 + 0.046 * np.sin(0.4 + u * 2.4), 0.0125, 0.0040, 0.9 + rr.uniform(-0.5, 0.5, n), OWL, 'fur', bend=np.array([sg * 0.06, 0, -0.16]))))
        n = 7
        roots = np.stack([sg * rr.uniform(0.006, 0.015, n), np.linspace(0.108, 0.070, n), np.full(n, 0.086)], 1)
        out.append(('stone-fur-brown', heads.blades(roots, np.stack([np.full(n, sg * 0.55), np.linspace(0.3, -0.9, n), np.full(n, 0.55)], 1), np.tile([sg * 0.4, 0.3, 1.0], (n, 1)), 0.026, 0.0042, 0.0014, 2.5, OWL, 'fur')))
    beak = path(curve([(0, 0.100, 0.082), (0, 0.090, 0.104), (0, 0.068, 0.113), (0, 0.046, 0.104)], 4), along([0.0125, 0.0135, 0.0098, 0.0016], 13), ((1, 0, 0), 0.82))
    holes = both(ell((0.0072, 0.0915, 0.1065), (0.0018, 0.0026, 0.0032)))
    out.append(('stone-beak', mould(carve(beak, holes, 0.001), 0.0020, 420, [('#1c1410', '#0c080c'), ('#6a5030', '#3e3030'), ('#d8a850', '#a4804c')], 'wet', lambda P: np.clip(0.4 + 1.5 * ease(0.050, 0.096, P[:, 1]) - 1.8 * np.clip(1 - holes.d(P) / 0.0016, 0, 1), 0, 2))))
    return out


CROW = [('#0b0c12', '#07080f'), ('#23273a', '#1a2038'), ('#4a5c88', '#465890'), ('#7c8cc0', '#7484c4')]
CROW_SHANK = [('#0e0d10', '#08080e'), ('#33323a', '#262838'), ('#5e5c66', '#4c4e66')]
CROW_SKIN = (CROW, 'fur', 'stone-fur-black', 0.7, 0.8)


@fine
def crow():
    """A crow: black feathers with the sky's blue on their edges, a shaggy throat, bristles over the root of a heavy bill."""
    e, er = (0.0430, 0.116, 0.0580), 0.0210
    f = blend(0.05, ell((0, 0.110, -0.014), (0.078, 0.078, 0.090)), ell((0, 0.040, -0.008), (0.070, 0.062, 0.072)), ell((0, 0.094, 0.050), (0.042, 0.040, 0.044)))
    f = blend(0.010, f, both(path([(0.022, 0.136, 0.066), (0.052, 0.140, 0.044), (0.070, 0.126, 0.010)], [0.008, 0.0115, 0.008])))
    tint = lambda P: 0.92 + 0.65 * noise(P, 0.016, 2) + 0.6 * ease(0.10, 0.18, P[:, 1])      # noqa: E731
    long = lambda P: 0.0130 + 0.017 * ease(0.09, 0.02, P[:, 1]) + 0.004 * ease(0.02, -0.05, P[:, 2])      # noqa: E731
    out = heads.creature(CROW, 'stone-fur-black', f, tint, e, er, (26, 0.0132, 0.0168), None, [], long, heads.swept((0, 0.10, 0.12), 0.9), None, n=430, seed=3, ear=(), rough=0.002, thick=0.46, jitter=0.07, stand=0.22, wide=0.96, pupil=0.44, out_=13, lash=1.1, bib=(0.066, 0.062, 3, 24), jowl=None, ringed=[('#070505', '#040307'), ('#1c1008', '#180e0a'), ('#6a4a1c', '#7a5220'), ('#c89030', '#e0a838'), ('#3c3a44', '#2c2a38'), ('#5a5866', '#444258')])
    bill = [('#0c0c10', '#0a0a10'), ('#2c2c34', '#2e2e3e'), ('#6a6a74', '#80809a')]
    top = path(curve([(0, 0.112, 0.066), (0, 0.112, 0.130), (0, 0.098, 0.192), (0, 0.066, 0.230)], 5), along([0.0370, 0.0300, 0.0185, 0.0024], 16), ((1, 0, 0), 0.70))
    keel = path(curve([(0, 0.142, 0.080), (0, 0.136, 0.135), (0, 0.112, 0.196), (0, 0.072, 0.231)], 4), along([0.0050, 0.0050, 0.0040, 0.0012], 13))
    holes = both(path([(0.020, 0.120, 0.106), (0.0195, 0.117, 0.122)], [0.0026, 0.0018]))
    low = path(curve([(0, 0.080, 0.062), (0, 0.077, 0.130), (0, 0.071, 0.196)], 5), along([0.0250, 0.0170, 0.0034], 11), ((1, 0, 0), 0.75))
    out.append(('stone-beak', mould(carve(blend(0.006, top, keel), holes, 0.0015), 0.0028, 760, bill, 'wet', lambda P: np.clip(0.8 + 0.9 * ease(0.09, 0.135, P[:, 1]) + 0.35 * noise(P * np.array([1, 1, 0.3], dtype=F32), 0.010, 3) - 1.0 * ease(0.092, 0.084, P[:, 1]) - 1.8 * np.clip(1 - holes.d(P) / 0.002, 0, 1), 0, 2))))
    out.append(('stone-beak', mould(low, 0.0032, 300, bill, 'wet', lambda P: np.clip(0.45 + 0.35 * noise(P * np.array([1, 1, 0.3], dtype=F32), 0.012, 3), 0, 2))))
    rr = np.random.default_rng(8)
    n = 26
    a = np.linspace(-1.9, 1.9, n)                                     # bristles over the bill's root
    roots = np.stack([0.031 * np.sin(a), 0.112 + 0.030 * np.cos(a), np.full(n, 0.078)], 1)
    out.append(('stone-fur-black', heads.blades(roots, np.stack([0.10 * np.sin(a), 0.05 * np.cos(a) - 0.05, np.ones(n)], 1) + rr.normal(size=(n, 3)) * 0.08, np.stack([np.sin(a), np.cos(a), np.full(n, 0.2)], 1), rr.uniform(0.026, 0.050, n), 0.0060, 0.0022, 0.7 + rr.uniform(-0.5, 0.4, n), CROW, 'fur', bend=np.array([0, -0.06, 0]))))
    n = 22
    t, a = rr.uniform(0.2, 1.1, n), rr.uniform(-1.3, 1.3, n)          # and the crown's, half raised
    roots = np.stack([0.050 * np.sin(a) * t, 0.184 - 0.022 * t * t, -0.020 - 0.060 * t * np.cos(a)], 1)
    out.append(('stone-fur-black', heads.blades(roots, np.stack([roots[:, 0] * 4, np.full(n, 0.42), -np.ones(n)], 1), np.tile([0, 1.0, 0.4], (n, 1)), rr.uniform(0.036, 0.064, n), 0.0115, 0.0036, 1.1 + rr.uniform(-0.4, 0.5, n), CROW, 'fur')))
    return out


def fan_tail(p):
    a = np.array(p.rig.bones['tail'][1]) / p.s
    rows = [[a + np.array([0.02 * u, 0.02, -0.04]) + (np.array([0.115 * u, -0.40 + 0.05 * abs(u) - 0.030 * (k % 2), -0.27]) * v) for v in np.linspace(0, 1, 5)] for k, u in enumerate(np.linspace(-1, 1, 11))]
    p.rest('tail', 'stone-fur-black', companions.sheet(rows, 0.010, CROW, lambda u, v: 0.4 + 0.9 * abs(math.sin(u * 15.7)) * v))


HOG = [('#3a271a', '#1c1216'), ('#b08a62', '#604840'), ('#ecd8b8', '#947e78'), ('#f8ecd8', '#b8a6a2')]
HOG_SKIN = (HOG, 'fur', 'stone-fur-tan', 0.30, 1.2)
SPINE = [('#4a3828', '#2a1e22'), ('#d8c49c', '#8a7670'), ('#2c1e14', '#1a1014'), ('#f4e8cc', '#c0b0ac')]      # banded, as a hedgehog's are


@fine
def hedgehog():
    """A hedgehog: a pointed snout, a pale mask, a cap of banded spines from the brow to the nape."""
    e, er = (0.0430, 0.094, 0.0560), 0.0180
    f = blend(0.04, ell((0, 0.098, -0.014), (0.084, 0.076, 0.084)), path([(0, 0.084, 0.038), (0, 0.070, 0.092), (0, 0.073, 0.134)], [0.050, 0.0265, 0.0135]), both(ell((0.046, 0.056, 0.020), (0.036, 0.032, 0.038))))
    f = blend(0.008, f, ell((0, 0.0355, 0.076), (0.0165, 0.0095, 0.0200)), both(ell((0.0095, 0.058, 0.108), (0.0125, 0.0105, 0.0170))), both(path([(0.014, 0.112, 0.070), (0.038, 0.120, 0.062), (0.060, 0.108, 0.040)], [0.005, 0.0085, 0.005])))

    def tint(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        k = 1.25 + 0.25 * noise(P, 0.016, 2) + 1.2 * ease(0.066, 0.046, y) - 0.95 * ease(0.080, 0.120, z) * ease(0.058, 0.070, y) + 1.0 * ease(0.022, 0.004, np.abs(y - 0.120)) * ease(0.02, 0.05, z)
        return k - 0.9 * np.clip(1.3 - np.linalg.norm(np.stack([(x - 0.032) / 0.014, (y - 0.084) / 0.014], 1), axis=1), 0, 1) * ease(0.04, 0.06, z) - 0.5 * ease(0.022, -0.010, y)
    long = lambda P: (0.0110 + 0.016 * ease(0.09, 0.03, P[:, 1]) * ease(0.085, 0.045, P[:, 2])) * ease(0.108, 0.074, P[:, 2]) * np.maximum(ease(0.140, 0.125, P[:, 1]), 0.0) * ease(-0.05, -0.02, P[:, 2])      # noqa: E731
    out = heads.creature(HOG, 'stone-fur-tan', f, tint, e, er, (28, 0.0132, 0.0166), 'black', [((sg * 0.070, 0.132, 0.004), 0.046, 0.050, 0.012, (-4, sg * 28, -sg * 40), True) for sg in (-1, 1)], long, heads.swept((0, 0.066, 0.12)), [(0, 0.0450, 0.1200), (0.0085, 0.0415, 0.1140), (0.0190, 0.0425, 0.0960), (0.0290, 0.0480, 0.0760)], ((0, 0.0765, 0.1440), 0.0122, 0.0098, 0.0092, heads.NOSE, -6), n=250, seed=4, ear=(1.6, 2.4, 0.7), hollow=0.8, wide=1.1, pupil=0.6, out_=14, lash=0.3, philtrum=(0, 0.064, 0.146), jowl=(0.024, 0.5), bib=(0.066, 0.046, 3, 24))
    out.append(heads.whiskers((0.016, 0.056, 0.114), 0.050, 3, f=f))
    roots, ways = [], []
    n = 210
    for k in range(n):                                               # from the brow back over the crown to the nape
        u = (k + 0.5) / n
        up, a = 1 - 1.25 * u, k * 2.39996
        q = np.array([math.sin(a) * math.sqrt(max(0, 1 - up * up)), up, math.cos(a) * math.sqrt(max(0, 1 - up * up))])
        if q[2] > 0.42 - 0.35 * abs(q[0]) or q[1] < -0.25 and q[2] > -0.35:
            continue
        roots.append(np.array([0, 0.100, -0.018]) + q * [0.080, 0.076, 0.080])
        ways.append(q + [0.10 * math.sin(k * 1.7), 0.22 + 0.10 * math.cos(k * 2.3), -0.75])
    out.append(('stone-fur-brown', quills(roots, ways, 0.080, 0.0054, SPINE, 'hog')))
    return out


def spiny_back(p):
    """Its spines come through behind, over its clothes."""
    roots, ways = [], []
    for j in range(9):
        y = 1.45 - 0.060 * j
        for k in range(6):
            a = (k - 2.5 + 0.5 * (j % 2)) / 3.0 * 1.25
            roots.append(np.array([0.150 * p.b * math.sin(a), y, -0.128 * p.b * math.cos(a) - 0.010 - 0.020 * math.sin(math.pi * j / 8)]))
            ways.append((0.9 * math.sin(a), -0.95, -math.cos(a)))
    W = P_.turns(p.rig, p.pose)['chest'] @ np.diag([p.s, p.s, p.s, 1.0])
    p.hang('chest', 'stone-fur-brown', quills(roots, ways, 0.088, 0.0165, SPINE, 'back').xf(W))


FROG = [('#1f3a1c', '#0c1c18'), ('#5c8c38', '#245038'), ('#9cbc58', '#4c7c54'), ('#efe6b4', '#9c9c80')]
FROG_SKIN = (FROG, 'scale', 'stone-fur-green', 1.35, 2.4)


@fine
def frog():
    """Its mouth open, crying the news: lips, a pale throat in folds, a ridge from each eye back, skin spotted and beaded on top."""
    e, er = (0.0560, 0.150, 0.0330), 0.0260
    f = blend(0.05, ell((0, 0.086, -0.006), (0.104, 0.060, 0.092)), ell((0, 0.070, 0.050), (0.086, 0.040, 0.066)))
    f = blend(0.014, f, both(ell((0.054, 0.142, 0.020), (0.034, 0.032, 0.034))), both(ell((0.0165, 0.098, 0.106), (0.0095, 0.0085, 0.0085))), both(path([(0.080, 0.132, 0.006), (0.098, 0.106, -0.030), (0.088, 0.076, -0.068)], [0.007, 0.0085, 0.006])))
    jaw = blend(0.03, ell((0, 0.012, 0.026), (0.082, 0.024, 0.066), (16, 0, 0)), ell((0, 0.000, -0.010), (0.080, 0.050, 0.064)))
    mouth = blend(0.01, ell((0, 0.036, 0.075), (0.070, 0.017, 0.055), (8, 0, 0)))
    f = lids(f, e, er, 26, 0.0165, 0.0235)
    f = blend(0.016, f, jaw)
    lip = both(path(curve([(0, 0.0545, 0.112), (0.036, 0.0530, 0.100), (0.066, 0.0480, 0.066), (0.077, 0.0400, 0.034)], 4), [0.0052] * 13))
    under = both(path(curve([(0, 0.0160, 0.090), (0.032, 0.0170, 0.080), (0.060, 0.0230, 0.054), (0.076, 0.0350, 0.032)], 4), [0.0056] * 13))
    f = carve(blend(0.006, f, lip, under), mouth, 0.004)
    f = carve(f, both(ell((0.0155, 0.1010, 0.1150), (0.0030, 0.0024, 0.0050), (0, 0, 30))), 0.002)
    neck = path([(0, -0.10, -0.034), (0, 0.02, -0.020)], [0.062, 0.070])
    f = blend(0.03, f, within(neck, slab((-1, -0.05, -1), (1, 1, 1))))
    warts = lambda P: 0.0030 * np.clip(noise(P, 0.010, 5) - 0.20, 0, 1) * ease(0.07, 0.11, P[:, 1]) - 0.0020 * np.abs(np.sin(P[:, 1] * 260)) * ease(0.012, -0.005, P[:, 1]) * ease(-0.02, 0.02, P[:, 2])      # noqa: E731
    f = f.shifted(lambda P: -warts(P))

    def paint(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        spots = np.clip(noise(P, 0.026, 8) * 3.0 - 0.9, 0, 1) * ease(0.062, 0.085, y)
        k = 1.45 + 0.40 * noise(P, 0.014, 2) * ease(0.03, 0.07, y) + 90 * np.maximum(warts(P), 0) - 1.2 * spots + 1.0 * ease(0.056, 0.016, y)
        band = np.clip(1.3 - np.abs(y - 0.118 + 0.55 * np.maximum(0.02 - z, 0)) / 0.011, 0, 1) * ease(0.076, 0.088, x) * ease(0.03, 0.0, z)
        inside = np.clip(1 - np.abs(mouth.d(P)) / 0.0035, 0, 1) * ease(0.0, 0.03, z)
        return np.clip((k - 1.2 * band) * (1 - 0.95 * inside), 0, 3)
    near = both(ell(e, er * 1.5))
    out = [('stone-fur-green', mould(f, 0.0034, 7600, FROG, 'scale', paint, eps=0.0036, dear=lambda P: np.max([np.clip(1 - near.d(P) / 0.012, 0, 1) * 0.9, 0.75 * ease(0.0, 0.05, P[:, 2]), 0.4 * ease(0.08, 0.10, P[:, 1])], axis=0)))]
    out += [('stone-fur-green', r) for r in heads.rims(e, er, 26, 0.0165, 0.0235, FROG, paint, 'scale', heavy=1.1)]
    ring = [('#070505', '#040307'), ('#2a1a08', '#1c1208'), ('#9a5c14', '#8a5418'), ('#f0b83c', '#e0a838'), ('#5c5a28', '#3c4428'), ('#8c8a48', '#5c6440')]
    for sg in (-1, 1):
        g = eye((sg * e[0], e[1], e[2]), er, 'amber', (sg * 14, 2), 1.05, 0.42, 1.45)[1]
        out.append(('stone-eye', Skin(g.V, g.L.reshape(-1, 3), g.N, g.K, ring, 'eye')))
    tongue = within(blend(0.01, ell((0, 0.026, 0.066), (0.040, 0.009, 0.052), (12, 0, 0))), slab((-1, -1, 0.0), (1, 1, 1))).shifted(lambda P: 0.003 * np.exp(-(P[:, 0] / 0.004) ** 2))
    out.append(('stone-skin', mould(tongue, 0.0036, 300, [('#32090e', '#1a060c'), ('#9c444a', '#5e2632'), ('#c87a74', '#8a4a54')], 'wet', lambda P: np.clip(1.8 * ease(0.03, 0.13, P[:, 2]) + 0.3 * noise(P, 0.006, 2), 0, 2))))
    return out



# -- what they wear and carry

def veil(p, cloth, size=1.0, tris=0):
    """A mantle drawn over the head, open round the face, lying on the shoulders."""
    wear.veil(p, cloth, about_head(p, size))


def helmet(p, size=1.0, plume='red', metal=STEEL, horned=False):
    wear.casque(p, about_head(p, size), metal, plume, horned)


def cuirass(p, trunk, metal=STEEL):
    """Hoops of plate about the body, and over the shoulders."""
    wear.plates(p, trunk, metal)


def shield(at, yaw, tall, wide, ramp, boss, seed, moon=False):
    """A curved shield standing on its foot, face to +z: [(material, Skin)] in the figure's own frame."""
    rows = [[np.array([wide * u, y, 0.13 * (1 - (2 * abs(u)) ** 2)]) for y in np.linspace(0.0, tall, 9)] for u in np.linspace(-0.5, 0.5, 13)]
    face = companions.sheet(rows, 0.018, ramp, lambda u, v: 1.0 + 0.25 * math.sin(9 * u + 7 * v))
    z = lambda x: 0.13 * (1 - (2 * abs(x) / wide) ** 2) + 0.012
    line = lambda pts, r: path([(x, y, z(x)) for x, y in pts], r)
    trim = [line([(sx * wide / 2, 0.0), (sx * wide / 2, tall)], 0.0125) for sx in (-1, 1)] + [path(curve([(x, y, z(x) - 0.012) for x in np.linspace(-wide / 2, wide / 2, 7)], 2), 0.0125) for y in (0.0, tall)]
    if moon:
        trim += [path(curve([(0.115 * math.sin(a) + 0.0, tall * 0.5 + 0.115 * math.cos(a), z(0.10)) for a in np.linspace(0.9, 5.4, 9)], 3), along([0.004, 0.016, 0.026, 0.016, 0.004], 25))]
    else:
        trim += [line([(sx * 0.07, tall * 0.5 + sy * 0.10), (sx * 0.16, tall * 0.5 + sy * 0.24), (sx * 0.11, tall * 0.5 + sy * 0.27), (sx * 0.20, tall * 0.5 + sy * 0.42)], 0.0095) for sx in (-1, 1) for sy in (-1, 1)] + [line([(0, tall * 0.5 + sy * 0.12), (0, tall * 0.5 + sy * 0.45)], 0.0085) for sy in (-1, 1)]
    M = place(*at, yaw)
    metal = blend(0.0, *trim, ell((0, tall * 0.5, z(0)), (0.075, 0.075, 0.062)))
    return [('stone-cloth-red', face.xf(M)), ('stone-bronze', mould(metal, 0.0062, 1000, boss, 'metal', lambda P: np.clip(0.7 + 0.5 * noise(P, 0.04, seed), 0, 1)).xf(M))]


def bar(p, side, a, b, r, ramp=WOOD, finish='wood', material='stone-timber', tint=0.7, seg=8):
    """A straight thing from a to b in the pose's own frame, in a hand."""
    p.hang('hand.' + side, material, shell(tube([a, b], r, seg), ramp, finish, tint))


def spear(p, x, z, long, side='R', axe=False):
    bar(p, side, (x, 0.02 - p.lift, z), (x, long - 0.30, z), 0.0145)
    if axe:
        head = join(prism([(-0.012, 0), (0.012, 0), (0.012, 0.44), (0, 0.56), (-0.012, 0.44)], -0.012, 0.012, 'z', 0.003), prism([(0.0, 0.05), (0.10, -0.03), (0.185, 0.02), (0.215, 0.14), (0.185, 0.26), (0.10, 0.27), (0.0, 0.19)], -0.007, 0.007, 'z', 0.004), prism([(0.0, 0.09), (-0.13, 0.12), (0.0, 0.16)], -0.009, 0.009, 'z', 0.004))
    else:
        head = join(lathe([(0, 0), (0.021, 0), (0.017, 0.10), (0.012, 0.13), (0, 0.13)], 8), prism([(-0.006, 0.10), (0.006, 0.10), (0.030, 0.19), (0.021, 0.27), (0, 0.38), (-0.021, 0.27), (-0.030, 0.19)], -0.006, 0.006, 'z', 0.004))
    p.hang('hand.' + side, 'stone-iron', shell(head, STEEL, 'metal', 1.4).xf(place(x, long - 0.36, z, 20)))


@fine
def child(p, at, way, cloth, mouse=False):
    """Asleep in its bands, in the crook of an arm. at: its middle; way: from its feet to its head."""
    way = np.array(way, dtype=float) / np.linalg.norm(way)
    face = np.array([0.0, 0.62, 0.78])
    face = face - way * (face @ way)
    face /= np.linalg.norm(face)
    M = np.eye(4)
    M[:3, 1], M[:3, 2], M[:3, 0], M[:3, 3] = way, face, np.cross(way, face), at
    body = blend(0.03, path([(0, -0.215, 0.0), (0, -0.05, 0.0), (0, 0.10, 0.0)], [0.046, 0.074, 0.076]), ell((0, 0.185, -0.012), (0.080, 0.090, 0.082)))
    wraps = lambda P: 0.0048 * np.sin((P[:, 1] + 0.42 * np.abs(P[:, 0])) * 118) * ease(0.13, 0.09, P[:, 1])
    hood = carve(body.shifted(wraps), ell((0, 0.182, 0.082), (0.060, 0.068, 0.066)), 0.010)
    p.hang('chest', P_.mat(cloth), mould(hood, 0.0056, 1500, CLOTH[cloth], 'weave', lambda P: np.clip(0.75 + 0.35 * np.sin((P[:, 1] + 0.42 * np.abs(P[:, 0])) * 118) * ease(0.13, 0.09, P[:, 1]), 0, 1)).xf(M))
    if mouse:
        f = blend(0.02, ell((0, 0.180, 0.006), (0.055, 0.056, 0.052)), path([(0, 0.168, 0.040), (0, 0.160, 0.076)], [0.026, 0.0085]))
        for sg in (-1, 1):
            f = blend(0.004, f, ell((sg * 0.027, 0.211, 0.056), (0.0145, 0.0160, 0.0060), (-24, sg * 10, -sg * 16)))
        shut = both(path(curve([(0.014, 0.186, 0.054), (0.026, 0.180, 0.053), (0.038, 0.186, 0.044)], 4), 0.0020))
        f = carve(f, shut, 0.002)
        p.hang('chest', 'stone-fur-grey', mould(f, 0.0030, 1700, heads.fur('mouse'), 'fur', lambda P: np.clip(1.45 + 0.6 * ease(0.170, 0.150, P[:, 1]) - 0.9 * np.clip(1 - np.maximum(shut.d(P), 0) / 0.0028, 0, 1), 0, 2), dear=lambda P: np.clip(1 - shut.d(P) / 0.012, 0, 1)).xf(M))
        p.hang('chest', 'stone-skin', mould(ell((0, 0.163, 0.0855), (0.0058, 0.0048, 0.0045)), 0.0014, 60, heads.PINK, 'wet', lambda P: np.full(len(P), 0.8)).xf(M))
        return
    f = blend(0.02, ell((0, 0.186, 0.004), (0.055, 0.060, 0.056)), both(ell((0.024, 0.160, 0.030), (0.022, 0.020, 0.024))), ell((0, 0.142, 0.036), (0.014, 0.012, 0.014)))
    f = blend(0.006, f, ell((0, 0.172, 0.059), (0.0105, 0.0095, 0.0110)), ell((0, 0.156, 0.054), (0.0140, 0.0075, 0.0090)))
    shut = both(path(curve([(0.011, 0.1840, 0.060), (0.021, 0.1800, 0.0595), (0.031, 0.1840, 0.0530)], 4), 0.0016))
    f = carve(blend(0.006, f, both(ell((0.021, 0.187, 0.050), (0.012, 0.008, 0.010)))), shut, 0.002)
    lips = path([(-0.008, 0.156, 0.0605), (0.008, 0.156, 0.0605)], 0.0030)
    p.hang('chest', 'stone-skin', mould(f, 0.0026, 2100, heads.SKINS['a'], 'skin', lambda P: np.clip(1.12 + 0.35 * np.clip(1 - np.linalg.norm((np.abs(P) - np.array([0.030, 0.162, 0.045], dtype=F32)), axis=1) / 0.022, 0, 1) + 0.3 * np.clip(1 - np.maximum(lips.d(P), 0) / 0.004, 0, 1) - 0.8 * np.clip(1 - np.maximum(shut.d(P), 0) / 0.0030, 0, 1), 0, 2), dear=lambda P: np.clip(1 - shut.d(P) / 0.012, 0, 1)).xf(M))


def straw_hat(p, size=1.0, tilt=-8):
    wear.straw(p, about_head(p, size) @ place(0, 0.158, -0.012) @ tkit.rot('x', tilt), band='green')


def satchel(p, side=-1):
    wear.bag(p, side)


def letters(p, side, at, n=3, seed=0):
    """Sealed rolls in a fist, standing out of it."""
    rolls = []
    for k in range(n):
        rolls.append(turn(turn(lathe([(0, -0.10), (0.0135, -0.10), (0.0135, 0.15), (0, 0.15)], 9), 'x', 90 + 13 * (k - (n - 1) / 2)), 'y', 9 * (k - (n - 1) / 2)))
        tkit.move(rolls[-1], 0.012 * (k - (n - 1) / 2), 0.010 * (k % 2), 0)
    held(p, side, 'stone-cloth-cream', join(*rolls), CREAM, 'plain', 0.95, at=at)
    held(p, side, 'stone-cloth-red', join(*[turn(turn(lathe([(0.0138, 0.055), (0.0165, 0.064), (0.0138, 0.073)], 9), 'x', 90 + 13 * (k - (n - 1) / 2)), 'y', 9 * (k - (n - 1) / 2)) for k in range(n)]), CLOTH['red'], 'plain', 0.9, at=at)


def bird(p, bone, at, yaw, dark=False, size=1.0):
    """A dove on somebody's hand."""
    e, q, b = ell, path, blend
    f = b(0.03, b(0.05, e((0, 0.105, 0), (0.062, 0.066, 0.115), (-18, 0, 0)), e((0, 0.125, 0.062), (0.052, 0.058, 0.052))), q([(0, 0.150, 0.070), (0, 0.205, 0.090)], [0.040, 0.027]), e((0, 0.225, 0.100), (0.029, 0.029, 0.034)))
    f = b(0.012, b(0.03, f, q([(0, 0.085, -0.080), (0, 0.055, -0.195)], [0.040, 0.050], ((0, 1, 0.3), 0.20))), both(e((0.054, 0.112, -0.030), (0.017, 0.048, 0.118), (-20, 6, 0))))
    f = f.shifted(lambda P: heads.tufts(P, 0.0032, 0.012, 3, (0, -0.3, -1)))
    ramp = [('#7a7880', '#262432'), ('#c8c4c0', '#5a5668'), ('#f4f0e6', '#918a9a')] if not dark else [('#3a3c48', '#1c1c2a'), ('#7a7c8c', '#4a4a60'), ('#b0b4c4', '#7c7c98')]
    M = place(*at, yaw, size)
    grey = lambda P: 1.0 * ease(0.195, 0.225, P[:, 1]) + 0.75 * ease(0.09, 0.06, P[:, 1]) + 0.5 * ease(0.045, 0.06, np.abs(P[:, 0]))      # noqa: E731  a grey hood, grey wings, a shaded belly
    coat = lambda P: np.clip(1.75 + 0.3 * noise(P, 0.02, 2) - grey(P), 0, 2)      # noqa: E731
    g = mould(f, 0.0055, 1850, ramp, 'fur', coat)
    p.hang(bone, 'stone-fur-white', g.xf(M))
    back = lambda P: np.tile([0.0, -0.22, -1.0], (len(P), 1))          # noqa: E731
    p.hang(bone, 'stone-fur-white', heads.pelt(g, f, 26, lambda P: 0.027 * (P[:, 1] < 0.15) + 0.001, back, coat, ramp, 'fur', 5, 0.10, 0.0, 0.62, 0.05).xf(M))
    P, N = heads.seat(f, [(sg * (0.030 + 0.020 * math.sin(a)), 0.160 + 0.022 * k, 0.082 + 0.004 * k + 0.022 * math.cos(a)) for k in range(3) for a in np.linspace(-0.6, 2.2, 4) for sg in (-1, 1)], 0.0012)
    p.hang(bone, 'stone-fur-green', heads.blades(P, np.tile([0, -1.0, -0.5], (len(P), 1)), N, 0.024, 0.0155, 0.0034, 1.0 + 0.9 * np.sin(np.arange(len(P)) * 1.3), [('#26403c', '#14282a'), ('#4a8070', '#2c6458'), ('#8a6aa0', '#6a4888')], 'hair').xf(M))      # the sheen on its neck
    for sg in (-1, 1):                                               # the wing: coverts in three rows, two dark bars, the long feathers shut over the tail
        rows = [(np.array([sg * 0.066, 0.150 - 0.013 * j - 0.010 * i, 0.034 - 0.034 * i]), 0.044, 0.019, (1.5, 0.25, 1.35, 0.15)[i] - 0.10 * (j % 2)) for i in range(4) for j in range(5 - (i > 1))]
        rows += [(np.array([sg * 0.058, 0.112 - 0.009 * j, -0.088 + 0.006 * j]), 0.100 - 0.010 * j, 0.014, 0.75 - 0.25 * (j % 2)) for j in range(5)]
        P, N = heads.seat(f, [q[0] for q in rows], 0.0004)
        p.hang(bone, 'stone-fur-white', heads.blades(P, np.tile([-0.10 * sg, -0.30, -1.0], (len(P), 1)) + 0.10 * N, N, [q[1] for q in rows], [q[2] for q in rows], 0.0030, [q[3] for q in rows], ramp, 'fur').xf(M))
    u = np.linspace(-1, 1, 9)
    fan = np.stack([0.030 * u, np.full(9, 0.062) - 0.006 * u * u, np.full(9, -0.130)], 1)
    p.hang(bone, 'stone-fur-white', heads.blades(fan, np.stack([0.34 * u, np.full(9, -0.20), -np.ones(9)], 1), np.tile([0, 1.0, 0.0], (9, 1)), 0.098, 0.024, 0.004, 1.1 - 0.5 * np.abs(u), ramp, 'fur').xf(M))
    bill = b(0.0, q([(0, 0.220, 0.128), (0, 0.211, 0.153)], [0.009, 0.003]), both(q([(0.022, 0.05, 0.012), (0.024, 0.004, 0.018), (0.026, 0.004, 0.044)], [0.007, 0.006, 0.005])))
    p.hang(bone, 'stone-beak', mould(bill, 0.0038, 200, [('#8a4a3a', '#7a4a50'), ('#d88a70', '#b88088')], 'plain', lambda P: np.full(len(P), 0.8)).xf(M))
    for sg in (-1, 1):                                               # a bare ring round the eye
        a_ = np.linspace(0, 2 * math.pi, 9)
        p.hang(bone, 'stone-beak', heads.horn([(sg * (0.0288 - 0.002 * abs(math.cos(t))), 0.231 + 0.0072 * math.sin(t), 0.112 + 0.0068 * math.cos(t)) for t in a_], 0.0014, [('#8a4a3a', '#5a343a'), ('#d88a70', '#a06a68')], 3, 3, tip=0.0014).xf(M))
    p.hang(bone, 'stone-eye', shell(join(*[tkit.ball(0.0056, (sg * 0.0275, 0.231, 0.112), 1) for sg in (-1, 1)]), [('#140c0a', '#0c0810')], 'eye').xf(M))


# -- the poses each pair shares

def at_ease(p, out=11):
    p.pose.update({'foot.L': (0, out, 0), 'foot.R': (0, -out, 0), 'thigh.L': (-2, 0, 3), 'thigh.R': (2, 0, -3)})


def watch(p, off=0.0):
    """His weight on one leg and on the spear, the other foot out; the left hand on the shield's rim. He looks up the street, and now and then toward the gate. off: how much farther before him the shield stands."""
    s = p.s
    p.pose.update({'pelvis': (0, 0, -4), 'spine': (4, 0, 7), 'chest': (3, 0, 3), 'thigh.R': (2, 0, 2), 'foot.R': (-2, -12, 2), 'thigh.L': (-15, 0, 12), 'shin.L': (15, 0, -4), 'foot.L': (0, 20, -4), 'head': (3, -30, -5)})
    p.act['head'] = (-2, 34, -3)
    rests(p, 'R', (-0.375 * s, 1.27 * s, 0.215 * s), (-GRIP[0], GRIP[1], GRIP[2]), [((0, 0, 1), (0, 1, 0), 1.2), ((0, -1, 0), (0.15, -0.05, 1), 0.4)], elbow=(-0.37 * s, 1.14 * s, -0.08 * s))
    rests(p, 'L', (0.42 * s, 1.062 * s, 0.17 * s + 0.120 + off), (-0.022, -0.088, 0.0), [((-1, 0, 0), (-0.15, -1, 0.1), 0.9), ((0, -1, 0), (0.1, -0.35, 1), 0.7)], elbow=(0.42 * s, 1.16 * s, -0.06 * s))


def guard_day():
    p = Person('guard-d', h=1.80, bulk=1.08)
    watch(p)
    P_.person(p, ('human', dict(skin='b', hair='black', cut='none', beard='stubble', years=34, nose=1.15, jaw=1.08, brow=1.1, smile=0.2)), {'L': 'relax', 'R': 'grip'}, 'tunic', 'red', girth=1.12, sash='leather', hem=0.56)
    mantle(p, 'red')
    cuirass(p, P_.body(p))
    helmet(p)
    s = p.s
    spear(p, -0.375 * s, 0.215 * s, 2.25)
    for m, g in shield((0.42 * s, 0.0, 0.17 * s), 6, 1.035 * s, 0.62, [CLOTH['red'][0], CLOTH['red'][1], ('#c04a34', '#a04050')], GOLD, 3):
        p.hang('pelvis', m, g)
    return p


def guard_night():
    p = Person('guard-n', h=1.84, bulk=1.14)
    watch(p, 0.060)
    trunk = folk(p, KIN_SKIN, kin(), {'L': 'relax', 'R': 'grip'}, 'tunic', 'violet', girth=1.18, cape='violet', head_size=1.16, hem=0.56)
    cuirass(p, trunk, [('#2a2420', '#241c30'), ('#8a6a3a', '#7a5a78'), ('#e8c880', '#d0b0c8')])
    kin_tail(p)
    s = p.s
    spear(p, -0.375 * s, 0.215 * s, 2.35, axe=True)
    for m, g in shield((0.42 * s, 0.0, 0.17 * s + 0.060), 6, 1.035 * s, 0.62, [CLOTH['violet'][0], CLOTH['violet'][1], ('#8a5ac8', '#9a68e0')], GOLD, 3, moon=True):
        p.hang('pelvis', m, g)
    return p


COIN = {'toll-d': (-0.100, -0.106, 0.029), 'toll-n': (-0.083, -0.100, 0.023)}      # between the tips of thumb and finger, in a left hand that pinches


def sums(p):
    """At the toll's table: the pen waits over the page while the left hand takes a coin from the dish and sets it on a pile."""
    seated(p, ((9, 6), (-9, -6)), (14, 0, 0))
    p.pose.update({'chest': (9, 0, 0), 'head': (8, 14, 0)})
    p.act['head'] = (9, 4, 0)
    aim = [((0, -1, 0), (0.22, -0.58, 0.78), 0.8), ((1, 0, 0), (0.75, -0.6, 0.0), 0.5)]      # from over the table's edge, the wrist up: the sleeve and the heel of the hand are clear of the top
    rests(p, 'R', (-0.095, 0.880, 0.570), (-PINCH[0], PINCH[1], PINCH[2]), aim, elbow=(-0.27, 0.945, 0.32))
    aim = [((0, -1, 0), (0.05, -0.62, 0.78), 0.8), ((-1, 0, 0), (-0.75, -0.6, 0.0), 0.4)]
    both_ends(p, 'L', (((0.385, 0.914, 0.625), COIN[p.rig.name], aim), {}), (((0.282, 0.890, 0.665), COIN[p.rig.name], aim), {}))


def piles(p):
    """What he has counted, and the coin that is next. The piles go with the hand that is still: whoever borrows this body has none of what its hands have."""
    p.hang('hand.R', 'stone-gold', shell(tkit.merge([tkit.geo(lathe([(0.0152, 0.0), (0.0174, 0.0027), (0.0152, 0.0054)] + [(0, 0.0054)] * (k == n - 1), 8)).xf(tkit.shift(x + 0.0022 * math.sin(2.3 * k + n), 0.8055 + 0.0054 * k - p.lift, z + 0.0022 * math.cos(1.7 * k))) for n, x, z in ((4, 0.282, 0.665), (6, 0.272, 0.715)) for k in range(n)]), GOLD, 'metal', 1.6))
    held(p, 'L', 'stone-gold', turn(lathe([(0, -0.0018), (0.0172, -0.0018), (0.0172, 0.0018), (0, 0.0018)], 10), 'x', 37), GOLD, 'metal', 1.8, at=COIN[p.rig.name])


def pen(p):
    q = tube([(0, 0, -0.030), (0, 0, 0.115)], [0.0022, 0.0052], 6)
    held(p, 'R', 'stone-timber', turn(q, 'x', -72), [('#2a1a10', '#20161c'), ('#e8dcc0', '#c8bcd0')], 'plain', 0.9, at=(-0.064, -0.124, 0.036))


def toll_day():
    p = Person('toll-d', bulk=1.12, lift=0.44 - 0.845)
    sums(p)
    P_.person(p, ('human', dict(skin='a', hair='grey', cut='fringe', beard='full', years=60, iris='brown', nose=1.3, wide=1.08, look=(0, -8))), {'L': 'pinch', 'R': 'pinch'}, 'lap', 'blue', girth=1.12, belly=1.0, sash='red', shoe='boot')
    pen(p)
    piles(p)
    return p


def toll_night():
    p = Person('toll-n', h=1.62, bulk=1.12, lift=0.44 - 0.845 * 1.62 / 1.72)
    sums(p)
    folk(p, OWL_SKIN, owl(), {'L': 'pinch', 'R': 'pinch'}, 'lap', 'green', girth=1.08, belly=0.8, head_size=1.28, sash='red', sleeves=1.78, foot=('bird', OWL_SHANK))
    pen(p)
    piles(p)
    return p


def send(p, h):
    """The left fist up with a bird on it, the right with the letters."""
    at_ease(p, 10)
    p.pose.update({'head': (4, 16, 0), 'chest': (0, 4, 0)})
    p.act['head'] = (-14, 14, 0)
    aim = [((-1, 0, 0), (-0.2, -1.0, 0.0), 0.5), ((0, -1, 0), (-0.55, 0.10, 0.80), 0.7)]
    both_ends(p, 'L', (((0.24 * h, 1.25 * h, 0.36 * h), (-0.02, -0.09, 0.0), aim), dict(elbow=(0.33 * h, 1.10 * h, 0.10 * h))), (((0.37 * h, 1.46 * h, 0.38 * h), (-0.02, -0.09, 0.0), [((-1, 0, 0), (-0.2, -1.0, 0.3), 0.5), ((0, -1, 0), (-0.15, 0.40, 0.90), 0.8)]), dict(elbow=(0.33 * h, 1.27 * h, 0.16 * h))))
    rests(p, 'R', (-0.20 * h, 1.06 * h, 0.26 * h), (-GRIP[0], GRIP[1], GRIP[2]), [((0, 0, 1), (0.25, 1, 0.25), 0.8), ((0, -1, 0), (0.5, 0.05, 0.85), 0.5)], elbow=(-0.31 * h, 1.10 * h, -0.02))


def perch(p):
    return p.at('hand.L', 0.019, -0.060, 0.0)                         # on the back of the hand, before the wrist


def post_day():
    p = Person('post-d', h=1.66, bulk=0.95)
    send(p, p.s)
    P_.person(p, ('human', dict(skin='e', hair='black', cut='curls', years=19, iris='brown', nose=0.95, smile=0.8, form='youth')), {'L': 'cup', 'R': 'grip'}, 'tunic', 'ochre', girth=0.96, shoe='boot', sash='leather')
    satchel(p)
    letters(p, 'R', GRIP)
    bird(p, 'hand.L', perch(p), -70, size=0.92)
    return p


def post_night():
    p = Person('post-n', h=1.58, bulk=0.98)
    send(p, p.s)
    folk(p, CROW_SKIN, crow(), {'L': 'cup', 'R': 'grip'}, 'tunic', 'teal', girth=0.92, cape='red', head_size=1.20, sleeves=1.72, hood=False, foot=('bird', CROW_SHANK))
    fan_tail(p)
    satchel(p)
    letters(p, 'R', GRIP)
    bird(p, 'hand.L', perch(p), -70, size=0.92)
    return p


def prune(p, h, high):
    """At the lemon in its pot: a knife to a shoot, the other hand steadying the bough."""
    at_ease(p, 8)
    p.pose.update({'spine': (9, 0, 0), 'chest': (4, 0, 0), 'head': (6, 0, 0)})
    aim = [((0, -1, 0), (0.1, 0.05, 1), 0.7), ((-1, 0, 0), (0.6, -0.7, 0), 0.4)]
    both_ends(p, 'R', (((-0.05, high, 0.50 * h + 0.06), (-GRIP[0], GRIP[1], GRIP[2]), [((0, -1, 0), (0.35, 0.25, 0.9), 0.6), ((0, 0, 1), (0.6, 0.6, 0.3), 0.5)]), {}), (((-0.02, high + 0.045, 0.50 * h + 0.09), (-GRIP[0], GRIP[1], GRIP[2]), [((0, -1, 0), (0.35, 0.25, 0.9), 0.6), ((0, 0, 1), (0.6, 0.6, 0.3), 0.5)]), {}))
    rests(p, 'L', (0.16, high - 0.10, 0.50 * h + 0.02), (-0.03, -0.09, 0.01), aim, elbow=(0.30 * h, high - 0.22, 0.12))


def bib(p, belly):
    P_.apron(p, 'leather', P_.body(p, belly))


def knife(p):
    blade = join(prism([(-0.003, 0.05), (0.003, 0.05), (0.003, 0.17), (-0.003, 0.17)], -0.013, 0.013, 'z', 0.001))
    held(p, 'R', 'stone-iron', turn(blade, 'x', 90), STEEL, 'metal', 1.7)
    held(p, 'R', 'stone-timber', tube([(0, 0, -0.055), (0, 0, 0.055)], 0.0115, 8), WOOD, 'wood', 0.7)


def gardener_day():
    p = Person('gardener-d', h=1.64, bulk=0.98)
    prune(p, p.s, 1.12)
    P_.person(p, ('human', dict(skin='d', hair='grey', cut='crop', years=57, iris='grey', nose=1.05, jaw=0.95, smile=0.7, look=(0, -4))), {'L': 'pinch', 'R': 'grip'}, 'tunic', 'green', girth=1.0, shoe='boot', belly=0.3, sleeves=0.80)
    bib(p, 0.3)
    straw_hat(p)
    knife(p)
    return p


def gardener_night():
    p = Person('gardener-n', h=1.36, bulk=1.05)
    prune(p, p.s, 0.98)
    folk(p, HOG_SKIN, hedgehog(), {'L': 'pinch', 'R': 'grip'}, 'tunic', 'ochre', girth=1.0, belly=0.9, head_size=1.32, sleeves=1.70, hem=0.36)
    bib(p, 0.9)
    spiny_back(p)
    knife(p)
    return p


def cradle(p, h):
    """A child along the left forearm, its head in the elbow; the right hand under it and over."""
    at_ease(p, 8)
    p.pose.update({'spine': (-2, 0, 0), 'chest': (2, 0, 0), 'head': (15, 12, 0)})
    rests(p, 'L', (-0.085 * h, 1.090 * h, 0.265 * h), (-0.02, -0.08, 0.0), [((0, -1, 0), (-1.0, -0.05, 0.10), 1.0), ((-1, 0, 0), (0.0, 0.9, 0.45), 0.6)], elbow=(0.285 * h, 1.085 * h, 0.10 * h))
    aim = [((0, -1, 0), (0.85, 0.20, 0.15), 0.8), ((1, 0, 0), (0.0, -0.25, -1.0), 0.7)]
    both_ends(p, 'R', (((-0.030 * h, 1.200 * h, 0.340 * h), (0.02, -0.08, 0.0), aim), dict(elbow=(-0.285 * h, 1.10 * h, 0.12 * h))), (((-0.010 * h, 1.215 * h, 0.340 * h), (0.02, -0.08, 0.0), aim), {}))


def mother_day():
    p = Person('mother-d', h=1.62, bulk=0.90)
    cradle(p, p.s)
    P_.person(p, ('human', dict(skin='a', hair='brown', cut='none', years=27, iris='brown', nose=0.72, jaw=0.84, brow=0.62, wide=0.96, smile=0.75, look=(8, -14), form='woman')), {'L': 'cup', 'R': 'flat'}, 'long', 'cream', girth=0.86, sash='violet', sleeves=0.92, shoe='boot')
    back = p.J['head'][2] - 0.022 * p.s                              # the back of her head and its hair are under the cloth, whoever they are lent to
    for i, (bone, material, g) in enumerate(p.rig.parts):
        if bone == 'head' and material in ('stone-skin', 'stone-hair'):
            p.rig.parts[i] = (bone, material, F_.unseen(g, (g.V[g.L].reshape(-1, 3, 3)[:, :, 2] > back).any(axis=1)))
    mantle(p, 'violet')
    veil(p, 'cream', tris=2200)
    child(p, (0.055 * p.s, 1.185 * p.s, 0.232 * p.s), (1.0, 0.22, -0.06), 'ochre')
    return p


def mother_night():
    p = Person('mother-n', h=1.18, bulk=0.96)
    cradle(p, p.s)
    P_.person(p, ('mouse', dict(look=(6, -12), coat='cinnamon')), {'L': 'cup', 'R': 'flat'}, 'long', 'red', girth=0.92, head_size=1.36, sash='leather', sleeves=0.72, hem=0.15)
    mantle(p, 'blue')
    child(p, (0.055 * p.s, 1.190 * p.s, 0.240 * p.s), (1.0, 0.22, -0.06), 'ochre', mouse=True)
    return p


MOUTH_D = (-0.0235, 0.028, 0.085)                                   # a man's, of heads.py's line between the lips


def proclaim(p, h, mouth, palm=(-0.105, -0.130, 0.055)):
    """On the block: the left hand has the roll, the tips of the right one's fingers are on its line; then the head goes back, the open hand beside the mouth, and he calls it.
    mouth: its right corner, off the head's joint; palm: the middle of the palm, off that corner; metres at 1.72 m."""
    at_ease(p, 13)
    p.sewn = 0.3                                                     # the cloth over his shoulders is laid for an arm already on its way up (figures.js); more, and it came through his mantle behind while the arm is down
    p.pose.update({'spine': (-4, 0, 0), 'chest': (-3, 0, 0), 'head': (13, 9, 0), 'thigh.L': (-10, 0, 3), 'shin.L': (8, 0, 0)})
    aim = [((0, -1, 0), (0.93, 0.18, -0.12), 0.9), ((1, 0, 0), (0.05, -0.45, -0.88), 0.5)]
    y = p.lift
    p.act['head'] = (-15, 0, 0)
    # between the head thrown back and the level one he looks at a visitor with (figures.js): one place of the hand serves both
    at = (P_.turns(p.rig, {**p.pose, **p.act, 'head': (-2, 0, 0)})['head'] @ np.array([*(np.array(p.J['head']) + np.array(mouth) * h), 1.0]))[:3] + [0, y, 0]
    beside = at + np.array(palm) * h
    call = [((0, -1, 0), (0.10, 0.80, 0.60), 0.7), ((1, 0, 0), (0.72, -0.48, 0.52), 0.7)]      # fingers up and forward, the palm open to the mouth and forward; the elbow low before him: held out to the side it turned the upper arm by a quarter about itself, and the cloth over the shoulder with it
    both_ends(p, 'R', (((0.115 * h, 1.130 * h + y, 0.392 * h), (0.0, -0.172, 0.006), aim), dict(elbow=(-0.22 * h, 1.04 * h + y, 0.20 * h))), ((beside, (0.0, -0.065, 0.004), call), dict(elbow=(-0.34 * h, 1.16 * h + y, 0.24 * h))))
    rests(p, 'L', (0.255 * h, 1.18 * h + y, 0.33 * h), GRIP, [((0, 0, 1), (-1, 0, 0.05), 1.0), ((0, -1, 0), (0.0, 0.25, 0.9), 0.5)], elbow=(0.32 * h, 1.06 * h + y, 0.02))


def roll(p):
    """An open roll, its foot curling: the left fist has the end of its rod."""
    g = p.at('hand.L', *GRIP)
    rows = []
    for u in np.linspace(-0.5, 0.5, 7):
        col = [g + np.array([0.20 * u - 0.145, 0.0, 0.005 + 0.010 * math.cos(3 * u)])] + [g + np.array([0.20 * u - 0.145, -0.36 * t, 0.012 + 0.030 * math.sin(3.0 * t) + 0.010 * math.cos(3 * u)]) for t in (0.25, 0.5, 0.75, 0.92)] + [g + np.array([0.20 * u - 0.145, -0.355, 0.045]), g + np.array([0.20 * u - 0.145, -0.335, 0.062])]
        rows.append(col)
    p.hang('hand.L', 'stone-cloth-cream', companions.sheet(rows, 0.003, CREAM, lambda u, v: 1.0))
    lines = []
    r = tkit.rng('roll')
    for k in range(11):
        t = 0.12 + 0.066 * k
        z = 0.012 + 0.030 * math.sin(3.0 * t)
        w, e = 0.075 * (0.7 + 0.3 * r.random()), 0.075 * r.uniform(0.2, 1.0)
        lines.append(tube([g + np.array([-0.145 - w, -0.36 * t, z + 0.0105]), g + np.array([-0.145 + e, -0.36 * t, z + 0.0105])], 0.0030, 3))
    p.hang('hand.L', 'stone-dark', shell(join(*lines), [('#2a1a14', '#20161e')], 'plain'))
    p.hang('hand.L', 'stone-timber', shell(tube([g + np.array([-0.265, 0.0, 0.0]), g + np.array([0.075, 0.0, 0.0])], 0.0105, 8), WOOD, 'wood', 0.8))


def crier_day():
    p = Person('crier-d', h=1.74, bulk=1.02, lift=0.30)
    proclaim(p, p.s, MOUTH_D)
    p.act.update({'upperarm.R': (-42.6, -31.3, -4.5), 'forearm.R': (-142.7, 84.3, 3.0), 'hand.R': (28.6, 35.3, -28.4)})      # looked for on the one drawn in full when a visitor is near, whose shoulders are lower: both have one pose
    P_.person(p, ('human', dict(skin='a', hair='auburn', cut='curls', beard='short', years=42, iris='green', nose=1.1, smile=0.9)), {'L': 'grip', 'R': 'flat'}, 'tunic', 'cream', girth=1.02, sash='red', shoe='boot', belly=0.3)
    mantle(p, 'teal')
    roll(p)
    return p


def crier_night():
    p = Person('crier-n', h=1.40, bulk=1.06, lift=0.30)
    proclaim(p, p.s, (-0.066 * 1.42, 0.048 * 1.42, 0.070 * 1.42), (-0.100, -0.100, 0.060))      # of frog()'s lip, before its widest place; his eye is so near it that the hand is lower
    p.sewn = 0.55                                                                               # his shoulder is lower under so wide a neck, and the cloth before it lay in a heap
    folk(p, FROG_SKIN, frog(), {'L': 'grip', 'R': 'flat'}, 'tunic', 'cream', girth=0.96, belly=1.0, sash='red', cape='violet', head_size=1.42, sleeves=0.80, hem=0.44, hood=False, shoe='boot', foot=('web',))
    roll(p)
    return p


# -- asleep on the bench

TABBY = [('#6a3414', '#4a2c2c'), ('#d08038', '#9a6448'), ('#f3dcb4', '#c8b0b4')]
DRAKE = [('#3a0c14', '#1c0810'), ('#a02c2c', '#6e2030'), ('#d86a40', '#9c4a40'), ('#ecc068', '#a8844e')]


def curl(name):
    """Bones for a small beast lying curled: it breathes and its tail's end moves."""
    r = C.Rig(name)
    r.bone('pelvis', None, (0, 0.06, 0))
    r.bone('chest', 'pelvis', (-0.06, 0.07, 0.02))
    r.bone('head', 'pelvis', (-0.12, 0.08, 0.16))
    r.bone('tail', 'pelvis', (0.16, 0.05, 0.04))
    r.bone('tail2', 'tail', (0.10, 0.05, 0.18))
    return r


@fine
def cat_asleep():
    r = curl('sleeper-d')
    ring = [(0.150 * math.sin(a), 0.085, 0.088 * math.cos(a) - 0.012) for a in np.linspace(-0.95, -4.7, 9)]      # from the shoulders round behind to the haunch
    body = blend(0.03, path(curve(ring, 3), along([0.062, 0.076, 0.082, 0.084, 0.086, 0.088, 0.086, 0.080, 0.070], 25)), ell((0.130, 0.075, 0.030), (0.080, 0.074, 0.088)))
    body = blend(0.03, body, ell((0.0, 0.045, 0.03), (0.110, 0.045, 0.080)))
    paws = blend(0.01, path([(0.09, 0.028, 0.110), (0.00, 0.026, 0.150), (-0.05, 0.026, 0.150)], [0.030, 0.026, 0.024]), path([(-0.20, 0.030, 0.04), (-0.16, 0.026, 0.135), (-0.07, 0.024, 0.178)], [0.034, 0.027, 0.024]))
    line = curve([(0.175, 0.040, 0.050), (0.165, 0.032, 0.150), (0.080, 0.030, 0.205), (-0.030, 0.030, 0.222), (-0.120, 0.032, 0.232)], 6)
    bars = lambda P: 1.05 * np.clip(np.sin(np.arctan2(P[:, 0], P[:, 2] + 0.02) * 13 + 2.0 * noise(P, 0.05, 3)) * 1.6 - 0.3, 0, 1) * ease(0.03, 0.09, P[:, 1])
    coat = lambda P: np.clip(1.05 + 0.25 * noise(P, 0.02, 2) - bars(P) + 0.9 * ease(0.050, 0.020, P[:, 1]), 0, 2)
    fur = lambda f, d=0.0030: f.shifted(lambda P: heads.tufts(P, d, 0.013, 5, (0.4, -1, 0.2)))
    whole = within(blend(0.02, body, paws), slab((-1, 0.002, -1), (1, 1, 1)))
    g = mould(fur(whole), 0.0062, 2300, TABBY, 'fur', coat, eps=0.009)
    r.add('chest', 'stone-fur-fox', g)
    ringed = lambda P: np.clip(1.1 - 0.9 * np.clip(np.sin((P[:, 0] - P[:, 2]) * 95) * 1.5 - 0.2, 0, 1) + 0.9 * ease(-0.06, -0.12, P[:, 0]), 0, 2)      # noqa: E731
    brush = path(line, along([0.026, 0.027, 0.026, 0.022], len(line)))
    r.add('tail', 'stone-fur-fox', mould(fur(brush), 0.0056, 700, TABBY, 'fur', ringed))
    H = place(-0.105, 0.066, 0.115, -28) @ tkit.rot('z', 16) @ tkit.rot('x', 14) @ np.diag([0.66, 0.66, 0.66, 1.0])
    f = blend(0.03, ell((0, 0.070, 0), (0.090, 0.076, 0.086)), both(ell((0.044, 0.034, 0.044), (0.036, 0.032, 0.036))), ell((0, 0.030, 0.070), (0.034, 0.026, 0.034)))
    f = blend(0.010, f, both(ell((0.0145, 0.030, 0.096), (0.0175, 0.0135, 0.0150))), ell((0, 0.046, 0.094), (0.013, 0.012, 0.014)))
    shut = both(path(curve([(0.022, 0.070, 0.082), (0.042, 0.060, 0.082), (0.062, 0.070, 0.062)], 4), 0.0030))
    f = carve(blend(0.008, f, both(ell((0.042, 0.072, 0.062), (0.024, 0.017, 0.020)))), shut, 0.003)
    ears = [ear_leaf((sg * 0.054, 0.120, -0.006), 0.080, 0.074, 0.015, (-6, sg * 16, -sg * 22)) for sg in (-1, 1)]
    for leaf, _ in ears:
        f = blend(0.010, f, leaf)
    for _, cup in ears:
        f = carve(f, cup, 0.004)
    f = f.shifted(lambda P: heads.tufts(P, 0.0050, 0.0095, 9) * np.clip((0.05 - P[:, 2]) / 0.05, 0.1, 1))
    look = lambda P: np.clip(1.05 - 0.8 * np.clip(np.sin((np.abs(P[:, 0]) * 0.5 + P[:, 1] * 0.6) * 230) - 0.1, 0, 1) * ease(0.085, 0.11, P[:, 1]) + 1.0 * ease(0.048, 0.030, P[:, 1]) * ease(0.02, 0.06, P[:, 2]) - 1.3 * np.clip(1 - np.maximum(shut.d(P), 0) / 0.0035, 0, 1), 0, 2)
    g = mould(f, 0.0036, 2400, TABBY, 'fur', look, eps=0.0044, dear=lambda P: np.clip(1 - shut.d(P) / 0.02, 0, 1) * 0.9, hold=0.15)
    r.add('head', 'stone-fur-fox', g.xf(H))
    long = lambda P: (0.0110 + 0.016 * ease(0.07, 0.03, P[:, 1]) * ease(0.075, 0.03, P[:, 2])) * ease(0.085, 0.060, P[:, 2]) * np.clip((shut.d(P) - 0.004) / 0.01, 0, 1) * (P[:, 1] < 0.135)      # noqa: E731
    r.add('head', 'stone-fur-fox', heads.pelt(g, f, 70, long, heads.swept((0, 0.04, 0.10)), look, TABBY, 'fur', 5, 0.22, 0.10, 0.16, 0.12, 0.4).xf(H))
    for sg in (-1, 1):
        r.add('head', 'stone-fur-fox', heads.ear_hair(((sg * 0.054, 0.120, -0.006), 0.080, 0.074, 0.015, (-6, sg * 16, -sg * 22)), TABBY, 0.9, 1.9, 0.9).xf(H))
    for g in heads.lips(f, [(0, 0.0270, 0.106), (0.0080, 0.0215, 0.108), (0.0180, 0.0220, 0.098), (0.0260, 0.0280, 0.082)], TABBY, look, philtrum=(0, 0.042, 0.108)):
        r.add('head', 'stone-fur-fox', g.xf(H))
    m, g = heads.whiskers((0.021, 0.031, 0.104), 0.080, 4, f=f)
    r.add('head', m, g.xf(H))
    r.add('head', 'stone-skin', heads.snout((0, 0.0475, 0.1070), 0.0098, 0.0066, 0.0064, heads.PINK, 8, 300).xf(H))
    return r


@fine
def drake_asleep():
    r = curl('sleeper-n')
    ring = [(0.180 * math.sin(a), 0.092, 0.095 * math.cos(a) - 0.012) for a in np.linspace(-0.85, -4.7, 9)]
    scales = lambda P: -0.0030 * np.abs(np.sin(P[:, 0] * 120 + P[:, 1] * 60) * np.sin(P[:, 0] * 60 - P[:, 2] * 120))
    hide = lambda P: np.clip(1.15 - 0.75 * ease(0.12, 0.17, P[:, 1]) + 1.7 * ease(0.055, 0.020, P[:, 1]) + 0.5 * noise(P, 0.04, 2), 0, 3)
    body = blend(0.03, path(curve(ring, 3), along([0.050, 0.066, 0.080, 0.090, 0.092, 0.092, 0.086, 0.074, 0.058], 25)), ell((0.150, 0.070, 0.040), (0.074, 0.070, 0.080)))
    body = blend(0.03, body, ell((0.02, 0.045, 0.02), (0.130, 0.050, 0.085)))
    neck = path(curve([(-0.165, 0.090, 0.055), (-0.205, 0.075, 0.130), (-0.150, 0.052, 0.200), (-0.060, 0.045, 0.222)], 5), along([0.052, 0.044, 0.038, 0.036], 16))
    feet = blend(0.008, path([(0.10, 0.030, 0.105), (0.02, 0.024, 0.140)], [0.030, 0.024]), *[path([(0.02, 0.022, 0.140), (-0.025, 0.014, 0.128 + 0.018 * k)], [0.014, 0.008]) for k in (0, 1, 2)])
    whole = within(blend(0.02, body, neck, feet), slab((-1, 0.002, -1), (1, 1, 1)))
    under = lambda P: np.clip(hide(P) - 0.4, 0, 3)                    # noqa: E731  darker between the plates
    g = mould(whole, 0.0066, 3000, DRAKE, 'scale', under, eps=0.008)
    r.add('chest', 'stone-scale-red', g)
    r.add('chest', 'stone-scale-red', heads.pelt(g, whole, 84, lambda P: 0.038 * (P[:, 1] > 0.03) + 0.001, lambda P: np.stack([-(P[:, 2] + 0.012), np.full(len(P), -0.02), P[:, 0]], 1), hide, DRAKE, 'scale', 3, 0.10, 0.0, 0.90, 0.05))
    line = curve([(0.200, 0.045, 0.060), (0.215, 0.034, 0.170), (0.120, 0.028, 0.262), (-0.030, 0.026, 0.292), (-0.170, 0.024, 0.262)], 6)
    whip = path(line, along([0.044, 0.034, 0.026, 0.020, 0.012], len(line)))
    g = mould(whip, 0.0060, 700, DRAKE, 'scale', under)
    r.add('tail', 'stone-scale-red', g)
    way = heads.one(np.gradient(np.array(line), axis=0))
    r.add('tail', 'stone-scale-red', heads.pelt(g, whip, 30, lambda P: 0.030 + 0.0 * P[:, 0], lambda P: way[np.argmin(((P[:, None] - np.array(line)[None]) ** 2).sum(axis=2), axis=1)], hide, DRAKE, 'scale', 4, 0.10, 0.0, 0.90, 0.05))
    fin = [('#4a0f1c', '#240a18'), ('#c04a34', '#80303c'), ('#f0a050', '#c07050')]
    tip = np.array(line[-1])
    r.add('tail', 'stone-membrane', mould(ell(tip + [-0.022, 0.004, -0.004], (0.050, 0.009, 0.028), (0, 12, 0)), 0.0045, 120, fin, 'sail', lambda P: np.clip((tip[0] - P[:, 0]) * 28, 0, 2)))
    top = [np.array(q) + [0, 0.074, -0.004] for q in curve(ring, 3)][2:22:2]
    r.add('chest', 'stone-membrane', quills(top, [(0.5 * q[0], 1, 0.4 * q[2]) for q in top], 0.050, 0.013, fin, 'ridge', 'sail'))
    for sg, base in ((1, np.array([-0.055, 0.165, -0.060])), (-1, np.array([-0.090, 0.150, 0.000]))):      # wings folded along the back
        rows = []
        for k in range(8):
            u = k / 7
            root = base + np.array([0.24 * u, 0.012 * math.sin(3 * u), -0.03 * u])
            out = np.array([0.06 + 0.08 * u, -0.045 - 0.055 * u, (-0.085 if sg > 0 else 0.080) - 0.02 * u]) * (0.75 + 0.45 * (k % 2 == 0))
            rows.append([root + out * v + [0, 0.014 * math.sin(math.pi * v), 0] for v in np.linspace(0, 1, 5)])
        r.add('chest', 'stone-membrane', companions.sheet(rows, 0.004, fin, lambda u, v: 0.4 + 1.3 * v * (0.6 + 0.4 * abs(math.sin(u * 11)))))
        r.add('chest', 'stone-scale-red', mould(path(curve([base + [-0.03, -0.03, 0.01], base + [0.05, 0.015, 0.0], base + [0.25, 0.0, -0.03]], 5), along([0.020, 0.016, 0.006], 11)), 0.0050, 170, DRAKE, 'scale', lambda P: np.full(len(P), 1.0)))
    H = place(-0.030, 0.040, 0.225, 62) @ tkit.rot('z', -6) @ np.diag([0.62, 0.62, 0.62, 1.0])
    f = blend(0.04, ell((0, 0.030, -0.010), (0.078, 0.066, 0.082)), path([(0, 0.022, 0.05), (0, 0.008, 0.135), (0, 0.004, 0.180)], [0.052, 0.038, 0.031], ((0, 1, 0), 0.80)), both(ell((0.019, 0.022, 0.186), (0.015, 0.013, 0.018))), both(path([(0.026, 0.078, 0.080), (0.060, 0.082, 0.040), (0.072, 0.070, -0.010)], [0.010, 0.017, 0.013])))
    shut = both(path(curve([(0.044, 0.056, 0.086), (0.064, 0.044, 0.060), (0.076, 0.054, 0.026)], 4), 0.0034))
    f = carve(blend(0.008, f, both(ell((0.054, 0.052, 0.052), (0.024, 0.018, 0.028)))), shut, 0.003)
    f = carve(f, both(ell((0.0215, 0.030, 0.201), (0.0044, 0.0050, 0.0080))), 0.003)
    f = carve(f, both(path(curve([(0.010, -0.012, 0.206), (0.032, -0.008, 0.170), (0.054, 0.002, 0.090), (0.070, 0.018, 0.040)], 4), 0.0020)), 0.004)
    r.add('head', 'stone-scale-red', mould(f.shifted(lambda P: 0.7 * scales(P)), 0.0046, 2100, DRAKE, 'scale', lambda P: np.clip(1.2 - 0.7 * ease(0.06, 0.09, P[:, 1]) + 1.4 * ease(0.010, -0.018, P[:, 1]) + 0.4 * noise(P, 0.04, 3) - 1.4 * np.clip(1 - np.maximum(shut.d(P), 0) / 0.0035, 0, 1), 0, 3), dear=lambda P: np.clip(1 - shut.d(P) / 0.02, 0, 1) * 0.9).xf(H))
    for sg in (-1, 1):
        horn = curve([(sg * 0.040, 0.082, -0.040), (sg * 0.056, 0.122, -0.092), (sg * 0.060, 0.176, -0.130)], 5)
        r.add('head', 'stone-horn', heads.horn(horn[::5], 0.0175, [('#4a3a34', '#241c22'), ('#a89478', '#6c5c5c'), ('#efe0c0', '#b8a8a0')], 6, 7).xf(H))
        r.add('head', 'stone-membrane', companions.sheet([[np.array([sg * (0.070 + (0.060 + 0.020 * (k % 2 == 0)) * v), 0.050 - 0.020 * k + 0.030 * v * (2 - k) * 0.5, -0.020 - 0.050 * v]) for v in np.linspace(0, 1, 4)] for k in range(5)], 0.004, fin, lambda u, v: 0.3 + 1.5 * v).xf(H))
    return r


BENCH = 0.52
MADE = {
    'day': {'guard': guard_day, 'toll': toll_day, 'postmaster': post_day, 'gardener': gardener_day, 'mother': mother_day, 'crier': crier_day},
    'night': {'guard': guard_night, 'toll': toll_night, 'postmaster': post_night, 'gardener': gardener_night, 'mother': mother_night, 'crier': crier_night},
}


CARTER = (-0.56, 115.14)                                            # by the beast's near shoulder, looking to the cart


def mending(p, layer, stool, feet):
    """On a tub turned over, the beast's foot on his thigh: one hand holds it, the other works at it, with a pick by day and a rag after hours."""
    seated(p, feet, (14, 0, -2))
    p.pose.update({'chest': (11, 0, -2), 'head': (24, 10, 0)})
    x, y, z = beasts.HELD[layer]
    foot = np.array([beasts.AT[0] - x - CARTER[0], y, beasts.AT[1] - z - CARTER[1]])
    rests(p, 'L', foot + [0.050, -0.012, -0.010], (-0.030, -0.085, 0.0), [((-1, 0, 0), (-0.9, 0.35, -0.1), 0.9), ((0, -1, 0), (-0.35, -0.25, 0.9), 0.6)])
    aim = [((0, -1, 0), (0.25, -0.75, 0.55), 0.7), ((0, 0, 1), (0.1, -0.85, -0.2), 0.4)]
    both_ends(p, 'R', ((foot + [-0.025, 0.135, -0.055], (-GRIP[0], GRIP[1], GRIP[2]), aim), dict(elbow=(-0.250, 0.985, 0.090))), ((foot + [0.005, 0.110, 0.020], (-GRIP[0], GRIP[1], GRIP[2]), aim), {}))
    if layer == 'day':
        held(p, 'R', 'stone-iron', tube([(0, 0, -0.045), (0, 0, 0.075), (0, 0.010, 0.098), (0, 0.030, 0.104)], [0.0075, 0.0055, 0.0045, 0.0020], 5), STEEL, 'metal', 1.2)
    else:
        held(p, 'R', 'stone-cloth-ochre', tkit.block(-0.040, 0.040, -0.012, 0.004, -0.060, 0.105, bevel=0.004), CLOTH['ochre'], 'weave', 0.9)
    top = stool - 0.020                                              # under the tunic's seat, which hangs a little lower than he sits
    tub = lathe([(0, top), (0.158, top), (0.166, top * 0.32), (0.174, top * 0.30), (0.180, 0.0)], 12)
    p.rig.add('pelvis', 'stone-timber', shell(tkit.geo(tub).xf(tkit.shift(0, -p.lift, -0.030)), WOOD, 'wood', 0.8, 30))
    # his apron, a hide over the lap from the belt to below the knees
    w, low = 0.190 * p.b, {'day': 0.0, 'night': 0.036}[layer]
    rows = [[np.array([w * u * wide_, y - low - p.lift - drop * u ** 4, z - 0.4 * drop * u ** 4 * (z > 0.5)]) for u in (-1, -0.86, -0.62, 0, 0.62, 0.86, 1)] for y, z, wide_, drop in ((0.720, 0.222 * p.b, 0.50, 0.0), (0.675, 0.262 * p.b, 0.86, 0.030), (0.656, 0.350, 1.04, 0.062), (0.660, 0.480, 1.06, 0.066), (0.618, 0.578, 1.02, 0.050), (0.455, 0.588, 0.90, 0.015))]
    p.rig.add('pelvis', 'stone-leather', companions.sheet(rows, 0.006, CLOTH['leather'], lambda u, v: 0.75 + 0.25 * math.sin(9 * u + 5 * v)))


def jarred(p):
    """The jar on a pad of two rings, over ears that stand up beside it."""
    p.like_crown = 0.262
    F_.jar_on_head(p)
    p.rig.add('head', 'stone-cloth-red', shell(tube([(0.066 * math.sin(a), 0.0, 0.066 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 9)], 0.022, 4), CLOTH['red'], 'plain', 0.8).xf(place(*p.at('head', 0, 0.226, -0.015), 90, p.s)))


def bowling(p, lit=False):
    """A hoop kept going beside and before the child with a stick at the back of its rim: the hoop is a bone of its own, which figures.js rolls."""
    h, r, long, x = p.s, 0.385, 0.24, -0.25 * p.s
    p.pose.update({'spine': (13, 0, 0), 'chest': (6, 0, 0), 'head': (-8, 0, 0), 'upperarm.L': (18, 0, 12), 'forearm.L': (-62, 0, 0)})
    way = np.array([0, -math.sin(math.radians(25)), math.cos(math.radians(25))])
    rim = lambda y: math.sqrt(r * r - (y + long * way[1] - 0.40) ** 2)      # noqa: E731  how far behind the hoop's middle the stick meets it, from a fist at y
    c = np.array([x, 0.40, 0.17 * h + long * way[2] + rim(1.06 * h)])
    aim = [((0, 0, 1), tuple(way), 1.2), ((0, -1, 0), (0.2, -0.6, 0.3), 0.3)]
    fists = [((x, y, c[2] - rim(y) - long * way[2]), (-GRIP[0], GRIP[1], GRIP[2]), aim) for y in (1.06 * h, 0.99 * h)]
    both_ends(p, 'R', (fists[0], {}), (fists[1], {}))
    held(p, 'R', 'stone-timber', tube([(0, 0, -0.06 / h), (0, 0, (long + 0.015) / h)], [0.0085, 0.0065], 6), WOOD, 'wood', 1.0)
    p.rig.bone('hoop', None, tuple(np.round(c, 3)))
    ring = tube([(0.0, r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 31)], 0.0115, 4)
    ramp, finish = ([('#ffd884', '#ffc868'), ('#fff0c0', '#ffe6a8')], 'lit') if lit else (WOOD, 'wood')
    p.rig.add('hoop', 'lit-lamp' if lit else 'stone-timber', shell(ring, ramp, finish, 1.0).xf(place(*c)))


def flying(p, lit=False):
    """After it with a kite up behind: the right fist has the line, the other arm goes with the legs. The kite and its line are a bone of their own at that fist, which figures.js swings."""
    h = p.s
    p.pose.update({'spine': (10, 0, 0), 'chest': (4, 0, 0), 'head': (-8, -16, 0), 'upperarm.L': (18, 0, 12), 'forearm.L': (-62, 0, 0)})
    rests(p, 'R', (-0.20 * h, 1.66 * h, 0.16 * h), (-GRIP[0], GRIP[1], GRIP[2]), [((0, 0, 1), (0, 0.8, -0.6), 0.6), ((0, -1, 0), (0, 1, 0.2), 0.5)])
    fist = p.at('hand.R', -GRIP[0], GRIP[1], GRIP[2])
    p.rig.bone('kite', None, tuple(np.round(fist, 3)))
    up = np.array([-0.10, 1.05, -1.35])                               # from the fist to where the line is tied
    M = place(*(fist + up), 0) @ tkit.rot('x', 38)
    a, b, c, d = (0, 0.24, 0), (0.19, 0.06, 0.012), (0, -0.32, 0), (-0.19, 0.06, 0.012)
    sail = companions.sheet([[np.array(a) + (np.array(d) - a) * v for v in (0, 1)], [np.array([0, -0.04, -0.02]) + (np.array(d) - [0, -0.04, -0.02]) * v for v in (0, 1)], [np.array(c) + (np.array(d) - c) * v for v in (0, 1)]], 0.004, P_.CLOTH['red'], lambda u, v: 1.0)
    other = companions.sheet([[np.array(q) + (np.array(b) - q) * v for v in (0, 1)] for q in (a, (0, -0.04, -0.02), c)], 0.004, P_.CLOTH['ochre'], lambda u, v: 1.0)
    p.rig.add('kite', 'stone-cloth-red', sail.xf(M))
    p.rig.add('kite', 'stone-cloth-ochre', other.xf(M))
    p.rig.add('kite', 'stone-timber', shell(join(tube([(0, 0.25, -0.004), (0, -0.33, -0.004)], 0.006, 4), tube([d, (0, 0.075, -0.006), b], 0.005, 4)), WOOD, 'wood', 1.0).xf(M))
    foot = (M @ np.array([*c, 1.0]))[:3]
    tail_ = curve([foot, foot + [0.05, -0.16, -0.16], foot + [-0.04, -0.30, -0.36], foot + [0.04, -0.40, -0.60]], 3)
    p.rig.add('kite', 'stone-rope', shell(join(tube([tuple(q) for q in tail_], 0.0028, 3), tube([tuple(fist), tuple(fist + up * 0.5 + [0, -0.05, 0]), tuple(fist + up)], 0.0030, 3)), [('#665d4c', '#5c5262'), ('#aea38b', '#b4a69c')], 'plain', 1.0))
    for k, q in enumerate(tail_[2::2]):
        p.rig.add('kite', 'stone-cloth-red', heads.blades(np.array([q, q]), [(1, 0.2, 0), (-1, 0.2, 0)], [(0, 0.3, 1), (0, 0.3, 1)], 0.060, 0.048, 0.004, 1.0, P_.CLOTH['red' if k % 2 else 'ochre'], 'plain'))


# Who is about in the street besides them, their bodies lent by the ones above (forecourt.py, "the company"): somebody choosing a card, a woman with a jar on her
# head, a child bowling a hoop and another after it, somebody shelling beans by the wall, the carter at his beast's foot. The three that walk are put in the cart: south.js has their ways.
STOOL = 0.44 - 0.845
HOOP_BOY = dict(skin='c', hair='auburn', cut='boy', years=9, iris='brown', child=True, nose=0.34, jaw=0.74, brow=0.5, wide=1.02, smile=0.9)      # the other child in the street has his head too, and is darker
COMPANY = {
    'day': {
        'buyer-d': (-3.72, 105.42, (-3.62, 104.1), somebody('buyer-d', 1.76, 0.96, F_.choosing, dict(body='crier-d', head='post-d', skin='c', hair='brown', dye={'cream': 'woad', 'red': 'ochre', 'teal': 'dun'}, build=(0.90, 0.88, 0.0, 0.90), mien=(0.96, 1.03, 1.0, -0.03)), frame=(0.014, 0.010))),
        'carrier-d': (-1.2, 117.25, (-1.2, 118.0), somebody('carrier-d', 1.57, 0.98, F_.jar_on_head, dict(body='mother-d', head='mother-d', skin='b', dye={'cream': 'rust', 'violet': 'linen'}, less=('ochre',), build=(1.14, 1.12, 0.030, 1.10), mien=(1.04, 0.98, 1.0, 0.05), years=0.5), frame=(-0.008, 0.0))),
        'hooper-d': (-1.2, 116.4, (-1.2, 118.0), somebody('hooper-d', 1.20, 0.95, bowling, dict(body='post-d', dye={'ochre': 'madder', 'cream': 'flax'}, less=('leather', '#b08440'), build=(0.92, 0.98, 0.010, 0.86, 0.74)), face=(1.17, HOOP_BOY))),
        'chaser-d': (-1.2, 118.2, (-1.2, 119.0), somebody('chaser-d', 1.06, 1.02, flying, dict(body='post-d', head='hooper-d', skin='b', hair='black', dye={'ochre': 'olive', 'cream': 'wool'}, less=('leather', '#d9ac4a', '#b08440'), size=1.05, build=(0.98, 1.08, 0.020, 0.98, 0.78), mien=(1.05, 0.98, 1.0, 0.05)))),
        'carter-d': (*CARTER, (CARTER[0], 118.0), somebody('carter-d', 1.74, 1.10, mending, dict(body='toll-d', head='crier-d', skin='c', hair='brown', dye={'blue': 'dun'}, build=(1.06, 1.08, 0.030, 1.05), mien=(1.04, 0.98, 1.0, 0.05)), 0.44 - 0.845 * 1.74 / 1.72, layer='day', stool=0.44, feet=((9, 6), (-9, -6)))),
        'sheller-d': (-3.74, 107.02, (0.0, 106.2), somebody('sheller-d', 1.66, 1.06, F_.shelling, dict(body='toll-d', head='gardener-d', skin='a', dye={'blue': 'flax'}, build=(1.0, 1.04, 0.030, 0.92)), 0.44 - 0.845 * 1.66 / 1.72, feet=((9, 6), (-9, -6)))),
    },
    'night': {
        'buyer-n': (-3.72, 105.42, (-3.62, 104.1), somebody('buyer-n', 1.52, 1.06, F_.choosing, dict(body='crier-n', head='toll-n', dye={'cream': 'teal', 'violet': 'madder'}))),
        'carrier-n': (-1.2, 117.25, (-1.2, 118.0), somebody('carrier-n', 1.30, 0.96, jarred, dict(body='mother-n', head='mother-n', dye={'red': 'linen', 'blue': 'plum'}, less=('ochre', '#6e7078'), size=0.92))),
        'hooper-n': (-1.2, 116.4, (-1.2, 118.0), somebody('hooper-n', 0.98, 1.06, bowling, dict(body='crier-n', head='mother-n', dye={'cream': 'madder', 'red': 'ochre', 'violet': 'olive'}, size=1.02, palm='R'), lit=True)),
        'chaser-n': (-1.2, 118.2, (-1.2, 119.0), somebody('chaser-n', 0.90, 1.06, flying, dict(body='crier-n', head='gardener-n', dye={'cream': 'ochre'}, size=1.05, palm='R'))),
        'carter-n': (*CARTER, (CARTER[0], 118.0), somebody('carter-n', 1.52, 1.10, mending, dict(body='toll-n', head='post-n', dye={'green': 'plum'}), 0.44 - 0.845 * 1.52 / 1.72, layer='night', stool=0.44, feet=((9, 6), (-9, -6)))),
        'sheller-n': (-3.74, 107.02, (0.0, 106.2), somebody('sheller-n', 1.50, 1.12, F_.shelling, dict(body='toll-n', head='crier-n', dye={'green': 'woad'}), 0.44 - 0.845 * 1.50 / 1.72, feet=((9, 6), (-9, -6)))),
    },
}


def cast(layer, only=None):
    """{figure id: what forecourt.cast() gives for one}. The ids are the figures south.js names."""
    if layer not in MADE:
        return {}
    was, human, beast = sculpt.LEVEL, heads.human, heads.beast
    sculpt.LEVEL, FACE[0] = SHARE[layer]
    moulded = P_.mould
    P_.mould = lambda f, step, tris, *a, **k: moulded(f, step, int(1.6 * tris) if step == 0.0030 else tris, *a, **k)      # hands: at a body's share their fingers were thorns
    heads.human, heads.beast = fine(human), fine(beast)
    out = {}
    try:
        for who, make in MADE[layer].items():
            if not only or {'postmaster': 'post'}.get(who, who) + '-' + layer[0] in only:
                p = make()
                out[p.rig.name] = (p.rig, fronted(who), p.pose, p.lift, {'act': p.act, **({'sewn': p.sewn} if hasattr(p, 'sewn') else {})})
        if not only or 'sleeper-' + layer[0] in only:
            rig = cat_asleep() if layer == 'day' else drake_asleep()
            out[rig.name] = (rig, fronted('sleeper'), {'tail2': (0, 0, 0)}, BENCH, {'act': {}, 'calm': 0})
    finally:
        sculpt.LEVEL, heads.human, heads.beast, P_.mould = was, human, beast, moulded
    beast = {'day': 'donkey', 'night': 'beetle'}[layer]
    if not only or beast in only:
        r, pose, act = getattr(beasts, beast)()
        out[beast] = (r, place(beasts.AT[0], 0, beasts.AT[1], 180), pose, 0.0, {'act': act, 'calm': 0.5})
    if layer == 'day' and (not only or 'pigeon' in only):
        out['pigeon'] = (F_.pigeon(), place(-6.6, 0.0, 144.6), {}, 0.0, {})      # the post's doves (south.js); nobody by night, when they are on their ledges
    F_.company(layer, only, out, COMPANY)
    F_.bared(out, only)
    for name, (rig, *_) in out.items():
        print('FIGURE %s: %d triangles' % (name, rig.tris()), flush=True)
    return out
