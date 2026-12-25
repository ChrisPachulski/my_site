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
from forecourt import both_ends, rests, seated
from heads import ease, ear_leaf, eye, lids
from people import CLOTH, GOLD, GRIP, PINCH, WOOD, Person, held
from sculpt import F32, Field, Skin, along, blend, both, carve, curve, ell, mould, noise, path, shell, slab, within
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

def folk(p, skin, head, hands, dress, cloth, girth=1.0, belly=0.0, cape=None, leather=None, sash='leather', head_size=1.0, sleeves=0.66, hem=None, hood=True, shoe=None):
    """people.person() for a creature with its own head: skin = (ramp, finish, material, where arms and feet are on the ramp, the breast)."""
    flesh, finish, material, tint, breast = skin
    trunk = P_.body(p, belly)
    M = about_head(p, head_size)
    for m, g in head:
        for x in g if isinstance(g, list) else [g]:
            p.rig.add('head', m, x.xf(M))
    P_.bust(p, flesh, finish, material, trunk, breast, finish == 'fur')
    P_.arms(p, flesh, finish, material, hands, girth, tint, sleeves < 1, True)
    P_.legs(p, flesh, finish, material, girth ** 0.5, tint, shoe, True, dress != 'long')
    for side in 'LR':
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
    """people.py's cloak, thrown back: under the collar it hangs behind the arms, where in front of them it came through the sleeves in pieces."""
    s, make = p.s, P_.mould

    def thrown(f, step, tris, *a, **k):
        if f.hi[1] - f.lo[1] > 0.5 * s:                                 # the cloth, not its pin
            f = within(f, Field(lambda P: 0.25 * (P[:, 2] - s * (-0.062 + 0.30 * np.maximum(ease(1.440, 1.460, P[:, 1] / s), ease(0.112, 0.092, np.abs(P[:, 0]) / s) * ease(1.345, 1.370, P[:, 1] / s)))), f.lo, f.hi), 0.004)
        return make(f, step, tris, *a, **k)
    b, p.b, P_.mould = p.b, p.b * 1.12, thrown
    try:
        P_.cloak(p, cloth, hood=hood)
    finally:
        p.b, P_.mould = b, make


def quills(roots, ways, long, wide, ramp, seed, finish='plain'):
    """Spines or stiff feathers: three-sided, dark at the root."""
    r = tkit.rng(('quills', seed))
    V, N, K = [], [], []
    for p, w in zip(roots, ways):
        w = np.array(w, dtype=float) / np.linalg.norm(w)
        a = np.cross(w, (0.31, 0.2, 0.93))
        a /= np.linalg.norm(a)
        b = np.cross(w, a)
        size, q = long * (0.75 + 0.5 * r.random()), wide
        ring = [np.array(p) + (a * math.cos(t) + b * math.sin(t)) * q for t in (0.3, 2.394, 4.489)]
        tip = np.array(p) + w * size
        for i in range(3):
            u, v = ring[i], ring[(i + 1) % 3]
            n = np.cross(v - u, tip - u)
            n /= max(1e-9, np.linalg.norm(n))
            V += [u, v, tip]
            N += [n * 0.5 + w * 0.5] * 3
            K += [0.0, 0.0, float(len(ramp) - 1)]
    return Skin(np.array(V), np.arange(len(V)).reshape(-1, 3), np.array(N), np.array(K), ramp, finish)


KIN = [('#2a0f2c', '#2a1238'), ('#7c2f52', '#7a3a7e'), ('#b8647a', '#b878b4'), ('#dcb868', '#d9b478')]
KIN_SKIN = (KIN, 'scale', 'stone-scale-teal', 1.15, 2.6)


@fine
def kin():
    """Dragon-kin: a long jaw, a heavy brow, horns swept back, a frill behind the cheek."""
    e, er = (0.050, 0.108, 0.058), 0.0190
    f = blend(0.04, ell((0, 0.100, -0.018), (0.086, 0.084, 0.092)), path([(0, 0.094, 0.040), (0, 0.072, 0.120), (0, 0.062, 0.176)], [0.056, 0.040, 0.031], ((0, 1, 0), 0.86)), both(ell((0.058, 0.060, 0.000), (0.036, 0.040, 0.050))))
    f = blend(0.014, f, both(path([(0.020, 0.128, 0.092), (0.050, 0.136, 0.060), (0.074, 0.130, 0.004)], [0.010, 0.0165, 0.013])), both(ell((0.017, 0.080, 0.186), (0.014, 0.013, 0.016))), path([(0, 0.020, 0.020), (0, 0.026, 0.110), (0, 0.030, 0.158)], [0.034, 0.026, 0.018]))
    f = lids(f, e, er, 30, 0.0095, 0.0175)
    f = carve(f, both(ell((0.0215, 0.086, 0.202), (0.0045, 0.0050, 0.0075))), 0.003)
    f = carve(f, both(path(curve([(0.0, 0.0445, 0.186), (0.024, 0.0455, 0.160), (0.045, 0.050, 0.098), (0.058, 0.060, 0.050)], 4), 0.0022)), 0.005)
    neck = path([(0, -0.10, -0.040), (0, 0.04, -0.030)], [0.060, 0.062])
    f = blend(0.02, f, within(neck, slab((-1, -0.05, -1), (1, 1, 1))))
    scales = lambda P: -0.0024 * np.abs(np.sin(P[:, 2] * 170 + P[:, 0] * 90) * np.sin(P[:, 2] * 90 - P[:, 1] * 170)) * np.clip((0.14 - P[:, 2]) / 0.05, 0.2, 1)
    rim = both(ell(e, er + 0.0026))

    def paint(P):
        y, z = P[:, 1], P[:, 2]
        k = 1.25 - 0.8 * ease(0.120, 0.165, y) + 1.4 * ease(0.058, 0.030, y + 0.1 * np.maximum(z - 0.05, 0)) + 0.5 * noise(P, 0.03, 3) + 0.4 * ease(0.10, 0.18, z)
        return np.clip(k * (1 - 0.92 * np.clip(1 - np.maximum(np.abs(rim.d(P)) - 0.001, 0) / 0.004, 0, 1) * (z > e[2])), 0, 3)
    near = both(ell(e, er * 1.9))
    out = [('stone-scale-teal', mould(f.shifted(scales), 0.0032, 4300, KIN, 'scale', paint, eps=0.0040, dear=lambda P: np.maximum(np.clip(1 - near.d(P) / 0.016, 0, 1) * 0.9, 0.55 * ease(0.0, 0.05, P[:, 2]))))]
    for sg in (-1, 1):
        g = eye((sg * e[0], e[1], e[2]), er, 'amber', (sg * 15, 0), 1.0, 0.40, 0.40)[1]
        out.append(('stone-eye', Skin(g.V, g.L.reshape(-1, 3), g.N, g.K, [('#0a0707', '#080408'), ('#e8a020', '#ffc23c'), ('#5a2c08', '#8a4a10'), ('#c8a060', '#c89a50')], 'eye')))
        for base, tips, rr in (((0.044, 0.158, -0.030), ((0.064, 0.206, -0.090), (0.078, 0.262, -0.160), (0.070, 0.330, -0.200)), 0.0190), ((0.078, 0.110, -0.050), ((0.110, 0.122, -0.100), (0.128, 0.156, -0.150)), 0.0130), ((0.070, 0.034, 0.010), ((0.090, 0.020, -0.020), (0.104, 0.024, -0.052)), 0.0090)):
            line = curve([(sg * base[0], *base[1:]), *[(sg * a, b, c) for a, b, c in tips]], 5)
            root = np.array([sg * base[0], *base[1:]], dtype=F32)
            out.append(('stone-horn', mould(path(line, np.linspace(rr, 0.0025, len(line)).tolist()).shifted(lambda P: 0.0014 * np.sin(np.linalg.norm(P - root, axis=1) * 250)), 0.0052, 240, [('#5a4a40', '#4a3c4a'), ('#e8d8b8', '#d8c4c4')], 'plain', lambda P: ease(0.0, 0.14, np.linalg.norm(P - root, axis=1)))))
        rows = []
        for k in range(6):
            a = -0.35 + 1.55 * k / 5
            root_ = np.array([sg * 0.072, 0.085 - 0.018 * k + 0.02, -0.030 - 0.006 * k])
            rows.append([root_ + (np.array([sg * (0.075 + 0.028 * (k % 2 == 0)) * math.cos(a * 0.5), 0.055 * math.cos(a * 1.5), -0.055])) * v for v in np.linspace(0, 1, 4)])
        out.append(('stone-membrane', companions.sheet(rows, 0.003, [('#3a1048', '#3a1050'), ('#8a3a7a', '#a0428e'), ('#d878a8', '#e07ab8')], lambda u, v: 0.3 + 1.5 * v)))
    for k in range(5):
        x, y, z = 0, 0.176 - 0.004 * k * k, 0.010 - 0.030 * k
        out.append(('stone-membrane', mould(path([(x, y - 0.012, z + 0.014), (x, y + 0.016, z - 0.004), (x, y + 0.040 - 0.003 * k, z - 0.026)], [0.015, 0.010, 0.0015], ((1, 0, 0), 0.4)), 0.0040, 70, [('#3a1048', '#3a1050'), ('#8a3a7a', '#a0428e'), ('#d878a8', '#e07ab8')], 'plain', lambda P: np.clip((P[:, 1] - y) * 45, 0, 2))))
    return out


def kin_tail(p):
    a, b = (np.array(p.rig.bones[q][1]) / p.s for q in ('tail', 'tail2'))
    t0 = a + [0, 0.02, 0.05]
    line = curve([b, b + [0.02, -0.34, -0.16], b + [0.10, -0.66, -0.26], b + [0.30, -0.745, -0.28], b + [0.50, -0.730, -0.16]], 6)
    rad = np.interp(np.linspace(0, 1, len(line)), [0, 0.5, 1], [0.062, 0.042, 0.008])
    back = lambda P: np.clip(1.2 + 0.5 * noise(P, 0.04, 2) + 0.9 * np.sin(P[:, 1] * 60) * 0.3, 0, 3)
    scales = lambda P: -0.003 * np.abs(np.sin(P[:, 1] * 120 + P[:, 0] * 60) * np.sin(P[:, 1] * 60 - P[:, 2] * 120))
    p.rest('tail', 'stone-scale-teal', mould(path([t0, (t0 + b) / 2 + [0, 0.0, -0.01], b], [0.085, 0.076, 0.062]).shifted(scales), 0.009, 380, KIN, 'scale', back))
    p.rest('tail2', 'stone-scale-teal', mould(path(line, rad.tolist()).shifted(scales), 0.0085, 640, KIN, 'scale', back))
    pts = [line[i] for i in range(2, len(line) - 2, 3)]
    p.rest('tail2', 'stone-membrane', quills([q + [0, 0.02, -0.02] for q in pts], [(0, 0.35, -1)] * len(pts), 0.085, 0.020, [('#3a1048', '#3a1050'), ('#d878a8', '#e07ab8')], 'tail'))


OWL = [('#2e2018', '#2a2028'), ('#8a6440', '#7c5e58'), ('#d8bd94', '#bba4a0'), ('#f3ead8', '#d8cede')]
OWL_SKIN = (OWL, 'fur', 'stone-fur-brown', 0.72, 2.2)


@fine
def owl():
    e, er = (0.0420, 0.098, 0.0610), 0.0260
    disc = both(ell((0.044, 0.092, 0.036), (0.056, 0.066, 0.040), (0, 24, 10)))
    f = blend(0.05, ell((0, 0.104, -0.020), (0.108, 0.098, 0.094)), ell((0, 0.030, -0.010), (0.092, 0.060, 0.080)), ell((0, -0.034, -0.004), (0.098, 0.046, 0.086)))
    f = blend(0.018, f, disc)
    f = carve(f, both(ell((0.044, 0.096, 0.094), (0.040, 0.044, 0.026), (0, 18, 6))), 0.016)
    f = blend(0.010, f, path([(0, 0.158, 0.060), (0, 0.112, 0.078), (0, 0.084, 0.080)], [0.014, 0.013, 0.012]))
    f = lids(f, e, er, 14, 0.0195, 0.0225)
    f = blend(0.012, f, both(path([(0.034, 0.166, 0.030), (0.066, 0.206, 0.016), (0.088, 0.252, -0.004)], [0.026, 0.018, 0.003])))
    f = f.shifted(lambda P: heads.tufts(P, 0.0065, 0.0095, 7, (0, -1, -0.4)) * np.clip(1 - 0.8 * ease(0.05, 0.075, P[:, 2]), 0, 1))
    rim = both(ell(e, er + 0.0030))

    def paint(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        r = np.sqrt(((x - 0.045) / 0.052) ** 2 + ((y - 0.094) / 0.062) ** 2)
        face = ease(1.05, 0.92, r) * ease(0.02, 0.05, z)
        ring = ease(0.86, 0.98, r) * ease(1.22, 1.08, r) * ease(0.0, 0.04, z)
        bars = 0.6 * np.sin(y * 190 + 3 * noise(P, 0.03, 4)) * (1 - face)
        k = (1.15 + bars) * (1 - face) + face * (2.75 - 0.55 * np.abs(np.sin(np.arctan2(y - 0.094, x - 0.045) * 11)) * ease(0.35, 0.9, r)) - 1.4 * ring
        return np.clip(k * (1 - 0.95 * np.clip(1 - np.maximum(np.abs(rim.d(P)) - 0.0012, 0) / 0.0040, 0, 1) * (z > e[2] - 0.01)), 0, 3)
    near = both(ell(e, er * 1.6))
    out = [('stone-fur-brown', mould(f, 0.0032, 4600, OWL, 'fur', paint, eps=0.0042, dear=lambda P: np.maximum(np.clip(1 - near.d(P) / 0.016, 0, 1) * 0.9, 0.6 * ease(0.0, 0.05, P[:, 2]))))]
    out += [eye((sg * e[0], e[1], e[2]), er, 'amber', (sg * 4, -2), 1.12, 0.46) for sg in (-1, 1)]
    beak = path(curve([(0, 0.092, 0.084), (0, 0.078, 0.106), (0, 0.054, 0.106)], 4), along([0.0130, 0.0115, 0.0020], 9))
    out.append(('stone-beak', mould(beak, 0.0024, 220, [('#3a2c18', '#30242a'), ('#d09a3c', '#b88a58')], 'wet', lambda P: ease(0.052, 0.090, P[:, 1]))))
    return out


CROW = [('#0b0c12', '#10121e'), ('#23273a', '#38426c'), ('#4a5c88', '#7c92dc')]
CROW_SKIN = (CROW, 'fur', 'stone-fur-black', 0.7, 0.8)


@fine
def crow():
    e, er = (0.0480, 0.114, 0.0480), 0.0215
    f = blend(0.05, ell((0, 0.108, -0.014), (0.080, 0.080, 0.090)), ell((0, 0.040, -0.008), (0.074, 0.062, 0.074)), ell((0, 0.092, 0.050), (0.042, 0.040, 0.044)))
    f = blend(0.010, f, both(path([(0.030, 0.136, 0.060), (0.060, 0.134, 0.030)], [0.010, 0.011])))
    f = lids(f, e, er, 42, 0.0112, 0.0150)
    f = f.shifted(lambda P: heads.tufts(P, 0.0070, 0.0105, 3, (0, -1, -0.8)) + 0.006 * ease(0.03, -0.02, P[:, 1]) * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 13))
    rim = both(ell(e, er + 0.0028))
    near = both(ell(e, er * 1.9))
    gloss = lambda P: np.clip((0.75 + 0.9 * noise(P, 0.016, 2) + 0.5 * ease(0.10, 0.18, P[:, 1])) * (1 - 0.9 * np.clip(1 - np.maximum(np.abs(rim.d(P)) - 0.001, 0) / 0.0035, 0, 1) * (P[:, 0] ** 2 > 0.0012)), 0, 2)
    out = [('stone-fur-black', mould(f, 0.0032, 3700, CROW, 'fur', gloss, eps=0.0042, dear=lambda P: np.maximum(np.clip(1 - near.d(P) / 0.016, 0, 1) * 0.9, 0.5 * ease(0.0, 0.05, P[:, 2]))))]
    out += [eye((sg * e[0], e[1], e[2]), er, 'amber', (sg * 26, 0), 0.92, 0.42) for sg in (-1, 1)]
    bill = [('#101016', '#0c0c14'), ('#3c3c46', '#3a3a50'), ('#7a7a84', '#7c7c98')]
    top = path(curve([(0, 0.112, 0.070), (0, 0.110, 0.130), (0, 0.096, 0.190), (0, 0.068, 0.226)], 5), along([0.0370, 0.0300, 0.0180, 0.0030], 16), ((1, 0, 0), 0.72))
    low = path(curve([(0, 0.080, 0.066), (0, 0.076, 0.130), (0, 0.072, 0.188)], 5), along([0.0250, 0.0170, 0.0040], 11), ((1, 0, 0), 0.75))
    out.append(('stone-beak', mould(top, 0.0032, 420, bill, 'wet', lambda P: np.clip(1.0 + 0.8 * ease(0.09, 0.125, P[:, 1]) + 0.3 * noise(P, 0.02, 3), 0, 2))))
    out.append(('stone-beak', mould(low, 0.0032, 240, bill, 'wet', lambda P: np.clip(0.5 + 0.3 * noise(P, 0.02, 3), 0, 2))))
    r = tkit.rng('crown')
    at = [np.array([0.050 * math.sin(a) * t, 0.182 - 0.02 * t * t, -0.030 - 0.060 * t * math.cos(a)]) for a, t in [(r.uniform(-1.3, 1.3), 0.3 + 0.8 * r.random()) for _ in range(16)]]
    out.append(('stone-fur-black', quills(at, [(q[0] * 4, 0.5, -1.0) for q in at], 0.055, 0.0085, CROW, 'crown', 'hair')))
    return out


def fan_tail(p):
    a = np.array(p.rig.bones['tail'][1]) / p.s
    rows = [[a + np.array([0.02 * u, 0.02, -0.04]) + (np.array([0.115 * u, -0.40 + 0.05 * abs(u) - 0.030 * (k % 2), -0.27]) * v) for v in np.linspace(0, 1, 5)] for k, u in enumerate(np.linspace(-1, 1, 11))]
    p.rest('tail', 'stone-fur-black', companions.sheet(rows, 0.010, CROW, lambda u, v: 0.4 + 0.9 * abs(math.sin(u * 15.7)) * v))


HOG = [('#3a271a', '#33262c'), ('#b08a62', '#93746c'), ('#ecd8b8', '#c8b2b4')]
HOG_SKIN = (HOG, 'fur', 'stone-fur-tan', 0.30, 1.2)
SPINE = [('#2a1d15', '#221a24'), ('#7a5c40', '#66505a'), ('#f0e2c4', '#d6c6d2')]


@fine
def hedgehog():
    e, er = (0.0430, 0.094, 0.0560), 0.0180
    f = blend(0.04, ell((0, 0.096, -0.014), (0.086, 0.078, 0.084)), path([(0, 0.082, 0.038), (0, 0.068, 0.092), (0, 0.070, 0.132)], [0.050, 0.028, 0.0135]), both(ell((0.046, 0.054, 0.022), (0.036, 0.032, 0.038))))
    f = blend(0.008, f, ell((0, 0.034, 0.070), (0.018, 0.010, 0.020)))
    f = lids(f, e, er, 28, 0.0125, 0.0165)
    f = carve(f, path(curve([(0.024, 0.0430, 0.080), (0.010, 0.0400, 0.106), (0, 0.0455, 0.116), (-0.010, 0.0400, 0.106), (-0.024, 0.0430, 0.080)], 3), 0.0012), 0.003)
    ears = [ear_leaf((sg * 0.070, 0.132, 0.004), 0.046, 0.050, 0.012, (-4, sg * 28, -sg * 40), True) for sg in (-1, 1)]
    neck = path([(0, -0.10, -0.040), (0, 0.04, -0.026)], [0.050, 0.054])
    f = blend(0.02, f, within(blend(0.03, neck, ell((0, -0.020, -0.012), (0.074, 0.050, 0.070))), slab((-1, -0.060, -1), (1, 1, 1)))).shifted(lambda P: heads.tufts(P, 0.0050, 0.0085, 9) * np.clip((0.05 - P[:, 2]) / 0.05, 0.08, 1))
    for leaf, _ in ears:
        f = blend(0.010, f, leaf)
    for _, cup in ears:
        f = carve(f, cup, 0.004)
    rim = both(ell(e, er + 0.0026))

    def paint(P):
        y, z = P[:, 1], P[:, 2]
        k = 0.72 + 0.35 * noise(P, 0.016, 2) + 0.8 * ease(0.066, 0.044, y) - 0.55 * ease(0.085, 0.125, z) * ease(0.05, 0.07, y) + 0.6 * ease(0.020, 0.0, np.abs(y - 0.118)) * ease(0.02, 0.05, z) - 0.75 * ease(0.022, -0.010, y)
        return np.clip(k * (1 - 0.92 * np.clip(1 - np.maximum(np.abs(rim.d(P)) - 0.001, 0) / 0.0035, 0, 1) * (z > e[2])), 0, 2)
    near = both(ell(e, er * 1.9))
    out = [('stone-fur-tan', mould(f, 0.0032, 4000, HOG, 'fur', paint, eps=0.0042, dear=lambda P: np.maximum(np.clip(1 - near.d(P) / 0.016, 0, 1) * 0.9, 0.55 * ease(0.0, 0.05, P[:, 2]))))]
    out += [eye((sg * e[0], e[1], e[2]), er, 'black', (sg * 14, 0), 1.1, 0.6) for sg in (-1, 1)]
    out.append(('stone-fur-black', mould(ell((0, 0.0745, 0.1430), (0.0115, 0.0095, 0.0090)), 0.0018, 160, heads.NOSE, 'wet', lambda P: ease(0.0, 0.012, P[:, 1] - 0.070))))
    roots, ways = [], []
    for k in range(150):                                             # from the brow back over the crown to the nape
        u = (k + 0.5) / 150
        up, a = 1 - 1.25 * u, k * 2.39996
        q = np.array([math.sin(a) * math.sqrt(max(0, 1 - up * up)), up, math.cos(a) * math.sqrt(max(0, 1 - up * up))])
        if q[2] > 0.42 - 0.35 * abs(q[0]) or q[1] < -0.25 and q[2] > -0.35:
            continue
        roots.append(np.array([0, 0.100, -0.018]) + q * [0.082, 0.078, 0.082])
        ways.append(q + [0, 0.22, -0.75])
    out.append(('stone-fur-brown', quills(roots, ways, 0.082, 0.0090, SPINE, 'hog')))
    return out


def spiny_back(p):
    """Its spines come through behind, over its clothes."""
    roots, ways = [], []
    for j in range(11):
        y = 1.45 - 0.048 * j
        for k in range(7):
            a = (k - 3 + 0.5 * (j % 2)) / 3.5 * 1.25
            roots.append(np.array([0.150 * p.b * math.sin(a), y, -0.128 * p.b * math.cos(a) - 0.010 - 0.020 * math.sin(math.pi * j / 10)]))
            ways.append((0.9 * math.sin(a), -0.95, -math.cos(a)))
    W = P_.turns(p.rig, p.pose)['chest'] @ np.diag([p.s, p.s, p.s, 1.0])
    p.hang('chest', 'stone-fur-brown', quills(roots, ways, 0.078, 0.0135, SPINE, 'back').xf(W))


FROG = [('#1f3a1c', '#16302e'), ('#5c8c38', '#3c7858'), ('#9cbc58', '#74ac84'), ('#efe6b4', '#cfd0b8')]
FROG_SKIN = (FROG, 'wet', 'stone-fur-green', 1.35, 2.4)


@fine
def frog():
    """Its mouth open, crying the news."""
    e, er = (0.0560, 0.150, 0.0330), 0.0260
    f = blend(0.05, ell((0, 0.086, -0.006), (0.104, 0.062, 0.092)), ell((0, 0.070, 0.050), (0.086, 0.040, 0.066)))
    f = blend(0.014, f, both(ell((0.054, 0.142, 0.020), (0.034, 0.032, 0.034))), both(ell((0.016, 0.098, 0.106), (0.010, 0.008, 0.008))))
    jaw = blend(0.03, ell((0, 0.012, 0.026), (0.082, 0.024, 0.066), (16, 0, 0)), ell((0, 0.000, -0.010), (0.080, 0.050, 0.064)))
    mouth = blend(0.01, ell((0, 0.036, 0.075), (0.070, 0.017, 0.055), (8, 0, 0)))
    f = lids(f, e, er, 26, 0.0165, 0.0235)
    f = blend(0.016, f, jaw)
    f = carve(f, mouth, 0.006)
    f = carve(f, both(ell((0.0155, 0.1010, 0.1150), (0.0028, 0.0028, 0.0050))), 0.002)
    neck = path([(0, -0.10, -0.034), (0, 0.02, -0.020)], [0.062, 0.070])
    f = blend(0.03, f, within(neck, slab((-1, -0.05, -1), (1, 1, 1))))
    warts = lambda P: 0.0022 * np.clip(noise(P, 0.012, 5) - 0.15, 0, 1) * ease(0.07, 0.11, P[:, 1])
    f = f.shifted(lambda P: -warts(P))
    rim = both(ell(e, er + 0.0030))

    def paint(P):
        y, z = P[:, 1], P[:, 2]
        k = 1.35 + 0.55 * noise(P, 0.022, 2) - 0.9 * np.clip(noise(P, 0.034, 8) * 2.2 - 0.7, 0, 1) * ease(0.06, 0.09, y) + 1.5 * ease(0.052, 0.022, y) * ease(-0.05, 0.02, z)
        inside = np.clip(1 - np.abs(mouth.d(P)) / 0.004, 0, 1) * ease(0.0, 0.03, z)
        return np.clip((k * (1 - 0.95 * inside)) * (1 - 0.92 * np.clip(1 - np.maximum(np.abs(rim.d(P)) - 0.001, 0) / 0.0035, 0, 1) * (z > e[2])), 0, 3)
    near = both(ell(e, er * 1.7))
    out = [('stone-fur-green', mould(f, 0.0034, 4000, FROG, 'wet', paint, eps=0.0044, dear=lambda P: np.maximum(np.clip(1 - near.d(P) / 0.016, 0, 1) * 0.9, 0.55 * ease(0.0, 0.05, P[:, 2]))))]
    out += [eye((sg * e[0], e[1], e[2]), er, 'amber', (sg * 14, 2), 1.05, 0.42) for sg in (-1, 1)]
    out.append(('stone-skin', mould(within(blend(0.01, ell((0, 0.026, 0.066), (0.040, 0.008, 0.052), (12, 0, 0))), slab((-1, -1, 0.0), (1, 1, 1))), 0.0042, 130, [('#7a2a30', '#6a2a40'), ('#d0686a', '#b8607c')], 'wet', lambda P: ease(0.0, 0.10, P[:, 2]))))
    return out


# -- what they wear and carry

def veil(p, cloth, size=1.0, tris=1500):
    """A mantle drawn over the head, open round the face, lying on the shoulders."""
    M = about_head(p, size)
    cap_ = blend(0.04, ell((0, 0.112, -0.018), (0.105, 0.108, 0.120)), ell((0, 0.020, -0.034), (0.106, 0.130, 0.102)))
    face = blend(0.02, ell((0, 0.075, 0.110), (0.064, 0.090, 0.110)), ell((0, -0.050, 0.120), (0.052, 0.100, 0.100)))
    f = cap_.shifted(lambda P: -P_.creases(P, 0.060, 0.0060, 31, (1.0, 0.35, 0.6)))
    f = carve(within(f, slab((-1, -0.105, -1), (1, 1, 1)), 0.006), face, 0.010)
    p.rig.add('head', P_.mat(cloth), mould(f, 0.0092, tris, CLOTH[cloth], 'weave', lambda P: np.clip(0.75 + 0.8 * noise(P * np.array([1, 0.4, 0.7], dtype=F32), 0.03, 6), 0, 1)).xf(M))


def helmet(p, size=1.0, plume='red', metal=STEEL, horned=False):
    M = about_head(p, size)
    bowl = blend(0.02, ell((0, 0.122, -0.012), (0.097, 0.099, 0.114)), path([(0, 0.215, -0.012), (0, 0.232, -0.012)], [0.020, 0.013]))
    f = within(bowl, Field(lambda P: 0.118 - 0.075 * ease(0.02, -0.05, P[:, 2]) - P[:, 1], bowl.lo, bowl.hi), 0.004)
    brim = both(path(curve([(0, 0.122, 0.104), (0.060, 0.120, 0.078), (0.094, 0.112, 0.010), (0.088, 0.060, -0.066), (0, 0.040, -0.122)], 5), 0.0072, ((0, 1, 0), 0.6)))
    guard = path(curve([(-0.080, 0.036, -0.082), (0, 0.022, -0.128), (0.080, 0.036, -0.082)], 5), 0.020, ((0, 1, 0), 0.30))
    f = blend(0.006, f, brim, guard)
    if not horned:
        cheek = both(within(ell((0.080, 0.052, 0.030), (0.015, 0.070, 0.036), (0, -14, 6)), slab((0, -0.012, -0.1), (1, 0.128, 0.1), 0.004)))
        f = blend(0.004, f, cheek)
    ridge = lambda P: np.clip(0.95 + 0.7 * noise(P, 0.05, 3) + 0.6 * ease(0.16, 0.21, P[:, 1]) - 0.5 * ease(0.13, 0.115, P[:, 1]), 0, 2)
    p.rig.add('head', 'stone-iron', mould(f, 0.0040, 1500, metal, 'metal', ridge, ((lambda P: 0.0045 - np.abs(brim.d(P.astype(F32))), 1.9),)).xf(M))
    if plume:
        arc = [(0, 0.236 + 0.036 * math.cos(1.25 * t) - 0.036, 0) for t in (0,)]
        arc = curve([(0, 0.168, 0.122), (0, 0.238, 0.088), (0, 0.272, 0.010), (0, 0.250, -0.078), (0, 0.168, -0.140), (0, 0.090, -0.158)], 6)
        brush = path(arc, along([0.022, 0.036, 0.040, 0.040, 0.036, 0.022], len(arc)), ((1, 0, 0), 0.62)).shifted(lambda P: 0.0085 * np.abs(np.sin(np.arctan2(P[:, 1] - 0.10, P[:, 2] + 0.01) * 34 + 2 * noise(P, 0.02))) - 0.004)
        p.rig.add('head', 'stone-cloth-' + plume, mould(brush, 0.0085, 1000, [CLOTH[plume][0], CLOTH[plume][1]], 'longfur', lambda P: np.clip(0.25 + 0.9 * noise(P, 0.012, 3) + 7 * (np.linalg.norm(P - np.array([0, 0.10, -0.01], dtype=F32), axis=1) - 0.13), 0, 1)).xf(M))


def cuirass(p, trunk, metal=STEEL):
    """Hoops of plate about the body, and over the shoulders."""
    s, b = p.s, p.b
    U = P_.turns(p.rig, p.pose)['chest'] @ np.diag([s, s, s, 1.0])

    def about(y, a, off):
        """How far out the body is at a height, round it, and off more: in the chest's own frame."""
        r = np.linspace(0.02, 0.34, 65)
        Q = np.stack([r * math.sin(a), np.full(65, y), r * math.cos(a)], axis=1)
        d = trunk.d((Q @ U[:3, :3].T + U[:3, 3]).astype(F32)) / s
        out = r[int(np.argmax(d > 0))] if (d > 0).any() else 0.2
        return (out + off) * math.sin(a), y, (out + off) * math.cos(a)
    turn_ = np.linspace(-math.pi, math.pi, 27)[:-1]
    for k in range(7):                                                  # hoops, each lapping the one under it
        low, high = 1.022 + 0.055 * k, 1.022 + 0.055 * (k + 1) + 0.010
        roomy = 0.026 + 0.022 * ease(1.17, 1.04, low)                   # the tunic is bloused over its belt
        ring = np.array([[about(min(y, 1.40), a, roomy + o) for y, o in ((low, 0.017), (low + 0.028, 0.014), (high, 0.002))] for a in turn_])
        ring = 0.25 * np.roll(ring, 1, axis=0) + 0.5 * ring + 0.25 * np.roll(ring, -1, axis=0)
        V, n = ring.reshape(-1, 3), len(ring)
        F_ = np.array([f for i in range(n) for j in range(2) for a, b in ((3 * i + j, 3 * ((i + 1) % n) + j),) for f in ((a, b, b + 1), (a, b + 1, a + 1))])
        N = V * [1.0, 0.0, 1.0]
        N = N / np.linalg.norm(N, axis=1)[:, None] + np.tile([[0, -0.45, 0], [0, 0.10, 0], [0, 0.35, 0]], (n, 1))      # rolled at its foot
        N = (N / np.linalg.norm(N, axis=1)[:, None])
        K = np.tile([0.55, 1.75, 0.55], n) * np.repeat(0.82 + 0.18 * np.cos(4 * turn_), 3)
        p.hang('chest', 'stone-iron', Skin(V, F_, N[F_].reshape(-1, 3), K[F_].ravel(), metal, 'metal').xf(U))
    for side in 'LR':
        a = np.array([abs(p.j('upperarm.' + side)[0]), *p.j('upperarm.' + side)[1:]])
        dome = lambda y: 0.108 * math.sqrt(max(0.02, 1 - ((y + 0.010) / 0.088) ** 2))      # noqa: E731
        V, K, n = [], [], 16
        for low, high in ((0.052, 0.077), (0.022, 0.060), (-0.010, 0.030), (-0.044, -0.002)):      # lames, each lapping the next
            for y, r_, k in ((low, dome(low) + 0.008, 0.5), (0.6 * low + 0.4 * high, dome(0.6 * low + 0.4 * high) + 0.007, 1.8), (high, dome(high), 0.6)):
                V += [(a[0] + 0.018 + r_ * 0.96 * math.sin(2 * math.pi * i / n), a[1] + y, a[2] + r_ * math.cos(2 * math.pi * i / n)) for i in range(n)]
                K += [k] * n
        V = np.array(V)
        F_ = np.array([f for b_ in range(4) for j in range(2) for i in range(n) for q in ((3 * b_ + j) * n,) for t in ((i + 1) % n,) for f in ((q + i, q + t, q + n + t), (q + i, q + n + t, q + n + i))])
        N = (V - [a[0] + 0.018, a[1] - 0.010, a[2]]) * [1.0, 1.25, 1.0]
        N = N / np.linalg.norm(N, axis=1)[:, None] + np.repeat(np.tile([[0, -0.40, 0], [0, 0.0, 0], [0, 0.45, 0]], (4, 1)), n, axis=0)
        N /= np.linalg.norm(N, axis=1)[:, None]
        if side == 'R':
            V, N, F_ = V * [-1, 1, 1], N * [-1, 1, 1], F_[:, ::-1]
        p.rest('upperarm.' + side, 'stone-iron', Skin(V, F_, N[F_].reshape(-1, 3), np.array(K)[F_].ravel(), metal, 'metal'))
    x = [p.u('chest', path([(sg * 0.055, 1.05 + 0.052 * k, 0.142 * b), (sg * 0.020, 1.05 + 0.052 * k, 0.146 * b)], 0.0052)) for sg in (-1, 1) for k in range(6)]
    p.hang('chest', 'stone-bronze', mould(blend(0.0, *x), 0.0044 * s, 330, GOLD, 'metal', lambda P: np.full(len(P), 0.8)))
    straps = []
    for k in range(17):                                              # the leathers under the belt
        t = 2 * math.pi * k / 17
        q = lambda y, out: (math.sin(t) * (0.168 * b + out), y, math.cos(t) * (0.140 * b + out))
        side_ = np.array([math.cos(t), 0, -math.sin(t)])
        rows = [np.array(q(y, out)) for y, out in ((1.02, 0.040), (0.95, 0.060), (0.88, 0.078), (0.80, 0.092), (0.76, 0.098))]
        straps.append(companions.sheet([[(c + side_ * w * 0.024) * s for w in (-1, 0, 1)] for c in rows], 0.008 * s, CLOTH['leather'], lambda u, v: 0.65 + 0.35 * abs(2 * v - 1) if u < 0.7 else 2.0))
    W = P_.turns(p.rig, p.pose)['pelvis']
    for g in straps:
        p.hang('pelvis', 'stone-cloth-brown', g.xf(W))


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
    return [('stone-cloth-red', face.xf(M)), ('stone-bronze', mould(metal, 0.0062, 1300, boss, 'metal', lambda P: np.clip(0.7 + 0.5 * noise(P, 0.04, seed), 0, 1)).xf(M))]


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
    p.hang('chest', P_.mat(cloth), mould(hood, 0.0056, 850, CLOTH[cloth], 'weave', lambda P: np.clip(0.75 + 0.35 * np.sin((P[:, 1] + 0.42 * np.abs(P[:, 0])) * 118) * ease(0.13, 0.09, P[:, 1]), 0, 1)).xf(M))
    if mouse:
        f = blend(0.02, ell((0, 0.180, 0.006), (0.055, 0.056, 0.052)), path([(0, 0.168, 0.040), (0, 0.160, 0.076)], [0.026, 0.0085]))
        for sg in (-1, 1):
            f = blend(0.004, f, ell((sg * 0.036, 0.226, 0.048), (0.019, 0.021, 0.007), (-34, sg * 10, -sg * 16)))
        shut = both(path(curve([(0.014, 0.186, 0.054), (0.026, 0.180, 0.053), (0.038, 0.186, 0.044)], 4), 0.0020))
        f = carve(f, shut, 0.002)
        p.hang('chest', 'stone-fur-grey', mould(f, 0.0030, 1100, heads.FUR['mouse'], 'fur', lambda P: np.clip(1.25 + 0.6 * ease(0.170, 0.150, P[:, 1]) - 1.1 * np.clip(1 - np.maximum(shut.d(P), 0) / 0.0028, 0, 1), 0, 2), dear=lambda P: np.clip(1 - shut.d(P) / 0.012, 0, 1)).xf(M))
        p.hang('chest', 'stone-skin', mould(ell((0, 0.163, 0.0855), (0.0058, 0.0048, 0.0045)), 0.0014, 60, heads.PINK, 'wet', lambda P: np.full(len(P), 0.8)).xf(M))
        return
    f = blend(0.02, ell((0, 0.186, 0.004), (0.055, 0.060, 0.056)), both(ell((0.024, 0.160, 0.030), (0.022, 0.020, 0.024))), ell((0, 0.142, 0.036), (0.014, 0.012, 0.014)))
    f = blend(0.006, f, ell((0, 0.172, 0.059), (0.0105, 0.0095, 0.0110)), ell((0, 0.156, 0.054), (0.0140, 0.0075, 0.0090)))
    shut = both(path(curve([(0.011, 0.1840, 0.060), (0.021, 0.1800, 0.0595), (0.031, 0.1840, 0.0530)], 4), 0.0016))
    f = carve(blend(0.006, f, both(ell((0.021, 0.187, 0.050), (0.012, 0.008, 0.010)))), shut, 0.002)
    lips = path([(-0.008, 0.156, 0.0605), (0.008, 0.156, 0.0605)], 0.0030)
    p.hang('chest', 'stone-skin', mould(f, 0.0026, 2100, heads.SKINS['a'], 'skin', lambda P: np.clip(1.12 + 0.35 * np.clip(1 - np.linalg.norm((np.abs(P) - np.array([0.030, 0.162, 0.045], dtype=F32)), axis=1) / 0.022, 0, 1) + 0.3 * np.clip(1 - np.maximum(lips.d(P), 0) / 0.004, 0, 1) - 0.8 * np.clip(1 - np.maximum(shut.d(P), 0) / 0.0030, 0, 1), 0, 2), dear=lambda P: np.clip(1 - shut.d(P) / 0.012, 0, 1)).xf(M))


def straw_hat(p, size=1.0, tilt=-8):
    M = about_head(p, size) @ place(0, 0.158, -0.012) @ tkit.rot('x', tilt)
    d = lambda P: np.linalg.norm(P[:, [0, 2]], axis=1)
    f = blend(0.02, within(ell((0, 0.0, 0), (0.096, 0.086, 0.106)), slab((-1, 0, -1), (1, 1, 1))), Field(lambda P: np.maximum(np.abs(P[:, 1] + 0.10 * np.maximum(d(P) - 0.10, 0) ** 1.0 * 1.3 - 0.004 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 3)) - 0.0085, d(P) - 0.205) * 0.8, [-0.22, -0.05, -0.22], [0.22, 0.03, 0.22]))
    f = carve(f, ell((0, -0.012, 0), (0.086, 0.080, 0.096)), 0.003)
    p.rig.add('head', 'stone-thatch', mould(f, 0.0085, 1700, STRAW, 'weave', lambda P: np.clip(1.15 + 0.5 * noise(P, 0.05, 2) - 0.8 * ease(0.02, -0.01, P[:, 1]) * ease(0.12, 0.10, d(P)), 0, 2), ((lambda P: np.minimum(0.019 - np.abs(P[:, 1] - 0.020), 0.112 - d(P)), 0.0),)).xf(M))


def satchel(p, side=-1):
    s, b = p.s, p.b
    strap = curve([(side * 0.140 * b, 1.492, 0.020), (side * 0.095 * b, 1.420, 0.125 * b), (side * 0.03, 1.31, 0.158 * b), (-side * 0.13 * b, 1.10, 0.148 * b), (-side * 0.200 * b, 0.96, 0.040)], 6)
    back = curve([(side * 0.140 * b, 1.492, 0.020), (side * 0.11, 1.42, -0.115), (-side * 0.10 * b, 1.15, -0.150), (-side * 0.200 * b, 0.96, -0.030)], 6)
    f = blend(0.0, p.u('spine', path(strap, 0.0155, ((0, 0, 1), 0.35))), p.u('spine', path(back, 0.0155, ((0, 0, 1), 0.35))))
    bag = p.u('spine', slab((-side * 0.235 * b - 0.045, 0.74, -0.13), (-side * 0.235 * b + 0.045, 0.98, 0.13), 0.030))
    flap = p.u('spine', within(slab((-side * 0.235 * b - 0.054, 0.83, -0.136), (-side * 0.235 * b + 0.054, 0.988, 0.136), 0.030), slab((-1, 0.80, -1), (1, 2, 1))))
    p.hang('spine', 'stone-cloth-brown', mould(blend(0.002, f, bag, flap), 0.0068 * s, 1000, CLOTH['leather'], 'hide', lambda P: np.clip(0.85 + 0.5 * noise(P, 0.05, 2), 0, 1.4), ((lambda P: 0.006 * s - np.abs(P[:, 1] - 0.836 * s) if True else 0, 2.0),)))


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
    ramp = [('#8a8890', '#6c6a80'), ('#f0ece2', '#cfc8dc')]
    M = place(*at, yaw, size)
    wing = lambda P: np.clip(0.92 + 0.25 * noise(P, 0.02, 2) - 0.75 * np.clip(np.sin(P[:, 2] * 120 + P[:, 1] * 60), 0, 1) * ease(0.045, 0.06, np.abs(P[:, 0])) * ease(-0.02, -0.06, P[:, 2]), 0, 1)
    p.hang(bone, 'stone-fur-white', mould(f, 0.0068, 1500, ramp, 'fur', wing).xf(M))
    bill = b(0.0, q([(0, 0.220, 0.128), (0, 0.211, 0.153)], [0.009, 0.003]), both(q([(0.022, 0.05, 0.012), (0.024, 0.004, 0.018), (0.026, 0.004, 0.044)], [0.007, 0.006, 0.005])))
    p.hang(bone, 'stone-beak', mould(bill, 0.0038, 200, [('#8a4a3a', '#7a4a50'), ('#d88a70', '#b88088')], 'plain', lambda P: np.full(len(P), 0.8)).xf(M))
    p.hang(bone, 'stone-eye', shell(join(*[tkit.ball(0.0056, (sg * 0.0275, 0.231, 0.112), 1) for sg in (-1, 1)]), [('#140c0a', '#0c0810')], 'eye').xf(M))


# -- the poses each pair shares

def at_ease(p, out=11):
    p.pose.update({'foot.L': (0, out, 0), 'foot.R': (0, -out, 0), 'thigh.L': (-2, 0, 3), 'thigh.R': (2, 0, -3)})


def watch(p):
    """Spear upright in the right hand, the left on the shield's rim."""
    at_ease(p, 14)
    s = p.s
    rests(p, 'R', (-0.40 * s, 1.17 * s, 0.215 * s), (-GRIP[0], GRIP[1], GRIP[2]), [((0, 0, 1), (0, 1, 0), 1.2), ((0, -1, 0), (0.15, -0.05, 1), 0.4)], elbow=(-0.36 * s, 1.08 * s, -0.10 * s))
    rests(p, 'L', (0.42 * s, 1.075 * s, 0.215 * s), (-0.018, -0.088, 0.0), [((-1, 0, 0), (-0.15, -1, 0.1), 0.9), ((0, -1, 0), (0.1, -0.25, 1), 0.7)], elbow=(0.40 * s, 1.14 * s, -0.10 * s))


def guard_day():
    p = Person('guard-d', h=1.80, bulk=1.08)
    watch(p)
    p.pose['head'] = (0, 0, 0)
    P_.person(p, ('human', dict(skin='c', hair='black', cut='none', beard='stubble', years=34, nose=1.15, jaw=1.08, brow=1.1, smile=0.2)), {'L': 'relax', 'R': 'grip'}, 'tunic', 'red', girth=1.12, sash='leather', hem=0.56)
    mantle(p, 'red')
    cuirass(p, P_.body(p))
    helmet(p)
    s = p.s
    spear(p, -0.40 * s, 0.215 * s, 2.25)
    for m, g in shield((0.42 * s, 0.0, 0.17 * s), 6, 1.035 * s, 0.62, [CLOTH['red'][0], CLOTH['red'][1], ('#c04a34', '#a04050')], GOLD, 3):
        p.hang('pelvis', m, g)
    return p


def guard_night():
    p = Person('guard-n', h=1.84, bulk=1.14)
    watch(p)
    trunk = folk(p, KIN_SKIN, kin(), {'L': 'relax', 'R': 'grip'}, 'tunic', 'violet', girth=1.18, cape='violet', head_size=1.16, hem=0.56)
    cuirass(p, trunk, [('#2a2420', '#241c30'), ('#8a6a3a', '#7a5a78'), ('#e8c880', '#d0b0c8')])
    kin_tail(p)
    s = p.s
    spear(p, -0.40 * s, 0.215 * s, 2.35, axe=True)
    for m, g in shield((0.42 * s, 0.0, 0.17 * s), 6, 1.035 * s, 0.62, [CLOTH['violet'][0], CLOTH['violet'][1], ('#8a5ac8', '#9a68e0')], GOLD, 3, moon=True):
        p.hang('pelvis', m, g)
    return p


def sums(p):
    """At the toll's table: the left hand holds the ledger open, the right writes in it."""
    seated(p, ((9, 6), (-9, -6)), (14, 0, 0))
    p.pose.update({'chest': (9, 0, 0), 'head': (8, -3, 0)})
    aim = [((0, -1, 0), (0.22, -0.46, 0.86), 0.8)]
    both_ends(p, 'R', (((-0.115, 0.862, 0.565), (-PINCH[0], PINCH[1], PINCH[2]), aim), {}), (((-0.045, 0.862, 0.575), (-PINCH[0], PINCH[1], PINCH[2]), aim), {}))
    rests(p, 'L', (0.185, 0.846, 0.560), (-0.018, -0.095, 0.0), [((-1, 0, 0), (-0.1, -1, 0.0), 0.9), ((0, -1, 0), (-0.35, -0.1, 0.93), 0.7)], elbow=(0.36, 0.90, 0.22))


def pen(p):
    q = tube([(0, 0, -0.030), (0, 0, 0.115)], [0.0022, 0.0052], 6)
    held(p, 'R', 'stone-timber', turn(q, 'x', -72), [('#2a1a10', '#20161c'), ('#e8dcc0', '#c8bcd0')], 'plain', 0.9, at=(-0.064, -0.124, 0.036))


def toll_day():
    p = Person('toll-d', bulk=1.12, lift=0.44 - 0.845)
    sums(p)
    P_.person(p, ('human', dict(skin='a', hair='grey', cut='fringe', beard='full', years=60, iris='brown', nose=1.3, wide=1.08, look=(0, -8))), {'L': 'flat', 'R': 'pinch'}, 'lap', 'blue', girth=1.12, belly=1.0, sash='red', shoe='boot')
    pen(p)
    return p


def toll_night():
    p = Person('toll-n', h=1.62, bulk=1.12, lift=0.44 - 0.845 * 1.62 / 1.72)
    sums(p)
    folk(p, OWL_SKIN, owl(), {'L': 'flat', 'R': 'pinch'}, 'lap', 'green', girth=1.08, belly=0.8, head_size=1.28, sash='red', sleeves=1.78)
    pen(p)
    return p


def send(p, h):
    """The left fist up with a bird on it, the right with the letters."""
    at_ease(p, 10)
    p.pose.update({'head': (-3, 14, 0), 'chest': (0, 4, 0)})
    aim = [((-1, 0, 0), (-0.2, -1.0, 0.0), 0.5), ((0, -1, 0), (-0.55, 0.10, 0.80), 0.7)]
    both_ends(p, 'L', (((0.20 * h, 1.30 * h, 0.36 * h), (-0.02, -0.09, 0.0), aim), dict(elbow=(0.31 * h, 1.12 * h, 0.10 * h))), (((0.20 * h, 1.36 * h, 0.37 * h), (-0.02, -0.09, 0.0), aim), {}))
    rests(p, 'R', (-0.20 * h, 1.06 * h, 0.26 * h), (-GRIP[0], GRIP[1], GRIP[2]), [((0, 0, 1), (0.25, 1, 0.25), 0.8), ((0, -1, 0), (0.5, 0.05, 0.85), 0.5)], elbow=(-0.31 * h, 1.10 * h, -0.02))


def perch(p):
    return p.at('hand.L', -0.02, -0.088, 0.0) + np.array([0, 0.036, 0])


def post_day():
    p = Person('post-d', h=1.66, bulk=0.95)
    send(p, p.s)
    P_.person(p, ('human', dict(skin='b', hair='black', cut='curls', years=19, iris='brown', nose=0.95, smile=0.8)), {'L': 'cup', 'R': 'grip'}, 'tunic', 'ochre', girth=0.96, shoe='boot', sash='leather')
    satchel(p)
    letters(p, 'R', GRIP)
    bird(p, 'hand.L', perch(p), -70, size=0.92)
    return p


def post_night():
    p = Person('post-n', h=1.58, bulk=0.98)
    send(p, p.s)
    folk(p, CROW_SKIN, crow(), {'L': 'cup', 'R': 'grip'}, 'tunic', 'teal', girth=0.92, cape='red', head_size=1.20, sleeves=1.72, hood=False)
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
    """people.py's apron, at the triangles it was made for: at a fifth of them its straps came apart."""
    was, sculpt.LEVEL = sculpt.LEVEL, 0.37
    trunk = P_.body(p, belly)
    P_.apron(p, 'leather', trunk.fat(0.013 * p.s))
    p.rig.parts.pop()                                                   # its straps, which the blouse of the tunic hid but for two ends: over both shoulders and crossed behind instead
    b = p.b
    cross = [p.u('chest', path(curve([(0.085 * g * b, 1.33, 0.150 * b), (0.098 * g * b, 1.440, 0.085), (0.092 * g * b, 1.492, -0.010), (0.045 * g * b, 1.360, -0.150 * b), (-0.050 * g * b, 1.190, -0.158 * b), (-0.090 * g * b, 1.070, -0.140 * b)], 5), 0.0165)) for g in (-1, 1)]
    strap = within(blend(0.0, *cross), trunk.fat(0.058 * p.s), 0.004)
    p.hang('chest', P_.mat('leather'), mould(strap, 0.0060 * p.s, 420, CLOTH['leather'], 'hide', lambda P: np.full(len(P), 0.6)))
    sculpt.LEVEL = was


def knife(p):
    blade = join(prism([(-0.003, 0.05), (0.003, 0.05), (0.003, 0.17), (-0.003, 0.17)], -0.013, 0.013, 'z', 0.001))
    held(p, 'R', 'stone-iron', turn(blade, 'x', 90), STEEL, 'metal', 1.7)
    held(p, 'R', 'stone-timber', tube([(0, 0, -0.055), (0, 0, 0.055)], 0.0115, 8), WOOD, 'wood', 0.7)


def gardener_day():
    p = Person('gardener-d', h=1.64, bulk=0.98)
    prune(p, p.s, 1.12)
    P_.person(p, ('human', dict(skin='c', hair='grey', cut='crop', years=57, iris='grey', nose=1.05, jaw=0.95, smile=0.7, look=(0, -4))), {'L': 'pinch', 'R': 'grip'}, 'tunic', 'green', girth=1.0, shoe='boot', belly=0.3, sleeves=0.80)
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
    P_.person(p, ('human', dict(skin='a', hair='brown', cut='none', years=27, iris='brown', nose=0.72, jaw=0.84, brow=0.62, wide=0.96, smile=0.75, look=(8, -14))), {'L': 'cup', 'R': 'flat'}, 'long', 'cream', girth=0.86, sash='violet', sleeves=0.92, shoe='boot')
    mantle(p, 'violet')
    veil(p, 'cream', tris=2200)
    child(p, (0.055 * p.s, 1.185 * p.s, 0.232 * p.s), (1.0, 0.22, -0.06), 'ochre')
    return p


def mother_night():
    p = Person('mother-n', h=1.18, bulk=0.96)
    cradle(p, p.s)
    P_.person(p, ('mouse', dict(look=(6, -12))), {'L': 'cup', 'R': 'flat'}, 'long', 'red', girth=0.92, head_size=1.36, sash='leather', sleeves=0.72, hem=0.15)
    mantle(p, 'blue')
    child(p, (0.055 * p.s, 1.190 * p.s, 0.240 * p.s), (1.0, 0.22, -0.06), 'ochre', mouse=True)
    return p


def proclaim(p, h):
    """On the block, head up: the left hand has the roll, a finger of the right goes down its lines."""
    at_ease(p, 13)
    p.pose.update({'spine': (-4, 0, 0), 'chest': (-3, 0, 0), 'head': (-6, 0, 0), 'thigh.L': (-10, 0, 3), 'shin.L': (8, 0, 0)})
    aim = [((0, -1, 0), (0.93, 0.18, -0.12), 0.9), ((1, 0, 0), (0.05, -0.45, -0.88), 0.5)]
    y = p.lift
    both_ends(p, 'R', (((0.085 * h, 1.105 * h + y, 0.385 * h), (0.0, -0.085, 0.0), aim), dict(elbow=(-0.27 * h, 1.04 * h + y, 0.14 * h))), (((0.090 * h, 1.045 * h + y, 0.390 * h), (0.0, -0.085, 0.0), aim), {}))
    rests(p, 'L', (0.235 * h, 1.13 * h + y, 0.33 * h), GRIP, [((0, 0, 1), (0.05, 1, 0.1), 0.9), ((0, -1, 0), (-0.45, 0.05, 0.9), 0.5)], elbow=(0.32 * h, 1.06 * h + y, 0.02))


def roll(p):
    """An open roll in the left hand, its foot curling."""
    g = p.at('hand.L', *GRIP)
    rows = []
    for u in np.linspace(-0.5, 0.5, 7):
        col = [g + np.array([0.20 * u + 0.05, 0.10, 0.005 + 0.010 * math.cos(3 * u)])] + [g + np.array([0.20 * u + 0.05, 0.10 - 0.36 * t, 0.012 + 0.030 * math.sin(3.0 * t) + 0.010 * math.cos(3 * u)]) for t in (0.25, 0.5, 0.75, 0.92)] + [g + np.array([0.20 * u + 0.05, -0.255, 0.045]), g + np.array([0.20 * u + 0.05, -0.235, 0.062])]
        rows.append(col)
    p.hang('hand.L', 'stone-cloth-cream', companions.sheet(rows, 0.003, CREAM, lambda u, v: 1.0))
    lines = []
    r = tkit.rng('roll')
    for k in range(11):
        t = 0.12 + 0.066 * k
        z = 0.012 + 0.030 * math.sin(3.0 * t)
        for sg in (1, -1):
            w = 0.075 * (0.7 + 0.3 * r.random())
            lines.append(tube([g + np.array([0.05 - w, 0.10 - 0.36 * t, z + 0.008 + sg * 0.0035]), g + np.array([0.05 + w * r.random(), 0.10 - 0.36 * t, z + 0.008 + sg * 0.0035])], 0.0024, 3))
    p.hang('hand.L', 'stone-dark', shell(join(*lines), [('#2a1a14', '#20161e')], 'plain'))
    p.hang('hand.L', 'stone-timber', shell(tube([g + np.array([-0.07, 0.105, 0.005]), g + np.array([0.17, 0.105, 0.005])], 0.0105, 8), WOOD, 'wood', 0.8))


def crier_day():
    p = Person('crier-d', h=1.74, bulk=1.02, lift=0.30)
    proclaim(p, p.s)
    P_.person(p, ('human', dict(skin='a', hair='brown', cut='curls', beard='short', years=42, iris='green', nose=1.1, smile=0.9)), {'L': 'grip', 'R': 'point'}, 'tunic', 'cream', girth=1.02, sash='red', shoe='boot', belly=0.3)
    mantle(p, 'teal')
    roll(p)
    return p


def crier_night():
    p = Person('crier-n', h=1.40, bulk=1.06, lift=0.30)
    proclaim(p, p.s)
    folk(p, FROG_SKIN, frog(), {'L': 'grip', 'R': 'point'}, 'tunic', 'cream', girth=0.96, belly=1.0, sash='red', cape='violet', head_size=1.42, sleeves=0.80, hem=0.44, hood=False, shoe='boot')
    roll(p)
    return p


# -- asleep on the bench

TABBY = [('#6a3414', '#4a2c2c'), ('#d08038', '#9a6448'), ('#f3dcb4', '#c8b0b4')]
DRAKE = [('#3a0c14', '#34101e'), ('#a02c2c', '#983444'), ('#d86a40', '#cc6a62'), ('#ecc068', '#dcb274')]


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
    fur = lambda f, d=0.0075: f.shifted(lambda P: heads.tufts(P, d, 0.013, 5, (0.4, -1, 0.2)))
    r.add('chest', 'stone-fur-fox', mould(fur(within(blend(0.02, body, paws), slab((-1, 0.002, -1), (1, 1, 1)))), 0.0062, 2800, TABBY, 'fur', coat, eps=0.009))
    r.add('tail', 'stone-fur-fox', mould(fur(path(line, along([0.026, 0.027, 0.026, 0.022], len(line)))), 0.0056, 760, TABBY, 'fur', lambda P: np.clip(1.1 - 0.9 * np.clip(np.sin((P[:, 0] - P[:, 2]) * 95) * 1.5 - 0.2, 0, 1) + 0.9 * ease(-0.06, -0.12, P[:, 0]), 0, 2)))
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
    r.add('head', 'stone-fur-fox', mould(f, 0.0040, 2600, TABBY, 'fur', look, eps=0.0052, dear=lambda P: np.clip(1 - shut.d(P) / 0.02, 0, 1) * 0.9).xf(H))
    r.add('head', 'stone-skin', mould(ell((0, 0.0475, 0.1080), (0.0090, 0.0062, 0.0062)), 0.0022, 80, heads.PINK, 'wet', lambda P: np.full(len(P), 0.8)).xf(H))
    return r


def drake_asleep():
    r = curl('sleeper-n')
    ring = [(0.180 * math.sin(a), 0.092, 0.095 * math.cos(a) - 0.012) for a in np.linspace(-0.85, -4.7, 9)]
    scales = lambda P: -0.0030 * np.abs(np.sin(P[:, 0] * 120 + P[:, 1] * 60) * np.sin(P[:, 0] * 60 - P[:, 2] * 120))
    hide = lambda P: np.clip(1.15 - 0.75 * ease(0.12, 0.17, P[:, 1]) + 1.7 * ease(0.055, 0.020, P[:, 1]) + 0.5 * noise(P, 0.04, 2), 0, 3)
    body = blend(0.03, path(curve(ring, 3), along([0.050, 0.066, 0.080, 0.090, 0.092, 0.092, 0.086, 0.074, 0.058], 25)), ell((0.150, 0.070, 0.040), (0.074, 0.070, 0.080)))
    body = blend(0.03, body, ell((0.02, 0.045, 0.02), (0.130, 0.050, 0.085)))
    neck = path(curve([(-0.165, 0.090, 0.055), (-0.205, 0.075, 0.130), (-0.150, 0.052, 0.200), (-0.060, 0.045, 0.222)], 5), along([0.052, 0.044, 0.038, 0.036], 16))
    feet = blend(0.008, path([(0.10, 0.030, 0.105), (0.02, 0.024, 0.140)], [0.030, 0.024]), *[path([(0.02, 0.022, 0.140), (-0.025, 0.014, 0.128 + 0.018 * k)], [0.014, 0.008]) for k in (0, 1, 2)])
    r.add('chest', 'stone-scale-red', mould(within(blend(0.02, body, neck, feet), slab((-1, 0.002, -1), (1, 1, 1))).shifted(scales), 0.0066, 3400, DRAKE, 'scale', hide, eps=0.008))
    line = curve([(0.200, 0.045, 0.060), (0.215, 0.034, 0.170), (0.120, 0.028, 0.262), (-0.030, 0.026, 0.292), (-0.170, 0.024, 0.262)], 6)
    r.add('tail', 'stone-scale-red', mould(path(line, along([0.044, 0.034, 0.026, 0.020, 0.012], len(line))).shifted(scales), 0.0060, 760, DRAKE, 'scale', hide))
    fin = [('#4a0f1c', '#44122a'), ('#c04a34', '#b84a50'), ('#f0a050', '#e89060')]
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
    f = carve(f, both(path(curve([(0.010, -0.012, 0.206), (0.032, -0.008, 0.170), (0.054, 0.002, 0.090), (0.070, 0.018, 0.040)], 4), 0.0020)), 0.004)
    r.add('head', 'stone-scale-red', mould(f.shifted(lambda P: 0.7 * scales(P)), 0.0046, 2100, DRAKE, 'scale', lambda P: np.clip(1.2 - 0.7 * ease(0.06, 0.09, P[:, 1]) + 1.4 * ease(0.010, -0.018, P[:, 1]) + 0.4 * noise(P, 0.04, 3) - 1.4 * np.clip(1 - np.maximum(shut.d(P), 0) / 0.0035, 0, 1), 0, 3), dear=lambda P: np.clip(1 - shut.d(P) / 0.02, 0, 1) * 0.9).xf(H))
    for sg in (-1, 1):
        horn = curve([(sg * 0.040, 0.082, -0.040), (sg * 0.056, 0.122, -0.092), (sg * 0.060, 0.176, -0.130)], 5)
        r.add('head', 'stone-horn', mould(path(horn, np.linspace(0.017, 0.003, len(horn)).tolist()), 0.0052, 130, [('#6a5a4c', '#5a4a56'), ('#efe0c0', '#dccaca')], 'plain', lambda P: ease(0.08, 0.17, P[:, 1])).xf(H))
        r.add('head', 'stone-membrane', companions.sheet([[np.array([sg * (0.070 + (0.060 + 0.020 * (k % 2 == 0)) * v), 0.050 - 0.020 * k + 0.030 * v * (2 - k) * 0.5, -0.020 - 0.050 * v]) for v in np.linspace(0, 1, 4)] for k in range(5)], 0.004, fin, lambda u, v: 0.3 + 1.5 * v).xf(H))
    return r


BENCH = 0.52
MADE = {
    'day': {'guard': guard_day, 'toll': toll_day, 'postmaster': post_day, 'gardener': gardener_day, 'mother': mother_day, 'crier': crier_day},
    'night': {'guard': guard_night, 'toll': toll_night, 'postmaster': post_night, 'gardener': gardener_night, 'mother': mother_night, 'crier': crier_night},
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
            if not only or who + '-' + layer[0] in only:
                p = make()
                out[p.rig.name] = (p.rig, fronted(who), p.pose, p.lift, {'act': p.act})
        if not only or 'sleeper-' + layer[0] in only:
            rig = cat_asleep() if layer == 'day' else drake_asleep()
            out[rig.name] = (rig, fronted('sleeper'), {'tail2': (0, 0, 0)}, BENCH, {'act': {}, 'calm': 0})
    finally:
        sculpt.LEVEL, heads.human, heads.beast, P_.mould = was, human, beast, moulded
    for name, (rig, *_) in out.items():
        print('FIGURE %s: %d triangles' % (name, rig.tris()), flush=True)
    return out
