# The three dachshunds by the steps: the owner's own, Ruby, Moose and Poppy, grown. All three are smooth. What tells them apart is said in
# DOGS, dog by dog: the build, the head, the ears, the nose, the eyes, the coat and the collar. The body is one, in the rig's own units (1 is a dog 0.25 m
# at the shoulder); a dog's own length, neck and head come of bent(), which moves what was made and its joints together.
#
#   dachshund(name)   (rig, poses): poses has stand, run, sit and lie, each its own, and how far down the last two let it (figures.js)
import math

import numpy as np

import cast as C
import heads
import sculpt
import tkit
from heads import ease, eye
from sculpt import F32, Field, Skin, blend, both, carve, curve, ell, mirrored, mould, noise, path, within

HEAD = np.array([0.0, 0.350, 0.232])                                  # the head's joint
TONES = 17                                                            # colours a dog has at most: a corner's place on them is told in steps of 16 of 255

# size       of the whole dog
# girth, tuck, longer, neck    how stout it is; how far its loin is drawn up; what its back has more than the breed's, and its neck, up and ahead
# head, skull, dome, muzzle    how large its head; how wide its skull; how high its crown; its muzzle's length, width and depth
# eye        [radius, how far round to the side it looks, the lids' opening, then its six colours: pupil, ring, iris dark and light, shade, white]
# iris       how much of the ball it covers (an angle), and how far it looks ahead of the lids' middle (degrees)
# ears       hang: the middle line of one from its root to its tip, half its width; flip: the right one lies turned inside out
# nose       its size, its two colours; rim: the lids' and lips' edge
# coat       points: [body, its dark, its light in the sun, tan, tan's dark]; red: [body, back, belly, throat, the dusting]
DOGS = {
    'dachshund-1': {                                                    # Ruby: stout, broad in the head, black and rust, one ear inside out
        'size': 1.20, 'girth': 1.15, 'tuck': -0.008, 'longer': 0.000, 'neck': (-0.012, 0.000), 'head': 1.12,
        'skull': 1.10, 'dome': 0.000, 'muzzle': (0.96, 1.16, 1.12),
        'eye': (0.0124, 31, 0.0092, ('#050303', '#140a06', '#2c160c', '#54301a', '#1c120e', '#857a72')),
        'ears': {'hang': [(0.0270, 0.0560, -0.012), (0.0470, 0.0570, -0.012), (0.0565, 0.0400, -0.008), (0.0590, 0.0040, 0.000), (0.0560, -0.0540, 0.008)], 'wide': 0.0360, 'flip': True},
        'iris': (1.16, 5), 'nose': (1.14, [('#0c0a0b', '#0c0a10'), ('#322b2c', '#34303c')]), 'rim': '#0c0909',
        'kind': 'points', 'coat': ('#201c1d', '#141112', '#363031', '#704a2e', '#4a2e1d'), 'collar': ('#3c0e0e', '#6e1a18', '#8e3029'),
    },
    'dachshund-2': {                                                    # Moose: long and lean, a long narrow muzzle, cool chocolate, liver nose, amber eyes
        'size': 1.18, 'girth': 0.94, 'tuck': 0.012, 'longer': 0.040, 'neck': (0.014, 0.004), 'head': 1.08,
        'skull': 0.96, 'dome': -0.001, 'muzzle': (1.11, 0.94, 0.98),
        'eye': (0.0112, 34, 0.0080, ('#0a0504', '#2c180d', '#5a381c', '#8a5e32', '#38221a', '#8c7a6e')),
        'ears': {'hang': [(0.0260, 0.0530, -0.015), (0.0440, 0.0520, -0.015), (0.0530, 0.0340, -0.011), (0.0565, -0.0040, -0.004), (0.0540, -0.0560, 0.004)], 'wide': 0.0300, 'flip': False},
        'iris': (1.12, 5), 'nose': (1.00, [('#2e1a17', '#2e1a17'), ('#7c564e', '#7c564e')]), 'rim': '#5a342c',
        'kind': 'points', 'coat': ('#3a2a27', '#291c1a', '#554440', '#6a4833', '#483024'), 'collar': ('#0c3a42', '#1a5e6a', '#3c848c'),
    },
    'dachshund-3': {                                                    # Poppy: the least of them, red gold, a round crown, great dark eyes, a fine muzzle
        'size': 1.06, 'girth': 0.92, 'tuck': 0.010, 'longer': 0.008, 'neck': (-0.004, 0.000), 'head': 1.12,
        'skull': 0.98, 'dome': 0.0045, 'muzzle': (1.10, 0.86, 0.90),
        'eye': (0.0118, 38, 0.0094, ('#040202', '#0e0704', '#1e0f08', '#3a2012', '#1c120e', '#948a80')),
        'ears': {'hang': [(0.0240, 0.0580, -0.016), (0.0430, 0.0650, -0.017), (0.0555, 0.0530, -0.012), (0.0590, 0.0240, -0.003), (0.0560, -0.0330, 0.006)], 'wide': 0.0300, 'flip': False},
        'iris': (1.10, 11), 'nose': (0.94, [('#0c0a0b', '#0c0a10'), ('#322b2c', '#34303c')]), 'rim': '#160e0b',
        'kind': 'red', 'coat': ('#8e5830', '#744424', '#ab7f50', '#b88e60', '#2e1e18'), 'collar': ('#1a1e28', '#323a4a', '#5a6474'),
    },
}
COATS = DOGS                                                          # the pups at the fold borrow one (districts/west_cast.py)


def dog_rig(name, dog):
    r = C.Rig(name)
    size = dog['size']

    def b(n, up, *at):
        p = bent(dog, np.array([at], dtype=float), up in ('head', 'neck') and n != 'neck')[0]
        r.bone(n, up, tuple(float(v) * size for v in p))
    b('body', None, 0, 0.190, -0.110)
    b('chest', 'body', 0, 0.200, 0.010)
    b('neck', 'chest', 0, 0.238, 0.132)
    b('head', 'neck', *HEAD)
    b('jaw', 'head', 0, 0.352, 0.262)
    b('tail', 'body', 0, 0.214, -0.232)
    b('tail2', 'tail', 0, 0.232, -0.330)
    for sg, side in ((-1, 'R'), (1, 'L')):
        b('ear.' + side, 'head', sg * 0.034, 0.402, 0.220)
        b('fore.' + side, 'chest', sg * 0.052, 0.170, 0.120)
        b('fore-low.' + side, 'fore.' + side, sg * 0.057, 0.098, 0.110)
        b('fore-paw.' + side, 'fore-low.' + side, sg * 0.055, 0.030, 0.120)
        b('hind.' + side, 'body', sg * 0.050, 0.186, -0.186)
        b('hind-low.' + side, 'hind.' + side, sg * 0.060, 0.112, -0.150)
        b('hind-paw.' + side, 'hind-low.' + side, sg * 0.058, 0.056, -0.208)
    return r


# -- one dog's own shape

def bent(dog, P, head=False):
    """Points of the common dog where this one has them. head: of its head, jaw and ears, which go with their joint and not with the neck."""
    P = np.array(P, dtype=float)
    up, on = dog['neck']
    out = P.copy()
    if head:
        h = (P - HEAD) * dog['head']
        long, wide, deep = dog['muzzle']
        m = ease(0.040, 0.085, (P - HEAD)[:, 2])
        out[:, 0] = h[:, 0] * ((1 - m) * dog['skull'] + m * wide)
        out[:, 1] = 0.014 + (h[:, 1] - 0.014) * (1 - m + m * deep) + dog['dome'] * np.exp(-((h[:, 2] - 0.006) / 0.034) ** 2) * ease(0.030, 0.072, h[:, 1])
        out[:, 2] = h[:, 2] + (long - 1) * np.maximum(h[:, 2] - 0.050, 0)
        return out + HEAD + [0, up, on]
    k = ease(0.235, 0.335, P[:, 1]) * ease(0.06, 0.11, P[:, 2])
    out[:, 1] += up * k
    out[:, 2] += on * k - dog['longer'] * ease(0.070, -0.100, P[:, 2])
    return out


def moved(dog, g, head):
    """A skin through bent(), its normals too."""
    V, h = np.asarray(g.V, dtype=float), 0.0008
    J = np.stack([(bent(dog, V + e, head) - bent(dog, V - e, head)) / (2 * h) for e in np.eye(3) * h], axis=2)
    N = np.einsum('nji,nj->ni', np.linalg.inv(J)[np.asarray(g.L)], g.N)
    return Skin(bent(dog, V, head), np.asarray(g.L).reshape(-1, 3), N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None], g.K, g.ramp, g.finish)


# -- its coat, in colours

def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], dtype=float) / 255


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[:, None]


def far(P, at, r):
    """How far inside an egg about at each spot is, in metres, left and right alike: above 0 in it."""
    q = np.stack([np.abs(P[:, 0]) - at[0], P[:, 1] - at[1], P[:, 2] - at[2]], axis=1) / np.array(r)
    return (1 - np.linalg.norm(q, axis=1)) * min(r)


CHEEK = ([-0.030, -0.010, 0.012, 0.036, 0.060, 0.090, 0.122, 0.150], [-0.004, 0.006, 0.0170, 0.0235, 0.0262, 0.0232, 0.0195, 0.0140])      # how high the tan stands on the side of a face, back to front


def tans(P):
    """The tan of a black and tan's head: how far inside it a spot is, metres. The cheek and the side of the muzzle; the spot over each eye."""
    h = P - HEAD
    side = np.minimum(np.interp(h[:, 2], *CHEEK) - h[:, 1], h[:, 2] + 0.016)
    return side, far(h, (0.0158, 0.0560, 0.0520), (0.0060, 0.0200, 0.0066))


LINE = [(0, 0.0012, 0.1330), (0.0105, -0.0026, 0.1260), (0.0190, -0.0006, 0.0920), (0.0258, 0.0010, 0.0600), (0.0282, -0.0030, 0.0480)]      # the mouth, from its middle to its left corner
LIPS = both(path(curve(LINE, 4), 0.0))


def painter(dog):
    """paint(points, part): what colour the dog is at each spot of its common shape."""
    body, dark, light, tan, rust = (rgb(c) for c in dog['coat'])
    rim = rgb(dog['rim'])

    def points(P, part):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        n = noise(P.astype(F32), 0.016, 3)
        out = mix(np.tile(body, (len(P), 1)), light, 0.35 * np.maximum(n, 0) + 0.25 * ease(0.20, 0.27, y))
        out = mix(out, dark, 0.5 * ease(0.17, 0.11, y))
        soft = lambda m, w=0.0016: ease(-w, w, m)                        # noqa: E731
        if part == 'head':
            h = P - HEAD
            side, brow = tans(P)
            out = mix(out, light * 1.35, 0.35 * ease(0.070, 0.125, h[:, 2]) * ease(0.010, 0.022, h[:, 1]))      # the top of the muzzle has grey in it
            warm = mix(np.tile(tan, (len(P), 1)), rust, 0.55 * ease(0.055, 0.0, h[:, 2]) + 0.3 * np.maximum(n, 0))
            return mix(out, warm, np.maximum(soft(side), soft(brow, 0.0013)))
        if part in ('neck', 'chest', 'body'):
            out = mix(out, rust, 0.75 * ease(0.026, 0.010, x) * ease(0.290, 0.320, y) * ease(0.20, 0.22, z))
            breast = np.where(z > 0.12, far(P, (0.030, 0.158, 0.196), (0.018, 0.020, 0.050)), -1.0)
            out = mix(out, light * 1.7, 0.38 * ease(0.030, 0.006, x) * ease(0.165, 0.195, z) * ease(0.225, 0.19, y))      # silver hairs down the breastbone
            out = mix(out, tan, 0.92 * soft(breast + 0.004 * n, 0.0050))
            return mix(out, rust, 0.8 * ease(-0.228, -0.246, z) * ease(0.205, 0.185, y) * ease(0.040, 0.024, x))
        if part == 'fore':
            high = 0.080 + 0.034 * ease(0.060, 0.046, x) + 0.004 * n
            out = mix(out, mix(np.tile(tan, (len(P), 1)), rust, 0.4 * np.maximum(n, 0)), soft(high - y, 0.006))
        elif part == 'hind':
            high = 0.062 + 0.050 * ease(0.056, 0.044, x) + 0.040 * ease(-0.170, -0.145, z) + 0.004 * n
            out = mix(out, mix(np.tile(tan, (len(P), 1)), rust, 0.4 * np.maximum(n, 0)), soft(high - y, 0.006))
        else:
            return out
        toe = z - (0.120 if part == 'fore' else -0.208)
        out = mix(out, dark, 0.65 * ease(0.022, 0.034, toe) * ease(0.012, 0.020, y) * (y < 0.03))   # the pencil on the toes
        return mix(out, rim * 0.6, ease(0.0475, 0.0500, toe) * (y < 0.016))                         # nails

    def red(P, part):
        back, belly, throat, dust = dark, light, tan, rust
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        n, wide = noise(P.astype(F32), 0.012, 3), noise(P.astype(F32), 0.040, 11)
        out = mix(np.tile(body, (len(P), 1)), belly, 0.16 * np.maximum(n, 0))
        if part == 'head':
            h = P - HEAD
            out = mix(out, throat, 0.55 * ease(0.020, -0.004, h[:, 1]) + 0.22 * ease(0.040, 0.052, x) * (h[:, 2] < 0.02))
            out = mix(out, back, 0.55 * ease(0.034, 0.058, h[:, 1]) * ease(0.05, 0.0, h[:, 2]))
            return mix(out, dust, 0.42 * ease(0.085, 0.128, h[:, 2]) * ease(0.008, 0.020, h[:, 1]))                      # darker toward the nose
        if part in ('neck', 'chest', 'body'):
            out = mix(out, belly, 0.85 * ease(0.165, 0.120, y))
            out = mix(out, throat, 0.70 * ease(0.150, 0.225, z + 0.25 * np.minimum(0.22 - y, 0)))
            out = mix(out, back, 0.70 * ease(0.215, 0.255, y + 0.006 * n))
            patch = np.maximum(np.exp(-((z - 0.060) / 0.050) ** 2), 0.8 * np.exp(-((z + 0.090) / 0.045) ** 2))                # the dusting: over the shoulders, and past the middle of the back
            return mix(out, dust, 0.85 * ease(0.196, 0.236, y + 0.014 * wide) * patch * ease(-0.4, 0.2, n + 0.9 * wide))
        if part in ('fore', 'hind'):
            out = mix(out, belly, 0.45 * ease(0.10, 0.04, y) + 0.3 * ease(0.056, 0.046, x))
            toe = z - (0.120 if part == 'fore' else -0.208)
            return mix(out, rim, ease(0.0475, 0.0500, toe) * (y < 0.016))
        if part == 'tail':
            return mix(out, dust, 0.55 * ease(-0.30, -0.44, z) + 0.35 * ease(-0.22, -0.30, z) * np.maximum(n + 0.4, 0))
        return out
    return points if dog['kind'] == 'points' else red


def dyed(parts, r, grow):
    """The coat's parts, [(bone, skin, a colour a corner)], put on the rig on one ramp of TONES colours: the nearest to all that were asked for."""
    every = np.concatenate([c for _, _, c in parts])
    each, at = np.unique(np.round(every * 85).astype(int), axis=0, return_inverse=True)
    n, seen_ = np.bincount(at.ravel()).astype(float), each / 85
    light = seen_ @ [0.3, 0.6, 0.1]
    order = np.argsort(light, kind='stable')
    # begun at even steps of how often a colour comes, each settled on the mean of what is nearest to it
    mass = np.cumsum(n[order] ** 0.5)
    mid = seen_[order[np.searchsorted(mass, np.linspace(0, mass[-1] * 0.9999, TONES))]].copy()
    for _ in range(30):
        near = ((seen_[:, None] - mid[None]) ** 2).sum(axis=2).argmin(axis=1)
        for k in range(TONES):
            if (near == k).any():
                mid[k] = np.average(seen_[near == k], axis=0, weights=n[near == k] ** 0.5)
    mid = mid[np.argsort(mid @ [0.3, 0.6, 0.1], kind='stable')]
    near = ((seen_[:, None] - mid[None]) ** 2).sum(axis=2).argmin(axis=1)
    hexed = ['#%02x%02x%02x' % tuple(int(round(v * 255)) for v in np.clip(c, 0, 1)) for c in mid]
    ramp, place, i = [(c, c) for c in hexed], near[at.ravel()], 0
    for bone, g, c in parts:
        r.add(bone, 'stone-fur-black', Skin(g.V, np.asarray(g.L).reshape(-1, 3), g.N, place[i:i + len(c)].astype(float), ramp, 'sleek').xf(grow))
        i += len(c)


# -- the parts

def under(f, cuts):
    """f where every one of cuts [(a point, the way out)] allows; toward a cut it draws in, so that its edge lies under the next part, also when that turns."""
    cuts = [(np.array(p, dtype=F32), np.array(n, dtype=F32) / np.linalg.norm(n)) for p, n in cuts]

    def d(P):
        out = f.d(P)
        for p, n in cuts:
            q = (P - p) @ n
            out = np.maximum(out + 0.0050 * ease(-0.026, 0.0, q), q)
        return out
    return Field(d, f.lo, f.hi)


def leaf(line, wide, tilt, paint, thick=0.0044, cup=0.007, cols=7, root=0.40):
    """An ear: a leaf of skin along line (from its root), wide at its middle, its front edge curled a little out. tilt: the way its breadth runs, at the root and at
    the tip. paint(u, v, out): a colour for a spot so far along and across, on its outer side or its inner. root: the share of its breadth that it begins with.
    Gives (skin, colours)."""
    P = np.array(curve(line, 10))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    us = np.array([0, 0.08, 0.18, 0.30, 0.45, 0.60, 0.72, 0.82, 0.90, 0.955, 0.988, 1.0])
    mid = np.stack([np.interp(us * s[-1], s, P[:, i]) for i in range(3)], axis=1)
    way = heads.one(np.gradient(mid, us, axis=0))
    half = wide * np.where(us < 0.60, np.interp(us, [0, 0.08, 0.18, 0.30, 0.45, 0.60], [root, max(root, 0.54), max(root, 0.74), 0.90, 0.985, 1.0]), np.sqrt(np.maximum(0.0, 1 - ((us - 0.60) / 0.402) ** 2)))
    vs = np.linspace(-1, 1, cols)
    G = np.zeros((len(us), cols, 3))
    for i, u in enumerate(us):
        t = np.array(tilt[0]) * (1 - u) + np.array(tilt[1]) * u
        a = heads.one(t - way[i] * (t @ way[i]))
        n = np.cross(way[i], a)
        n = n * np.sign(n[0] if abs(n[0]) > 0.2 else 1.0)
        for k, v in enumerate(vs):
            G[i, k] = mid[i] + a * half[i] * v + n * cup * ((v * v * (0.55 + 0.45 * v) - 0.25) * (0.35 + 0.65 * u) + 0.30 * math.sin(math.pi * v) * u)
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
    N = heads.one(np.cross(du, dv))
    N = N * np.sign(N[4, 3, 0])
    bulk = thick * np.sqrt(np.maximum(0.0, 1 - vs[None, :] ** 4)) * np.sqrt(np.maximum(0.0, 1 - np.clip((us[:, None] - 0.7) / 0.3, 0, 1) ** 4)) + 0.0006
    V = np.concatenate([(G + N * bulk[..., None] / 2).reshape(-1, 3), (G - N * bulk[..., None] / 2).reshape(-1, 3)])
    M = np.concatenate([N.reshape(-1, 3), -N.reshape(-1, 3)])
    col = np.concatenate([np.array([[paint(u, v, out) for v in vs] for u in us]).reshape(-1, 3) for out in (True, False)])
    F, c = [], cols
    for i in range(len(us) - 1):
        for k in range(cols - 1):
            q = (i * c + k, i * c + k + 1, (i + 1) * c + k + 1, (i + 1) * c + k)
            F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    F = np.array(F)
    F = np.concatenate([F, F + len(us) * c])
    A = V[F]
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    F = F[np.linalg.norm(face, axis=1) > 1e-10]
    A = V[F]
    wrong = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * M[F].mean(axis=1)).sum(axis=1) < 0
    F[wrong] = F[wrong][:, ::-1]
    return Skin(V, F, M[F].reshape(-1, 3), np.zeros(len(F) * 3), None, 'sleek'), col[F].reshape(-1, 3)


def opening(c, r, turn, open_):
    n = np.array([math.sin(math.radians(turn)), 0, math.cos(math.radians(turn))])
    return both(ell(np.array(c) + n * r * 0.95, (r * 0.97, open_, r), (0, turn, 0)))


def lids(face, c, r, turn, open_):
    """The skin round an eye, and the opening in it: nearly round, level, a dog's."""
    face = blend(0.008, face, both(ell(c, r + 0.0024)))
    return carve(face, opening(c, r, turn, open_), 0.0018)


def flipped(g, c):
    """A left one's mirror image, with its colours."""
    return g.xf(np.diag([-1.0, 1, 1, 1])), c.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)


def collar(neck, dog):
    """A strap of dyed leather round the neck, and the bronze ring that hangs from it."""
    at, along = np.array([0, 0.281, 0.1705]), heads.one(np.array([0, 0.070, 0.056]))
    fore = np.cross([1.0, 0, 0], along)
    turn = np.arange(22) * 2 * math.pi / 22
    out = np.outer(np.sin(turn), [1.0, 0, 0]) + np.outer(np.cos(turn), -fore)              # 0 is under the throat
    rows, normals = [], []
    for off, lift, lean in ((-0.0080, 0.0004, -0.9), (-0.0066, 0.0034, -0.25), (0.0066, 0.0034, 0.25), (0.0080, 0.0004, 0.9)):
        r = np.full(22, 0.050)
        for _ in range(12):
            r = r - neck.d((at + along * off + out * r[:, None]).astype(F32))
        rows.append(at + along * off + out * (r + lift)[:, None])
        normals.append(heads.one(out + along * lean))
    V, N = np.concatenate(rows), np.concatenate(normals)
    F = np.array([t for i in range(3) for k in range(22) for a, b, c, d in [(i * 22 + k, i * 22 + (k + 1) % 22, (i + 1) * 22 + (k + 1) % 22, (i + 1) * 22 + k)] for t in ((a, b, c), (a, c, d))])
    A = V[F]
    wrong = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * N[F].mean(axis=1)).sum(axis=1) < 0
    F[wrong] = F[wrong][:, ::-1]
    K = np.repeat([0.5, 1.15, 1.15, 0.5], 22)
    strap = Skin(V, F, N[F].reshape(-1, 3), K[F].ravel(), [(c, c) for c in dog['collar']], 'hide')
    low = rows[1][0] * 0.5 + rows[2][0] * 0.5
    down = heads.one(np.array([0, -1.0, 0.25]))
    ring = low + down * 0.0085
    line = [tuple(ring + 0.0088 * (math.sin(a) * np.array([1.0, 0, 0]) - math.cos(a) * down)) for a in np.linspace(0, 2 * math.pi, 13)]
    bronze = [('#5a3c14', '#5a3c14'), ('#b8862c', '#b8862c')]
    hoop = sculpt.shell(tkit.tube(line, 0.0015, 5, caps=False), bronze, 'metal', 1.0)
    plate = sculpt.shell(tkit.tube([tuple(low + out[1] * 0.0002 - along * 0.0088), tuple(low + along * 0.0088)], 0.0032, 6), bronze, 'metal', 0.8)
    return [('stone-leather', strap), ('stone-bronze', hoop), ('stone-bronze', plate)]


def dachshund(name):
    dog = DOGS[name]
    r = dog_rig(name, dog)
    size, girth, tuck = dog['size'], dog['girth'], dog['tuck']
    thick = 0.5 + 0.5 * girth
    grow = np.diag([size, size, size, 1.0])
    paint, parts = painter(dog), []

    def add(bone, field, step, tris, part, light=None, whole=None, dear=None, lines=(), head=False, eps=0.004):
        g = mould(field, step, tris, None, 'sleek', lines=[(f, 0.0) for f in lines], eps=eps, dear=dear, light=light, hold=0.0002 if head else 1.0)
        T_ = np.asarray(g.L).reshape(-1, 3)
        if whole is not None:                                          # the cut's own face is deep in the dog: only its rim is kept, which a bend may show
            keep = whole.d(np.asarray(g.V)[T_].mean(axis=1).astype(F32)) > -0.0120
            g = Skin(g.V, T_[keep], g.N.reshape(-1, 3, 3)[keep].reshape(-1, 3), g.K.reshape(-1, 3)[keep].ravel(), None, 'sleek')
        parts.append((bone, moved(dog, g, head), paint(np.asarray(g.V, dtype=float), part)[np.asarray(g.L)]))

    # the trunk: a long barrel, deep in the chest, its breastbone proud; neck and tail grow out of it. One solid, cut where the joints are
    trunk = path(curve([(0, 0.188, -0.212), (0, 0.194, -0.150), (0, 0.194 + tuck * 0.6, -0.060), (0, 0.192, 0.040), (0, 0.194, 0.120)], 5), [v * girth for v in sculpt.along([0.0500, 0.0610, 0.0605, 0.0680, 0.0665], 21)])
    ribs = ell((0, 0.150 + 0.3 * tuck, 0.080), (0.0520 * girth, 0.0720, 0.1050))
    belly = ell((0, 0.152 + tuck, -0.050), (0.0480 * girth, 0.0520 * girth, 0.1050))
    keel = ell((0, 0.166, 0.176), (0.0350 * girth, 0.0500, 0.0370))
    haunch, blade = both(ell((0.0400 * girth, 0.170, -0.186), (0.0260, 0.0480, 0.0500))), both(ell((0.0420 * girth, 0.182, 0.118), (0.0270, 0.0560, 0.0440), (18, 0, 0)))
    throat = path([(0, 0.212, 0.108), (0, 0.262, 0.150), (0, 0.312, 0.186), (0, 0.360, 0.216)], [0.0640 * thick, 0.0555 * thick, 0.0490 * thick, 0.0440])
    ball = path([(0, 0.238, 0.132), (0, 0.312, 0.186), (0, 0.360, 0.216)], [0.0560 * thick, 0.0470 * thick, 0.0420])      # the neck's own foot, round about its joint
    root = path([(0, 0.206, -0.205), (0, 0.222, -0.275), (0, 0.232, -0.330)], [0.0290, 0.0165, 0.0128])
    whole = blend(0.030, trunk, belly, ribs, keel, haunch, blade, throat, root)
    add('body', under(whole, [((0, 0, 0.026), (0, 0, 1)), ((0, 0, -0.252), (0, 0, -1))]), 0.0055, 1150, 'body', whole, whole)
    waist = ell((0, 0.192, 0.010), (0.0655 * girth, 0.0640, 0.0560))       # round about the joint, for a back that is bent
    add('chest', blend(0.0, under(whole, [((0, 0, -0.022), (0, 0, -1)), ((0, 0.274, 0.160), (0, 0.90, 0.43))]), waist), 0.0055, 1650, 'chest', whole, whole)
    add('neck', blend(0.0, under(whole, [((0, 0.234, 0.146), (0, -0.90, -0.43))]), ball), 0.0048, 820, 'neck', whole)      # whole to its foot, which shows where the head is laid down
    # the head
    e, (er, turn, open_) = np.array([0.0276, 0.0405, 0.0490]), dog['eye'][:3]
    h = blend(0.026, ell((0, 0.0370, -0.0100), (0.0450, 0.0440, 0.0520)), ell((0, 0.0430, 0.0230), (0.0370, 0.0310, 0.0340)), path([(0, 0.0250, 0.040), (0, 0.0178, 0.085), (0, 0.0142, 0.1210)], [0.0275, 0.0208, 0.0166]), both(ell((0.0290, 0.0150, 0.0060), (0.0180, 0.0250, 0.0320))))
    h = blend(0.012, h, both(path([(0.0140, 0.0590, 0.045), (0.0310, 0.0530, 0.036)], [0.0070, 0.0070])), both(ell((0.0098, 0.0060, 0.1080), (0.0112, 0.0118, 0.0260))), both(path([(0.0275, 0.0270, 0.052), (0.0205, 0.0200, 0.082)], [0.0080, 0.0045])))
    h = lids(h, e, er, turn, open_)
    h = carve(h, LIPS.fat(0.0007), 0.0030)
    H = np.eye(4)
    H[:3, 3] = HEAD
    slit = opening(e, er, turn, open_).through(H)
    rims, lips = both(ell(e, er + 0.0024)).through(H), LIPS.through(H)
    edges = [lambda P: LIPS.d((P - HEAD).astype(F32)) - 0.0012, lambda P: slit.d(P) - 0.0010]
    if dog['kind'] == 'points':
        edges += [lambda P, i=i, w=w: (tans(P)[i] - w).astype(F32) for i, w in ((0, -0.0016), (0, 0.0016), (1, -0.0013), (1, 0.0013))]
    head_ = paint

    def paint(P, part, coat=head_):                                    # noqa: F811  the mouth's line and the lids' edge, on the head's coat
        out = coat(P, part)
        if part != 'head':
            return out
        q = P.astype(F32)
        return mix(out, rgb(dog['rim']) * 0.8, np.maximum(ease(0.0017, 0.0010, lips.d(q)), ease(0.0014, 0.0008, slit.d(q))))
    add('head', h.through(H), 0.0026, 2500, 'head', None, None, lambda P: np.maximum(0.9 * np.clip(1 - rims.d(P) / 0.010, 0, 1), 0.7 * np.clip(1 - np.abs(lips.d(P)) / 0.006, 0, 1)), edges, True, 0.0020)
    lower = within(path([(0, 0.0020, 0.048), (0, -0.0024, 0.085), (0, -0.0020, 0.1150)], [0.0165, 0.0126, 0.0094]), Field(lambda P: P[:, 1] - 0.0004, [-1] * 3, [1] * 3), 0.003)
    add('jaw', lower.through(H), 0.0032, 260, 'head', head=True)

    def on(bone, material, g, head=True):
        r.add(bone, material, moved(dog, g, head).xf(grow))
    on('jaw', 'stone-skin', mould(path(curve([(0, 0.0010, 0.050), (0, -0.0004, 0.090), (0, -0.0024, 0.113)], 3), 0.0092, ((0, 1, 0), 0.28)).through(H), 0.0030, 90, [('#a8485a', '#a8485a'), ('#d8788a', '#d8788a')], 'wet', lambda P: np.full(len(P), 0.6)))
    k, tone = dog['nose']
    on('head', 'stone-fur-black', heads.snout((0, 0.0186, 0.1345), 0.0118 * k / dog['muzzle'][1], 0.0098 * k, 0.0086 * k, tone, 8, 330).xf(H))
    for sg in (-1, 1):
        g = eye((sg * e[0], e[1], e[2]), er, 'brown', (sg * (turn - dog['iris'][1]), 2), dog['iris'][0], 0.50)[1]
        at = np.array([[sg * e[0], e[1], e[2]]]) + HEAD                   # a ball stays a ball: it is moved, not bent
        g = Skin(g.V, np.asarray(g.L).reshape(-1, 3), g.N, g.K, [(c, c) for c in dog['eye'][3]], 'eye').xf(H)
        r.add('head', 'stone-eye', Skin((g.V - at) * dog['head'] * (0.5 + 0.5 * dog['skull']) + bent(dog, at, True), np.asarray(g.L).reshape(-1, 3), g.N, g.K, g.ramp, 'eye').xf(grow))
    # the ears
    outer = [rgb(c) for c in (dog['coat'][1], dog['coat'][0])] if dog['kind'] == 'points' else [rgb('#74401e'), rgb(dog['coat'][0])]
    inner = {'dachshund-1': '#a8786c', 'dachshund-2': '#9c7064'}.get(name, '#a87c62')
    ear = dog['ears']

    def hide(u, v, out):
        c = outer[1] + (outer[0] - outer[1]) * min(1.0, 0.35 + 0.9 * u)
        if out:
            return c
        k = float(ease(0.95, 0.62, max(abs(v), (u - 0.5) * 2 * 0.98)))
        return c + (rgb(inner) - c) * k
    for side in 'LR':
        if side == 'R' and ear['flip']:                                # turned back over itself: its bare side is out, black along the edge
            g, c = leaf([(0.0300, 0.0450, -0.012), (0.0440, 0.0490, -0.020), (0.0555, 0.0380, -0.031), (0.0600, 0.0110, -0.041), (0.0560, -0.0290, -0.046)], 0.0290, ((-0.45, 0.25, 0.86), (-0.84, 0.1, 0.52)), lambda u, v, out: hide(u, v, not out and u > 0.25), cup=0.004, root=0.80)
        else:
            g, c = leaf(ear['hang'], ear['wide'], ((-0.05, 0.10, 1.0), (-0.48, 0.05, 0.90)), hide)
        g = g.xf(H)
        if side == 'R':
            g, c = flipped(g, c)
        parts.append(('ear.' + side, moved(dog, g, True), c))
    # the legs: short, the front ones a little bowed, the feet broad, toe by toe
    fore_up = path(curve([(0.0480, 0.182, 0.122), (0.0550, 0.138, 0.116), (0.0565, 0.098, 0.110)], 4), sculpt.along([0.0330, 0.0290, 0.0232], 9))
    fore_low = path(curve([(0.0565, 0.100, 0.110), (0.0560, 0.066, 0.112), (0.0550, 0.032, 0.119)], 4), sculpt.along([0.0232, 0.0196, 0.0178], 9))
    thigh = blend(0.018, path([(0.0440, 0.184, -0.186), (0.0590, 0.114, -0.152)], [0.0420, 0.0250]), ell((0.0480, 0.152, -0.180), (0.0245, 0.0500, 0.0440)))
    shank = path(curve([(0.0590, 0.114, -0.152), (0.0600, 0.088, -0.182), (0.0580, 0.058, -0.208)], 3), sculpt.along([0.0240, 0.0190, 0.0140], 7))
    heel = path([(0.0580, 0.058, -0.208), (0.0575, 0.028, -0.204)], [0.0140, 0.0150])

    def paw(x, z, s):
        toes = [ell((x + 0.0100 * k * s, 0.0118, z + 0.0350 - 0.0036 * abs(k) ** 2), (0.0066 * s, 0.0112 * s, 0.0165 * s), (0, 9 * k, 0)) for k in (-1.42, -0.48, 0.48, 1.42)]
        return blend(0.0045, path([(x, 0.0300, z), (x + 0.0005, 0.0185, z + 0.0190)], [0.0180 * s, 0.0178 * s]), *toes)
    for ends, part in (((('fore.', fore_up, 0.0050, 300), ('fore-low.', fore_low, 0.0042, 260), ('fore-paw.', paw(0.0555, 0.120, 1.0), 0.0026, 620)), 'fore'), ((('hind.', thigh, 0.0050, 340), ('hind-low.', shank, 0.0042, 230), ('hind-paw.', blend(0.010, heel, paw(0.0575, -0.206, 0.90)), 0.0026, 580)), 'hind')):
        leg = blend(0.010, *[f for _, f, _, _ in ends])
        for bone, f, step, tris in ends:
            light = blend(0.028, whole, leg) if bone in ('fore.', 'hind.') else leg
            for side in 'LR':
                flip = mirrored if side == 'R' else (lambda f: f)
                add(bone + side, flip(f), step, tris, part, flip(light), eps=0.0022 if 'paw' in bone else 0.004)
    # the tail: carried on the line of the back, a saber's curve
    add('tail', blend(0.0, under(whole, [((0, 0, -0.226), (0, 0, 1))]), root.fat(-0.0020)), 0.0042, 250, 'tail', whole)
    add('tail2', path(curve([(0, 0.232, -0.330), (0, 0.243, -0.400), (0, 0.268, -0.462)], 6), np.linspace(0.0128, 0.0036, 13).tolist()), 0.0040, 230, 'tail')
    for material, g in collar(throat, dog):
        on('neck', material, g, False)
    dyed(parts, r, grow)
    return r, dog_poses(r, name)


# -- how a dog stands, sits, runs and lies: its paws put on the ground and the joints between worked out

def plant(r, pose, drop, z):
    """Turns each foreleg's three joints so its paw stands flat on the ground z ahead, the root let down by drop."""
    s = r.bones['body'][1][1] / 0.190
    for side in 'LR':
        names = ['fore' + n + side for n in ('.', '-low.', '-paw.')]
        sole = np.array([*r.bones[names[2]][1], 1.0])
        sole[1] = 0.0
        x = np.zeros(3)

        def off(v):
            W = r.matrices({**pose, **{n: (float(a), 0, 0) for n, a in zip(names, v)}})
            M = np.array(W[names[2]])
            at = M @ sole
            flat = math.degrees(math.atan2(M[2, 1], M[1, 1]))
            return np.array([(at[2] / s - z) * 90, (at[1] / s + drop) * 90, flat * 0.06, v[0] * 0.004, max(0.0, v[1]) * 0.02, v[1] * 0.003])
        lam, now = 1.0, off(x)
        for _ in range(80):
            A = np.stack([(off(x + d) - now) / 0.5 for d in np.eye(3) * 0.5], axis=1)
            dx = np.clip(np.linalg.solve(A.T @ A + lam * 1e-4 * np.eye(3), -A.T @ now), -20, 20)
            new = off(x + dx)
            x, now, lam = (x + dx, new, lam * 0.5) if new @ new < now @ now else (x, now, lam * 3)
        for n, a in zip(names, x):
            pose[n] = (round(float(a), 1), 0, 0)
    return pose


def dog_poses(r, name):
    folded = lambda pitch: {b + side: (a, 0, 0) for side in 'LR' for b, a in (('hind.', -59 - pitch), ('hind-low.', 91), ('hind-paw.', -32))}      # noqa: E731  haunches down, the thigh along the ground, whatever the back does
    ear = lambda a, b=0: {'ear.L': (a, 0, b), 'ear.R': (a, 0, -b)}
    stand = {'neck': (-6, 0, 0), 'head': (8, 0, 0), 'tail': (-14, 0, 0), 'tail2': (-12, 0, 0), **ear(0)}
    sit = {'body': (-28, 0, 0), 'chest': (8, 0, 0), 'neck': (4, 0, 0), 'head': (17, 0, 0), 'tail': (4, 0, 0), 'tail2': (2, 0, 0), **ear(0)}
    lie = {'body': (0, 0, 0), 'chest': (-3, 0, 0), 'neck': (0, 0, 0), 'head': (5, 0, 0), 'tail': (-26, 22, 0), 'tail2': (2, 30, 0), **ear(0)}
    ahead = 0.235
    if name == 'dachshund-2':                                          # Moose: the chin down on whatever there is, or whoever
        lie.update({'chest': (2, 0, 0), 'neck': (40, 0, 0), 'head': (-30, 0, 0), **ear(0, 8)})
        ahead = 0.185
    if name == 'dachshund-3':                                          # Poppy: round, nose to tail
        lie.update({'body': (0, -20, 0), 'chest': (0, 44, 0), 'neck': (62, 56, 0), 'head': (-58, 58, 0), 'tail': (-26, -78, 0), 'tail2': (4, -76, 0), **ear(0, 10)})
        ahead = 0.150
    run = {'neck': (20, 0, 0), 'head': (-16, 0, 0), 'tail': (-26, 0, 0), 'tail2': (-10, 0, 0), **ear(26, 16)}
    s = r.bones['body'][1][1] / 0.190
    return {
        'stand': stand, 'run': run,
        'sit': plant(r, {**sit, **folded(-28)}, -0.080, 0.120), 'lie': plant(r, {**lie, **folded(0)}, -0.104, ahead),
        'down': {'sit': round(-0.080 * s, 4), 'lie': round(-0.104 * s, 4)},
    }
