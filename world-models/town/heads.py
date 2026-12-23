# The heads of the forecourt's cast, each about its own neck joint: the crown is 0.2 up, the chin 0.03 down,
# the face toward +z. Every one is a list of (material, Skin or bmesh) to hang on the bone 'head'.
#
#   human(...)     a Roman: skull, brow, sockets, lids, nose, lips, ears, hair and beard; years ages him
#   beast(kind)    cat, boar, mouse, badger, raccoon, fox
import math

import numpy as np

from sculpt import F32, Skin, along, blend, both, cap, carve, curve, ell, mould, noise, path, shell, slab, turned, within
from tkit import move, prism, tube

IRIS = {'brown': ('#4a2a14', '#6a3c1c'), 'grey': ('#5c6a6a', '#7f9a9c'), 'amber': ('#b8721c', '#f0a030'), 'green': ('#6c8a34', '#a8d848'), 'black': ('#1c120c', '#2c1c14')}


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp_eye(iris, white=('#b8a896', '#a49cac')):
    return [('#0a0707', '#050408'), IRIS[iris], ('#150d09', '#0a0810'), white]


def eye(c, r, iris, look=(0, 0), wide=0.56, pupil=0.25, slit=1.0):
    """A ball with its iris on it, turned a little (degrees): rings, so the iris has a clean edge."""
    seg = 12
    V, K, T = [], [], []
    rows = [(0.0, 0), (pupil, 0), (pupil, 1), (wide * 0.92, 1), (wide * 0.92, 2), (wide, 2), (wide, 3), (1.35, 3)]
    for a, k in rows:
        for j in range(seg):
            t = 2 * math.pi * j / seg
            x, y = math.cos(t) * math.sin(a), math.sin(t) * math.sin(a)
            if k == 0 or a == pupil:
                x *= slit
            V.append((x, y, math.sqrt(max(0.0, 1 - x * x - y * y)) if a < 1.57 else 0.0))
            K.append(k)
    for i in range(len(rows) - 1):
        if rows[i][1] != rows[i + 1][1]:
            continue
        for j in range(seg):
            p, q, s, t = i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j
            T += [(p, t, s), (p, s, q)] if i else [(p, t, s)]
    R = turned(-look[1], look[0], 0)
    V = np.array(V) @ R.T
    T = np.array(T)
    g = Skin(V * r + np.array(c), T, V[T].reshape(-1, 3), np.array(K, dtype=float)[T].ravel(), ramp_eye(iris), 'eye')
    return ('stone-eye', g)


def near(points, r, soft=0.004):
    """How much a spot is within r of a line of points: 1 on it, 0 past r + soft."""
    f = path(points, 0.0)
    return lambda P: np.clip((r + soft - f.d(P)) / soft, 0, 1)


SKINS = {
    # skin, its shadowed and stubbled parts, its blood (lips, cheeks, ears): [(day, night), ...]
    'a': [('#8a6a58', '#6a5462'), ('#d3a07c', '#a98290'), ('#b8654f', '#97606c')],
    'b': [('#53362a', '#46323c'), ('#93603f', '#7c5a60'), ('#7c4032', '#70444e')],
    'c': [('#6e5040', '#5a444e'), ('#b98560', '#94707a'), ('#9c5644', '#84525e')],
}
# where hair grows: behind a line over the brow, before the ears, down the nape; a boy's comes lower
GROWS = blend(0.02, slab((-0.2, 0.140, -0.3), (0.2, 0.4, 0.3)), slab((-0.2, 0.018, -0.3), (0.2, 0.4, -0.020)), both(slab((0.066, 0.072, -0.05), (0.2, 0.3, 0.026))))
GROWS_LOW = blend(0.02, slab((-0.2, 0.128, -0.3), (0.2, 0.4, 0.3)), slab((-0.2, 0.014, -0.3), (0.2, 0.4, -0.014)), both(slab((0.060, 0.066, -0.05), (0.2, 0.3, 0.030))))
HAIRS = {'black': [('#17110d', '#0f0c13'), ('#3b2a20', '#2c2430')], 'brown': [('#2f1e13', '#1d151c'), ('#5e4129', '#43333c')], 'grey': [('#6f6a62', '#4c4a5a'), ('#c9c4b8', '#9a96a8')], 'white': [('#9c968a', '#6c697a'), ('#eae5d8', '#bbb7c6')]}


def human(skin='a', hair='black', cut='crop', beard=None, years=30, iris='brown', wide=1.0, jaw=1.0, nose=1.0, brow=1.0, look=(0, 0), smile=0.45, child=False):
    old = max(0.0, min(1.0, (years - 38) / 30))
    ew = 0.0325 * wide
    ey, ez = 0.0885, 0.0715
    er = 0.0138 if child else 0.0126
    face = blend(0.03, ell((0, 0.115, -0.014), (0.076, 0.083, 0.097)), ell((0, 0.062, 0.024), (0.061 * wide, 0.082, 0.068)))
    face = blend(0.03, face, ell((0, 0.018, 0.034), (0.050 * wide * jaw, 0.036, 0.048)), ell((0, -0.015, 0.071), (0.021 * jaw, 0.016, 0.018)))
    face = blend(0.018, face, both(ell((0.045 * wide, 0.064, 0.058), (0.019, 0.015 - 0.003 * old, 0.020))))
    face = blend(0.016, face, both(path(curve([(0.006, 0.106, 0.092), (0.030, 0.111, 0.088), (0.052 * wide, 0.103, 0.062)], 5), [0.0095 * brow] * 5 + [0.0085 * brow] * 5 + [0.006], None)))
    face = carve(face, both(ell((ew, ey - 0.002, 0.097), (0.021, 0.0125, 0.020), (0, 14, 0))), 0.018)
    # the nose: its bridge, its tip, its wings, and the nostrils
    n = nose
    face = blend(0.012, face, path([(0, 0.102, 0.086), (0, 0.080, 0.096 + 0.004 * n), (0, 0.060, 0.106 + 0.006 * n)], [0.0070, 0.0078, 0.0088]))
    face = blend(0.008, face, ell((0, 0.0555, 0.108 + 0.006 * n), (0.0098, 0.0088, 0.0098)), both(ell((0.0118, 0.0530, 0.0985 + 0.002 * n), (0.0066, 0.0068, 0.0095))))
    face = carve(face, both(ell((0.0062, 0.0475, 0.1045 + 0.004 * n), (0.0034, 0.0042, 0.0052))), 0.003)
    # the mouth: a mound, two lips, the line between them
    my = 0.0245
    up = [(0.0245 * wide, my + 0.0005 + 0.005 * smile, 0.0835), (0.013, my + 0.0040, 0.0945), (0.0045, my + 0.0062, 0.0985), (0, my + 0.0050, 0.0985)]
    low = [(0.0225 * wide, my - 0.0015 + 0.004 * smile, 0.0835), (0.012, my - 0.0060, 0.0935), (0, my - 0.0072, 0.0965)]
    face = blend(0.018, face, ell((0, my + 0.002, 0.074), (0.030, 0.021, 0.020)))
    face = blend(0.006, face, both(path(curve(up, 4), along([0.0022, 0.0042, 0.0040, 0.0036], 13))), both(path(curve(low, 4), along([0.0022, 0.0050, 0.0054], 9))))
    line = [(0.0235 * wide, my + 0.0040 * smile, 0.0850), (0.013, my - 0.0002, 0.0975), (0.004, my + 0.0008, 0.1025), (0, my, 0.1025)]
    face = carve(face, both(path(curve(line, 4), along([0.0007, 0.0014, 0.0015, 0.0015], 13))), 0.003)
    # the lids, over balls set in the sockets
    ball = both(ell((ew, ey, ez), er + 0.0024))
    gap = both(blend(0.004, ell((ew + 0.0002, ey - 0.0014, ez + 0.013), (0.0118, 0.0040 - 0.0009 * old + (0.0014 if child else 0), 0.012), (0, 10, -3)), ell((ew + 0.008, ey - 0.0018, ez + 0.010), (0.0058, 0.0018, 0.012))))
    face = blend(0.005, face, ball)
    face = carve(face, gap, 0.0022)                                   # down past the ball's front, which fills it
    if old > 0:                                                       # what the years leave: folds from nose to mouth, bags, a lined brow, hollow cheeks
        face = carve(face, both(path(curve([(0.018, 0.055, 0.094), (0.029, 0.039, 0.086), (0.032, 0.018, 0.077)], 4), 0.0012 + 0.0016 * old)), 0.007)
        face = carve(face, both(path(curve([(ew - 0.012, ey - 0.013, 0.090), (ew + 0.002, ey - 0.0175, 0.090), (ew + 0.014, ey - 0.013, 0.081)], 3), 0.0010 + 0.0010 * old)), 0.005)
        for k in range(3):
            face = carve(face, path(curve([(-0.036, 0.127 + 0.010 * k, 0.074 - 0.004 * k), (0, 0.130 + 0.010 * k, 0.0885 - 0.006 * k), (0.036, 0.127 + 0.010 * k, 0.074 - 0.004 * k)], 4), 0.0008 + 0.0008 * old), 0.006)
        face = carve(face, both(ell((0.062 * wide, 0.036, 0.050), (0.010, 0.022, 0.022))), 0.022)
    ear = blend(0.004, carve(ell((0.0815, 0.082, -0.006), (0.0075, 0.0290, 0.0185), (8, -24, -8)), ell((0.0900, 0.087, 0.000), (0.0070, 0.0185, 0.0105), (8, -24, -8)), 0.004), ell((0.079, 0.058, 0.000), (0.0060, 0.0095, 0.0075)), ell((0.078, 0.079, 0.008), (0.005, 0.008, 0.006)))
    neck = path([(0, -0.075, -0.016), (0, 0.03, -0.006)], [0.030, 0.047])   # its end is lost in the neck's own root
    if cut != 'fringe':                                                     # the skull stands back from under the hair
        under = GROWS if cut != 'boy' else GROWS_LOW
        face = face.shifted(lambda P: 0.0085 * np.clip(-under.d(P) / 0.014, 0, 1))
    face = blend(0.004, blend(0.026, face, neck), both(ear))
    lips = near([(-x, y, z) for x, y, z in curve(up, 3)][::-1] + curve(up, 3), 0.0036, 0.0022), near([(-x, y, z) for x, y, z in curve(low, 3)][::-1] + curve(low, 3), 0.0044, 0.0022)
    blush = both(ell((0.046, 0.058, 0.07), 0.016))
    ears = both(ell((0.088, 0.08, -0.006), 0.018))
    shadow = {'stubble': 0.22, 'full': 0.3, 'short': 0.36}.get(beard, 0.0)

    def tint(P):
        k = 1.0 + 0.0 * P[:, 0]
        k += 0.24 * np.clip(1 - np.maximum(blush.d(P), 0) / 0.030, 0, 1) + 0.35 * np.clip(1 - np.maximum(ears.d(P), 0) / 0.01, 0, 1)
        k += 0.30 * np.clip(1 - np.abs(np.linalg.norm(P - np.array([0, 0.055, 0.112], dtype=F32), axis=1)) / 0.018, 0, 1)
        k -= shadow * np.clip((0.046 - P[:, 1]) / 0.014, 0, 1) * np.clip((P[:, 2] + 0.01) / 0.03, 0, 1) * np.clip((P[:, 1] + 0.045) / 0.02, 0, 1)
        sockets = np.clip(1 - np.linalg.norm((np.abs(P) * np.array([1, 1, 1], dtype=F32) - np.array([ew, ey, 0.082], dtype=F32)) / np.array([0.024, 0.017, 0.03], dtype=F32), axis=1), 0, 1)
        k -= (0.14 + 0.16 * old) * sockets
        lash = np.linalg.norm((np.abs(P) - np.array([ew, ey + 0.0030, 0.083], dtype=F32)) / np.array([0.0145, 0.0030, 0.012], dtype=F32), axis=1)
        k -= 0.9 * np.clip(1.15 - lash, 0, 1)                         # the lash line
        k = k + (1.95 - k) * 0.95 * np.maximum(lips[0](P), lips[1](P)) if not child else k + (1.8 - k) * 0.7 * np.maximum(lips[0](P), lips[1](P))
        return np.clip(k, 0, 2)
    fine = both(ell((ew, ey, 0.080), (0.019, 0.013, 0.014))), ell((0, my, 0.092), (0.030, 0.014, 0.018)), ell((0, 0.057, 0.105), (0.018, 0.012, 0.020))

    def dear(P):
        return np.max([np.clip(1.0 - f.d(P) / 0.012, 0, 1) for f in fine], axis=0) * 0.95
    out = [('stone-skin' if skin != 'b' else 'stone-skin-deep', mould(face, 0.0023, 3700, SKINS[skin], 'skin', tint, eps=0.0030, dear=dear))]
    out += [eye((sg * ew, ey, ez), er, iris, (look[0] - sg * 2.0, look[1] - 1)) for sg in (-1, 1)]
    out += hairs(hair, cut, beard, wide, jaw, brow, old)
    return out


def hairs(hair, cut, beard, wide, jaw, brow, old):
    name = 'stone-hair-grey' if hair in ('grey', 'white') else 'stone-hair'
    ramp = HAIRS[hair]
    scalp = blend(0.03, ell((0, 0.119, -0.016), (0.081, 0.084, 0.100)), ell((0, 0.075, -0.045), (0.072, 0.065, 0.066)))
    out = []

    def locks(P, size=0.012, deep=0.0040):                              # comma locks, combed down and forward from the crown
        x, y, z = P[:, 0], P[:, 1] - 0.13, P[:, 2] + 0.03
        turn_ = np.arctan2(x, z)
        fall = np.sqrt(x * x + z * z) + np.maximum(-y, 0) * 1.1
        row = fall / (size * 1.7) + 0.35 * noise(P, 0.02, 3)
        u = turn_ * 9.0 + 0.5 * np.floor(row) * 1.7 + 0.5 * np.sin(row * 2.1)
        return -deep * (np.abs(np.sin(u)) ** 0.7) * (0.35 + 0.65 * (row - np.floor(row))) + deep * 0.5
    if cut in ('crop', 'curls', 'boy'):
        hairline = GROWS if cut != 'boy' else GROWS_LOW
        f = scalp.fat({'crop': 0.004, 'curls': 0.009, 'boy': 0.008}[cut])
        if cut == 'curls':
            f = f.shifted(lambda P: 0.0125 * (np.abs(noise(P, 0.0165, 1)) - 0.40) + 0.0030 * noise(P, 0.008, 2))
        else:
            f = f.shifted(lambda P: locks(P, 0.012 if cut == 'crop' else 0.016, 0.0068 if cut == 'crop' else 0.0090))
        f = within(f, hairline.shifted(lambda P: 0.0060 * noise(P * np.array([1.0, 0.3, 1.0], dtype=F32), 0.011, 12) + 1.6 * np.maximum(np.abs(P[:, 0]) - 0.030, 0) ** 1.5 * (P[:, 2] > 0.02)), 0.006)
        out.append((name, mould(f, 0.0036, 1500, ramp, 'hair', lambda P: np.clip(0.42 + 0.6 * noise(P, 0.02, 4), 0, 1), dear=lambda P: ease(0.0, 0.05, P[:, 2]) * 0.6)))
    elif cut == 'fringe':                                               # bald on top, a wreath of hair from ear to ear
        ring = within(scalp.fat(0.004).shifted(lambda P: 0.005 * noise(P, 0.013, 5)), blend(0.02, ell((0, 0.066, -0.095), (0.130, 0.050, 0.075), (14, 0, 0)), both(ell((0.085, 0.092, -0.012), (0.030, 0.030, 0.034)))), 0.014)
        out.append((name, mould(ring, 0.0036, 700, ramp, 'hair', lambda P: np.clip(0.55 + 0.6 * noise(P, 0.016, 4), 0, 1))))
    brows = both(path(curve([(0.011, 0.1045, 0.0985), (0.028, 0.1115, 0.0955), (0.050 * wide, 0.1045, 0.0745)], 5), along([0.0040, 0.0044, 0.0018], 11), ((0, 0.25, 1), 0.55)))
    if brow > 1.05 or old > 0.4:
        brows = brows.shifted(lambda P: 0.0016 * noise(P, 0.006, 8) - 0.0008 * brow)
    out.append((name, mould(brows, 0.0016, 170, ramp, 'hair', lambda P: np.full(len(P), 0.25 + 0.4 * old))))
    if beard in ('full', 'short'):
        deep = 0.016 if beard == 'full' else 0.006
        chin = blend(0.02, ell((0, 0.018, 0.034), (0.051 * wide * jaw + deep * 0.5, 0.040, 0.050 + deep * 0.7)), ell((0, -0.014 - deep * 0.5, 0.062), (0.032 * jaw + deep * 0.5, 0.024 + deep * 0.6, 0.026 + deep * 0.4)), both(cap((0.066 * wide, 0.075, 0.016), (0.056 * wide * jaw, 0.026, 0.034), 0.012 + deep * 0.3)))
        lip = both(path(curve([(0.002, 0.0405, 0.1010), (0.015, 0.0375, 0.0965), (0.0285, 0.020, 0.0830)], 4), along([0.0040, 0.0060, 0.0050], 9)))
        full = blend(0.010, chin, lip)
        full = carve(full, ell((0, 0.075, 0.095), (0.047, 0.032, 0.05)), 0.010)      # the cheeks and the nose stand clear
        full = blend(0.004, carve(full, ell((0, 0.0245, 0.102), (0.0215, 0.0085, 0.022)), 0.004), lip)
        curl = 0.0095 if beard == 'full' else 0.0040
        full = full.shifted(lambda P: curl * (np.abs(noise(P * np.array([1.0, 0.62, 1.0], dtype=F32), 0.0125, 6)) - 0.35))
        out.append((name, mould(full, 0.0032, 1000 if beard == 'full' else 800, ramp, 'hair', lambda P: np.clip(0.45 + 0.6 * noise(P, 0.014, 7), 0, 1))))
    return out


# ---- the animal folk ----

FUR = {
    # each coat from dark to light: [(day, night), ...]. They are seen after hours only, under lanterns.
    'cat': [('#2c2a30', '#2b2836'), ('#7d7a84', '#77738c'), ('#e8e4de', '#b3aec4')],
    'boar': [('#1f1712', '#2a2025'), ('#5f4430', '#7a5c56'), ('#a98a68', '#ac9088')],
    'mouse': [('#4a3a30', '#41343c'), ('#9a8470', '#8a7276'), ('#efe6da', '#b8aebc')],
    'badger': [('#17151a', '#0a090d'), ('#77747c', '#5e5a70'), ('#f0ece4', '#b2adbf')],
    'raccoon': [('#19171b', '#17141d'), ('#7a756f', '#6f687a'), ('#e6e0d6', '#b9b3c6')],
    'fox': [('#1c1412', '#1b1319'), ('#c4602a', '#94421f'), ('#f3ece0', '#a89ea8')],
}
PINK = [('#a8675f', '#a06a78'), ('#d79a8e', '#cf98a6')]
NOSE = [('#0f0c0d', '#0c0a10'), ('#3a3032', '#34303c')]
MAT = {'cat': 'stone-fur-grey', 'boar': 'stone-fur-brown', 'mouse': 'stone-fur-grey', 'badger': 'stone-fur-grey', 'raccoon': 'stone-fur-grey', 'fox': 'stone-fur-fox'}


def tufts(P, deep, size, seed=0, flow=(0, -1.0, -0.5)):
    """Fur in clumps that lie along flow."""
    f = np.array(flow, dtype=F32)
    f = f / np.linalg.norm(f)
    q = P - 0.72 * np.outer(P @ f, f)
    return deep * (np.abs(noise(q.astype(F32), size, seed)) - 0.4)


def lids(face, c, r, turn_, open_=0.0062, long=0.013):
    x, y, z = c
    face = blend(0.006, face, both(ell(c, r + 0.0026)))
    n = np.array([math.sin(math.radians(turn_)), 0, math.cos(math.radians(turn_))])
    at = np.array(c) + n * r * 0.95
    return carve(face, both(ell(at, (long, open_, r), (0, turn_, 10))), 0.0025)


def ear_leaf(at, tall, wide, deep, turn_, round_=False):
    """An ear standing on the head: a cupped leaf, its hollow toward +z."""
    top = 0.55 if round_ else 0.0
    leaf = ell((0, tall * 0.42, 0), (wide * 0.5, tall * 0.62, deep)) if round_ else path([(0, -0.01, 0), (0, tall * 0.45, 0), (0, tall, -deep * 0.2)], [wide * 0.5, wide * 0.36, wide * (0.05 + top)], ((0, 0, 1), deep / (wide * 0.5)))
    cup = ell((0, tall * 0.42, deep * 1.05), (wide * 0.40, tall * 0.52, deep * 0.95)) if round_ else path([(0, 0.0, deep * 0.9), (0, tall * 0.45, deep * 0.8), (0, tall * 0.84, deep * 0.55)], [wide * 0.34, wide * 0.24, 0.002], ((0, 0, 1), deep / (wide * 0.42)))
    M = np.eye(4)
    M[:3, :3] = turned(*turn_)
    M[:3, 3] = at
    return leaf.through(M), cup.through(M)


def whiskers(at, long, count=4, up=0.0):
    out = []
    x, y, z = at
    for sg in (-1, 1):
        for k in range(count):
            a = -0.30 + 0.20 * k + up
            out.append(tube([(sg * x, y + 0.004 * (k - 1.5), z), (sg * (x + long * 0.55), y + long * 0.55 * a + 0.004, z - long * 0.12), (sg * (x + long), y + long * a - 0.012, z - long * 0.40)], [0.0011, 0.0008, 0.0003], 3))
    return ('stone-fur-white', [shell(g, [('#e8e2d6', '#cfc8da')], 'plain') for g in out])


def beast(kind, look=(0, 0), years=0):
    ramp, mat = FUR[kind], MAT[kind]
    out = []
    if kind == 'cat':
        eyes, er = (0.040, 0.098, 0.060), 0.0215
        f = blend(0.03, ell((0, 0.100, -0.010), (0.088, 0.080, 0.086)), both(ell((0.044, 0.060, 0.034), (0.036, 0.032, 0.036))), ell((0, 0.050, 0.060), (0.034, 0.028, 0.036)))
        f = blend(0.012, f, path([(0, 0.108, 0.070), (0, 0.068, 0.096)], [0.014, 0.0125]), both(ell((0.0135, 0.050, 0.088), (0.0165, 0.0135, 0.0150))), ell((0, 0.034, 0.078), (0.015, 0.011, 0.015)))
        f = lids(f, eyes, er, 16, 0.0110, 0.0195)
        f = carve(f, path(curve([(0.021, 0.0375, 0.092), (0.010, 0.0375, 0.1005), (0, 0.0465, 0.1045), (-0.010, 0.0375, 0.1005), (-0.021, 0.0375, 0.092)], 3), 0.0013), 0.004)
        ears = [ear_leaf((sg * 0.052, 0.150, -0.012), 0.082, 0.074, 0.015, (-8, sg * 16, -sg * 20)) for sg in (-1, 1)]
        ruff = both(ell((0.066, 0.045, 0.008), (0.032, 0.036, 0.036)))
        nose, nmat = ell((0, 0.0635, 0.1045), (0.0092, 0.0062, 0.0062)), PINK

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            k = 1.0 + 0.10 * noise(P, 0.02, 2)
            stripe = np.sin((y - 0.10) * 260 + x * 60) * ease(0.115, 0.15, y) + 0.8 * np.sin((x * 0.4 - z) * 230 + y * 40) * ease(0.045, 0.07, x) * ease(0.02, -0.02, z)
            k -= 0.75 * np.clip(stripe, 0, 1)
            k += 1.1 * ease(0.066, 0.046, y + 0.35 * x) * ease(0.02, 0.05, z) + 0.9 * ease(0.03, 0.0, y)
            k += 0.7 * np.clip(1 - np.linalg.norm(np.stack([x - 0.040, y - 0.098], axis=1), axis=1) / 0.034, 0, 1)
            return np.clip(k, 0, 2)
        out.append(whiskers((0.024, 0.052, 0.094), 0.10))
        iris, slit = 'green', 0.45
    elif kind == 'boar':
        eyes, er = (0.052, 0.114, 0.052), 0.0180
        f = blend(0.05, ell((0, 0.105, -0.018), (0.098, 0.090, 0.092)), both(ell((0.056, 0.060, 0.004), (0.042, 0.044, 0.048))), path([(0, 0.105, 0.020), (0, 0.078, 0.090), (0, 0.054, 0.176)], [0.066, 0.045, 0.031]))
        f = blend(0.02, f, path([(0, 0.014, 0.030), (0, 0.022, 0.128)], [0.032, 0.0185]), both(path([(0.018, 0.142, 0.030), (0.060, 0.130, 0.036)], [0.014, 0.012])))
        f = lids(f, eyes, er, 32, 0.0105, 0.0165)
        f = carve(f, both(path(curve([(0.0, 0.030, 0.168), (0.024, 0.033, 0.146), (0.042, 0.037, 0.084)], 4), 0.0024)), 0.006)
        ears = [ear_leaf((sg * 0.076, 0.150, -0.022), 0.088, 0.062, 0.014, (6, sg * 26, -sg * 44)) for sg in (-1, 1)]
        ruff = both(ell((0.082, 0.020, -0.020), (0.036, 0.052, 0.046)))
        nose, nmat = carve(within(ell((0, 0.057, 0.196), (0.0375, 0.0330, 0.0260)), slab((-1, -1, 0.186), (1, 1, 0.2075)), 0.005), both(ell((0.0135, 0.057, 0.2080), (0.0068, 0.0098, 0.0085))), 0.003), [('#3a2624', '#33252c'), ('#8a5f58', '#8a6470')]

        def tint(P):
            y, z = P[:, 1], P[:, 2]
            return np.clip(0.80 + 0.45 * noise(P, 0.016, 2) - 0.45 * ease(0.09, 0.15, z) - 0.4 * ease(0.15, 0.20, y) + 0.8 * ease(0.03, 0.0, y) * ease(0.02, 0.06, z), 0, 2)
        for sg in (-1, 1):
            tusk = path(curve([(sg * 0.028, 0.026, 0.128), (sg * 0.046, 0.034, 0.142), (sg * 0.053, 0.074, 0.138)], 5), along([0.0100, 0.0085, 0.0016], 11))
            out.append(('stone-horn', mould(tusk, 0.0026, 130, [('#cdbb94', '#c2b3a4'), ('#efe6cc', '#e6dcd2')], 'plain', lambda P: ease(0.02, 0.06, P[:, 1]))))
        crest = path(curve([(0, 0.176, 0.046), (0, 0.203, 0.000), (0, 0.190, -0.060), (0, 0.120, -0.112)], 5), along([0.014, 0.036, 0.040, 0.028], 16), ((1, 0, 0), 0.5))
        out.append(('stone-fur-black', mould(crest.shifted(lambda P: 0.010 * np.abs(np.sin(P[:, 2] * 210 + 4 * noise(P, 0.02))) - 0.004), 0.0040, 420, ramp, 'fur', lambda P: np.clip(0.25 + 0.4 * noise(P, 0.012, 3), 0, 1))))
        iris, slit = 'amber', 1.0
    elif kind == 'mouse':
        eyes, er = (0.048, 0.092, 0.056), 0.0215
        f = blend(0.035, ell((0, 0.096, -0.012), (0.086, 0.078, 0.086)), path([(0, 0.080, 0.040), (0, 0.062, 0.090), (0, 0.054, 0.122)], [0.050, 0.027, 0.0125]), both(ell((0.044, 0.050, 0.024), (0.036, 0.032, 0.038))))
        f = blend(0.008, f, both(ell((0.0095, 0.0455, 0.106), (0.0115, 0.0100, 0.0120))), ell((0, 0.030, 0.088), (0.0125, 0.0085, 0.013)))
        f = lids(f, eyes, er, 30, 0.0165, 0.0195)
        f = carve(f, path(curve([(0.018, 0.0345, 0.096), (0.008, 0.0345, 0.107), (0, 0.040, 0.113), (-0.008, 0.0345, 0.107), (-0.018, 0.0345, 0.096)], 3), 0.0011), 0.003)
        ears = [ear_leaf((sg * 0.066, 0.150, -0.020), 0.108, 0.104, 0.013, (-10, sg * 18, -sg * 30), True) for sg in (-1, 1)]
        ruff = both(ell((0.058, 0.036, 0.004), (0.036, 0.034, 0.040)))
        nose, nmat = ell((0, 0.0565, 0.1335), (0.0080, 0.0064, 0.0062)), PINK

        def tint(P):
            y, z = P[:, 1], P[:, 2]
            return np.clip(1.0 + 0.16 * noise(P, 0.018, 2) - 0.35 * ease(0.13, 0.17, y) + 1.0 * ease(0.062, 0.040, y + 0.12 * np.abs(P[:, 0])) + 0.25 * ease(0.07, 0.11, z), 0, 2)
        out.append(whiskers((0.017, 0.047, 0.112), 0.105))
        iris, slit = 'black', 1.0
        for sg in (-1, 1):                                            # two front teeth
            out.append(('stone-horn', shell(move(prism([(-0.0032, 0), (0.0032, 0), (0.0028, -0.0095), (-0.0028, -0.0095)], -0.0012, 0.0012, 'z', 0.0006), sg * 0.0034, 0.0370, 0.1055), [('#f0e8d2', '#ded6d2')], 'plain')))
    elif kind == 'badger':
        eyes, er = (0.040, 0.093, 0.064), 0.0150
        f = blend(0.045, ell((0, 0.098, -0.012), (0.092, 0.080, 0.090)), path([(0, 0.092, 0.030), (0, 0.070, 0.092), (0, 0.054, 0.146)], [0.060, 0.038, 0.0225]), both(ell((0.058, 0.050, 0.004), (0.042, 0.042, 0.050))))
        f = blend(0.012, f, path([(0, 0.028, 0.050), (0, 0.030, 0.120)], [0.026, 0.0145]), both(path([(0.014, 0.112, 0.070), (0.046, 0.110, 0.056)], [0.0095, 0.008])))
        f = lids(f, eyes, er, 26, 0.0092, 0.0138)
        f = carve(f, both(path(curve([(0, 0.0385, 0.150), (0.017, 0.040, 0.136), (0.030, 0.043, 0.096)], 4), 0.0014)), 0.005)
        ears = [ear_leaf((sg * 0.072, 0.142, -0.024), 0.044, 0.056, 0.014, (0, sg * 24, -sg * 34), True) for sg in (-1, 1)]
        ruff = both(ell((0.078, 0.030, -0.012), (0.036, 0.046, 0.044)))
        nose, nmat = blend(0.004, ell((0, 0.0625, 0.1610), (0.0165, 0.0115, 0.0100)), both(ell((0.009, 0.059, 0.1600), (0.0070, 0.0070, 0.0075)))), NOSE

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            mid = 0.015 + 0.012 * ease(0.09, -0.04, z)                 # the white blaze, wider as it goes back
            band = 0.040 + 0.024 * ease(0.120, 0.060, z)               # wide enough to hold the eye
            dark = ease(mid - 0.003, mid + 0.004, x) * ease(band + 0.005, band - 0.006, x + 0.32 * np.maximum(0.066 - y, 0)) * ease(0.052, 0.064, y) * ease(-0.085, -0.055, z)
            k = 2.0 - 2.0 * dark
            return np.clip(k - 0.8 * ease(-0.05, -0.085, z) + 0.12 * noise(P, 0.012, 2), 0, 2)
        out.append(whiskers((0.020, 0.052, 0.138), 0.060, 3))
        iris, slit = 'brown', 1.0
    elif kind == 'raccoon':
        eyes, er = (0.041, 0.094, 0.062), 0.0165
        f = blend(0.04, ell((0, 0.100, -0.012), (0.090, 0.079, 0.086)), path([(0, 0.088, 0.036), (0, 0.066, 0.090), (0, 0.055, 0.126)], [0.052, 0.030, 0.0175]), both(ell((0.062, 0.058, 0.010), (0.044, 0.036, 0.042))))
        f = blend(0.010, f, path([(0, 0.032, 0.050), (0, 0.034, 0.104)], [0.022, 0.0125]), both(ell((0.0105, 0.048, 0.112), (0.0130, 0.0110, 0.0130))))
        f = lids(f, eyes, er, 24, 0.0098, 0.0150)
        f = carve(f, path(curve([(0.024, 0.0385, 0.098), (0.010, 0.0365, 0.120), (0, 0.044, 0.127), (-0.010, 0.0365, 0.120), (-0.024, 0.0385, 0.098)], 3), 0.0012), 0.004)
        ears = [ear_leaf((sg * 0.066, 0.144, -0.016), 0.062, 0.062, 0.015, (-4, sg * 20, -sg * 30), True) for sg in (-1, 1)]
        ruff = both(ell((0.080, 0.048, -0.002), (0.034, 0.040, 0.040), (0, 0, -18)))
        nose, nmat = ell((0, 0.0605, 0.1385), (0.0125, 0.0090, 0.0080)), NOSE

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            u, v = x - 0.050, y - 0.088 + 0.28 * (x - 0.04)
            mask = ease(1.12, 0.86, np.sqrt((u / 0.047) ** 2 + (v / 0.0235) ** 2)) * ease(0.0, 0.03, z)
            bridge = ease(0.013, 0.006, x) * ease(0.060, 0.075, y) * ease(0.03, 0.06, z)
            brow = ease(0.010, 0.003, np.abs(v - 0.0300 - 0.05 * x)) * ease(0.092, 0.080, x) * ease(0.012, 0.022, x) * ease(-0.01, 0.02, z)
            snout = ease(0.074, 0.060, y + 0.2 * x) * ease(0.05, 0.075, z)
            k = 0.95 + 0.20 * noise(P, 0.014, 2) - 0.3 * ease(0.15, 0.18, y)
            k = k + (2 - k) * np.maximum(np.maximum(brow, snout), 0.9 * ease(0.075, 0.088, x) * ease(0.02, 0.05, y) * ease(0.115, 0.09, y) * ease(-0.05, 0.0, z))
            return np.clip(k * (1 - np.maximum(mask, 0.8 * bridge)), 0, 2)
        out.append(whiskers((0.021, 0.049, 0.114), 0.085))
        iris, slit = 'amber', 1.0
    else:                                                            # the fox
        eyes, er = (0.038, 0.097, 0.062), 0.0150
        f = blend(0.04, ell((0, 0.100, -0.012), (0.084, 0.076, 0.084)), path([(0, 0.092, 0.036), (0, 0.070, 0.100), (0, 0.057, 0.156)], [0.050, 0.0320, 0.0165]), both(ell((0.050, 0.058, 0.010), (0.036, 0.032, 0.044))))
        f = blend(0.010, f, path([(0, 0.034, 0.040), (0, 0.040, 0.138)], [0.026, 0.0115]))
        f = lids(f, eyes, er, 24, 0.0068, 0.0150)
        f = carve(f, both(path(curve([(0, 0.0445, 0.152), (0.012, 0.0455, 0.134), (0.026, 0.0480, 0.088)], 4), 0.0012)), 0.004)
        ears = [ear_leaf((sg * 0.052, 0.142, -0.014), 0.112, 0.074, 0.016, (-6, sg * 14, -sg * 15)) for sg in (-1, 1)]
        ruff = both(ell((0.070, 0.044, -0.010), (0.034, 0.036, 0.034), (0, 0, 30)))
        nose, nmat = ell((0, 0.0640, 0.1705), (0.0112, 0.0088, 0.0075)), NOSE

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            white = np.maximum(ease(0.064, 0.050, y + 0.06 * ease(0.09, 0.03, z) * (x < 0.02)) * ease(0.02, 0.06, z), ease(0.052, 0.072, x + 0.55 * np.maximum(0.055 - y, 0)) * ease(0.086, 0.066, y))
            k = 1.0 + 0.10 * noise(P, 0.016, 2) + white - 0.55 * np.clip(1 - np.linalg.norm(np.stack([(x - 0.030) / 0.012, (y - 0.080) / 0.016, (z - 0.084) / 0.018], axis=1), axis=1), 0, 1)
            return np.clip(k + 0.9 * ease(0.03, 0.01, y), 0, 2)
        out.append(whiskers((0.015, 0.053, 0.140), 0.070, 3))
        iris, slit = 'amber', 0.5
    neck = path([(0, -0.10, -0.040), (0, 0.04, -0.026)], [0.050, 0.054] if kind != 'boar' else [0.074, 0.080])
    head = blend(0.02, f, ruff.shifted(lambda P: tufts(P, 0.011, 0.012, 5)))
    head = blend(0.02, head, within(neck, slab((-1, -0.045, -1), (1, 1, 1))))
    eyes_at = both(ell(eyes, er * 1.9))

    def coat(P):                                                     # tufts everywhere but round the eyes and on the muzzle
        d = np.clip(eyes_at.d(P) / 0.02, 0, 1) * np.clip((0.045 - P[:, 2]) / 0.05, 0.08, 1)
        return tufts(P, 0.0052 if kind != 'boar' else 0.0070, 0.0085, 9) * d
    head = head.shifted(coat)
    for leaf, _ in ears:
        head = blend(0.012, head, leaf)
    for _, cup in ears:
        head = carve(head, cup, 0.004)
    cups = [c.fat(0.0032) for _, c in ears]

    def paint(P):
        k = tint(P)
        if kind == 'fox':
            k = k - 1.0 * ease(0.205, 0.235, P[:, 1])                  # black tips
        inside = np.max([np.clip(-c.d(P) / 0.002, 0, 1) for c in cups], axis=0)
        k = k + (({'cat': 1.75, 'mouse': 1.55, 'boar': 1.3, 'badger': 0.5, 'raccoon': 1.6, 'fox': 1.9}[kind]) - k) * inside
        rim = np.clip(1 - np.maximum(np.abs(both(ell(eyes, er + 0.0026)).d(P)) - 0.001, 0) / 0.0035, 0, 1) * (P[:, 2] > eyes[2])
        return np.clip(k * (1 - 0.92 * rim), 0, 2)

    def dear(P):                                                     # round the eyes, on the face's markings, less behind
        return np.maximum(np.clip(1.0 - eyes_at.d(P) / 0.016, 0, 1) * 0.9, 0.62 * ease(-0.01, 0.04, P[:, 2]))
    out.append((mat, mould(head, 0.0030, 5000, ramp, 'fur', paint, eps=0.0042, dear=dear)))
    out += [eye((sg * eyes[0], eyes[1], eyes[2]), er, iris, (sg * {'cat': 10, 'boar': 26, 'mouse': 24, 'badger': 18, 'raccoon': 16, 'fox': 16}[kind] * 0.55 + look[0], look[1]), {'mouse': 1.1, 'badger': 1.0, 'boar': 0.95}.get(kind, 0.78), 0.60 if kind == 'mouse' else 0.34, slit) for sg in (-1, 1)]
    out.append(('stone-fur-black' if nmat is NOSE else 'stone-skin', mould(nose, 0.0018, 160, nmat, 'wet', lambda P: ease(0.0, 0.012, P[:, 1] - 0.055))))
    return out

