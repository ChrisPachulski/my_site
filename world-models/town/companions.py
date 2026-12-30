# The company the visitor keeps: three dachshunds by Office hours, the wyrmling after them.
#
# COATS is the one place each dog's coat is set. The owner's own three set them when his pictures come; until
# then they are the breed's: a smooth black and tan, a smooth red, a long-haired cream.
#   colour    [lightest, body, darkest], by day. Under 'points' the lightest is the tan of its points
#   pattern   'solid'    the body's colour, paler beneath, darker along the back and on the ears
#             'points'   the body's colour, tan over the eyes, on the muzzle, the breast, the legs, under the tail
#             'dapple'   'points', and the body broken into patches of the darkest
#   hair      'smooth', or 'long': feathers on the ears, the breast, the belly, the legs and the tail
#   size      of the whole dog: 1 is 0.25 m at the shoulder
import math

import numpy as np

import cast as C
import heads
import sculpt
import tkit
from heads import ease, eye
from sculpt import F32, Field, Skin, blend, both, carve, curve, ell, mirrored, mould, noise, path, within

COATS = {
    'dachshund-1': {'colour': ['#b8692c', '#231c1b', '#151111'], 'pattern': 'points', 'hair': 'smooth', 'size': 1.18},
    'dachshund-2': {'colour': ['#d08a4c', '#a2501f', '#6a2f14'], 'pattern': 'solid', 'hair': 'smooth', 'size': 1.12},
    'dachshund-3': {'colour': ['#e9d6b0', '#c89d60', '#7a5230'], 'pattern': 'solid', 'hair': 'long', 'size': 1.20},
}

HEAD = np.array([0.0, 0.350, 0.232])


def dog_rig(name, size):
    r = C.Rig(name)
    b = lambda n, up, *at: r.bone(n, up, tuple(v * size for v in at))
    b('body', None, 0, 0.190, -0.110)
    b('chest', 'body', 0, 0.200, 0.010)
    b('neck', 'chest', 0, 0.232, 0.160)
    b('head', 'neck', *HEAD)
    b('jaw', 'head', 0, 0.352, 0.262)
    b('tail', 'body', 0, 0.220, -0.232)
    b('tail2', 'tail', 0, 0.236, -0.330)
    for sg, side in ((-1, 'R'), (1, 'L')):
        b('ear.' + side, 'head', sg * 0.040, 0.398, 0.218)
        b('fore.' + side, 'chest', sg * 0.056, 0.170, 0.120)
        b('fore-low.' + side, 'fore.' + side, sg * 0.060, 0.098, 0.108)
        b('fore-paw.' + side, 'fore-low.' + side, sg * 0.058, 0.030, 0.120)
        b('hind.' + side, 'body', sg * 0.054, 0.186, -0.186)
        b('hind-low.' + side, 'hind.' + side, sg * 0.064, 0.112, -0.150)
        b('hind-paw.' + side, 'hind-low.' + side, sg * 0.062, 0.056, -0.208)
    return r


def coat(pattern, long):
    """Where each spot of the dog at rest stands on its coat's ramp: 0 the lightest, 1 the body's own, 2 the darkest."""
    def k(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        n = noise(P, 0.018, 3)
        h = P - HEAD.astype(F32)
        hy, hz = h[:, 1], h[:, 2]
        on_head = (y > 0.315) & (z > 0.17)
        if pattern == 'solid':
            out = 1.0 + 0.10 * n + 0.42 * ease(0.235, 0.285, y) * (z < 0.13) - 0.55 * ease(0.150, 0.110, y) * (z < 0.24)
            out = np.where(on_head, 1.0 + 0.08 * n - 0.40 * ease(0.022, 0.006, hy) * (hz > 0.02) + 0.55 * ease(0.100, 0.135, hz) * ease(-0.004, 0.010, hy), out)
            return out - 0.35 * ease(0.05, 0.01, x) * ease(0.10, 0.16, z) * ease(0.26, 0.20, y)
        muzzle = ease(0.026, 0.017, hy + 0.05 * n * 0.1) * ease(0.020, 0.040, hz) * ease(0.0075, 0.0125, x + 0.5 * np.maximum(0.014 - hy, 0))
        cheek = np.clip(1.25 - np.linalg.norm(np.stack([(x - 0.043) / 0.016, (hy - 0.010) / 0.016, (hz - 0.030) / 0.024], axis=1), axis=1), 0, 1) * 1.6
        brow = np.clip(1.5 - np.linalg.norm(np.stack([(x - 0.020) / 0.0075, (hy - 0.0665) / 0.0065, (hz - 0.046) / 0.018], axis=1), axis=1), 0, 1) * 1.8
        breast = np.clip(1.4 - np.linalg.norm(np.stack([(x - 0.034) / 0.021, (y - 0.178) / 0.020, (z - 0.205) / 0.060], axis=1), axis=1), 0, 1) * 1.8 * (z > 0.13)
        legs = ease(0.094, 0.076, y + 0.10 * n * 0.1 + 0.25 * np.maximum(x - 0.060, 0))
        inside = ease(0.052, 0.040, x) * ease(0.150, 0.125, y) * np.maximum(ease(0.05, 0.08, z), ease(-0.12, -0.15, z))
        vent = ease(-0.226, -0.240, z) * ease(0.205, 0.190, y) * ease(0.045, 0.035, x)
        tan = np.where(on_head, np.maximum(np.maximum(muzzle, cheek), brow), np.maximum(np.maximum(breast, legs), np.maximum(inside, vent)))
        out = 1.0 - np.clip(tan, 0, 1) + 0.45 * np.maximum(n, 0) * (tan < 0.1)
        if pattern == 'dapple':
            out = out + 1.2 * ease(0.05, 0.25, noise(P, 0.055, 8) + 0.4 * noise(P, 0.020, 4)) * (tan < 0.3)
        return out
    return lambda P: np.clip(k(P), 0, 2)


def feather(P, deep, size, seed, way):
    """Long hair in locks along way."""
    f = np.array(way, dtype=F32)
    f = f / np.linalg.norm(f)
    q = P - 0.90 * np.outer(P @ f, f)
    return deep * (np.abs(noise(q.astype(F32), size, seed)) * 1.6 - 0.45)


def dachshund(name):
    spec = COATS[name]
    long = spec['hair'] == 'long'
    size = spec['size']
    r = dog_rig(name, size)
    ramp = [(c, c) for c in spec['colour']]
    paint = coat(spec['pattern'], long)
    finish = 'longfur' if long else 'coat'
    material = 'stone-fur-black' if spec['pattern'] != 'solid' else 'stone-fur-tan'
    grow = np.diag([size, size, size, 1.0])

    def add(bone, field, step, tris, tint=paint, ramp_=ramp, fin=finish, mat=material, dear=None, light=None):
        g = mould(field, step, tris, ramp_, fin, tint, dear=dear, light=light, eps=0.006 if light else None)
        r.add(bone, mat, g.xf(grow))
        return g

    def feathers(bone, g, f, n, long_, way, tint=paint, seed=3):
        """The long coat's locks, laid over the part f: long_(points) metres each, along way."""
        share = 0.45 + 0.55 * min(1.0, sculpt.LEVEL / 0.37)
        r.add(bone, material, heads.pelt(g, f, int(n * share), long_, lambda P: np.tile(np.array(way, dtype=float), (len(P), 1)), tint, ramp, finish, seed, 0.20, 0.22, 0.20, 0.16, -0.45).xf(grow))
    lay = (lambda f, d, s, seed, way: f.shifted(lambda P: feather(P, d * 0.26, s * 1.9, seed, way))) if long else (lambda f, d, s, seed, way: f)
    # the trunk: a long barrel, its breastbone proud, its loin drawn up
    rump = blend(0.05, path([(0, 0.190, -0.205), (0, 0.196, -0.110), (0, 0.194, -0.020)], [0.060, 0.066, 0.0715]), both(ell((0.034, 0.172, -0.178), (0.034, 0.052, 0.050))))
    barrel = blend(0.05, path([(0, 0.194, -0.030), (0, 0.192, 0.050), (0, 0.194, 0.115)], [0.0705, 0.0765, 0.0770]), ell((0, 0.143, 0.128), (0.040, 0.058, 0.084)), ell((0, 0.178, 0.190), (0.034, 0.042, 0.032)), both(ell((0.044, 0.176, 0.125), (0.031, 0.056, 0.046))), path([(0, 0.215, 0.120), (0, 0.262, 0.172)], [0.062, 0.050]))
    if long:
        rump = blend(0.02, rump, both(path([(0.034, 0.145, -0.110), (0.030, 0.104, -0.095)], [0.034, 0.024])), both(path(curve([(0.040, 0.180, -0.225), (0.045, 0.125, -0.238), (0.046, 0.090, -0.225)], 4), [0.030, 0.030, 0.030, 0.028, 0.026, 0.024, 0.020, 0.014, 0.010])))
        barrel = blend(0.02, barrel, path(curve([(0, 0.150, -0.050), (0, 0.102, 0.030), (0, 0.086, 0.110), (0, 0.104, 0.185)], 5), 0.030), ell((0, 0.165, 0.205), (0.036, 0.055, 0.026)))
    g = add('body', lay(rump, 0.013, 0.013, 1, (0, -0.75, -0.66)), 0.0055, 620, light=rump if long else None)
    if long:
        feathers('body', g, rump, 50, lambda P: 0.022 + 0.026 * ease(0.185, 0.13, P[:, 1]), (0, -0.75, -0.66))
    g = add('chest', lay(barrel, 0.015, 0.014, 2, (0, -0.85, -0.5)), 0.0055, 860 if long else 1700, light=barrel if long else None, dear=None if long else lambda P: 0.85 * ease(0.12, 0.18, P[:, 2]))
    if long:
        feathers('chest', g, barrel, 80, lambda P: 0.022 + 0.030 * np.maximum(ease(0.17, 0.12, P[:, 1]), ease(0.15, 0.20, P[:, 2])), (0, -0.92, -0.35), seed=4)
    throat = path([(0, 0.224, 0.146), (0, 0.292, 0.196), (0, 0.352, 0.222)], [0.057, 0.047, 0.042])
    if long:
        throat = blend(0.02, throat, path([(0, 0.330, 0.240), (0, 0.250, 0.215)], [0.022, 0.034]))
    if not long:                                                      # loose skin: two folds round the throat
        throat = throat.shifted(lambda P: 0.0016 * np.sin((P[:, 1] * 0.8 - P[:, 2] * 0.55) * 230) * ease(0.255, 0.285, P[:, 1]) * ease(0.350, 0.325, P[:, 1]) * ease(0.17, 0.20, P[:, 2]))
    g = add('neck', lay(throat, 0.012, 0.012, 3, (0, -0.9, -0.3)), 0.0042, 560, light=throat if long else None)
    if long:
        feathers('neck', g, throat, 44, lambda P: 0.024 + 0.018 * ease(0.19, 0.23, P[:, 2]), (0, -0.9, -0.3), seed=5)
    # the head: long, dry, hardly a stop; the eyes set to the side of the brow
    e, er = np.array([0.0268, 0.0425, 0.0530]), 0.0118
    h = blend(0.030, ell((0, 0.034, -0.004), (0.0475, 0.0425, 0.0520)), path([(0, 0.031, 0.030), (0, 0.0200, 0.078), (0, 0.0150, 0.119)], [0.0350, 0.0240, 0.0180]), both(ell((0.028, 0.012, 0.016), (0.020, 0.022, 0.030))))
    h = blend(0.012, h, both(path([(0.010, 0.0565, 0.050), (0.031, 0.0560, 0.040)], [0.0085, 0.0080])), both(ell((0.0100, 0.0060, 0.114), (0.0112, 0.0125, 0.0215))), both(path([(0.0290, 0.0300, 0.050), (0.0225, 0.0200, 0.078)], [0.0085, 0.0050])))      # the cheekbone, run out under the eye
    h = heads.lids(h, e, er, 30, 0.0086, 0.0112)
    bare = h
    h = carve(h, both(path(curve([(0, 0.0005, 0.1350), (0.0110, -0.0030, 0.1280), (0.0195, -0.0010, 0.0900), (0.0275, 0.0040, 0.0520)], 4), 0.0011)), 0.0035)
    H = np.eye(4)
    H[:3, 3] = HEAD
    rims = both(ell(e, er + 0.0024)).through(H)
    lips = both(path(curve([(0, 0.0005, 0.1350), (0.0110, -0.0030, 0.1280), (0.0195, -0.0010, 0.0900), (0.0275, 0.0040, 0.0520)], 4), 0.0)).through(H)
    face = lambda P: np.clip(paint((P + HEAD).astype(F32)), 0, 2)       # noqa: E731  the coat, about the head's own joint
    add('head', h.through(H), 0.0026, 2100, lambda P: np.clip(paint(P) + 1.0 * np.clip(1 - lips.d(P) / 0.0026, 0, 1), 0, 2), dear=lambda P: np.maximum(0.9 * np.clip(1 - rims.d(P) / 0.010, 0, 1), 0.6 * ease(0.03, 0.08, P[:, 2] - HEAD[2])))
    black = [(c, c) for c in (spec['colour'][0], spec['colour'][1], '#120d0c')]
    # lids and lips are black whatever the coat; heads.py's are made for a head twice the size, so these are made so and brought down
    M = np.diag([0.55, 0.55, 0.55, 1.0])
    big = bare.through(np.linalg.inv(M))
    dark = lambda k: lambda P: k((P * 0.55).astype(F32))               # noqa: E731
    line = [np.array(q) / 0.55 for q in ((0, 0.0005, 0.1350), (0.0110, -0.0030, 0.1280), (0.0195, -0.0010, 0.0900), (0.0275, 0.0040, 0.0520))]
    for g in heads.rims(tuple(e / 0.55), er / 0.55, 30, 0.0086 / 0.55, 0.0112 / 0.55, black, dark(face), finish, dark=2.0, heavy=0.7) + heads.lips(big, line, black, dark(face), finish, roll=0.0036, dark=1.65, philtrum=(0, 0.012 / 0.55, 0.1425 / 0.55)):
        r.add('head', material, g.xf(grow @ H @ M))
    pads = [(sg * (0.0135 + 0.0020 * (k % 2)), 0.0085 - 0.0040 * (k // 2), 0.118 - 0.0075 * (k % 3)) for k in range(5) for sg in (-1, 1)]      # whiskers, short and fine
    P, N = heads.seat(bare, pads, -0.0005)
    r.add('head', 'stone-fur-black', heads.blades(P, N * [1, 0.4, 0.4] + [0, 0.05, -0.55], N, 0.026, 0.0009, 0.0004, 1.8, black, 'plain', bend=np.array([0, -0.22, -0.1])).xf(grow @ H))
    lower = within(path([(0, 0.0015, 0.040), (0, -0.0030, 0.090), (0, -0.0010, 0.1220)], [0.0190, 0.0130, 0.0098]), Field(lambda P: P[:, 1] - 0.0010, [-1] * 3, [1] * 3), 0.003)
    add('jaw', lower.through(H), 0.0032, 200)
    tongue = path(curve([(0, 0.0020, 0.050), (0, 0.0010, 0.100), (0, -0.0020, 0.124)], 4), [0.0100] * 6 + [0.0092, 0.0085, 0.0065], ((0, 1, 0), 0.28)).through(H)
    add('jaw', tongue, 0.0026, 90, lambda P: np.full(len(P), 0.7), [('#a8485a', '#a8485a'), ('#d8788a', '#d8788a')], 'wet', 'stone-skin')
    r.add('head', 'stone-fur-black', heads.snout((0, 0.0180, 0.1365), 0.0124, 0.0094, 0.0088, heads.NOSE, 6, 420).xf(grow @ H))
    for sg in (-1, 1):
        g = eye((sg * e[0], e[1], e[2]), er, 'brown', (sg * 12, 3), 0.92, 0.46)[1]
        r.add('head', 'stone-eye', Skin(g.V, g.L.reshape(-1, 3), g.N, g.K, [(c, c) for c in ('#060404', '#140a06', '#32180b', '#6b3a1b', '#2c1c16', '#85766a')], 'eye').xf(grow @ H))
    # the ears: set high, long, rounded, hanging close and folding forward a little
    deep = 0.145 if long else 0.118
    leaf = path(curve([(0.0330, 0.400, 0.216), (0.0490, 0.390, 0.219), (0.0585, 0.352, 0.227), (0.0575, 0.404 - deep, 0.236)], 4), [0.0150, 0.0190, 0.0240, 0.0280, 0.0310, 0.0335, 0.0355, 0.0365, 0.0370, 0.0365, 0.0340, 0.0300, 0.0235], ((1.0, 0.22, -0.10), 0.20))
    if long:
        smooth_ear = blend(0.012, leaf, path([(0.062, 0.330, 0.236), (0.058, 0.262, 0.240)], [0.030, 0.016], ((1, 0, 0), 0.4)))
        leaf = smooth_ear.shifted(lambda P: feather(P, 0.0055, 0.018, 7, (0.05, -1, 0.1)))
    dark = (lambda P: np.clip(1.55 + 0.3 * noise(P, 0.02, 2) + 0.4 * ease(0.34, 0.29, P[:, 1]), 0, 2)) if spec['pattern'] == 'solid' else (lambda P: np.clip(1.2 + 0.4 * noise(P, 0.02, 2), 0, 2))
    for side, f in (('L', leaf), ('R', mirrored(leaf))):
        g = add('ear.' + side, f, 0.0036, 420 if long else 420, dark)
        if long:
            feathers('ear.' + side, g, smooth_ear if side == 'L' else mirrored(smooth_ear), 28, lambda P: 0.024 + 0.024 * ease(0.34, 0.27, P[:, 1]), (0.03 if side == 'L' else -0.03, -1.0, 0.08), dark, 6)
    # the legs: short, bowed in front, big-footed
    for side in 'LR':
        flip = (lambda f: f) if side == 'L' else mirrored
        up = path([(0.050, 0.178, 0.122), (0.060, 0.098, 0.108)], [0.034, 0.0245])
        low = path([(0.060, 0.100, 0.108), (0.0575, 0.030, 0.120)], [0.0245, 0.0205])
        paw = lambda x, z, s: blend(0.007, path([(x, 0.034, z - 0.002), (x + 0.001, 0.021, z + 0.022)], [0.0205 * s, 0.0205 * s]), *[ell((x + 0.0125 * k, 0.0138, z + 0.040 - 0.0035 * abs(k) * abs(k)), (0.0084 * s, 0.0125 * s, 0.0150 * s)) for k in (-1.35, -0.45, 0.45, 1.35)])
        thigh = blend(0.02, path([(0.046, 0.186, -0.186), (0.063, 0.114, -0.152)], [0.046, 0.0285]), ell((0.054, 0.150, -0.178), (0.026, 0.050, 0.044)))
        shank = path([(0.063, 0.114, -0.152), (0.062, 0.058, -0.208)], [0.0265, 0.0175])
        heel = path([(0.062, 0.058, -0.208), (0.061, 0.030, -0.200)], [0.0175, 0.0170])
        if long:
            low = blend(0.012, low, path([(0.060, 0.110, 0.088), (0.058, 0.050, 0.090)], [0.018, 0.010]))
            thigh = blend(0.014, thigh, path([(0.050, 0.170, -0.225), (0.056, 0.100, -0.215)], [0.026, 0.014]))
        for bone, f, step, tris in (('fore.', up, 0.0050, 200), ('fore-low.', low, 0.0045, 200), ('fore-paw.', paw(0.0575, 0.122, 1.0), 0.0030, 340), ('hind.', thigh, 0.0050, 240), ('hind-low.', shank, 0.0045, 170), ('hind-paw.', blend(0.01, heel, paw(0.061, -0.206, 0.92)), 0.0030, 340)):
            plain = f
            f = lay(f, 0.007, 0.011, 5, (0, -1, -0.35)) if 'paw' not in bone else f
            g = add(bone + side, flip(f), step, tris, light=flip(plain) if long and 'paw' not in bone else None)
            if long and bone in ('fore-low.', 'hind.'):
                feathers(bone + side, g, flip(plain), 14, lambda P: 0.030 * (P[:, 2] < (0.106 if bone == 'fore-low.' else -0.175)) + 0.001, (0, -0.95, -0.40), seed=7)      # noqa: B023  down the backs of the legs
    # the tail: carried on the line of the back, a saber's curve
    a = path([(0, 0.212, -0.205), (0, 0.228, -0.275), (0, 0.236, -0.330)], [0.0270, 0.0165, 0.0135])
    b = path(curve([(0, 0.236, -0.330), (0, 0.246, -0.400), (0, 0.272, -0.465)], 6), np.linspace(0.0135, 0.0045, 13).tolist())
    if long:
        b = blend(0.012, b, path(curve([(0, 0.226, -0.325), (0, 0.206, -0.385), (0, 0.226, -0.455)], 5), [0.016, 0.021, 0.026, 0.029, 0.031, 0.031, 0.029, 0.026, 0.020, 0.013, 0.007], ((1, 0, 0), 0.55)))
        b = b.shifted(lambda P: feather(P, 0.0060, 0.020, 9, (0, -0.6, -0.8)))
    add('tail', a, 0.0042, 150)
    g = add('tail2', b, 0.0042, 420 if long else 150)
    if long:
        feathers('tail2', g, b, 40, lambda P: 0.040 - 0.016 * ease(-0.40, -0.47, P[:, 2]), (0, -0.55, -0.80), seed=8)
    return r, dog_poses(r)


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


def dog_poses(r):
    folded = lambda pitch: {b + side: (a, 0, 0) for side in 'LR' for b, a in (('hind.', -59 - pitch), ('hind-low.', 91), ('hind-paw.', -32))}      # noqa: E731  haunches down, the thigh along the ground, whatever the back does
    ear = lambda a, b=0: {'ear.L': (a, 0, b), 'ear.R': (a, 0, -b)}
    stand = {'neck': (-6, 0, 0), 'head': (8, 0, 0), 'tail': (-14, 0, 0), 'tail2': (-12, 0, 0), **ear(0)}
    sit = {'body': (-19, 0, 0), 'chest': (-5, 0, 0), 'neck': (10, 0, 0), 'head': (14, 0, 0), 'tail': (4, 0, 0), 'tail2': (2, 0, 0), **ear(0)}
    lie = {'body': (0, 0, 0), 'chest': (-3, 0, 0), 'neck': (0, 0, 0), 'head': (5, 0, 0), 'tail': (14, 26, 0), 'tail2': (2, 30, 0), **ear(0)}
    run = {'neck': (20, 0, 0), 'head': (-16, 0, 0), 'tail': (-26, 0, 0), 'tail2': (-10, 0, 0), **ear(26, 16)}
    s = r.bones['body'][1][1] / 0.190
    return {
        'stand': stand, 'run': run,
        'sit': plant(r, {**sit, **folded(-19)}, -0.078, 0.120), 'lie': plant(r, {**lie, **folded(0)}, -0.104, 0.235),
        'down': {'sit': round(-0.078 * s, 4), 'lie': round(-0.104 * s, 4)},
    }


# -- the wyrmling

HIDE = [('#0f3c40', '#071d26'), ('#2f8a8a', '#1a5f6a'), ('#7fc8b0', '#3e8a80'), ('#d8b45c', '#9a7638')]


def shut_wings():
    """wyrmling()'s wings folded along its flanks, no wider than its haunches (cast.py's wing_pose() holds them up like a roof).
    Found by trying: the least that stands off the trunk with none of it inside."""
    turns = ((-21, 49, 69), (4, 44, 23), (-27, 78, -41))
    return {part + '.' + side: (x, sg * y, sg * z) for sg, side in ((1, 'L'), (-1, 'R')) for part, (x, y, z) in zip(('wing', 'wing-fore', 'wing-hand'), turns)}


def wings_on_back(r, hide):
    """A sleeper's wings, laid on it as a bird's are: a leaf of skin over each flank from the shoulder to past the rump, scalloped below, the arm along its top
    and three fingers from the wrist to its points. wyrmling()'s own are stiff sheets that cannot be folded so small. hide: the ramp of its bones."""
    s = r.unit
    skin = [('#2a0e34', '#1a0824'), ('#6a2a68', '#4c1c50'), ('#a84c84', '#8a3a74'), ('#e8908c', '#d87c84')]
    for sg, side in ((1, 'L'), (-1, 'R')):
        def spot(u, v, off=0.0, sg=sg):
            low = float(np.interp(u, [0, 0.14, 0.45, 0.8, 1], [34, 80, 96, 62, 26])) - 13 * abs(math.sin(math.pi * 3 * u)) * min(1, 4 * u)
            t, z = math.radians(9 + (low - 9) * v), 0.34 - 1.26 * u
            k = 1.13 + 0.05 * math.sin(math.pi * v) + off
            return np.array([sg * 0.235 * k * math.sin(t), 0.62 - 0.30 * max(0.0, -z - 0.52) + 0.265 * k * math.cos(t), z])
        rows = [[spot(u, v) for v in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 13)]
        grow = np.diag([s, s, s, 1.0])
        r.add('body', 'stone-membrane', sheet(rows, 0.012, skin, lambda u, v: 0.7 + 1.5 * v ** 1.5).xf(grow))
        wrist = (0.07, 0.42)
        for (u, v), thick in (((0.16, 0.02), 0.030), ((0.333, 0.98), 0.019), ((0.667, 0.98), 0.017), ((1.0, 0.9), 0.016)):
            line = [tuple(spot(wrist[0] + (u - wrist[0]) * k, wrist[1] + (v - wrist[1]) * k, 0.05)) for k in np.linspace(0, 1, 6)]
            r.add('body', 'stone-scale-teal', sculpt.shell(tkit.tube(line, [thick * (1 - 0.6 * k) for k in np.linspace(0, 1, 6)], 5), hide, 'scale', 1.3).xf(grow))
        a = spot(*wrist, 0.06)
        r.add('body', 'stone-horn', sculpt.shell(tkit.tube([tuple(a), tuple(a + [sg * 0.02, 0.01, 0.05]), tuple(a + [sg * 0.02, -0.02, 0.09])], [0.016, 0.011, 0.002], 5), [('#8a8078', '#5a5468'), ('#e8dcc8', '#b8b0c4')], 'nail', 0.9).xf(grow))


def laid(rig, bones, ways, heights, end):
    """A neck or a tail let down along the ground, its back up: bones, root first; ways: where each points, degrees from ahead round to its left; heights: how high
    (rig units) the next one's joint is then, and at last end, a spot the last one carries. The root's parent is taken as unturned. Gives {bone: (x, y, z)}."""
    s, pose, was = rig.unit, {}, np.eye(3)
    joints = [np.array(rig.bones[b][1]) / s for b in bones] + [np.array(end, dtype=float)]
    up = float(joints[0][1])
    behind = -1 if joints[-1][2] < joints[0][2] else 1                    # a tail points back at rest
    one = lambda v: v / np.linalg.norm(v)                                # noqa: E731

    def frame(d, high):
        n = one(high - d * (high @ d))
        return np.stack([np.cross(n, d) * behind, n, d * behind], 1)
    for bone, a, b, way, high in zip(bones, joints, joints[1:], ways, heights):
        long = float(np.linalg.norm(b - a))
        fall = max(-0.95, min(0.95, (high - up) / long))
        flat, w = math.sqrt(1 - fall * fall), math.radians(way)
        turned = frame(np.array([math.sin(w) * flat, fall, math.cos(w) * flat]), np.array([0, 1.0, 0])) @ frame(one(b - a), np.array([0, 1.0, -0.5 if behind > 0 else 0])).T
        R = was.T @ turned
        pose[bone] = tuple(math.degrees(v) for v in (math.atan2(R[2, 1], R[2, 2]), math.asin(max(-1.0, min(1.0, -R[2, 0]))), math.atan2(R[1, 0], R[0, 0])))
        was, up = turned, up + long * fall
    return pose


def wyrmling(name, size=0.42, frill=1.0, crest=1.0, sails=None, plain=False, eye_r=0.044, iris=None):
    """cast.py's dragon, joint for joint, with a young one's skin on it: plates lapped along the back and the limbs, small at the head and
    broad at the shoulder, wide ones across the throat and the belly, ringed horns, ribbed wings. frill, crest: how wide and
    how tall they are, of the companion's; sails: the colours of its fins and wings. plain: without horns, frills and the crest on its neck
    (polish/west/litter.py gives each of its own); eye_r: how big its eyes are; iris: their colours."""
    from polish.folk import bar, lay
    r = C.dragon(name, size)
    r.parts = []
    grow = np.diag([size, size, size, 1.0])
    j = {b: np.array(at) / size for b, (_, at) in r.bones.items()}
    share = 0.35 + 0.65 * min(1.0, sculpt.LEVEL / 0.37)

    def add(bone, f, step, tris, tint, finish='scale', ramp=HIDE, mat='stone-scale-teal', lines=()):
        g = mould(f, step, tris, ramp, finish, tint, lines)
        r.add(bone, mat, g.xf(grow))
        return g

    def plated(bone, g, f, line, n, big, tint, belly=-9.0, seed=2):
        """Plates over the part f, whose skin is g, pointing along line, big metres long at its middle; none on what looks down more than belly."""
        line = np.asarray(line, dtype=float)
        way = heads.one(np.gradient(line, axis=0))
        at = lambda P: np.argmin(((np.asarray(P, dtype=float)[:, None] - line[None]) ** 2).sum(axis=2), axis=1)      # noqa: E731

        def long(P):
            i = at(P)
            q = P - line[i]
            up = q @ np.array([0, 1.0, 0]) / np.maximum(np.linalg.norm(q, axis=1), 1e-5)
            return big * (0.80 + 0.25 * noise(P.astype(F32), 0.15, 7)) * (up > belly)
        r.add(bone, 'stone-scale-teal', heads.pelt(g, f, max(8, int(n * share)), long, lambda P: way[at(P)], tint, HIDE, 'scale', seed, 0.10, 0.0, 0.92, 0.05).xf(grow))

    def girdle(bone, f, line, half, step):
        """The broad plates under it: across the line (points down its front), half wide, each lapped over the next."""
        line = np.array(curve(line, 6))
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        n = max(2, int(d[-1] / step))
        out = []
        for i in range(n):
            rows = []
            for u, lift in ((0.0, 0.004), (1.0, 0.016), (1.22, 0.002)):
                c = np.array([np.interp((i + u) * step, d, line[:, k]) for k in range(3)])
                w = np.interp((i + u) * step, d, np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(half)), half))
                a = np.linspace(-1, 1, 5)
                P, N = heads.seat(f, np.stack([a * w, np.full(5, c[1]), np.full(5, c[2])], 1), 0.0, 5)
                P, N = heads.seat(f, P, lift, 3)
                rows.append(P)
            K = np.array([[2.45] * 5, [3.0] * 5, [2.0] * 5] if plain else [[1.6] * 5, [2.75] * 5, [1.0] * 5]) - 0.5 * np.abs(np.linspace(-1, 1, 5)) ** 3
            out.append(lay(np.array(rows), K, HIDE, 'scale', away=np.mean(rows, axis=(0, 1)) - N.mean(axis=0) * 0.2))
        from polish.folk import together
        r.add(bone, 'stone-scale-gold', together(out).xf(grow))

    def hide(middle, belly=-0.35):
        """Dark along the back, gold beneath: middle(points) is the line the part lies along."""
        def k(P):
            c = middle.astype(F32)
            i = np.argmin(((P[:, None, :] - c[None]) ** 2).sum(axis=2), axis=1)
            q = P - c[i]
            up = q[:, 1] / np.maximum(np.linalg.norm(q, axis=1), 1e-5)
            return np.clip(1.15 - 0.9 * ease(0.45, 0.95, up) + 0.5 * noise(P, 0.09, 2) + 1.9 * ease(belly, belly - 0.30, up), 0, 3)
        return k
    chain = lambda *p: np.array(curve(p, 10))                         # noqa: E731
    trunk = chain((0, 0.70, 0.44), (0, 0.67, 0.22), (0, 0.62, -0.12), (0, 0.61, -0.50))
    f = blend(0.12, ell((0, 0.665, 0.20), (0.215, 0.245, 0.300)), ell((0, 0.615, -0.14), (0.180, 0.190, 0.330)), ell((0, 0.620, -0.38), (0.165, 0.170, 0.200)), path([(0, 0.70, 0.36), (0, 0.78, 0.45)], [0.165, 0.120]), both(ell((0.150, 0.59, 0.330), (0.095, 0.150, 0.120))), both(ell((0.140, 0.600, -0.350), (0.105, 0.160, 0.170))), both(path([(0.09, 0.83, 0.24), (0.15, 0.87, 0.20)], [0.09, 0.07])))
    skin_ = lambda k: lambda P: np.clip(k(P) - 0.45, 0, 3)            # noqa: E731  between the plates it is darker
    g = add('body', f, 0.019, 1150, skin_(hide(trunk)))
    plated('body', g, f, trunk, 64, 0.135, hide(trunk), -0.45)
    girdle('body', f, [(0, 0.80, 0.62), (0, 0.66, 0.58), (0, 0.50, 0.44), (0, 0.42, 0.24), (0, 0.42, 0.0), (0, 0.44, -0.22)], [0.085, 0.120, 0.125, 0.110, 0.095, 0.07], 0.086 / share ** 0.4)
    pts = [(0, 0.74, 0.42), (0, 0.98, 0.62), (0, 1.20, 0.74), (0, 1.38, 0.86), (0, 1.44, 0.94)]
    rad = [0.150, 0.110, 0.092, 0.084, 0.082]
    for k in range(4):
        f = path([pts[k], pts[k + 1]], [rad[k], rad[k + 1]])
        g = add('neck%d' % k, f, 0.014, 260, skin_(hide(chain(*pts), -0.15)))
        a, b = np.array(pts[k]), np.array(pts[k + 1])
        way = (b - a) / np.linalg.norm(b - a)
        front = np.array([0, -way[2], way[1]])
        plated('neck%d' % k, g, f, chain(*pts)[::-1], 24, 0.088 - 0.006 * k, hide(chain(*pts), -0.15), -0.42, 5 + k)
        girdle('neck%d' % k, f, [b + front * rad[k + 1], (a + b) / 2 + front * (rad[k] + rad[k + 1]) / 2, a + front * rad[k]], [rad[k + 1] * 0.74, rad[k] * 0.74], 0.064 / share ** 0.4)
    # the head: a young one's, big in the eye and short in the snout
    c = np.array([0, 1.475, 0.985])
    H = np.eye(4)
    H[:3, 3] = c
    e, er = np.array([0.078, 0.030, 0.075]), eye_r
    h = blend(0.05, ell((0, 0.010, -0.010), (0.112, 0.100, 0.130)), path([(0, -0.010, 0.08), (0, -0.034, 0.20), (0, -0.040, 0.275)], [0.082, 0.058, 0.047], ((0, 1, 0), 0.80)), both(ell((0.030, -0.016, 0.285), (0.024, 0.024, 0.030))))
    h = blend(0.018, h, both(path([(0.036, 0.078, 0.158), (0.084, 0.098, 0.092), (0.114, 0.078, -0.010)], [0.013, 0.027, 0.018])), both(ell((0.086, -0.030, 0.0), (0.040, 0.040, 0.060))), path([(0, 0.052, 0.140), (0, 0.022, 0.240)], [0.016, 0.011]))
    h = carve(h, both(path([(0.034, 0.004, 0.318), (0.044, -0.004, 0.300)], [0.0085, 0.0060])), 0.005)
    h = within(h, Field(lambda P: -0.060 - 0.10 * np.maximum(0.10 - P[:, 2], 0) - P[:, 1], [-1] * 3, [1] * 3), 0.012)
    k_ = 0.6                                                          # heads.creature() makes heads of a person's size, their middle 0.1 up
    M = np.diag([k_, k_, k_, 1.0])
    M[1, 3] = 0.1

    def tint(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1] - 0.1, P[:, 2]
        hole = np.linalg.norm((np.stack([x, y, z], 1) - np.array([0.039, 0.000, 0.310]) * k_) / (np.array([0.010, 0.011, 0.016]) * k_), axis=1)
        return 1.25 - 0.85 * ease(0.030, 0.062, y) + 1.2 * ease(-0.018, -0.034, y) + 0.35 * noise(P, 0.03, 3) + 0.35 * ease(0.10, 0.17, z) - 1.8 * np.clip(1.4 - hole, 0, 1)
    long = lambda P: (0.0130 + 0.0110 * ease(0.09, 0.0, P[:, 2])) * ease(0.180, 0.155, P[:, 2]) * (P[:, 1] > 0.071)      # noqa: E731
    parts = heads.creature(HIDE, 'stone-scale-teal', h.through(M), tint, tuple(e * k_ + [0, 0.1, 0]), er * k_, (38, 0.0155, 0.0245), None, [], long, lambda P: heads.one(P - np.array([0, 0.09, 0.19])) + [0, 0.1, -0.4], None, n=int(140 * share), tris=2100, finish='scale', seed=6, ear=(), rough=0, thick=0.92, jitter=0.05, stand=0.10, fall=0.0, wide=1.15, pupil=0.50, slit=0.42, out_=22, look=(0, 2), heavy=1.2, bib=None, jowl=None, ringed=iris or heads.FIRE, neck=None)
    for m, g in parts:
        if m == 'stone-eye':
            g.finish = 'glow'
        r.add('head', m, g.xf(grow @ H @ np.linalg.inv(M)))
    HORN = [('#3a3034', '#1c161e'), ('#8a7a68', '#5a4c50'), ('#efe4cc', '#b4a49c')]
    for sg in () if plain else (-1, 1):
        for pts_, rr, n in (([(0.052, 0.078, -0.066), (0.076, 0.150, -0.150), (0.088, 0.250, -0.225), (0.080, 0.335, -0.245)], 0.028, 7 if share > 0.8 else 5), ([(0.092, 0.036, -0.076), (0.128, 0.066, -0.150), (0.150, 0.112, -0.205)], 0.019, 2), ([(0.100, -0.040, -0.02), (0.128, -0.056, -0.066), (0.140, -0.050, -0.112)], 0.013, 1)):
            r.add('head', 'stone-horn', heads.horn([(sg * x, y, z) for x, y, z in pts_], rr, HORN, n, 6 if share > 0.8 else 5, tip=0.003).xf(grow @ H))
    k = np.array([(sg, i) for sg in (-1, 1) for i in range(3)], dtype=float)      # three spikes along each brow
    if not plain:
        r.add('head', 'stone-horn', heads.blades(np.stack([k[:, 0] * (0.070 + 0.018 * k[:, 1]), 0.108 - 0.006 * k[:, 1], 0.104 - 0.044 * k[:, 1]], 1), np.stack([k[:, 0] * 0.35, np.ones(6), -np.ones(6)], 1), np.stack([k[:, 0] * 0.5, np.full(6, 0.6), np.ones(6)], 1), 0.046, 0.021, 0.008, 1.0, HORN, 'plain').xf(grow @ H))
    jaw = blend(0.02, path([(0, -0.076, -0.010), (0, -0.083, 0.140), (0, -0.077, 0.292)], [0.060, 0.050, 0.037], ((0, 1, 0), 0.62)))
    under = lambda P: np.clip(2.35 + 0.4 * noise(P.astype(F32), 0.05, 3) - 1.2 * ease(-0.068, -0.052, P[:, 1]), 0, 3)      # noqa: E731
    g = mould(jaw, 0.0085, 420, HIDE, 'scale', lambda P: under(P) - 0.5)
    r.add('jaw', 'stone-scale-teal', g.xf(grow @ H))
    r.add('jaw', 'stone-scale-teal', heads.pelt(g, jaw, int(28 * share), lambda P: 0.050 * (P[:, 1] < -0.078) * ease(0.32, 0.28, P[:, 2]) + 0.002, lambda P: np.tile([0, 0, -1.0], (len(P), 1)), under, HIDE, 'scale', 9, 0.10, 0.0, 0.92, 0.05).xf(grow @ H))
    at = np.array([(sg * x, -0.054, z, long_) for x, z, long_ in ((0.030, 0.300, 0.026), (0.044, 0.276, 0.040), (0.050, 0.236, 0.024), (0.054, 0.200, 0.030), (0.060, 0.160, 0.021)) for sg in (-1, 1)])      # teeth, no two alike, over the lip
    r.add('head', 'stone-horn', heads.blades(at[:, :3], np.stack([at[:, 0] * 2, -np.ones(10), 0 * at[:, 0]], 1), np.stack([at[:, 0], 0 * at[:, 0], at[:, 2] - 0.16], 1), at[:, 3], 0.018, 0.007, 1.6, HORN, 'wet', bend=np.array([0, 0, -0.12])).xf(grow @ H))
    GUM = [('#3a0c14', '#1c060c'), ('#a04048', '#6c2430'), ('#d88080', '#a45058')]      # the roof of the mouth, and a tongue
    wide_ = np.array([(0.012, 0.318), (0.036, 0.290), (0.044, 0.200), (0.064, 0.100), (0.070, 0.030)])
    r.add('head', 'stone-skin', lay(np.array([[(s * x, -0.0655 - 0.10 * max(0.10 - z, 0) + 0.003 * (abs(s) < 0.1), z) for s in (-1, 0, 1)] for x, z in wide_]), np.array([[1.0, 0.7, 1.0]] * 4 + [[0.1] * 3]), GUM, 'wet', away=(0, 0.1, 0.2)).xf(grow @ H))
    r.add('jaw', 'stone-skin', bar(curve([(0, -0.066, 0.02), (0, -0.062, 0.12), (0, -0.056, 0.20), (0, -0.062, 0.262)], 2), [0.026, 0.030, 0.031, 0.030, 0.027, 0.022, 0.012], 6, np.linspace(0.2, 1.9, 7), GUM, 'wet', ((0, 1.0, 0), 0.34)).xf(grow @ H))
    # frills behind the jaw, the crest down the neck and back, the blade on the tail
    SAIL = sails or [('#3a1048', '#220a30'), ('#8a3a7a', '#702c68'), ('#d878a8', '#c05c98')]

    def sail(bone, rib_from, tips, thick, tris, step, tint):
        """A fin: a sheet between spines, scalloped between their tips."""
        a, t = [np.array(p, dtype=float) for p in rib_from], [np.array(p, dtype=float) for p in tips]
        bm_rows, n = [], 2
        for i in range(len(t) - 1):
            for q in range(n):
                u = q / n
                p, w = a[i] + (a[i + 1] - a[i]) * u, t[i] + (t[i + 1] - t[i]) * u
                bm_rows.append((p, w + (p - w) * 0.22 * math.sin(math.pi * u)))
        bm_rows.append((a[-1], t[-1]))
        r.add(bone, 'stone-membrane', sheet([[p + (w - p) * v for v in np.linspace(0, 1, 5)] for p, w in bm_rows], thick, SAIL, tint).xf(grow))
    for sg in () if plain else (-1, 1):
        at = lambda *q: tuple(np.array([sg * q[0], q[1], q[2]]) + c)
        root = [at(0.088, 0.020 - 0.022 * k, -0.045 - 0.004 * k) for k in range(5)]
        tips = [at(0.190, 0.075, -0.130), at(0.215, 0.020, -0.120), at(0.205, -0.045, -0.095), at(0.165, -0.095, -0.060), at(0.110, -0.110, -0.030)]
        tips = [tuple(np.array(a) + (np.array(b) - np.array(a)) * frill) for a, b in zip(root, tips)]
        sail('head', root, tips, 0.004, 0, 0, lambda u, v: 0.1 + 1.8 * v * (0.6 + 0.4 * abs(math.cos(u * 12.57))))
        for a, b in zip(root, tips):
            a, b = np.array(a), np.array(b)
            r.add('head', 'stone-scale-teal', bar([a, (a + b) / 2, a + (b - a) * 1.07], [0.0085, 0.0062, 0.0010], 3, [0.6, 1.0, 1.9], HIDE, 'scale').xf(grow))
    back = [(1.560, 0.905, 'neck3'), (1.430, 0.790, 'neck2'), (1.260, 0.672, 'neck1'), (1.060, 0.545, 'neck0'), (0.935, 0.330, 'body'), (0.905, 0.110, 'body'), (0.830, -0.130, 'body'), (0.800, -0.360, 'body')]
    for k, (y, z, bone) in enumerate(back):
        if plain and k < 3:
            continue
        tall = (0.165 - 0.006 * k) * crest
        lean = (-0.55, 0.85) if k < 4 else (-0.35, 0.94)
        way = np.array([0, lean[1], lean[0]])
        side = np.array([0, -lean[0], lean[1]]) * -1
        p = np.array([0, y - 0.075, z])
        f = path([p + side * 0.042, p + side * 0.020 + way * tall * 0.62, p + way * tall + side * 0.055], [0.046, 0.028, 0.004], ((1, 0, 0), 0.34))
        add(bone, f, 0.0085, 90, lambda P: np.clip(0.4 + 14 * (P @ way.astype(F32) - float(p @ way)), 0, 2), 'plain', SAIL, 'stone-membrane')
    # the legs
    for side in 'LR':
        flip = (lambda f: f) if side == 'L' else mirrored
        for nm in ('fore', 'hind'):
            a, b, d = (np.array([abs(v[0]), v[1], v[2]]) for v in (j['%s.%s' % (nm, side)], j['%s-low.%s' % (nm, side)], j['%s-paw.%s' % (nm, side)]))
            big = 1.0 if nm == 'fore' else 1.22
            up = blend(0.05, path([a, b], [0.092 * big, 0.052]), ell(a + (b - a) * 0.30 + [0.012, 0, 0.02 if nm == 'hind' else 0], (0.066 * big, 0.120, 0.090 * big)))
            low = path([b, b + (d - b) * 0.4, d], [0.053, 0.048, 0.037])
            foot = blend(0.02, path([d, d + [0, -0.012, 0.050]], [0.040, 0.044]), *[path([d + [0.030 * t, -0.018, 0.055], d + [0.044 * t, -0.020, 0.120]], [0.023, 0.019]) for t in (-1, 0, 1)])
            dark = lambda P: np.clip(1.05 + 0.5 * noise(P, 0.07, 4) - 0.55 * ease(0.16, 0.05, P[:, 1]), 0, 3)
            add('%s.%s' % (nm, side), flip(up), 0.013, 260, dark)
            add('%s-low.%s' % (nm, side), flip(low), 0.012, 200, dark)
            add('%s-paw.%s' % (nm, side), flip(foot), 0.0095, 260, dark)
            claws = blend(0.0, *[path([d + [0.046 * t, -0.012, 0.128], d + [0.050 * t, -0.022, 0.158], d + [0.050 * t, -0.044, 0.172]], [0.0125, 0.0090, 0.0020]) for t in (-1, 0, 1)])
            add('%s-paw.%s' % (nm, side), flip(claws), 0.0060, 130, lambda P: np.full(len(P), 0.8), 'plain', [('#4a4048', '#3a3040'), ('#cfc2b0', '#c4b6b8')], 'stone-horn')
    # the tail
    tp = [(0, 0.62, -0.42), (0, 0.52, -0.90), (0, 0.40, -1.30), (0, 0.30, -1.70), (0, 0.24, -2.10), (0, 0.22, -2.45)]
    tr = [0.160, 0.112, 0.080, 0.056, 0.038, 0.020]
    for k in range(5):
        f = path([tp[k], tp[k + 1]], [tr[k], tr[k + 1]])
        g = add('tail%d' % k, f, 0.016 if k < 2 else 0.012, 220 if k < 2 else 150, skin_(hide(chain(*tp), -0.2)))
        if k < 2:
            plated('tail%d' % k, g, f, chain(*tp), (26, 20)[k], (0.118, 0.100)[k], hide(chain(*tp), -0.2), -0.55, 14 + k)
        if k < 4:
            p = np.array(tp[k + 1]) + [0, tr[k + 1] * 0.75, 0.03]
            add('tail%d' % k, path([p + [0, 0, 0.04], p + [0, 0.045, 0.0], p + [0, 0.082, -0.055]], [0.022, 0.014, 0.003], ((1, 0, 0), 0.4)), 0.0085, 70, lambda P: np.clip(18 * (P[:, 1] - float(p[1])), 0, 2), 'plain', SAIL, 'stone-membrane')
    leaf = [((0, 0.225, -2.36 - 0.07 * i), w) for i, w in enumerate((0.012, 0.085, 0.125, 0.115, 0.075, 0.030, 0.002))]
    r.add('tail4', 'stone-membrane', sheet([[np.array(p) + [w * v, 0.02 * (1 - v * v), -0.05 * abs(v)] for v in np.linspace(-1, 1, 7)] for p, w in leaf], 0.006, SAIL, lambda u, v: 0.4 + 1.4 * abs(2 * v - 1)).xf(grow))
    # the wings: an arm, a forearm, three fingers; skin between, drawn tight at the bones and slack between them
    WING = [sails[0], *sails] if sails else [('#2a0e34', '#1a0824'), ('#6a2a68', '#4c1c50'), ('#a84c84', '#8a3a74'), ('#e8908c', '#d87c84')]
    for sg, side in ((-1, 'R'), (1, 'L')):
        sh, el, wr = (j[b + side] for b in ('wing.', 'wing-fore.', 'wing-hand.'))
        V = lambda x, y, z: np.array([sg * x, y, z])
        tips = [wr + V(1.0, 0.25, -0.2), wr + V(0.75, -0.25, -1.0), wr + V(0.25, -0.5, -1.45)]
        root = V(0.13, 0.74, -0.30)
        bone_tint = lambda P: np.clip(1.0 + 0.5 * noise(P, 0.08, 6), 0, 3)
        for bone, line, rad_ in (('wing.', [sh, sh + (el - sh) * 0.35, el], [0.064, 0.050, 0.038]), ('wing-fore.', [el, el + (wr - el) * 0.3, wr], [0.040, 0.036, 0.027])):
            add(bone + side, path(line, rad_), 0.012, 210, bone_tint)
        for tip in tips:
            mid = wr + (tip - wr) * 0.5 + np.array([0, 0.06, 0])
            line = np.array(curve([wr, mid, tip], 3))
            knuckle = 1 + 0.30 * np.isin(np.arange(len(line)), (0, 3))
            r.add('wing-hand.' + side, 'stone-scale-teal', bar(line, np.linspace(0.021, 0.0045, len(line)) * knuckle, 5, 0.8 + 0.5 * (knuckle > 1), HIDE, 'scale').xf(grow))
        thumb = path([wr, wr + V(0.03, 0.06, 0.05), wr + V(0.05, 0.10, 0.10)], [0.022, 0.014, 0.003])
        add('wing-hand.' + side, thumb, 0.008, 60, lambda P: np.full(len(P), 0.8), 'plain', [('#4a4048', '#3a3040'), ('#cfc2b0', '#c4b6b8')], 'stone-horn')

        def span(a, b, rows, slack, bone, c0, dip=0.12):
            """Skin between two lines of points (near edge, far edge), hollow between them."""
            grid = []
            for i in range(rows + 1):
                u = i / rows
                far = a[1] + (b[1] - a[1]) * u
                near = a[0] + (b[0] - a[0]) * u
                far = far + (near - far) * dip * math.sin(math.pi * u)
                grid.append([near + (far - near) * v + np.array([0, -slack * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * 0.9 + 0.1)), 0]) for v in np.linspace(0, 1, 6)])
            r.add(bone + side, 'stone-membrane', sheet(grid, 0.0045, WING, lambda u, v: 0.30 + 2.4 * v ** 1.6 * (0.35 + 0.65 * math.sin(math.pi * u)) + 0.35 * math.sin(math.pi * u) + c0).xf(grow))
        span((wr, tips[0]), (wr, tips[1]), 7, 0.05, 'wing-hand.', 0.0)
        span((wr, tips[1]), (wr, tips[2]), 6, 0.05, 'wing-hand.', 0.0)
        span((wr, tips[2]), (el, root + (tips[2] - root) * 0.42), 5, 0.05, 'wing-fore.', -0.05)
        span((el, root + (tips[2] - root) * 0.42), (sh, root), 5, 0.05, 'wing.', -0.1)
    return r


def sheet(grid, thick, ramp, tint):
    """Rows of points as a thin skin with two faces. tint(u, v) by how far along and how far out."""
    G = np.array(grid, dtype=float)
    n, m = G.shape[:2]
    P = G.reshape(-1, 3)
    T = []
    for i in range(n - 1):
        for k in range(m - 1):
            a, b, c, d = i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k
            T += [(a, b, c), (a, c, d)]
    T = np.array(T)
    A = P[T]
    face = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, T[:, k], face)
    N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    keep = np.linalg.norm(face, axis=1) > 1e-9
    T = T[keep]
    K = np.array([tint(i / (n - 1), k / (m - 1)) for i in range(n) for k in range(m)])
    top, low = P + N * thick * 0.5, P - N * thick * 0.5
    V = np.concatenate([top, low])
    F = np.concatenate([T, T[:, ::-1] + len(P)])
    NN = np.concatenate([N, -N])
    return Skin(V, F, NN[F].reshape(-1, 3), np.clip(np.concatenate([K, K]), 0, len(ramp) - 1)[F].ravel(), ramp, 'sail')
