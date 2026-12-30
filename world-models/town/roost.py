# What roosts: a young drake asleep on the aqueduct's rim, a dove of the dovecote, a hen of the coop. Each is made once here; src/world/village/dragon.js
# (makeDrakes()) and flyers.js lay them out, paint them and move them. export_site.py's gather_district() asks for own(which).
#
# The drake is sculpted over the lines DRAKE in dragon.js, with the great dragon's own making (polish/temple.py). A bird goes to the site in parts that turn, a metre
# apart along x from the first: 0 the body, 1 the neck and head, 2 what a dove shuts and a cock shows (its folded wings; the hen's tail), 3 its left leg.
# The materials here are names for its colours alone: flyers.js SLOTS says which is which.
import json
import math
import os

import numpy as np

import sculpt
import tkit
from polish import temple
from polish.west import backs_kit as kit
from tkit import geo, loft, place, rot, shift, tube, turn

GROUND = -0.45                                                       # the town's ground in the room's frame (export_site.py)
APART = 1.0
AT = {'dove': (-1.0, 60.0, 120.0), 'hen': (-40.0, 60.0, 52.0)}        # over everything, where nothing shades them, and over no house that is walked into (interiors/hollow.py); flyers.js takes it off again


def young_head():
    """The skull and the upper jaw, about the joint of the neck, z along the snout. The great dragon had this one too, before it was made an old one (polish/temple.py)."""
    S = sculpt
    both = S.both
    skull = S.blend(0.22, S.ell((0, 0.10, 0.12), (0.50, 0.47, 0.74)), S.path([(0, 0.10, 0.6), (0, 0.04, 1.30), (0, -0.02, 1.95), (0, -0.08, 2.40)], [0.42, 0.29, 0.23, 0.17]),
                    S.slab((-0.20, -0.20, 0.5), (0.20, 0.27, 2.10), 0.08), S.ell((0, 0.09, 2.22), (0.25, 0.17, 0.30)))
    brow = both(S.path([(0.30, 0.34, -0.35), (0.42, 0.47, 0.10), (0.44, 0.48, 0.52), (0.30, 0.33, 1.02), (0.17, 0.27, 1.6)], [0.10, 0.15, 0.145, 0.09, 0.05]))
    cheek = both(S.ell((0.36, -0.12, 0.16), (0.21, 0.36, 0.50)))
    lip = both(S.path([(0.36, -0.20, 0.55), (0.30, -0.24, 1.2), (0.25, -0.22, 1.8), (0.12, -0.24, 2.36), (0.0, -0.27, 2.52)], [0.09, 0.085, 0.09, 0.10, 0.10]))
    nose = both(S.ell((0.16, 0.20, 2.28), (0.12, 0.10, 0.17)))
    f = S.blend(0.10, skull, brow, cheek, lip, nose)
    f = S.carve(f, both(S.ell((0.50, 0.25, 0.66), (0.13, 0.115, 0.20))), 0.05)
    return S.carve(f, both(S.path([(0.20, 0.20, 2.46), (0.13, 0.20, 2.20)], [0.055, 0.03])), 0.04)


def young_jaw():
    S = sculpt
    side = S.both(S.path([(0.34, -0.26, 0.05), (0.30, -0.36, 0.5), (0.22, -0.37, 1.2), (0.13, -0.35, 1.85), (0.0, -0.32, 2.20)], [0.17, 0.17, 0.13, 0.12, 0.12]))
    floor = S.path([(0, -0.36, 0.1), (0, -0.44, 0.9), (0, -0.40, 1.9)], [0.24, 0.20, 0.13], flat=((0, 1, 0), 0.55))
    return S.blend(0.12, side, floor, S.ell((0, -0.46, 2.06), (0.11, 0.13, 0.17)))


def drake_shape():
    with open(os.path.join(tkit.kit.ROOT, 'src', 'world', 'village', 'dragon.js'), encoding='utf-8') as f:
        text = f.read().split('/* DRAKE */')[1].split('/* DRAKE ends */')[0]
    return json.loads(text.split('=', 1)[1].strip().rstrip(';'))


def plain(g, finish='nail', smooth=50.0):
    return sculpt.shell(geo(g), None, finish, 0.0, smooth)


def drake():
    """[(material, Geo)] in DRAKE's frame."""
    S, sh = sculpt, drake_shape()
    spine = temple.Line(sh['spine'], sh['chest'])
    H = temple.headframe(sh)
    gold = temple.gullet(spine, [temple.Line(leg, 0, (0, 0.3, -1)) for leg in sh['legs'].values()])
    many = lambda n: n / S.LEVEL                                      # noqa: E731
    out = []

    def skin(field, step, tris, lines=(), eps=None, dear=None, M=None):
        g = S.mould(field, step, many(tris), None, 'scale', lines=lines, eps=eps, dear=dear, hold=0.12)
        if M is not None:
            g = g.xf(M)
        pick = g.K.reshape(-1, 3)[:, 0] > 0.5
        for mat, at in (('stone-scale-red', ~pick), ('stone-scale-gold', pick)):
            if at.any():
                T = g.L.reshape(-1, 3)[at]
                used, new = np.unique(T, return_inverse=True)
                out.append((mat, temple.strolled(S.Skin(g.V[used], new.reshape(-1, 3), np.tile((0.0, 1.0, 0.0), (len(T) * 3, 1)), np.zeros(len(T) * 3), None, 'scale'))))      # which way it faces dragon.js works out
    # the body: a sleeper's, slack: the ribs sunk on the stone, the haunch the highest of it, its near shoulder and thigh lying on the flank
    n = 6
    trunk = S.blend(0.05, *[S.path(spine.P[k * n:k * n + n + 1], list(spine.r[k * n:k * n + n + 1])) for k in range(len(sh['spine']) - 1)])
    c, h = spine.P[3 * n], spine.P[5 * n]
    more = [S.ell((c + spine.P[4 * n]) / 2 + (0, 0.02, 0), (0.40, 0.34, 0.33)), S.ell(h + (0.05, 0.04, 0.03), (0.38, 0.36, 0.34)), S.ell(c + (0.0, 0.08, 0.04), (0.26, 0.29, 0.30))]
    limbs = []
    for name, leg in sh['legs'].items():
        A, r = [np.array(p[:3]) for p in leg], [p[3] for p in leg]
        out_ = temple.unit(np.array([A[3][0] - A[2][0], 0, A[3][2] - A[2][2]]) + np.array([0, 0, 0.12]))
        across = np.cross((0, 1, 0), out_)
        toes = [S.path(line, [q * 0.9 for q in thick]) for line, thick in small_toes(A[3], out_, across, r[3])]
        limbs.append(S.blend(0.04, S.ell(A[0] * 0.7 + A[1] * 0.3, (r[0], r[0] * 1.05, r[0])), S.path(S.curve([A[0], A[1]], 4), S.along([r[0], r[1] * 0.85], 5)), S.ell(A[1], r[1] * 0.9),
                             S.path([A[1], A[2]], [r[1] * 0.8, r[2]]), S.cap(A[2], A[3], r[2], r[3]), *toes))
    for wing in sh['wings'].values():
        A, r = [np.array(p[:3]) for p in wing['arm']], [p[3] for p in wing['arm']]
        limbs.append(S.blend(0.04, S.path([A[0], A[1]], [r[0], r[1]]), S.path([A[1], A[2]], [r[1], r[2]]), S.ell(A[2], r[2] * 1.15)))
    skin(S.blend(0.07, trunk, *more, *limbs), 0.024, 800, [(gold, 1.0)], eps=0.024)
    # the head: the great one's, younger: a shorter snout, a rounder skull, the mouth shut
    young = H @ np.diag([1.10, 1.12, 0.88, 1.0])
    skin(S.blend(0.05, young_head(), young_jaw()), 0.045, 340, [(lambda P: -0.40 - P[:, 1], 1.0)], eps=0.04, dear=lambda P: 0.7 * (P[:, 2] > 0.2), M=young)

    def lay(mat, shapes, M=None):
        g = tkit.merge([geo(s) for s in shapes])
        out.append((mat, temple.hard(g if M is None else g.xf(M))))
    fins, u = [], 3.0
    high = [0.07, 0.12, 0.14, 0.13, 0.11, 0.10, 0.07, 0.05, 0.04]
    last = len(spine.P) - 1
    k = 0
    while u < last - 6:
        p, t, b, s, r = spine.at(u)
        tall = float(np.interp(u, np.linspace(0, last, len(high)), high)) * (0.75 + 0.5 * tkit.h('drake-%d' % k) / 96)
        long = 0.09 + 0.55 * tall
        fins.append(small_fin(p + b * r * (1.12 if 18 < u < 36 else 1.0), t, b, s, long, tall, 0.014 + 0.11 * r))
        u += long * 1.45 / max(0.01, np.linalg.norm(spine.P[min(last, int(u) + 1)] - spine.P[int(u)]))
        k += 1
    p, t, b, s, r = spine.at(last - 4)
    flat = temple.unit(np.cross(t, (0.1, 0.1, 1.0)))
    rings = [[tuple(p + t * x + flat * w), tuple(p + t * x + np.cross(flat, t) * th), tuple(p + t * x - flat * w * 0.85), tuple(p + t * x - np.cross(flat, t) * th)] for x, w, th in ((0, 0.02, 0.02), (0.05, 0.085, 0.010), (0.12, 0.060, 0.012), (0.17, 0.090, 0.008), (0.25, 0.045, 0.008), (0.38, 0.004, 0.002))]
    lay('stone-membrane', fins + [loft(rings)])
    horn, fans, eyes = [], [], []
    for sg in (-1, 1):
        m = lambda P: [(sg * x, y, z) for x, y, z in P]                # noqa: E731
        horn.append(tube(m(S.curve([(0.27, 0.40, -0.05), (0.42, 0.66, -0.45), (0.56, 0.80, -0.85), (0.60, 1.02, -1.12)], 1)), [0.17, 0.14, 0.09, 0.012], 5))
        horn.append(tube(m([(0.42, 0.10, -0.25), (0.66, 0.12, -0.52), (0.78, 0.24, -0.76)]), [0.10, 0.065, 0.01], 4))
        for j in range(4):
            z = 1.05 + 0.30 * j
            x = float(np.interp(z, (0.55, 1.2, 1.8, 2.36), (0.40, 0.35, 0.30, 0.16)))
            horn.append(tube(m([(x, -0.24, z), (x * 1.02, -0.37 - 0.05 * (j % 2), z)]), [0.045, 0.004], 3))
        for j, a in enumerate((42, 2)):
            one = temple.leaf(0.36, 0.09)
            for v in one.verts:
                v.co *= (0.80, 0.86)[j]
            turn(one, 'z', a - 90)
            fans.append(geo(one).xf(shift(sg * 0.40, -0.06, -0.12) @ rot('y', 56 if sg > 0 else 124)))
        eyes.append(geo(tkit.ball(0.135, (0, 0, 0), 1)).xf(shift(sg * 0.375, 0.235, 0.66) @ np.diag([0.75, 0.95, 1.35, 1.0])))
    for name, leg in sh['legs'].items():
        A = [np.array(p[:3]) for p in leg]
        out_ = temple.unit(np.array([A[3][0] - A[2][0], 0, A[3][2] - A[2][2]]) + np.array([0, 0, 0.12]))
        for line, thick in small_toes(A[3], out_, np.cross((0, 1, 0), out_), leg[3][3]):
            d = temple.unit(np.array(line[-1]) - line[-2])
            e = np.array(line[-1])
            horn.append(geo(tube([tuple(e), tuple(e + d * 0.035 + (0, -0.006, 0)), tuple(e + d * 0.060 + (0, -0.036, 0))], [0.017, 0.012, 0.002], 3)).xf(np.linalg.inv(young)))
    lay('stone-horn', horn, young)
    lay('stone-membrane', fans, young)
    lay('lit-eye', eyes, young)
    # the wings, shut: three fingers laid back from the wrist (of a name of their own, or the crest beside them would lift with them), the skin slack between them
    for wing in (sh['wings']['L'], sh['wings']['R']):
        S_, E, W = (np.array(p[:3]) for p in wing['arm'])
        root, fingers = np.array(wing['root']), []
        for k, tip in enumerate(wing['tips']):
            tip = np.array(tip)
            line = temple.bend(W, (W + tip) / 2 + np.array([0, 0.07 - 0.03 * k, 0.05 * (1 if wing is sh['wings']['L'] else -1)]), tip, 6)
            fingers.append(line)
            out.append(('stone-scale-teal', temple.hard(tube(line[::2] + [tip + temple.unit(line[-1] - line[-2]) * 0.09 + (0, -0.02, 0)], [0.036, 0.025, 0.018, 0.010, 0.002], 4))))
        for a, b_ in ((fingers[0], fingers[1]), (fingers[1], fingers[2])):
            out.append(('stone-wing', temple.sheet(a, b_, 0.16, 0.16, 6, 4)))
        out.append(('stone-wing', temple.sheet(fingers[2], temple.bend(W, E, root, 6), 0.10, 0.10, 6, 4)))
        out.append(('stone-horn', temple.hard(tube([tuple(W), tuple(W + (0.03, 0.07, 0.01)), tuple(W + (0.09, 0.09, 0.03))], [0.028, 0.018, 0.002], 4))))
    V = np.concatenate([g.V for _, g in out])
    lo = V.min(axis=0)
    cell = 186 * float((V.max(axis=0) - lo).max()) / 65534              # as temple.snapped(), a round number of the file's steps
    for _, g in out:
        g.V = lo + np.round((g.V - lo) / cell) * cell
    return out


def small_fin(p, t, b, s, long, high, thick):
    """temple.fin(), of four faces."""
    q = lambda x, y, z: tuple(p + t * x * long + b * y * high + s * z)      # noqa: E731
    return loft([[q(-0.42, -0.25, 0), q(0.0, -0.25, thick), q(0.5, -0.25, 0), q(0.0, -0.25, -thick)], [q(0.60, 1.0, 0), q(0.605, 0.995, 0.001), q(0.61, 0.99, 0), q(0.605, 0.995, -0.001)]])


def small_toes(paw, out, across, r):
    """Three toes before a paw, let down over what it lies on."""
    all_ = []
    for a, long in ((-0.55, 0.9), (0.0, 1.0), (0.55, 0.9)):
        d = math.cos(a) * out + math.sin(a) * across
        all_.append(([paw + 0.02 * d, paw + d * 0.10 * long + (0, 0.012, 0), paw + d * 0.18 * long + (0, -0.030, 0)], [r * 0.55, r * 0.50, r * 0.34]))
    return all_


# -- the birds

def dove():
    """[(part, material, Geo)]: a dove 0.33 m long, standing, facing +z, its feet at the origin."""
    e, q, b = sculpt.ell, sculpt.path, sculpt.blend
    many = lambda n: n / sculpt.LEVEL                                 # noqa: E731
    body = b(0.045, e((0, 0.108, -0.004), (0.058, 0.062, 0.108), (-22, 0, 0)), e((0, 0.124, 0.052), (0.053, 0.060, 0.056)))
    tail = q([(0, 0.088, -0.078), (0, 0.066, -0.150), (0, 0.052, -0.206)], [0.032, 0.036, 0.043], ((0, 1, 0.28), 0.15))
    neck = b(0.012, q([(0, 0.128, 0.058), (0, 0.160, 0.074), (0, 0.192, 0.087), (0, 0.214, 0.093)], [0.050, 0.040, 0.029, 0.0235]), e((0, 0.229, 0.101), (0.0220, 0.0235, 0.0275)), e((0, 0.225, 0.120), (0.0125, 0.0120, 0.0170)))
    bill = q([(0, 0.224, 0.133), (0, 0.2215, 0.150), (0, 0.2165, 0.158)], [0.0062, 0.0046, 0.0018])
    wing = b(0.004, e((0.055, 0.120, -0.014), (0.0155, 0.047, 0.088), (-16, 5, 0)), *[q([(0.061 - 0.003 * k, 0.127 - 0.016 * k, -0.040), (0.044 - 0.004 * k, 0.104 - 0.012 * k, -0.120 - 0.030 * (2 - k)), (0.016, 0.092 - 0.010 * k, -0.158 - 0.030 * (2 - k))], [0.014, 0.011, 0.0035], ((1, 0.25, 0), 0.45)) for k in range(3)])
    leg = b(0.0, q([(0.021, 0.066, 0.004), (0.023, 0.008, 0.012)], [0.0062, 0.0042]), *[q([(0.023, 0.005, 0.012), (0.023 + 0.016 * s, 0.0036, 0.043 - 0.006 * abs(s))], [0.0045, 0.0026]) for s in (-1, 0, 1)], q([(0.023, 0.005, 0.012), (0.023, 0.0036, -0.010)], [0.0042, 0.0026]))
    out = [(0, 'stone-fur-white', sculpt.mould(b(0.020, body, tail), 0.0080, many(190), eps=0.005)), (1, 'stone-fur-tan', sculpt.mould(neck, 0.0055, many(190), eps=0.004)), (1, 'stone-beak', sculpt.mould(bill, 0.0032, many(24))),
           (2, 'stone-fur-grey', sculpt.mould(sculpt.both(wing), 0.0072, many(190), eps=0.004)), (3, 'stone-beak', sculpt.mould(leg, 0.0032, many(84)))]
    for s in (-1, 1):
        out.append((1, 'stone-eye', geo(tkit.ball(0.0052, (s * 0.0188, 0.2335, 0.1085), 1))))
    return out


def hen():
    """[(part, material, Geo)]: a hen 0.42 m tall, facing +z, her feet at the origin."""
    e, q, b = sculpt.ell, sculpt.path, sculpt.blend
    many = lambda n: n / sculpt.LEVEL                                 # noqa: E731
    body = b(0.05, e((0, 0.206, 0.0), (0.090, 0.092, 0.140), (10, 0, 0)), e((0, 0.205, 0.075), (0.080, 0.086, 0.085)), e((0, 0.205, -0.070), (0.080, 0.090, 0.085)), q([(0, 0.240, -0.09), (0, 0.288, -0.150)], [0.062, 0.036]))
    skirt = sculpt.both(e((0.046, 0.128, -0.012), (0.036, 0.055, 0.046)))      # the feathered thighs
    wing = b(0.006, e((0.086, 0.222, 0.000), (0.021, 0.060, 0.100), (8, 3, 0)), *[q([(0.093, 0.222 - 0.024 * k, 0.0), (0.091 - 0.002 * k, 0.224 - 0.024 * k, -0.075), (0.066, 0.236 - 0.026 * k, -0.150 + 0.012 * k)], [0.018, 0.0165, 0.005], ((1, 0.1, 0), 0.40)) for k in range(4)])
    neck = b(0.016, q([(0, 0.232, 0.082), (0, 0.290, 0.124), (0, 0.345, 0.140), (0, 0.388, 0.146)], [0.066, 0.050, 0.034, 0.025]), e((0, 0.404, 0.153), (0.0225, 0.0245, 0.0310)))
    out = [(0, 'stone-fur-white', sculpt.mould(b(0.03, body, skirt), 0.0125, many(330), eps=0.008)), (0, 'stone-fur-grey', sculpt.mould(sculpt.both(wing), 0.0095, many(230), eps=0.005)),
           (1, 'stone-fur-tan', sculpt.mould(neck, 0.0085, many(250), eps=0.005))]
    H = shift(0, 0.402, 0.156)
    out += [(1, 'stone-fruit-red', plain(kit.comb(1.25)).xf(H)), (1, 'stone-beak', plain(kit.beak(), smooth=80).xf(H))]
    out += [(1, 'stone-eye', geo(tkit.ball(0.0050, (s * 0.0202, 0.410, 0.166), 1))) for s in (-1, 1)]
    out.append((2, 'stone-fur-black', plain(kit.plumes(1.30, 4)).xf(shift(0, 0.262, -0.118) @ rot('x', -16))))
    out.append((3, 'stone-beak', plain(kit.hen_leg(), smooth=80).xf(shift(0.042, 0.0, 0.004))))
    return out


def parted(name, parts):
    m = tkit.Model('roost-' + name)
    for part, mat, g in parts:
        m.parts.setdefault(('shell', mat), []).append(g.xf(shift(APART * part, 0, 0)))
    x, y, z = AT[name]
    return m, shift(x, y - GROUND, z), None, 'roost-%s@flyers' % name       # with an @, or polish/south/__init__.py makes it one with the street


def own(which):
    """[(Model, 4x4, layer or None, group)], as a district's own()."""
    if which == 'south':
        return [parted('dove', dove())]
    if which == 'west':
        return [parted('hen', hen())]
    if which != 'east':
        return []
    m = tkit.Model('roost-drake')
    for mat, g in drake():
        m.parts.setdefault(('shell', mat), []).append(g)
    x, y, z, yaw, size = drake_shape()['at']
    return [(m, place(x, y - GROUND, z, yaw, size), 'night', 'roost-drake@flyers')]
