# The heads of the forecourt's cast, each about its own neck joint: the crown is 0.2 up, the chin 0.03 down,
# the face toward +z. Every one is a list of (material, Skin or bmesh) to hang on the bone 'head'.
#
#   human(...)     a Roman: skull, brow, sockets, lids, nose, lips, ears, hair and beard; years ages him
#   beast(kind)    cat, boar, mouse, badger, raccoon, fox
import math

import numpy as np

from sculpt import F32, Skin, along, blend, both, cap, carve, curve, ell, mould, noise, path, shell, slab, slope, turned, within
from tkit import move, prism

IRIS = {
    # an iris in its folds and in its light: (by day, after hours) each
    'brown': (('#3a1e0e', '#3a2012'), ('#8a5228', '#a8683a')), 'grey': (('#3e5058', '#4c6068'), ('#8fa9ac', '#a8c4cc')), 'amber': (('#8a4a0e', '#b8701c'), ('#e8a038', '#ffbc48')),
    'green': (('#46602a', '#64903a'), ('#96a850', '#b8ec5c')), 'black': (('#160d08', '#20140e'), ('#3c2618', '#4c3424')),
}


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp_eye(iris, white=('#cdc2b5', '#bbb3c6')):
    """The pupil, the dark ring round the iris, the iris in its folds and in its light, the white where the lid shades it, the white."""
    return [('#070505', '#040307'), ('#140c08', '#0c0910'), IRIS[iris][0], IRIS[iris][1], ('#a8877a', '#8d7f93'), white]


def eye(c, r, iris, look=(0, 0), wide=0.56, pupil=0.25, slit=1.0):
    """A ball with its iris on it, turned a little (degrees): rings, so the pupil, the iris and the ring round it have clean edges; the
    iris in rays, no two alike."""
    seg = 16
    V, K, T = [], [], []
    inner = pupil + (wide - pupil) * 0.42
    rows = [(0.0, 0), (pupil, 0), (pupil, 2.0), (inner, 2.9), (wide * 0.86, 2.3), (wide * 0.97, 1.05), (wide * 1.02, 1.0), (wide * 1.02, 4.7), (wide * 1.35, 5), (1.45, 4.1)]
    for i, (a, k) in enumerate(rows):
        for j in range(seg):
            t = 2 * math.pi * j / seg
            x, y = math.cos(t) * math.sin(a), math.sin(t) * math.sin(a)
            if i < 3:
                x *= slit
            V.append((x, y, math.sqrt(max(0.0, 1 - x * x - y * y)) if a < 1.57 else 0.0))
            K.append(min(3.0, max(1.6, k + 0.30 * math.sin(j * 2.4 + i) + 0.20 * math.sin(j * 5.1))) if i in (3, 4) else k)
    for i in range(len(rows) - 1):
        if rows[i][0] == rows[i + 1][0]:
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
    # Five, from pale olive to deep brown. By day none has more than three and a half times as much red in it as blue (as light, not as written here): with more, under this sun, they were clay.
    'a': [('#7f6752', '#6a5462'), ('#c3a07f', '#a98290'), ('#a96a55', '#97606c')],
    'd': [('#7d5a4c', '#69505e'), ('#c49478', '#a87c8a'), ('#a95847', '#965a68')],
    'c': [('#65503f', '#5a444e'), ('#ae8a6a', '#94707a'), ('#925746', '#84525e')],
    'b': [('#4b372d', '#46323c'), ('#86634c', '#7c5a60'), ('#6f4034', '#70444e')],
    'e': [('#2f221d', '#34262e'), ('#5c4336', '#5c444a'), ('#4f2c27', '#523239')],
}
# where hair grows: behind a line over the brow, before the ears, down the nape; a boy's comes lower
GROWS = blend(0.02, slab((-0.2, 0.140, -0.3), (0.2, 0.4, 0.3)), slab((-0.2, 0.018, -0.3), (0.2, 0.4, -0.020)), both(slab((0.066, 0.072, -0.05), (0.2, 0.3, 0.026))))
GROWS_LOW = blend(0.02, slab((-0.2, 0.128, -0.3), (0.2, 0.4, 0.3)), slab((-0.2, 0.014, -0.3), (0.2, 0.4, -0.014)), both(slab((0.060, 0.066, -0.05), (0.2, 0.3, 0.030))))
HAIRS = {'auburn': [('#32150c', '#22121a'), ('#7c4020', '#54303a')], 'sandy': [('#54401f', '#38303a'), ('#a5824c', '#776676')], 'black': [('#17110d', '#0f0c13'), ('#3b2a20', '#2c2430')], 'brown': [('#2f1e13', '#1d151c'), ('#5e4129', '#43333c')], 'grey': [('#6f6a62', '#4c4a5a'), ('#c9c4b8', '#9a96a8')], 'white': [('#9c968a', '#6c697a'), ('#eae5d8', '#bbb7c6')]}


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
    out = [('stone-skin' if skin not in 'be' else 'stone-skin-deep', mould(face, 0.0023, 3700, SKINS[skin], 'skin', tint, eps=0.0030, dear=dear))]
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
    # each coat from dark to light: [(day, night), ...], the last the hairs' lit tips. They are seen after hours only, under lanterns,
    # which wash a pale coat out: what is white by day is grey there but at its tips. 'fox-cross': the coat a figure asks for (beast()).
    'cat': [('#2c2a30', '#100e17'), ('#7d7a84', '#3c394a'), ('#c8c3c0', '#625d70'), ('#e8e4de', '#948ea0')],
    'cat-smoke': [('#17161c', '#08070e'), ('#44424e', '#201e2d'), ('#84808c', '#474458'), ('#c8c4cc', '#7c778e')],
    'cat-cream': [('#8a5a34', '#3e241c'), ('#d8ae7c', '#765440'), ('#ecd4b0', '#8c7464'), ('#f8ecd8', '#b4a092')],
    'boar': [('#1f1712', '#0e0a0c'), ('#5f4430', '#38251f'), ('#a98a68', '#5e463c'), ('#c8ab84', '#866c5c')],
    'boar-dark': [('#110e0f', '#070608'), ('#38302e', '#1f1a1e'), ('#746860', '#433b40'), ('#a89c90', '#70666a')],
    'mouse': [('#4a3a30', '#1a1214'), ('#9a8470', '#4e3f3b'), ('#d9ccbe', '#76696a'), ('#efe6da', '#a4989a')],
    'mouse-hazel': [('#4a2c18', '#200f0a'), ('#a8744a', '#5c3622'), ('#e2c8a8', '#7e6656'), ('#f4e8d4', '#a8968a')],
    'mouse-grey': [('#2c2c32', '#0f0f15'), ('#6e7078', '#343541'), ('#c4c4c6', '#646472'), ('#e6e6e6', '#9494a2')],
    'mouse-cinnamon': [('#5a2e1c', '#240f0b'), ('#c08058', '#683c28'), ('#ecd4bc', '#846a5e'), ('#f8ece0', '#ae9a92')],
    'badger': [('#17151a', '#070609'), ('#77747c', '#2c2934'), ('#c9c4bc', '#57525f'), ('#f0ece4', '#938c98')],
    'badger-old': [('#3a3634', '#151215'), ('#8c867e', '#3f3a3e'), ('#d6cec0', '#6a6264'), ('#f4eee2', '#a0969a')],
    'raccoon': [('#19171b', '#08070a'), ('#7a756f', '#353039'), ('#c8c0b4', '#5b5560'), ('#e6e0d6', '#948d98')],
    'raccoon-dark': [('#120e0c', '#070506'), ('#5e4c3e', '#2e231f'), ('#b8a48c', '#574a44'), ('#e2d4c0', '#8e8078')],
    'fox': [('#1c1412', '#0b0709'), ('#c4602a', '#74300f'), ('#d9b79c', '#6a5a55'), ('#f3ece0', '#9e9292')],
    'fox-cross': [('#16100f', '#0a0608'), ('#8e5a38', '#4c2817'), ('#c8b09a', '#5e504c'), ('#eee6da', '#968a88')],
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


def one(v):
    v = np.asarray(v, dtype=float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def seat(f, pts, lift=0.0, tries=6):
    """Points moved onto the skin of f, lift off it; and which way is out there."""
    P = np.asarray([list(p) for p in pts], dtype=float)
    for _ in range(tries):
        g = slope(f, P, 0.003)
        P = P - g * np.clip((f.d(P.astype(F32)) - lift) / np.maximum((g ** 2).sum(axis=1), 0.2), -0.02, 0.02)[:, None]
    return P, one(slope(f, P, 0.004))


def blades(P, way, N, long, wide, high, k, ramp, finish='fur', bend=None, root=-0.55, tip=0.30, edge=-0.26, way_up=1):
    """Tufts of fur, six triangles each: a pointed blade with a ridge, from P along way, its back toward N. bend: how far its point is
    off a straight line, of its length. way_up: -1 for a ramp that runs from light to dark; under 1, less shade in it. Its root is in the shade of the ones over it, its point catches the light."""
    P = np.asarray(P, dtype=float)
    n = len(P)
    t = one(way)
    N = np.asarray(N, dtype=float)
    N = one(N - t * (N * t).sum(axis=1)[:, None])
    b = np.cross(N, t)
    long, wide, high, k = [np.broadcast_to(np.asarray(v, dtype=float).reshape(-1), (n,)) for v in (long, wide, high, k)]
    deep = np.clip(long / 0.024, 0.28, 1.0)                           # short fur lies too close to have much shade in it
    bend = np.zeros((n, 3)) if bend is None else np.asarray(bend, dtype=float) * long[:, None]
    V, Q, K = np.zeros((n, 7, 3)), np.zeros((n, 7, 3)), np.zeros((n, 7))
    for i, (u, w, h, dark) in enumerate(((0.0, 0.62, 0.10, root), (0.45, 1.0, 1.0, 0.0))):
        c = P + t * (long * u)[:, None] + bend * u * u
        for j, s in enumerate((-1, 0, 1)):
            V[:, i * 3 + j] = c + b * (s * w * wide / 2)[:, None] + N * (h * high * (s == 0))[:, None]
            Q[:, i * 3 + j] = N + b * 0.65 * s
            K[:, i * 3 + j] = k + way_up * deep * (dark + (edge if s else 0.12))
    V[:, 6], Q[:, 6], K[:, 6] = P + t * long[:, None] + bend, N + t * 0.3, k + deep * tip * way_up * (np.clip(0.1 + 0.6 * k, 0, 1) if way_up > 0 else 1.0)      # black fur has no pale points
    T = (np.array([(0, 3, 1), (1, 3, 4), (1, 4, 2), (2, 4, 5), (3, 6, 4), (4, 6, 5)])[None] + 7 * np.arange(n)[:, None, None]).reshape(-1, 3)
    return Skin(V.reshape(-1, 3), T, one(Q).reshape(-1, 3)[T].reshape(-1, 3), np.clip(K, 0, len(ramp) - 1).ravel()[T].ravel(), ramp, finish)


def spread(g, long, n, seed):
    """About n spots over the skin g, closer together where long(points), the length of what grows there, is less; none where it is under 4 mm."""
    rr = np.random.default_rng(seed)
    A = g.V[g.L.reshape(-1, 3)]
    size = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1)
    L = long(A.mean(axis=1).astype(F32))
    w = size / np.maximum(L, 0.008) ** 1.15 * (L > 0.004) * (0.35 + 0.65 * ease(-0.06, 0.02, A[:, :, 2].mean(axis=1)))      # the face before the nape
    pick = rr.choice(len(A), size=n * 7, p=w / w.sum())
    u, v = rr.random(len(pick)), rr.random(len(pick))
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    P = A[pick, 0] + (A[pick, 1] - A[pick, 0]) * u[:, None] + (A[pick, 2] - A[pick, 0]) * v[:, None]
    L = long(P.astype(F32))
    P, L = P[L > 0.004], L[L > 0.004]
    for apart in (0.80, 0.66, 0.54, 0.44, 0.35, 0.25):
        kept = np.zeros(len(P), dtype=bool)
        for i in range(len(P)):
            if kept.sum() < n and not (np.linalg.norm(P[kept] - P[i], axis=1) < apart * np.minimum(L[kept], L[i])).any():
                kept[i] = True
        if kept.sum() >= n * 0.92:
            break
    return P[kept], L[kept]


def pelt(g, f, n, long, flow, paint, ramp, finish='fur', seed=1, stand=0.28, fall=0.16, thick=0.19, jitter=0.13, way_up=1):
    """The coat of f, whose skin is g, in n laid tufts: long(points) how long each is, flow(points) the way it is combed, paint(points) its
    colour. stand: how far it stands off the skin; fall: how much its point hangs."""
    P, L = spread(g, long, n, seed)
    rr = np.random.default_rng(seed + 50)
    P, N = seat(f, P, -0.0012, 3)
    t = flow(P)
    t = one(one(t - N * (t * N).sum(axis=1)[:, None]) + rr.normal(size=P.shape) * jitter)
    L = L * rr.uniform(0.78, 1.25, len(P))
    k = paint((P + t * L[:, None] * 0.35).astype(F32)) + rr.uniform(-0.20, 0.16, len(P)) * abs(way_up)
    lift = (stand * np.clip(L / 0.024, 0.35, 1.0) * rr.uniform(0.6, 1.4, len(P)))[:, None]
    return blades(P, t + N * lift, N, L, thick * L + 0.0036, 0.13 * L + 0.0014, k, ramp, finish, -0.55 * N * lift + np.array([0, -fall, 0]), way_up=way_up)


def lids(face, c, r, turn_, open_=0.0062, long=0.013):
    x, y, z = c
    face = blend(0.006, face, both(ell(c, r + 0.0026)))
    n = np.array([math.sin(math.radians(turn_)), 0, math.cos(math.radians(turn_))])
    at = np.array(c) + n * r * 0.95
    return carve(face, both(ell(at, (long, open_, r), (0, turn_, 10))), 0.0025)


def rims(c, r, turn_, open_, long, ramp, paint, finish='fur', slant=10, dark=0.0, heavy=1.0):
    """The edges of the lids of lids(), a rolled rim round each eye with the lash line in it: what gives an eye its depth from a metre off."""
    from polish.folk import lay
    a, s = np.arange(16) * math.pi / 8, math.radians(slant)
    out = []
    for sg in (-1, 1):
        n = np.array([math.sin(math.radians(turn_)), 0, math.cos(math.radians(turn_))])
        x_ = np.array([math.cos(math.radians(turn_)), 0, -math.sin(math.radians(turn_))])
        X, Y = x_ * math.cos(s) + np.array([0, math.sin(s), 0]), np.array([0, math.cos(s), 0]) - x_ * math.sin(s)
        G = []
        for wide, far in ((1.62, 0.0022), (1.20, 0.0050), (0.99, 0.0040), (0.86, 0.0002)):
            wide = np.where(np.sin(a) > 0, 1 + (wide - 1) * 1.35 * heavy, wide)
            u, v = np.cos(a) * long * (1 + (wide - 1) * 0.55) / r, np.sin(a) * open_ * wide / r
            G.append(np.array(c) + one(np.outer(np.sqrt(np.maximum(0.04, 1 - u * u - v * v)), n) + np.outer(u, X) + np.outer(v, Y)) * (r + far))
        G = np.array(G)
        coat = paint(G[0].astype(F32))
        K = np.stack([coat, coat * 0.45 + dark * 0.55, np.full(16, dark + 0.12), np.full(16, dark)])
        out.append(lay(G * np.array([sg, 1, 1]), K, ramp, finish, wrap=True, away=np.array(c) * [sg, 1, 1]))
    return out


def lips(f, line, ramp, paint, finish='fur', roll=0.0030, dark=0.0, philtrum=None):
    """A mouth: along line (from its middle to its left corner) an upper and a lower lip rolled over a dark gap, on the skin of f."""
    from polish.folk import bar, lay
    q = np.array(curve(line, 3))
    q = np.concatenate([q[::-1] * [-1, 1, 1], q[1:]])
    P, N = seat(f, q)
    way = one(np.gradient(P, axis=0))
    up = one(np.cross(N, way))
    up = up * np.sign(up[:, 1:2])
    thin = np.interp(np.abs(np.linspace(-1, 1, len(P))), [0, 0.7, 1], [1.0, 1.0, 0.25])[:, None]
    G, K = [], []
    for off, lift, k in ((2.0, -0.0006, None), (0.95, 0.75 * roll, 0.5), (0.12, 0.0004, 0.0), (-0.85, 0.65 * roll, 0.4), (-1.8, -0.0006, None)):
        X, M = seat(f, P + up * off * roll * thin, 0.0, 3)
        coat = paint(X.astype(F32))
        G.append(X + M * lift * (thin if lift > 0 else 1))
        K.append(coat if k is None else dark + np.minimum(coat * k * 0.6, 0.42))
    out = [lay(np.array(G), np.array(K), ramp, finish, away=P.mean(axis=0) - [0, 0, 0.05])]
    if philtrum:
        S, _ = seat(f, np.linspace(philtrum, line[0], 4), 0.0002)
        out.append(bar(S, 0.0011, 3, dark, ramp, finish))
    return out


def snout(at, w, h, d, ramp, tilt=0, tris=480):
    """A wet nose: its pad, two wings, the nostrils open at the sides and the groove down its middle."""
    f = blend(0.004, ell((0, 0, 0), (w, h, d)), ell((0, -h * 0.55, -d * 0.12), (w * 0.55, h * 0.72, d * 0.86)), both(ell((w * 0.60, -h * 0.10, -d * 0.05), (w * 0.44, h * 0.62, d * 0.92))))
    holes = both(path([(w * 0.40, -h * 0.18, d * 1.02), (w * 0.74, -h * 0.02, d * 0.72), (w * 0.98, h * 0.16, d * 0.18)], [h * 0.24, h * 0.27, h * 0.10]))
    split_ = path([(0, h * 0.1, d * 1.02), (0, -h * 0.7, d * 0.92), (0, -h * 1.4, d * 0.55)], h * 0.07)
    f = carve(carve(f, holes, 0.0015), split_, 0.0015)
    M = np.eye(4)
    M[:3, :3] = turned(tilt, 0, 0)
    M[:3, 3] = at
    top = len(ramp) - 1.0

    def tint(P):
        return np.clip(top * (0.30 + 0.70 * ease(-h * 0.3, h * 0.8, P[:, 1])) - top * 1.2 * np.clip(1 - np.maximum(np.minimum(holes.d(P), split_.d(P)), 0) / (h * 0.16), 0, 1), 0, top)
    return mould(f, max(0.0011, w * 0.10), tris, ramp, 'wet', tint).xf(M)


def ear_leaf(at, tall, wide, deep, turn_, round_=False):
    """An ear standing on the head: a cupped leaf, its hollow toward +z."""
    top = 0.55 if round_ else 0.0
    leaf = ell((0, tall * 0.42, 0), (wide * 0.5, tall * 0.62, deep)) if round_ else path([(0, -0.01, 0), (0, tall * 0.45, 0), (0, tall, -deep * 0.2)], [wide * 0.5, wide * 0.36, wide * (0.05 + top)], ((0, 0, 1), deep / (wide * 0.5)))
    cup = ell((0, tall * 0.42, deep * 1.05), (wide * 0.40, tall * 0.52, deep * 0.95)) if round_ else path([(0, 0.0, deep * 0.9), (0, tall * 0.45, deep * 0.8), (0, tall * 0.84, deep * 0.55)], [wide * 0.34, wide * 0.24, 0.002], ((0, 0, 1), deep / (wide * 0.42)))
    M = np.eye(4)
    M[:3, :3] = turned(*turn_)
    M[:3, 3] = at
    return leaf.through(M), cup.through(M)


def ear_hair(ear, ramp, edge=1.0, inside=2.0, long=1.0, seed=0, finish='fur'):
    """What grows on an ear of ear_leaf() (ear: its arguments): a fringe along its rim, longest at its tip, and long pale hairs from the inner
    side of its root over the hollow."""
    at, tall, wide, deep, turn_ = ear[:5]
    round_ = len(ear) > 5 and ear[5]
    import people
    rr = np.random.default_rng(seed)
    P, W, L, K = [], [], [], []
    for sg in (-1, 1):
        for t in np.linspace(0.04, 0.98, 10 if people.RICH > 0.8 else 7):
            if round_:
                a = math.pi * (0.5 - sg * (0.60 - 0.58 * t))
                P.append((math.cos(a) * wide * 0.475, tall * (0.42 + 0.595 * math.sin(a)), 0.0))
                W.append((math.cos(a) * 0.55 - sg * 0.9 * math.sin(a), math.sin(a) * 0.55 + sg * 0.9 * math.cos(a), -0.15))      # along the rim to its top, and a little out
            else:
                P.append((sg * wide * float(np.interp(t, (0, 0.45, 1), (0.48, 0.345, 0.03))), tall * t, 0.0))
                W.append((sg * (0.30 - 0.20 * t), 1.0, -0.12))
            L.append((0.011 + 0.006 * t) * long)
            K.append(edge)
    for t in np.linspace(0, 1, 9):
        inner = -1 if at[0] > 0 else 1
        P.append((inner * wide * (0.34 - 0.52 * t), tall * (0.20 - 0.16 * t + 0.02 * (int(t * 8 + 0.5) % 2)), deep * 0.55))
        W.append((-inner * (0.55 - 0.5 * t), 1.0, 0.16))
        L.append(tall * (0.52 - 0.10 * t))
        K.append(inside)
    P, W, L, K = [np.array(v, dtype=float) for v in (P, W, L, K)]
    R = turned(*turn_)
    n = len(P)
    W = one(W + rr.normal(size=W.shape) * 0.10) @ R.T
    return blades(P @ R.T + np.array(at), W, np.tile([0, 0.1, 1.0], (n, 1)) @ R.T, L * rr.uniform(0.65, 1.3, n), 0.0038 + 0.045 * L, 0.0018, K + rr.uniform(-0.6, 0.1, n), ramp, finish)


def whiskers(at, long, count=4, up=0.0, f=None):
    """Fine hairs that spring from the pads (seated on f) and curve down and back, dark at the root."""
    from polish.folk import bar, together
    out = []
    x, y, z = at
    for k in range(count):
        a, q = -0.34 + 0.21 * k + up, long * (0.72 + 0.28 * ((k * 2 + 1) % 3) / 2)
        root = np.array([x + 0.0016 * (k % 2) * 2, y + 0.0050 * (k - (count - 1) / 2), z - 0.007 * (k % 2)])
        if f is not None:
            root = seat(f, [root], -0.0006)[0][0]
        pts = np.array([root + [q * u, q * (a * u + 0.10 * u - 0.24 * u * u), -q * (0.08 * u + 0.42 * u * u)] for u in (0, 0.33, 0.68, 1.0)])
        out += [bar(pts * [sg, 1, 1], [0.0011, 0.0008, 0.00055, 0.0002], 3, [0.1, 0.8, 1.0, 1.0], [('#4a4448', '#2a2630'), ('#efe9de', '#c6bfcc')], 'plain') for sg in (-1, 1)]
    return ('stone-fur-white', together(out))


# How each kind's coat lies on its throat: how long a tuft is (metres), how wide for its length, how far it stands off, how much longer in front and at the nape,
# rows of them and how many to a row; and the throat's own shade, which the lowest take, so that they end in the coat below (people.bust()) and not over it.
THROAT = {
    'mouse': (0.019, 0.34, 0.03, 1.15, 0.90, 4, 25, 1.8),               # sleek
    'cat': (0.027, 0.26, 0.06, 1.25, 0.90, 4, 24, 1.7),
    'fox': (0.036, 0.24, 0.12, 1.45, 0.85, 4, 23, 1.9),                 # a white bib
    'badger': (0.027, 0.19, 0.09, 1.10, 1.20, 4, 25, 1.25),             # coarse and close
    'raccoon': (0.030, 0.25, 0.13, 1.15, 1.10, 4, 23, 0.9),
    'boar': (0.031, 0.19, 0.16, 1.25, 1.70, 4, 26, 0.8),                # bristles, a mane behind
}


def kind_of(ramp):
    return next((k.split('-')[0] for k, v in FUR.items() if v is ramp), None)


def collar(paint, ramp, r, long, rows, each, finish='fur', seed=0):
    """The coat of the throat, from under the jaw down the neck into the collar of what is worn: short tufts that lie on the neck and lap like tiles, as each kind
    has them (THROAT; a kind that is not there, and a bird's feathers, by the numbers given), over the undercoat they lie on."""
    from polish.folk import lay
    import people
    rr = np.random.default_rng(seed + 9)
    kind = kind_of(ramp)
    size, thick, stand, front, nape, rows, each, low = THROAT.get(kind, (long * 0.52, 0.42, 0.04, 1.1, 1.0, rows + 1, each, None))
    wide = lambda u: r + 0.004 - 0.006 * np.maximum(u, 0)                                                            # noqa: E731  in under the jaw
    ring = lambda u, a: np.stack([np.sin(a) * wide(u), 0.026 - 0.062 * u, -0.022 + 0.004 * u + np.cos(a) * 1.05 * wide(u)], -1)      # noqa: E731
    own = lambda P: paint(np.stack([P[:, 0], 0.012 + 0.085 * ease(-0.015, -0.055, P[:, 2]), P[:, 2]], 1).astype(F32)) - 0.30      # noqa: E731  the throat's colour before, the nape's behind

    def shade(P, u):
        k = own(P)
        return k if low is None else k + (np.minimum(low, k + 0.5) - k) * ease(0.45, 1.0, u)
    turn_ = np.linspace(0, 2 * math.pi, 14, endpoint=False)
    us = np.array([0.0, 0.5, 0.9, 1.05])                                  # its end is drawn in to the neck, which has its own coat (people.bust()): cut off wide, it was a cuff that lifted with the chin
    under = np.array([ring(np.full(14, u), turn_) - np.stack([np.sin(turn_), 0 * turn_, np.cos(turn_)], 1) * off for u, off in zip(us, (0.003, 0.003, 0.006, 0.020))])
    k = np.array([shade(g, np.full(14, u)) for g, u in zip(under, us)]) - np.array([0.30, 0.22, 0.20, 0.35])[:, None]
    each = max(12, int(each * (0.45 + 0.55 * people.RICH)))
    row, col = np.meshgrid(np.arange(rows)[::-1], np.arange(each), indexing='ij')      # the lowest row first, the upper ones over it
    u = ((row + 0.30 * rr.normal(size=row.shape)) / max(1, rows - 1) * 0.92 - 0.02).ravel()
    a = (2 * math.pi * (col + 0.5 * (row % 2) + 0.24 * rr.normal(size=row.shape)) / each).ravel()
    u = u * 1.12                                                          # the lowest hang over the end of the jaw
    N = np.stack([np.sin(a), np.full(len(a), 0.10), np.cos(a)], 1)
    P = ring(u, a) + N * [1, 0, 1] * (0.0065 * np.maximum(u, 0))[:, None]
    side = np.stack([np.cos(a), 0 * a, -np.sin(a)], 1)
    W = np.array([0, -1.0, 0]) + N * [1, 0, 1] * (0.12 + stand * rr.uniform(0.3, 1.5, len(a)))[:, None] + side * (0.17 * rr.normal(size=len(a)))[:, None]
    before = 0.5 + 0.5 * np.cos(a)
    L = size * (nape + (front - nape) * before) * rr.uniform(0.78, 1.22, len(a)) * (1.0 + 0.25 * (u > 0.85))
    tone = shade(P, u) + rr.uniform(-0.26, 0.14, len(a))
    return [lay(under, np.clip(k, 0.05, None), ramp, finish, wrap=True, away=(0, 0.0, -0.022)),
            blades(P, W, N, L, thick * L + 0.0030, 0.11 * L + 0.0010, tone, ramp, finish, bend=np.array([0, -0.06, 0]) - one(N) * (0.10 + 0.8 * stand), root=-0.34, tip=0.16, edge=-0.13)]


FIRE = [('#070505', '#040307'), ('#2a1206', '#241008'), ('#a86410', '#b87014'), ('#f0b428', '#ffc840'), ('#8a6a40', '#6c5440'), ('#c8a060', '#a88458')]      # a dragon's iris, for eye()'s places


def swept(nose, down=0.8):
    """The way a face's fur lies: back from the nose, and the lower on the cheek the more it hangs."""
    return lambda P: one(P - np.array(nose)) + np.array([0, -1.0, -0.15]) * down * ease(0.10, 0.03, P[:, 1])[:, None]


def creature(ramp, mat, f, tint, eyes, er, lid, iris, ears, long, flow, mouth, nose=None, n=275, tris=4300, finish='fur', seed=1, neck=(0.050, 0.054), ear=(1.0, 2.0, 1.0), hollow=1.6, look=(0, 0), wide=0.8, pupil=0.34, slit=1.0, stand=0.28, rough=0.0022, out_=None, thick=0.19, heavy=1.0, gums=0.0, philtrum=None, bib=(0.060, 0.050, 3, 25), jowl=(0.032, 0.7), lash=0.0, jitter=0.13, fall=0.16, ringed=None):
    """A head finished: f, its solid without ears, gets lids, ears, a neck, a mouth and its coat. lid: (turn, open, long) of lids(); ears:
    ear_leaf()'s arguments; long(points): how long its fur is; mouth: the line of lips()."""
    import people
    f = lids(f, eyes, er, *lid)
    head = blend(0.02, f, within(path([(0, -0.10, -0.040), (0, 0.04, -0.026)], list(neck)), slab((-1, -0.045, -1), (1, 1, 1)))) if neck else f
    eyes_at = both(ell(eyes, er * 1.5))
    line = both(path(curve(mouth, 3), 0.002)) if mouth else None
    bare = head
    leaves = [ear_leaf(*e) for e in ears]
    for leaf, _ in leaves:
        head = blend(0.012, head, leaf)
    for _, cup in leaves:
        head = carve(head, cup, 0.004)
    if line:
        head = carve(head, line, 0.003)
    if rough:
        head = head.shifted(lambda P: tufts(P, rough, 0.0085, 9) * np.clip(eyes_at.d(P) / 0.02, 0, 1) * np.clip((0.045 - P[:, 2]) / 0.05, 0.05, 1))
    cups = [c.fat(0.0030) for _, c in leaves]

    def paint(P):
        k = tint(P)
        if cups:
            k = k + (hollow - k) * np.max([np.clip(-c.d(P) / 0.002, 0, 1) for c in cups], axis=0)
        return np.clip(k, 0, len(ramp) - 1)

    def shaded(P):                                                   # and darker where little of the sky is seen: in the folds, under the brow, in an ear
        N = one(slope(head, P, 0.004))
        shut = sum(np.clip(1 - head.d((P + N * q).astype(F32)) / q, 0, 1) for q in (0.007, 0.018)) / 2
        return np.clip(paint(P) - 1.5 * shut, 0, len(ramp) - 1)

    def dear(P):                                                     # round the eyes, on the muzzle, less behind
        return np.max([np.clip(1.0 - eyes_at.d(P) / 0.012, 0, 1) * 0.92, 0.70 * ease(0.0, 0.07, P[:, 2]), 0.55 * ease(0.150, 0.165, P[:, 1])], axis=0)
    lean = 0.35 + 0.65 * people.RICH                                  # a district's heads come a dozen at a time
    g = mould(head, 0.0030, tris * lean, ramp, finish, shaded, eps=0.0032, dear=dear, hold=0.15)

    def grown(P):
        L = long(P) * ease(-0.016, -0.004, P[:, 1]) * (1 - ease(0.030, 0.050, P[:, 2]) * ease(0.030, 0.015, P[:, 1])) * np.clip(eyes_at.d(P) / 0.016, 0, 1)
        if line:
            L = L * np.clip((line.d(P) - 0.003) / 0.012, 0, 1)
        for leaf, _ in leaves:
            L = L * np.clip((leaf.d(P) - 0.001) / 0.006, 0, 1)
        return L
    out = [(mat, g)]
    if n:
        out.append((mat, pelt(g, bare, int(n * lean), grown, flow, paint, ramp, finish, seed, stand, fall, thick, jitter)))
    out += [(mat, r) for r in rims(eyes, er, *lid, ramp, paint, finish, dark=lash, heavy=heavy)]
    out += [(mat, ear_hair(e, ramp, *ear, seed=seed + i, finish=finish)) for i, e in enumerate(ears) if ear]
    if jowl:                                                         # the cheeks' own fringe, from under the ear to the jaw
        rr = np.random.default_rng(seed + 20)
        for row, (y, long_) in enumerate(((0.0, 1.0), (0.013, 0.8))):
            q = np.array(curve([(0.092, 0.092 + y, -0.022), (0.090, 0.060 + y, 0.006), (0.072, 0.036 + y, 0.030), (0.050, 0.020 + y, 0.050)], 3))
            q = q + rr.normal(size=q.shape) * 0.002
            P, N = seat(bare, q, -0.001)
            u = np.linspace(0, 1, len(q))
            W = np.stack([jowl[1] * (1.1 - 0.9 * u), -0.55 - 0.5 * u, -0.30 + 0.15 * u], 1) + rr.normal(size=q.shape) * 0.10
            L = jowl[0] * long_ * rr.uniform(0.75, 1.25, len(q)) * (0.75 + 0.5 * np.sin(u * math.pi))
            k = paint(P.astype(F32)) + rr.uniform(-0.35, 0.10, len(q))
            for sg in (-1, 1):
                out.append((mat, blades(P * [sg, 1, 1], W * [sg, 1, 1], N * [sg, 1, 1], L, 0.22 * L + 0.0035, 0.0042, k, ramp, finish, bend=np.array([-0.10 * sg, -0.16, 0]))))
    if bib:
        out += [(mat, r) for r in collar(paint, ramp, *bib, finish=finish, seed=seed)]
    if mouth:
        out += [(mat, r) for r in lips(bare, mouth, ramp, paint, finish, dark=gums, philtrum=philtrum)]
    if nose is not None:
        out.append(('stone-fur-black' if nose[4] is NOSE else 'stone-skin', snout(*nose)))
    out_ = lid[0] * 0.55 if out_ is None else out_
    for sg in (-1, 1):
        m, g = eye((sg * eyes[0], eyes[1], eyes[2]), er, 'amber' if ringed else iris, (sg * out_ + look[0], look[1]), wide, pupil, slit)
        out.append((m, Skin(g.V, g.L.reshape(-1, 3), g.N, g.K, ringed, 'eye') if ringed else g))
    return out


def horn(pts, r, ramp, rings=11, sides=7, flat=None, tip=0.0015, finish='plain'):
    """A horn along pts: a ridge at every ring, dark in the grooves, worn pale to its point."""
    from polish.folk import bar
    n = rings * 2 + 1
    line = np.array(curve(pts, 8))
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    line = np.stack([np.interp(np.linspace(0, d[-1], n), d, line[:, i]) for i in range(3)], 1)
    u = np.linspace(0, 1, n)
    ridge = np.where(np.arange(n) % 2, 1.0, 0.0) * (1 - ease(0.72, 0.95, u))
    top = len(ramp) - 1
    return bar(line, (r + (tip - r) * u ** 0.85) * (0.90 + 0.16 * ridge), sides, np.clip(top * (0.10 + 0.72 * u + 0.30 * ridge), 0, top), ramp, finish, flat)


def fur(kind, coat=None):
    """The ramp of a coat, for the head and for the throat, arms and tail that go with it (people.person()). coat: another of FUR's of its
    kind ('old', 'smoke' ...), so that two of a kind are told apart; a district's have one of their own."""
    import people
    if coat is None and people.RICH < 0.6:
        coat = {'badger': 'old', 'raccoon': 'dark', 'boar': 'dark', 'mouse': 'grey'}.get(kind)
    return FUR.get('%s-%s' % (kind, coat), FUR[kind])


def beast(kind, look=(0, 0), years=0, coat=None):
    ramp, mat = fur(kind, coat), MAT[kind]
    low = lambda P, a=0.090, b=0.035: ease(a, b, P[:, 1])                # noqa: E731  how far down the cheek
    if kind == 'cat':
        eyes, er = (0.040, 0.098, 0.060), 0.0215
        f = blend(0.03, ell((0, 0.100, -0.010), (0.086, 0.078, 0.086)), both(ell((0.046, 0.060, 0.030), (0.036, 0.030, 0.036))), ell((0, 0.052, 0.058), (0.034, 0.028, 0.036)))
        f = blend(0.012, f, path([(0, 0.118, 0.062), (0, 0.090, 0.082), (0, 0.070, 0.098)], [0.0150, 0.0125, 0.0105]), both(ell((0.0140, 0.0495, 0.0900), (0.0180, 0.0145, 0.0165))), ell((0, 0.0330, 0.0800), (0.0165, 0.0110, 0.0160)), both(path([(0.016, 0.121, 0.070), (0.040, 0.128, 0.062), (0.064, 0.116, 0.040)], [0.006, 0.0085, 0.006])))

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            k = 1.55 + 0.15 * noise(P, 0.02, 2)
            brow = np.sin(x * 300 + 0.9) * ease(0.112, 0.128, y) * ease(0.062, 0.050, x)                                 # the M over the eyes, its strokes run back over the crown
            cheek = np.sin((y - 0.34 * z) * 270 + 0.4) * ease(0.046, 0.060, x) * ease(0.120, 0.105, y) * ease(0.030, 0.045, y)
            k -= 1.45 * np.clip(1.7 * np.maximum(brow, cheek) - 0.2, 0, 1)
            k += 1.8 * ease(0.064, 0.050, y + 0.35 * x) * ease(0.02, 0.05, z) + 1.5 * ease(0.03, 0.0, y) * ease(-0.050, -0.015, z)
            return k + 1.0 * np.clip(1.25 - np.linalg.norm(np.stack([x - 0.040, (y - 0.097) * 1.15], axis=1), axis=1) / 0.028, 0, 1)
        long = lambda P: (0.0105 + 0.024 * low(P) * ease(0.075, 0.040, P[:, 2]) + 0.007 * ease(0.03, -0.05, P[:, 2])) * ease(0.092, 0.066, P[:, 2])      # noqa: E731
        out = creature(ramp, mat, f, tint, eyes, er, (16, 0.0112, 0.0190), 'green', [(( sg * 0.052, 0.148, -0.012), 0.084, 0.076, 0.015, (-8, sg * 16, -sg * 20)) for sg in (-1, 1)], long, swept((0, 0.066, 0.10)), [(0, 0.0420, 0.108), (0.0075, 0.0372, 0.106), (0.0170, 0.0372, 0.0980), (0.0270, 0.0430, 0.0840)], ((0, 0.0640, 0.1070), 0.0100, 0.0068, 0.0066, PINK, 8), look=look, slit=0.45, out_=5.5, heavy=0.55, ear=(0.7, 2.6, 1.0), jowl=(0.030, 0.7), philtrum=(0, 0.058, 0.111))
        out.append(whiskers((0.020, 0.050, 0.100), 0.105, 4, f=f))
    elif kind == 'boar':
        eyes, er = (0.052, 0.114, 0.052), 0.0165
        f = blend(0.05, ell((0, 0.105, -0.018), (0.096, 0.090, 0.092)), both(ell((0.056, 0.058, 0.004), (0.042, 0.044, 0.050))), path([(0, 0.108, 0.020), (0, 0.082, 0.090), (0, 0.058, 0.170)], [0.066, 0.044, 0.0315]))
        f = blend(0.02, f, path([(0, 0.014, 0.030), (0, 0.022, 0.136)], [0.032, 0.0190]), both(path([(0.016, 0.142, 0.048), (0.040, 0.142, 0.054), (0.066, 0.124, 0.034)], [0.012, 0.0140, 0.010])), both(ell((0.026, 0.048, 0.140), (0.016, 0.018, 0.030))))
        folds = lambda P: 0.0022 * np.sin(P[:, 2] * 330 + 0.8 * np.sin(P[:, 0] * 60)) * ease(0.095, 0.115, P[:, 2]) * ease(0.172, 0.160, P[:, 2]) * ease(0.055, 0.070, P[:, 1])      # noqa: E731  the skin of the snout, in wrinkles
        f = f.shifted(folds)

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            return 0.95 + 0.40 * noise(P, 0.016, 2) - 0.55 * ease(0.11, 0.15, z) - 0.5 * ease(0.15, 0.19, y) + 1.0 * ease(0.060, 0.030, y) * ease(0.030, 0.060, x) * ease(-0.02, 0.03, z) - 110 * np.minimum(folds(P), 0) * -1.0
        long = lambda P: (0.0150 + 0.020 * low(P, 0.080, 0.020) + 0.010 * ease(0.02, -0.06, P[:, 2])) * ease(0.120, 0.080, P[:, 2])      # noqa: E731
        out = creature(ramp, mat, f, tint, eyes, er, (32, 0.0092, 0.0150), 'amber', [((sg * 0.074, 0.150, -0.022), 0.090, 0.064, 0.014, (6, sg * 26, -sg * 40)) for sg in (-1, 1)], long, swept((0, 0.06, 0.16)), [(0.0, 0.0330, 0.182), (0.018, 0.0335, 0.170), (0.034, 0.0350, 0.130), (0.046, 0.0440, 0.082)], look=look, wide=0.95, out_=14.3, neck=(0.074, 0.080), bib=(0.080, 0.052, 3, 24), jowl=(0.040, 0.45), ear=(0.6, 1.6, 1.3), hollow=0.8, rough=0.004, thick=0.17, heavy=1.4, n=245)
        disc = carve(blend(0.004, within(ell((0, 0.059, 0.192), (0.0390, 0.0330, 0.0300)), slab((-1, -1, 0.184), (1, 1, 0.2070)), 0.006), both(ell((0.013, 0.040, 0.194), (0.017, 0.011, 0.011)))), both(ell((0.0145, 0.058, 0.2080), (0.0066, 0.0105, 0.0115), (0, 0, -14))), 0.003)
        out.append(('stone-skin', mould(disc, 0.0022, 520, [('#2a1a18', '#1c1218'), ('#6c463f', '#4e363a'), ('#946a60', '#6e4f52')], 'wet', lambda P: np.clip(1.1 + 0.8 * ease(0.055, 0.088, P[:, 1]) + 0.3 * noise(P, 0.008, 4) - 2.2 * np.clip(1 - np.maximum(both(ell((0.0145, 0.058, 0.2060), (0.0066, 0.0105, 0.0115), (0, 0, -14))).d(P), 0) / 0.002, 0, 1), 0, 2))))
        for sg in (-1, 1):
            tusk = path(curve([(sg * 0.026, 0.028, 0.132), (sg * 0.047, 0.032, 0.146), (sg * 0.057, 0.058, 0.146), (sg * 0.055, 0.086, 0.136)], 4), along([0.0105, 0.0100, 0.0070, 0.0012], 13))
            out.append(('stone-horn', mould(tusk, 0.0022, 300, [('#7a6440', '#5a4a40'), ('#d8c8a0', '#a89a8c'), ('#f4ecd6', '#d8d0c8')], 'wet', lambda P: np.clip(0.5 + 1.6 * ease(0.030, 0.062, P[:, 1]) + 0.3 * noise(P, 0.006, 1), 0, 2))))
        ridge = np.array(curve([(0, 0.176, 0.056), (0, 0.194, 0.006), (0, 0.184, -0.060), (0, 0.120, -0.108)], 9))
        rr = np.random.default_rng(5)
        roots = np.concatenate([ridge + [x, -0.006 - abs(x) * 0.5, 0] + rr.normal(size=ridge.shape) * [0.002, 0.001, 0.003] for x in (-0.011, 0.001, 0.012)])
        up = one(np.stack([roots[:, 0] * 14, roots[:, 1] - 0.09, roots[:, 2] + 0.03], axis=1))
        ways = one(up * [1, 1, 1] + [0, 0.15, -0.75] + rr.normal(size=up.shape) * 0.12)
        out.append(('stone-fur-black', blades(roots, ways, np.cross([1.0, 0, 0], ways) + rr.normal(size=up.shape) * 0.5, 0.050 * rr.uniform(0.7, 1.2, len(roots)), 0.0105, 0.0034, 0.35 + rr.uniform(-0.3, 0.3, len(roots)), ramp, 'fur', bend=np.array([0, 0.0, -0.22]), tip=1.1)))
    elif kind == 'mouse':
        eyes, er = (0.047, 0.093, 0.056), 0.0205
        f = blend(0.035, ell((0, 0.098, -0.012), (0.084, 0.076, 0.086)), path([(0, 0.084, 0.040), (0, 0.066, 0.092), (0, 0.057, 0.124)], [0.050, 0.0270, 0.0135]), both(ell((0.044, 0.052, 0.022), (0.036, 0.032, 0.038))))
        f = blend(0.008, f, both(ell((0.0105, 0.0480, 0.1080), (0.0135, 0.0115, 0.0145))), ell((0, 0.0310, 0.0900), (0.0130, 0.0085, 0.0140)), both(path([(0.018, 0.116, 0.066), (0.044, 0.122, 0.058), (0.064, 0.110, 0.038)], [0.005, 0.007, 0.005])))

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            return 1.10 + 0.20 * noise(P, 0.018, 2) - 0.45 * ease(0.02, 0.0, x) * ease(0.085, 0.11, y) - 0.30 * ease(0.13, 0.17, y) + 1.5 * ease(0.066, 0.046, y + 0.12 * x) * ease(-0.050, -0.015, z) + 0.6 * np.clip(1.2 - np.linalg.norm(np.stack([x - 0.047, (y - 0.093) * 1.1], axis=1), axis=1) / 0.028, 0, 1)
        long = lambda P: (0.0100 + 0.018 * low(P) * ease(0.080, 0.045, P[:, 2]) + 0.006 * ease(0.03, -0.05, P[:, 2])) * ease(0.105, 0.070, P[:, 2])      # noqa: E731
        out = creature(ramp, mat, f, tint, eyes, er, (30, 0.0150, 0.0182), 'black', [((sg * 0.066, 0.150, -0.020), 0.108, 0.104, 0.013, (-10, sg * 18, -sg * 30), True) for sg in (-1, 1)], long, swept((0, 0.06, 0.12)), [(0, 0.0400, 0.1200), (0.0070, 0.0365, 0.1160), (0.0160, 0.0370, 0.1020), (0.0240, 0.0420, 0.0840)], ((0, 0.0600, 0.1350), 0.0088, 0.0070, 0.0068, PINK, 6), look=look, wide=1.1, pupil=0.60, out_=13.2, lash=0.35, ear=(0.8, 2.0, 0.7), jowl=(0.022, 0.6), hollow=1.2, philtrum=(0, 0.054, 0.136), n=240)
        for sg in (-1, 1):                                            # the skin in an ear's hollow, pink, its veins
            ear = ((sg * 0.066, 0.150, -0.020), 0.108, 0.104, 0.013, (-10, sg * 18, -sg * 30), True)
            out.append(('stone-skin', hollowed(ear, [('#6a3a38', '#4a2832'), ('#c88478', '#9a6068'), ('#e8b4a4', '#c08c92')])))
        out.append(whiskers((0.017, 0.049, 0.116), 0.105, 4, f=f))
        for sg in (-1, 1):                                            # two front teeth
            out.append(('stone-horn', shell(move(prism([(-0.0034, 0.002), (0.0034, 0.002), (0.0029, -0.0095), (-0.0029, -0.0095)], -0.0012, 0.0012, 'z', 0.0006), sg * 0.0036, 0.0370, 0.1125), [('#f0e8d2', '#cfc4b8')], 'plain')))
    elif kind == 'badger':
        eyes, er = (0.040, 0.094, 0.064), 0.0168
        f = blend(0.045, ell((0, 0.100, -0.014), (0.086, 0.076, 0.090)), path([(0, 0.095, 0.030), (0, 0.077, 0.092), (0, 0.063, 0.146)], [0.058, 0.0380, 0.0245]), both(ell((0.054, 0.056, 0.006), (0.040, 0.038, 0.050))))
        f = blend(0.012, f, path([(0, 0.029, 0.046), (0, 0.0315, 0.130)], [0.026, 0.0155]), both(ell((0.0135, 0.0490, 0.1360), (0.0170, 0.0145, 0.0250))), both(path([(0.012, 0.113, 0.074), (0.033, 0.118, 0.068), (0.056, 0.104, 0.046)], [0.008, 0.0110, 0.008])))

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            mid = 0.0125 + 0.014 * ease(0.11, -0.04, z)                # the white blaze, wider as it goes back
            band = 0.036 + 0.028 * ease(0.135, 0.060, z)               # wide enough to hold the eye
            dark = ease(mid - 0.003, mid + 0.003, x) * ease(band + 0.004, band - 0.004, x + 0.32 * np.maximum(0.066 - y, 0)) * ease(0.050, 0.060, y) * ease(-0.085, -0.055, z)
            k = 2.35 - 2.35 * dark - 0.35 * ease(0.03, 0.09, z) * (1 - dark)
            return k - 1.2 * ease(-0.04, -0.085, z) * (1 - dark) - 0.9 * ease(0.012, -0.022, y) * (1 - dark) + 0.14 * noise(P, 0.012, 2)
        long = lambda P: (0.0125 + 0.026 * low(P) * ease(0.090, 0.050, P[:, 2]) + 0.009 * ease(0.03, -0.05, P[:, 2])) * ease(0.118, 0.078, P[:, 2])      # noqa: E731
        out = creature(ramp, mat, f, tint, eyes, er, (26, 0.0116, 0.0154), 'black', [((sg * 0.072, 0.142, -0.024), 0.046, 0.058, 0.014, (0, sg * 24, -sg * 34), True) for sg in (-1, 1)], long, swept((0, 0.066, 0.15)), [(0, 0.0400, 0.1620), (0.0130, 0.0385, 0.1530), (0.0250, 0.0395, 0.1240), (0.0370, 0.0480, 0.0840)], ((0, 0.0665, 0.1660), 0.0180, 0.0128, 0.0118, NOSE, 10), look=look, wide=1.0, out_=9.9, ear=(2.9, 1.6, 1.0), jowl=(0.040, 0.65), hollow=0.4, heavy=0.8, lash=1.25, ringed=[('#070505', '#040307'), ('#1c0e08', '#140a08'), ('#6a3a18', '#7a4420'), ('#b06a30', '#c47c3a'), ('#8a7870', '#6c6068'), ('#d0c4bc', '#aca0a8')], philtrum=(0, 0.054, 0.170))
        out.append(whiskers((0.022, 0.050, 0.140), 0.062, 4, f=f))
    elif kind == 'raccoon':
        eyes, er = (0.041, 0.094, 0.062), 0.0160
        f = blend(0.04, ell((0, 0.102, -0.012), (0.088, 0.076, 0.086)), path([(0, 0.090, 0.036), (0, 0.069, 0.092), (0, 0.058, 0.128)], [0.052, 0.0290, 0.0180]), both(ell((0.060, 0.060, 0.006), (0.044, 0.034, 0.042))))
        f = blend(0.010, f, path([(0, 0.032, 0.050), (0, 0.0335, 0.108)], [0.022, 0.0125]), both(ell((0.0115, 0.0485, 0.1140), (0.0145, 0.0120, 0.0160))), both(path([(0.014, 0.114, 0.070), (0.036, 0.120, 0.064), (0.060, 0.108, 0.044)], [0.006, 0.0090, 0.006])))

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            u, v = x - 0.050, y - 0.088 + 0.28 * (x - 0.04)
            mask = ease(1.10, 0.88, np.sqrt((u / 0.046) ** 2 + (v / 0.0225) ** 2)) * ease(0.0, 0.03, z)
            bridge = ease(0.011, 0.006, x) * ease(0.060, 0.075, y) * ease(0.03, 0.06, z) * ease(0.165, 0.150, y)
            brow = ease(0.0115, 0.005, np.abs(v - 0.0310 - 0.05 * x)) * ease(0.094, 0.082, x) * ease(0.010, 0.018, x) * ease(-0.01, 0.02, z)
            muzzle = ease(0.076, 0.062, y + 0.2 * x) * ease(0.05, 0.075, z)
            k = 1.0 + 0.25 * noise(P, 0.014, 2) - 0.45 * ease(0.15, 0.18, y) - 0.5 * ease(0.02, -0.02, y)
            k = k + (2.4 - k) * np.maximum(np.maximum(brow, muzzle), 0.9 * ease(0.075, 0.088, x) * ease(0.02, 0.05, y) * ease(0.115, 0.09, y) * ease(-0.05, 0.0, z))
            return k * (1 - np.maximum(mask, 0.85 * bridge))
        long = lambda P: (0.0125 + 0.030 * low(P, 0.095, 0.050) * ease(0.080, 0.045, P[:, 2]) + 0.009 * ease(0.03, -0.05, P[:, 2])) * ease(0.105, 0.072, P[:, 2])      # noqa: E731
        out = creature(ramp, mat, f, tint, eyes, er, (24, 0.0116, 0.0150), 'amber', [((sg * 0.066, 0.146, -0.016), 0.060, 0.062, 0.015, (-4, sg * 20, -sg * 28), True) for sg in (-1, 1)], long, swept((0, 0.066, 0.12), 0.45), [(0, 0.0425, 0.1330), (0.0100, 0.0385, 0.1260), (0.0200, 0.0390, 0.1060), (0.0300, 0.0460, 0.0800)], ((0, 0.0625, 0.1420), 0.0140, 0.0102, 0.0095, NOSE, 8), look=look, wide=1.0, out_=8.8, ear=(2.9, 1.9, 1.2), jowl=(0.050, 1.1), hollow=0.7, philtrum=(0, 0.052, 0.144), stand=0.34)
        out.append(whiskers((0.019, 0.050, 0.118), 0.085, 4, f=f))
    else:                                                            # the fox
        eyes, er = (0.038, 0.097, 0.062), 0.0150
        f = blend(0.04, ell((0, 0.102, -0.012), (0.082, 0.074, 0.084)), path([(0, 0.094, 0.036), (0, 0.073, 0.100), (0, 0.060, 0.156)], [0.050, 0.0300, 0.0168]), both(ell((0.050, 0.060, 0.006), (0.036, 0.030, 0.044))))
        f = blend(0.010, f, path([(0, 0.034, 0.040), (0, 0.0405, 0.142)], [0.026, 0.0115]), both(ell((0.0095, 0.0515, 0.1400), (0.0125, 0.0105, 0.0240))), both(path([(0.012, 0.115, 0.070), (0.032, 0.121, 0.064), (0.056, 0.110, 0.046)], [0.006, 0.0085, 0.006])))

        def tint(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            white = np.maximum(ease(0.065, 0.054, y + 0.06 * ease(0.09, 0.03, z) * (x < 0.02)) * ease(0.02, 0.06, z), ease(0.050, 0.066, x + 0.55 * np.maximum(0.055 - y, 0)) * ease(0.088, 0.070, y))
            k = 1.0 + 0.16 * noise(P, 0.016, 2) + 1.35 * white + 0.35 * ease(0.012, 0.006, np.abs(y - 0.122 - 0.1 * x)) * ease(0.055, 0.045, x) * ease(0.012, 0.02, x) * ease(0.03, 0.05, z)
            tear = np.clip(1.2 - np.linalg.norm(np.stack([(x - 0.0235 + 0.10 * (z - 0.09)) / 0.0070, (y - 0.080 + 0.32 * (z - 0.09)) / 0.0075, (z - 0.096) / 0.030], axis=1), axis=1), 0, 1)      # from the eye's corner down the muzzle
            k = k + (0.05 - k) * np.clip(1.6 * tear, 0, 1) + 1.6 * ease(0.03, 0.01, y)
            return k - 1.0 * ease(0.200, 0.225, y)                     # black tips
        long = lambda P: (0.0115 + 0.032 * low(P, 0.095, 0.045) * ease(0.085, 0.045, P[:, 2]) + 0.009 * ease(0.03, -0.05, P[:, 2])) * ease(0.115, 0.078, P[:, 2])      # noqa: E731
        out = creature(ramp, mat, f, tint, eyes, er, (24, 0.0074, 0.0150), 'amber', [((sg * 0.052, 0.142, -0.014), 0.114, 0.076, 0.016, (-6, sg * 14, -sg * 15)) for sg in (-1, 1)], long, swept((0, 0.066, 0.15), 0.55), [(0, 0.0455, 0.1660), (0.0090, 0.0445, 0.1580), (0.0190, 0.0450, 0.1280), (0.0310, 0.0530, 0.0850)], ((0, 0.0655, 0.1730), 0.0122, 0.0094, 0.0090, NOSE, 8), look=look, slit=0.5, wide=1.0, out_=8.8, ear=(0.15, 2.7, 1.0), jowl=(0.048, 1.0), hollow=2.0, stand=0.32, philtrum=(0, 0.056, 0.176))
        out.append(whiskers((0.015, 0.053, 0.146), 0.074, 4, f=f))
    return out


def hollowed(ear, ramp, rows=4, cols=6):
    """The bare skin in the hollow of a round ear of ear_leaf(): paler to its rim, veined, dark at its root."""
    from polish.folk import lay
    at, tall, wide, deep, turn_ = ear[:5]
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = turned(*turn_), at
    G, K = [], []
    for i, r in enumerate(np.linspace(0.12, 0.86, rows)):
        a = np.linspace(0, 2 * math.pi, cols * 2, endpoint=False)
        p = np.stack([np.cos(a) * r * wide * 0.40, tall * (0.40 + 0.52 * r * np.sin(a) * 0.98), np.full(len(a), deep * (0.14 + 0.62 * r * r))], axis=1)
        G.append(p @ M[:3, :3].T + M[:3, 3])
        K.append(np.clip(0.75 + 1.0 * r * r + 0.22 * np.cos(a * 5 + r * 2) * r - 0.9 * ease(-0.2, -0.95, np.sin(a)) * r, 0, 2))
    return lay(np.array(G), np.array(K), ramp, 'skin', wrap=True, away=np.array(at) - M[:3, 2] * 0.5 + [0, 0.04, 0])
