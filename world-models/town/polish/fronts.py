# The shop fronts' dressing on the piazza: awnings, hanging signs, lanterns on their brackets, the strings of lamps, the street's
# shrines, and the shops as they are seen from the street. No two awnings are alike, no two shops sell the same.
#
# Almost everything here is a prototype laid by matrix (lay()), so that what costs a visitor bytes is how many kinds of thing there
# are, not how many things. The smithy's room is detail.py's still.
import math

import bpy  # noqa: F401
import numpy as np

import buildings
import detail
import flora
import layout
import parts
import props
import sculpt
import tkit
from polish import market, square
from tkit import TAU, ball, block, box, cone, geo, join, lathe, loft, merge, move, place, prism, rot, shift, tube, turn

kit = tkit.kit
_awning, _sign, _shrine, _counter, _shops, _once = parts.awning, props.hanging_sign, detail.street_shrine, detail.shop_counter, detail.shops, layout.once      # what these take the place of
GLAZE = ('stone-glaze-green', 'stone-glaze-blue', 'stone-glaze-honey', 'stone-glaze-red')
DYED = detail.DYED


class Often(list):
    """Matrices that count as many: export_site.py then keeps a piece one house has once as itself, and finds it is the one the next house has."""

    def __len__(self):
        return max(2, list.__len__(self))


def lay(m, mat, g, mats, layer='shell'):
    """One shape set down through each 4x4 in the model's frame."""
    if mats:
        s = tkit.scatter(geo(g), mats)
        s.mats = Often(s.mats)
        m.add(mat, s, layer)


def sized(x=1.0, y=1.0, z=1.0):
    return np.diag([x, y, z, 1.0])


def sheet(fn, nu, nv, thick=0.008, s=(0.0, 1.0), t=(0.0, 1.0)):
    """Cloth: a surface fn(s, t) given two sides and an edge all round. Its way up is the one fn gives; it is thick on both sides of it."""
    S, T = np.linspace(*s, nu + 1), np.linspace(*t, nv + 1)
    P = np.array([[fn(a, b) for b in T] for a in S], dtype=np.float64)
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    V = np.concatenate([(P + N * thick / 2).reshape(-1, 3), (P - N * thick / 2).reshape(-1, 3)])
    w, n = nv + 1, (nu + 1) * (nv + 1)
    F = []
    for i in range(nu):
        for k in range(nv):
            a, b, c, d = i * w + k, (i + 1) * w + k, (i + 1) * w + k + 1, i * w + k + 1
            F += [(a, b, c, d), (n + d, n + c, n + b, n + a)]
    rim = [i * w for i in range(nu)] + [nu * w + k for k in range(nv)] + [i * w + nv for i in range(nu, 0, -1)] + [k for k in range(nv, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        F.append((b, a, n + a, n + b))
    return tkit.Geo(V, np.array(F, dtype=np.int64).ravel(), np.full(len(F), 4, dtype=np.int64))


def torus(R, r, n=12, k=5, squash=1.0):
    """A ring about the z axis."""
    V = [((R + r * math.cos(TAU * j / k)) * math.cos(TAU * i / n), (R + r * math.cos(TAU * j / k)) * math.sin(TAU * i / n) * squash, r * math.sin(TAU * j / k)) for i in range(n) for j in range(k)]
    F = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(F, dtype=np.int64).ravel(), np.full(len(F), 4, dtype=np.int64))


def soft(g, angle=80.0):
    """A shape shaded round over every edge duller than angle, where the builder's own limit is 38 degrees: a clove of garlic in six sides."""
    g = geo(g)
    F, i = [], 0
    for c in g.C:
        F += [(g.L[i], g.L[i + k], g.L[i + k + 1]) for k in range(1, c - 1)]
        i += c
    F = np.array(F, dtype=np.int64)
    A = np.cross(g.V[F[:, 1]] - g.V[F[:, 0]], g.V[F[:, 2]] - g.V[F[:, 0]])
    U = A / np.maximum(np.linalg.norm(A, axis=1), 1e-12)[:, None]
    at = {}
    for f, t in enumerate(F):
        for v in t:
            at.setdefault(int(v), []).append(f)
    N = np.array([A[[k for k in at[int(v)] if U[k] @ U[f] > math.cos(angle * tkit.RAD)]].sum(axis=0) for f, t in enumerate(F) for v in t])
    return sculpt.Skin(g.V, F, N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None], np.zeros(F.size), ((0.0, 0.0, 0.0),), 'flat')


def slack(a, b, sag, n=6):
    """A rope's points between two hooks."""
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    return [tuple(a + (b - a) * i / n - np.array([0, sag * 4 * (i / n) * (1 - i / n), 0])) for i in range(n + 1)]


def spiral(cx, cy, r0, r1, a0, turns, n=12):
    """A scroll's points: from radius r0 at bearing a0 (degrees) in to r1."""
    out = []
    for i in range(n + 1):
        a, r = math.radians(a0) + TAU * turns * i / n, r0 + (r1 - r0) * i / n
        out.append((0.0, cy + r * math.sin(a), cx + r * math.cos(a)))
    return out


_made = {}


def proto(key, fn):
    """A shape made once."""
    if key not in _made:
        _made[key] = geo(fn())
    return _made[key]


# -- awnings

STYLE = {('row-west', i): k for i, k in enumerate(('fringe', 'slung', 'drawn', 'patched', 'striped', 'bordered'))}
CLOTH = {'slung': 'stone-cloth-cream', 'drawn': 'stone-cloth-red', 'striped': 'stone-cloth-blue'}      # the west row's own: linen undyed, rust, a blue; the rest as the street has them
EDGE = {'fringe': 'straight', 'slung': None, 'drawn': 'scallop', 'patched': 'tongue', 'striped': 'scallop', 'bordered': 'dagged', 'cream': 'tongue'}


def hem(kind, x, n):
    """How far a valance hangs at x (0 to 1 along a length with n tongues)."""
    u = (x * n) % 1.0
    if kind == 'scallop':
        return 0.150 + 0.085 * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2))
    if kind == 'tongue':
        return 0.125 + 0.125 * min(1.0, 2.4 * (0.5 - abs(u - 0.5)) ** 0.8)
    if kind == 'dagged':
        return 0.135 + 0.23 * (0.5 - abs(u - 0.5))
    return 0.185


def valance(kind, trim=False, n=3, long=0.95):
    """A length of valance, sewn in one piece: it hangs in shallow folds, and its ends meet the next length's."""
    def fn(s, t):
        d = hem(kind, s, n) if 0.0001 < s < 0.9999 else hem(kind, 0.0, n)
        fold = 0.017 * math.sin(TAU * 2 * s) + 0.010 * math.sin(TAU * 5 * s)
        return (long * (s - 0.5), -d * t, fold * t ** 1.3 + 0.010 * t)
    cols = n * 5 if kind != 'straight' else 10
    return sheet(fn, cols, 1, 0.017, t=(0.89, 1.0)) if trim else sheet(fn, cols, 1, 0.009)


def tassels(n=11, long=0.95):
    """A length of fringe: knotted threads, no two hanging alike."""
    r = tkit.rng('fringe')
    out = []
    for k in range(n):
        x, d = long * ((k + 0.5) / n - 0.5) + 0.01 * (r.random() - 0.5), 0.085 + 0.03 * r.random()
        z = 0.017 * math.sin(TAU * 2 * (k + 0.5) / n) + 0.010
        a = move(lathe([(0, 0.004), (0.010, -0.014), (0.006, -0.026), (0.013, -d), (0, -d)], 4), x, -0.183, z)
        out.append(turn(a, 'z', 7 * (r.random() - 0.5), (x, -0.183, z)))
    return join(*out)


def pole(kind):
    """A turned pole, 2.93 m from its socket to the rail."""
    if kind:
        prof = [(0.030, 0.10), (0.044, 0.12), (0.046, 0.30), (0.052, 0.34), (0.052, 0.37), (0.040, 0.40), (0.043, 1.20), (0.040, 2.05), (0.037, 2.55), (0.046, 2.59), (0.046, 2.63), (0.036, 2.67), (0.034, 2.99), (0, 2.99)]
    else:
        prof = [(0.030, 0.10), (0.045, 0.12), (0.047, 0.62), (0.040, 0.66), (0.054, 0.70), (0.054, 0.74), (0.040, 0.79), (0.044, 1.05), (0.041, 1.95), (0.036, 2.02), (0.047, 2.06), (0.036, 2.11), (0.036, 2.99), (0, 2.99)]
    return lathe(prof, 12)


def finial(kind):
    if kind:                                                            # a pine cone, its scales in rings
        return lathe([(0, 0), (0.030, 0), (0.034, 0.012), (0.018, 0.026), (0.036, 0.040), (0.047, 0.066), (0.040, 0.070), (0.043, 0.094), (0.034, 0.098), (0.034, 0.120), (0.024, 0.124), (0, 0.166)], 10)
    return lathe([(0, 0), (0.032, 0), (0.036, 0.010), (0.022, 0.022), (0.014, 0.034), (0.034, 0.054), (0.041, 0.078), (0.034, 0.102), (0.012, 0.120), (0, 0.205)], 10)


def shoe():
    """A pole's iron foot: a plate on four bolts, and a socket the pole stands in."""
    out = [block(-0.082, 0.082, -0.01, 0.012, -0.082, 0.082, bevel=0.005), lathe([(0.066, 0.010), (0.056, 0.036), (0.053, 0.150), (0.060, 0.156), (0.060, 0.172), (0.044, 0.174)], 12)]
    out += [cone(0.012, 0.010, (sx * 0.064, 0.011, sz * 0.064), 6) for sx in (-1, 1) for sz in (-1, 1)]
    return join(*out)


def lashing():
    """Three turns of rope and the end left hanging."""
    turns = [turn(tkit.to_bm(torus(0.044, 0.0095, 9, 3)), 'x', 90 + 7 * (-1) ** k) for k in range(3)]
    for k, b in enumerate(turns):
        move(b, 0, 0.0155 * k, 0)
    return join(*turns, tube([(0.044, 0.01, 0.0), (0.054, -0.05, 0.012), (0.049, -0.13, 0.004), (0.055, -0.19, 0.010)], [0.007, 0.006, 0.006, 0.009], 4))


def hank():
    """A coil of spare rope hung on a cleat."""
    r = tkit.rng('hank')
    loops = []
    for k in range(3):
        t = tkit.to_bm(torus(0.060 + 0.008 * k, 0.0075, 12, 3, 1.75 + 0.12 * r.random()))
        turn(t, 'y', 14 * (r.random() - 0.5))
        loops.append(move(turn(t, 'z', 8 * (r.random() - 0.5)), 0.004 * (k - 1.5), -0.11 - 0.006 * k, 0.010 * (k - 1.5)))
    return join(*loops, move(tkit.to_bm(torus(0.016, 0.007, 7, 3, 2.0).xf(rot('y', 90))), 0, -0.02, 0))


def skin(s, t):
    """The cloth of every awning that is simply stretched, a metre wide and a metre out from the wall, as it sags of its own weight."""
    long = math.sin(math.pi * min(1.0, t))
    return (s - 0.5, -(0.13 * long * (0.75 + 0.25 * math.sin(math.pi * s)) + 0.018 * math.sin(9.0 * s + 0.7 + 1.5 * t) * long + 0.011 * math.sin(23.0 * s + 2.0) * (0.35 + t)), t)


def awning(m, M, u, w, y, out=2.2, drop=0.75, layer='day', mat='stone-cloth-violet', poles=True, seed=0, scallop=True):
    """A shop's awning, each its own way: see STYLE. The poles stand where plan.js has them."""
    if m.name not in detail.FRONTS:
        return _awning(m, M, u, w, y, out, drop, layer, mat, poles, seed, scallop)
    kind = STYLE.get(tuple(seed), 'cream')
    mat = CLOTH.get(kind, mat)
    r = tkit.rng(('awning', seed))
    M = np.array(M)
    B = M @ shift(u, 0, 0)
    front, reach, half = y - drop, out - 0.03, w / 2
    ph, dip = [TAU * r.random() for _ in range(4)], 0.10 + 0.05 * r.random()
    ropes = 4 if kind == 'slung' else 3
    deep = {'fringe': 0.75, 'patched': 1.45, 'striped': 1.05, 'bordered': 0.85, 'cream': 1.2}.get(kind, 1.0)
    K = shift(0, y - 0.012, 0.03) @ rot('x', math.degrees(math.atan2(drop, reach - 0.03))) @ sized(w, deep, math.hypot(drop, reach - 0.03))      # skin() let out to this awning's width, and down from the wall to its rail

    def cloth(s, t):
        """The awning's cloth: s across, t from the wall to the rail."""
        if kind not in ('slung', 'drawn'):
            return tuple((K @ np.array([*skin(s, t), 1.0]))[:3])
        x, long = w * (s - 0.5), math.sin(math.pi * min(1.0, t))
        low = dip * long * (0.75 + 0.25 * math.sin(math.pi * s)) + 0.016 * math.sin(9.0 * s + ph[0] + 1.5 * t) * long + 0.010 * math.sin(23.0 * s + ph[1]) * (0.35 + t)
        z = 0.03 + (reach - 0.03) * t
        if kind == 'slung':                                             # it hangs between its ropes, and its front edge with it
            belly = abs(math.sin(math.pi * ropes * s)) ** 0.8
            low += (0.05 + 0.13 * long + 0.10 * t ** 4) * belly
        elif kind == 'drawn':                                           # pushed half back along the ropes, in folds
            run = 0.52 * t
            low = (0.13 + 0.05 * math.sin(5 * s + ph[2]) + 0.03 * math.sin(17 * s + 9 * t)) * (0.5 - 0.5 * math.cos(TAU * 3.0 * t)) + 0.02 * math.sin(math.pi * s * 3) ** 2
            return (x, y - drop * run - low - 0.012, 0.03 + (reach - 0.03) * (run + 0.030 * math.sin(TAU * 6 * t)))
        return (x, y - drop * t - low - 0.012, z)
    nv = 12 if kind == 'drawn' else 4
    if kind in ('slung', 'drawn'):
        m.add(mat, merge([sheet(cloth, 32 if kind == 'slung' else 7, nv, 0.010)] + [sheet(cloth, 1, nv, 0.020, s=(s - 0.0022, s + 0.0022)) for s in (0.25, 0.5, 0.75)]).xf(B), layer)
    else:
        body = B @ K
        lay(m, mat, proto('skin', lambda: sheet(skin, 16, 5, 0.010)), [body], layer)
        lay(m, mat, proto('seams', lambda: merge([sheet(skin, 1, 5, 0.018, s=(s - 0.0022, s + 0.0022)) for s in (0.2, 0.4, 0.6, 0.8)] + [sheet(skin, 1, 5, 0.018, s=q) for q in ((0.0, 0.006), (0.994, 1.0))])), [body], layer)
        if kind in ('striped', 'cream'):
            lay(m, 'stone-cloth-cream' if kind == 'striped' else 'stone-cloth-red', proto(('stripes', kind), lambda: merge([sheet(skin, 1, 5, 0.0165, s=(c - 0.028, c + 0.028)) for c in ((0.115, 0.3, 0.5, 0.7, 0.885) if kind == 'striped' else (0.08, 0.20, 0.80, 0.92))])), [body], layer)
        elif kind == 'bordered':
            lay(m, 'stone-cloth-ochre', proto('border', lambda: merge([sheet(skin, 1, 5, 0.0165, s=q) for q in ((0.012, 0.045), (0.955, 0.988))] + [sheet(skin, 16, 1, 0.0165, s=(0.012, 0.988), t=(0.90, 0.97))])), [body], layer)
    if kind == 'patched':                                               # mended, more than once, with what there was
        stitch, at = proto('stitch', lambda: box(0.040, 0.007, 0.007, bevel=0)), []
        for s0, s1, t0, t1, what in ((0.13, 0.215, 0.60, 0.88, 'stone-cloth-blue'), (0.60, 0.71, 0.34, 0.62, 'stone-cloth-teal'), (0.655, 0.75, 0.54, 0.80, 'stone-cloth-red'), (0.40, 0.45, 0.80, 0.97, 'stone-cloth-cream')):
            m.add(what, sheet(cloth, 2, 2, 0.034 if what != 'stone-cloth-red' else 0.038, s=(s0, s1), t=(t0, t1)).xf(B), layer)
            es, et = 0.032 / w, 0.032 / out                                  # its edges turned in and bound with tape
            m.add('stone-cloth-brown' if what == 'stone-cloth-cream' else 'stone-cloth-cream', merge([sheet(cloth, 1, 2, 0.044, s=q, t=(t0, t1)) for q in ((s0, s0 + es), (s1 - es, s1))] + [sheet(cloth, 2, 1, 0.042, s=(s0, s1), t=q) for q in ((t0, t0 + et), (t1 - et, t1))]).xf(B), layer)
            for a, b, c, d in ((s0, t0, s1, t0), (s1, t0, s1, t1), (s0, t1, s1, t1), (s0, t0, s0, t1)):
                n = max(3, int(math.hypot((c - a) * w, (d - b) * out) / 0.13))
                for j in range(n):
                    s, t = a + (c - a) * (j + 0.5) / n, b + (d - b) * (j + 0.5) / n
                    p = np.array(cloth(s, t))
                    for up in (-0.024,):
                        at.append(B @ shift(*(p + [0, up, 0])) @ rot('y', 35 + 30 * r.random() + (0 if a == c else 90)))
        lay(m, 'stone-cloth-cream', stitch, at, layer)
    # the front edge
    rows = 6
    span = (w - 0.02) / rows
    along = [B @ shift(-half + 0.01 + span * (k + 0.5), front - 0.012, reach + 0.036) @ sized(span / 0.95, 0.94 + 0.12 * r.random(), 1) for k in range(rows)]
    if kind == 'drawn':
        z = cloth(0.5, 1.0)[2]
        along = [B @ shift(-half + 0.01 + span * (k + 0.5), y - drop * 0.52 - 0.03, z + 0.01) @ sized(span / 0.95, 1, 1) for k in range(rows)]
    edge = EDGE[kind]
    if edge:
        lay(m, mat, proto(('valance', edge), lambda: valance(edge)), along, layer)
        lay(m, {'fringe': 'stone-cloth-ochre', 'drawn': 'stone-cloth-cream', 'patched': 'stone-cloth-ochre', 'striped': 'stone-cloth-cream', 'bordered': 'stone-cloth-ochre', 'cream': 'stone-cloth-red'}[kind], proto(('trim', edge), lambda: valance(edge, True)), along, layer)
        if kind == 'fringe':
            lay(m, 'stone-cloth-ochre', proto('tassels', tassels), along, layer)
    else:                                                               # it scoops between its ropes, and a hem of its own goes with it
        m.add(mat, sheet(lambda s, t: tuple(np.array(cloth(s, 1.0)) + [0, -(0.13 + 0.03 * math.sin(40 * s)) * t, 0.05 + (0.02 + 0.012 * math.sin(31 * s)) * t]), 32, 1, 0.010).xf(B), layer)
        m.add('stone-cloth-cream', sheet(lambda s, t: tuple(np.array(cloth(s, 1.0)) + [0, -(0.13 + 0.03 * math.sin(40 * s)) * t, 0.05 + (0.02 + 0.012 * math.sin(31 * s)) * t]), 32, 1, 0.016, t=(0.80, 0.90)).xf(B), layer)
    # what holds it: an iron rod on the wall with rings, ropes under it, a rail on two poles
    ring = proto('ring', lambda: torus(0.030, 0.0065, 5, 3))
    rod = [tube([(-half - 0.03, y - 0.004, 0.045), (half + 0.03, y - 0.004, 0.045)], 0.011, 6)]
    for k in range(4):
        x = -half + 0.06 + (w - 0.12) * k / 3
        rod += [block(x - 0.022, x + 0.022, y - 0.05, y + 0.045, -0.01, 0.012, bevel=0), tube([(x, y - 0.02, 0.0), (x, y - 0.026, 0.045), (x, y - 0.002, 0.060)], 0.008, 4)]
    lay(m, 'stone-iron', join(*rod), [B], layer)
    lay(m, 'stone-iron', ring, [B @ shift(-half + 0.1 + (w - 0.2) * (k + 0.25 * (r.random() - 0.5)) / 8, y - 0.022, 0.045) @ rot('y', 90 + 24 * (r.random() - 0.5)) for k in range(9)], layer)
    under = [-half + 0.08 + (w - 0.16) * k / ropes for k in range(ropes + 1)] if kind in ('slung', 'drawn') else [-half * 0.42, half * 0.38]
    m.add('stone-rope', merge([geo(tube(slack((x, y - 0.03, 0.05), (x, front - 0.01, reach), 0.02 if kind in ('slung', 'drawn') else 0.14 * deep + 0.04, 3 if kind in ('slung', 'drawn') else 5), 0.009, 4)) for x in under]).xf(B), layer)
    if kind == 'drawn':                                                 # the rings it runs on, bunched where it was left
        lay(m, 'stone-iron', ring, [B @ shift(x, y - drop * 0.52 * (j + 0.5) / 4 - 0.022, reach * 0.52 * (j + 0.5) / 4 + 0.03) @ rot('x', 20) for x in under for j in range(4)], layer)
        m.add('stone-rope', geo(tube(kit.spline([(half * 0.52, front - 0.03, reach), (half * 0.522, front - 0.4, reach + 0.012), (half * 0.518, front - 0.80, reach + 0.004), (half * 0.520, front - 0.90, reach + 0.006)], 2), [0.0075] * 5 + [0.013, 0.010], 5)).xf(B), layer)
    if not poles:
        return None
    wood = 'stone-wood-worn' if kind in ('slung', 'patched') else 'stone-timber'
    rail = [(-half - 0.09, front + 0.006, reach), (-half * 0.4, front - 0.010, reach), (half * 0.35, front - 0.014, reach), (half + 0.09, front + 0.004, reach)]
    lay(m, wood, tube(rail, [0.027, 0.030, 0.029, 0.026], 10), [B], layer)
    lay(m, 'stone-bronze', proto('knob', lambda: turn(lathe([(0, -0.02), (0.030, -0.02), (0.034, 0.0), (0.024, 0.012), (0.034, 0.030), (0, 0.060)], 10), 'z', -90)), [B @ shift(half + 0.09, front, reach), B @ shift(-half - 0.09, front, reach) @ rot('y', 180)], layer)
    turned = kind in ('fringe', 'drawn', 'bordered', 'striped')
    feet = (1,) if tuple(seed)[:1] == ('bakery',) else (-1, 1)            # the oven's dome is where the bakery's other pole would stand: that corner hangs from the wall by its rope
    stand = [B @ shift(s * (half - 0.08), 0, reach) @ rot('y', 40 * r.random()) for s in feet]
    lay(m, wood, proto(('pole', turned), lambda: pole(turned)), stand, layer)
    lay(m, 'stone-iron', proto('shoe', shoe), [B @ shift(s * (half - 0.08), 0, reach) for s in feet], layer)
    lay(m, 'stone-bronze' if turned else 'stone-iron', proto(('finial', turned), lambda: finial(turned)), [S @ shift(0, 2.985, 0) for S in stand], layer)
    lay(m, 'stone-rope', proto('lashing', lashing), [S @ shift(0, front - 0.035, 0) @ rot('y', 200 * r.random()) for S in stand], layer)
    lay(m, 'stone-rope', proto('loop', lambda: torus(0.036, 0.0070, 5, 3).xf(rot('y', 78))), [B @ shift(x, front - 0.006, reach) for x in ([v + 0.05 * (r.random() - 0.5) for v in under for _ in range(2)] if kind in ('slung', 'drawn') else [-half + 0.22 + (w - 0.44) * (k + 0.3 * r.random()) / 7 for k in range(8)])], layer)
    side = -1 if r.random() < 0.5 and len(feet) == 2 else 1
    lay(m, 'stone-rope', proto('hank', hank), [B @ shift(side * (half - 0.08), 1.52 + 0.2 * r.random(), reach - 0.055) @ rot('y', 20 * r.random())], layer)
    lay(m, 'stone-iron', proto('cleat', lambda: join(block(-0.010, 0.010, -0.05, 0.05, -0.012, 0.012, bevel=0.004), tube([(0, -0.055, 0.03), (0, 0, 0.022), (0, 0.055, 0.03)], [0.005, 0.009, 0.005], 6))), [B @ shift(side * (half - 0.08), 1.55, reach - 0.040) @ rot('y', 180)], layer)
    lay(m, 'stone-rope', merge([geo(tube(slack((s * (half - 0.08), front + 0.04, reach), (s * (half + 0.42), y + 0.05, 0.03), 0.08 - 0.03 * s, 4), 0.0075, 4)) for s in (-1, 1)]), [B], layer)
    return None


# -- signs

def no_bell(outline):
    """Refuses a board that widens from its head or its waist to a broad foot: what is painted on it is gone from across the square, and the outline that is left, under a bracket, is a bell."""
    P = np.array(outline, dtype=float)
    low, tall = P[:, 1].min(), np.ptp(P[:, 1])

    def across(t):
        y, at = low + t * tall, []
        for a, b in zip(P, np.roll(P, -1, axis=0)):
            if (a[1] - y) * (b[1] - y) < 0:
                at.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
        return (max(at) - min(at), (max(at) + min(at)) / 2) if at else (0.0, 0.0)
    (foot, a), (waist, b) = max(across(t) for t in np.linspace(0.03, 0.25, 9)), min(across(t) for t in np.linspace(0.35, 0.80, 16))
    if foot >= 0.6 * np.ptp(P[:, 0]) and foot >= 1.3 * waist and abs(a - b) < 0.15 * foot:      # a cheese with a wedge out of one side is none
        raise SystemExit('a sign with the outline of a bell: %.2f m at its foot, %.2f above' % (foot, waist))


def rim(outline, wide=0.020, deep=0.050, grow=0.0):
    """A moulding round a board's edge: outline in x, y, the moulding standing out of both faces."""
    no_bell(outline)
    d, w = deep / 2, wide
    section = [(-d, -w * 0.40), (-d * 0.45, w * 0.55), (d * 0.45, w * 0.55), (d, -w * 0.40), (d * 0.60, -w * 0.80), (-d * 0.60, -w * 0.80)]
    cx, cy = np.mean(np.array(outline), axis=0)
    pts = [(x + (x - cx) * grow, y + (y - cy) * grow, 0.0) for x, y in outline]
    return kit.sweep(pts, section, side=(0, 0, 1), closed=True)


def arch_board(w, h, n=8, dip=0.0):
    """A board with an arched head and, with dip, a tongue at its foot."""
    pts = [(-w / 2, -h / 2), *([(-w * 0.22, -h / 2), (0, -h / 2 - dip), (w * 0.22, -h / 2)] if dip else []), (w / 2, -h / 2)]
    return pts + [(w / 2 * math.cos(math.pi * i / n), h / 2 - w * 0.34 + w * 0.34 * math.sin(math.pi * i / n)) for i in range(n + 1)]


def shield(w, h):
    """A board drawn in at the shoulders, coming to a point."""
    half = [(0.0, 0.5), (0.20, 0.44), (0.36, 0.50), (0.50, 0.44), (0.44, 0.30), (0.50, 0.10), (0.46, -0.14), (0.30, -0.34), (0.10, -0.45), (0.0, -0.52)]
    return [(x * w, v * h) for x, v in half] + [(-x * w, v * h) for x, v in half[-2:0:-1]]


def circle(rx, ry, n=24):
    return [(rx * math.sin(TAU * k / n), ry * math.cos(TAU * k / n)) for k in range(n)]


def jar_relief(kind):
    """A jar in high relief, on both faces at once: one turned jar pressed flat."""
    if kind:
        body = lathe([(0, -0.200), (0.052, -0.200), (0.058, -0.188), (0.040, -0.172), (0.060, -0.130), (0.098, -0.050), (0.104, 0.000), (0.084, 0.050), (0.042, 0.086), (0.034, 0.120), (0.050, 0.150), (0.058, 0.164), (0.040, 0.160), (0, 0.140)], 14)
        ears = [tube(kit.spline([(0.036, 0.140, 0), (0.090, 0.180, 0), (0.128, 0.130, 0), (0.112, 0.050, 0), (0.092, 0.018, 0)], 3), 0.0125, 7), tube([(-0.046, 0.158, 0), (-0.082, 0.176, 0), (-0.098, 0.166, 0)], [0.022, 0.014, 0.006], 7)]
    else:
        body = lathe([(0, -0.235), (0.016, -0.230), (0.022, -0.205), (0.048, -0.150), (0.086, -0.060), (0.092, 0.010), (0.076, 0.064), (0.036, 0.096), (0.030, 0.160), (0.046, 0.172), (0.046, 0.188), (0, 0.188)], 14)
        ears = [tube(kit.spline([(s * 0.032, 0.158, 0), (s * 0.084, 0.166, 0), (s * 0.106, 0.110, 0), (s * 0.090, 0.050, 0)], 3), 0.0115, 7) for s in (-1, 1)]
    return geo(join(body, *ears)).xf(sized(1, 1, 0.42))


def proud(g):
    """A relief less what is sunk in the board it stands on."""
    return detail.seen(geo(g), lambda P: P[:, :, 2].max(axis=1) > 0.0005)


def leaf_relief():
    """A leaf about its own foot, 1 long, ridged."""
    return loft([[(-w, y, 0.0), (0, y, 0.12), (w, y, 0.0), (0, y, -0.05)] for y, w in ((0, 0.03), (0.35, 0.22), (0.72, 0.16), (1.0, 0.012))])


def sign_arm(m, W):
    """The wrought bracket: a plate on the wall, a square bar with a twist, a scroll under it, a curled end, two eyes."""
    plate = [block(-0.040, 0.040, -0.60, 0.10, -0.01, 0.014, bevel=0.005), block(-0.055, 0.055, 0.04, 0.12, -0.01, 0.017, bevel=0.006), block(-0.055, 0.055, -0.63, -0.55, -0.01, 0.017, bevel=0.006)]
    plate += [kit.boss(0.014, 0.014, (0, v, 0.016), 'z', 6) for v in (0.08, -0.30, -0.59)]
    arm = [kit.sweep([(0, 0, 0.0), (0, 0, 0.86)], kit.square(0.026, 0.026, 0.005), side=(1, 0, 0))]
    twist = [kit.boss(0.024, 0.030, (0, 0, z), 'z', 8) for z in (0.10, 0.90)]
    curl = tube([(0, 0, 0.86), *spiral(0.905, 0.055, 0.055, 0.012, -90, 1.25, 10)], [0.013] * 7 + [0.010] * 5, 5)
    brace = [tube([(0, -0.54, 0.012), (0, -0.40, 0.040), (0, -0.20, 0.150), (0, -0.07, 0.330), (0, -0.018, 0.50)], [0.012, 0.014, 0.015, 0.013, 0.011], 6), tube(spiral(0.135, -0.115, 0.100, 0.018, 60, 1.4, 12), 0.0095, 4), tube(spiral(0.075, -0.440, 0.052, 0.012, 200, 1.3, 9), 0.008, 4)]
    lay(m, 'stone-iron', proto('sign-plate', lambda: join(*plate)), [np.eye(4)])
    lay(m, 'stone-iron', proto('sign-arm', lambda: join(*arm, *twist, curl, *brace)), [W])
    eye = proto('eye', lambda: torus(0.017, 0.0058, 8, 4).xf(rot('y', 90)))
    lay(m, 'stone-iron', eye, [W @ shift(0, -0.028, z) for z in (0.32, 0.78)])
    return eye


def hanging_sign(kind='amphora', which=0):
    """A shop's sign: a carved and painted board on a wrought bracket, its shape the trade's own. The row's two jars are two boards."""
    if kind not in ('amphora', 'hammer', 'coin', 'loaf') or which > 1:
        return _sign(kind)
    m = tkit.Model('sign-' + kind + ('-%d' % which if which else ''))
    faces = [rot('y', 0 if f > 0 else 180) @ shift(0, 0, 0.016) @ sized(1.13, 1.13, 1.0) for f in (-1, 1)]
    W = rot('y', {'hammer': -32, 'coin': -32, 'loaf': 30}.get(kind, 0))      # the arm swings on its plate: those across the square are turned to show their faces to it
    sign_arm(m, W)
    link = proto('link', lambda: torus(0.016, 0.0052, 6, 3, 1.7))
    head = {'amphora': (0.235, 0.245)[which], 'hammer': 0.25, 'coin': 0.238, 'loaf': 0.215}[kind]
    n = 4
    lay(m, 'stone-iron', link, [W @ shift(0, -0.054 - (0.44 - head - 0.060) * k / (n - 1), z) @ rot('y', 90 * (k % 2)) for z in (0.32, 0.78) for k in range(n)])
    lean = {'amphora': 2.0 - 5 * which, 'hammer': -2.0, 'coin': 3.0, 'loaf': -3.0}[kind]
    G = W @ shift(0, -0.44, 0.55) @ rot('x', lean * 0.4) @ rot('y', -90)          # the board's own plane: x out along the arm, y up, z through it

    def put(mat, shape, M=None):
        lay(m, mat, shape, [G if M is None else G @ M])

    def straps(top):
        lay(m, 'stone-iron', proto('strap', lambda: join(block(-0.014, 0.014, -0.10, 0.012, -0.034, 0.034, bevel=0.004), *[kit.boss(0.008, 0.007, (0, -0.07, s * 0.033), 'z' if s > 0 else '-z', 6) for s in (-1, 1)])), [G @ shift(x, top, 0) for x in (-0.23, 0.23)])
    if kind == 'amphora' and not which:                                 # a wine jar between two sprigs, on a board with an arched head
        o = arch_board(0.58, 0.56, 10, 0.06)
        put('stone-paint-green', prism(o, -0.017, 0.017, 'z', 0.0))
        put('stone-gold', rim(o))
        lay(m, 'stone-gold', proud(jar_relief(0)), [G @ f for f in faces])
        lay(m, 'stone-paint-red', proud(geo(lathe([(0.090, -0.030), (0.0965, -0.028), (0.0965, 0.016), (0.090, 0.018)], 14)).xf(sized(1, 1, 0.45))), [G @ f for f in faces])
        lay(m, 'stone-gold', proto('leaf', leaf_relief), [G @ shift(s * (0.120 + 0.012 * k), -0.20 + 0.068 * k, f * 0.016) @ rot('y', 0 if f > 0 else 180) @ rot('z', f * s * (-34 if k % 2 else 26)) @ sized(0.095, 0.095, 0.10) for s in (-1, 1) for f in (-1, 1) for k in range(5)])
        straps(0.235)
    elif kind == 'amphora':                                             # a coppersmith's jug cut out whole, on a shield
        o = shield(0.60, 0.60)
        put('stone-paint-blue', prism(o, -0.019, 0.019, 'z', 0.0))
        put('stone-copper', rim(o, 0.022, 0.052))
        lay(m, 'stone-copper', proud(jar_relief(1)), [G @ f for f in faces])
        lay(m, 'stone-gold', proud(geo(lathe([(0.088, -0.070), (0.100, -0.056), (0.1075, 0.000), (0.098, 0.012)], 14)).xf(sized(1, 1, 0.44))), [G @ f for f in faces])
        lay(m, 'stone-gold', proto('stud', lambda: kit.boss(0.012, 0.012, n=8)), [G @ shift(x * 0.84, v * 0.84, f * 0.019) @ rot('y', 0 if f > 0 else 180) for x, v in o[1:-1:2] for f in (-1, 1)])
        straps(0.245)
    elif kind == 'hammer':                                              # a hammer across tongs, pale on a dark square board: an anvil's outline with a shoe under it was a bell from across the square
        o = [(-0.31, -0.20), (-0.26, -0.25), (0.26, -0.25), (0.31, -0.20), (0.31, 0.20), (0.26, 0.25), (-0.26, 0.25), (-0.31, 0.20)]
        put('stone-timber-dark', prism(o, -0.019, 0.019, 'z', 0.0))
        put('stone-copper', rim(o, 0.022, 0.052))
        for f in (-1, 1):
            T = shift(0, 0.018, f * 0.024) @ rot('z', 42 * f)
            put('stone-wood-worn', geo(loft([[(x * w, v, z * d) for x, z in ((-1, -1), (1, -1), (1, 1), (0.5, 1.5), (-0.5, 1.5), (-1, 1))] for v, w, d in ((-0.27, 0.021, 0.010), (-0.18, 0.024, 0.011), (0.0, 0.018, 0.010), (0.15, 0.018, 0.010))])).xf(T))
            put('stone-gold', geo(join(block(-0.110, 0.065, 0.085, 0.180, -0.020, 0.034, bevel=0.012), prism([(0.060, 0.098), (0.135, 0.122), (0.135, 0.140), (0.060, 0.168)], -0.016, 0.028, 'z', 0.004), block(-0.130, -0.103, 0.077, 0.188, -0.022, 0.037, bevel=0.010))).xf(T))
            put('stone-paint-cream', geo(join(*[tube([(s * 0.060, -0.285, 0.026), (s * 0.042, -0.12, 0.030), (0.0, 0.040, 0.030), (-s * 0.052, 0.115, 0.030), (-s * 0.020, 0.215, 0.030)], 0.0135, 6) for s in (-1, 1)], kit.boss(0.022, 0.012, (0, 0.040, 0.036), 'z', 8))).xf(shift(0, 0.018, 0) @ rot('y', 0 if f > 0 else 180) @ rot('z', -42)))
        straps(0.25)
    elif kind == 'coin':                                                # three coins, one over the next, on a round board, and a purse of small ones hung below
        o = circle(0.285, 0.285)
        put('stone-paint-red', prism(o, -0.018, 0.018, 'z', 0.0))
        put('stone-timber-dark', rim(o, 0.026, 0.054))
        coin = proto('coin-relief', lambda: turn(join(lathe([(0, 0), (0.108, 0), (0.112, 0.006), (0.112, 0.022), (0.106, 0.028), (0.096, 0.028), (0.092, 0.020), (0, 0.020)], 20), *[cone(0.0075, 0.006, (0.082 * math.sin(TAU * k / 10), 0.020, 0.082 * math.cos(TAU * k / 10)), 5) for k in range(10)], lathe([(0.030, 0.018), (0.026, 0.030), (0, 0.036)], 10)), 'x', 90))
        lay(m, 'stone-gold', coin, [G @ shift(x * f, v, f * z) @ rot('y', 0 if f > 0 else 180) @ rot('z', 40 * k) for f in (-1, 1) for k, (x, v, z) in enumerate(((-0.095, 0.072, 0.012), (0.100, 0.045, 0.022), (-0.012, -0.095, 0.034)))])
        lay(m, 'stone-gold', proto('leaf', leaf_relief), [G @ shift(x * f + 0.0, v, f * (z + 0.020)) @ rot('y', 0 if f > 0 else 180) @ rot('z', 90 * j) @ shift(0, 0.012, 0) @ sized(0.062, 0.062, 0.08) for f in (-1, 1) for x, v, z in ((-0.095, 0.072, 0.012), (0.100, 0.045, 0.022), (-0.012, -0.095, 0.034)) for j in range(4)])
        lay(m, 'stone-gold', proto('small-coin', lambda: turn(lathe([(0, -0.003), (0.026, -0.003), (0.026, 0.003), (0, 0.003)], 9), 'x', 90)), [G @ shift(0.085 * (k - 1), -0.348 - (0.03 if k == 1 else 0), 0) @ rot('y', (30, -50, 65)[k]) for k in range(3)])
        put('stone-iron', join(*[tube([(0.085 * (k - 1), -0.278 - (0.018 if k == 1 else 0), 0), (0.085 * (k - 1), -0.326 - (0.03 if k == 1 else 0), 0)], 0.0035, 4) for k in range(3)]))
        straps(0.238)
    else:                                                               # a loaf of eight parts under two ears of wheat, and a twist of bread hung below
        o = circle(0.315, 0.255)
        put('stone-paint-blue', prism(o, -0.018, 0.018, 'z', 0.0))
        put('stone-wood-red', rim(o, 0.026, 0.054))
        for f in (-1, 1):
            lay(m, 'stone-bread', goods()['loaf'][1], [G @ shift(0, -0.030, f * 0.014) @ rot('y', 0 if f > 0 else 180) @ rot('x', 90) @ sized(1.20, 0.62, 1.20)])
        ear = proto('ear', lambda: join(tube([(0, -0.17, 0), (0.004, -0.05, 0.003), (0, 0.02, 0)], 0.0045, 5), *[move(turn(ball(0.022, (0, 0.024, 0), 1, (0.55, 1.45, 0.50)), 'z', -30 * s), s * 0.010, 0.036 * k, 0.003) for k in range(4) for s in (-1, 1)], ball(0.018, (0, 0.165, 0.003), 1, (0.6, 1.7, 0.5))))
        lay(m, 'stone-gold', ear, [G @ shift(s * 0.222, -0.030, f * 0.022) @ rot('y', 0 if f > 0 else 180) @ rot('z', f * s * 14) @ sized(0.92, 0.92, 1) for f in (-1, 1) for s in (-1, 1)])
        twist = kit.spline([(-0.030, -0.070, 0.006), (0.020, -0.030, 0.008), (0.078, 0.020, 0), (0.060, 0.070, 0), (0.012, 0.052, -0.004), (0, 0.030, 0), (-0.012, 0.052, 0.004), (-0.060, 0.070, 0), (-0.078, 0.020, 0), (-0.020, -0.030, -0.008), (0.030, -0.070, -0.006)], 3)
        put('stone-bread', move(tube(twist, [0.010] + [0.0165] * (len(twist) - 2) + [0.010], 9), 0, -0.355, 0))
        put('stone-iron', tube([(0, -0.262, 0), (0, -0.300, 0), (0.010, -0.312, 0)], 0.004, 4))
        straps(0.215)
    return m


def once(key, fn, seen={}):
    """layout.once(), but that the row's second jar is not its first: layout.town() asks for the jars' sign four times in one order, the row's first."""
    if key != 'sign-amphora':
        return _once(key, fn)
    n = seen['n'] = (seen.get('n', -1) + 1) % 4
    return _once('%s-%d' % (key, n), lambda: hanging_sign('amphora', n))


# -- lanterns

def flame(h=0.055):
    """A small flame, standing on its wick."""
    return lathe([(0, 0), (0.30 * h, 0.16 * h), (0.34 * h, 0.32 * h), (0.24 * h, 0.58 * h), (0.09 * h, 0.84 * h), (0, 1.08 * h)], 6)


def lantern(m, M, layer='night', watts=26.0, lit=True, size=1.0, kind=None):
    """A lantern hanging from the origin, one of four kinds: four-sided, six-sided, a globe in a cage, and a tall one with a pointed head.
    Each is a sixth or a quarter of itself laid round, and a candle stands in it behind the glass."""
    if kind is None:
        kind = tkit.h(('lantern', round(float(M[0][3]), 1), round(float(M[2][3]), 1)), 4)
    s = size
    L = np.array(M) @ sized(s, s, s)
    n = (4, 6, 4, 4)[kind]
    round_ = [L @ rot('y', 45 * (n == 4) + 360 / n * k) for k in range(n)]
    metal = ('stone-iron', 'stone-bronze', 'stone-iron', 'stone-copper')[kind]
    top = (-0.150, -0.135, -0.140, -0.175)[kind]
    head = {0: [(0, 0.0), (0.012, -0.004), (0.026, -0.030), (0.020, -0.046), (0.050, -0.062), (0.052, -0.074), (0.030, -0.080), (0, -0.080)],
            1: [(0, 0.0), (0.012, -0.004), (0.030, -0.026), (0.034, -0.040), (0.016, -0.052), (0.044, -0.066), (0, -0.070)],
            2: [(0, 0.0), (0.014, -0.004), (0.020, -0.020), (0.052, -0.050), (0.086, -0.092), (0.128, -0.120), (0.134, -0.132), (0.112, -0.138), (0, -0.120)],
            3: [(0, 0.0), (0.010, -0.004), (0.022, -0.022), (0.012, -0.044), (0.028, -0.060), (0, -0.064)]}[kind]
    foot = {0: (-0.480, [(0, 0.0), (0.030, 0.0), (0.036, -0.012), (0.014, -0.026), (0.026, -0.046), (0.018, -0.066), (0, -0.082)]),
            1: (-0.470, [(0, 0.0), (0.050, 0.0), (0.036, -0.020), (0.016, -0.034), (0.022, -0.050), (0, -0.074)]),
            2: (-0.440, [(0, 0.012), (0.096, 0.012), (0.102, 0.0), (0.086, -0.014), (0.040, -0.036), (0.016, -0.046), (0.024, -0.064), (0, -0.086)]),
            3: (-0.560, [(0, 0.0), (0.040, 0.0), (0.030, -0.014), (0.012, -0.024), (0.020, -0.040), (0, -0.062)])}[kind]
    lay(m, metal, proto(('head', kind), lambda: join(lathe(head, 12), tkit.to_bm(torus(0.020, 0.005, 9, 4).xf(shift(0, 0.018, 0))))), [L], layer)
    lay(m, metal, proto(('foot', kind), lambda: move(lathe(foot[1], 12), 0, foot[0], 0)), [L], layer)
    lamp = 'lit-lamp' if lit else 'stone-glass'

    def side():
        """One face of the cage, its middle toward +z: roof, sill, a post at its left edge, and the bars before the glass."""
        r0, r1, yb = {0: (0.128, 0.112, -0.478), 1: (0.118, 0.102, -0.468), 3: (0.104, 0.074, -0.558)}[kind]
        a = math.pi / n
        q = lambda r, y, e: (r * math.tan(a) * e, y, r)
        roof = {0: [(0.030, -0.074), (0.060, -0.090), (0.104, -0.128), (0.156, -0.152), (0.158, -0.164), (0.128, -0.168)], 1: [(0.028, -0.064), (0.040, -0.074), (0.110, -0.112), (0.142, -0.136), (0.142, -0.148), (0.116, -0.150)],
                3: [(0.016, -0.056), (0.026, -0.090), (0.056, -0.140), (0.126, -0.178), (0.128, -0.190), (0.100, -0.194)]}[kind]
        out = [loft([[q(r, y, -1), q(r, y, 1), q(r - 0.010, y - 0.006, 1), q(r - 0.010, y - 0.006, -1)] for r, y in roof])]
        out.append(loft([[(q(r1 + d, yb + e, k)) for d, e in ((0.016, -0.010), (0.018, 0.006), (0.010, 0.020), (-0.010, 0.020), (-0.010, -0.010))] for k in (-1, 1)]))
        out.append(loft([[(q(r0 + d, top + e - 0.012, k)) for d, e in ((0.008, -0.022), (0.008, 0.0), (-0.012, 0.0), (-0.012, -0.022))] for k in (-1, 1)]))
        lo, hi = np.array(q(r1, yb, -1)), np.array(q(r0, top - 0.012, -1))
        out.append(kit.sweep([tuple(lo), tuple(hi)], kit.square(0.017, 0.017, 0.004), side=(math.cos(a), 0, math.sin(a))))
        at = lambda e, v: tuple(np.array(q(r1 + (r0 - r1) * v, yb + 0.02 + (top - yb - 0.05) * v, e)) - [0, 0, 0.003])
        if kind == 0:
            bars = [((0, 0), (0, 1)), ((-1, 0.70), (1, 0.70))]
        elif kind == 1:
            bars = [((-1, 0.0), (1, 0.52)), ((1, 0.0), (-1, 0.52)), ((-1, 0.52), (1, 0.52))]
        else:
            bars = [((-1, 0.28), (1, 0.28)), ((-1, 0.72), (1, 0.72))]
        out += [tube([at(*p), at(*b)], 0.0042, 4) for p, b in bars]
        return join(*out)

    def pane():
        r0, r1, yb = {0: (0.128, 0.112, -0.478), 1: (0.118, 0.102, -0.468), 3: (0.104, 0.074, -0.558)}[kind]
        k = math.tan(math.pi / n) * 0.97
        pts = [((r1 - 0.013) * k, yb + 0.014, r1 - 0.013), ((r0 - 0.013) * k, top - 0.020, r0 - 0.013)]
        (a, y0, z0), (b, y1, z1) = pts
        return loft([[(-a, y0, z0), (a, y0, z0), (a, y0, z0 - 0.004), (-a, y0, z0 - 0.004)], [(-b, y1, z1), (b, y1, z1), (b, y1, z1 - 0.004), (-b, y1, z1 - 0.004)]])
    if kind == 2:                                                       # a globe held by hoops
        lay(m, metal, proto('hoop', lambda: join(tube([(0, -0.130, 0.104), (0, -0.200, 0.132), (0, -0.285, 0.142), (0, -0.370, 0.128), (0, -0.436, 0.092)], 0.0056, 4), kit.boss(0.010, 0.010, (0, -0.285, 0.144), 'z', 5))), [L @ rot('y', 60 * k) for k in range(6)], layer)
        lay(m, metal, proto('girdle', lambda: lathe([(0.140, -0.292), (0.147, -0.292), (0.147, -0.278), (0.140, -0.278), (0.140, -0.292)], 18)), [L], layer)
        lay(m, lamp, proto('globe', lambda: lathe([(0, -0.432), (0.050, -0.432), (0.082, -0.408), (0.112, -0.350), (0.122, -0.290), (0.112, -0.226), (0.080, -0.166), (0.062, -0.138), (0, -0.138)], 18)), [L], layer)
    else:
        lay(m, metal, proto(('side', kind), side), round_, layer)
        if kind == 0 and lit:                                           # this one's glass was never put back: three candles burn in it bare
            spots = [L @ shift(0.034 * math.sin(a), yb, 0.034 * math.cos(a)) @ sized(1, h, 1) for a, h, yb in ((0.4, 1.0, -0.470), (2.6, 0.72, -0.470), (4.6, 0.52, -0.470))]
            lay(m, 'stone-wax', proto('candle', lambda: lathe([(0.030, 0), (0.024, 0.008), (0.0225, 0.150), (0.0245, 0.158), (0.016, 0.155), (0, 0.150)], 12)), spots, layer)
            lay(m, 'lit-lamp', proto('candle-flame', lambda: lathe([(0, 0), (0.0150, 0.014), (0.0170, 0.028), (0.0110, 0.052), (0, 0.092)], 10)), [S @ shift(0, 0.150, 0) @ sized(1, 1 / S[1, 1] * s, 1) for S in spots], layer)
        else:
            lay(m, lamp, proto(('pane', kind), pane), round_, layer)
    if lit and watts:
        p = np.array(M) @ np.array([0, -0.33 * s, 0, 1.0])
        m.light(p[:3], 'lit-lamp', watts, 0.1 * s, layer)


_hung = {}


def bracket_lantern(m, M, u, y, layer='night', out=0.7, watts=26.0, lit=True):
    """A wrought bracket on a bolted plate, and a lantern hung from it on a hook. Along a front no two together are the same."""
    n = _hung[m.name] = _hung.get(m.name, tkit.h(m.name, 4)) + 1
    if m.name == 'bakery' and u > 10.0:                                # over the middle of its third arch, which is a door now (interiors/rooms.py): on the pier before it
        u = 8.50
    k, B = n % 3, np.array(M) @ shift(u, y, 0)
    reach = out - 0.05

    def iron():
        if k == 1:
            back = [prism([(-0.034, -0.56), (0, -0.62), (0.034, -0.56), (0.034, 0.06), (0.060, 0.10), (0, 0.17), (-0.060, 0.10), (-0.034, 0.06)], -0.01, 0.014, 'z', 0.004)]
        elif k == 2:
            back = [geo_disc(0.075, 0.06), geo_disc(0.055, -0.50), block(-0.020, 0.020, -0.50, 0.06, -0.01, 0.012, bevel=0.004)]
        else:
            back = [block(-0.045, 0.045, -0.58, 0.10, -0.01, 0.014, bevel=0.006)]
        back += [kit.boss(0.013, 0.014, (0, v, 0.012), 'z', 6) for v in (0.055, -0.24, -0.50)]
        arm = [kit.sweep([(0, 0, 0), (0, 0, out)], kit.square(0.030, 0.022, 0.005), side=(0, 1, 0)), kit.boss(0.022, 0.026, (0, 0, 0.03), 'z', 8)]
        end = tube([(0, 0, out - 0.01), *spiral(out + 0.018, 0.045, 0.045, 0.010, -90, 1.2, 8)], 0.010, 4)
        if k == 0:
            under = [tube([(0, -0.52 + 0.51 * (1 - math.cos(a)), 0.018 + (reach - 0.13) * math.sin(a)) for a in [math.pi / 2 * j / 8 for j in range(9)]], 0.0145, 6), tube(spiral(0.140, -0.130, 0.110, 0.020, 90, 1.5, 12), 0.0100, 4), tube(spiral(0.300, -0.078, 0.060, 0.012, 95, 1.2, 8), 0.0085, 3)]
        elif k == 1:
            under = [tube(kit.spline([(0, -0.52, 0.016), (0, -0.40, 0.13), (0, -0.25, 0.10), (0, -0.13, 0.20), (0, -0.02, 0.47)], 2), 0.0140, 6), tube(spiral(0.235, -0.070, 0.054, 0.010, 100, 1.3, 11), 0.0085, 4), tube(spiral(0.074, -0.17, 0.056, 0.012, 70, -1.35, 10), 0.0095, 4)]
        else:
            under = [tube([(0, -0.50, 0.02), (0, -0.012, 0.44)], 0.0120, 7), tube(spiral(0.120, -0.120, 0.098, 0.016, 60, 1.6, 12), 0.0095, 4), *[tkit.to_bm(torus(0.030, 0.007, 9, 3).xf(shift(0, -0.044, 0.36) @ rot('y', 90)))]]
        return join(*back, *arm, end, *under)

    def geo_disc(r, v):
        return move(turn(lathe([(0, -0.01), (r, -0.01), (r, 0.006), (r * 0.8, 0.014), (0, 0.018)], 14), 'x', 90), 0, v, 0)
    lay(m, 'stone-iron', proto(('bracket', k, round(out, 2)), iron), [B], layer)
    hook = proto('hook', lambda: tube([(0, 0.012, -0.012), (0, -0.030, -0.014), (0, -0.075, 0.010), (0, -0.112, 0.012), (0, -0.128, -0.004), (0, -0.112, -0.018)], 0.0058, 5))
    lay(m, 'stone-iron', hook, [B @ shift(0, 0, reach)], layer)
    lay(m, 'stone-iron', proto('collar', lambda: block(-0.018, 0.018, -0.020, 0.020, -0.011, 0.011, bevel=0.005)), [B @ shift(0, 0, reach - 0.012)], layer)
    lantern(m, B @ shift(0, -0.146, reach) @ rot('y', 9 * math.sin(3 * n)) @ rot('z', 1.5 * math.cos(5 * n)), layer, watts, lit=lit, kind=(n * 3 + 1) % 4 if m.name in detail.FRONTS else None)


# -- strings of lamps

def lamp_string(m, a, b, sag, count):
    """A cord of small lamps between two points, each in a socket on a short tail: some larger, some turned, one or two gone out."""
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    r = tkit.rng(('string', [round(float(v), 1) for v in a]))
    n = 10
    pts = [a + (b - a) * i / n - np.array([0, sag * 4 * (i / n) * (1 - i / n), 0]) for i in range(n + 1)]
    cord = proto('swag', lambda: geo(tube(slack((0, 0, 0), (2.2, 0, 0), 0.28, 10), 0.0075, 4)).xf(sized(1 / 2.2, 1 / 0.28, 1)))      # one cord, let out to every swag's length and sag
    C = shift(*a)
    C[:3, 0], C[:3, 1], C[:3, 2] = b - a, (0, sag, 0), np.cross((b - a) / np.linalg.norm(b - a), (0, 1, 0))
    lay(m, 'stone-rope', cord, [C], 'night')

    def at(t):
        i = min(n - 1, int(t * n))
        return pts[i] + (pts[i + 1] - pts[i]) * (t * n - i)
    bulbs = {0: lambda: lathe([(0, -0.118), (0.021, -0.108), (0.028, -0.082), (0.012, -0.046)], 10),
             1: lambda: lathe([(0, -0.106), (0.020, -0.100), (0.033, -0.078), (0.028, -0.056), (0.012, -0.046)], 10)}
    sets, socket = {}, []
    for i in range(count):
        t = (i + 0.5 + 0.34 * (r.random() - 0.5)) / count
        T = shift(*at(t)) @ rot('x', 16 * (r.random() - 0.5)) @ rot('z', 16 * (r.random() - 0.5)) @ sized(*[0.86 + 0.3 * r.random()] * 3)
        socket.append(T)
        sets.setdefault((int(r.random() * 2), 'stone-glass' if r.random() < 0.05 else 'lit-lamp'), []).append(T)
    lay(m, 'stone-bronze', proto('socket', lambda: lathe([(0.008, 0.004), (0.017, -0.023), (0.016, -0.050)], 6)), socket, 'night')
    for (k, mat), Ts in sets.items():
        lay(m, mat, proto(('bulb', k), lambda k=k: soft(bulbs[k]())), Ts, 'night')


def strings(m, name, y=3.95, out=0.62):
    """Lamps strung along under a jetty, caught up on hooks where somebody could reach, so no two swags hang alike."""
    F, w, bays = detail.front_of(name)
    r = tkit.rng(('strings', name))
    at, u = [], 0.14
    while u < w - 1.0:
        at.append(u)
        u += 1.55 + 1.35 * r.random()
    at.append(w - 0.14)
    hook = proto('string-hook', lambda: join(tube([(0, 0.42, 0), (0, 0.05, 0), (0, 0.0, 0.012), (0, -0.018, 0.0), (0, -0.006, -0.016)], 0.0065, 4)))
    lay(m, 'stone-iron', hook, [F @ shift(u, y, out) @ rot('y', 60 * r.random()) for u in at], 'night')
    for p, q in zip(at, at[1:]):
        a, b = (F @ np.array([v, y - 0.012, out, 1.0]) for v in (p, q))
        lamp_string(m, a[:3], b[:3], (q - p) * (0.085 + 0.085 * r.random()), max(3, int((q - p) / (0.41 + 0.10 * r.random()))))


# -- the street's shrines

def painted(kind):
    """A small figure in relief for a shrine's back wall, about its foot: a tunic, two arms, a head."""
    if kind == 0:                                                       # a short tunic, girt twice, its skirt swung out by the step
        skirt = lambda y, w, d, sway: [(sway + x * w, y - 0.008 * (i % 2), 0.004 + z * d * (1 + 0.35 * (i % 2))) for i, (x, z) in enumerate(((-1, 0), (-0.84, 0.55), (-0.56, 0.8), (-0.2, 0.95), (0.2, 0.95), (0.56, 0.8), (0.84, 0.55), (1, 0)))]
        plain = lambda y, w, d, sway: [(sway + x * w, y, 0.004 + z * d) for x, z in ((-1, 0), (-0.84, 0.55), (-0.56, 0.8), (-0.2, 0.95), (0.2, 0.95), (0.56, 0.8), (0.84, 0.55), (1, 0))]
        return loft([skirt(0.078, 0.066, 0.017, 0.012), skirt(0.120, 0.050, 0.019, 0.006), plain(0.166, 0.030, 0.022, 0), plain(0.172, 0.027, 0.019, 0), plain(0.180, 0.032, 0.022, 0), plain(0.232, 0.040, 0.021, 0), plain(0.252, 0.036, 0.017, 0), plain(0.262, 0.014, 0.013, 0)])
    curve = lambda pts, rad: tube(kit.spline(pts, 2), [rad[0] + (rad[1] - rad[0]) * i / (2 * len(pts) - 2) for i in range(2 * len(pts) - 1)], 4)
    return join(curve([(0.036, 0.243, 0.014), (0.066, 0.246, 0.018), (0.082, 0.282, 0.020), (0.079, 0.318, 0.020)], (0.0105, 0.0060)), curve([(-0.036, 0.243, 0.014), (-0.062, 0.214, 0.018), (-0.066, 0.176, 0.022), (-0.048, 0.150, 0.026)], (0.0105, 0.0060)),
                curve([(0.024, 0.100, 0.012), (0.030, 0.056, 0.016), (0.024, 0.010, 0.012), (0.036, 0.002, 0.020)], (0.0125, 0.0065)), curve([(-0.016, 0.100, 0.012), (-0.034, 0.066, 0.018), (-0.058, 0.036, 0.012), (-0.074, 0.030, 0.018)], (0.0125, 0.0065)),
                tube([(0, 0.255, 0.010), (0, 0.285, 0.011)], 0.009, 7))


def street_shrine(m, name, u, y=1.75):
    """A little temple front on the wall to the street's own gods: turned columns, a painted back with its two dancers, a garland, and on the
    sill what was left there today."""
    if name not in detail.FRONTS:
        return _shrine(m, name, u, y)
    F, _, _ = detail.front_of(name)
    G = F @ shift(u, y, 0)
    k = int(u // 12)
    r = tkit.rng(('shrine', k))
    run = lambda prof, a, b: loft([[(x, v, o) for o, v in prof] for x in (a, b)])
    stone = proto('shrine-stone', lambda: join(
        run([(-0.02, -0.13), (0.10, -0.13), (0.13, -0.10), (0.17, -0.085), (0.21, -0.050), (0.215, -0.018), (0.205, 0.0), (-0.02, 0.0)], -0.46, 0.46), block(-0.46, 0.46, -0.03, 0.02, -0.02, 0.17, bevel=0.006),
        *[prism([(-0.02, -0.13), (0.13, -0.13), (0.10, -0.24), (0.05, -0.29), (-0.02, -0.31)], x - 0.035, x + 0.035, 'x', 0.006) for x in (-0.32, 0.32)],
        block(-0.44, -0.29, 0.0, 0.80, -0.02, 0.055, bevel=0.006), block(0.29, 0.44, 0.0, 0.80, -0.02, 0.055, bevel=0.006),
        block(-0.29, 0.29, 0.72, 0.80, -0.02, 0.055, bevel=0.0),
        run([(-0.02, 0.79), (0.155, 0.79), (0.160, 0.835), (0.180, 0.845), (0.180, 0.880), (0.215, 0.900), (0.220, 0.925), (-0.02, 0.925)], -0.48, 0.48),
        prism([(-0.44, 0.92), (0.44, 0.92), (0, 1.12)], -0.02, 0.120, 'z', 0.0),
        *[loft([[(s * 0.53, 0.915, z), (s * 0.53, 0.965, z), (0, 1.205, z), (0, 1.145, z)] for z in (-0.02, 0.17, 0.215)]) for s in (-1, 1)],
        *[block(-0.44 + 0.0628 * j - 0.017, -0.44 + 0.0628 * j + 0.017, 0.850, 0.880, 0.17, 0.198, bevel=0.0) for j in range(15)]))
    lay(m, 'stone-marble', stone, [G])
    col = proto('shrine-column', lambda: join(lathe([(0, 0.0), (0.052, 0.0), (0.056, 0.012), (0.040, 0.030), (0.046, 0.040), (0.036, 0.050), (0.037, 0.30), (0.031, 0.660), (0.038, 0.668), (0.032, 0.680), (0.052, 0.740)], 14), block(-0.055, 0.055, 0.742, 0.768, -0.055, 0.055, bevel=0.004)))
    lay(m, 'stone-marble', col, [G @ shift(s * 0.365, 0.021, 0.110) for s in (-1, 1)])
    lay(m, 'stone-paint-red', proto('shrine-shaft', lambda: lathe([(0.0375, 0.055), (0.0400, 0.057), (0.0396, 0.230), (0.0370, 0.232)], 16)), [G @ shift(s * 0.365, 0.021, 0.110) for s in (-1, 1)])
    lay(m, 'stone-cloth-ochre', proto('shrine-back', lambda: block(-0.30, 0.30, 0.0, 0.73, -0.01, 0.010, bevel=0)), [G])
    lay(m, ('stone-paint-red', 'stone-paint-blue', 'stone-paint-green')[k % 3], proto('shrine-border', lambda: join(block(-0.29, 0.29, 0.02, 0.10, 0.0, 0.014, bevel=0), block(-0.275, 0.275, 0.665, 0.682, 0.0, 0.013, bevel=0), block(-0.275, -0.260, 0.12, 0.665, 0.0, 0.013, bevel=0), block(0.260, 0.275, 0.12, 0.665, 0.0, 0.013, bevel=0))), [G])
    if k % 3 == 0:                                                      # two dancers with their horns of plenty
        people = proto('dancer', lambda: painted(0))
        at = [G @ shift(s * 0.128, 0.150, 0.010) @ sized(-s * 1.42, 1.42, 2.0) for s in (-1, 1)]
        cloths = (('stone-cloth-cream', 'stone-cloth-red'), ('stone-cloth-blue', 'stone-cloth-cream'), ('stone-cloth-green', 'stone-cloth-ochre'))[k % 3]
        for j, A in enumerate(at):
            lay(m, cloths[j], people, [A])
            lay(m, 'stone-skin', proto('limbs', lambda: painted(1)), [A])
            lay(m, 'stone-gold', proto('horn', lambda: tube([(0.070, 0.312, 0.022), (0.094, 0.336, 0.024), (0.090, 0.374, 0.024)], [0.003, 0.006, 0.011], 6)), [A])
            lay(m, 'stone-skin', proto('small-head', lambda: ball(0.024, (0, 0.295, 0.012), 2, (0.85, 1, 0.8))), [A])
            lay(m, 'stone-hair', proto('small-hair', lambda: ball(0.0255, (0, 0.303, 0.006), 2, (0.9, 0.95, 0.8))), [A])
    elif k % 3 == 1:                                                    # a ship under sail, for a voyage paid or prayed for
        lay(m, 'stone-timber', proto('ship', lambda: join(loft([[(x, y, 0.004), (x, y + d, 0.004), (x, y + d, 0.004 + z), (x, y + d * 0.35, 0.004 + z * 0.9)] for x, y, d, z in ((-0.215, 0.345, 0.030, 0.010), (-0.170, 0.270, 0.065, 0.026), (-0.090, 0.222, 0.085, 0.038), (0.030, 0.215, 0.085, 0.040), (0.120, 0.240, 0.080, 0.032), (0.185, 0.300, 0.060, 0.018), (0.205, 0.360, 0.020, 0.008))]),
                                                               tube([(-0.005, 0.28, 0.022), (-0.005, 0.625, 0.020)], [0.009, 0.006], 7), tube([(-0.155, 0.578, 0.026), (0.145, 0.590, 0.026)], 0.006, 6), tube([(-0.130, 0.350, 0.044), (-0.205, 0.185, 0.034)], [0.005, 0.009], 5))), [G])
        sail = lambda a, b, up: loft([[(-0.140 + 0.275 * s + 0.012 * math.sin(math.pi * t), 0.578 - 0.215 * t - 0.012 * math.sin(math.pi * s) * t, 0.016 + 0.048 * math.sin(math.pi * (0.15 + 0.75 * t)) * (0.35 + 0.65 * math.sin(math.pi * s)) + z) for z in (0.0, up) for s in ((a, (a + b) / 2, b) if z == 0 else (b, (a + b) / 2, a))] for t in (0, 0.25, 0.5, 0.75, 1)])
        lay(m, 'stone-cloth-cream', proto('sail', lambda: join(*[sail(s, s + 0.25, 0.008) for s in (0, 0.25, 0.5, 0.75)])), [G])
        lay(m, 'stone-paint-red', proto('sail-bands', lambda: join(sail(0.19, 0.31, 0.012), sail(0.69, 0.81, 0.012))), [G])
        lay(m, 'stone-paint-red', proto('pennant', lambda: prism([(-0.005, 0.625), (0.075, 0.612), (-0.005, 0.600)], 0.012, 0.020, 'z', 0)), [G])
        lay(m, 'stone-paint-blue', proto('sea', lambda: tube([(-0.250 + 0.0357 * i, 0.012 * (i % 2) + 0.004 * math.sin(i), 0.020) for i in range(15)], [0.010 + 0.004 * (i % 2) for i in range(15)], 6)), [G @ shift(0.004 * j, v, 0.012 * (2 - j)) for j, v in enumerate((0.135, 0.170, 0.205))])
        lay(m, 'stone-gold', proto('sun', lambda: turn(lathe([(0.034, 0), (0.032, 0.008), (0, 0.014)], 18), 'x', 90)), [G @ shift(0.195, 0.535, 0.010)])
    else:                                                               # a cup between two vines, and the place's good spirit come to drink
        lay(m, 'stone-gold', proto('chalice', lambda: join(tkit.to_bm(geo(lathe([(0.060, 0), (0.058, 0.012), (0.020, 0.026), (0.014, 0.060), (0.024, 0.070), (0.068, 0.100), (0.086, 0.150), (0.092, 0.220), (0.084, 0.220), (0.070, 0.190), (0, 0.185)], 18)).xf(sized(1, 1, 0.45))),
                                                              *[tube([(s * 0.070, 0.105, 0), (s * 0.120, 0.120, 0), (s * 0.140, 0.175, 0), (s * 0.128, 0.235, 0), (s * 0.090, 0.214, 0)], 0.0075, 6) for s in (-1, 1)])), [G @ shift(0, 0.165, 0.022)])
        stem = [(0.215, 0.135), (0.232, 0.230), (0.196, 0.320), (0.226, 0.410), (0.190, 0.500), (0.120, 0.560), (0.045, 0.545)]
        lay(m, 'stone-timber', proto('vine', lambda: join(*[tube(kit.spline([(s * x, y, 0.016) for x, y in stem], 2), [0.010 - 0.0005 * j for j in range(13)], 5) for s in (-1, 1)])), [G])
        lay(m, 'stone-paint-green', proto('vine-leaf', lambda: prism([(0, -0.045), (0.022, -0.030), (0.046, -0.034), (0.036, -0.004), (0.050, 0.020), (0.020, 0.022), (0, 0.050), (-0.020, 0.022), (-0.050, 0.020), (-0.036, -0.004), (-0.046, -0.034), (-0.022, -0.030)], 0.0, 0.008, 'z', 0)), [G @ shift(s * x, y, 0.020 + 0.004 * (j % 2)) @ rot('z', s * a) @ rot('x', -14) for s in (-1, 1) for j, (x, y, a) in enumerate(((0.200, 0.215, 40), (0.232, 0.345, -50), (0.165, 0.385, 70), (0.222, 0.490, -30), (0.150, 0.590, 10), (0.060, 0.590, 60)))])
        lay(m, 'stone-fruit-plum', proto('bunch', lambda: soft(merge([geo(ball(0.0175, (x, y, 0.010 * (abs(x) < 0.01)), 1)) for y, xs in ((0, (-0.032, 0, 0.032)), (-0.026, (-0.017, 0.017)), (-0.050, (0,))) for x in xs]))), [G @ shift(s * x, y, 0.028) for s in (-1, 1) for x, y in ((0.150, 0.470), (0.085, 0.500))])
    if k % 3 != 1:
        lay(m, 'stone-paint-green', proto('snake', lambda: tube([(-0.235 + 0.045 * i, 0.128 + 0.012 * math.sin(1.9 * i), 0.018) for i in range(11)] + [(0.245, 0.160, 0.024), (0.232, 0.185, 0.026)], [0.004] + [0.010] * 10 + [0.011, 0.007], 6)), [G])      # the place's good spirit, along the foot of the picture
    swag = kit.spline([(-0.30, 0.75, 0.17), (-0.20, 0.655, 0.185), (0.0, 0.615 + 0.02 * (k % 2), 0.19), (0.20, 0.660, 0.185), (0.30, 0.75, 0.17)], 3)
    m.add('stone-leaf-box', geo(tube(swag, 0.012, 5)).xf(G))
    lay(m, 'stone-leaf-box', flora.spray(4, 0.36, 1.2, 'ivy'), [G @ shift(*p) @ rot('z', 360 * r.random()) @ rot('x', 60) @ sized(0.075, 0.075, 0.075) for p in swag for _ in range(2)])
    rose = proto('rose', lambda: lathe([(0, 0), (0.030, 0.014), (0.021, 0.013), (0.016, 0.024), (0, 0.022)], 8))
    petal = ('stone-petal-red', 'stone-petal-white', 'stone-petal-violet', 'stone-petal-gold')
    for j, p in enumerate(swag[1:-1:2]):
        lay(m, petal[(k + j % 2) % 4], rose, [G @ shift(p[0], p[1], p[2] + 0.008) @ rot('x', 75) @ rot('y', 50 * j) @ sized(*[0.85 + 0.3 * r.random()] * 3)])
    made = goods()

    def set_(what, x, z, yaw=0.0, size=1.0, mat=None, up=0.0):
        lay(m, mat or made[what][0], made[what][1], [G @ shift(x, 0.021 + up, z) @ rot('y', yaw) @ sized(size, size, size)])
    set_('lamp', (0.06, -0.10, 0.02)[k % 3], 0.125, (30, 150, 80)[k % 3], 0.85)
    tip = {0: 30, 1: 150, 2: 80}[k % 3] * tkit.RAD
    fx, fz = (0.06, -0.10, 0.02)[k % 3] + 0.075 * math.cos(tip), 0.125 - 0.075 * math.sin(tip)
    lay(m, 'lit-ember', proto('flame', flame), [G @ shift(fx, 0.047, fz) @ sized(0.8, 0.8, 0.8)], 'night')
    if k % 3 == 0:                                                      # a loaf, two figs, a cup
        set_('loaf', -0.17, 0.115, 20, 0.62)
        set_('cup', 0.225, 0.115, 40, 0.9, 'stone-glaze-green')
        [set_('fruit', x, z, 40, 0.62, 'stone-fruit-plum') for x, z in ((0.155, 0.150), (0.160, 0.095))]
    elif k % 3 == 1:                                                    # flowers in a bowl, coins
        set_('bowl', 0.135, 0.105, 0, 0.95, 'stone-glaze-blue')
        for j in range(7):
            lay(m, petal[j % 3], rose, [G @ shift(0.135 + 0.045 * math.sin(2.4 * j) * (j > 0), 0.080 + 0.012 * (j < 3), 0.105 + 0.045 * math.cos(2.4 * j) * (j > 0)) @ rot('x', 20 * math.sin(j))])
        lay(m, 'stone-gold', proto('small-coin', lambda: turn(lathe([(0, -0.003), (0.026, -0.003), (0.026, 0.003), (0, 0.003)], 9), 'x', 90)), [G @ shift(x, 0.024 + 0.005 * j, z) @ rot('x', 90) @ sized(0.7, 0.7, 0.7) for j, (x, z) in enumerate(((-0.21, 0.12), (-0.20, 0.13), (-0.245, 0.17)))])
    else:                                                               # candle ends and a jug
        set_('jug', -0.20, 0.110, 200, 0.62, 'stone-glaze-honey')
        for x, z, h in ((0.12, 0.12, 0.9), (0.175, 0.15, 0.5), (0.225, 0.10, 0.7)):
            lay(m, 'stone-wax', proto('stub', lambda: lathe([(0, 0), (0.034, 0.0), (0.030, 0.006), (0.019, 0.010), (0.017, 0.080), (0.020, 0.088), (0.012, 0.086), (0, 0.080)], 12)), [G @ shift(x, 0.020, z) @ sized(1, h, 1)])
            lay(m, 'lit-ember', proto('flame', flame), [G @ shift(x, 0.020 + 0.085 * h, z) @ sized(0.7, 0.7, 0.7)], 'night')


# -- what the shops sell

JUG = [(0.046, 0), (0.054, 0.008), (0.050, 0.018), (0.084, 0.066), (0.099, 0.118), (0.096, 0.158), (0.076, 0.200), (0.042, 0.236), (0.034, 0.262), (0.036, 0.296), (0.054, 0.316), (0.056, 0.324)]
CROCK = [(0.070, 0), (0.078, 0.008), (0.098, 0.060), (0.106, 0.120), (0.098, 0.170), (0.076, 0.196), (0.074, 0.208), (0.090, 0.218), (0.090, 0.226)]
URN = [(0.100, 0), (0.108, 0.012), (0.150, 0.130), (0.184, 0.280), (0.176, 0.400), (0.118, 0.490), (0.106, 0.510), (0.110, 0.532), (0.144, 0.552), (0.146, 0.568)]
VASE = [(0.036, 0), (0.042, 0.010), (0.030, 0.026), (0.052, 0.070), (0.066, 0.120), (0.050, 0.172), (0.024, 0.210), (0.022, 0.250), (0.040, 0.282), (0.043, 0.288)]


def lean(prof, tol):
    """A profile less the points nobody would miss from across a shop: none it loses was further than tol from what is left."""
    if len(prof) < 3:
        return list(prof)
    a, b = np.array(prof[0]), np.array(prof[-1])
    d = b - a
    off = [abs(d[0] * (p[1] - a[1]) - d[1] * (p[0] - a[0])) / max(1e-9, math.hypot(*d)) for p in prof]
    k = int(np.argmax(off))
    return [prof[0], prof[-1]] if off[k] <= tol else lean(prof[:k + 1], tol)[:-1] + lean(prof[k:], tol)


def priced(k):
    """What a tablet says, scratched through its wax: a sum in asses over a line, no two the same."""
    from polish import jars
    top, low = (('A IIII', 'S'), ('A XI', 'II'), ('A VI', 'S'), ('A XIII', 'I'))[k]
    return tkit.merge([jars.written(top).xf(shift(0, 0.056, 0.0084) @ sized(0.092, 0.092, 0.001)), jars.written(low).xf(shift(0.018, 0.024, 0.0084) @ sized(0.024, 0.080, 0.001))])


def goods(made={}):
    """{what: (material, its shape at true size, standing on y = 0 or hung from it)}: each modelled once and laid many times."""
    if made:
        return made
    ear = lambda pts, r=0.009: tube(kit.spline(pts, 2), r * 1.08, 3, caps=False)
    far_ear = lambda pts, r=0.009: tube(pts, r * 1.1, 3, caps=False)
    pot = lambda prof, seg, inside, *more: geo(join(lathe(lean(prof, 0.004) + inside, seg), *more))
    lip = lambda r, y, deep: [(r * 0.80, y - 0.004), (0, y - deep)]
    loaf, round_loaf = [], []
    for r_, y, cut in ((0.112, 0.000, 0.0), (0.128, 0.014, 0.02), (0.130, 0.036, 0.09), (0.118, 0.062, 0.13), (0.088, 0.084, 0.15), (0.045, 0.094, 0.16), (0.0, 0.084, 0.0)):      # a loaf of eight parts, scored deep and risen between the cuts
        lobe = [r_ * (1 - cut * (1.0, 0.15, 0.15)[k % 3]) for k in range(24)]
        round_loaf.append([(lobe[k] * math.sin(TAU * k / 24), y - 0.012 * (k % 3 == 0) * (cut > 0.05), lobe[k] * math.cos(TAU * k / 24)) for k in range(24)])
    for r_, y in ((0.120, 0.002), (0.130, 0.022), (0.112, 0.072), (0.060, 0.092), (0.0, 0.088)):      # the same as it is seen from across the shop
        loaf.append([(r_ * (1 - 0.13 * (k % 2 == 0) * (y > 0.03)) * math.sin(TAU * k / 16), y - 0.016 * (k % 2 == 0) * (y > 0.03) * (r_ > 0.05), r_ * (1 - 0.13 * (k % 2 == 0) * (y > 0.03)) * math.cos(TAU * k / 16)) for k in range(16)])
    fold = [(0.118, 0.002), (0.134, 0.008), (0.140, 0.018), (0.132, 0.028), (0.138, 0.040), (0.130, 0.052), (0.134, 0.062), (0.116, 0.070), (0.0, 0.074), (-0.116, 0.070), (-0.132, 0.058), (-0.128, 0.030), (-0.134, 0.010), (-0.120, 0.002)]
    grapes = [(0.026 * math.sin(2.4 * k) * (1 - k / 17) * 1.7, -0.035 - 0.0110 * k, 0.026 * math.cos(2.4 * k) * (1 - k / 17) * 1.7) for k in range(15)]
    phial = {
        'flask': [(0.022, 0), (0.040, 0.006), (0.056, 0.022), (0.062, 0.045), (0.057, 0.068), (0.041, 0.087), (0.020, 0.099), (0.0135, 0.113), (0.012, 0.168), (0.023, 0.178), (0.024, 0.184)],
        'still': [(0.040, 0), (0.045, 0.006), (0.045, 0.080), (0.040, 0.092), (0.020, 0.101), (0.0145, 0.111), (0.0135, 0.148), (0.024, 0.153), (0.024, 0.162)],
        'jar': [(0.038, 0), (0.040, 0.005), (0.040, 0.096), (0.036, 0.106), (0.020, 0.113), (0.0170, 0.121), (0.0165, 0.138), (0.027, 0.142), (0.027, 0.150)],
        'gourd': [(0.024, 0), (0.042, 0.007), (0.049, 0.025), (0.046, 0.045), (0.031, 0.062), (0.0165, 0.072), (0.0125, 0.090), (0.0125, 0.172), (0.023, 0.182), (0.024, 0.188)],
    }                                                                   # as they were blown at Rome: a globe, a cylinder and a square bottle with a strap to lift them by, a flat bulb; long necks, flat lips

    def blown(kind, sides, tol, turns):
        """One of those bottles. The square one was blown into a box: square to its shoulder, then round."""
        prof = lean(phial[kind], tol) if tol > 0.002 else lean(square.smooth(phial[kind], 2), tol)
        def out(q, y, a):
            return q / max(abs(math.sin(a)), abs(math.cos(a)), 0.80) if kind == 'jar' and y < 0.110 else q
        rings = [[(out(q, y, a) * math.sin(a), y, out(q, y, a) * math.cos(a)) for a in (TAU * (k + 0.5) / sides for k in range(sides))] for q, y in prof]
        strap = {'still': [(0.0135, 0.143), (0.030, 0.146), (0.040, 0.132), (0.038, 0.090)], 'jar': [(0.0165, 0.134), (0.032, 0.137), (0.041, 0.125), (0.038, 0.100)]}.get(kind)
        return geo(join(loft(rings), *([tube(kit.spline([(q, y, 0) for q, y in strap], turns), 0.0046, 3, caps=False)] if strap else [])))

    def pome(sides, whole):                                             # an apple: broad at the shoulder, dimpled, its stalk standing in the dimple
        body = [(0.033, 0.010)] * whole + [(0.0435, 0.036), (0.038, 0.060), (0.014, 0.0735), (0, 0.064)]
        return soft(join(lathe(body, sides), tube([(0, 0.062, 0), (0.004, 0.086, 0.002)], 0.0019, 3, caps=False)), 85)

    def cleft(sides, whole):                                            # a peach: round, with a cleft from its stalk down one side
        def out(k):
            a = TAU * k / sides
            return 0.88 if k == 0 else 0.985 if k in (1, sides - 1) else 1.0 + 0.02 * math.cos(2 * a)
        body = [(0.034, 0.011)] * whole + [(0.0445, 0.038), (0.039, 0.061), (0.014, 0.0765), (0.003, 0.073)]
        return soft(loft([[(q * out(k) * math.sin(TAU * k / sides), y, q * out(k) * math.cos(TAU * k / sides)) for k in range(sides)] for q, y in body]), 85)

    def lying(prof, sides):                                             # a lemon or a plum on its side, its ends along x
        return soft(move(turn(lathe(prof, sides), 'z', 78), 0, max(q for q, _ in prof), 0), 85)

    def haunch(at):                                                     # a pig's leg by its hock: a thin shank, a broad flat butt, the cut side to +z
        rings = []
        for y, x, a, b in at:
            ring = []
            for j in range(14):
                c, s = math.cos(TAU * j / 14), math.sin(TAU * j / 14)
                ring.append((x + a * s, y + 0.012 * s * (a > 0.06), b * c * (0.62 if c > 0 and a > 0.06 else 1.0) if abs(c) > 1e-6 else 0.0))
            rings.append(ring)
        return loft(rings)

    def cut_face(x, y, a, b, z, high):                                  # what the knife left: an oval a little proud of the rind
        egg = lambda q: [(x + a * q * math.sin(TAU * k / 16) * (1 - 0.20 * math.cos(TAU * k / 16)), y + b * q * math.cos(TAU * k / 16)) for k in range(16)]
        return loft([[(u, v, z) for u, v in egg(1.0)], [(u, v, z + high) for u, v in egg(0.90)], [(u, v, z + 1.25 * high) for u, v in egg(0.35)]])

    def slumped(prof, n):                                               # an open sack, its mouth rolled down: it has settled to one side and stands in soft folds
        rows = []
        for q, y in prof:
            row = []
            for a in (TAU * j / n for j in range(n)):
                lean, fold = 0.5 + 0.5 * math.cos(a - 0.8), 1 + (0.030 * math.sin(3 * a + 9 * y) + 0.030 * math.sin(5 * a - 11 * y)) * (q > 0.1)
                row.append((q * (fold + 0.10 * lean * math.sin(math.pi * min(1.0, y / 0.36))) * math.sin(a), y * (1 - 0.13 * lean * (q > 0.1)), q * (fold + 0.10 * lean * math.sin(math.pi * min(1.0, y / 0.36))) * math.cos(a)))
            rows.append(row)
        return loft(rows)

    def cloves(n):                                                      # a string of garlic: heads of three cloves each, their necks plaited up the string
        out = []
        for k in range(n):                                              # each on its side, its roots outward
            a, y = 2.2 * k, -0.105 - 0.056 * k
            head = loft([[(q * (1.0 if j % 2 else 0.90) * math.sin(TAU * j / 6), h, q * (1.0 if j % 2 else 0.90) * math.cos(TAU * j / 6)) for j in range(6)] for q, h in ((0.013, -0.021), (0.030, -0.006), (0.021, 0.013), (0.005, 0.034))])
            out.append(move(turn(turn(head, 'x', -48), 'y', math.degrees(a)), 0.024 * math.sin(a), y, 0.024 * math.cos(a)))
        return out

    def link(long, thick, bend, sides, n):                              # a sausage: full, a little bent, shrunk in ridges where it has dried, twisted off at both ends
        pts = [((t - 0.5) * long, -bend * (2 * t - 1) ** 2, 0.0) for t in np.linspace(0, 1, n)]
        return tube(pts, [max(0.22 * thick, thick * (1 - abs(2 * t - 1) ** 5) ** 0.5 * (1 + 0.05 * (-1) ** j)) for j, t in enumerate(np.linspace(0, 1, n))], sides)
    made.update({
        'jug': ('stone-clay', pot(JUG, 14, lip(0.056, 0.324, 0.05), ear([(0.036, 0.300, 0), (0.084, 0.312, 0), (0.112, 0.262, 0), (0.106, 0.200, 0), (0.090, 0.168, 0)]))),
        'crock': ('stone-clay', geo(join(lathe(lean(CROCK, 0.005) + [(0, 0.190)], 12), *[far_ear([(s * 0.092, 0.176, 0), (s * 0.128, 0.166, 0), (s * 0.126, 0.136, 0), (s * 0.103, 0.120, 0)], 0.008) for s in (-1, 1)]))),
        'crock-lid': ('stone-wood-worn', geo(lathe([(0.088, 0.224), (0.091, 0.232), (0.086, 0.242), (0.012, 0.249), (0.018, 0.264), (0, 0.276)], 12))),
        'crock-cloth': ('stone-cloth-cream', geo(lathe([(0.108, 0.180), (0.080, 0.206), (0.094, 0.222), (0.088, 0.238), (0, 0.244)], 12))),
        'vase': ('stone-glaze-blue', geo(lathe(lean(VASE, 0.0045) + [(0, 0.262)], 11))),
        'urn': ('stone-clay', pot(URN, 18, lip(0.146, 0.568, 0.07), *[ear([(s * 0.112, 0.500, 0), (s * 0.182, 0.505, 0), (s * 0.212, 0.440, 0), (s * 0.182, 0.340, 0)], 0.014) for s in (-1, 1)])),
        'bowl': ('stone-clay', geo(lathe([(0.042, 0), (0.080, 0.030), (0.102, 0.068), (0.093, 0.064), (0, 0.018)], 12))),
        'plate': ('stone-glaze-green', geo(lathe([(0.060, 0), (0.118, 0.022), (0.124, 0.028), (0.066, 0.013), (0, 0.011)], 16))),
        'cup': ('stone-glaze-honey', geo(lathe([(0.027, 0), (0.038, 0.030), (0.040, 0.067), (0.033, 0.062), (0, 0.030)], 12))),
        'amphora': ('stone-clay', geo(join(lathe([(0, 0), (0.018, 0.002), (0.026, 0.040), (0.062, 0.130), (0.094, 0.250), (0.100, 0.320), (0.088, 0.400), (0.046, 0.466), (0.033, 0.586), (0.050, 0.600), (0.050, 0.624), (0, 0.610)], 12), *[ear([(s * 0.034, 0.580, 0), (s * 0.084, 0.578, 0), (s * 0.100, 0.500, 0), (s * 0.080, 0.424, 0)]) for s in (-1, 1)]))),
        'bung': ('stone-wax', geo(lathe([(0.030, 0.612), (0.052, 0.606), (0.054, 0.628), (0.036, 0.640), (0.030, 0.662), (0, 0.664)], 10))),
        'loaf': ('stone-bread', geo(loft(round_loaf, caps=False))),
        'loaf~': ('stone-bread', geo(loft(loaf, caps=False))),
        'long': ('stone-bread', geo(loft([[(x, 0.036 + 0.036 * k * math.sin(TAU * j / 8) - 0.010 * (1 - k), 0.048 * k * math.cos(TAU * j / 8)) for j in range(8)] for x, k in ((-0.215, 0.12), (-0.190, 0.66), (-0.120, 0.98), (-0.070, 0.85), (0.0, 1.02), (0.070, 0.85), (0.125, 0.98), (0.212, 0.12))]))),
        'basket': ('stone-wicker', market.made('basket')),
        'basket~': ('stone-wicker', geo(square.woven([(0.104, 0), (0.121, 0.010), (0.160, 0.092), (0.181, 0.146)], [(0.150, 0.080), (0.004, 0.076)], (0.180, 0.150), 14, 6, 0.0098, 2))),
        'hoop': ('stone-wicker', geo(join(*[tube([((0.180 + 0.007 * math.cos(9 * a + s)) * math.cos(a), 0.162 + (0.200 + 0.007 * math.cos(9 * a + s)) * math.sin(a), 0.007 * math.sin(9 * a + s)) for a in [math.pi * j / 14 for j in range(15)]], 0.0075, 3, caps=False) for s in (0.0, math.pi)]))),
        'fruit': ('stone-fruit-red', pome(11, True)),
        'apple': ('stone-fruit-red', pome(11, True)),
        'peach': ('stone-fruit-rose', cleft(12, True)),
        'lemon': ('stone-fruit-gold', lying([(0, -0.049), (0.024, -0.038), (0.037, -0.006), (0.015, 0.037), (0.0088, 0.050), (0, 0.057)], 9)),
        'plum': ('stone-fruit-plum', lying([(0, -0.046), (0.028, -0.032), (0.036, 0.002), (0.026, 0.034), (0, 0.044)], 9)),
        'grapes': ('stone-fruit-plum', soft(join(tube([(0, 0, 0), (0.004, -0.04, 0)], 0.003, 4), *[move(lathe([(0, -0.018), (0.015, -0.008), (0.015, 0.008), (0, 0.018)], 6), *p) for p in grapes]), 85)),
        'melon': ('stone-melon', geo(loft([[(0.098 * k * (1 - 0.05 * (j % 3 == 0)) * math.sin(TAU * j / 21), y, 0.098 * k * (1 - 0.05 * (j % 3 == 0)) * math.cos(TAU * j / 21)) for j in range(21)] for y, k in ((0.002, 0.42), (0.022, 0.76), (0.055, 0.98), (0.088, 0.98), (0.120, 0.78), (0.141, 0.40))]))),
        'folded': ('stone-cloth-cream', geo(prism(fold, -0.19, 0.19, 'x'))),
        'bolt': ('stone-cloth-cream', geo(turn(join(lathe([(0, -0.268), (0.034, -0.292), (0.074, -0.288), (0.072, 0.290), (0.034, 0.292), (0, 0.268)], 11), block(0.0, 0.080, -0.285, 0.285, -0.080, -0.070, bevel=0)), 'x', 90))),
        'ewer': ('stone-bronze', geo(join(lathe([(0.052, 0), (0.040, 0.018), (0.090, 0.090), (0.096, 0.130), (0.076, 0.176), (0.032, 0.226), (0.034, 0.276), (0.060, 0.304), (0, 0.262)], 14), ear([(0.034, 0.284, 0), (0.072, 0.332, 0), (0.114, 0.296, 0), (0.112, 0.216, 0), (0.090, 0.156, 0)], 0.0075), ball(0.011, (0.074, 0.334, 0), 1)))),
        'pail': ('stone-bronze', geo(join(lathe([(0.072, 0), (0.088, 0.110), (0.096, 0.118), (0.096, 0.150), (0.106, 0.164), (0.092, 0.162), (0.066, 0.030), (0, 0.026)], 14), ear([(0.100, 0.156, 0), (0.094, 0.220, 0), (0.056, 0.258, 0), (0, 0.270, 0), (-0.056, 0.258, 0), (-0.094, 0.220, 0), (-0.100, 0.156, 0)], 0.0055)))),
        'cauldron': ('stone-copper', geo(join(lathe([(0, 0), (0.090, 0.006), (0.164, 0.050), (0.197, 0.130), (0.172, 0.220), (0.196, 0.250), (0.150, 0.080), (0, 0.030)], 16), *[tkit.to_bm(torus(0.034, 0.0070, 7, 3).xf(shift(s * 0.204, 0.192, 0) @ rot('y', 12))) for s in (-1, 1)]))),
        'apple-low': ('stone-fruit-red', pome(11, False)),                 # what lies in the lower layers shows its top alone
        'peach-low': ('stone-fruit-rose', cleft(11, False)),
        'dish': ('stone-bronze', geo(lathe([(0.072, 0), (0.138, 0.028), (0.078, 0.014), (0, 0.026)], 14))),
        'pan': ('stone-copper', geo(join(lathe([(0, -0.40), (0.108, -0.397), (0.135, -0.348), (0.108, -0.390), (0, -0.392)], 16), kit.sweep([(0.124, -0.356, 0), (0.142, -0.330, 0), (0.120, -0.200, 0), (0.030, -0.050, 0), (0.0, -0.014, 0)], kit.square(0.020, 0.007), side=(0, 0, 1)), tkit.to_bm(torus(0.012, 0.004, 7, 3))))),
        'ladle': ('stone-bronze', geo(join(lathe([(0, -0.420), (0.026, -0.414), (0.040, -0.392), (0.043, -0.372), (0.036, -0.392), (0, -0.408)], 12), tube([(0.040, -0.374, 0), (0.044, -0.28, 0), (0.040, -0.08, 0), (0.020, -0.012, 0), (0.0, 0.0, 0), (-0.010, -0.016, 0)], 0.005, 5)))),
        'lamp': ('stone-clay', geo(join(lathe([(0.036, 0), (0.056, 0.018), (0.046, 0.032), (0.026, 0.028), (0, 0.024)], 12), tube([(0.040, 0.018, 0), (0.072, 0.022, 0), (0.090, 0.026, 0)], [0.022, 0.016, 0.013], 6), ear([(-0.046, 0.014, 0), (-0.074, 0.020, 0), (-0.078, 0.042, 0), (-0.046, 0.032, 0)], 0.006)))),
        'sack': ('stone-rope', soft(flora.rough(slumped([(0.15, 0), (0.205, 0.022), (0.232, 0.085), (0.224, 0.170), (0.192, 0.300), (0.190, 0.345), (0.222, 0.335), (0.232, 0.362), (0.214, 0.398), (0.176, 0.385), (0.156, 0.330), (0.01, 0.31)], 14), 0.016, 6.0, 3), 70)),
        'grain': ('stone-cloth-ochre', geo(flora.rough(lathe([(0.170, 0.330), (0.120, 0.372), (0.050, 0.402), (0, 0.410)], 12), 0.008, 14.0, 2))),
        'scoop': ('stone-wood-worn', geo(join(loft([[(x, 0.0 + 0.032 * k * math.cos(a), 0.034 * k * math.sin(a)) for a in [math.pi * (0.5 + j / 6) for j in range(7)]] + [(x, 0.004 * k, 0.026 * k * (1 - 2 * j / 6)) for j in range(1, 6)] for x, k in ((0.0, 0.6), (0.02, 1.0), (0.11, 0.9))]), tube([(0, -0.012, 0), (-0.10, 0.012, 0)], 0.009, 6)))),
        'ham': ('stone-ham', soft(flora.rough(haunch([(-0.030, 0.004, 0.008, 0.008), (-0.040, 0.004, 0.019, 0.017), (-0.062, 0.002, 0.021, 0.019), (-0.090, 0.000, 0.016, 0.016), (-0.160, -0.006, 0.026, 0.024), (-0.225, -0.012, 0.047, 0.040), (-0.295, -0.010, 0.080, 0.056), (-0.365, 0.002, 0.107, 0.066), (-0.430, 0.012, 0.112, 0.066), (-0.485, 0.018, 0.090, 0.054), (-0.515, 0.022, 0.050, 0.032), (-0.522, 0.022, 0.012, 0.010)]), 0.007, 9.0, 5), 60)),
        'ham-fat': ('stone-bread', geo(cut_face(0.008, -0.400, 0.086, 0.100, 0.028, 0.017))),
        'ham-lean': ('stone-meat', geo(cut_face(0.012, -0.405, 0.071, 0.082, 0.043, 0.007))),
        'ham-cord': ('stone-rope', geo(join(tube([(0.020 * math.sin(2.5 * TAU * k / 18), -0.070 - 0.022 * k / 18, 0.020 * math.cos(2.5 * TAU * k / 18)) for k in range(19)], 0.0045, 3, caps=False), *[tube([(s * 0.019, -0.074, 0.004), (s * 0.026, -0.040, 0.006), (0, 0.004, 0)], 0.0040, 3, caps=False) for s in (-1, 1)]))),      # two turns over the hock and up to the hook
        'garlic': ('stone-wax', soft(join(*cloves(6)), 85)),
        'garlic-plait': ('stone-straw', geo(tube([(0.007 * math.sin(2.1 * k), 0.004 - 0.044 * k, 0.007 * math.cos(2.1 * k)) for k in range(9)], [0.004, 0.008, 0.013, 0.010, 0.013, 0.010, 0.012, 0.009, 0.005], 3))),
        'sausage': ('stone-meat', soft(link(0.070, 0.0185, 0.008, 7, 6), 85)),
        'salami': ('stone-ham', soft(join(turn(link(0.34, 0.026, 0.012, 8, 9), 'z', 90), tube([(-0.010, 0.166, 0), (0, 0.20, 0)], 0.003, 3), *[tube([(q * math.sin(TAU * k / 9) - 0.010 * abs(y / 0.17) ** 2, y, q * math.cos(TAU * k / 9)) for k in range(10)], 0.0030, 3, caps=False) for y, q in ((-0.06, 0.0275), (0.07, 0.0275))]), 85)),
        'wheel': ('stone-cheese', soft(lathe([(0.146, 0), (0.162, 0.008), (0.170, 0.026), (0.171, 0.050), (0.164, 0.078), (0.148, 0.090), (0, 0.093)], 18), 60)),
        'cut': ('stone-cheese', geo(prism([(0, 0)] + [(0.150 * math.sin(a), 0.150 * math.cos(a)) for a in [0.9 * j / 5 for j in range(6)]], 0.0, 0.085, 'y', 0.004))),
        'crate': ('stone-wood-worn', geo(join(*[block(-0.24, 0.24, 0.014 + 0.058 * j, 0.062 + 0.058 * j, s * 0.150 - 0.007, s * 0.150 + 0.007, bevel=0) for j in range(3) for s in (-1, 1)], *[block(s * 0.235 - 0.007, s * 0.235 + 0.007, 0.014 + 0.058 * j, 0.062 + 0.058 * j, -0.150, 0.150, bevel=0) for j in range(3) for s in (-1, 1)], block(-0.235, 0.235, 0.0, 0.016, -0.150, 0.150, bevel=0), *[block(sx * 0.212 - 0.014, sx * 0.212 + 0.014, 0.0, 0.186, sz * 0.134 - 0.012, sz * 0.134 + 0.012, bevel=0) for sx in (-1, 1) for sz in (-1, 1)]))),
        'crate-in': ('stone-straw', geo(flora.rough(tkit.dice(block(-0.225, 0.225, 0.10, 0.135, -0.140, 0.140, bevel=0), 0.11), 0.018, 20.0, 1))),
        'book': ('stone-leather', geo(join(loft([[(-0.020, y, -0.080), (0.020, y, -0.080), (0.020, y, 0.070), (0.0, y, 0.080), (-0.020, y, 0.070)] for y in (0.0, 0.230)]), *[prism([(-0.0215, 0.070), (0.0215, 0.070), (0.0, 0.085)], y, y + 0.012, 'y') for y in (0.040, 0.176)]))),
        'set': ('stone-leather', geo(join(*[loft([[(x - hw, y, -0.080), (x + hw, y, -0.080), (x + hw, y, 0.066 - dz), (x, y, 0.076 - dz), (x - hw, y, 0.066 - dz)] for y in (0.0, h)]) for x, hw, h, dz in ((-0.082, 0.0185, 0.226, 0.0), (-0.040, 0.0205, 0.232, 0.006), (0.000, 0.0165, 0.214, 0.0), (0.038, 0.0195, 0.229, 0.010), (0.078, 0.0180, 0.222, 0.003))]))),
        'mortar': ('stone-marble', geo(join(lathe([(0, 0), (0.052, 0), (0.054, 0.010), (0.036, 0.022), (0.060, 0.050), (0.076, 0.096), (0.080, 0.106), (0.066, 0.104), (0.040, 0.050), (0, 0.040)], 16), tube([(0.010, 0.052, 0.0), (0.040, 0.100, 0.012), (0.082, 0.168, 0.030)], [0.017, 0.010, 0.014], 7)))),
        'stool': ('stone-wood-worn', geo(join(lathe([(0, 0.415), (0.150, 0.415), (0.162, 0.424), (0.160, 0.446), (0, 0.446)], 13), *[tube([(0.165 * math.sin(a), 0.0, 0.165 * math.cos(a)), (0.130 * math.sin(a), 0.20, 0.130 * math.cos(a)), (0.095 * math.sin(a), 0.42, 0.095 * math.cos(a))], [0.015, 0.020, 0.016], 6) for a in (0.3, 0.3 + TAU / 3, 0.3 + 2 * TAU / 3)], *[tube([(0.135 * math.sin(a), 0.17, 0.135 * math.cos(a)), (0.135 * math.sin(a + TAU / 3), 0.17, 0.135 * math.cos(a + TAU / 3))], 0.010, 3) for a in (0.3, 0.3 + TAU / 3, 0.3 + 2 * TAU / 3)]))),
        'broom': ('stone-straw', geo(loft([[((r_ * (1 + 0.22 * (k % 2))) * math.sin(TAU * k / 12), y - 0.02 * (k % 3) * (r_ > 0.05), 0.62 * r_ * (1 + 0.22 * (k % 2)) * math.cos(TAU * k / 12)) for k in range(12)] for r_, y in ((0.018, 0.40), (0.026, 0.30), (0.048, 0.16), (0.082, 0.04))]))),
        'stick': ('stone-wood-worn', geo(lathe([(0.024, 0.26), (0.030, 0.30), (0.026, 0.35), (0.012, 0.37), (0.013, 0.90), (0.011, 1.42), (0, 1.43)], 7))),
        'apron': ('stone-leather', merge([sheet(lambda s, t: ((s - 0.5) * (0.075 + 0.33 * min(1.0, 1.5 * t) ** 0.7) + 0.012 * t, -0.05 - (0.80 - 0.05 * math.sin(7 * s)) * t, 0.030 + (0.010 + 0.024 * t) * math.sin(19 * s + 0.6 + 1.1 * t)), 16, 4, 0.007), geo(tube(kit.spline([(-0.034, -0.052, 0.03), (-0.012, 0.004, 0.034), (0.012, 0.004, 0.034), (0.034, -0.052, 0.03)], 2), 0.005, 4)), geo(tube([(0, 0.0, -0.02), (0, 0.012, 0.050)], 0.011, 6))])),
        'scale': ('stone-bronze', geo(join(tube([(0, 0.0, 0), (0, 0.40, 0)], 0.008, 7), lathe([(0.072, 0), (0.070, 0.010), (0.014, 0.024), (0, 0.040)], 14), tube([(-0.200, 0.375, 0), (-0.10, 0.398, 0), (0, 0.392, 0), (0.10, 0.386, 0), (0.200, 0.355, 0)], [0.004, 0.006, 0.009, 0.006, 0.004], 6), ball(0.014, (0, 0.412, 0), 1), *[tube([(s * 0.200, y, 0), (s * 0.200 + 0.062 * math.sin(a), y - 0.20, 0.062 * math.cos(a))], 0.0016, 3) for s, y in ((-1, 0.373), (1, 0.353)) for a in (0, TAU / 3, 2 * TAU / 3)], *[move(lathe([(0, 0), (0.030, 0.002), (0.066, 0.014), (0.030, 0.007), (0, 0.005)], 12), s * 0.200, y - 0.214, 0) for s, y in ((-1, 0.373), (1, 0.353))]))),
        'tablet': ('stone-timber-dark', geo(join(block(-0.075, 0.075, 0, 0.108, -0.006, 0.006, bevel=0.003)))),
        'wax': ('stone-wax', geo(block(-0.062, 0.062, 0.013, 0.095, 0.002, 0.0072, bevel=0))),
        **{'price-%d' % k: ('stone-leather', priced(k)) for k in range(4)},
        'cork': ('stone-wood-worn', geo(lathe([(0.012, 0), (0.016, 0.020), (0, 0.021)], 7))),
        'label': ('stone-paper', geo(loft([[(0.0462 * math.sin(a), y, 0.0462 * math.cos(a)) for a in (-0.42, -0.14, 0.14, 0.42)] + [(0.0440 * math.sin(a), y, 0.0440 * math.cos(a)) for a in (0.42, 0.14, -0.14, -0.42)] for y in (0.030, 0.076)]))),
        'label-flat': ('stone-paper', geo(loft([[(x, y, z) for x, z in ((-0.024, 0.0405), (0.024, 0.0405), (0.024, 0.0425), (-0.024, 0.0425))] for y in (0.030, 0.076)]))),
        **{'phial-' + k: ('stone-glass', blown(k, 18, 0.0009, 2)) for k in phial},
        **{'phial-' + k + '~': ('stone-glass', blown(k, 12 if k == 'jar' else 9, 0.0070, 1)) for k in phial},
    })
    # and what stands on a shelf at the back, three metres from anyone, with fewer sides and simpler handles
    made.update({
        'jug~': ('stone-clay', geo(join(lathe(lean(JUG, 0.008) + [(0, 0.290)], 10), far_ear([(0.036, 0.300, 0), (0.084, 0.312, 0), (0.112, 0.250, 0), (0.090, 0.168, 0)])))),
    })
    made['apron'] = ('stone-leather', detail.seen(made['apron'][1], lambda P: np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] > -1e-9))      # its back is to the door
    made['set'] = ('stone-leather', detail.seen(made['set'][1], lambda P: (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1:] > [[-1e-9, -1e-9]]).all(axis=1)))      # its back is to the case and its foot on the shelf
    made['phial-top'] = {k: p[-1][1] for k, p in phial.items()}
    return made


TRADE = {('row-west', 0): 'cloth', ('row-west', 1): 'bronze', ('row-west', 2): 'fruit', ('row-west', 3): 'oil', ('row-west', 4): 'jars', ('row-west', 5): 'herbs', ('bakery', 0): 'loaves', ('bakery', 2): 'cheese'}
FRUIT = (('stone-fruit-red',), ('stone-fruit-gold',), ('stone-fruit-plum',), ('stone-fruit-green', 'stone-fruit-green', 'stone-fruit-red'), ('stone-fruit-rose',))      # apples, lemons, plums, green apples with a red one among them, peaches
KIND = {'stone-fruit-red': 'apple', 'stone-fruit-green': 'apple', 'stone-fruit-gold': 'lemon', 'stone-fruit-plum': 'plum', 'stone-fruit-rose': 'peach'}      # a fruit's shape by its paint: whatever else is heaped in a basket (eggs, say) is a plum's
PHIAL = ('lit-phial-cyan', 'lit-phial-magenta', 'lit-phial-amber', 'lit-phial-green', 'lit-phial-violet')
BY_DAY = dict(zip(PHIAL, ('stone-glaze-blue', 'stone-glaze-red', 'stone-glaze-honey', 'stone-glass', 'stone-glaze-green')))


def lamp_of_three():
    """A bronze lamp as they hung over a counter: a closed round body on a foot, a lid with a knob over the hole it is filled by, three long
    nozzles that widen round their wicks, a leaf curled up between each two, and from the leaves three chains to a ring."""
    def nozzle(a):
        rings = []
        for d, y, w, h in ((0.046, 0.004, 0.021, 0.018), (0.080, 0.009, 0.0125, 0.0125), (0.111, 0.020, 0.0205, 0.0125), (0.129, 0.0255, 0.0185, 0.0085), (0.141, 0.030, 0.0090, 0.0035)):
            rings.append([(w * math.sin(TAU * j / 8), y + h * min(0.72, math.cos(TAU * j / 8)), d) for j in range(8)])
        return turn(loft(rings), 'y', math.degrees(a))

    def leaf_(a):
        rows = ((0.052, 0.018, 0.010), (0.070, 0.026, 0.014), (0.083, 0.040, 0.011), (0.084, 0.055, 0.007), (0.076, 0.062, 0.003))
        return turn(loft([[(-w, y, d), (0, y - 0.003, d + 0.003), (w, y, d), (0, y + 0.003, d - 0.003)] for d, y, w in rows]), 'y', math.degrees(a))

    def chain(a):
        p, q = np.array([0.080 * math.sin(a), 0.052, 0.080 * math.cos(a)]), np.array([0.006 * math.sin(a), 0.318, 0.006 * math.cos(a)])
        return tube([tuple(p + (q - p) * t) for t in np.linspace(0, 1, 7)], [0.0036 if j % 2 else 0.0020 for j in range(7)], 3)
    body = [(0, -0.030), (0.028, -0.030), (0.019, -0.018), (0.050, -0.003), (0.063, 0.012), (0.059, 0.025), (0.034, 0.035), (0.033, 0.041), (0.008, 0.050), (0.0095, 0.060), (0, 0.067)]
    thirds = [TAU * k / 3 for k in range(3)]
    return soft(join(lathe(body, 14), *[nozzle(0.5 + a) for a in thirds], *[leaf_(0.5 + TAU / 6 + a) for a in thirds], *[chain(0.5 + TAU / 6 + a) for a in thirds], tkit.to_bm(torus(0.011, 0.003, 8, 3).xf(shift(0, 0.326, 0)))), 66)


def faced(m, T, wide, high, cols, face, r, layer):
    """The face of a counter, wide by high, standing proud of the plane z = 0 of T."""
    if face == 'broken':                                                # the pieces are what is nearest each of a loose grid of points, less the mortar
        nx, ny = max(2, round(wide / 0.235)), 4
        P = [((i + 0.5 + 0.62 * (r.random() - 0.5) + 0.25 * (j % 2) - 0.12) * wide / nx, 0.03 + (j + 0.5 + 0.55 * (r.random() - 0.5)) * (high - 0.03) / ny) for j in range(ny) for i in range(nx)]
        cut, deck = {}, sorted(BROKEN, key=lambda _: r.random())
        for i, p in enumerate(P):
            o = [(0.008, 0.032), (wide - 0.008, 0.032), (wide - 0.008, high - 0.004), (0.008, high - 0.004)]
            for q in P[:i] + P[i + 1:]:
                d = math.hypot(q[0] - p[0], q[1] - p[1])
                n = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
                e = [(x - p[0]) * n[0] + (y - p[1]) * n[1] - d / 2 + 0.006 for x, y in o]
                new = []
                for k in range(len(o)):
                    a, b, ea, eb = o[k - 1], o[k], e[k - 1], e[k]
                    if (ea < 0) != (eb < 0):
                        t = ea / (ea - eb)
                        new.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                    if eb < 0:
                        new.append(b)
                o = new
                if len(o) < 3:
                    break
            o = [v for k, v in enumerate(o) if math.hypot(v[0] - o[k - 1][0], v[1] - o[k - 1][1]) > 0.012]
            if len(o) < 3:
                continue
            cx, cy, out = sum(x for x, _ in o) / len(o), sum(y for _, y in o) / len(o), 0.014 + 0.012 * r.random()
            ring = lambda k, z: [(cx + (x - cx) * k, cy + (y - cy) * k, z) for x, y in o]
            cut.setdefault(deck[i % len(deck)], []).append(loft([ring(1.0, -0.004), ring(1.0, out - 0.007), ring(0.93, out)]))
        for mat, some in cut.items():
            m.add(mat, detail.seen(geo(join(*some)), lambda P: np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] > -1e-9).xf(T), layer)      # less their backs, in the mortar
        return
    w = wide / cols
    m.add('stone-marble', geo(join(block(0, wide + 0.03 * (cols > 1), 0.0, 0.115, -0.01, 0.030, bevel=0.008), block(0, wide + 0.02 * (cols > 1), high - 0.055, high + 0.01, -0.01, 0.022, bevel=0.006),
                                   *[block(max(0, w * k - 0.035), min(wide, w * k + 0.035), 0.10, high - 0.04, -0.01, 0.020, bevel=0.005) for k in range(cols + 1)])).xf(T), layer)
    slab = proto('counter-slab', lambda: loft([[(sx * (0.5 - d), sy * (0.5 - d), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d, z in ((0, 0.0), (0, 0.006), (0.030, 0.010), (0.045, 0.003), (0.060, 0.003), (0.075, 0.012))]))
    disc = proto('counter-disc', lambda: turn(lathe([(0.150, 0), (0.150, 0.012), (0.138, 0.018), (0.128, 0.010), (0.120, 0.012), (0, 0.014)], 24), 'x', 90))
    gem = proto('counter-gem', lambda: loft([[(0, -0.19 * d, z), (0.15 * d, 0, z), (0, 0.19 * d, z), (-0.15 * d, 0, z)] for d, z in ((1, 0.0), (1, 0.010), (0.90, 0.016), (0.82, 0.008), (0.76, 0.012))]))
    for k in range(cols):
        C = T @ shift(w * (k + 0.5), (0.115 + high - 0.055) / 2, 0.002)
        a, b = (('stone-basalt', 'stone-fur-tan'), ('stone-fruit-rose', 'stone-marble'))[k % 2] if face == 'disc' else (('stone-granite', 'stone-skin-deep'), ('stone-fur-tan', 'stone-basalt'))[k % 2]      # the wall's own paints would peel here
        lay(m, a, slab, [C @ sized(w - 0.070 if cols > 1 else w - 0.06, high - 0.170, 1)], layer)
        lay(m, b, disc if face == 'disc' else gem, [C @ shift(0, 0, 0.008)], layer)


BROKEN = ('stone-marble',) * 3 + ('stone-travertine',) * 2 + ('stone-granite',) * 3 + ('stone-basalt',) * 2 + ('stone-fruit-rose', 'stone-fur-tan', 'stone-skin-deep')


class Shop:
    """A shop's room, in metres from its arch's left foot: x along the front (0 to its width), y up, z back from the street (below 0)."""

    def __init__(self, m, M, o, layer, seed):
        self.m, self.w, self.layer, self.kind = m, o['w'], layer, TRADE.get(tuple(seed)[:2], 'none')
        self.M = np.array(M) @ shift(o['u'] - o['w'] / 2, 0, 0)
        self.r = tkit.rng(('shop front', seed))
        self.at, self.far = {}, False

    def set(self, what, x, y, z, yaw=None, size=1.0, mat=None, tilt=None, layer=None):
        L = place(round(x, 2), round(y, 3), round(z, 2), 22.5 * int(self.r.random() * 16) if yaw is None else 2.5 * round(yaw / 2.5))      # turned and sized by steps: whole numbers pack well
        size = round(size * 20) / 20 if isinstance(size, (int, float)) else size
        if tilt:
            tilt = (tilt[0], 4 * round(tilt[1] / 4))
            L = L @ rot(*tilt)
        if self.far and what + '~' in goods():
            what += '~'
        self.at.setdefault((what, mat, layer or self.layer), []).append(self.M @ L @ sized(*((size,) * 3 if isinstance(size, (int, float)) else size)))

    def add(self, mat, shape, layer=None):
        lay(self.m, mat, shape, [self.M], layer or self.layer)

    def boards(self, mat, cuts):
        """Plain sawn boards, each [x0, x1, y0, y1, z0, z1]: one board, cut to every length."""
        lay(self.m, mat, proto('board', lambda: block(-0.5, 0.5, -0.5, 0.5, -0.5, 0.5, bevel=0)), [self.M @ shift((a + b) / 2, (c + d) / 2, (e + f) / 2) @ sized(b - a, d - c, f - e) for a, b, c, d, e, f in cuts], self.layer)

    def done(self):
        made = goods()
        for (what, mat, layer), Ts in self.at.items():
            lay(self.m, mat or made[what][0], made[what][1], Ts, layer)

    # things of more than one piece
    def pot(self, what, x, y, z, size=1.0, glaze=None, yaw=None):
        """A pot, glazed or bare. The glaze's paint leaves its foot bare and runs down to it."""
        self.set(what, x, y, z, yaw, size, glaze)

    def phial(self, k, x, y, z, mat, size=1.0, label=True):
        yaw = 40 * (self.r.random() - 0.5)
        self.set('phial-' + k, x, y, z, yaw, size, mat)               # by day too: its finish is clear glass with a liquor in it then, and only after dark does that shine
        self.set('cork', x, y + size * (goods()['phial-top'][k] - 0.010), z, yaw, size * 1.15)
        if label and k in ('jar', 'still'):
            self.set('label-flat' if k == 'jar' else 'label', x, y, z, yaw, size)

    def basket(self, x, y, z, what='fruit', mats=(None,), size=1.0, hoop=False):
        self.set('basket', x, y, z, size=size)
        if hoop:
            self.set('hoop', x, y, z, size=size)
        if what == 'long':                                              # two at the bottom and three across them
            for bx, by, bz, yaw in ((0.0, 0.092, -0.05, 4), (0.0, 0.092, 0.05, -4), (-0.01, 0.140, -0.08, -6), (0.01, 0.146, 0.0, 8), (0.0, 0.140, 0.08, -2)):
                self.set(what, x + bx, y + by, z + bz, yaw, 0.70 * size, mats[0])
            return
        for k in range(13 if what == 'fruit' else 5):
            a, d = 2.4 * k, 0.108 if k < 8 else 0.056 if k < 12 else 0.0
            if what == 'fruit':
                kind = KIND.get(mats[k % len(mats)], 'plum')          # the lower ones show only their tops
                self.set(kind + '-low' if k < 8 and kind + '-low' in goods() else kind, x + size * d * math.sin(a), y + size * (0.118 + 0.040 * (k > 7) + 0.036 * (k > 11) + 0.012 * self.r.random()), z + size * d * math.cos(a), size=size * (0.85 + 0.25 * self.r.random()), mat=mats[k % len(mats)], tilt=('x', (16 if k < 8 else 60) * (self.r.random() - 0.5)))
            else:
                self.set(what, x + 0.05 * math.sin(a), y + 0.10 + 0.035 * k, z + 0.05 * math.cos(a), size=0.86 * size, mat=mats[k % len(mats)], tilt=('x', 22 * (self.r.random() - 0.5)))

    def crate(self, x, y, z, mats, yaw=0.0, lean=0.0):
        """A crate of fruit on straw, tipped to the street."""
        T = place(x, y, z, yaw) @ rot('x', lean)
        for what in ('crate', 'crate-in'):
            self.at.setdefault((what, None, self.layer), []).append(self.M @ T)
        more = tkit.rng(('heaped', round(x, 2), round(y, 2), round(z, 2)))      # of its own, so that what is set out after it stays where it was
        def one(u, v, up, r, low):
            mat = mats[int(r.random() * len(mats))]
            kind = KIND[mat]
            G = T @ shift(u, 0.118 + up + 0.010 * r.random(), v) @ rot('y', 45 * int(8 * r.random())) @ rot('x', 12 * (int(5 * r.random()) - 2)) @ sized(*[1.0 + 0.05 * int(3 * r.random())] * 3)
            self.at.setdefault((kind + '-low' if low and kind + '-low' in goods() else kind, mat, self.layer), []).append(self.M @ G)
        for i in range(5):
            for j in range(3):
                r = self.r if self.r.random() < 0.90 else more
                one(-0.172 + 0.086 * i + 0.010 * (r.random() - 0.5), -0.090 + 0.090 * j, 0.0, r, True)
        for i in range(4):                                              # and heaped over its edge: on the hollows between those, all but one or two
            for j in range(2):
                if more.random() < 0.74:
                    one(-0.129 + 0.086 * i + 0.016 * (more.random() - 0.5), -0.045 + 0.090 * j, 0.056, more, False)

    def pile(self, x, y, z, high, yaw=0.0, wide=1.0):
        for k in range(high):
            self.set('folded', x + 0.02 * (self.r.random() - 0.5), y + 0.072 * k, z + 0.02 * (self.r.random() - 0.5), yaw + 9 * (self.r.random() - 0.5), (wide * (0.92 + 0.10 * self.r.random()), 1.0, 1.0), self.r.choice(DYED))

    def shelf(self, x0, x1, y, z0=-2.60, z1=-2.24, mat='stone-timber', lip=False):
        self.add(mat, join(block(x0, x1, y - 0.035, y, z0, z1, bevel=0.006), *[prism([(z0, y - 0.24), (z0, y - 0.035), (z1 + 0.05, y - 0.035), (z0 + 0.10, y - 0.09)], x - 0.018, x + 0.018, 'x') for x in (x0 + 0.16, (x0 + x1) / 2, x1 - 0.16)]))
        if lip:                                                         # a brass rail, so nothing walks off
            self.add('stone-bronze', join(tube([(x0 + 0.02, y + 0.040, z1 - 0.012), (x1 - 0.02, y + 0.040, z1 - 0.012)], 0.0045, 5), *[tube([(x0 + 0.03 + (x1 - x0 - 0.06) * k / 6, y - 0.002, z1 - 0.012), (x0 + 0.03 + (x1 - x0 - 0.06) * k / 6, y + 0.040, z1 - 0.012)], 0.004, 5) for k in range(7)]))

    def bar(self, x0, x1, z0, z1, top=0.985, jars=(), face=None):
        """A counter with a moulded slab on it and storage jars let into its top. Its face, to the street and round the end that is seen: broken marble
        bedded in mortar, or slabs of coloured stone in a moulded frame, each with a disc or a lozenge let into it."""
        self.add('stone-travertine', block(x0, x1, 0, top - 0.065, z0, z1, bevel=0.01))
        for T, wide, cols in ((shift(x0, 0, z1), x1 - x0, 3), (shift(x1, 0, z1) @ rot('y', 90), z1 - z0, 1)) if face else ():
            faced(self.m, self.M @ T, wide, top - 0.085, cols, face, self.r, self.layer)
        self.add('stone-marble', join(block(x0 - 0.03, x1 + 0.04, top - 0.055, top, z0 - 0.04, z1 + 0.05, bevel=0.014), block(x0 - 0.012, x1 + 0.02, top - 0.085, top - 0.050, z0 - 0.02, z1 + 0.025, bevel=0.010)))
        lay(self.m, 'stone-clay', proto('mouth', lambda: lathe([(0.152, -0.004), (0.172, 0.018), (0.160, 0.036), (0.134, 0.034), (0.113, -0.010), (0.124, -0.12), (0, -0.13)], 20)), [self.M @ shift(x, top, z) for x, z in jars], self.layer)

    def table(self, x0, x1, z0, z1, top=0.90, mat='stone-wood-worn'):
        """A trestle table of four boards, none quite as long as the next."""
        n = 4
        for k in range(n):
            a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
            self.boards(mat, [(x0 - 0.03 * self.r.random(), x1 + 0.03 * self.r.random(), top - 0.042, top - 0.003 * (k % 2), a + 0.002, b - 0.002)])
        for x in (x0 + 0.20, x1 - 0.20):
            self.boards('stone-timber', [(x - 0.035, x + 0.035, top - 0.11, top - 0.042, z0 + 0.03, z1 - 0.03), (x - 0.018, x + 0.018, 0.28, 0.34, (z0 + z1) / 2 - 0.20, (z0 + z1) / 2 + 0.20)])
            lay(self.m, 'stone-timber', proto('leg', lambda: kit.sweep([(0, 0, 0.24), (0, 1, 0.12)], kit.square(0.052, 0.052, 0.007), side=(1, 0, 0))), [self.M @ shift(x, 0.03, (z0 + z1) / 2) @ rot('y', yaw) @ sized(1, top - 0.13, 1) for yaw in (0, 180)], self.layer)

    def door(self):
        """The straps, the latch and its ring on the back door."""
        b = self.w + 0.3                                                # parts.dark_room() hung the door from here
        self.add('stone-iron', join(*[prism([(b - 0.98, y - 0.022), (b - 0.42, y - 0.012), (b - 0.38, y - 0.028), (b - 0.33, y), (b - 0.38, y + 0.028), (b - 0.42, y + 0.012), (b - 0.98, y + 0.022)], -2.577, -2.566, 'z') for y in (0.42, 1.60)], block(b - 0.37, b - 0.31, 0.92, 1.08, -2.577, -2.566, bevel=0.003)))
        self.add('stone-bronze', join(kit.boss(0.024, 0.014, (b - 0.34, 1.04, -2.567), 'z', 10), tkit.to_bm(torus(0.036, 0.007, 12, 5).xf(shift(b - 0.34, 1.000, -2.546) @ rot('x', 12)))))

    def back(self):
        """What every shop has: a lamp on chains, a stool, an apron, a broom, a dish for the cat."""
        self.door()
        w, b = self.w, self.w + 0.3
        u, v, z, long = w / 2 + 0.24, 1.99, -1.02, 0.48 + w / 2                 # the lamp the room is lit by: a bronze dish of three wicks
        thirds = [0.5 + TAU * k / 3 for k in range(3)]
        if self.kind in ('herbs', 'cheese', 'loaves'):                  # three of the rooms have an iron hoop of candle ends for it
            hoop = tube([(0.122 * math.sin(TAU * k / 16), 0, 0.122 * math.cos(TAU * k / 16)) for k in range(17)], 0.0075, 4, caps=False)
            self.add('stone-iron', move(join(hoop, *[tube([(0.122 * math.sin(a + 0.4), 0.0, 0.122 * math.cos(a + 0.4)), (0, 0.24, 0)], 0.0035, 3) for a in thirds], *[move(lathe([(0, -0.012), (0.030, -0.004), (0.036, 0.008), (0, 0.004)], 9), 0.122 * math.sin(a), 0, 0.122 * math.cos(a)) for a in thirds], tube([(0, 0.24, 0), (0, long, 0)], 0.0045, 4)), u, v, z))
            self.add('stone-wax', move(join(*[move(lathe([(0, 0.004), (0.015, 0.004), (0.013, 0.020 + 0.008 * k), (0.010, 0.036), (0, 0.034)], 7), 0.122 * math.sin(a), 0, 0.122 * math.cos(a)) for k, a in enumerate(thirds)]), u, v, z))
        else:
            H = self.M @ shift(u, v, z)
            lay(self.m, 'stone-bronze-old', proto('lamp-of-three', lamp_of_three), [H], self.layer)
            lay(self.m, 'stone-soot', proto('lamp-wick', lambda: lathe([(0.0125, 0.0), (0.0125, 0.0015), (0, 0.0015)], 8)), [H @ shift(0.122 * math.sin(a), 0.0325, 0.122 * math.cos(a)) for a in thirds], self.layer)
            lay(self.m, 'stone-bronze-old', proto('lamp-rod', lambda: tube([(0, 0, 0), (0, 1, 0)], 0.0045, 4)), [H @ shift(0, 0.325, 0) @ sized(1, long - 0.325, 1)], self.layer)
        small = 0.78 if self.kind not in ('herbs', 'cheese', 'loaves') else 1.0      # a wick in a nozzle burns low
        lay(self.m, 'lit-ember', proto('flame', flame), [self.M @ shift(u + 0.122 * math.sin(a), v + 0.036, z + 0.122 * math.cos(a)) @ sized(small, small, small) for a in thirds], self.layer)
        side = self.r.random()
        self.set('stool', w - 0.52 + 0.2 * side, 0.03, -1.62 - 0.2 * side)
        k = {'cloth': 2, 'fruit': 1, 'jars': 1, 'loaves': 1, 'herbs': 2}.get(self.kind, 0)
        if k:                                                           # an apron on its peg, or a cloak
            self.set('apron', b - 0.62, 1.78, -2.56, 0, (1.0, 1.0, 1.0) if k == 1 else (0.86, 1.26, 1.5), {'fruit': 'stone-cloth-green', 'jars': 'stone-cloth-brown', 'loaves': 'stone-cloth-cream', 'cloth': 'stone-cloth-brown'}.get(self.kind, 'stone-cloth-red'))
        bx = b - 1.02 if k else b - 0.60
        self.set('stick', bx, 0.03, -2.30, 20, tilt=('x', -8.5))
        self.set('broom', bx, 0.03, -2.30, 20, tilt=('x', -8.5))
        self.set('bowl', w - 0.20, 0.03, -0.62, size=0.70)
        self.set('grain', w - 0.20, -0.212, -0.62, 0, (0.40, 0.68, 0.40), 'stone-cloth-brown')

    def rows(self, y, x0, x1, items, z=-2.42, front=0.0):
        """Things along a shelf as they were put back: not in a rank, gaps where some are sold. items: [(half its width, how it is set down)]."""
        x, self.far = x0, True
        k = int(self.r.random() * len(items))
        while True:
            half, put = items[k % len(items)]
            s = 0.82 + 0.34 * self.r.random()
            if x + 2 * half * s > x1:
                break
            if self.r.random() > 0.10:
                put(x + half * s, y, z + 0.07 * (self.r.random() - 0.5) + front, s)
            else:
                x += 0.05
            x += 2 * half * s + 0.004 + 0.045 * self.r.random()
            k += 1 if self.r.random() < 0.7 else 2
        self.far = False


def shop_counter(m, M, o, layer='shell', seed=0):
    """A forecourt shop's inside, a room a trade: its counter, its shelves, and what it sells standing about as such things do."""
    kind = TRADE.get((seed[0], seed[1])) if isinstance(seed, tuple) else None
    if kind is None or m.name not in detail.FRONTS:
        return _counter(m, M, o, layer, seed)
    S = Shop(m, M, o, layer, seed)
    r, w, top = S.r, S.w, 0.985
    S.back()
    end = w - 0.86                                                      # the shelves stop short of the door
    glaze = lambda what='jug': r.choice({'jug': GLAZE[::2], 'crock': GLAZE[1::2], 'vase': GLAZE[1:3], 'cup': GLAZE[2:], 'bowl': (GLAZE[0], GLAZE[3])}[what])      # each shape comes in two glazes
    pots = [(0.110, lambda x, y, z, s: S.pot('jug', x, y, z, s, glaze())), (0.120, lambda x, y, z, s: (S.pot('crock', x, y, z, s, glaze('crock')), S.set('crock-lid' if r.random() < 0.6 else 'crock-cloth', x, y, z, size=s))),
            (0.066, lambda x, y, z, s: S.set('vase', x, y, z, size=s, mat=glaze('vase'))), (0.105, lambda x, y, z, s: [S.set('bowl', x + 0.006 * j, y + 0.017 * j * s, z, size=s, mat=g) for g in [glaze('bowl')] for j in range(2 + int(4 * r.random()))]),
            (0.046, lambda x, y, z, s: (S.set('cup', x, y, z, size=s, mat=glaze('cup')), S.set('cup', x + 0.02, y, z + 0.10, size=s, mat=glaze('cup'))))]
    if kind == 'jars':                                                  # a potter's: three shelves of glaze, urns on the floor, bowls in the straw they came in
        S.bar(0.05, 1.94, -0.76, -0.26, face='disc')
        for y in (1.42, 1.92, 2.42):
            S.shelf(-0.26, end, y)
            S.rows(y, -0.22, end - 0.02, pots if y < 2.4 else pots[:2])
        S.pot('urn', 0.30, top, -0.50, 0.80, 'stone-glaze-green', 15)
        S.set('plate', 0.66, top, -0.44, mat='stone-glaze-honey')
        S.set('plate', 0.665, top + 0.012, -0.44, mat='stone-glaze-blue')
        S.set('plate', 0.655, top + 0.024, -0.44, mat='stone-glaze-green')
        S.set('bowl', 0.66, top + 0.036, -0.44, mat='stone-glaze-red')
        S.pot('jug', 0.92, top, -0.56, 0.98, 'stone-glaze-blue', 200)
        S.set('vase', 1.12, top, -0.40, mat='stone-glaze-red')
        S.set('vase', 1.27, top, -0.54, size=1.2, mat='stone-glaze-honey')
        S.pot('crock', 1.52, top, -0.46, 1.02, 'stone-glaze-honey')
        [S.set('cup', x, top + 0.034 * up, z, mat=GLAZE[g]) for x, z, up, g in ((1.72, -0.36, 0, 0), (1.72, -0.36, 1, 3), (1.81, -0.43, 0, 2), (1.73, -0.53, 0, 1), (1.73, -0.53, 1, 0))]      # one in another
        for x, z, s, g in ((2.76, -1.05, 1.06, 'stone-glaze-blue'), (2.42, -0.98, 0.72, 'stone-glaze-red')):
            S.pot('urn', x, 0.03, z, s, g)
    elif kind == 'oil':                                                 # an eating house: hot food in the counter's jars, wine behind
        S.bar(0.05, 1.94, -0.76, -0.26, jars=((0.38, -0.50), (0.90, -0.50), (1.42, -0.50)), face='broken')
        S.bar(0.05, 0.56, -1.92, -0.80)
        S.set('crock-lid', 0.90, top - 0.19, -0.50, 0, (1.75, 1.0, 1.75))
        S.set('ladle', 0.45, top + 0.33, -0.46, 30, tilt=('z', 14))
        S.add('stone-cloth-red', move(lathe([(0.128, top + 0.008), (0.126, top + 0.016), (0.060, top + 0.020), (0, top + 0.022)], 16), 0.38, 0, -0.50))
        S.add('stone-cheese', move(lathe([(0.128, top + 0.008), (0.126, top + 0.014), (0.060, top + 0.022), (0, top + 0.024)], 16), 1.42, 0, -0.50))
        [S.set('bowl', 1.76, top + 0.017 * j, -0.46, mat='stone-clay' if j < 4 else 'stone-glaze-green') for j in range(6)]
        S.set('cup', 1.90, top, -0.34, mat='stone-glaze-red')
        S.pot('jug', 0.25, top, -1.12, 1.05, 'stone-glaze-honey')
        [S.set('cup', 0.20 + 0.10 * (j % 3), top, -1.42 - 0.10 * (j // 3), mat=GLAZE[j % 3]) for j in range(6)]
        S.set('loaf', 0.32, top, -1.74)
        S.shelf(-0.26, end, 1.95)
        S.rows(1.95, -0.20, end, [(0.066, lambda x, y, z, s: S.set('vase', x, y, z, size=s, mat=glaze('vase'))), (0.046, lambda x, y, z, s: S.set('cup', x, y, z, size=s, mat=glaze('cup'))), (0.110, lambda x, y, z, s: S.pot('jug', x, y, z, s * 0.9, glaze()))])
        S.boards('stone-timber', [(-0.26, end, y, y + 0.05, -2.10, -2.05) for y in (0.78, 1.36)] + [(-0.26, end, 0.42, 0.48, -2.56, -2.02)] + [(x, x + 0.055, 0.03, 1.48, -2.12, -2.055) for x in (-0.26, 0.90, end - 0.06)])
        for k in range(8):                                              # wine leaning in its rack, stoppered, one gone
            if k != 5:
                x, lean, s = 0.02 + 0.245 * k, 6 * (r.random() - 0.5), 1.46 + 0.16 * r.random()
                [S.set(what, x, 0.50, -2.14, 0, s * 0.94, mat, ('x', -13 + lean)) for what, mat in (('amphora', None), ('bung', ('stone-wax', 'stone-soot', 'stone-cloth-red')[k % 3]))]
        for k, (x, z, t) in enumerate(((2.90, -0.98, 10), (2.86, -1.26, 8), (2.60, -1.16, 13))):
            [S.set(what, x, 0.03, z, 90, 1.42 - 0.12 * k, None, ('z', t)) for what in ('amphora', 'bung')]
    elif kind == 'bronze':                                              # a coppersmith's: pans on the wall, cauldrons nested on the floor
        S.bar(0.05, 1.94, -0.76, -0.26, face='gem')
        S.shelf(-0.26, end, 1.46)
        S.shelf(-0.26, end, 2.02)
        metal = lambda: r.choice(('stone-bronze', 'stone-bronze', 'stone-copper'))
        wares = [(0.115, lambda x, y, z, s: S.set('ewer', x, y, z, size=s, mat=metal())), (0.105, lambda x, y, z, s: S.set('pail', x, y, z, size=s, mat=metal())), (0.140, lambda x, y, z, s: S.set('dish', x, y + 0.132 * s, -2.535, 0, s, metal(), ('x', 76))),
                 (0.066, lambda x, y, z, s: S.set('vase', x, y, z, size=s, mat=metal())), (0.140, lambda x, y, z, s: [S.set('dish', x, y + 0.012 * j, z, size=s * (1 - 0.05 * j), mat=metal()) for j in range(5)])]
        S.rows(1.46, -0.20, end, wares)
        S.rows(2.02, -0.20, end, wares)
        S.set('cauldron', 0.36, top, -0.50, 20, 0.92)
        S.set('ladle', 0.50, top + 0.36, -0.44, 200, tilt=('z', -20))
        S.set('ewer', 0.76, top, -0.40, 160, 1.05)
        S.set('ewer', 0.94, top, -0.58, 40, 0.84, 'stone-copper')
        [S.set('dish', 1.28, top + 0.013 * j, -0.50, size=1.08 - 0.10 * j, mat=('stone-copper', 'stone-bronze')[j % 2]) for j in range(3)]
        S.set('pail', 1.62, top, -0.42, 30, 1.05)
        S.set('scale', 1.70, top, -0.62, 12, 0.9)
        for x, y, z, s, mat, t in ((2.72, 0.03, -1.12, 1.45, None, 0), (2.72, 0.17, -1.12, 1.12, 'stone-bronze', 5), (2.70, 0.29, -1.11, 0.84, None, -4), (0.22, 0.03, -1.30, 1.6, None, 0), (0.74, 0.20, -1.42, 1.1, 'stone-bronze', 62)):
            S.set('cauldron', x, y, z, size=s, mat=mat, tilt=('x', t))
        S.add('stone-iron', join(tube([(-0.26, 2.70, -2.52), (end, 2.70, -2.52)], 0.012, 6), *[tube([(x, 2.72, -2.60), (x, 2.70, -2.52)], 0.010, 5) for x in (-0.1, 0.95, end - 0.1)]))
        [S.set(('pan', 'pan', 'ladle')[k % 3], -0.08 + 0.235 * k, 2.70, -2.50, (90 if k % 3 < 2 else 0) + 14 * (r.random() - 0.5), 0.82 + 0.28 * r.random(), metal()) for k in range(9)]
        S.add('stone-timber-dark', move(flora.rough(tkit.cylinder(0.20, 0.56, (0, 0.31, 0), 16, 0.012), 0.012, 6, 4), 1.36, 0, -1.42))
        S.add('stone-iron', join(move(lathe([(0, 0.58), (0.05, 0.58), (0.034, 0.66), (0.030, 0.80), (0.058, 0.86), (0.044, 0.90), (0, 0.912)], 12), 1.36, 0, -1.42), block(1.20, 1.32, 0.592, 0.632, -1.36, -1.325, bevel=0.006)))
        S.add('stone-wood-worn', tube([(1.255, 0.612, -1.34), (1.24, 0.616, -1.10)], 0.011, 6))
    elif kind == 'fruit':                                               # a greengrocer's: crates stepped up from the sill, baskets, melons, sacks behind
        for k, (y, z) in enumerate(((0.40, -0.46), (0.70, -0.78), (1.00, -1.10))):
            S.boards('stone-wood-worn', [(0.02 - 0.03 * r.random(), 2.06 + 0.03 * r.random(), y - 0.03, y - 0.003 * (j % 2), z - 0.17 + 0.115 * j, z - 0.06 + 0.115 * j) for j in range(3)])
            S.boards('stone-timber', [(x - 0.03, x + 0.03, 0.03, y - 0.03, z + b, z + b + 0.06) for x in (0.10, 1.04, 1.98) for b in (-0.15, 0.10)])
            for i in range(4):
                x = 0.28 + 0.505 * i + 0.02 * (r.random() - 0.5)
                if (i + 2 * k) % 5 == 3:
                    S.basket(x, y, z, 'fruit', FRUIT[(i + k) % 5], 1.05)
                elif (i + 2 * k) % 5 == 4:
                    [S.set('melon', x - 0.11 + 0.21 * j - 0.10 * (j == 2), y + 0.115 * (j == 2), z + 0.02, size=0.98 - 0.1 * j, tilt=('x', 20 * j)) for j in range(3)]
                else:
                    S.crate(x, y, z, FRUIT[4 if (i, k) == (0, 1) else (i + 2 * k) % 5], 5 * (r.random() - 0.5), 11)      # the peaches at the middle of it
        S.set('scale', 0.30, 1.42, -2.42, 10, 1.0)
        S.shelf(-0.26, end, 1.42)
        S.shelf(-0.26, end, 1.98)
        store = [(0.190, lambda x, y, z, s: S.basket(x, y, z, 'fruit', FRUIT[int(5 * r.random())], 0.9 * s)), (0.120, lambda x, y, z, s: (S.pot('crock', x, y, z, s, glaze('crock')), S.set('crock-cloth', x, y, z, size=s))), (0.110, lambda x, y, z, s: S.pot('jug', x, y, z, s, glaze()))]
        S.rows(1.42, 0.56, end, store)
        S.rows(1.98, -0.20, end, store)
        S.basket(2.76, 0.03, -0.92, 'fruit', FRUIT[3], 1.25, True)
        S.basket(2.44, 0.03, -1.16, 'fruit', FRUIT[1], 1.0)
        for j, mat in enumerate(('stone-cloth-ochre', 'stone-bread')):
            S.set('sack', 2.92, 0.03, -1.45 - 0.44 * j, 50 * j)
            S.set('grain', 2.92, 0.03, -1.45 - 0.44 * j, 50 * j, 1.0, mat)
        S.set('scoop', 2.90, 0.45, -1.43, 160, tilt=('z', -24))
    elif kind == 'cloth':                                               # a draper's: a cutting table with a length thrown over it, bolts stood on end
        S.table(0.06, 1.96, -0.96, -0.28)
        def thrown(s, t):                                               # flat to the table's edge, then down in pleats that deepen as they fall
            u, v = min(1.0, 4 * t), max(0.0, (t - 0.25) / 0.75)
            pleat = math.sin(16.5 * s + 0.7 + 0.5 * v) + 0.35 * math.sin(7.0 * s + 2.0)
            return (0.42 + 0.60 * s + 0.035 * (0.5 - s) * v + 0.012 * math.sin(5 * v + 3 * s), 0.913 + 0.006 * u * (1.35 + pleat) - (0.50 + 0.022 * math.sin(5 * s + 1)) * v, -0.95 + 0.70 * u + (0.040 + 0.034 * pleat * min(1.0, 0.35 + v) if v else 0.0))
        S.add('stone-cloth-violet', sheet(thrown, 14, 8, 0.007))
        S.set('bolt', 0.72, 0.980, -0.86, 90, 1.0, 'stone-cloth-violet')
        S.pile(1.36, 0.90, -0.52, 4, 4)
        S.pile(1.72, 0.90, -0.70, 2, 84, 0.9)
        S.set('bolt', 0.20, 0.978, -0.60, 12, 0.92, 'stone-cloth-ochre')
        S.add('stone-iron', join(*[tube([(1.10, 0.910, -0.40), (1.10 + s * 0.050, 0.912, -0.30), (1.10 + s * 0.022, 0.912, -0.26)], 0.006, 5) for s in (-1, 1)], *[prism([(1.10 - 0.004 * s, -0.40), (1.10 + s * 0.030, -0.56), (1.10 + s * 0.012, -0.42)], 0.905 + 0.004 * (s > 0), 0.909 + 0.004 * (s > 0), 'y') for s in (-1, 1)]))
        for y in (1.42, 1.92, 2.42):
            S.shelf(-0.26, end, y)
        roll = lambda x, y, z, s: [S.set('bolt', x + dx, y + 0.072 + dy, z + 0.02, 5 * (r.random() - 0.5), (0.92, 0.92, 0.60), r.choice(DYED)) for dx, dy in ((-0.072, 0), (0.072, 0), (0, 0.122))]
        heap = lambda x, y, z, s: S.pile(x, y, z, 2 + int(3.4 * r.random()))
        for y in (1.42, 1.92, 2.42):
            S.rows(y, -0.22, end, [(0.205, heap), (0.150, roll), (0.205, heap)])
        S.set('basket', 2.76, 0.03, -1.02, size=1.35)
        for k in range(6):
            S.set('bolt', 2.76 + 0.105 * math.sin(1.05 * k), 0.54 + 0.05 * r.random(), -1.02 + 0.105 * math.cos(1.05 * k), 60 * k, (0.80, 0.80, 1.45), DYED[(k * 3 + 1) % 7], ('x', 90 - 7))
        S.add('stone-wood-red', join(tube([(0.16, 0.03, -1.55), (0.16, 1.52, -1.55)], 0.018, 8), move(lathe([(0, 0), (0.15, 0), (0.15, 0.03), (0.04, 0.05), (0, 0.05)], 14), 0.16, 0.03, -1.55), tube([(-0.05, 1.40, -1.55), (0.06, 1.46, -1.55), (0.16, 1.48, -1.55), (0.26, 1.46, -1.55), (0.37, 1.40, -1.55)], 0.020, 7), ball(0.05, (0.16, 1.57, -1.55), 2)))
        S.add('stone-cloth-red', loft([[(0.16 + x * (1 + 0.10 * math.sin(6 * a)) * math.sin(a), y, -1.55 + d * (1 + 0.14 * math.sin(6 * a + y)) * math.cos(a)) for a in [TAU * j / 24 for j in range(24)]] for y, x, d in ((0.42, 0.250, 0.180), (1.02, 0.190, 0.125), (1.32, 0.225, 0.110), (1.43, 0.200, 0.080), (1.50, 0.070, 0.055))]))
        S.add('stone-gold', ball(0.022, (0.10, 1.43, -1.470), 1))
    elif kind == 'herbs':                                               # an apothecary's: glass on railed shelves, a chest of small drawers, books
        S.add('stone-wood-red', join(block(0.05, 1.95, 0.03, 0.10, -0.76, -0.28, bevel=0.008), block(0.08, 1.92, 0.10, 0.90, -0.74, -0.31, bevel=0.006), block(0.02, 1.98, 0.90, 0.945, -0.80, -0.25, bevel=0.012), block(0.05, 1.95, 0.875, 0.90, -0.77, -0.28, bevel=0.006)))
        lay(m, 'stone-wood-worn', proto('drawer', lambda: detail.seen(geo(block(-0.1025, 0.1025, -0.0825, 0.0825, -0.034, 0.0, bevel=0.007)), lambda P: P[:, :, 2].max(axis=1) > -0.020)), [S.M @ shift(0.2225 + 0.225 * i, 0.2275 + 0.182 * j, -0.296 + 0.05 * ((i, j) == (5, 2))) for i in range(8) for j in range(4)], layer)      # one left open a little
        lay(m, 'stone-bronze', proto('pull', lambda: turn(lathe([(0.006, 0), (0.013, 0.010), (0.011, 0.017), (0, 0.020)], 7), 'x', 90)), [S.M @ shift(0.2225 + 0.225 * i, 0.2275 + 0.182 * j, -0.296 + 0.05 * ((i, j) == (5, 2))) for i in range(8) for j in range(4)], layer)
        glass = [(half * 1.25, (lambda k: lambda x, y, z, s: S.phial(k, x, y, z, r.choice({'flask': PHIAL[::4] + PHIAL[1:2], 'jar': PHIAL[1:3], 'still': PHIAL[3:] + PHIAL[:1], 'gourd': PHIAL[2:4]}[k]), s * 1.25))(k)) for k, half in (('flask', 0.064), ('jar', 0.046), ('still', 0.055), ('gourd', 0.050))]
        for y in (1.36, 1.76, 2.16, 2.56):
            S.shelf(-0.26, end, y, -2.60, -2.30, 'stone-wood-red', True)
        S.boards('stone-wood-red', [(x - 0.025, x + 0.025, 1.12, 2.92, -2.60, -2.28) for x in (-0.27, end + 0.01)] + [(-0.32, end + 0.06, 2.93, 2.98, -2.60, -2.22), (-0.30, end + 0.04, 2.89, 2.93, -2.60, -2.25)])
        for y in (1.36, 1.76, 2.16):
            S.rows(y, -0.21, end - 0.02, glass, -2.44)
        x = -0.20
        while x < end - 0.24:                                           # books along the top, some fallen over
            s = 0.85 + 0.30 * r.random()
            S.set('set', x + 0.10 * s, 2.56, -2.44, 2 * r.random(), (s, 0.86 + 0.26 * r.random(), 1.0), r.choice(('stone-leather', 'stone-paint-red', 'stone-paint-green')))
            x += 0.205 * s + (0.14 if r.random() < 0.3 else 0)
        S.set('mortar', 0.36, 0.945, -0.48, 30, 1.15)
        S.phial('flask', 0.66, 0.945, -0.42, 'lit-phial-cyan', 1.45)
        S.phial('still', 0.86, 0.945, -0.58, 'lit-phial-magenta', 1.45)
        S.phial('flask', 1.01, 0.945, -0.42, 'lit-phial-amber', 0.95)
        S.phial('still', 1.66, 0.945, -0.58, 'lit-phial-green', 1.2)
        S.phial('still', 1.77, 0.945, -0.40, 'lit-phial-cyan', 0.85)
        S.phial('flask', 1.84, 0.945, -0.60, 'lit-phial-violet', 1.3)
        S.set('scale', 1.34, 0.945, -0.46, -8, 0.95)
        S.set('book', 0.16, 0.966, -0.64, 0, 1.1, 'stone-paint-green', ('z', 90))
        for j, mat in enumerate(('stone-leaf-olive', 'stone-petal-violet', 'stone-petal-gold')):      # dried flowers by weight
            S.set('sack', 2.80 - 0.02 * j, 0.03, -0.92 - 0.40 * j, 50 * j, 0.86)
            S.set('grain', 2.80 - 0.02 * j, 0.03, -0.92 - 0.40 * j, 50 * j, 0.86, mat)
        S.pot('crock', 0.56, 0.03, -1.52, 1.5, 'stone-glaze-blue')
    elif kind == 'loaves':                                              # a baker's: bread on racks and in baskets, flour
        S.bar(0.05, 1.94, -0.76, -0.26, face='broken')
        for y in (1.36, 1.78, 2.20):
            S.boards('stone-timber', [(-0.26, end, y - 0.028, y, z, z + 0.052) for z in (-2.56, -2.47, -2.38, -2.29)])
        S.boards('stone-timber', [(x, x + 0.05, 0.03, 2.55, z, z + 0.05) for x in (-0.31, end) for z in (-2.58, -2.26)])
        bread = [(0.132, lambda x, y, z, s: [S.set('loaf', x + 0.012 * j, y + 0.088 * j, z, size=0.90 + 0.12 * r.random(), tilt=('x', 4 * (r.random() - 0.5))) for j in range(1 + int(2.4 * r.random()))]),
                 (0.120, lambda x, y, z, s: [S.set('long', x + 0.10 * (j % 2) - 0.05, y + 0.062 * (j // 2), z + 0.02, 84 + 12 * r.random(), 0.84) for j in range(2 + (r.random() < 0.4))]), (0.132, lambda x, y, z, s: S.set('loaf', x, y + 0.118, z - 0.02, size=0.98, tilt=('x', 66)))]
        for y in (1.36, 1.78, 2.20):
            S.rows(y, -0.20, end, bread)
        [S.set('loaf', 0.24 + 0.27 * (j % 3) + 0.02 * r.random(), top + 0.088 * (j // 3), -0.42 - 0.03 * (j % 2), size=0.96 + 0.1 * r.random()) for j in range(5)]
        S.basket(1.28, top, -0.50, 'long', ('stone-bread',), 1.0)
        S.set('cut', 1.60, top, -0.48, 40, 0.9, 'stone-bread')
        S.set('scale', 1.74, top, -0.60, 14, 0.9)
        S.basket(2.78, 0.03, -0.94, 'loaf', ('stone-bread',), 1.35, True)
        for x, z, s in ((0.18, -1.25, 1.0), (0.50, -1.60, 0.92), (2.94, -1.44, 1.0)):
            S.set('sack', x, 0.03, z, size=s)
            S.set('grain', x, 0.03, z, size=s, mat='stone-cloth-cream')
        S.set('scoop', 0.20, 0.45, -1.24, 200, tilt=('z', -24))
    else:                                                               # a cheesemonger's: wheels, a cut one, crocks in brine
        S.bar(0.05, 1.94, -0.76, -0.26, face='disc')
        for y in (1.40, 1.84, 2.30):
            S.shelf(-0.26, end, y, mat='stone-wood-worn')
            S.rows(y, -0.22, end, [(0.172, lambda x, y, z, s: [S.set('wheel', x + 0.01 * j, y + 0.090 * j, z - 0.01, size=0.92 + 0.1 * r.random(), mat=('stone-cheese', 'stone-bread', 'stone-wax')[int(3 * r.random())]) for j in range(1 + int(2.2 * r.random()))]), (0.120, lambda x, y, z, s: (S.pot('crock', x, y, z, s, glaze('crock')), S.set('crock-cloth', x, y, z, size=s))), (0.105, lambda x, y, z, s: S.set('wheel', x, y, z, size=(0.60, 0.9, 0.60), mat='stone-wax'))])
        S.set('wheel', 0.30, top, -0.50, size=1.1)
        S.set('wheel', 0.31, top + 0.10, -0.50, size=0.96, mat='stone-wax')
        [S.set('cut', 0.72 + 0.05 * j, top, -0.40 - 0.10 * j, 60 + 110 * j, 1.0) for j in range(3)]
        S.add('stone-iron', prism([(1.04, -0.42), (1.20, -0.52), (1.22, -0.49), (1.06, -0.385)], top, top + 0.004, 'y'))
        S.add('stone-wood-red', tube([(1.20, top + 0.010, -0.505), (1.31, top + 0.012, -0.575)], 0.011, 6))
        S.basket(1.52, top, -0.48, 'fruit', ('stone-petal-white', 'stone-wax', 'stone-bread'), 0.92)
        S.set('scale', 1.78, top, -0.60, 10, 0.9)
        for x, z, s, g in ((2.80, -0.98, 1.0, 'stone-glaze-honey'), (2.90, -1.42, 0.86, 'stone-glaze-green'), (0.18, -1.32, 1.1, None)):
            S.pot('urn', x, 0.03, z, s, g)
    for x, z in {'herbs': ((1.16, -0.36),), 'fruit': (), 'cloth': ((1.60, -0.36),), 'jars': ((1.32, -0.34),)}.get(kind, ((1.12, -0.33),)):      # a price on a wax tablet, stood against something
        base = {'herbs': 0.945, 'cloth': 0.90}.get(kind, top)
        [S.set(what, x, base, z, 14, 1.0, None, ('x', -16)) for what in ('tablet', 'wax', 'price-%d' % (len(kind) % 4))]
    S.done()
    return None


def shops(m, name):
    """What hangs in the forecourt's arches, near enough the street to be lit by it, each trade's own; and the two rooms that sell nothing."""
    if name == 'smithy':
        return _shops(m, name)
    F, w, bays = detail.front_of(name)
    bw, made = w / len(bays), goods()
    r = tkit.rng(('hung', name))
    HUNG = {'jars': (('jug', None), ('garlic', None), ('jug', None)), 'loaves': (('garlic', None), ('herb', None), ('basket', None)), 'bronze': (('pan', None), ('pail', None), ('pan', 'stone-bronze'), ('ladle', None)), 'fruit': (('grapes', None), ('garlic', None), ('grapes', 'stone-fruit-green'), ('herb', None)),
            'oil': (('ham', None), ('sausage', None), ('garlic', None), ('ham', None)), 'herbs': (('herb', None), ('herb', None), ('garlic', None)), 'cheese': (('ham', None), ('sausage', None), ('wheel', None))}
    herbs = []
    for i, bay in enumerate(bays):
        if bay['kind'] != 'arch':
            continue
        u, ow = bw * (i + 0.5), bay.get('w', min(bw - 1.1, 3.0))
        high = bay.get('spring', 2.15) + ow / 2 - 0.42
        shop = bay.get('shop', True)
        kind = TRADE.get((name, i))
        S = Shop(m, F, {'u': u, 'w': ow}, 'shell', (name, 'hung', i))
        rail = -1.85 if kind in ('oil', 'cheese') else -0.62              # hams are hung behind the room's lamp: before it, the street saw only their dark side
        S.add('stone-timber-dark', tube([(ow * 0.13, high, rail), (ow / 2, high + 0.006, rail), (ow * 0.87, high, rail)], [0.022, 0.026, 0.022], 7))
        lay(m, 'stone-iron', proto('rail-rod', lambda: tube([(0, 0, 0), (0, 0.74, 0)], 0.008, 3)), [S.M @ shift(ow * x, high, rail) for x in (0.16, 0.84)])      # up to the ceiling's boards
        for key in ('night', 'day'):
            m.light((F @ np.array([u, 1.75, -1.25, 1.0]))[:3], 'lit-window', 60.0, 0.1, key)
        n = 8 if kind != 'cloth' else 0
        for k in range(n if shop else 0):
            what, mat = HUNG[kind][k % len(HUNG[kind])]
            x, drop = ow * (0.17 + 0.66 * (k + 0.35 * r.random()) / (n - 1)), 0.05 + 0.30 * r.random()
            size, z, yaw = 0.86 + 0.32 * r.random(), rail + 0.05 * (r.random() - 0.5), 360 * r.random()
            lay(m, 'stone-rope', proto('cord', lambda: tube([(0, 0, 0), (0, 1, 0)], 0.004, 4)), [S.M @ shift(x, high - drop, z) @ sized(1, drop + 0.03, 1)])
            if what == 'herb':
                herbs.append(S.M @ place(x, high - drop, z, yaw, size))
            elif what in ('jug', 'pail', 'basket', 'wheel'):            # what stands on a shelf hangs by its handle
                size *= {'jug': 0.8, 'basket': 0.72, 'wheel': 0.6}.get(what, 0.9)
                tall = {'jug': 0.312, 'pail': 0.266, 'basket': 0.355, 'wheel': 0.165}[what] * size
                if what == 'jug':
                    S.pot('jug', x, high - drop - tall, z, size, GLAZE[k % 4])
                else:
                    S.set(what, x, high - drop - tall, z, yaw if what != 'wheel' else (yaw - 180) / 5, size, mat, ('x', 90) if what == 'wheel' else None)      # a cheese with its face to the street
                    if what == 'basket':
                        S.set('hoop', x, high - drop - tall, z, yaw, size)
            else:
                if what == 'sausage' and k in (4, 5):                   # three long ones side by side, tied and hung up to dry
                    lay(m, *made['salami'], [S.M @ place(x + dx, high - drop - 0.20 * size - dy, z + dz, yaw + 90 * j, size) @ sized(1, tall_, 1) for j, (dx, dy, dz, tall_) in enumerate(((-0.055, 0.0, 0.0, 1.0), (0.004, 0.035, 0.022, 1.14), (0.060, 0.010, -0.006, 0.88)))])
                elif what == 'sausage':                                 # nine links in a string, thrown over the hook
                    yaw = 40 + 30 * (k % 3)
                    P = [(0.095 * math.sin(TAU * t) * math.sin(math.pi * t) + 0.010 * math.sin(7 * t + k), -0.32 * (1 - math.cos(TAU * t)) * (1 + 0.05 * math.sin(3 * t + k))) for t in (0, 0.150, 0.247, 0.334, 0.434, 0.566, 0.666, 0.753, 0.850, 1)]
                    lay(m, made[what][0], made[what][1], [S.M @ place(x, high - drop, z, yaw, size) @ shift((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.006 * (-1) ** j) @ rot('z', math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) @ sized(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.068, 1, 1) for j, (a, b) in enumerate(zip(P, P[1:]))])
                else:
                    if what == 'ham':                                   # most show the street the side the knife made, one in four its rind; no two of a length
                        yaw, size = (yaw - 180) / 4 + 180 * (k % 4 == 3), (size, size * (0.94 + 0.14 * (k % 3) / 2), size)
                    for part in {'ham': ('ham', 'ham-fat', 'ham-lean', 'ham-cord'), 'garlic': ('garlic', 'garlic-plait')}.get(what, (what,)):
                        S.set(part, x, high - drop, z, yaw, size, mat)
        if kind == 'cloth':                                             # lengths thrown over the rail, each a different drop, their folds soft
            for k, (x, wide, long, mat) in enumerate(((0.62, 0.30, 0.92, 'stone-cloth-red'), (1.02, 0.36, 1.18, 'stone-cloth-ochre'), (1.46, 0.28, 0.78, 'stone-cloth-teal'), (1.84, 0.34, 1.05, 'stone-cloth-blue'), (2.26, 0.26, 0.66, 'stone-cloth-cream'))):
                length = proto('length', lambda: sheet(lambda s, t: ((s - 0.5) * (1 - 0.12 * t), 0.012 - (t - 0.12 if t > 0.12 else 0.0) - 0.02 * math.sin(3 * s), 0.027 - 0.06 * (t < 0.12) + (0.020 + 0.016 * t) * math.sin(17 * s + 0.8 * t) * min(1.0, 4 * t)), 18, 3, 0.008))
                lay(m, mat, length, [S.M @ shift(x, high + 0.020, -0.62) @ rot('y', 180 * (k % 2)) @ sized(wide, long, 1.0 + 0.12 * k)])
        if not shop:
            S.door()
        if name == 'counting':                                          # the money-changer's back room: a rack of scrolls, a desk with a book open on it, a chest
            S.boards('stone-wood-red', [(0.10, 1.86, y, y + 0.026, -2.60, -2.24) for y in (0.95, 1.25, 1.55, 1.85, 2.15, 2.45)] + [(0.10 + 0.290 * k, 0.126 + 0.290 * k, 0.03 if k in (0, 6) else 0.95, 2.47, -2.60, -2.25) for k in range(7)] + [(0.04, 1.93, 2.50, 2.54, -2.60, -2.20), (0.07, 1.90, 2.46, 2.50, -2.60, -2.225)])
            scroll = proto('scroll', lambda: join(*[move(turn(lathe([(0.036, -0.165), (0.036, 0.166), (0, 0.150)], 10), 'x', 90), x, v, z) for x, v, z in ((-0.037, 0, 0), (0.037, 0, 0.03), (0.002, 0.063, -0.02))]))
            rolls = {}
            for k in range(30):
                for j in range(2):
                    if r.random() < 0.72:
                        rolls.setdefault(r.choice(('stone-paper', 'stone-paper', 'stone-leather')), []).append(S.M @ place(0.198 + 0.290 * (k % 6) + 0.115 * j, 1.013 + 0.30 * (k // 6), -2.40 + 0.09 * (r.random() - 0.5), 5 * (r.random() - 0.5)))
            for mat, Ts in rolls.items():
                lay(m, mat, scroll, Ts)
            S.table(0.30, 1.90, -1.30, -0.62, 0.78, 'stone-wood-red')
            S.add('stone-paper', join(*[loft([[(0.98 + s * q, 0.782 + h, z) for q, h in ((0.0, 0.010), (0.05, 0.030), (0.13, 0.024), (0.19, 0.010), (0.19, 0.002), (0.0, 0.002))] for z in (-1.10, -0.82)]) for s in (-1, 1)]))
            S.add('stone-leather', block(0.77, 1.19, 0.780, 0.785, -1.115, -0.805, bevel=0))
            S.set('scale', 1.52, 0.78, -0.92, 10, 0.95)
            lay(m, 'stone-gold', proto('piled-coin', lambda: turn(lathe([(0.026, -0.003), (0.026, 0.003), (0, 0.003)], 11), 'x', 90)), [S.M @ shift(0.48 + 0.060 * (j % 3) + 0.003 * math.sin(7 * k), 0.784 + 0.006 * k, -0.86 - 0.062 * (j // 3)) @ rot('x', 90) for j in range(6) for k in range(3 + (5 * j) % 9)])
            S.set('vase', 0.66, 0.78, -1.16, mat='stone-glaze-blue', size=0.6)
            S.add('stone-wax', move(lathe([(0, 0), (0.05, 0.0), (0.048, 0.008), (0.020, 0.012), (0.016, 0.13), (0, 0.128)], 12), 1.28, 0.78, -1.16))
            lay(m, 'lit-ember', proto('flame', flame), [S.M @ shift(1.28, 0.912, -1.16)])
            S.set('stool', 1.06, 0.03, -1.56)
            S.add('stone-timber-dark', join(block(2.30, 2.98, 0.05, 0.42, -1.42, -0.98, bevel=0.012), loft([[(x, 0.42 + 0.16 * math.sin(math.pi * j / 8), -1.20 - 0.22 * math.cos(math.pi * j / 8)) for j in range(9)] for x in (2.30, 2.98)])))
            S.add('stone-iron', join(*[loft([[(x, 0.424 + 0.166 * math.sin(math.pi * j / 8), -1.20 - 0.228 * math.cos(math.pi * j / 8)) for j in range(9)] + [(x, 0.05, -0.972), (x, 0.05, -1.428)] for x in (c - 0.022, c + 0.022)]) for c in (2.40, 2.64, 2.88)], block(2.58, 2.70, 0.30, 0.46, -0.985, -0.962, bevel=0.005)))
            S.add('stone-bronze', join(kit.boss(0.020, 0.018, (2.64, 0.36, -0.963), 'z', 10)))
        elif name == 'schola':                                          # the library's lobby: books to the ceiling, a reading desk
            long = ow - 0.75
            S.boards('stone-wood-red', [(-0.2, long, y - 0.03, y, -2.60, -2.28) for y in (0.50, 0.86, 1.22, 1.58, 1.94, 2.30)] + [(x, x + 0.04, 0.03, 2.62, -2.60, -2.26) for x in (-0.24, long / 2 - 0.1, long)] + [(-0.28, long + 0.08, 2.63, 2.68, -2.60, -2.20), (-0.26, long + 0.06, 2.59, 2.63, -2.60, -2.23)])
            for y in (0.50, 0.86, 1.22, 1.58, 1.94, 2.30):
                x = -0.17
                while x < long - 0.22:
                    s = 0.90 + 0.30 * r.random()
                    if abs(x + 0.10 * s - long / 2 + 0.08) > 0.13:
                        S.set('set', x + 0.10 * s, y, -2.42, 0, (s, 0.92 + 0.32 * r.random(), 1.0), r.choice(('stone-leather', 'stone-paint-red', 'stone-paint-green', 'stone-leather')))
                    x += 0.206 * s + (0.12 if r.random() < 0.15 else 0)
            S.table(0.20, 1.30, -1.20, -0.66, 0.78, 'stone-wood-red')
            [S.set('book', 0.44 + 0.01 * j, 0.80 + 0.042 * j, -0.95, 30 * j, 1.0, ('stone-paint-red', 'stone-leather', 'stone-paint-green')[j], ('z', 90)) for j in range(3)]
            S.set('stool', 0.80, 0.03, -1.48)
        if shop or name in ('counting', 'schola'):
            x, y, z = (1.85, 0.985, -0.69) if kind not in ('fruit', 'cloth', 'herbs', None) else (0.42, 0.78, -1.08) if kind is None else (1.88, 0.90, -0.42) if kind == 'cloth' else (0.10, 0.945, -0.42) if kind == 'herbs' else (1.55, 1.42, -2.36)
            if kind == 'fruit' or name == 'schola':
                x, y, z = (-0.10, 1.98, -2.34) if kind == 'fruit' else (1.10, 0.78, -0.86)
            S.set('lamp', x, y, z, 20, 1.05)
            lay(m, 'lit-ember', proto('flame', flame), [S.M @ shift(x + 0.094 * math.cos(20 * tkit.RAD), y + 0.034, z - 0.094 * math.sin(20 * tkit.RAD))], 'night')
        S.done()
    if herbs:                                                           # bunches of herbs, heads down
        m.add('stone-sprig-olive', tkit.scatter(flora.card(), [H @ rot('x', 180 + 14 * math.sin(5 * j)) @ rot('y', 47 * j) @ sized(0.36, 0.44, 0.36) for H in herbs for j in range(4)]))


def install():
    layout.once = once
    parts.awning, parts.lantern, parts.bracket_lantern = awning, lantern, bracket_lantern
    props.hanging_sign = hanging_sign
    detail.lamp_string, detail.strings, detail.street_shrine, detail.shops = lamp_string, strings, street_shrine, shops
    detail.shop_counter = buildings.shop_counter = shop_counter
