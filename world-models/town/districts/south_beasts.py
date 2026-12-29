# What stands between the shafts of the street's cart: a grey donkey by Office hours, a rhinoceros beetle of a donkey's size after them. Each has one forefoot up,
# in the lap of the carter who is looking at it (south_people.py, mending()), and wears what the cart hangs on: a pad on the back, a band from it to each
# shaft, a strap under the belly, another across the breast, a halter.
#
# A beast faces +z with its feet on y 0. The bones have a person's names where figures.js moves a person's (people()): 'spine' is the root of a donkey's neck, 'tail' and
# 'tail2' swing, 'ear.L' and 'ear.R' twitch, which on the beetle are its feelers.
import math

import numpy as np

import cast as C
import heads
import sculpt
import tkit
from heads import ease, lids
from people import CLOTH, WOOD
from sculpt import F32, blend, both, carve, curve, ell, mould, noise, path, shell
from tkit import join, lathe, place, tube

AT = (-1.2, 115.74)                                                        # x, z of its middle in the street: the cart stands at z 118 with its shafts toward the piazza
SHAFT = ((0.470, 0.66, -0.96), (0.400, 0.76, -0.41), (0.380, 0.78, 0.08))  # the right one's line in the beast's own frame (polish/market.py, cart())
HELD = {'day': (-0.315, 0.700, 0.190), 'night': (-0.390, 0.670, 0.215)}    # where the foot lies that is up
LEATHER = [('#2a1810', '#1a1016'), ('#6a4024', '#46303a'), ('#a07048', '#74545c')]


def on_shaft(z):
    a = np.array(SHAFT)
    return np.array([np.interp(z, a[:, 2], a[:, i]) for i in range(3)])


def strap(line, wide, up, thick=0.006, ramp=LEATHER, tint=1.0):
    """A band along a line, flat to what it lies on. up: which way is out from there, one for all or one a point."""
    P = np.array(line, dtype=float)
    way = heads.one(np.gradient(P, axis=0))
    N = np.broadcast_to(np.array(up, dtype=float), P.shape)
    side = heads.one(np.cross(way, N))
    N = heads.one(np.cross(side, way))
    ring = [np.stack([p + s * wide / 2 + n * thick, p - s * wide / 2 + n * thick, p - s * wide / 2 - n * thick * 0.4, p + s * wide / 2 - n * thick * 0.4]) for p, s, n in zip(P, side, N)]
    return shell(tkit.loft([[tuple(q) for q in r] for r in ring]), ramp, 'hide', tint, 30)


def stitches(line, wide, up, high, each=0.034):
    """The thread along both edges of such a band, a stitch at a time, two triangles each. high: how far over the line the leather's face is."""
    P = np.array(line, dtype=float)
    U = heads.one(np.broadcast_to(np.array(up, dtype=float), P.shape))
    gone = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    at = np.arange(each * 0.6, gone[-1] - each * 0.4, each)
    p, n = (np.stack([np.interp(at, gone, q[:, i]) for i in range(3)], 1) for q in (P, U))
    way = heads.one(np.stack([np.interp(at + 0.004, gone, P[:, i]) for i in range(3)], 1) - np.stack([np.interp(at - 0.004, gone, P[:, i]) for i in range(3)], 1))
    side = heads.one(np.cross(way, n))
    n = heads.one(np.cross(side, way))
    V, N = [], []
    for sg in (-1, 1):
        c = p + side * sg * (wide / 2 - 0.0085) + n * (high + 0.0016)
        V += [np.stack([c + way * a * 0.0080 + side * s * 0.0021 for a, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)]
        N += [n]
    V, N = np.concatenate(V), np.concatenate(N)
    m = len(V)
    T = (np.array([(0, 1, 2), (0, 2, 3)])[None] + 4 * np.arange(m)[:, None, None]).reshape(-1, 3)
    E = V.reshape(-1, 3)[T]
    if (np.cross(E[0, 1] - E[0, 0], E[0, 2] - E[0, 0]) @ N[0]) < 0:
        T = T[:, ::-1]
    return sculpt.Skin(V.reshape(-1, 3), T, np.repeat(N, 6, axis=0), np.full(len(T) * 3, 1.0), [('#6a5438', '#5a4a58'), ('#d6bf92', '#a898a4')], 'plain')


def girth_line(f, z, angles, lift=0.011):
    """A line round a trunk at z, on its skin: angles from the top, toward +x."""
    out, ups = [], []
    for a in angles:
        d = np.array([math.sin(a), math.cos(a), 0.0])
        t = 0.02
        mid = np.array([0, 0.70, z])
        for _ in range(60):
            v = float(f.d((mid + d * t)[None].astype(F32))[0])
            if v > -1e-3:
                break
            t += max(0.002, -v * 0.8)
        out.append(mid + d * (t + lift))
        ups.append(d)
    return out, ups


def harness(r, body, pad_z, top, breast):
    """What the cart hangs on. body: the trunk's solid; top: how high its back is at pad_z; breast: the band's line round the front, from the right side."""
    a = np.linspace(-0.95, 0.95, 7)
    pts, ups = girth_line(body, pad_z, a, 0.012)
    r.add('body', 'stone-cloth-red', strap(pts, 0.200, ups, 0.014, CLOTH['red'], 1.0))
    r.add('body', 'stone-leather', strap([p + np.array(u) * 0.012 for p, u in zip(pts, ups)], 0.075, ups, 0.009, LEATHER, 1.1))
    r.add('body', 'stone-leather', stitches([p + np.array(u) * 0.012 for p, u in zip(pts, ups)], 0.075, ups, 0.009))
    for sg in (-1, 1):
        s = on_shaft(pad_z) * [sg, 1, 1]
        hang = np.array(pts[-1 if sg > 0 else 0])
        r.add('body', 'stone-leather', strap([hang + [0, 0.02, 0], (hang + s) / 2 + [sg * 0.012, 0.01, 0], s + [0, 0.040, 0]], 0.040, (sg, 0.5, 0), 0.006))
        r.add('body', 'stone-leather', shell(tube([tuple(s + [0.041 * math.sin(t), 0.041 * math.cos(t), 0]) for t in np.linspace(0, 2 * math.pi, 8)], 0.010, 3, caps=False), LEATHER, 'hide', 0.9))      # the loop the shaft goes through
    under, ups = girth_line(body, pad_z, np.linspace(0.95, 2 * math.pi - 0.95, 8))
    r.add('body', 'stone-leather', strap(under, 0.045, ups, 0.010))
    ups = [heads.one(np.array([p[0], 0, max(0.02, p[2] - 0.30)])) for p in breast]
    r.add('body', 'stone-leather', strap(breast, 0.062, ups, 0.008))
    r.add('body', 'stone-leather', stitches(breast, 0.062, ups, 0.008))


def seen(r, first, last, *solids, deep=0.030):
    """The parts from first up to last without the faces that lie deep inside one of the solids: a leg's top in the trunk, a neck's root."""
    for i in range(first, last or len(r.parts)):
        bone, mat, g = r.parts[i]
        P = g.V[g.L].reshape(-1, 3).astype(F32)
        out = np.all([f.d(P).reshape(-1, 3).max(axis=1) > -deep for f in solids], axis=0)
        r.parts[i] = (bone, mat, sculpt.Skin(g.V, g.L.reshape(-1, 3)[out], g.N[np.repeat(out, 3)], g.K[np.repeat(out, 3)], g.ramp, g.finish))


GREY = [('#241d19', '#1c1a26'), ('#5a5048', '#5c5870'), ('#81766a', '#847e98'), ('#d8ccba', '#bcb4c8')]


def donkey():
    """Grey-dun, pale at the muzzle, the belly and round the eyes, dark along the back, a mane that stands up; the near hind foot rested on its toe."""
    was, sculpt.LEVEL = sculpt.LEVEL, 0.30
    r = C.Rig('donkey')
    for name, parent, at in (('body', None, (0, 0.76, 0)), ('spine', 'body', (0, 0.88, 0.42)), ('neck', 'spine', (0, 1.02, 0.60)), ('head', 'neck', (0, 1.17, 0.74)), ('ear.L', 'head', (0.052, 1.245, 0.700)), ('ear.R', 'head', (-0.052, 1.245, 0.700)),
                             ('tail', 'body', (0, 0.93, -0.55)), ('tail2', 'tail', (0, 0.66, -0.63))):
        r.bone(name, parent, at)
    trunk = blend(0.12, ell((0, 0.790, 0.30), (0.172, 0.225, 0.240)), ell((0, 0.765, -0.02), (0.205, 0.222, 0.330)), ell((0, 0.815, -0.36), (0.182, 0.205, 0.215)), path([(0, 0.90, 0.30), (0, 0.985, 0.24), (0, 0.960, 0.02), (0, 0.985, -0.30), (0, 0.90, -0.52)], [0.075, 0.052, 0.050, 0.060, 0.060]))
    trunk = blend(0.06, trunk, both(ell((0.098, 0.690, 0.380), (0.068, 0.165, 0.100), (10, 0, 0))), both(ell((0.100, 0.690, -0.370), (0.078, 0.190, 0.130), (-14, 0, 0))))
    trunk = blend(0.10, trunk, path([(0, 0.870, 0.330), (0, 0.935, 0.520)], [0.165, 0.112], ((1, 0, 0), 0.74)))      # the neck's root, as it is carried

    def coat(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        k = 1.35 + 0.30 * noise(P, 0.05, 2) + 1.55 * ease(0.685, 0.545, y) * ease(0.54, 0.36, np.abs(z + 0.02))
        return np.clip(k - 0.95 * ease(0.90, 0.99, y) * ease(0.10, 0.02, x) - 1.05 * ease(0.060, 0.018, np.abs(z - 0.255)) * ease(0.74, 0.84, y), 0, 3)      # darker along the back and across the shoulders, the donkey's cross

    def add(bone, f, step, tris, ramp, finish, tint, mat='stone-fur-grey', **k):
        r.add(bone, mat, mould(f, step, tris, ramp, finish, tint, **k))
    neck = blend(0.05, path([(0, 0.880, 0.330), (0, 1.010, 0.560), (0, 1.150, 0.725)], [0.150, 0.108, 0.084], ((1, 0, 0), 0.70)), path([(0, 1.010, 0.34), (0, 1.145, 0.540), (0, 1.235, 0.680)], [0.045, 0.040, 0.036]))
    one_ = blend(0.06, trunk, neck)                                   # the two are shaded as one, so that no seam shows where the neck bends
    add('body', trunk, 0.0120, 1270, GREY, 'short', coat, light=one_, eps=0.010)
    add('spine', neck, 0.0110, 620, GREY, 'short', coat, light=one_, eps=0.010)
    seen(r, 1, None, trunk, deep=0.085)                              # it opens there when the head comes up
    legs = len(r.parts)

    # the head hangs from the poll: a long straight face, a big soft muzzle, the eye far back
    H = place(0, 1.170, 0.755) @ tkit.rot('x', 36)
    e, er = np.array([0.0610, 0.012, 0.125]), 0.0265
    f = blend(0.05, ell((0, 0.010, 0.050), (0.078, 0.098, 0.105)), path([(0, 0.012, 0.100), (0, -0.004, 0.240), (0, -0.010, 0.340)], [0.074, 0.054, 0.052]), both(ell((0.034, -0.050, 0.075), (0.036, 0.062, 0.085))), ell((0, -0.016, 0.368), (0.052, 0.050, 0.046)))
    f = blend(0.012, f, both(path([(0.040, 0.050, 0.095), (0.064, 0.040, 0.120), (0.062, 0.022, 0.155)], [0.012, 0.015, 0.008])), both(ell((0.026, 0.008, 0.385), (0.021, 0.021, 0.022))), ell((0, -0.052, 0.360), (0.034, 0.022, 0.034)))
    f = lids(f, e, er, 40, 0.0150, 0.0240)
    line = [(0, -0.0390, 0.412), (0.020, -0.0400, 0.398), (0.040, -0.0360, 0.368), (0.050, -0.0260, 0.330)]
    holes = both(path([(0.019, 0.022, 0.408), (0.031, 0.013, 0.404), (0.036, -0.002, 0.392)], [0.0060, 0.0095, 0.0055]))
    f = carve(carve(f, both(path(curve(line, 3), 0.0050)), 0.004), holes, 0.004)

    def face(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        ring = np.clip(1.6 - np.linalg.norm((np.stack([x, y, z], 1) - e) / [0.044, 0.036, 0.046], axis=1), 0, 1)
        k = 1.25 + 0.30 * noise(P, 0.03, 4) + 1.75 * ring + 1.75 * ease(0.275, 0.320, z) - 2.1 * ease(0.385, 0.408, z) * ease(-0.050, -0.030, y)
        return np.clip(k - 2.6 * np.clip(1 - np.maximum(holes.d(P), 0) / 0.004, 0, 1), 0, 3)
    add('head', f, 0.0072, 1480, GREY, 'short', face, dear=lambda P: np.maximum(0.8 * np.clip(1 - both(ell(e, er + 0.004)).d(P) / 0.018, 0, 1), 0.75 * ease(0.35, 0.39, P[:, 2])), hold=0.2)
    head = r.parts.pop()
    r.add('head', head[1], head[2].xf(H))
    for sg in (-1, 1):
        r.add('head', 'stone-eye', shell(tkit.ball(er * 1.07, (sg * e[0], e[1], e[2]), 1), [('#1a100a', '#140c12'), ('#4a2e1a', '#402834')], 'eye', 0.7, 180).xf(H))      # a donkey's eye is dark from lid to lid
        # the ears: long, dark at the rim and the tip, pale within
        a, b = np.array([sg * 0.052, 1.225, 0.700]), np.array([sg * 0.120, 1.485, 0.640])
        way = (b - a) / np.linalg.norm(b - a)
        out = np.array([sg * 0.45, 0.0, 0.89])
        leaf = path([a, a + way * 0.10, a + way * 0.19, b], [0.030, 0.046, 0.036, 0.007], (np.cross(way, out), 1.0))
        leaf = carve(leaf, path([a + way * 0.045 + out * 0.036, a + way * 0.12 + out * 0.036, a + way * 0.205 + out * 0.026], [0.020, 0.034, 0.014]), 0.004)
        inside = lambda P, a=a, way=way, out=out: np.clip(1.35 - 1.2 * ease(0.17, 0.25, (P - a) @ way) + 1.5 * ease(0.004, 0.016, (P - a) @ out) * ease(0.24, 0.16, (P - a) @ way), 0, 3)      # noqa: E731
        add('ear.' + 'RL'[sg > 0], leaf, 0.0068, 340, GREY, 'short', inside)
    # the mane, a brush of dark hair from between the ears to the shoulders, and a lock on the brow
    DARK = [('#1c1614', '#120f18'), ('#4a3e38', '#342c40')]
    line = curve([(0, 1.262, 0.722), (0, 1.190, 0.575), (0, 1.105, 0.420), (0, 1.010, 0.285)], 4)
    brush = path(line, np.interp(np.linspace(0, 1, len(line)), [0, 0.15, 0.7, 1], [0.044, 0.062, 0.056, 0.026]), ((1, 0, 0), 0.30)).shifted(lambda P: heads.tufts(P, 0.011, 0.016, 3, (0, 1.0, -0.35)))
    r.add('spine', 'stone-fur-black', mould(brush, 0.0080, 190, DARK, 'fur', lambda P: np.clip(0.35 + 0.35 * noise(P, 0.012, 3) + 0.5 * ease(0.04, 0.0, np.abs(P[:, 0])), 0, 1), hold=0.0))
    top = np.array(curve([(0, 1.292, 0.700), (0, 1.232, 0.558), (0, 1.148, 0.400), (0, 1.040, 0.275)], 12))[1:-1]
    n = np.arange(len(top))
    r.add('spine', 'stone-fur-black', heads.blades(top - [0, 0.016, 0], np.stack([0.16 * np.sin(n * 2.4), np.ones(len(n)), -0.45 - 0.25 * np.sin(n * 1.7)], 1), np.tile([1.0, 0, 0], (len(n), 1)), 0.048 + 0.008 * np.sin(n * 1.9) + 0.007 * np.sin(n * 4.3), 0.031, 0.012, 0.55 + 0.35 * np.sin(n * 2.7), DARK, 'fur'))
    lock = np.array([(sg * 0.012, 1.262, 0.735) for sg in (-1, 0, 1)])
    r.add('head', 'stone-fur-black', heads.blades(lock, [(sg * 0.25, 0.25, 1.0) for sg in (-1, 0, 1)], np.tile([0, 1.0, 0.2], (3, 1)), 0.085, 0.030, 0.010, 0.6, DARK, 'fur', bend=np.tile([0, -0.7, 0], (3, 1))))
    # the tail, bare to the hocks and tufted
    add('tail', path([(0, 0.925, -0.545), (0, 0.830, -0.620), (0, 0.660, -0.632)], [0.034, 0.024, 0.018]), 0.0090, 160, GREY, 'short', coat)
    n = 11
    t = np.arange(n) * 2.399
    roots = np.stack([0.012 * np.sin(t), 0.66 - 0.012 * np.arange(n), -0.632 + 0.012 * np.cos(t)], 1)
    r.add('tail2', 'stone-fur-black', heads.blades(roots, np.stack([0.10 * np.sin(t), -np.ones(n), 0.10 * np.cos(t)], 1), np.stack([np.sin(t), np.zeros(n), np.cos(t)], 1), 0.215, 0.030, 0.010, 0.6, DARK, 'fur'))

    # the legs: (elbow, knee, below it, fetlock, coronet, toe). The off fore is up; the near hind is rested.
    def leg(line, thick, toe_way, sole):
        pts = np.array(line, dtype=float)
        limb = path(curve([tuple(p) for p in pts], 3), np.interp(np.linspace(0, 1, 3 * (len(pts) - 1) + 1), np.linspace(0, 1, len(pts)), thick))
        joint = ell(tuple(pts[1]), (thick[1] * 1.22,) * 3)
        bars = lambda P: np.clip(1.35 + 0.3 * noise(P, 0.05, 2) + 0.75 * ease(0.34, 0.12, P[:, 1]) - 0.9 * ease(0.010, 0.004, np.abs(((P[:, 1] * 16) % 1) - 0.5) / 16) * ease(0.36, 0.42, P[:, 1]) * ease(0.60, 0.54, P[:, 1]), 0, 3)      # noqa: E731
        add('body', blend(0.018, limb, joint), 0.0085, 185, GREY, 'short', bars)
        toe, sole = heads.one(np.array(toe_way, dtype=float)), heads.one(np.array(sole, dtype=float))
        c = pts[-1]
        side = np.cross(toe, sole)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = side, -sole, np.cross(side, -sole), c
        cup = lathe([(0.0, -0.058), (0.043, -0.058), (0.045, -0.050), (0.031, 0.006)], 9)
        r.add('body', 'stone-horn', shell(cup, [('#1c1612', '#141018'), ('#54483c', '#3a3244')], 'nail', 0.7).xf(M @ np.diag([0.94, 1.0, 1.12, 1.0])))
        return M
    leg([(0.100, 0.660, 0.375), (0.100, 0.355, 0.405), (0.098, 0.300, 0.398), (0.098, 0.125, 0.396), (0.098, 0.058, 0.420)], [0.062, 0.039, 0.028, 0.0275, 0.0290], (0, 0, 1), (0, -1, 0))
    hx, hy, hz = HELD['day']
    M = leg([(-0.105, 0.660, 0.380), (-0.165, 0.480, 0.520), (-0.190, 0.485, 0.460), (-0.262, 0.645, 0.290), (hx + 0.010, hy - 0.020, hz + 0.040)], [0.062, 0.040, 0.028, 0.0275, 0.0290], (-0.25, 0.10, -0.95), (-0.05, 0.95, 0.12))
    frog = join(tkit.prism([(-0.016, -0.034), (0.016, -0.034), (0.0, 0.026)], -0.0605, -0.0560, 'y', 0.001))
    r.add('body', 'stone-horn', shell(frog, [('#1c1612', '#141018'), ('#6a5844', '#4c4254')], 'nail', 1.0).xf(M))
    r.add('body', 'stone-horn', shell(lathe([(0.0, -0.0588), (0.0345, -0.0588), (0.0375, -0.0570)], 9), [('#4a3e30', '#3a3244'), ('#ad9470', '#807288')], 'nail', 1.0).xf(M @ np.diag([0.94, 1.0, 1.12, 1.0])))      # the sole, pared clean
    leg([(0.105, 0.640, -0.330), (0.110, 0.420, -0.505), (0.108, 0.360, -0.490), (0.106, 0.130, -0.440), (0.106, 0.058, -0.415)], [0.078, 0.042, 0.031, 0.0290, 0.0300], (0, 0, 1), (0, -1, 0))
    leg([(-0.105, 0.640, -0.330), (-0.118, 0.440, -0.455), (-0.118, 0.380, -0.445), (-0.120, 0.165, -0.360), (-0.120, 0.070, -0.318)], [0.078, 0.042, 0.031, 0.0290, 0.0300], (0, -0.75, 0.66), (0, -0.66, -0.75))

    seen(r, legs, None, trunk)
    breast = [on_shaft(0.02) * [-1, 1, 1] + [0.035, 0.0, 0], (-0.245, 0.815, 0.420), (-0.150, 0.835, 0.548), (0, 0.840, 0.588), (0.150, 0.835, 0.548), (0.245, 0.815, 0.420), on_shaft(0.02) - [0.035, 0.0, 0]]
    harness(r, trunk, -0.09, 0.98, np.array(breast))
    # the halter: a band round the nose, one behind the ears, a rope let down from it to the shaft
    for z, w in ((0.235, 0.024),):
        ring = [np.array([0.066 * math.sin(a), 0.002 + 0.068 * math.cos(a), z]) for a in np.linspace(0, 2 * math.pi, 10)]
        r.add('head', 'stone-leather', strap(ring, w, [heads.one(p - [0, 0.002, z]) for p in ring], 0.005).xf(H))
    for sg in (-1, 1):
        r.add('head', 'stone-leather', strap(*(lambda q: (q[0], 0.020, q[1], 0.005))(heads.seat(f, [(sg * 0.066, 0.000, 0.235), (sg * 0.075, -0.024, 0.170), (sg * 0.085, -0.034, 0.110), (sg * 0.088, 0.010, 0.050), (sg * 0.075, 0.060, 0.012), (sg * 0.040, 0.100, -0.006), (0.0, 0.112, -0.010)], 0.005))).xf(H))
    sculpt.LEVEL = was
    return r, {'spine': (12, 0, 0), 'neck': (8, 0, 0), 'head': (5, 0, 0)}, {'spine': (2, -13, 0)}


SHELL = [('#120a10', '#0c0814'), ('#4a1622', '#2c1236'), ('#8a3428', '#5a2a64'), ('#d88a58', '#a870a8')]
HORN = [('#0e0a0c', '#0c0a12'), ('#2e2024', '#2c2440'), ('#6a5050', '#6a6494')]
RUST = [('#4a1c0c', '#4a2024'), ('#a85428', '#a8584a'), ('#e0a060', '#e0a080')]


def beetle():
    """A rhinoceros beetle: wing cases ribbed and shut along a seam, a shield scooped before its ridge, a horn, six thorned legs, and rusty hair under the shell."""
    was, sculpt.LEVEL = sculpt.LEVEL, 0.30
    r = C.Rig('beetle')
    for name, parent, at in (('body', None, (0, 0.55, 0)), ('spine', 'body', (0, 0.56, 0.22)), ('neck', 'spine', (0, 0.52, 0.54)), ('head', 'neck', (0, 0.50, 0.60)), ('ear.L', 'head', (0.075, 0.475, 0.735)), ('ear.R', 'head', (-0.075, 0.475, 0.735))):
        r.bone(name, parent, at)

    def add(bone, f, step, tris, ramp, finish, tint, mat='stone-scale-teal', **k):
        r.add(bone, mat, mould(f, step, tris, ramp, finish, tint, **k))
    cases = blend(0.05, ell((0, 0.585, -0.20), (0.335, 0.325, 0.440)), ell((0, 0.560, -0.38), (0.300, 0.285, 0.310)))
    cases = sculpt.within(cases, sculpt.slab((-1, 0.44, -1), (1, 2, 0.150), 0.02), 0.02)
    seam = lambda P: ease(0.012, 0.003, np.abs(P[:, 0])) * ease(0.60, 0.66, P[:, 1])      # noqa: E731
    ribs = lambda P: np.abs(np.sin(np.arctan2(P[:, 0], np.maximum(P[:, 1] - 0.42, 0.01)) * 13.0))      # noqa: E731
    add('body', cases.shifted(lambda P: 0.010 * seam(P) - 0.0030 * ribs(P)), 0.0125, 1080, SHELL, 'shell', lambda P: np.clip(1.05 + 0.55 * ribs(P) + 0.75 * ease(0.70, 0.90, P[:, 1]) - 1.2 * seam(P) + 0.2 * noise(P, 0.03, 2) - 0.7 * ease(0.52, 0.46, P[:, 1]), 0, 3))
    under = blend(0.05, ell((0, 0.430, -0.16), (0.270, 0.150, 0.400)), ell((0, 0.440, 0.30), (0.230, 0.150, 0.250)))
    add('body', under, 0.0170, 240, HORN, 'hide', lambda P: np.clip(1.0 + 0.6 * np.sin(P[:, 2] * 55), 0, 2), 'stone-scale-teal')
    shield = blend(0.05, ell((0, 0.600, 0.370), (0.305, 0.265, 0.235)), ell((0, 0.800, 0.325), (0.120, 0.080, 0.085)))
    shield = carve(shield, ell((0, 0.840, 0.600), (0.190, 0.200, 0.190)), 0.03)
    shield = sculpt.within(shield, sculpt.slab((-1, 0.40, 0.165), (1, 2, 1), 0.02), 0.02)
    add('spine', shield, 0.0120, 790, SHELL, 'shell', lambda P: np.clip(0.75 + 0.35 * noise(P, 0.02, 5) + 1.0 * ease(0.80, 0.88, P[:, 1]) + 1.2 * ease(0.198, 0.176, P[:, 2]), 0, 3))
    # the head, its horn, eyes and feelers
    f = blend(0.03, ell((0, 0.500, 0.640), (0.112, 0.090, 0.120)), ell((0, 0.455, 0.735), (0.078, 0.042, 0.062)), path(curve([(0, 0.540, 0.690), (0, 0.690, 0.800), (0, 0.860, 0.815), (0, 1.000, 0.740)], 5), sculpt.along([0.060, 0.044, 0.031, 0.009], 16)))
    add('head', f, 0.0085, 850, HORN, 'wet', lambda P: np.clip(0.75 + 0.35 * noise(P, 0.02, 3) + 0.9 * ease(0.80, 1.0, P[:, 1]), 0, 2))
    for sg in (-1, 1):
        r.add('head', 'stone-eye', shell(tkit.ball(0.027, (sg * 0.098, 0.515, 0.675), 2), [('#1a0c08', '#34120c'), ('#7a3e10', '#b8701c')], 'eye', 0.8, 180))
        stalk = curve([(sg * 0.075, 0.475, 0.735), (sg * 0.135, 0.500, 0.800), (sg * 0.200, 0.480, 0.850)], 3)
        r.add('ear.' + 'RL'[sg > 0], 'stone-horn', shell(tube([tuple(p) for p in stalk], [0.011, 0.009, 0.008, 0.008, 0.008, 0.007, 0.007][:len(stalk)], 5), HORN, 'nail', 1.0))
        tip = np.array(stalk[-1])
        r.add('ear.' + 'RL'[sg > 0], 'stone-horn', heads.blades(np.tile(tip, (3, 1)), [(sg * 1.0, 0.45 * k, 0.55) for k in (-1, 0, 1)], np.tile([0, 0, 1.0], (3, 1)), 0.085, 0.030, 0.008, 1.6, HORN, 'nail'))
    # hair along the shell's edge
    n = 46
    t = np.linspace(0.25, 2 * math.pi - 0.25, n)
    roots = np.stack([0.285 * np.sin(t), np.full(n, 0.445), 0.08 + 0.50 * np.cos(t) - 0.08], 1)
    r.add('body', 'stone-fur-fox', heads.blades(roots, np.stack([0.45 * np.sin(t), np.full(n, -1.0), 0.25 * np.cos(t)], 1), np.stack([np.sin(t), np.zeros(n), np.cos(t)], 1), 0.080 + 0.026 * np.sin(np.arange(n) * 2.1), 0.017, 0.006, 1.0 + 0.5 * np.sin(np.arange(n) * 1.7), RUST, 'fur'))

    def leg(sg, hip, knee, ankle, toes, up=False):
        """Thigh, thorned shin, and a foot of beads that ends in two hooks."""
        S = np.array([sg, 1, 1])
        hip, knee, ankle, toes = (np.array(p, dtype=float) * S for p in (hip, knee, ankle, toes))
        limb = blend(0.012, path([hip, (hip + knee) / 2, knee], [0.052, 0.058, 0.034]), path([knee, (knee + ankle) / 2, ankle], [0.031, 0.034, 0.044]))
        add('body', limb, 0.0100, 150, HORN, 'wet', lambda P: np.clip(0.8 + 0.4 * noise(P, 0.02, 4), 0, 2))
        way = heads.one(ankle - knee)
        out = heads.one(np.array([sg * 1.0, 0.3, 0]) - way * (way @ np.array([sg * 1.0, 0.3, 0])))
        for q in (0.55, 0.95):
            a = knee + (ankle - knee) * q
            r.add('body', 'stone-horn', heads.horn([tuple(a + out * 0.022), tuple(a + out * 0.055 + way * 0.030)], 0.0135, HORN, 1, 3))
        a = np.arange(7) * 0.90 + 0.4                                 # rusty hair where thigh and shin meet
        round_ = np.outer(np.cos(a), out) + np.outer(np.sin(a), np.cross(way, out))
        r.add('body', 'stone-fur-fox', heads.blades(knee + round_ * 0.026 + way * 0.010, way * 0.9 + round_ * 0.55, round_, 0.052 + 0.012 * np.sin(a * 3), 0.0095, 0.004, 1.2, RUST, 'fur'))
        beads = [ankle + (toes - ankle) * k / 4 + np.array([0, 0.012 * math.sin(math.pi * k / 4), 0]) for k in range(5)]
        r.add('body', 'stone-horn', shell(tube([tuple(p) for k in range(4) for p in (beads[k], beads[k] + (beads[k + 1] - beads[k]) * 0.78)] + [tuple(beads[4])], [0.012, 0.021] * 4 + [0.012], 4, caps=False), HORN, 'nail', 1.0))
        f_ = heads.one(toes - ankle)
        across = heads.one(np.cross(f_, [0, 1, 0]))
        for s in (-1, 1):
            r.add('body', 'stone-horn', heads.horn([tuple(toes), tuple(toes + f_ * 0.030 + across * s * 0.028), tuple(toes + f_ * 0.052 + across * s * 0.030 + [0, -0.012 if not up else 0.012, 0])], 0.0085, HORN, 1, 3))
    hx, hy, hz = HELD['night']
    leg(1, (0.170, 0.400, 0.420), (0.430, 0.470, 0.560), (0.540, 0.130, 0.700), (0.590, 0.018, 0.860))
    leg(-1, (0.170, 0.400, 0.420), (0.330, 0.610, 0.635), (-hx - 0.010, hy + 0.045, hz + 0.170), (-hx + 0.020, hy + 0.030, hz - 0.020), True)
    for sg in (-1, 1):
        leg(sg, (0.200, 0.390, 0.160), (0.470, 0.450, 0.090), (0.620, 0.130, 0.060), (0.700, 0.018, -0.080))
        leg(sg, (0.190, 0.390, -0.080), (0.440, 0.440, -0.330), (0.540, 0.130, -0.560), (0.600, 0.018, -0.720))
    for i, solids in enumerate(((shield, under), (cases,), (cases,), (shield,))):      # wing cases, belly, shield, head
        seen(r, i, i + 1, *solids)
    breast = [on_shaft(0.02) * [-1, 1, 1] + [0.030, 0, 0], (-0.325, 0.735, 0.340), (-0.255, 0.690, 0.520), (-0.130, 0.650, 0.605), (0, 0.640, 0.625), (0.130, 0.650, 0.605), (0.255, 0.690, 0.520), (0.325, 0.735, 0.340), on_shaft(0.02) - [0.030, 0, 0]]
    breast[1:-1] = [tuple(q) for q in heads.seat(shield, breast[1:-1], 0.012)[0]]
    harness(r, blend(0.02, cases, under), -0.10, 0.91, np.array(breast))
    sculpt.LEVEL = was
    return r, {'neck': (4, 0, 0)}, {'spine': (0, 0, 0)}
