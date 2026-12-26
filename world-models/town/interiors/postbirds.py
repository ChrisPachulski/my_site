# Who flies for the post (post.py): doves, awake or asleep, the one of them that carries a question, and after hours bats and small dragons. Each is set
# down through M, facing +z with its feet at the origin, and is moulded once however often it is laid.
import functools
import math

import numpy as np

import sculpt as S
import tkit
from tkit import TAU, ball, geo, loft, merge, prism, rot, shift, tube      # noqa: F401

COATS = ('postplume', 'postplume', 'postdusk')
once = functools.lru_cache(maxsize=None)


def moulded(field, step, tris, tint=None, eps=None, dear=None):
    """sculpt.mould() at all the triangles it asks for: these are met at arm's length."""
    level, S.LEVEL = S.LEVEL, 1.0
    out = S.mould(field, step, tris, None, 'skin', tint, eps=eps, dear=dear)
    S.LEVEL = level
    return out


def through(q, H):
    return q.through(H)


@once
def shapes(kind, fine, barred=False):
    """A dove: alert (0) or asleep with its head drawn in (1): (body, wings, legs, eyes, bill). fine: within reach (True), or looked in the eye (2).
    Her wings are one skin with her, and darker by its number where barred; but for the one that flies (2), who has hers apart."""
    e, q, b = S.ell, S.path, S.blend
    body = b(0.05, e((0, 0.108, 0.0), (0.060, 0.064, 0.108), (-20, 0, 0)), e((0, 0.122, 0.058), (0.054, 0.061, 0.056)))
    if kind == 0:                                                # her breast before her, and a neck that is plainly less than it
        body = b(0.018, b(0.030, body, e((0, 0.128, 0.080), (0.052, 0.050, 0.044))), q([(0, 0.152, 0.070), (0, 0.190, 0.078), (0, 0.218, 0.088)], [0.040, 0.0245, 0.0205]))
        H = shift(0, 0.232, 0.098)
    else:                                                        # puffed up, no neck at all, and its bill down on its breast
        body = b(0.026, body, e((0, 0.152, 0.056), (0.047, 0.040, 0.050)))
        H = shift(0.004, 0.193, 0.076) @ rot('y', 9) @ rot('x', 24)
    head = np.array(H)[:3, 3]
    skull = through(b(0.012, e((0, 0, 0), (0.0238, 0.0250, 0.0285)), e((0, -0.004, 0.020), (0.0125, 0.0115, 0.018))), H)
    tail = q([(0, 0.088, -0.080), (0, 0.066, -0.150), (0, 0.054, -0.200)], [0.034, 0.040, 0.046], ((0, 1, 0.28), 0.17))
    whole = b(0.020, b(0.010, body, skull), tail)
    legs = S.both(b(0.0, q([(0.021, 0.050, 0.010), (0.023, 0.008, 0.016)], [0.0065, 0.0050]), *[q([(0.023, 0.006, 0.016), (0.023 + 0.016 * s, 0.004, 0.046 - 0.006 * abs(s))], [0.0050, 0.0030]) for s in (-1, 0, 1)], q([(0.023, 0.006, 0.016), (0.023, 0.004, -0.006)], [0.0045, 0.0030])))
    bill = merge([geo(tube([(0, -0.004, 0.030), (0, -0.0055, 0.044), (0, -0.0085, 0.054), (0, -0.0135, 0.0595)], [0.0062, 0.0048, 0.0036, 0.0010], 6)), geo(ball(0.0048, (0, 0.0006, 0.0375), 1, (1.25, 0.7, 1.2)))]).xf(H)
    eyes = merge([geo(ball(0.0046, (s * 0.0190, 0.0056, 0.0118), 1)).xf(H) for s in (-1, 1)]) if kind == 0 else merge([geo(tube([(s * 0.0228, 0.0055, 0.0050), (s * 0.0232, 0.0025, 0.0105), (s * 0.0212, 0.0040, 0.0160)], 0.0011, 3)).xf(H) for s in (-1, 1)])
    near = lambda P: np.clip(1.2 - np.linalg.norm(P - head.astype(np.float32), axis=1) / 0.05, 0, 1) * 0.6      # noqa: E731
    # Its tail's end is darker, and its throat has a sheen: places on the ramp, 0 to 1.
    tint = lambda P: np.clip(0.9 * S.smin(np.zeros(len(P)) + 1.0, (-P[:, 2] - 0.150) / 0.030, 0.2), 0, 1) + 0.45 * np.exp(-((P[:, 1] - 0.168) / 0.018) ** 2) * (P[:, 2] > 0.02)      # noqa: E731
    if fine == 2:
        return moulded(whole, 0.0048, 1080, tint, 0.005, near), moulded(wings(), 0.0058, 420, lambda P: 0.12 + 0.24 * bars(P), 0.004), moulded(legs, 0.0042, 92), eyes, bill
    wing_ = wings()
    one = b(0.0035, whole, wing_)

    def coat(P):
        """As tint, and over the wings their own: a pale grey back with two bars, or on a white bird only the bars, faintly."""
        P = P.astype(np.float32)
        out = whole.d(P) - wing_.d(P)                             # over a wing it is so far to her body
        on, rim = np.clip(0.35 + out / 0.0022, 0, 1), np.exp(-((out - 0.0004) / 0.0016) ** 2) * (P[:, 1] > 0.07) * (P[:, 2] < 0.06)
        return np.clip(tint(P) * (1 - on) + on * (0.925 + 0.075 * bars(P) if barred else 0.20 + 0.42 * bars(P)) + 0.30 * rim, 0, 1)
    return moulded(one, 0.0056 if fine else 0.0090, 600 if fine else 165, coat, 0.0045, near if fine else None), None, moulded(legs, 0.0042, 92 if fine else 26), eyes if fine else None, bill


def wings():
    """Both of them, folded: a shoulder and three rows of long feathers, crossed over the tail."""
    e, q, b = S.ell, S.path, S.blend
    return S.both(b(0.004, e((0.051, 0.119, -0.014), (0.0180, 0.044, 0.086), (-16, 3, 15)), *[q([(0.060 - 0.004 * k, 0.126 - 0.016 * k, -0.040), (0.040 - 0.004 * k, 0.104 - 0.012 * k, -0.120 - 0.030 * (2 - k)), (0.022, 0.096 - 0.010 * k, -0.150 - 0.034 * (2 - k))], [0.014, 0.011, 0.004], ((1, 0.25, 0), 0.45)) for k in range(3)]))


def bars(P):
    """Two dark bars across a folded wing, and its tips."""
    along = P[:, 2] + 0.45 * (P[:, 1] - 0.10)
    return np.clip(np.exp(-((along + 0.055) / 0.0075) ** 2) + np.exp(-((along + 0.088) / 0.0085) ** 2) + np.clip((-P[:, 2] - 0.155) / 0.02, 0, 1), 0, 1)


def dove(room, M, kind, coat=0, fine=True, to='still'):
    """coat: white (0), white with barred wings (1), dusk (2). With fine=2 without her wings: folded() and wing() are those."""
    body, _, legs, eyes, bill = shapes(kind, fine, coat == 1)
    paint = COATS[coat]
    room.add(paint, body, M, to=to, soft=True)
    room.add('postrose', legs, M, to=to)
    if fine:
        room.add('horn', bill, M, to=to)
    if eyes is not None:
        room.add('touch', eyes, M, to=to)


def folded(room, M, to):
    room.add('postplume', shapes(0, 2)[1], M, to=to, soft=True)


def wing(s):
    """One spread wing, its root at the origin, out along s x: the arm, ten long feathers fanned from it and eight short ones behind."""
    out = []
    for k in range(17):
        t = k / 16
        root = np.array([0.012 + 0.155 * min(1.0, t * 1.15), 0.010 * math.sin(math.pi * t), 0.016 - 0.010 * t])
        a = math.radians(4 + 82 * t ** 1.45)                     # from straight back at the body to nearly straight out at the tip
        long = 0.100 + 0.085 * math.sin(math.pi * min(1.0, 0.12 + 0.80 * t)) + 0.03 * t
        w = 0.0155 - 0.003 * t
        d, n = np.array([math.sin(a), -0.10 * t, -math.cos(a)]), np.array([math.cos(a), 0, math.sin(a)])
        lift = np.array([0, 0.0018 * (k % 2) - 0.0004 * k, 0])
        rows = [[tuple(root + lift + d * long * u + n * w * q * side + np.array([0, 0.0030 * (1 - abs(side)) - 0.012 * u * u, 0])) for side in (-1, 0, 1)] for u, q in ((0.0, 0.7), (0.45, 1.0), (0.85, 0.85), (1.0, 0.12))]
        V = [p for row in rows for p in row]
        L = [i for r in range(3) for c in range(2) for i in (r * 3 + c, r * 3 + c + 1, r * 3 + c + 4, r * 3 + c + 3)]
        g = tkit.Geo(np.array(V), np.array(L), np.full(6, 4))
        out += [g, tkit.Geo(g.V - [0, 0.0012, 0], np.array(L).reshape(-1, 4)[:, ::-1].ravel(), g.C)]
    arm = tube([(0, 0, 0.012), (0.060, 0.016, 0.030), (0.120, 0.014, 0.022), (0.175, 0.004, 0.0)], [0.017, 0.0145, 0.0105, 0.004], 7)
    out.append(geo(arm))
    g = merge(out)
    return g if s > 0 else g.mirrored('x')


def quill():
    """A pen: a feather on its bare shaft, standing on y = 0."""
    vane = [(0.0, 0.055), (0.013, 0.075), (0.016, 0.115), (0.013, 0.165), (0.0, 0.205), (-0.009, 0.165), (-0.011, 0.115), (-0.008, 0.075)]
    return [prism(vane, -0.0008, 0.0008, 'z'), tube([(0, 0, 0), (0, 0.10, 0.0), (0.001, 0.20, 0)], [0.0018, 0.0015, 0.0006], 5)]


@once
def dragon():
    """One no longer than a hand and a half, sat up like a cat, its tail round its feet: (hide, horns, eyes)."""
    e, q, b = S.ell, S.path, S.blend
    body = b(0.03, e((0, 0.062, -0.010), (0.044, 0.056, 0.056)), e((0, 0.105, 0.022), (0.034, 0.044, 0.034)))
    neck = q([(0, 0.130, 0.030), (0, 0.170, 0.030), (0, 0.196, 0.044)], [0.024, 0.018, 0.017])
    head = b(0.010, e((0, 0.208, 0.056), (0.022, 0.019, 0.024)), e((0, 0.200, 0.084), (0.0135, 0.0105, 0.020)))
    tail = q(S.curve([(0, 0.030, -0.055), (0.060, 0.014, -0.045), (0.074, 0.011, 0.020), (0.030, 0.009, 0.066), (-0.026, 0.008, 0.066)], 4), S.along([0.022, 0.014, 0.010, 0.006, 0.002], 17))
    limbs = S.both(b(0.008, q([(0.026, 0.085, 0.036), (0.028, 0.040, 0.046), (0.027, 0.006, 0.050)], [0.013, 0.009, 0.008]), q([(0.027, 0.006, 0.050), (0.028, 0.005, 0.066)], [0.009, 0.005]), e((0.038, 0.036, -0.004), (0.018, 0.034, 0.036))))
    wing_ = S.both(b(0.004, *[q([(0.030, 0.120, -0.006), (0.056 + 0.004 * k, 0.092 - 0.012 * k, -0.050 - 0.010 * k), (0.040 + 0.004 * k, 0.040 - 0.008 * k, -0.074 - 0.006 * k)], [0.008, 0.012, 0.003], ((1, 0, 0.3), 0.35)) for k in range(3)]))
    f = b(0.012, body, neck, head, tail)
    f = b(0.006, f, limbs, wing_, *[q([(0, 0.150 - 0.026 * k, 0.008 - 0.020 * k), (0, 0.166 - 0.026 * k, -0.006 - 0.022 * k)], [0.006, 0.001]) for k in range(4)])
    hide = moulded(f, 0.0062, 350, lambda P: np.clip(0.15 + 4.2 * P[:, 1], 0, 1), 0.004, lambda P: np.clip(1.2 - np.linalg.norm(P - np.array([0, 0.205, 0.066], dtype=np.float32), axis=1) / 0.045, 0, 1) * 0.6)
    horns = [geo(tube([(s * 0.012, 0.222, 0.046), (s * 0.020, 0.238, 0.030), (s * 0.026, 0.246, 0.008)], [0.0052, 0.0036, 0.0008], 5)) for s in (-1, 1)]
    return hide, horns, [geo(ball(0.0044, (s * 0.0190, 0.213, 0.066), 1)) for s in (-1, 1)]


def wyrmling(room, M, coat=0, to='still'):
    hide, horns, eyes = dragon()
    room.add(('postember', 'postleaf', 'postslate')[coat % 3], hide, M, to=to, soft=True)
    room.add('horn', horns, M, to=to)
    room.add('eye', eyes, M, to=to)


@once
def hanging():
    """A bat asleep, head down from the origin, wrapped in its wings."""
    e, q, b = S.ell, S.path, S.blend
    body = b(0.012, e((0, -0.075, 0), (0.026, 0.048, 0.022)), e((0, -0.128, 0.006), (0.019, 0.018, 0.018)), q([(0, -0.132, 0.016), (0, -0.136, 0.030)], [0.010, 0.006]))
    ears = S.both(q([(0.010, -0.138, 0.002), (0.018, -0.162, 0.000)], [0.009, 0.002], ((0, 0, 1), 0.5)))
    cloak = S.both(b(0.003, *[q([(0.012 + 0.008 * k, -0.020, -0.004 + 0.012 * k), (0.026 + 0.003 * k, -0.075, 0.008 + 0.010 * k), (0.008, -0.118 + 0.006 * k, 0.022 + 0.003 * k)], [0.006, 0.013, 0.004], ((0.6, 0, 1), 0.4)) for k in range(3)]))
    feet = S.both(q([(0.010, -0.030, 0), (0.010, 0.002, 0)], [0.005, 0.003]))
    return moulded(b(0.004, body, ears, cloak, feet), 0.0075, 88, lambda P: np.clip(-P[:, 1] / 0.16, 0, 1), 0.004)


def bat(room, M):
    room.add('postbat', hanging(), M, soft=True)
