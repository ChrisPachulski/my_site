# The faces that hang in these rooms, each cut as one closed solid (sculpt.py): the ancestors' masks in wax, the folk's portraits in marble,
# and the mouth over the counting house's desk. Metres at life size: x to its left, y up, z the way it looks, the eyes at the origin's height.
import math

import numpy as np

import sculpt as S
from tkit import TAU


def human(age=60, wide=1.0, long=1.0, nose=1.0, brow=1.0, jaw=1.0, beard=0.0, hair='crop', seed=0):
    """A person's head to the back of the ears, the eyes shut: skull, brow, sockets, lids, nose, lips, folds as old as the age; hair in locks."""
    old = min(1.0, max(0.0, (age - 25) / 50))
    r = np.random.default_rng(900 + seed)
    half = [S.ell((0.0, 0.050, -0.030), (0.077 * wide, 0.093, 0.093)), S.ell((0.020, -0.045 * long, 0.004), (0.044 * wide * jaw, 0.062 * long, 0.062)),
            S.ell((0.0, -0.098 * long, 0.048), (0.024 * jaw, 0.020, 0.020)), S.ell((0.043 * wide, -0.018, 0.040), (0.023, 0.019 + 0.004 * (1 - old), 0.024)),
            S.path([(0.056 * wide * jaw, -0.030, -0.012), (0.050 * wide * jaw, -0.072 * long, 0.002), (0.022 * jaw, -0.098 * long, 0.036)], [0.018, 0.017, 0.014])]
    f = S.both(S.blend(0.034, *half))
    f = S.blend(0.016, f, S.both(S.path([(0.0, 0.026, 0.066), (0.020, 0.033, 0.0660), (0.042 * wide, 0.031, 0.053), (0.058 * wide, 0.018, 0.034)], [0.0085 * brow, 0.0100 * brow, 0.0090 * brow, 0.006])))
    f = S.carve(f, S.both(S.ell((0.031 * wide, 0.006, 0.080), (0.0190, 0.0125, 0.0190))), 0.012)
    f = S.blend(0.004, f, S.both(S.ell((0.031 * wide, 0.004, 0.0500), (0.0155, 0.0120, 0.0160))))                               # the eye under its lid
    f = S.carve(f, S.both(S.path(S.curve([(0.0165 * wide, 0.0005, 0.0635), (0.026 * wide, -0.0040, 0.0680), (0.036 * wide, -0.0035, 0.0665), (0.0465 * wide, 0.0015, 0.0580)], 4), 0.0013)), 0.0015)      # the lashes' line
    f = S.blend(0.011, f, S.path([(0, 0.026, 0.066), (0, 0.004, 0.078 + 0.004 * nose), (0, -0.016, 0.084 + 0.008 * nose), (0, -0.027, 0.083 + 0.007 * nose)], [0.0070, 0.0072, 0.0088, 0.0092]))
    f = S.blend(0.007, f, S.both(S.ell((0.0125, -0.029, 0.0785), (0.0072, 0.0062, 0.0095))))
    f = S.carve(f, S.both(S.ell((0.0065, -0.0370, 0.0835), (0.0034, 0.0030, 0.0050))), 0.002)
    lip = lambda y, z, ra, rb: S.path(S.curve([(-0.0245, y - 0.0015, z - 0.013), (-0.011, y + 0.0014, z - 0.002), (0, y, z), (0.011, y + 0.0014, z - 0.002), (0.0245, y - 0.0015, z - 0.013)], 4), S.along([ra, rb, rb * 0.92, rb, ra], 17))
    ym = -0.058 * long
    f = S.blend(0.010, f, S.ell((0, ym, 0.054), (0.032, 0.022, 0.024)))
    f = S.blend(0.0045, f, lip(ym + 0.0045, 0.0785, 0.0016, 0.0042), lip(ym - 0.0060, 0.0770, 0.0016, 0.0050))
    f = S.carve(f, lip(ym - 0.0004, 0.0830, 0.0012, 0.0016), 0.0018)
    f = S.carve(f, S.both(S.path(S.curve([(0.0195, -0.026, 0.0760), (0.0300, -0.043, 0.0665), (0.0335, ym - 0.004, 0.0560)], 4), S.along([0.0016, 0.0016 + 0.0016 * old, 0.0008], 9))), 0.008)
    if old > 0.4:                                                    # the brow's lines, and the hollows of an old cheek
        for y in (0.056, 0.067):
            f = S.carve(f, S.path(S.curve([(-0.034, y, 0.0560), (0, y + 0.004, 0.0665), (0.034, y, 0.0560)], 5), 0.0011 * old), 0.004)
        f = S.carve(f, S.both(S.ell((0.052 * wide, -0.052, 0.048), (0.016, 0.022, 0.014))), 0.022)
    f = S.blend(0.006, f, S.both(S.path(S.curve([(0.074 * wide, 0.018, -0.010), (0.085 * wide, 0.012, -0.018), (0.083 * wide, -0.010, -0.014), (0.073 * wide, -0.026, -0.004)], 4), S.along([0.006, 0.0075, 0.0065, 0.0055], 13))))
    locks = []
    if hair == 'crop':                                               # combed forward, each lock a comma over the brow
        for row, (y, z, n, reach) in enumerate(((0.128, 0.012, 7, 0.062), (0.106, 0.040, 9, 0.072))):
            for k in range(n):
                x = reach * (2 * k / (n - 1) - 1) * wide
                z_ = z - 3.6 * x * x
                bend = 0.007 * (1 if k % 2 else -1) + 0.003 * r.standard_normal()
                locks.append(S.path(S.curve([(x * 0.82, y + 0.016, z_ - 0.030), (x, y + 0.006, z_ - 0.002), (x + bend, y - 0.017, z_ + 0.012 - 0.6 * abs(x) * row), (x + 2.1 * bend, y - 0.031, z_ + 0.0125 - 0.7 * abs(x) * row)], 3), S.along([0.010, 0.0115, 0.0085, 0.003], 10)))
        for s in (-1, 1):
            for k in range(4):
                locks.append(S.path(S.curve([(s * 0.066 * wide, 0.100 - 0.020 * k, 0.004), (s * 0.078 * wide, 0.082 - 0.020 * k, 0.006), (s * 0.075 * wide, 0.063 - 0.020 * k, 0.018)], 3), S.along([0.010, 0.0100, 0.004], 7)))
    elif hair == 'waves':                                            # parted in the middle, in waves to the ears, a plait over the crown
        for s in (-1, 1):
            for k in range(6):
                pts = [(s * (0.004 + 0.0), 0.139 - 0.011 * k, 0.006 + 0.0125 * k), (s * 0.030 * wide, 0.129 - 0.0125 * k, 0.004 + 0.0125 * k - 0.004), (s * 0.056 * wide, 0.100 - 0.013 * k, 0.010 * k - 0.010), (s * 0.077 * wide, 0.062 - 0.012 * k, 0.0055 * k - 0.014), (s * 0.084 * wide, 0.020 - 0.008 * k, -0.010)]
                locks.append(S.path([(x + s * 0.0016 * math.sin(2.1 * i + k), y + 0.0032 * math.sin(1.9 * i + 1.2 * k), z) for i, (x, y, z) in enumerate(S.curve(pts, 5))], S.along([0.006, 0.0085, 0.0085, 0.0078, 0.004], 21)))
        for k in range(13):
            a = math.pi * (k + 0.5) / 13
            locks.append(S.ell((0.080 * math.cos(a) * wide, 0.052 + 0.102 * math.sin(a), -0.012), (0.0125, 0.0125, 0.0135)))
    elif hair == 'curls':
        for k in range(46):
            a, u = math.radians(-8 + 196 * ((k * 0.618) % 1.0)), (k + 0.5) / 46
            rr = 0.066 + 0.030 * (1 - u)
            c = (1.02 * rr * math.cos(a) * wide, 0.050 + 1.03 * rr * math.sin(a) + 0.010 * u, 0.034 * u - 0.012 + 0.016 * math.sin(a))
            locks.append(S.ell(c, 0.0125 + 0.002 * r.random()))
    if beard:
        f = S.blend(0.016, f, S.ell((0, -0.098 * long, 0.034), (0.046 * jaw, 0.026 + 0.022 * beard, 0.036)))
        for k in range(17):
            a = math.pi * (k / 16)
            x, y = 0.066 * math.cos(a) * jaw * wide, -0.040 - 0.066 * math.sin(a) * long
            z = 0.010 + 0.046 * math.sin(a)
            d = 0.030 + 0.034 * beard * math.sin(a)
            locks.append(S.path(S.curve([(x, y, z), (x * 1.02 + 0.006 * (-1) ** k, y - d * 0.5, z + 0.004), (x * 0.94 - 0.004 * (-1) ** k, y - d, z - 0.004)], 3), S.along([0.0095, 0.0100, 0.003], 7)))
        for s in (-1, 1):
            locks.append(S.path(S.curve([(s * 0.004, -0.041, 0.0860), (s * 0.018, -0.047, 0.0800), (s * 0.033, -0.066, 0.0620)], 4), S.along([0.0048, 0.0062, 0.0022], 9)))
            for k in range(5):
                x = s * (0.006 + 0.010 * k)
                locks.append(S.path([(x, -0.080 * long, 0.070 - 0.10 * abs(x)), (x * 1.1, -0.100 * long - 0.012 * beard, 0.068 - 0.2 * abs(x)), (x * 0.9 + 0.004, -0.118 * long - 0.030 * beard, 0.052)], [0.0055, 0.0068, 0.0025]))
    return S.blend(0.0045, f, *locks) if locks else f


# Who the masks are of: old and young, two women, a beard, a broken nose.
KIN = (dict(age=74, beard=1.0, hair='crop', nose=1.2, long=1.03, seed=1), dict(age=36, hair='waves', wide=0.93, jaw=0.86, brow=0.6, nose=0.7, seed=2), dict(age=50, hair='curls', beard=0.35, wide=1.05, nose=1.1, seed=3), dict(age=66, hair='waves', wide=0.98, jaw=0.95, brow=0.8, seed=4))


def cut(f, step, tris, dear=None):
    """A solid's skin at exactly so many triangles: the town's figures are thinned by how far off they are drawn (sculpt.LEVEL), and these hang at arm's length."""
    level, S.LEVEL = S.LEVEL, 1.0
    try:
        return S.mould(f, step, tris, None, 'skin', dear=dear)
    finally:
        S.LEVEL = level


def near_face(P):
    """Where a head's triangles go first: the eyes, the nose, the mouth."""
    q = P - np.array([0.0, -0.020, 0.075], dtype=P.dtype)
    return np.clip(1.15 - np.sqrt((q * q / np.array([0.058, 0.060, 0.050]) ** 2).sum(axis=1)) * 0.55, 0, 0.7)


def mask(k, tris=2400):
    """An ancestor's mask: the face and the hair to behind the ears, its back flat at z = -0.004."""
    f = S.within(human(**KIN[k % len(KIN)]), S.slab((-0.2, -0.3, -0.004), (0.2, 0.3, 0.3)), 0.004)
    return cut(f, 0.0036, tris, near_face)


def wreath(add, n=26):
    """Two sprays of bay that meet over the brow, on the hair of a head cut by human(). add(leaf corners)."""
    for s in (-1, 1):
        for j in range(n // 2):
            t = (j + 0.4) / (n // 2)
            a = math.radians(92 - 84 * t)                            # from over the ear, up to the parting
            side = -1 if j % 2 else 1
            c = np.array([s * 0.090 * math.sin(a), 0.088 + 0.030 * (1 - math.sin(a)) + 0.008 * side, 0.004 + 0.066 * math.cos(a)])
            along = np.array([-s * math.cos(a), 0.24 + 0.38 * side, math.sin(a) * 0.75])
            along /= np.linalg.norm(along)
            out = np.array([s * math.sin(a), 0.35, math.cos(a)])
            out /= np.linalg.norm(out)
            wide = np.cross(out, along)
            add(c, along, wide, out)


def leaf(c, along, wide, out, long=0.040, half=0.0105):
    """One bay leaf: a keel, two sides, a lift at its tip. -> its two halves as (line, line)."""
    line = [c - along * long * 0.35, c + along * long * 0.05 + out * 0.004, c + along * long * 0.65 + out * 0.009]
    halves = []
    for s in (-1, 1):
        halves.append((line, [line[0], c + along * long * 0.10 + wide * s * half + out * 0.0005, line[2]]))
    return halves


def beast(kind):
    """One of the folk to the shoulders' top: skull, muzzle, brow, eyes, ears and a ruff."""
    P, E, B = S.path, S.ell, S.blend
    if kind == 'fox':
        f = B(0.030, E((0, 0.030, -0.015), (0.062, 0.058, 0.070)), S.both(E((0.040, -0.014, 0.010), (0.034, 0.034, 0.040))))
        f = B(0.020, f, P([(0, 0.004, 0.030), (0, -0.018, 0.085), (0, -0.026, 0.122)], [0.036, 0.0215, 0.0125]))
        f = B(0.004, f, E((0, -0.016, 0.134), (0.0095, 0.0075, 0.0080)))
        ears = B(0.004, P([(0.036, 0.066, -0.014), (0.050, 0.104, -0.018), (0.060, 0.138, -0.020)], [0.026, 0.017, 0.003], ((0.25, 0, 1), 0.42)))
        f = B(0.008, f, S.both(ears))
        f = S.carve(f, S.both(P([(0.040, 0.078, 0.000), (0.050, 0.104, -0.006), (0.057, 0.124, -0.012)], [0.014, 0.009, 0.002], ((0.25, 0, 1), 0.55))), 0.004)
        eye, mouth, tuft = (0.030, 0.022, 0.044), [(0.004, -0.0345, 0.128), (0.016, -0.036, 0.092), (0.034, -0.026, 0.058)], 9
    elif kind == 'bear':
        f = B(0.034, E((0, 0.034, -0.012), (0.078, 0.070, 0.078)), S.both(E((0.046, -0.014, 0.006), (0.038, 0.040, 0.046))))
        f = B(0.022, f, P([(0, -0.004, 0.040), (0, -0.016, 0.086)], [0.040, 0.030]))
        f = B(0.005, f, E((0, -0.000, 0.112), (0.0165, 0.0110, 0.0100)))
        f = B(0.010, f, S.both(E((0.060, 0.090, -0.020), (0.024, 0.024, 0.013))))
        f = S.carve(f, S.both(E((0.061, 0.091, -0.004), (0.014, 0.014, 0.010))), 0.005)
        eye, mouth, tuft = (0.031, 0.024, 0.056), [(0.001, -0.026, 0.115), (0.014, -0.036, 0.104), (0.032, -0.034, 0.070)], 11
    elif kind == 'hare':
        f = B(0.030, E((0, 0.022, -0.012), (0.054, 0.056, 0.070)), S.both(E((0.030, -0.010, 0.030), (0.028, 0.028, 0.036))))
        f = B(0.016, f, P([(0, 0.004, 0.040), (0, -0.010, 0.080)], [0.032, 0.0215]))
        f = B(0.004, f, S.both(E((0.0055, -0.0045, 0.1010), (0.0062, 0.0050, 0.0050))), S.both(E((0.0100, -0.0190, 0.0900), (0.0125, 0.0095, 0.0110))))
        f = B(0.008, f, S.both(P(S.curve([(0.020, 0.066, -0.020), (0.030, 0.110, -0.034), (0.038, 0.160, -0.040), (0.040, 0.205, -0.036)], 4), S.along([0.014, 0.019, 0.0185, 0.003], 13), ((0.30, 0, 1), 0.42))))
        f = S.carve(f, S.both(P([(0.030, 0.100, -0.022), (0.037, 0.145, -0.029), (0.040, 0.182, -0.028)], [0.007, 0.0100, 0.003], ((0.30, 0, 1), 0.55))), 0.003)
        eye, mouth, tuft = (0.039, 0.020, 0.040), [(0.001, -0.0290, 0.0920), (0.010, -0.0330, 0.0850), (0.024, -0.0290, 0.0660)], 9
    elif kind == 'owl':
        f = B(0.030, E((0, 0.026, -0.008), (0.082, 0.082, 0.074)), E((0, -0.030, 0.0), (0.070, 0.048, 0.062)))
        f = S.carve(f, S.both(E((0.034, 0.016, 0.078), (0.036, 0.040, 0.020))), 0.008)
        for k in range(11):                                          # the rays of its face
            a = TAU * k / 11
            f = B(0.0035, f, S.both(P([(0.034 + 0.015 * math.cos(a), 0.016 + 0.016 * math.sin(a), 0.060), (0.034 + 0.033 * math.cos(a), 0.016 + 0.036 * math.sin(a), 0.058)], [0.0022, 0.0044])))
        f = B(0.004, f, S.both(E((0.032, 0.018, 0.0535), (0.0165, 0.0165, 0.0120))))
        f = B(0.004, f, P([(0, 0.022, 0.066), (0, 0.004, 0.084), (0, -0.016, 0.083), (0, -0.026, 0.075)], [0.0060, 0.0085, 0.0062, 0.0015]))
        f = B(0.006, f, S.both(P([(0.010, 0.042, 0.066), (0.036, 0.066, 0.056), (0.064, 0.112, 0.028)], [0.0060, 0.0115, 0.0020])))
        eye, mouth, tuft = None, None, 13
    else:                                                            # a badger
        f = B(0.030, E((0, 0.022, -0.012), (0.066, 0.056, 0.074)), S.both(E((0.046, -0.014, 0.000), (0.036, 0.036, 0.044))))
        f = B(0.022, f, P([(0, 0.006, 0.034), (0, -0.012, 0.086), (0, -0.018, 0.112)], [0.040, 0.0270, 0.0190]))
        f = B(0.004, f, E((0, -0.008, 0.130), (0.0150, 0.0105, 0.0090)))
        f = B(0.008, f, S.both(E((0.064, 0.054, -0.016), (0.017, 0.017, 0.012))))
        f = S.carve(f, S.both(P(S.curve([(0.012, 0.008, 0.112), (0.021, 0.036, 0.066), (0.026, 0.066, 0.030), (0.030, 0.078, -0.010)], 4), 0.0030)), 0.006)      # where its stripes part
        eye, mouth, tuft = (0.030, 0.014, 0.056), [(0.001, -0.028, 0.128), (0.014, -0.034, 0.108), (0.034, -0.030, 0.066)], 11
    if eye:
        x, y, z = eye
        f = S.carve(f, S.both(E((x, y, z + 0.012), (0.0130, 0.0090, 0.0120))), 0.006)
        f = B(0.002, f, S.both(E((x, y - 0.0005, z + 0.0005), (0.0088, 0.0082, 0.0085))))
        f = B(0.004, f, S.both(P([(x - 0.013, y + 0.004, z + 0.010), (x, y + 0.0115, z + 0.0075), (x + 0.014, y + 0.006, z - 0.004)], [0.0022, 0.0042, 0.0020])))
        f = S.carve(f, S.both(P(S.curve(mouth, 4), 0.0016)), 0.003)
    ruff = []
    for row in range(3):                                             # its fur, in locks that fall from the cheeks
        for k in range(tuft):
            a = math.pi * ((k + 0.5 * (row % 2)) / (tuft - 1)) * 1.06 - 0.09
            x, y = (0.068 - 0.006 * row) * math.cos(a), -0.012 - 0.034 * row * 0.5 - 0.034 * math.sin(a)
            z = 0.012 - 0.012 * row + 0.040 * math.sin(a)
            ruff.append(P([(x, y, z), (x * 1.16, y - 0.018, z + 0.002), (x * 1.20, y - 0.040, z - 0.008)], [0.012, 0.0110, 0.0020]))
    return B(0.008, f, *ruff)


def chest(turn=0.0, seed=0):
    """What a portrait stands on: a neck, shoulders, and a mantle in folds over the left one, cut round below. Its foot is at y = -0.262."""
    f = S.blend(0.040, S.path([(0, -0.030, -0.012), (0, -0.100, -0.012)], [0.046, 0.054]), S.ell((0, -0.160, -0.010), (0.142, 0.064, 0.070)), S.ell((0, -0.195, 0.010), (0.092, 0.060, 0.066)))
    folds = []
    for k in range(8):
        t = k / 7
        a, b = np.array([0.112 - 0.050 * t, -0.098 - 0.012 * t, 0.018 + 0.030 * t]), np.array([-0.120 + 0.020 * t, -0.128 - 0.105 * t, 0.030 + 0.020 * t])
        mid = (a + b) / 2 + np.array([0.004, -0.032 - 0.006 * t, 0.058])
        folds.append(S.path(S.curve([tuple(a + [0.016, -0.010, -0.050]), tuple(a), tuple(mid), tuple(b), tuple(b + [-0.012, -0.004, -0.050])], 5), S.along([0.006, 0.0110, 0.0100, 0.0110, 0.006], 21)))
    f = S.blend(0.0060, f, *folds)
    return S.within(f, S.ell((0, -0.080, 0.0), (0.150, 0.172, 0.110)), 0.006)


def portrait(kind, turn=0.0, tris=2100):
    """One of the folk in marble to the chest, looking a little aside, on a turned foot of its own. The eyes at y = 0."""
    import tkit
    head = beast(kind)
    a = math.radians(turn)
    R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]], dtype=S.F32)
    looks = S.Field(lambda P: head.d(P @ R), np.minimum(head.lo, -0.16), np.maximum(head.hi, 0.16))
    f = S.blend(0.012, looks, chest(seed=len(kind)))
    skin = cut(f, 0.0042, tris, lambda P: near_face(P @ R))
    foot = tkit.lathe([(0, -0.330), (0.074, -0.330), (0.076, -0.318), (0.062, -0.306), (0.034, -0.292), (0.032, -0.272), (0.046, -0.248), (0, -0.236)], 24)
    return skin, foot


def river(tris=9000):
    """The mouth's face by day: an old river god in relief, hair and beard in waves out of the disc he is cut on. Its ground is z = 0, life size."""
    face = human(age=70, wide=1.06, brow=1.5, nose=1.25, jaw=1.05, hair='none', seed=9)
    r, waves = np.random.default_rng(77), []
    for ring, (n, r0, r1, lift) in enumerate(((15, 0.074, 0.116, 0.026), (17, 0.088, 0.146, 0.010))):
        for k in [i / 3 for i in range(3 * n)]:                      # each lock three strands that part a little toward its tip
            a = TAU * (k + 0.5 * ring) / n + math.pi / 2
            lock, strand = int(k + 1e-6), round((k % 1) * 3) - 1
            a = TAU * (lock + 0.5 + 0.23 * strand + 0.5 * ring) / n + math.pi / 2
            sway = 0.34 * (1 if lock % 2 else -1) * (1 - 0.10 * strand)
            pts = []
            for u in np.linspace(0, 1, 6):
                b, rr = a + sway * math.sin(2.6 * u) * u, r0 + (r1 - r0) * u
                pts.append((0.93 * rr * math.cos(b), -0.006 + 1.10 * rr * math.sin(b), lift + 0.018 * math.sin(math.pi * u) - 0.018 * u - 0.0025 * abs(strand)))
            waves.append(S.path(pts, S.along([0.0060, 0.0072, 0.0068, 0.0052, 0.0022], 6)))
    f = S.blend(0.0028, face, *waves)
    for s in (-1, 1):                                                # his moustache
        f = S.blend(0.005, f, S.path(S.curve([(s * 0.003, -0.043, 0.0860), (s * 0.022, -0.050, 0.0790), (s * 0.044, -0.074, 0.0560), (s * 0.058, -0.068, 0.0440)], 4), S.along([0.005, 0.0085, 0.0070, 0.0025], 13)))
    f = S.carve(f, S.ell((0, -0.0660, 0.078), (0.0170, 0.0085, 0.030)), 0.004)      # and his mouth, open
    return grounded(f, tris)


def grounded(f, tris):
    """A relief on the round ground it is cut from, 0.166 across at life size, one with it: no gap behind a lock's tip."""
    ground = S.within(S.ell((0, 0.004, -0.010), (0.180, 0.180, 0.0145)), S.slab((-0.3, -0.3, -0.012), (0.3, 0.3, 0.3)))
    f = S.within(S.blend(0.0045, ground, f), S.slab((-0.3, -0.3, -0.012), (0.3, 0.3, 0.3)))
    return cut(f, 0.0030, tris, lambda P: near_face(P) * 0.7 + 0.25 * (np.hypot(P[:, 0], P[:, 1]) < 0.15))


def maned(kind='bear', tris=8600):
    """After hours: one of the folk's, its mane in locks out of the disc."""
    face, ruff, r = beast(kind), [], np.random.default_rng(78)
    for ring, (n, r0, r1, lift) in enumerate(((21, 0.074, 0.114, 0.020), (21, 0.090, 0.140, 0.006))):
        for k in [i / 2 for i in range(2 * n)]:
            a = TAU * (k + 0.5 * ring) / n + 0.02 * r.standard_normal()
            pts = [((r0 + (r1 - r0) * u) * math.cos(a + 0.12 * u), -0.004 + (r0 + (r1 - r0) * u) * math.sin(a + 0.12 * u), lift + 0.016 * math.sin(math.pi * u) - 0.016 * u) for u in np.linspace(0, 1, 4)]
            ruff.append(S.path(pts, [0.0070, 0.0082, 0.0062, 0.0020]))
    f = S.blend(0.0032, face, *ruff)
    f = S.carve(f, S.ell((0, -0.0400, 0.090), (0.0260, 0.0100, 0.036)), 0.004)
    return grounded(f, tris)
