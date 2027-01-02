# What the town's people wear, at arm's length: tunics, sleeves, skirts, laps, the toga, belts, and the legs and feet under them.
#
# A garment here is a grid laid over a solid (robe(): the body with its cloth on, the arms growing out of it), its columns running the way
# the stuff hangs, a crest or a hollow of a fold on each, so that a fold is where the corners are and no triangle is spent on what is flat.
# The breast and the sleeves are laid over the one solid, which is why no seam shows where they meet. What tells one figure's clothes from
# the next (how deep it is folded, where it is worn, whether its bands are dyed) comes from its name (worn()).
#
# folk.install() puts these in place of people.py's; nothing here poses anybody.
import math

import bpy                                                            # noqa: F401 (sculpt needs it loaded first)
import numpy as np
from mathutils.bvhtree import BVHTree

import heads
import people as P_
import sculpt
import tkit
from people import CLOTH, mat, turns
from polish import folk as F
from polish.folk import TAU, bar, inward, lay, onto, ribbon, skin, through, unit
from sculpt import F32, Field, Skin, along, blend, both, curve, ell, mirrored, mould, noise, path, slab, slope, within


def many(n, k=1):
    """How many rows or columns a grid gets, of n in the forecourt: a multiple of k."""
    return max(k, k * round(n * 0.94 * P_.RICH ** 0.85 / k))


def share(tris):
    """What to ask mould() for, to be given this many triangles."""
    return tris * P_.RICH / sculpt.LEVEL


def dice(p, what=''):
    return np.random.default_rng(tkit.h(p.rig.name + what, 99991))


def ease(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# How each one's clothes are made and what has become of them. edge: the place on the ramp of its bands (2 the dye of the border, 1.25 the
# cloth's own selvage). folds: how deep. patch: [(garment, how far round, how far down)]. soil: how far up from the hem the dirt has gone. neck: how it is cut there.
PLAIN = dict(edge=2.0, folds=1.0, soil=0.5, patch=(), neck='scoop', mouth=1.0)      # mouth: how slack a sleeve is at its end, of what it would be: less where the arm turns it to whoever comes
WORN = {
    'bellows-mouse': dict(lent=0.5),              # made leaning at the bellows, and worn by ten who stand upright
    'laundress': dict(neck='slit', mouth=0.25),   # both arms up to the line
    'mouse-laundress': dict(mouth=0.25),          # and hers
    'toll-n': dict(mouth=0.25),                   # both hands out over the table
    'crier-d': dict(mouth=0.6),                   # a hand up beside the mouth
    'crier-n': dict(mouth=0.25),                  # by night too
    'client-d': dict(edge=2.0, folds=0.9, soil=0.35),
    'watcher-d': dict(edge=2.0, folds=0.8, soil=0.25),
    'player-d0': dict(edge=2.0, folds=1.15, soil=0.5),
    'player-d1': dict(edge=1.25, folds=1.0, soil=0.5, patch=(('lap', 0.55, 0.62),)),
    'caster': dict(edge=1.25, folds=1.0, soil=1.0, patch=(('skirt', -1.75, 0.62),)),
    'caster-boy': dict(edge=1.25, folds=1.1, soil=1.0, patch=(('skirt', 0.5, 0.66),)),
    'changer': dict(edge=2.0, folds=0.9, soil=0.2),
}


def worn(p):
    r = dice(p, 'worn')
    return {**PLAIN, 'edge': 2.0 if r.random() < 0.6 else 1.25, 'folds': 0.9 + 0.3 * r.random(), 'soil': 0.3 + 0.5 * r.random(), 'neck': ('scoop', 'slit', 'wide')[r.integers(3)], **WORN.get(p.rig.name, {})}


# -- a grid of cloth

def grid(G, K, ramp, finish='weave', wrap=False, thick=0.0, inner=0, away=None, bands=(), stripes=(), lit=None, much=1.0):
    """folk.lay(), with stripes too: [(first column, last column, place, first row)]. lit: normals to shade by in place of the grid's own, as
    much (0 to 1, a point) as is said: where two grids go on from one another they are shaded by the solid they both lie on."""
    G, K = np.asarray(G, dtype=float), np.asarray(K, dtype=float)
    g = lay(G, K, ramp, finish, wrap=wrap, thick=thick, inner=inner, away=away, bands=bands)
    n, m = G.shape[:2]
    if stripes or lit is not None:
        T = g.L.reshape(-1, 3)
        k, N = g.K.reshape(-1, 3), g.N.reshape(-1, 3, 3)
        front = (T < n * m).all(axis=1)
        if lit is not None:
            by = (np.asarray(much, dtype=float) + np.zeros((n, m))).reshape(-1, 1)[T[front]]
            N[front] = unit(N[front] * (1 - by) + np.asarray(lit, dtype=float).reshape(-1, 3)[T[front]] * by)
        col, row = T % m, T // m
        for lo, hi, place, start in stripes:
            on = front & (col >= lo).all(axis=1) & (col <= hi).all(axis=1) & (row >= start).all(axis=1)
            k[on] = place
        g.N, g.K = N.reshape(-1, 3), k.ravel()
    return g


def wear(p, bone, material, g, tag=None):
    """p.hang(), with the part remembered by a name, for what is worn over it to take away what it hides."""
    if tag:
        p.__dict__.setdefault('laid', {})[tag] = (len(p.rig.parts), g)
    p.hang(bone, material, g)


def hide(p, tags, covers, deep=0.085, near=0.012, proud=0.0):
    """The triangles of the parts put down as tags left out where covers (Skins) lie over them, and for a thumb's breadth round: nobody
    sees them, and a visitor would download them. proud: how far the crest of a fold may stand out through the cover and still go."""
    s = p.s
    P, F_, k = [], [], 0
    for c in covers:
        P.append(c.V)
        F_.append(c.L.reshape(-1, 3) + k)
        k += len(c.V)
    tree = BVHTree.FromPolygons(np.concatenate(P).tolist(), np.concatenate(F_).tolist())
    for tag in tags:
        if tag not in getattr(p, 'laid', {}):
            continue
        i, g = p.laid[tag]
        T = g.L.reshape(-1, 3)
        mid = g.V[T].mean(axis=1)
        n = unit(g.N.reshape(-1, 3, 3).mean(axis=1))
        out = g.V[T] - mid[:, None]
        corners = np.concatenate([mid[:, None], g.V[T] + out / np.maximum(np.linalg.norm(out, axis=2, keepdims=True), 1e-9) * near * s], axis=1) + n[:, None] * (0.001 - proud) * s
        gone = np.array([all(tree.ray_cast(q.tolist(), n[j].tolist(), deep * s)[0] is not None for q in corners[j]) for j in range(len(T))])
        left = Skin(g.V, T[~gone], g.N.reshape(-1, 3, 3)[~gone].reshape(-1, 3), g.K.reshape(-1, 3)[~gone].ravel(), g.ramp, g.finish)
        p.laid[tag] = (i, left)
        bone, material, _ = p.rig.parts[i]
        p.rig.parts[i] = (bone, material, left.xf(np.linalg.inv(turns(p.rig, p.pose)[bone])))


def pipes_(n, seed, rr, even=0.16):
    """Folds round a figure, no two as wide, 4 columns each: the angles (crest, flank, hollow, flank), how proud each column is and which fold it
    is of."""
    wide = rr.uniform(0.55, 1.65, n)
    at = np.concatenate([[0.0], np.cumsum(wide)]) / wide.sum()
    a = (at[:-1, None] + (at[1:] - at[:-1])[:, None] * np.array([0.0, 0.20, 0.47, 0.76])).ravel() * TAU - math.pi
    k = np.arange(n * 4)
    return a, np.array([1.0, 0.26, -1.0, 0.18])[k % 4], k // 4


def tone(P, seed, size=0.09):
    """Cloth is never one colour: where it has been washed, sat on, leant on."""
    q = np.asarray(P, dtype=float).reshape(-1, 3).astype(F32)
    return (0.16 * noise(q, size, seed) + 0.09 * noise(q, size * 0.35, seed + 3)).reshape(np.asarray(P).shape[:-1])


# -- the solid under the clothes

def arm_line(p, side, end):
    a, e, w = [p.at(n + side) for n in ('upperarm.', 'forearm.', 'hand.')]
    return (a, e, w, a + (e - a) * end if end <= 1 else e + (w - e) * (end - 1))


ROOT = 0.047                                                          # how thick a sleeve leaves the shoulder


def robe(p, trunk, arms=0.16, wide=(1.0, 1.0)):
    """The body with a tunic on: the trunk, the shoulders, and the arms as far as arms of their length."""
    s = p.s
    f = trunk.fat(0.010 * s)
    limbs = []
    for side, w in zip('LR', wide):
        a, e, _, _ = arm_line(p, side, 1.0)
        a = a - np.array([0, 0.004 * s, 0])
        limbs.append(path([a, a + (e - a) * arms], [ROOT * s * w, (ROOT + 0.006) * s * w]))
    # what faces.bust() puts under it: the slope of the shoulders and the collar bones
    bones = [p.u('chest', both(path([(0.045, 1.496, -0.034), (0.080, 1.463, -0.034), (0.135 * p.b, 1.430, -0.020)], [0.026, 0.034, 0.038]))), p.u('chest', both(path(curve([(0.030, 1.426, 0.060), (0.066, 1.434, 0.058), (0.128 * p.b, 1.452, 0.014)], 3), 0.0125)))]
    return blend(0.016 * s, blend(0.055 * s, f, *limbs), *bones)


def frames(p, y):
    """Spots and ways given in the body's own measures, put where the pose has them: the breast's by the chest, the waist's by the spine."""
    A, B = F.frame(p, 'chest'), F.frame(p, 'spine')

    def put(Q):
        Q = np.asarray(Q, dtype=float)
        w = ease(1.32, 1.12, y)
        return through(A, Q) * (1 - w) + through(B, Q) * w
    return put


NECK = (0.069, 0.074, 0.076)                                          # the opening: half as wide, how far before and behind the middle of the neck


def tunic_top(p, cloth, trunk, belt=1.055, stripes=False, **_):
    """The tunic to the belt: two woollen squares sewn at the shoulders, so it hangs in folds from there down and in to the belt, sags a
    little between them at the neck, and is drawn up over the belt and bloused."""
    s, rr, w = p.s, dice(p, 'top'), worn(p)
    seed = rr.uniform(0, 9)
    ramp = CLOTH[cloth]
    toga = p.rig.name in ('watcher-d', 'client-d', 'east-actor')          # under a toga it lies close, or its folds come through
    beast = getattr(p, 'paw', False)
    solid = robe(p, trunk)
    folds = max(8 + (P_.RICH > 0.6), many(10 if toga else 14))
    a, wave, which = pipes_(folds, seed, rr)
    m = len(a)
    for x in (-math.pi / 2, math.pi / 2):                                 # one column over the very point of each shoulder
        a[int(np.argmin(np.abs(a - x)))] = x
    if stripes:                                                           # the clavi are as wide as three fingers all the way down
        for x in (0.62, -0.62, math.pi - 0.62, -math.pi + 0.62):
            j = int(np.argmin(np.abs(a - x + 0.08)))
            a[j], a[j + 1] = x - 0.08, x + 0.08
        a = np.sort(a)
    size = rr.uniform(0.30, 1.40, folds)[which]
    start = rr.uniform(0.0, 0.8, folds)[which]                          # how far down each fold begins
    # where the opening's edge is
    top = 1.33
    put = frames(p, top)
    wide = 1.12 if beast else 1.0
    full_ = lambda v: np.sign(v) * np.abs(v) ** 0.66                                                                # noqa: E731 (a scoop, not a point)
    nx, nz = {'scoop': (NECK[0], NECK[1]), 'slit': (NECK[0] * 0.95, NECK[1] * 0.86), 'wide': (NECK[0] * 1.20, NECK[1] * 0.90)}[w['neck']]
    e = np.stack([nx * wide * full_(np.sin(a)), 0 * a + top, np.where(np.cos(a) > 0, nz, NECK[2]) * full_(np.cos(a))], 1)
    mid, up = put(e), unit(F.frame(p, 'chest')[:3, 1])
    high = inward(solid, mid, np.broadcast_to(up, mid.shape), 0.24 * s)
    for _ in range(3):                                                    # an even line, whatever bones it goes over
        high = 0.5 * high + 0.25 * (np.roll(high, 1) + np.roll(high, -1))
    rise = np.arctan2(high / s, np.hypot(e[:, 0], e[:, 2])) - (0.24 * np.exp(-(a / 0.20) ** 2) if w['neck'] == 'slit' else 0)
    az0 = np.arctan2(e[:, 0], e[:, 2])
    eased = lambda q: a + (az0 - a) * (1 - q) ** 2                        # from the opening's own shape to even columns by the points of the shoulders      # noqa: E731
    front = ease(-0.1, 0.7, np.cos(a))
    G, K, lit, much = [], [], [], []
    lent = w.get('lent')                                                   # how far what is under the ribs goes back to where it is on who stands upright: it is all on the chest's bone, and stood open over the belt there
    upright = F.frame(p, 'chest') @ np.linalg.inv(F.frame(p, 'spine'))
    limbs = [(p.at('upperarm.' + side), unit(p.at('forearm.' + side) - p.at('upperarm.' + side))) for side in 'LR']

    def row(y, el, az, k, off=0.0, h=None, dye=0.0):
        """One row: by the ways el and az from the middle at y, off metres (at 1.72 m) out from the solid; h: its folds, and dye how much they
        show in its colour. A fold is no deeper than it is wide, and there is none on the arm's root: the sleeve goes on from there."""
        put = frames(p, y)
        q = np.stack([0 * a, 0 * a + y, 0 * a - 0.004], 1)
        d = np.stack([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)], 1)
        mid = put(q)
        way = unit(put(q + d) - mid)
        P = mid + way * inward(solid, mid, way, 0.40 * s)[:, None]
        n = unit(slope(solid, P, 0.010))
        lit.append(n)
        much.append(0 * a)
        if h is not None:
            clear = ease(0.055, 0.130, np.min([np.linalg.norm(P - r, axis=1) for r, _ in limbs], axis=0) / s)
            under = np.max([ease(-0.006, 0.022, (P - r) @ v / s) * ease(0.074, 0.060, np.linalg.norm(P - r - np.outer((P - r) @ v, v), axis=1) / s) for r, v in limbs], axis=0)
            h = h * clear * np.clip(np.linalg.norm(np.roll(P, 2, axis=0) - np.roll(P, -2, axis=0), axis=1) / (0.070 * s) - 0.15, 0.05, 1.0)
            much[-1] = 1 - clear
            k = k + dye * h
            off = off * clear + h - 0.0030 * under
        P = P + n * (np.asarray(off + 0 * a) * s)[:, None]
        if lent:
            P = P + (through(upright, P) - P) * (lent * ease(1.32, 1.12, y))
        G.append(P)
        K.append(np.clip(k + tone(P, 7), 0, 1))
    n1, n2 = (6, 4) if toga else (max(6, many(8)), many(6))
    band = 0.0135
    step = band / np.maximum(np.hypot(np.hypot(e[:, 0], e[:, 2]), high / s), 0.05)      # the band's width, as an angle
    edge = 0.6
    row(top, rise + 0.35 * step, az0, edge, -0.004)
    row(top, rise + 0.06 * step, az0, edge, 0.0042)
    row(top, rise - 0.90 * step, az0, edge, 0.0042)
    row(top, rise - 1.02 * step, az0, 0.42, 0.0018)
    far = 0.075 * np.sin(2 * a)
    slack = [0.0, 1.0, -0.7, 0.9, -0.55, 0.6, -0.2]
    for i in range(1, n1 + 1):                                            # over the shoulders and the breast
        q = i / n1
        t = 0.55 * q
        az = eased(q) - far * t * 2.0 + 0.17 * np.sin(2 * a) * ease(0.15, 0.55, q)      # the columns closer where they round the shoulder
        el_ = (rise - 1.02 * step) * (1 - q)
        grow = ease(start * 0.35, start * 0.35 + 0.50, t)
        sag = np.interp(i, range(len(slack)), slack) * 0.0042 * ease(0.35, 0.95, np.cos(az * 1.15)) * front * (0.6 if toga else 1.0)
        h = (0.0105 * wave * size * grow) * w['folds'] * (0.6 if toga else 1.0) + sag
        row(top, el_, az, 0.60, 0.0030, h, 56)
    low = belt + 0.030
    for i in range(1, n2 + 1):                                            # down the ribs
        q = i / n2
        t = 0.55 + 0.45 * q
        az = a - far * (1.1 + 0.9 * q) + 0.17 * np.sin(2 * a) * (1 - q) ** 2
        h = 0.0112 * wave * size * w['folds'] * (0.65 + 0.35 * q) * ease(start * 0.35, start * 0.35 + 0.50, t) * (0.7 if toga else 1.0)
        sag = np.interp(n1 + i, range(len(slack)), slack, right=0.0) * 0.0035 * front
        row(top + (low + 0.035 - top) * q, 0 * a, az, 0.60, 0.003 + sag + 0.012 * q ** 2, h, 48)
    az = a - far * 2.0
    lean = 0.008 * np.sin(2 * a + seed) + 0.006 * np.sin(5 * a + 2 * seed)
    full = 0.45 if toga else 1.0
    for dy, out, deep, k in ((0.012, 0.026, 0.0090, 0.74), (-0.008, 0.031, 0.0100, 0.66), (-0.020, 0.025, 0.0105, 0.42), (-0.021, 0.006, 0.0040, 0.10))[0 if P_.RICH > 0.6 else 1:]:      # drawn up over the belt, and in behind it
        h = deep * wave * size * w['folds'] * full
        row(low + dy, 0 * a, az, k, out * full, h, 26)
        G[-1] = G[-1] + unit(F.frame(p, 'spine')[:3, 1]) * (lean * s * full)[:, None]
    if lent:                                                              # and on down behind the belt, so that there is cloth where it still lifts
        row(low - 0.060, 0 * a, az, 0.42, -0.034)
    lines = []
    if stripes:                                                           # the clavi: from the shoulders down either side of the breast, before and behind
        for x in (0.62, -0.62, math.pi - 0.62, -math.pi + 0.62):
            j = int(np.argmin(np.abs(a - x + 0.08)))
            lines.append((j, j + 1, 2.0, 3))
    G = np.array(G)
    wear(p, 'chest', mat(cloth), grid(G, K, ramp, wrap=True, bands=((0, 3, w['edge']),), stripes=lines, lit=lit, much=much, away=np.repeat(G.mean(axis=1), m, axis=0) * [1, 0, 1] + [0, p.at('chest')[1] - 0.05 * s, 0]), 'top')


def sleeve(p, side, cloth, end=0.66, wide=1.0, border=True, tris=430, snug=False):
    """The breast's stuff going on down the arm: laid over the same solid as the breast, its first rows just under it, then hanging in folds
    beneath the arm and open at its end."""
    s, rr, w = p.s, dice(p, side), worn(p)
    a, e, wr, stop = arm_line(p, side, end)
    g = 1.0 + (wide - 1.0) * 2.0                                          # wide follows the girth of the arm
    trunk = P_.body(p)
    long_ = end > 1
    r_end = 0.052 if snug else (0.057 if not long_ else 0.054) * g      # a sleeve lies on its arm: wider, it stood round it like the end of a pipe
    low = np.array([0, 0.004 * s, 0])
    pts, rad = [a - low, a - low + (e - a) * 0.24], [ROOT * s, (ROOT + 0.006) * s]
    if long_:
        pts += [e, stop + unit(stop - e) * 0.05 * s]
        rad += [0.056 * g * s, r_end * s]
    else:
        pts += [stop + unit(e - a) * 0.05 * s]
        rad += [r_end * s]
    pts.insert(2, a - low + (e - a) * 0.42)                               # the arm's own flesh is thick here
    rad.insert(2, (0.066 if long_ else 0.0580) * g * s)
    tube = path(pts, rad)
    solid = blend(0.055 * s, trunk.fat(0.010 * s), tube)
    seed = rr.uniform(0, 9)
    spans = [('upperarm.', a, e if long_ else stop, not long_)] + ([('forearm.', e, stop, True)] if long_ else [])
    for bone, q0, q1, last in spans:
        way = unit(q1 - q0)
        long = float(np.linalg.norm(q1 - q0))
        down = np.array([0.0, -1.0, 0.0]) + way * way[1]
        lies = min(1.0, float(np.linalg.norm(down)) * 1.3)                # how level the arm is: how much hangs from it
        down = unit(down) if lies > 0.16 else unit(np.cross(way, [1.0, 0, 0]))
        b = np.cross(way, down)
        folds = many(7 if last else 6)
        m = folds * 4
        th = np.arange(m) * TAU / m + 0.10 * np.sin(np.arange(m) * TAU / m * 2 + seed)
        wave = np.array([1.0, 0.40, -1.0, 0.40])[np.arange(m) % 4]
        size = rr.uniform(0.6, 1.3, folds)[np.arange(m) // 4]
        dirs = np.outer(np.cos(th), down) + np.outer(np.sin(th), b)
        under = (0.5 + 0.5 * np.cos(th)) ** 1.3 * lies + 0.30 * (1 - lies)
        band = 0.0135 * s / long
        if bone == 'upperarm.':
            body = [0.10, 0.26, 0.42, 0.58, 0.78] if last else [0.10, 0.28, 0.48, 0.66, 0.84, 1.0]
            body = [-0.045, -0.012, *np.interp(np.linspace(0, 1, max(4, many(len(body)))), np.linspace(0, 1, len(body)), body)]
        else:
            body = [0.0, 0.10, 0.28, 0.50, 0.72]
        rows = [(t, 1.0) for t in body]
        rows = ([] if bone == 'upperarm.' else [(-0.14, 0.15), (-0.09, 0.82)]) + rows
        rows += [(1.0 - band - 0.012, 1.0), (1.0 - band, 1.0), (1.0, 1.0)] if last else [(1.09, 0.82), (1.15, 0.12)]
        G, K, lit, much = [], [], [], []
        for i, (t, f) in enumerate(rows):
            at = q0 + way * (long * t) - (low if bone == 'upperarm.' else 0)
            mid = np.broadcast_to(at, dirs.shape)
            most = (0.105 + 0.02 * g) * s
            inside = solid.d((mid + dirs * most).astype(F32)) < 0
            bare_ = np.interp(t * long, np.linspace(0, long, 5), np.interp(np.linspace(0, 1, 5), (0, 0.4, 1), (ROOT, (0.054 if long_ else 0.057) * g, r_end if last else 0.054 * g))) * s
            r = np.full(m, bare_) if t * long > 0.36 * np.linalg.norm(e - a) or bone == 'forearm.' else np.where(inside, bare_ * 0.9, np.minimum(inward(solid, mid, dirs, most, 30), bare_ + 0.024 * s * ease(0.50, 0.15, np.linalg.norm(at - a) / (0.27 * s)))) * f      # past the armpit it is the arm's alone
            u = np.clip(t, 0, 1) if last or bone == 'upperarm.' else 1.0
            if bone == 'forearm.':
                u = 0.45 + 0.55 * u
            elif long_:
                u = 0.55 * u
            grow = ease(0.10, 0.75, u)
            h = (0.0095 if not long_ else 0.0125) * wave * size * (0.40 + 0.75 * under) * grow * w['folds']
            if long_:
                h = np.maximum(h, -0.0035)
            cross = np.sin(t * long / s * 95 + 2.2 * np.sin(th + seed)) * 0.0020 * ease(0.05, 0.3, u)
            bent = 0.0 * th
            if long_:                                                     # the inside of the elbow: pushed into cross folds, and dark
                near = math.exp(-((float(np.linalg.norm(at - e)) / (0.080 * s)) ** 2))
                bent = near * np.clip(dirs @ unit(unit(a - e) + unit(wr - e)), 0, 1)
                cross = cross * (1 + 2.5 * near)
            hang = (0.018 if not long_ else 0.0 if snug else 0.018 if bone == 'forearm.' else 0.008) * u ** 1.4 * under
            if last:
                slack = 1.0 - (1.0 - w['mouth']) * ease(0.35, 0.95, t)
                hang, h, r = hang * slack, h * slack, r * (slack + (0.62 if long_ else 0.86) * (1.0 - slack))      # a wrist is thinner than the arm over its elbow
            sunk = ((-0.0060, -0.0004, 0.0022)[i] if i < 3 else 0.0045) if bone == 'upperarm.' else 0.0060      # sewn on in a clean line round the shoulder
            lifted = 0.0016 if last and i >= len(rows) - 2 else 0.0
            P = mid + dirs * (r + (h + cross + hang + sunk + lifted) * min(1, f) * s)[:, None]
            if last:
                P = P + way * (0.007 * s * u ** 3 * (np.sin(th * 2 + seed) + 0.15 * wave))[:, None]
            G.append(P)
            lit.append(unit(slope(solid, P, 0.010 * s)))
            much.append(0 * th + (ease(0.145, 0.060, np.linalg.norm(at - a) / s) if bone == 'upperarm.' else 0.0))
            K.append(np.clip(0.60 + 32 * h + 25 * cross + tone(P, 7) - 0.65 * bent - 0.22 * (bone == 'upperarm.' and i == 0) - (0.5 if f < 1 else 0), 0, 1))
        G = np.array(G)
        wear(p, bone + side, mat(cloth), grid(G, K, CLOTH[cloth], wrap=True, thick=0.0045 * s, inner=(6 if long_ else 5 if P_.RICH > 0.6 else 3) if last and not snug else 0, lit=lit, much=much, bands=[(len(rows) - 2, len(rows) - 1, w['edge'])] if border and last else ()), bone + side)


def skirt(p, cloth, hem, trunk, belt_y=1.05, flare=1.0, folds=0.028, stripes=False, tris=1300, border=0.021):
    """Standing: gathered by the belt, then falling in round folds that open toward the hem, tight where a thigh presses."""
    s, rr, w = p.s, dice(p, 'skirt'), worn(p)
    long = belt_y - hem > 0.7
    seed = rr.uniform(0, 9)
    cone, base = F.fall(p, belt_y, hem, flare)
    n = many(16 if long else 14)
    a, wave, which = pipes_(n, seed, rr)
    size = rr.uniform(0.35, 1.40, n)[which]
    start = rr.uniform(-0.1, 0.55, n)[which]                               # some folds begin lower down than others
    ts = np.linspace(0, 1, many(9 if long else 7)) ** 1.15
    ts = [-0.028 / (belt_y - hem), *(ts * (1 - (border + 0.002) / (belt_y - hem))), 1.0 - border / (belt_y - hem), 1.0]
    G, K = [], []
    for i, t in enumerate(ts):
        b = a + (0.05 * np.sin(3 * a + seed) + 0.05) * t * t + 0.035 * np.sin(5 * t + 1.7 * which) * t
        way = np.stack([np.sin(b), 0 * b, np.cos(b)], 1)
        y = (belt_y + (hem - belt_y) * t) * s + (0.010 * np.sin(2 * a + seed) + 0.005 * np.sin(5 * a + 2 * seed) + 0.004 * wave) * s * t ** 3
        mid = np.stack([0 * a, y, 0 * a], 1)
        r, r0 = inward(base, mid, way, 0.62 * s * p.b), inward(cone, mid, way, 0.62 * s * p.b)
        tight = 1.0 - 0.60 * np.clip((r - r0) / (0.030 * s), 0, 1)
        grow = ease(start, start + 0.45, t) * 0.8 + 0.2
        h = folds * (0.16 + 0.66 * max(t, 0.0) ** 0.8) * size * tight * grow * w['folds'] * np.where(wave < 0, 1.15 * wave, wave)
        P = mid + way * (r + (h + (0.0016 if i >= len(ts) - 2 else 0)) * s)[:, None]
        G.append(P)
        soil = w['soil'] * ease(0.62, 1.0, t) * (0.16 + 0.55 * np.clip(noise(P.astype(F32), 0.06, 11) + 0.2, 0, 1))
        K.append(np.clip(0.58 + 0.38 * np.clip(h / 0.016, -1.4, 1) + tone(P, 7) - soil - 0.30 * ease(0.10, 0.0, t), 0, 1))
    lines = []
    if stripes:
        for x in (0.42, -0.42, math.pi - 0.42, -math.pi + 0.42):
            j = int(np.argmin(np.abs(a - x)))
            lines.append((j, j + 1, 2.0, 0))
    G = np.array(G)
    wear(p, 'pelvis', mat(cloth), grid(G, K, CLOTH[cloth], wrap=True, thick=0.0050 * s, inner=1, bands=[(len(ts) - 2, len(ts) - 1, w['edge'])] if border else (), stripes=lines), 'skirt')
    for what, round_, down in w['patch']:
        if what == 'skirt':
            patch(p, 'pelvis', G, a, ts, round_, down, cloth)


def faced(g, middle, where):
    """Of a tube of cloth about middle (a point for each corner of its outside): the faces that a crease has turned inwards are turned out again, where it says so. Left
    as they were they are not drawn, and one saw through the lap: under a broad belly, and here and there over the knees."""
    T, N, K = g.L.reshape(-1, 3).copy(), g.N.reshape(-1, 3, 3).copy(), g.K.reshape(-1, 3).copy()
    own = (T < len(middle)).all(axis=1)
    out = np.zeros((len(T), 3))
    out[own] = unit((g.V[T[own]] - middle[T[own]]).mean(axis=1))
    A = g.V[T]
    turned = own & ((np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * out).sum(axis=1) < 0)
    turned[own] &= where[T[own]].all(axis=1)
    T[turned], N[turned], K[turned] = T[turned][:, ::-1], N[turned][:, ::-1], K[turned][:, ::-1]
    A = g.V[T]                                                        # and none is shaded by a normal of its back, which drew it black: a fold lying over the knee did
    drawn = unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))[:, None]
    N[own] = unit(N[own] + drawn[own] * (1.3 * np.clip(0.45 - (N[own] * drawn[own]).sum(axis=2, keepdims=True), 0, None)))
    return type(g)(g.V, T, N.reshape(-1, 3), K.ravel(), g.ramp, g.finish)


def spanned(G, front, along, out, under, step, near):
    """Rows of a lap, from the belt on to the thighs, that follow each other: each was found by a ray of its own, and in the corner between a belly and a thigh the rays
    cross, so that the cloth lay folded back over itself in teeth. Rows out of their order are left out and the cloth goes straight over the corner, clear of what is under it."""
    n = len(G)
    for j in np.nonzero(front)[0]:
        x = G[:, j] @ along
        best = [(1, -1)] + [(0, -1)] * (n - 1)                          # the most rows, from the first to this one, that are in order
        for i in range(1, n):
            best[i] = max(((best[k][0] + 1, k) for k in range(i) if best[k][0] and x[i] - x[k] > step * (i - k)), default=(0, -1))
        i = n - 1 if best[-1][0] else max(range(n), key=lambda q: best[q][0])
        good = [i]
        while best[i][1] >= 0:
            i = best[i][1]
            good.append(i)
        good.sort()
        lost = [i for i in range(good[-1]) if i not in good]
        P = np.stack([np.interp(lost, good, G[good, j, c]) for c in range(3)], 1) if lost else np.zeros((0, 3))
        for _ in range(8 if lost else 0):
            P = P + out * np.clip(near - under.d(P.astype(F32)), 0, near * 2)[:, None]
        G[lost, j] = P
    return G


BENT = 25                                                               # degrees


def lap(p, *a, **k):
    """laid() for who bends no further over it than BENT: at 29 the cloth was creased double between belly and thighs, and showed its black back there in slits. It hangs from the hips, so
    it is the same lap."""
    pose, spine = p.pose, p.pose.get('spine', (0, 0, 0))
    p.pose = {**pose, 'spine': (min(spine[0], BENT), *spine[1:])}
    try:
        laid(p, *a, **k)
    finally:
        p.pose = pose


def laid(p, cloth, hem=0.62, tris=1300, border=0.020):
    """Seated: from the belt over the thighs, sagging between them, and down past the knees: one tube of cloth that bends where the lap does,
    its folds running from the hips to the knees and falling from there."""
    s, b, rr, w = p.s, p.b, dice(p, 'lap'), worn(p)
    hips, knees, feet = [[p.at(n + '.' + side) for side in 'LR'] for n in ('thigh', 'shin', 'foot')]
    mid_h, mid_k = (hips[0] + hips[1]) / 2, (knees[0] + knees[1]) / 2
    drop = [k + (f - k) * (hem - 0.40) for k, f in zip(knees, feet)]
    mid_d = (drop[0] + drop[1]) / 2
    parts = [path([h + [0, 0.004, 0], k + [0, 0.004 * s, 0.008 * s]], [0.096 * s * b, 0.072 * s * b]) for h, k in zip(hips, knees)]
    seat = ell(mid_h + [0, 0.045 * s, -0.012 * s], (0.176 * s * b, 0.125 * s, 0.135 * s * b))
    web = path([mid_h + [0, 0.02 * s, 0.05 * s], mid_k + [0, -0.022 * s, -0.004 * s]], [0.085 * s, 0.050 * s])
    solid = blend(0.06 * s, *parts, seat, web, P_.body(p).fat(0.006 * s))
    down = blend(0.05 * s, *[path([k + [0, 0, 0.014 * s], d + [0, 0, 0.022 * s], d + (d - k) * 0.5 + [0, 0, 0.022 * s]], [0.070 * s * b, 0.074 * s * b, 0.074 * s * b]) for k, d in zip(knees, drop)], path([knees[0] + [0, -0.03 * s, 0.010 * s], knees[1] + [0, -0.03 * s, 0.010 * s]], 0.050 * s), path([mid_k + [0, -0.03 * s, 0.006 * s], mid_d + [0, 0.0, 0.010 * s], mid_d + (mid_d - mid_k) * 0.5], 0.050 * s))
    solid = blend(0.05 * s, solid, down)
    alone = blend(0.05 * s, blend(0.06 * s, *parts, seat, web, p.u('pelvis', ell((0, 0.960, -0.006), (0.160 * b, 0.095, 0.112 * b)))), down)      # and without the breast, which leans over it
    T = F.frame(p, 'spine')
    ahead = unit(T[:3, 2])
    along_, fell = unit(mid_k - mid_h), unit(mid_d - mid_k)
    over = unit(np.cross(along_, [1.0, 0, 0]))
    over = over if over[1] > 0 else -over
    front = unit(np.cross(fell, [1.0, 0, 0]))
    front = front if front[2] > 0 else -front
    waist = lambda y, z=0.0: through(T, [[0, y, z]])[0]                                                              # noqa: E731
    mix = lambda u, v, k: unit(u * (1 - k) + v * k)                                                                 # noqa: E731
    long = float(np.linalg.norm(mid_d - mid_k))
    bend = mid_k + (over * -0.004 - along_ * 0.004) * s
    spots = [(waist(1.120 if hem <= 1 else 1.082), ahead, 0.0), (waist(1.035), ahead, 0.1), (waist(0.990, 0.005), mix(ahead, over, 0.35), 0.25), (mid_h + along_ * 0.075 * s, mix(ahead, over, 0.72), 0.35)]
    spots += [(mid_h + (mid_k - mid_h) * u, over, 0.45 + 0.25 * u) for u in np.linspace(0.36, 0.82, many(3))]
    spots += [(bend, mix(over, front, k), 0.75 + 0.1 * k) for k in (0.25, 0.58, 0.86)]
    spots += [(mid_k + fell * long * u, front, 0.85 + 0.15 * u) for u in (*np.linspace(0.34, 0.80, 2), 1 - (border + 0.002) * s / long, 1 - border * s / long, 1.0)]
    n = many(13)
    k = np.arange(n * 4)
    a = np.linspace(-1, 1, n * 4, endpoint=False) + 1.0 / (n * 4)
    seed = rr.uniform(0, 9)
    a = math.pi * (0.78 * a + 0.22 * a ** 3) + 0.05 * np.sin(5 * a + seed)      # closest where it is seen
    wave, which = np.array([1.0, 0.42, -1.0, 0.42])[k % 4], k // 4
    size = rr.uniform(0.45, 1.3, n)[which]
    side = np.array([1.0, 0, 0])
    G, K = [], []
    for i, (q, out, t) in enumerate(spots):
        twist = 0.07 * np.sin(4 * t + 1.7 * which) * t
        c, z = np.cos(a + twist), np.sin(a + twist)
        dirs = np.outer(c, out) + np.outer(z, side)
        r = inward(solid if i < 3 else alone, np.broadcast_to(q, dirs.shape), dirs, 0.36 * s * max(1.0, b)) - ((0.026 if hem <= 1 else 0.020) if i == 0 else 0.0) * s
        if i < 3 and hem > 1:                                            # who is broad and leans in a long robe: his belt's front was found on his knees, and lay there
            r = np.minimum(r, 0.265 * s * b)
        elif i < 6 and hem > 1:                                          # and under the thighs it is on the seat, not on what falls to the feet
            r = np.where(c < -0.4, np.minimum(r, 0.15 * s * b), r)
        grow = 0.25 + 0.75 * ease(0.1, 0.45, t) - 0.35 * ease(0.62, 0.74, t) * ease(0.95, 0.82, t)      # pulled over the knees
        on = ease(0.12, 0.02, np.minimum(*[np.linalg.norm(q + dirs * r[:, None] - kk, axis=1) for kk in knees]) / s - 0.05)
        h = 0.0135 * wave * size * grow * (1 - 0.55 * on) * w['folds'] * np.where(wave < 0, 1.2, 1.0)
        at = q + dirs * r[:, None]
        h = h * np.clip(np.linalg.norm(np.roll(at, 2, axis=0) - np.roll(at, -2, axis=0), axis=1) / (0.080 * s) - 0.10, 0.1, 1.1) + 0.0045 * np.sin(t * 34 + 2 * np.sin(2 * a + seed)) * ease(0.15, 0.3, t) * ease(0.72, 0.6, t) * np.clip(c, 0, 1) * (1 - on)
        P = q + dirs * (r + (0.004 + h + (0.0016 if i >= len(spots) - 2 else 0)) * s)[:, None]
        if t > 0.80:                                                      # what falls from the knee is not behind it
            back = (G[-1] - P) @ front - 0.010 * s
            P = P + np.outer(np.clip(back, 0, None) * np.clip(c * 2, 0, 1), front)
            P = P + np.outer(np.clip((G[-1] - P) @ fell + 0.004 * s, 0, None) * np.clip(c * 2, 0, 1), fell)
        if t > 0.9:
            P = P + fell * (0.009 * np.sin(2 * a + seed) + 0.005 * np.sin(5 * a + 2 * seed))[:, None] * s * ease(0.9, 1.0, t)
        G.append(P)
        soil = w['soil'] * 0.35 * np.clip(noise(P.astype(F32), 0.06, 11) + 0.1, 0, 1) * ease(0.4, 0.9, t)
        K.append(np.clip(0.58 + 28 * h + tone(P, 7) - soil - 0.35 * ease(0.2, 0.0, t) - 0.25 * ease(0.2, -0.6, c) + 0.10 * on, 0, 1))
    G = np.array(G)
    top = 4 + many(3)
    if hem <= 1:                                                     # a long robe's rows are held in above
        G[:top] = spanned(G[:top], np.cos(a) > 0.05, unit(along_ - T[:3, 1]), unit(ahead + over), alone, 0.010 * s, 0.007 * s)
    m = len(a)
    middle = np.repeat([q for q, _, _ in spots], m, axis=0)
    g = grid(G, K, CLOTH[cloth], wrap=True, thick=0.0050 * s, inner=1, bands=[(len(spots) - 2, len(spots) - 1, w['edge'])] if border else (), away=middle)
    p.hang('pelvis', mat(cloth), faced(g, middle, np.tile(np.cos(a) > -0.5, len(spots))))
    for what, round_, dn in w['patch']:
        if what == 'lap':
            patch(p, 'pelvis', G, a, np.arange(len(G)) / (len(G) - 1), round_, dn, cloth, away=mid_k)


def drape(p, cloth, trunk, foot=0.13, tris=0, sag=1.0):
    """The toga: what falls to the feet; the great band of folds that comes from under the right arm across the breast to the left shoulder
    and round the back to the right hip again; and its end, over the left arm and hanging from the forearm."""
    s, b, rr, w = p.s, p.b, dice(p, 'toga'), worn(p)
    ramp, seed = CLOTH[cloth], rr.uniform(0, 9)
    _, fallen = F.fall(p, 1.04, foot, 0.62)
    # to the feet
    n = many(12)
    a, wave, which = pipes_(n, seed, rr)
    size, start = rr.uniform(0.35, 1.40, n)[which], rr.uniform(-0.1, 0.5, n)[which]
    G, K = [], []
    ts = [0.0, 0.10, 0.24, 0.40, 0.56, 0.72, 0.86, 0.972, 0.976, 1.0]
    for i, t in enumerate(ts):
        c = a + 0.34 * (1 - t) ** 1.5 + 0.03 * np.sin(5 * t + 1.7 * which)      # they come down from the left side
        way = np.stack([np.sin(c), 0 * c, np.cos(c)], 1)
        mid = np.stack([0 * a, (1.04 + (foot - 1.04) * t + (0.012 * np.sin(2 * a + seed) + 0.006 * np.sin(5 * a)) * t ** 3) * s, 0 * a], 1)
        h = 0.026 * (0.25 + 0.75 * t ** 0.7) * size * (0.25 + 0.75 * ease(start, start + 0.4, t)) * w['folds'] * np.where(wave < 0, 1.2 * wave, wave)
        P = mid + way * (inward(fallen, mid, way, 0.62 * s * b) + (0.004 + h + (0.0016 if i > len(ts) - 3 else 0)) * s)[:, None]
        G.append(P)
        soil = w['soil'] * ease(0.75, 1.0, t) * (0.2 + 0.5 * np.clip(noise(P.astype(F32), 0.06, 11) + 0.2, 0, 1))
        K.append(np.clip(0.58 + 0.40 * np.clip(h / 0.018, -1.4, 1) + tone(P, 7) - soil, 0, 1))
    wear(p, 'spine', mat(cloth), grid(G, K, ramp, wrap=True, thick=0.005 * s, inner=1, bands=[(len(ts) - 2, len(ts) - 1, 2.0)]), 'to-feet')
    # the band: its two edges, from the right side over the breast to the shoulder and down the back
    upper = [(-0.168, 1.150, -0.010), (-0.105, 1.170, 0.120), (0.000, 1.255, 0.145), (0.062, 1.372, 0.120), (0.080, 1.468, 0.040), (0.080, 1.474, -0.045), (0.040, 1.385, -0.115), (-0.050, 1.265, -0.130), (-0.138, 1.180, -0.095)]
    lower = [(-0.205, 0.930, 0.000), (-0.140, 0.800, 0.140), (0.010, 0.735, 0.195), (0.150, 0.900, 0.175), (0.225, 1.330, 0.060), (0.238, 1.390, -0.030), (0.200, 1.180, -0.125), (0.040, 1.000, -0.165), (-0.135, 0.930, -0.125)]

    def loop(pts, m):
        P = [np.array(v, dtype=float) for v in pts]
        P = P[-2:] + P + P[:3]
        q = np.array(curve(P, 8))[16:16 + 8 * len(pts)]
        return np.stack([np.interp(u * len(q), range(len(q) + 1), np.append(q[:, c], q[0, c])) for c in range(3)], 1)
    m = many(38)
    u = np.interp(np.arange(m) / m, (0, 0.27, 0.66, 1), (0, 0.33, 0.62, 1))      # more rows where it turns over the shoulder
    A, B = loop(upper, m), loop(lower, m)
    folds = many(6.5)
    f = np.arange(folds * 4 + 1)
    broad = rr.uniform(0.50, 1.60, folds)                                 # no two folds as wide
    lay_ = np.append(0, np.cumsum(broad)) / broad.sum()
    v = np.append((lay_[:-1, None] + np.diff(lay_)[:, None] * np.array([0.0, 0.34, 0.52, 0.74])).ravel(), 1.0)
    round_ = np.array([0.0, 0.62, 1.0, 0.42])[f % 4]                    # each fold laid over the next, steep on its lower side
    big = np.append(np.clip(broad, 0.6, 1.35), 1.0)[f // 4]
    turn, much_ = rr.uniform(0, TAU, folds + 1), rr.uniform(0.15, 0.55, folds + 1)      # and each dies away somewhere along its way
    under = blend(0.05 * s, trunk.fat(0.022 * s), Field(lambda P: np.maximum(fallen.d(P), P[:, 1] - 1.05 * s), fallen.lo, fallen.hi), path([p.at('upperarm.L'), p.at('upperarm.L') + (p.at('forearm.L') - p.at('upperarm.L')) * 0.9], 0.060 * s))
    G, K = np.zeros((len(f), m, 3)), np.zeros((len(f), m))
    ahead = np.interp(u, (0, 0.08, 0.2, 0.33, 0.45, 0.60, 0.85, 1), (0.7, 0.9, 1.0, 0.9, 0.55, 0.65, 0.75, 0.7))
    for i in f:
        q = A * (1 - v[i]) + B * v[i]
        q[:, 1] -= 0.035 * sag * math.sin(v[i] * math.pi) * np.exp(-((u - 0.20) / 0.12) ** 2)
        P = np.zeros_like(q)
        for j in range(m):
            P[j] = frames(p, q[j, 1])([q[j] * [b if abs(q[j, 0]) > 0.05 else 1, 1, b]])[0]
        loose = big[i] * (1 - much_[i // 4] * (1 + np.sin(TAU * u * 2 + turn[i // 4])))
        h = 0.030 * ahead * loose * round_[i] * w['folds']
        lift = np.where(np.isin(i, (0, len(f) - 1)), 0.001, 0.012 + h)
        P, _ = onto(under, P, 0.0, 10)
        out = unit(slope(under, P, 0.03))
        G[i] = P + out * (lift * s)[:, None]
        K[i] = np.clip(0.55 + (np.array([0.02, 0.62, 0.98, 0.42])[i % 4] - 0.55) * np.clip(0.45 + 0.6 * loose, 0, 1.1) + 0.12 * np.sin(TAU * u * 2 + i) + tone(G[i], 7), 0, 1)
    wear(p, 'spine', mat(cloth), grid(G, K, ramp, wrap=True, thick=0.005 * s, inner=3, away=np.repeat([[0.02, 1.16 * s, 0]], G.shape[0] * m, axis=0)), 'band')
    # the left arm in it, and what hangs from the forearm
    sleeve(p, 'L', cloth, 1.28, 1.0, False, snug=True)                    # its end is under what lies on the forearm
    e, wr = p.at('forearm.L'), p.at('hand.L', 0, 0.02, 0)
    way = unit(wr - e)
    side = unit(np.cross([0, 1.0, 0], way))
    side = side if side[0] > 0 else -side
    far = float(np.linalg.norm(wr - e))
    n = many(9)
    th = np.arange(n * 4) * TAU / (n * 4)
    wave, big = np.array([1.0, 0.35, -1.0, 0.35])[np.arange(n * 4) % 4], rr.uniform(0.55, 1.25, n)[np.arange(n * 4) // 4]
    G, K, mids = [], [], []
    prof = [(0.071, 0.0, 0.78, 0.0), (0.068, 0.42, 0.88, 0.0), (0.060, 0.84, 0.96, 0.12), (0.028, 1.02, 1.0, 0.30), (-0.035, 1.02, 1.02, 0.55), (-0.12, 1.0, 1.0, 0.8), (-0.22, 1.02, 1.02, 1.0), (-0.33, 1.06, 1.06, 1.1), (-0.45, 1.10, 1.10, 1.2), (-0.545, 1.13, 1.13, 1.25), (-0.550, 1.13, 1.13, 1.25), (-0.570, 1.13, 1.13, 1.25)]
    for i, (y, wide_, long_, g) in enumerate(prof):                              # over the forearm it lies close, and from there it hangs in a sheaf of folds
        x = 0.31 + 0.50 * long_ * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** 0.8
        o = 0.058 * wide_ * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** 0.8
        out = unit(np.outer(np.cos(th), way * [1, 0, 1]) + np.outer(np.sin(th), side))
        short = 1.0 - 0.34 * x * (y < -0.05) + 0.05 * np.sin(4 * x + seed) * (y < -0.3)      # cut on the slant
        P = e + np.outer(x * far, way) + np.outer(o * s, side) + out * ((0.0125 * g * wave * big + 0.0016 * (i > 9)) * s)[:, None] + np.outer((y * short + 0.020 * ease(0.60, 0.10, x) * (y > 0)) * s, [0, 1.0, 0])      # higher over the elbow
        G.append(P)
        mids += [e + way * far * 0.34 + np.array([0, min(y, 0.02) * s, 0])] * len(th)
        K.append(np.clip(0.58 + 0.34 * wave * big * min(1, g + 0.2) + tone(P, 7), 0, 1))
    wear(p, 'spine', mat(cloth), grid(G, K, ramp, wrap=True, thick=0.0055 * s, inner=2, away=mids, bands=[(len(prof) - 2, len(prof) - 1, 2.0)]), 'fall')
    hide(p, ('top', 'to-feet'), [p.laid['band'][1]], 0.060)               # (not under what hangs from the forearm: one sees in behind that)
    hide(p, ('top',), [p.laid['upperarm.L'][1], p.laid['to-feet'][1]])
    p.rig.parts = [q for q in p.rig.parts if not (q[0] == 'upperarm.L' and getattr(q[2], 'finish', '') == 'skin')]      # nothing of the arm's own skin is seen (last: laid counts parts)
    p.laid = {}


def patch(p, bone, G, cols, rows, at, down, cloth, dye=None, away=None):
    """A piece of other stuff sewn on over a hole, with the stitches showing."""
    j = int(np.argmin(np.abs(np.asarray(cols) - at)))
    i = int(np.argmin(np.abs(np.asarray(rows) - down)))
    i0, i1, j0, j1 = max(1, i - 1), min(len(G) - 3, i + 1), max(0, j - 2), min(G.shape[1] - 1, j + 2)
    Q = G[i0:i1 + 1, j0:j1 + 1]
    n = np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0))
    n = unit(n)
    middle = Q.reshape(-1, 3).mean(axis=0)
    if float((n * (Q - ([0, middle[1], 0] if away is None else away))).sum()) < 0:
        n = -n
    dye = dye or {'cream': 'brown', 'red': 'ochre', 'ochre': 'brown', 'green': 'cream', 'blue': 'cream', 'teal': 'brown', 'violet': 'red', 'brown': 'ochre'}.get(cloth, 'brown')
    R = Q + n * 0.0030 * p.s
    k = 0.62 + tone(R, 19) * 1.5
    p.hang(bone, mat(dye), grid(R, k, CLOTH[dye], thick=0.004 * p.s, inner=len(Q) - 1, away=middle - n.reshape(-1, 3).mean(axis=0) * 0.2))
    edge = [R[0, c] for c in range(R.shape[1])] + [R[r, -1] for r in range(1, R.shape[0])] + [R[-1, c] for c in range(R.shape[1] - 2, -1, -1)] + [R[r, 0] for r in range(R.shape[0] - 2, 0, -1)]
    edge, out = np.array(edge + edge[:1]), unit(n.reshape(-1, 3).mean(axis=0))
    stitches(p, bone, edge, middle, out, 0.016)


def stitches(p, bone, line, middle, out, each, long=0.010, ramp=None, wide=0.0022):
    """Thread over an edge: short bars across a line, toward and away from middle."""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    at = np.arange(each / 2, d[-1], each * p.s)
    q = np.stack([np.interp(at, d, line[:, c]) for c in range(3)], 1)
    way = unit(np.stack([np.interp(np.minimum(at + 0.004, d[-1]), d, line[:, c]) - np.interp(np.maximum(at - 0.004, 0), d, line[:, c]) for c in range(3)], 1))
    o = np.broadcast_to(out, q.shape)
    across = unit(np.cross(way, o))
    u, v = across * long / 2 * p.s + way * long * 0.18 * p.s, way * wide / 2 * p.s
    top = o * 0.0022 * p.s
    V = np.stack([q - u - v, q + u - v, q + u + v, q - u + v], 1) + top[:, None]
    T = np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(len(q))[:, None, None] * 4
    V, T = V.reshape(-1, 3), T.reshape(-1, 3)
    A = V[T]
    if float((np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * out).sum()) < 0:
        T = T[:, ::-1]
    p.hang(bone, 'stone-cloth-cream', skin(V, T, np.broadcast_to(out, (len(T) * 3, 3)), np.full(len(T) * 3, 0.55), ramp or CLOTH['cream'], 'weave'))


# -- belts, aprons, cloaks

def belt(p, trunk, y=1.045, kind='leather', r=0.020, knot=True):
    """A strap with edges, holes and a bronze buckle, its end hanging; or a sash of soft stuff, wound twice and tied in a knot with two ends."""
    s, T = p.s, F.frame(p, 'spine')
    n = many(26)
    ang = np.arange(n) * TAU / n
    pts, out = F.round_waist(p, trunk, y, ang, 0.0240)
    pts = pts + T[:3, 1] / np.linalg.norm(T[:3, 1]) * (0.004 * s * np.sin(2 * ang + 1.0))[:, None]
    ramp, cloth = CLOTH[kind], kind != 'leather'
    high, ahead = unit(T[:3, 1]), unit(T[:3, 2])
    at = lambda *q: through(T, [q])[0]                                                                              # noqa: E731
    z = float(np.linalg.norm(pts[0] - at(0, y, 0))) / s
    if cloth:
        prof = [(-0.027, 0.000), (-0.023, 0.0060), (-0.006, 0.0075), (0.000, 0.0025), (0.005, 0.0080), (0.021, 0.0065), (0.025, 0.000)]
        G = np.array([pts + high * (v + 0.004 * math.sin(3 * i) * np.sin(3 * ang + i)[:, None]) * s + out * (o * (1 + 0.35 * np.sin(5 * ang + 2.1 * i)))[:, None] * s for i, (v, o) in enumerate(prof)])
        K = np.array([[0.05], [0.7], [0.95], [0.10], [0.9], [0.95], [0.3]]) + 0.16 * np.sin(np.array([7 * ang + 1.3 * i for i in range(len(prof))]))
        p.hang('spine', mat(kind), grid(G, np.clip(K, 0, 1), ramp, wrap=True, away=np.repeat(G.mean(axis=1), n, axis=0)))
        if not knot:
            return
        p.hang('spine', mat(kind), bar([at(-0.018, y + 0.006, z + 0.004), at(-0.002, y + 0.008, z + 0.016), at(0.016, y - 0.002, z + 0.017), at(0.028, y - 0.006, z + 0.005)], np.array([0.012, 0.019, 0.018, 0.012]) * s, 8, [0.5, 0.95, 0.85, 0.4], ramp, 'weave'))
        ends = [((0.004, y - 0.004, z + 0.010), (-0.024, y - 0.055, z + 0.030), (-0.032, y - 0.170, z + 0.046)), ((0.012, y - 0.004, z + 0.010), (0.036, y - 0.048, z + 0.030), (0.046, y - 0.135, z + 0.044))]
        for i, q in enumerate(ends if not F.seated(p) else [((0.0, y, z + 0.010), (-0.030, y - 0.016, z + 0.030), (-0.048, y - 0.026, z + 0.060))]):
            line = np.array([at(*v) for v in curve(q, 3)])
            across = unit(np.cross(high, ahead))
            G = np.array([line + across * (x * w_ * s) + ahead * (0.0045 * s * (-1) ** j) for j, (x, w_) in enumerate((x, np.linspace(0.010, 0.021, len(line))[:, None]) for x in (-1, -0.5, 0, 0.5, 1))]).swapaxes(0, 1)
            K = np.array([[0.35, 0.8, 0.45, 0.9, 0.5]] * len(line))
            p.hang('spine', mat(kind), grid(G, K, ramp, thick=0.003 * s, inner=len(line) - 1, away=line.mean(axis=0) - ahead, bands=[(len(line) - 2, len(line) - 1, 2.0)]))
        return
    prof = [(-r, 0.000), (-r + 0.0010, 0.0046), (-r + 0.0045, 0.0050), (r - 0.0045, 0.0050), (r - 0.0010, 0.0046), (r, 0.000)]
    G = np.array([pts + high * v * s + out * o * s for v, o in prof])
    K = np.array([[0.05], [0.95], [0.55], [0.55], [1.0], [0.3]]) + 0.13 * np.sin(np.array([4 * ang + 1.0] * 6))
    p.hang('spine', mat(kind), grid(G, np.clip(K, 0, 1.2), ramp, 'hide', wrap=True, away=np.repeat(G.mean(axis=1), n, axis=0)))
    if not knot:
        return
    z += 0.007
    loop = [at(0.024 * math.cos(a) * (1.12 if abs(math.sin(a)) < 0.6 else 1.0), y + 0.0265 * math.sin(a), z + 0.002) for a in np.linspace(0, TAU, 15)]
    p.hang('spine', 'stone-bronze', bar(loop, 0.0040 * s, 5, 1.3 + 0.3 * np.sin(np.arange(15)), F.BRONZE, 'metal'))
    p.hang('spine', 'stone-bronze', bar([at(-0.026, y, z + 0.004), at(0.0, y, z + 0.0075), at(0.028, y + 0.001, z + 0.0065)], [0.0032 * s, 0.0026 * s, 0.0018 * s], 5, 1.6, F.BRONZE, 'metal'))
    if F.seated(p):
        return
    line = np.array([at(*v) for v in curve([(0.024, y, z + 0.002), (0.046, y - 0.006, z + 0.012), (0.058, y - 0.055, z + 0.026), (0.054, y - 0.165, z + 0.044)], 3)])
    p.hang('spine', mat(kind), ribbon(line, [ahead] * len(line), [*[0.030 * s] * (len(line) - 1), 0.017 * s], 0.0040 * s, ramp, 'hide', np.interp(np.arange(len(line)), (0, 3, len(line) - 1), (0.9, 0.55, 0.85)), 0.15))
    p.hang('spine', 'stone-bronze', bar([line[-1] + high * 0.004 * s, line[-1] - high * 0.010 * s], [0.0095 * s, 0.0060 * s], 6, 1.3, F.BRONZE, 'metal', (ahead, 0.35)))
    for i in (3, 4, 5):
        q = line[min(i, len(line) - 2)] + ahead * 0.0043 * s
        p.hang('spine', 'stone-bronze', bar([q, q + ahead * 0.0012 * s], 0.0028 * s, 5, 0.9, F.BRONZE, 'metal'))


def apron(p, cloth, trunk, hem=0.50, tris=900):
    """Leather, from the breast to the knee: a bib and a skirt cut from one hide, hemmed with a thong, a pocket sewn on, straps crossed on the
    back and strings tied over them. The hem is worn pale, and sparks and hot metal have marked the front."""
    s, b = p.s, p.b
    ramp, seed = CLOTH[cloth], tkit.h(p.rig.name)
    T = F.frame(p, 'chest')
    full = robe(p, trunk, 0.10)
    over = lambda y: (0.0150 + 0.0110 * np.clip((1.40 - y) / 0.25, 0.25, 1) + 0.030 * np.exp(-((y - 1.09) / 0.040) ** 2)) * s      # clear of the folds under it      # noqa: E731

    def worn_(G):
        q = np.asarray(G).reshape(-1, 3).astype(F32)
        k = 0.66 + 0.40 * noise(q, 0.060, seed) + 0.18 * noise(q, 0.018, seed + 2)
        return np.clip(np.where(noise(q, 0.028, seed + 7) > 0.50, 0.02, k), 0, 1.15).reshape(np.asarray(G).shape[:2])
    G = []
    n = many(12)
    for y, half in ((1.360, 0.074), (1.352, 0.079), (1.340, 0.082), (1.29, 0.092), (1.23, 0.104), (1.17, 0.121), (1.12, 0.136), (1.085, 0.146), (1.050, 0.152)):
        x = np.linspace(-1, 1, n)
        mid = through(T, np.stack([x * half * b, 0 * x + y - 0.010 * (1 - x ** 2) * (y > 1.33), 0 * x - 0.02], 1))
        way = np.broadcast_to(unit(T[:3, 2]), mid.shape)
        G.append(mid + way * (inward(full, mid, way, 0.4 * s) + over(y) + (0.012 * np.abs(x) ** 2 * (y < 1.2) + 0.0045 * np.sin(x * 5.5 + y * 21 + seed) * (y < 1.34)) * s)[:, None])
    G, K = np.array(G), worn_(G)
    wear(p, 'chest', mat(cloth), grid(G, K, ramp, 'hide', thick=0.0050 * s, inner=len(G) - 1, away=T[:3, 3] + T[:3, 1] * 1.2, bands=((0, 1, 1.5),)), 'bib')
    ahead = unit(T[:3, 2])
    for line, inside in ((G[2, 1:-1], G[4, 1:-1].mean(axis=0)), (G[2:7, 0] * 0.88 + G[2:7, 1] * 0.12, G[4, n // 2]), (G[2:7, -1] * 0.88 + G[2:7, -2] * 0.12, G[4, n // 2])):
        stitches(p, 'chest', line, inside, ahead, 0.013, 0.0075)
    base = F.fall(p, 1.05, hem, 1.0)[1]
    G, wide, m = [], 1.12, many(22)
    ts = (0.0, 0.08, 0.18, 0.32, 0.50, 0.68, 0.84, 0.965, 0.975, 1.0)
    for t in ts:
        a = np.linspace(-1, 1, m) * wide * (1.0 - 0.10 * t)
        way = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
        mid = np.stack([0 * a, (1.062 + (hem - 1.050) * t + (0.045 * np.clip(np.abs(a) - 0.85, 0, 1) + 0.010 * np.sin(3.1 * a + seed) * (t > 0.9)) * t) * s, 0 * a], 1)
        r = inward(base, mid, way, 0.62 * s * b) + (0.026 * (0.13 + 0.92 * t ** 0.8) * 1.10 + 0.014 + 0.014 * (1 - t) ** 2 + 0.013 * t ** 0.7 * np.sin(a * 7.5 + seed + 0.8 * t) + 0.005 * np.sin(a * 17 + 3 * t) * t) * s
        G.append(mid + way * r[:, None])
    G, K = np.array(G), worn_(G)
    a = np.linspace(-1, 1, m)
    K = np.clip(K + 0.10 * np.sin(np.linspace(-1, 1, m) * wide * 7.5 + seed) - 0.45 * np.array(ts)[:, None] * np.exp(-((a - 0.25) / 0.30) ** 2) * (noise(G.reshape(-1, 3).astype(F32), 0.05, seed + 5).reshape(K.shape) > 0.1), 0, 1.15)      # scorched where the work is held
    wear(p, 'pelvis', mat(cloth), grid(G, K, ramp, 'hide', thick=0.0050 * s, inner=3, away=(0, 0.8 * s, 0), bands=((len(ts) - 2, len(ts) - 1, 1.5),)), 'apron')
    hide(p, ('top', 'skirt'), [p.laid['bib'][1], p.laid['apron'][1]], proud=0.016)
    off = lambda q: unit(q * [1, 0, 1])                                                                             # noqa: E731
    stitches(p, 'pelvis', G[7, 1:-1], np.array([0, 0.2, 0]), np.array([0, 0, 1.0]), 0.020, 0.0085)
    # the pocket, and what is kept in it
    j0 = m // 2 - 3
    patch_ = np.array([[G[i, j] + off(G[i, j]) * (0.0085 if 0 < k < 3 and j0 < j < j0 + 6 else 0.0012) * s + np.array([0, 0.004 * s * (k == 0), 0]) for j in range(j0, j0 + 7)] for k, i in enumerate((2, 2, 3, 4))])
    p.hang('pelvis', mat(cloth), grid(patch_, np.clip(0.50 + 0.3 * tone(patch_, 9), 0, 1), ramp, 'hide', away=(0, 0.8 * s, 0), bands=((0, 1, 1.5),)))
    q = patch_[1:]
    stitches(p, 'pelvis', np.concatenate([q[:, 0], q[-1, 1:], q[::-1, -1]]), q[1, 3], off(q[1, 3]), 0.012, 0.006)
    for j, iron, up, lean in ((1, True, 0.060, 0.010), (3, False, 0.085, -0.006), (4, True, 0.045, 0.004)):
        q = G[2, j0 + j] + off(G[2, j0 + j]) * 0.004 * s
        p.hang('pelvis', 'stone-iron' if iron else 'stone-timber', bar([q - [0, 0.02 * s, 0], q + [lean * s, up * 0.5 * s, 0.003 * s], q + [lean * 1.6 * s, up * s, 0.004 * s]], np.array([0.0048, 0.0052, 0.0058 if iron else 0.0080]) * s, 6, 0.7, P_.IRON if iron else P_.WOOD, 'metal' if iron else 'wood'))
    # over the shoulders and crossed behind, then the strings round the waist, tied in a bow
    for sg, up in ((-1, 0.0), (1, 0.0045)):
        line = np.array(curve([(sg * 0.066 * b, 1.338, 0.13), (sg * 0.078 * b, 1.42, 0.085), (sg * 0.086 * b, 1.485, 0.0), (sg * 0.070 * b, 1.41, -0.095), (0.0, 1.24, -0.130), (-sg * 0.105 * b, 1.036, -0.105)], many(4)))
        q, out = onto(full, through(T, line), 0.0)
        p.hang('chest', mat(cloth), ribbon(q + out * (over(line[:, 1]) + (up - 0.002) * s)[:, None], out, 0.029 * s, 0.0045 * s, ramp, 'hide', 0.62 + 0.2 * np.sin(np.arange(len(q)) * 1.3), 0.15))
        q0 = q[1] + out[1] * (over(line[1:2, 1])[0] + (up + 0.004) * s)
        p.hang('chest', 'stone-bronze', bar([q0, q0 + out[1] * 0.0030 * s], [0.0085 * s, 0.0060 * s], 8, 1.3, F.BRONZE, 'metal'))      # the stud it is fastened by
    q, out = F.round_waist(p, trunk, 1.052, np.linspace(wide * 0.94, TAU - wide * 0.94, many(15)), 0.050)
    p.hang('spine', mat(cloth), ribbon(q, out, 0.020 * s, 0.004 * s, ramp, 'hide', 0.7, 0.2))
    T = F.frame(p, 'spine')
    c = len(q) // 2
    side, high, back = unit(T[:3, 0]), unit(T[:3, 1]), unit(out[c])
    for sg in (-1, 1):
        for line in ([(0, 0, 0.004), (sg * 0.035, 0.022, 0.016), (sg * 0.066, 0.004, 0.020), (sg * 0.036, -0.014, 0.014), (0, 0, 0.006)], [(0, 0, 0.004), (sg * 0.020, -0.045, 0.018), (sg * 0.034, -0.125, 0.026)]):
            pts = np.array([q[c] + (side * x + high * y + back * (z + 0.006)) * s for x, y, z in curve(line, 2)])
            p.hang('spine', mat(cloth), ribbon(pts, [back + high * 0.3] * len(pts), 0.013 * s, 0.003 * s, ramp, 'hide', 0.75, 0.2))


def cloak(p, cloth, hem=0.36, tris=2600, hood=True):
    """Heavy wool, pinned at the throat: over the shoulders, back behind the arms and down in flutes that open as they fall."""
    s, b, rr, w = p.s, p.b, dice(p, 'cloak'), worn(p)
    T = F.frame(p, 'chest')
    ramp = CLOTH[cloth]

    def d(P):
        t = np.clip((1.40 - P[:, 1] / s) / (1.40 - hem), 0, 1)
        ax, az = (0.196 * b + 0.085 * t) * s, (0.128 * b + 0.125 * t) * s
        return (np.sqrt((P[:, 0] / ax) ** 2 + ((P[:, 2] + 0.02 * s) / az) ** 2) - 1) * np.minimum(ax, az) * 0.85
    m = 0.55 * s
    cone = Field(d, [-m, 0, -m], [m, 1.6 * s, m])
    al, el, ar, er = [p.at(n) for n in ('upperarm.L', 'forearm.L', 'upperarm.R', 'forearm.R')]
    base = blend(0.07 * s, cone, path([al, al + (el - al) * 0.3], [0.080 * s, 0.066 * s]), path([ar, ar + (er - ar) * 0.42], [0.088 * s, 0.074 * s]))
    if getattr(p, 'paw', False) and (p.rig.name.startswith('guard') or any(q[0] in ('tail', 'tail2') for q in p.rig.parts)):      # it lies over the tail's root (the guard's is put on last)
        j1, j2 = [through(turns(p.rig, p.pose)[n], [p.rig.bones[n][1]])[0] for n in ('tail', 'tail2')]
        base = blend(0.16 * s, base, path([j1, j2, j2 + np.array([0.02, -0.20, -0.14]) * s, j2 + np.array([0.06, -0.40, -0.18]) * s], np.array([0.060, 0.090, 0.128, 0.140]) * s))
    over = robe(p, P_.body(p, 0.0), 0.24, (1.25, 1.25)).fat(0.016 * s)
    if getattr(p, 'paw', False):
        over = blend(0.04 * s, over, p.u('neck', path([(0, 1.44, -0.012), (0, 1.56, 0.0)], 0.074)))
    n = many(11)
    fine = np.linspace(-2.2, 2.2, 3001)
    c = n * fine / 4.4 + 0.20 * np.sin(1.7 * fine + 0.8) + 0.12 * np.sin(3.1 * fine + 2.0)
    k = np.arange(int((c[-1] - c[0]) * 4) + 1) / 4.0
    u = np.interp(c[0] + k, c, fine) / 2.2                                # -1 the right edge, 1 the left
    u = u / np.abs(u).max()
    wave = np.array([1.0, 0.40, -1.0, 0.40])[np.arange(len(k)) % 4]
    big = rr.uniform(0.6, 1.25, len(k) // 4 + 1)[np.arange(len(k)) // 4]
    G, K = [], []
    for q, reach in ((0.0, 2.78), (0.22, 2.66), (0.48, 2.42), (0.74, 2.02), (1.0, 1.68)):      # round the neck and over the shoulders: its edges run from the throat along the top of them, and down behind the arms
        a = u * reach
        rear = np.maximum(np.cos(a), 0)
        fore = np.maximum(-np.cos(a), 0)
        ring = np.stack([np.sin(a) * (0.094 + (0.188 * b - 0.094) * q), 1.478 - (0.040 + 0.085 * rear) * q ** 1.6 - 0.074 * fore ** 5, -np.cos(a) * (0.092 + (0.125 * b - 0.092) * q) - 0.008], 1)
        P, out = onto(over, through(T, ring), (0.050 if p.rig.name.startswith('guard') else 0.010) * s)      # over his plates, which are put on after it
        h = 0.0075 * max(q, 0) * wave * big * ease(1.0, 0.80, np.abs(u)) + 0.004 * math.sin(q * 14) * fore
        if not G:                                                         # turned under round the neck
            G.append(P - out * 0.009 * s - np.array([0, 0.004 * s, 0]))
            K.append(0 * a + 0.10)
        G.append(P + out * (h * s)[:, None])
        K.append(np.clip(0.58 + 0.30 * wave * max(q, 0.15) + tone(P, 7), 0, 1))
    for y in (1.26, 1.16, 1.03, 0.88, 0.72, 0.56, hem + 0.080, hem + 0.024, hem) if P_.RICH > 0.6 else (1.26, 1.16, 0.98, 0.74, hem + 0.14, hem + 0.024, hem):
        t = (1.40 - y) / (1.40 - hem)
        a = u * np.interp(y, [hem, 0.7, 1.02, 1.16, 1.26], [1.50, 1.36, 1.24, 1.32, 1.56]) + 0.10 * t * t + 0.05 * t * np.sin(4 * u + 0.6)
        way = np.stack([np.sin(a), 0 * a, -np.cos(a)], 1)
        mid = np.stack([0 * a, (y + (0.020 * np.sin(3.3 * u + 0.4) + 0.030 * u ** 2) * t ** 3) * s, 0 * a], 1)
        deep = (0.009 + 0.029 * t ** 0.9) * big
        r, r0 = inward(base, mid, way, 0.85 * s), inward(cone, mid, way, 0.85 * s)
        slack = 1.0 - 0.85 * np.clip((r - r0) / (0.05 * s), 0, 1)           # tight where the tail is under it
        h = deep * np.where(wave < 0, 1.15 * wave * slack, wave * (0.5 + 0.5 * slack))
        r = r + (0.010 + h + 0.022 * max(0.0, t - 0.86) / 0.14) * s
        P = mid + way * r[:, None] + np.array([0.030, 0, -0.045]) * s * t ** 2.6
        G.append(P)
        soil = w['soil'] * ease(0.75, 1.0, t) * (0.2 + 0.5 * np.clip(noise(P.astype(F32), 0.06, 11) + 0.2, 0, 1))
        K.append(np.clip(0.58 + 0.38 * wave * (0.35 + 0.65 * t) + tone(P, 7) - soil, 0, 1))
    wear(p, 'chest', mat(cloth), grid(G, K, ramp, thick=0.0070 * s, inner=1, bands=hem_(len(G), w['edge']) if w['edge'] == 2.0 else ()), 'cloak')
    hide(p, ('skirt',), [p.laid['cloak'][1]], 0.20)
    hide(p, ('top',), [p.laid['cloak'][1]], 0.07, 0.030)
    G, K = np.array(G), np.array(K)
    c = max(6, len(k) // 4)
    for part in (slice(0, c), slice(-c, None)):                           # its inside, as far round as it is seen from before
        q = G[5:, part]
        p.hang('chest', mat(cloth), grid(q - unit(slope(over, G[5:, part].reshape(-1, 3), 0.02).reshape(q.shape) * [1, 0, 1]) * 0.006 * s, np.clip(K[5:, part] - 0.35, 0, 1), ramp, away=(q + (q - q.mean(axis=1, keepdims=True) * [0, 1, 0]) * [3.0, 0, 3.0]).reshape(-1, 3)))
    for col in (0, -1):                                                   # its edges are hemmed: a round lip down each
        p.hang('chest', mat(cloth), bar(G[1:, col], 0.0052 * s, 4, 0.75, ramp, 'weave'))
    if hood:                                                              # thrown back: a cowl round the nape
        fold = lambda P: np.sin(P[:, 1] * 120 / s - 90 * np.abs(P[:, 0]) / s)                                         # noqa: E731
        cowl = blend(0.03 * s, p.u('chest', path(curve([(-0.112, 1.462, 0.040), (-0.098, 1.492, -0.055), (0, 1.478, -0.128), (0.098, 1.492, -0.055), (0.112, 1.462, 0.040)], 5), along([0.012, 0.026, 0.033, 0.026, 0.012], 21))), p.u('chest', both(path(curve([(0.088, 1.470, -0.085), (0.060, 1.385, -0.140), (0, 1.300, -0.172)], 5), along([0.030, 0.034, 0.026], 11)))))
        p.hang('chest', mat(cloth), mould(cowl.shifted(lambda P: -0.0035 * s * fold(P)), 0.0075 * s, share(330), ramp, 'weave', lambda P: np.clip(0.62 + 0.45 * fold(P), 0, 1)))
    left, right = G[1][-1], G[1][0]
    middle = (left + right) / 2
    ahead = unit(T[:3, 2] + 0.35 * T[:3, 1])
    q = middle + ahead * 0.012 * s
    if float(np.linalg.norm(left - right)) > 0.09 * s:                    # too far apart for a pin: a chain between two studs
        line = np.array(curve([right, middle + ahead * 0.030 * s - np.array([0, 0.030, 0]) * s, left], 6))
        p.hang('chest', 'stone-gold', bar(line, 0.0042 * s, 5, 0.75 + 0.25 * np.cos(np.arange(len(line)) * math.pi), P_.GOLD, 'metal'))
        ends = [(left, 0.024), (right, 0.024)]
    else:
        ends = [(q, 0.030)]
    for q, size in ends:                                                  # a disc brooch: a rim, a hollow, a boss
        p.hang('chest', 'stone-gold', bar([q - ahead * 0.004 * s, q + ahead * 0.005 * s, q + ahead * 0.0075 * s, q + ahead * 0.0045 * s, q + ahead * 0.0055 * s, q + ahead * 0.012 * s], np.array([1.0, 1.0, 0.84, 0.70, 0.42, 0.22]) * size * s, max(14, many(16)), [0.4, 0.8, 1.0, 0.2, 0.7, 1.0], P_.GOLD, 'metal'))


def hem_(rows, place):
    return [(rows - 2, rows - 1, place)]


# -- what is worn on the head, and armour: made in the head's own frame (M: a district's about_head())

STRAWS = [('#6e4f22', '#4e3f3a'), ('#c69f55', '#8a7a62'), ('#e6cc8a', '#ac9c80')]


def sphere_way(phi, az):
    return np.stack([np.sin(az) * np.cos(phi), np.sin(phi), np.cos(az) * np.cos(phi)], -1)


def veil(p, cloth, M):
    """A mantle drawn up over the hair: from the parting back over the crown and down round the face to the shoulders, in soft folds that hang
    from the crown, its edge hemmed and turned under."""
    rr, w = dice(p, 'veil'), worn(p)
    solid = blend(0.05, ell((0, 0.112, -0.018), (0.099, 0.106, 0.116)), ell((0, 0.030, -0.030), (0.098, 0.115, 0.096)), ell((0, -0.105, -0.035), (0.128, 0.060, 0.100)))
    n = many(11)
    k = np.arange(n * 4 + 1)
    u = np.linspace(-1, 1, len(k)) + 0.012 * np.sin(k * 1.3) * (np.abs(np.linspace(-1, 1, len(k))) < 0.95)
    wave, big = np.array([1.0, 0.4, -1.0, 0.4])[k % 4], np.append(rr.uniform(0.5, 1.25, n), 1.0)[k // 4]
    v = np.abs(u)
    start = np.stack([0 * u, np.cos(np.radians(-82 + 124 * v)), np.sin(np.radians(-82 + 124 * v))], 1)
    az = np.sign(u + 1e-9) * np.radians(180 - 110 * v)
    G, K = [], []
    rows = [(q, 0.075, 0.0) for q in (0.0, 0.10, 0.24, 0.42, 0.62, 0.82, 1.0)] + [(1.0, y, d) for y, d in ((0.030, 0.08), (-0.015, 0.20), (-0.060, 0.36), (-0.100, 0.46), (-0.112, 0.48), (-0.124, 0.48))]
    for i, (q, y, shut) in enumerate(rows):
        a = az + np.sign(u + 1e-9) * shut * v ** 3
        way = unit(start * math.cos(q * math.pi / 2) + sphere_way(0 * a, a) * math.sin(q * math.pi / 2))
        mid = np.broadcast_to(np.array([0, y, -0.018]), way.shape)
        grow = 0.10 + 0.90 * ease(0.1, 1.0, i / (len(rows) - 1))
        h = 0.0105 * wave * big * grow * (0.35 + 0.65 * ease(1.0, 0.85, v))
        P = mid + way * (inward(solid, mid, way, 0.24) + 0.004 + h + 0.003 * math.sin(i * 2.4) * (1 - v))[:, None]
        G.append(P)
        K.append(np.clip(0.60 + 30 * h + tone(P, 7, 0.05), 0, 1))
    skull = blend(0.03, ell((0, 0.119, -0.016), (0.081, 0.084, 0.100)), ell((0, 0.075, -0.045), (0.072, 0.065, 0.066)))
    for sg in (-1, 1):                                                    # the hair under it, parted and drawn back over the ears
        for i in range(0, 5, 1 if P_.RICH > 0.6 else 2):
            line = [(sg * 0.004, 0.182 + 0.012 * i, 0.082 - 0.018 * i), (sg * (0.040 + 0.002 * i), 0.158 + 0.012 * i, 0.080 - 0.019 * i), (sg * 0.072, 0.112 + 0.006 * i, 0.048 - 0.016 * i), (sg * 0.080, 0.072 + 0.002 * i, 0.004 - 0.014 * i)]
            q, out = onto(skull, curve(line, 2), 0.0015)
            p.rig.add('head', 'stone-hair', bar(q, np.linspace(0.0085, 0.0105, len(q)) * (1 if P_.RICH > 0.6 else 1.7), 5, 0.45 + 0.30 * np.sin(np.arange(len(q)) * 1.7 + i), heads.HAIRS['brown'], 'hair').xf(M))
    G = np.array(G)
    p.rig.add('head', mat(cloth), grid(G, K, CLOTH[cloth], thick=0.0035, inner=1, away=(0, 0.02, -0.03), bands=hem_(len(G), w['edge'])).xf(M))
    for col in (0, -1):
        edge = G[:, col]
        p.rig.add('head', mat(cloth), bar(edge, 0.0042, 5, w['edge'], CLOTH[cloth], 'weave').xf(M))
        under = edge * np.array([0.86, 1.0, 1.0]) + np.array([0, -0.006, -0.040])
        p.rig.add('head', mat(cloth), grid([edge, under], np.array([[0.35], [0.05]]) + np.zeros((2, len(edge))), CLOTH[cloth], away=(0, 0.03, -0.2)).xf(M))


def straw(p, M, crown=0.074, brim=0.205, wide=(0.094, 0.104), band='red', dip=0.10):
    """A plaited hat: one long braid of straw sewn round and round, a cloth band, a brim that has been rained on and has lost its line."""
    rr = dice(p, 'hat')
    n = many(30)
    th = np.arange(n) * TAU / n
    ax, az = wide
    prof = [(0.0, crown), (0.30, crown * 0.99), (0.58, crown * 0.93), (0.80, crown * 0.78), (0.94, crown * 0.52), (1.0, crown * 0.22), (1.02, 0.004)]
    rings = [(ax * r, az * r, y) for r, y in prof] + [(ax + (brim - ax) * t, az + (brim + 0.008 - az) * t, -0.010 * t) for t in (0.10, 0.28, 0.46, 0.64, 0.82, 0.97, 1.0)] + [(brim - 0.004, brim + 0.004, -0.0165), (ax + (brim - ax) * 0.4, az + (brim - az) * 0.4, -0.012), (ax * 0.96, az * 0.96, -0.004)]
    G, K = [], []
    seed = rr.uniform(0, 9)
    for i, (x, z, y) in enumerate(rings):
        out = np.clip((x - ax) / (brim - ax), 0, 1)
        sag = -dip * out ** 1.4 * (0.30 + 0.35 * np.cos(2 * th + seed) + 0.25 * np.sin(3 * th + 2 * seed)) * 0.55
        x, z = [v * (1 + 0.012 * out * np.sin(7 * th + seed + i)) for v in (x, z)]
        G.append(np.stack([np.sin(th) * x, y + sag + 0.0024 * (-1) ** i, np.cos(th) * z], 1))
        K.append(np.clip((0.45 if i % 2 else 1.35) + 0.22 * np.sin(5 * th + i * 1.7) * (0.4 + out) + 0.30 * noise(G[-1].astype(F32), 0.03, 4) - (0.55 if i > 13 else 0) + 0.25 * ease(0.8, 1.0, out), 0, 2))
    p.rig.add('head', 'stone-thatch', grid(G, K, STRAWS, 'weave', wrap=True, away=np.repeat([[0, -0.02 if i < 12 else 0.05 if i > 13 else -0.05, 0] for i in range(len(rings))], n, axis=0)).xf(M))
    if band:
        pts = np.stack([np.sin(th) * (ax + 0.0015), 0 * th + 0.018, np.cos(th) * (az + 0.0015)], 1)
        out = np.stack([np.sin(th), 0.12 + 0 * th, np.cos(th)], 1)
        p.rig.add('head', 'stone-cloth-red', ribbon(pts, out, 0.021, 0.0028, CLOTH[band], 'weave', 0.7 + 0.25 * np.sin(np.append(th, 0) * 4), 0.2, loop=True).xf(M))
    for a in rr.uniform(0, TAU, 7):                                       # ends of straw that have come loose
        q = np.array([math.sin(a) * brim * 0.98, np.interp(a, th, G[13][:, 1]), math.cos(a) * brim])
        o = unit([math.sin(a + rr.uniform(-0.8, 0.8)), rr.uniform(-0.3, 0.4), math.cos(a)])
        p.rig.add('head', 'stone-thatch', bar([q, q + o * rr.uniform(0.012, 0.030)], [0.0014, 0.0007], 3, 1.6, STRAWS, 'plain').xf(M))


def casque(p, M, metal, plume='red', horned=False):
    """A legionary's helmet: a bowl beaten out of iron, a bronze brow band with its rivets, a ribbed guard over the nape, cheek pieces on
    hinges, and a crest of dyed horsehair in its box."""
    n = many(26)
    th = np.arange(n) * TAU / n - math.pi
    c, R = np.array([0, 0.122, -0.012]), np.array([0.0965, 0.0985, 0.1135])
    fore = np.cos(th)
    low = np.where(fore > 0, np.radians(-1 + 0 * th), np.radians(-1 - 34 * ease(0.0, -0.8, fore)))      # how far down it comes: over the brow, and lower behind
    G, K = [], []
    for q in (1.0, 0.86, 0.68, 0.48, 0.30, 0.14, 0.0):
        phi = low + (math.pi / 2 - low) * q
        G.append(c + sphere_way(phi, th) * R)
        K.append(1.15 + 0.45 * noise(np.asarray(G[-1], dtype=F32), 0.035, 3) + 0.12 * np.sin(9 * th + 9 * q) - 0.35 * (q == 0))
    G = np.array(G)
    p.rig.add('head', 'stone-iron', grid(G, np.clip(K, 0, 2), metal, 'metal', wrap=True, away=c).xf(M))
    rim = G[-1]
    out = unit((rim - c) * [1, 0, 1])
    p.rig.add('head', 'stone-bronze', ribbon(rim + out * 0.0008 + [0, 0.007, 0], out, 0.0190, 0.0038, F.BRONZE, 'metal', 1.2 + 0.3 * np.sin(np.append(th, th[:1]) * 5), 0.5, loop=True).xf(M))
    for a in np.linspace(-1.2, 1.2, 7):
        q = c + sphere_way(np.array(math.radians(3)), np.array(a)) * (R + 0.0042)
        o = unit((q - c) * [1, 0, 1])
        p.rig.add('head', 'stone-bronze', bar([q, q + o * 0.0022], [0.0036, 0.0024], 6, 1.8, F.BRONZE, 'metal').xf(M))
    a = np.linspace(math.pi * 0.60, math.pi * 1.40, many(15))             # the guard over the nape, in steps
    edge = c + sphere_way(np.interp(np.cos(a), np.cos(th)[:n // 2 + 1], low[:n // 2 + 1]), a) * R
    o = unit((edge - c) * [1, 0, 1])
    G = [edge + o * r + [0, y, 0] for r, y in ((0.0, 0.004), (0.010, -0.006), (0.013, -0.004), (0.026, -0.015), (0.029, -0.013), (0.046, -0.026), (0.050, -0.0275))]
    K = np.array([[0.6], [0.4], [1.6], [0.7], [1.7], [0.9], [1.9]]) + 0.15 * np.sin(a * 9)
    p.rig.add('head', 'stone-iron', grid(G, np.clip(K, 0, 2), metal, 'metal', thick=0.003, inner=6, away=(0, -0.2, 0)).xf(M))
    if not horned:
        for sg in (-1, 1):                                                # cheek pieces, cut away for the mouth and the eye
            face = ell((0, 0.055, 0.0), (0.0830, 0.105, 0.098))
            G, K = [], []
            for y, z0, z1 in ((0.112, -0.030, 0.034), (0.092, -0.030, 0.034), (0.070, -0.030, 0.046), (0.048, -0.024, 0.060), (0.026, -0.014, 0.052), (0.006, 0.004, 0.056), (-0.012, 0.022, 0.054)):
                z = np.linspace(z0, z1, 6)
                mid = np.stack([0 * z, 0 * z + y, z], 1)
                way = np.broadcast_to(unit([sg, 0.0, 0.10]), mid.shape)
                P = mid + way * (inward(face, mid, way, 0.12) + 0.0050 + 0.0030 * np.sin(np.linspace(0, math.pi, 6)))[:, None]
                G.append(P)
                K.append(np.array([1.8, 0.9, 1.3, 1.2, 0.9, 1.8]))
            p.rig.add('head', 'stone-iron', grid(G, np.array(K), metal, 'metal', thick=0.0025, inner=6, away=(0, 0.05, 0)).xf(M))
            q = np.array(G[2][3])
            p.rig.add('head', 'stone-bronze', bar([q, q + np.array([sg * 0.004, 0, 0]), q + np.array([sg * 0.0055, 0, 0])], [0.0095, 0.0080, 0.0030], 9, [0.8, 1.6, 1.9], F.BRONZE, 'metal').xf(M))
            q = np.array(G[0][2]) + [sg * 0.002, 0.002, 0]
            p.rig.add('head', 'stone-bronze', bar([q - [0, 0, 0.012], q + [0, 0, 0.012]], 0.0032, 6, 1.4, F.BRONZE, 'metal').xf(M))      # its hinge
        ties = np.array(curve([(-0.040, -0.016, 0.052), (-0.016, -0.034, 0.056), (0.0, -0.036, 0.058), (0.016, -0.034, 0.056), (0.040, -0.016, 0.052)], 2))
        p.rig.add('head', 'stone-cloth-brown', bar(ties, 0.0024, 4, 0.5, CLOTH['leather'], 'hide').xf(M))
    if plume:
        m = many(44, 2)
        t = np.linspace(math.radians(16), math.radians(202), m)         # from over the brow to the nape
        o = np.stack([0 * t, np.sin(t), np.cos(t)], 1)
        base = c + o * (R + 0.002)
        rr = dice(p, 'crest')
        far = (0.046 + 0.018 * np.sin(t * 0.9)) * rr.uniform(0.88, 1.06, m) - 0.007 * (np.arange(m) % 2)
        lean = np.stack([0 * t, -0.012 * np.cos(t), -0.020 + 0 * t], 1)
        side = np.array([1.0, 0, 0])
        G = [base - side * 0.0105, base - side * 0.0140 + o * 0.016, base - side * 0.0130 + o * (far * 0.62)[:, None] + lean * 0.4, base + o * far[:, None] + lean, base + side * 0.0130 + o * (far * 0.62)[:, None] + lean * 0.4, base + side * 0.0140 + o * 0.016, base + side * 0.0105]
        K = np.array([[0.0], [0.25], [0.55], [1.0], [0.55], [0.25], [0.0]]) + 0.22 * (-1.0) ** np.arange(m) + rr.uniform(-0.1, 0.1, m)
        p.rig.add('head', 'stone-cloth-' + plume, grid(G, np.clip(K, 0, 1), CLOTH[plume][:2], 'longfur', away=np.repeat([base], 7, axis=0).reshape(-1, 3)).xf(M))
        for sg in (-1, 1):
            p.rig.add('head', 'stone-bronze', ribbon(base + side * sg * 0.0120 + o * 0.004, [side * sg] * m, 0.0110, 0.0022, F.BRONZE, 'metal', 1.3, 0.6).xf(M))


def plates(p, trunk, metal):
    """The segmented cuirass: hoops of iron strapped to leather, each lapped by the one above and turned at its edge; three broad strips over each
    shoulder and two about the arm; bronze buckles down the front; the leathers under the belt."""
    s, b = p.s, p.b
    rr = dice(p, 'plates')
    solid = robe(p, trunk, 0.10)
    n = many(24)
    a = np.arange(n) * TAU / n
    way0 = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    hoops, all_ = 7, []
    for k in range(hoops):
        low = 1.020 + 0.0530 * k
        G, K = [], []
        roomy = 0.020 + 0.022 * float(ease(1.15, 1.04, low))
        for y, o, tint in ((low + 0.001, 0.0120, 0.25), (low, 0.0150, 1.9), (low + 0.005, 0.0150, 1.7), (low + 0.007, 0.0132, 0.75), (low + 0.036, 0.0100, 1.25), (low + 0.064, 0.0040, 0.35)):
            put = frames(p, y)
            mid = put(np.stack([0 * a, 0 * a + y, 0 * a], 1))
            way = unit(put(np.stack([0 * a, 0 * a + y, 0 * a], 1) + way0) - mid)
            r = inward(solid, mid, way, 0.40 * s)
            for _ in range(2):
                r = 0.5 * r + 0.25 * (np.roll(r, 1) + np.roll(r, -1))
            G.append(mid + way * (r + (roomy + o) * s)[:, None])
            K.append(tint + 0.55 * noise(G[-1].astype(F32), 0.05, 3 + k) - 0.55 * (noise(G[-1].astype(F32), 0.035, 23 + k) > 0.45) + 0.12 * np.cos(4 * a))      # dulled, and here and there a spot of rust
        g = grid(G, np.clip(K, 0, 2), metal, 'metal', wrap=True, away=np.repeat(np.array(G).mean(axis=1), n, axis=0))
        p.hang('chest', 'stone-iron', g)
        all_.append(g)
        ahead = unit(F.frame(p, 'chest')[:3, 2])
        q = G[4][0]
        across = unit(np.cross([0, 1.0, 0], ahead))
        c = q + (ahead * 0.003 - np.array([0, 0.008, 0])) * s             # where the two halves are laced
        p.hang('chest', 'stone-bronze', bar([c - across * 0.024 * s, c - across * 0.012 * s, c + across * 0.012 * s, c + across * 0.024 * s], np.array([0.0052, 0.0030, 0.0030, 0.0052]) * s, 5, [1.6, 0.6, 0.6, 1.6], F.BRONZE, 'metal', (ahead, 0.6)))
    over = robe(p, trunk, 0.6, (1.25, 1.25))
    for side, sg in (('L', 1), ('R', -1)):
        for i, (x, w_, up) in enumerate(((0.092, 0.050, 0.044), (0.134, 0.050, 0.040), (0.174, 0.048, 0.034))):      # over the shoulder, from the breast to the blade
            line = np.array(curve([(sg * x * b, 1.345 + 0.008 * i, 0.112), (sg * (x + 0.004) * b, 1.425, 0.080), (sg * (x + 0.008) * b, 1.475 - 0.006 * i, 0.0), (sg * (x + 0.004) * b, 1.425, -0.085), (sg * x * b, 1.330, -0.120)], many(3)))
            q, out = onto(over, through(F.frame(p, 'chest'), line), up * s)
            p.hang('chest', 'stone-iron', ribbon(q, out, w_ * s, 0.0030 * s, metal, 'metal', 1.25 + 0.4 * np.sin(np.arange(len(q)) * 1.3 + i), 1.9))
            for j in (1,):
                p.hang('chest', 'stone-bronze', bar([q[j], q[j] + out[j] * 0.0052 * s], [0.0062 * s, 0.0040 * s], 6, 1.6, F.BRONZE, 'metal'))
        A = np.array([abs(p.j('upperarm.' + side)[0]), *p.j('upperarm.' + side)[1:]])
        t = np.linspace(-0.45, math.pi + 0.45, many(14))
        G, K = [], []
        for y, r_, k in ((0.062, 0.030, 0.9), (0.050, 0.058, 1.5), (0.020, 0.079, 0.8), (0.016, 0.081, 1.9), (0.014, 0.077, 0.2), (-0.020, 0.086, 1.1), (-0.024, 0.088, 1.9), (-0.026, 0.083, 0.2), (-0.064, 0.090, 1.1), (-0.068, 0.092, 1.9), (-0.069, 0.084, 0.1)):      # lames about the arm, one under the other
            G.append(np.stack([A[0] - 0.006 + np.sin(t) * r_, A[1] + y - 0.016 * np.abs(np.cos(t)), A[2] + np.cos(t) * r_ * 1.02], 1))
            K.append(k + 0.25 * np.sin(t * 4 + y * 60))
        p.rest('upperarm.' + side, 'stone-iron', grid(G, np.clip(K, 0, 2), metal, 'metal', away=(A[0], A[1] - 0.03, A[2])).xf(np.diag([1.0 if side == 'L' else -1.0, 1, 1, 1])))
    m = many(17)
    base = F.fall(p, 1.05, 0.70, 1.0)[1]
    for k in range(m):                                                    # the leathers under the belt, tipped with bronze
        t = TAU * (k + 0.5) / m
        way = np.array([[math.sin(t), 0, math.cos(t)]])
        rows = []
        for y, o in ((1.030, 0.030), (0.95, 0.034), (0.86, 0.040 + 0.006 * rr.uniform(-1, 1)), (0.775, 0.044 + 0.010 * rr.uniform(-1, 1))):
            mid = np.array([[0, y * s, 0]])
            rows.append((mid + way * (inward(base, mid, way, 0.6 * s) + o * s)[:, None])[0])
        p.hang('pelvis', 'stone-cloth-brown', ribbon(rows, [way[0]] * 4, [0.040 * s, 0.042 * s, 0.043 * s, 0.043 * s], 0.0045 * s, CLOTH['leather'], 'hide', [0.4, 0.85, 0.9, 0.7], 0.15))
        q = rows[-1] + way[0] * 0.005 * s + np.array([0, 0.010 * s, 0])
        p.hang('pelvis', 'stone-bronze', ribbon([q, q - np.array([0, 0.017 * s, 0])], [way[0]] * 2, 0.040 * s, 0.0025 * s, F.BRONZE, 'metal', 1.4, 0.8))
    hide(p, ('top', 'skirt'), all_[:-1])


def kerchief(p, cloth, M):
    """A square of cloth over the hair, folded across the brow and knotted at the nape, its corner hanging."""
    rr = dice(p, 'kerchief')
    solid = blend(0.03, ell((0, 0.124, -0.018), (0.092, 0.094, 0.108)), ell((0, 0.075, -0.075), (0.066, 0.062, 0.058)))
    n = many(9)
    k = np.arange(n * 4)
    th = k * TAU / (n * 4)
    wave, big = np.array([1.0, 0.4, -1.0, 0.4])[k % 4], rr.uniform(0.5, 1.3, n)[k // 4]
    low = np.radians(np.interp(np.cos(th), (-1, -0.2, 0.5, 1), (-58, -22, 14, 27)))      # from the nape over the ears to the brow
    c = np.array([0, 0.100, -0.020])
    G, K = [], []
    qs = (1.0, 0.85, 0.66, 0.46, 0.28, 0.135, 0.125, 0.06, 0.0, -0.012)
    for i, q in enumerate(qs):
        way = sphere_way(low + (math.radians(78) - low) * q, th) if q < 1 else np.tile([[0, 0.98, -0.2]], (len(th), 1))
        mid = np.broadcast_to(c, way.shape)
        h = 0.0042 * wave * big * (1 - max(q, 0)) * ease(0.6, -0.4, np.cos(th)) + (0.0035 if i > 5 else 0.0) - (0.004 if q < 0 else 0)
        G.append(mid + way * (inward(solid, mid, way, 0.2) + 0.002 + h)[:, None])
        K.append(np.clip(0.62 + 60 * h * (i < 6) + (0.2 if i in (7, 8) else 0) - 0.4 * (i in (5, 9)) + tone(G[-1], 7, 0.05), 0, 1))
    p.rig.add('head', mat(cloth), grid(G, K, CLOTH[cloth], wrap=True, away=c).xf(M))
    nape = np.array(G[-3][n * 2]) + [0, -0.004, -0.004]
    p.rig.add('head', mat(cloth), bar([nape + [-0.015, 0.004, 0], nape + [0, 0, -0.012], nape + [0.016, -0.003, -0.002]], [0.010, 0.0155, 0.010], 7, [0.4, 0.95, 0.5], CLOTH[cloth], 'weave').xf(M))
    for sg, long in ((1, 0.115), (-1, 0.085)):
        line = np.array(curve([nape + [0, -0.004, -0.006], nape + [sg * 0.020, -long * 0.5, -0.018], nape + [sg * 0.026, -long, -0.008]], 3))
        p.rig.add('head', mat(cloth), ribbon(line, [(0, 0.1, -1.0)] * len(line), np.linspace(0.012, 0.034, len(line)), 0.0030, CLOTH[cloth], 'weave', np.linspace(0.5, 0.95, len(line)), 0.2).xf(M))


def bag(p, side=-1):
    """A letter carrier's satchel: a strap over the shoulder with its buckle, a body with a bellows to it, a flap stitched round and shut with a strap."""
    s, b = p.s, p.b
    T = F.frame(p, 'spine')
    solid = robe(p, P_.body(p), 0.2)
    lift = 0.034 * s
    ramp = CLOTH['leather']
    loop = [(side * 0.120 * b, 1.470, 0.020), (side * 0.085 * b, 1.400, 0.120), (side * 0.01, 1.28, 0.150), (-side * 0.10 * b, 1.13, 0.135), (-side * 0.195 * b, 0.985, 0.060)]
    back = [(side * 0.120 * b, 1.470, 0.020), (side * 0.10, 1.40, -0.100), (-side * 0.02 * b, 1.24, -0.130), (-side * 0.12 * b, 1.10, -0.125), (-side * 0.195 * b, 0.985, -0.050)]
    for line in (loop, back):
        q, out = onto(solid, through(T, curve(line, many(4))), lift)
        ends = through(T, [(-side * (0.235 * b + 0.004), y, math.copysign(0.092, line[-1][2])) for y in (0.984, 0.940)])      # down to the bag's own edge, behind its flap
        q, out = np.vstack([q, ends]), np.vstack([out, [unit(T[:3, 0] * -side)] * 2])
        p.hang('spine', 'stone-cloth-brown', ribbon(q, out, 0.034 * s, 0.0045 * s, ramp, 'hide', 0.75 + 0.2 * np.sin(np.arange(len(q)) * 1.1), 0.15))
        if line is loop:
            j = len(q) // 2
            p.hang('spine', 'stone-bronze', bar([q[j] + out[j] * 0.005 * s + (np.cross(out[j], unit(q[j + 1] - q[j])) * math.cos(t) * 0.022 + unit(q[j + 1] - q[j]) * math.sin(t) * 0.017) * s for t in np.linspace(0, TAU, 11)], 0.0032 * s, 4, 1.4, F.BRONZE, 'metal'))
    x = -side * (0.235 * b + 0.012)
    o = np.array([-side, 0, 0.0])
    G, K = [], []
    m = many(16, 4)
    t = np.arange(m) * TAU / m
    box = lambda y, wz, wx: through(T, np.stack([x + np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.35 * wx, 0 * t + y, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.35 * wz], 1))      # noqa: E731
    for y, wz, wx, k in ((0.985, 0.090, 0.010, 0.1), (0.980, 0.118, 0.030, 0.6), (0.90, 0.128, 0.040, 0.7), (0.80, 0.130, 0.044, 0.75), (0.752, 0.122, 0.040, 0.9), (0.742, 0.100, 0.026, 0.3)):
        G.append(box(y, wz, wx))
        K.append(k + tone(G[-1], 5) * 1.5 - 0.35 * (np.abs(np.cos(t)) < 0.5))
    p.hang('spine', 'stone-cloth-brown', grid(G, np.clip(K, 0, 1.2), ramp, 'hide', wrap=True, away=np.repeat(np.array(G).mean(axis=1), m, axis=0)))
    z = np.linspace(-1, 1, 9)
    G = [through(T, np.stack([0 * z + x - side * d, y - drop * (1 - z ** 2), z * wz], 1)) for y, d, wz, drop in ((0.990, -0.030, 0.118, 0), (0.997, 0.006, 0.124, 0), (0.975, 0.045, 0.130, 0), (0.91, 0.052, 0.132, 0.004), (0.868, 0.053, 0.130, 0.020), (0.864, 0.053, 0.129, 0.022))]
    G = np.array(G)
    K = np.clip(0.80 + 1.5 * tone(G, 9), 0, 1.3)
    out = unit(T[:3, :3] @ o)
    p.hang('spine', 'stone-cloth-brown', grid(G, K, ramp, 'hide', thick=0.004 * s, inner=3, away=through(T, [[x + side * 0.2, 0.93, 0]])[0], bands=[(4, 5, 1.6)]))
    stitches(p, 'spine', G[4] + out * 0.001 * s + np.array([0, 0.006, 0]) * s, G[2][4], out, 0.012, 0.006)
    q = G[4][4]
    p.hang('spine', 'stone-cloth-brown', ribbon([G[2][4] + out * 0.002 * s, G[3][4] + out * 0.003 * s, q + out * 0.004 * s, q + out * 0.003 * s - np.array([0, 0.035, 0]) * s], [out] * 4, 0.020 * s, 0.003 * s, ramp, 'hide', 1.0, 0.2))
    p.hang('spine', 'stone-bronze', bar([q + out * 0.006 * s, q + out * 0.010 * s], [0.010 * s, 0.007 * s], 8, 1.5, F.BRONZE, 'metal'))


# -- legs and feet

DUST = 0.22


def outline(z0, z1, wide, n=22):
    """The sole of a left foot round its edge, heel at z0, toe at z1: [x, z] off the ankle."""
    t = np.arange(n) * TAU / n
    z = np.cos(t)                                                         # 1 the toe, -1 the heel
    half = np.interp(z, [-1, -0.72, -0.2, 0.35, 0.72, 1.0], [0.0, 0.70, 0.66, 1.0, 0.92, 0.0]) * wide
    half = np.where(np.abs(z) > 0.72, np.sqrt(np.clip(1 - ((np.abs(z) - 0.72) / 0.28) ** 2, 0, 1)) * np.where(z > 0, 0.92, 0.74) * wide, half)
    x = np.sign(np.sin(t)) * half + 0.0035 + 0.0045 * z + np.where((np.sin(t) < 0) & (z > 0.3), -0.002, 0.0)      # the big toe is on the inside
    return np.stack([x, (z0 + z1) / 2 + (z1 - z0) / 2 * z], 1)


def sole(p, side, an, z0, z1, wide, thick, ramp, place=0.35, n=22):
    """Leather in layers, its edge standing out round the foot, worn down at the heel."""
    q = outline(z0, z1, wide, many(n - 4, 2))
    m = q.mean(axis=0)
    ring = lambda k, y: np.stack([an[0] + (q[:, 0] - m[0]) * k + m[0], 0 * q[:, 0] + y, an[2] + (q[:, 1] - m[1]) * k + m[1]], 1)      # noqa: E731
    G = np.array([ring(0.98, 0.0005), ring(1.0, thick - 0.002), ring(0.96, thick), ring(0.55, thick)])
    K = np.repeat([[0.0], [place + 0.2], [place + 0.45], [place + 0.2]], len(q), axis=1) + tone(G, 5)
    g = grid(G, np.clip(K, 0, 1), ramp, 'hide', wrap=True, away=(an[0], -0.05, an[2] + 0.04))
    p.rest('foot.' + side, 'stone-cloth-brown', g.xf(np.diag([1.0 if side == 'L' else -1.0, 1, 1, 1])))


TOES = ((-0.0215, 0.163, 0.0128, 0.0195), (-0.0030, 0.164, 0.0088, 0.0165), (0.0125, 0.157, 0.0082, 0.0155), (0.0262, 0.147, 0.0077, 0.0145), (0.0385, 0.134, 0.0072, 0.0135))      # a left foot's: how far out, how far forward, how thick, how high


def bare_foot(an):
    """The foot to the roots of its toes, off its ankle: the heel, the bridge, the ball, the bones of the ankle."""
    x, _, z = an
    f = blend(0.022, path([(x, 0.125, z - 0.004), (x, 0.060, z - 0.010)], [0.0290, 0.0300]), ell((x, 0.036, z - 0.032), (0.0275, 0.031, 0.031)), path([(x - 0.001, 0.074, z + 0.012), (x + 0.001, 0.050, z + 0.060), (x + 0.004, 0.031, z + 0.108)], [0.0285, 0.0250, 0.0180]), ell((x + 0.006, 0.0270, z + 0.092), (0.0420, 0.0170, 0.034)), path([(x + 0.018, 0.026, z - 0.01), (x + 0.028, 0.025, z + 0.07)], [0.017, 0.016]), path([(x - 0.004, 0.030, z - 0.02), (x - 0.008, 0.030, z + 0.08)], [0.017, 0.018]))
    return blend(0.010, f, ell((x - 0.027, 0.088, z + 0.002), (0.0095, 0.0125, 0.0125)), ell((x + 0.028, 0.080, z - 0.006), (0.0090, 0.0125, 0.0120)))


CLAW = [('#4a4048', '#3a3040'), ('#cfc2b0', '#a89a9e')]


def bird_foot(p, side, an, kn, ramp, S):
    """A bird's: a ringed shank out of the feathers, three long toes before and one behind, a hooked claw to each."""
    x, z = an[0], an[2]
    n = many(11)
    u = np.linspace(0, 1, n)
    line = np.stack([kn[0] + (x - kn[0]) * (0.42 + 0.58 * u), 0.250 - 0.222 * u, kn[2] + (z - kn[2]) * (0.42 + 0.58 * u) - 0.012 * np.sin(u * math.pi)], 1)
    p.rest('foot.' + side, 'stone-horn', bar(line, 0.0132 + 0.0030 * np.abs(u * 2 - 1) ** 3 + 0.0008 * (np.arange(n) % 2), 6, 0.55 + 0.55 * (np.arange(n) % 2), ramp, 'hide').xf(S))
    for turn_, long in ((-24, 0.098), (6, 0.128), (35, 0.100), (188, 0.058)):
        w = np.array([math.sin(turn_ * tkit.RAD), 0, math.cos(turn_ * tkit.RAD)])
        q = np.array([[x, 0.030, z] + w * long * t + [0, y, 0] for t, y in ((0.0, 0.0), (0.30, -0.006), (0.42, -0.010), (0.66, -0.016), (0.80, -0.017), (1.0, -0.020))])
        p.rest('foot.' + side, 'stone-horn', bar(q, [0.0125, 0.0092, 0.0108, 0.0080, 0.0094, 0.0066], 5, [0.5, 0.7, 1.1, 0.7, 1.1, 0.8], ramp, 'hide').xf(S))
        p.rest('foot.' + side, 'stone-horn', bar([q[-1], q[-1] + w * 0.015 + [0, 0.003, 0], q[-1] + w * 0.026 + [0, -0.008, 0]], [0.0058, 0.0040, 0.0006], 4, 0.4, CLAW, 'plain').xf(S))


def webbed_foot(p, side, an, flesh, finish, material, tint, S):
    """A frog's: five thin toes with a round end each, spread, and the skin between them, slack at its edge."""
    x, z = an[0] + 0.004, an[2] + 0.030
    f = blend(0.020, path([(an[0], 0.115, an[2] - 0.004), (an[0], 0.045, an[2] - 0.008)], [0.0225, 0.0285]), path([(an[0], 0.046, an[2]), (x, 0.028, z + 0.018), (x, 0.017, z + 0.048)], [0.026, 0.0225, 0.0150], ((0, 1, 0), 0.75)))
    p.rest('foot.' + side, material, mould(f if side == 'L' else mirrored(f), 0.0050, share(120), flesh, finish, lambda P: np.clip(tint + 0.2 * noise(P, 0.03, 4), 0, 3)))
    toes = [(-32, 0.112), (-14, 0.150), (4, 0.166), (22, 0.152), (41, 0.118)]
    at, longs = [t for t, _ in toes], [v for _, v in toes]
    a = np.linspace(at[0], at[-1], 4 * len(at) - 3)
    slack = np.abs(np.interp(a, at, np.arange(len(at))) % 1 - 0.5) * 2      # 1 at a toe, 0 midway
    edge = np.interp(a, at, longs) * (0.74 + 0.22 * slack ** 1.5)
    w = np.stack([np.sin(a * tkit.RAD), 0 * a, np.cos(a * tkit.RAD)], 1)
    G = np.array([np.array([x, 0, z]) + w * (edge * t)[:, None] + np.stack([0 * a, 0.016 * (1 - t) + 0.0045 + 0.004 * slack * t, 0 * a], 1) for t in (0.22, 0.62, 1.0)])
    p.rest('foot.' + side, material, grid(G, np.clip(tint + np.array([[-0.2], [0.35], [0.9]]) - 0.35 * slack, 0, 3), flesh, finish, thick=0.0026, inner=3, away=(x, -0.2, z + 0.05)).xf(S))
    for turn_, long in toes:
        t = np.array([math.sin(turn_ * tkit.RAD), 0, math.cos(turn_ * tkit.RAD)])
        q = np.array([[x, y, z] + t * long * k for k, y in ((0.10, 0.021), (0.50, 0.0135), (0.90, 0.0085), (1.0, 0.0080))])
        p.rest('foot.' + side, material, bar(q, [0.0088, 0.0064, 0.0058, 0.0086], 5, np.clip([tint, tint + 0.1, tint + 0.25, tint + 0.7], 0, 3), flesh, finish).xf(S))


def legs(p, flesh, finish, material, girth=1.0, tint=1.0, shoe='sandal', paw=False, bare=True, foot=None):
    """foot: ('bird', ramp of its shanks) or ('web',), for whoever has no paws."""
    p.paw = paw
    for side in 'LR':
        flip = (lambda f: f) if side == 'L' else mirrored                 # noqa: E731
        S = np.diag([1.0 if side == 'L' else -1.0, 1.0, 1.0, 1.0])
        kn, an = [np.array([abs(v[0]), v[1], v[2]]) for v in (p.j('shin.' + side), p.j('foot.' + side))]
        g = girth
        shin = blend(0.03, path([kn + [0, 0.03, 0], kn + (an - kn) * 0.5, an + [0, 0.03, 0]], [0.047 * g, 0.041 * g, 0.0285 * g]), ell(kn + (an - kn) * 0.29 + [0.004, 0, -0.022], (0.040 * g, 0.100, 0.040 * g)), ell(kn + (an - kn) * 0.26 + [-0.014, 0, -0.018], (0.028 * g, 0.085, 0.034 * g)))
        shin = blend(0.014, shin, ell(kn + [0, 0.008, 0.032], (0.026 * g, 0.032, 0.020 * g)), path([kn + [0, -0.04, 0.034], kn + (an - kn) * 0.55 + [0, 0, 0.018]], [0.012 * g, 0.012]))
        dusty = lambda P: np.clip(tint + 0.16 * noise(P, 0.05, 6) - (DUST * ease(0.30, 0.02, P[:, 1]) if not paw else 0) + (0.12 * ease(0.05, 0.02, np.abs(P[:, 1] - kn[1])) if not paw else 0), 0, 2)      # noqa: E731
        if paw:
            shin = shin.shifted(lambda P: heads.tufts(P, 0.008, 0.012, 4, (0, -1, 0)))
        if bare or shoe != 'boot':
            if paw:
                if foot and foot[0] == 'bird':                            # feathered to half way
                    shin = within(shin, slab((-1, 0.225, -1), (1, 1, 1)), 0.014)
                p.rest('shin.' + side, material, mould(flip(shin), 0.0070, share(170), flesh, finish, dusty))
            else:
                ys = [kn[1] + 0.045, kn[1] + 0.015, kn[1] - 0.025, *np.linspace(kn[1] - 0.075, 0.155, many(5)), 0.115]
                th = np.arange(many(12)) * TAU / many(12)
                way = np.stack([np.sin(th), 0 * th, np.cos(th)], 1)
                G = np.array([(lambda mid: mid + way * inward(blend(0.02, shin, bare_foot(an)), mid, way, 0.10)[:, None])(np.broadcast_to(kn + (an - kn) * (kn[1] - y) / (kn[1] - an[1]) + [0, 0, 0.002], way.shape)) for y in ys])
                p.rest('shin.' + side, material, grid(G, dusty(G.reshape(-1, 3).astype(F32)).reshape(G.shape[:2]), flesh, finish, wrap=True).xf(S))
        if foot:
            if foot[0] == 'bird':
                bird_foot(p, side, an, kn, foot[1], S)
            else:
                webbed_foot(p, side, an, flesh, finish, material, tint, S)
            continue
        if paw:
            f = P_.foot_field(an, True)
            p.rest('foot.' + side, material, mould(flip(f), 0.0044, share(230), flesh, finish, dusty))
            for k in (-1.25, 0, 1.25):                                    # a claw on each toe
                q = np.array([an[0] + 0.004 + 0.024 * k, 0.016, an[2] + 0.164 - 0.010 * abs(k)])
                p.rest('foot.' + side, 'stone-horn', bar([q, q + [0, 0.001, 0.010], q + [0, -0.009, 0.020]], [0.0058, 0.0045, 0.0006], 4, 0.5, [('#4a4048', '#3a3040'), ('#cfc2b0', '#a89a9e')], 'plain').xf(S))
            continue
        if shoe == 'boot':
            boot(p, side, an, g, bare)
            continue
        lift = 0.0125 if shoe == 'sandal' else 0.0
        up = np.array([0, lift - 0.0065, 0])
        f = bare_foot(an).through(tkit.shift(*up))
        p.rest('foot.' + side, material, mould(flip(within(f, slab((-1, -1, -1), (1, 0.118, 1)), 0.003)), 0.0042, share(230), flesh, finish, dusty))
        for x, z, r, y in TOES:
            q = np.array([[an[0] + 0.004 + x * 0.86, y + 0.006, an[2] + 0.098], [an[0] + 0.004 + x, y + 0.0015, an[2] + z - 2.6 * r], [an[0] + 0.005 + x * 1.02, y - 0.003, an[2] + z - 0.9 * r], [an[0] + 0.005 + x * 1.02, y - 0.005, an[2] + z - 0.1 * r]]) + up
            p.rest('foot.' + side, material, bar(q, [r * 0.98, r * 0.92, r * 1.02, r * 0.72], 6, np.clip([tint - 0.12, tint - 0.05, tint + 0.22, tint + 0.30], 0, 2), flesh, finish).xf(S))
            nail = q[2] + np.array([0, r * 0.93, r * 0.30])
            n_ = unit([0, 1.0, 0.45])
            w_ = r * 0.62
            V = nail + np.array([[-w_, -0.0008, -w_ * 0.8], [w_, -0.0008, -w_ * 0.8], [w_ * 0.9, -0.0012, w_ * 0.8], [-w_ * 0.9, -0.0012, w_ * 0.8]]) + n_ * 0.0012
            p.rest('foot.' + side, material, skin(V, [[0, 2, 1], [0, 3, 2]], np.broadcast_to(n_, (6, 3)), np.full(6, min(2.0, tint + 0.7)), flesh, 'wet').xf(S))
        if shoe == 'sandal':
            sandal(p, side, an, f, S)


STRAP = [('#1e120c', '#17101a'), ('#5a3520', '#463238'), ('#8a5c38', '#6a4e4e')]


def sandal(p, side, an, f, S):
    """A nailed sole and a net of straps: from between the toes to the bridge, across the ball, from the heel round the ankle and tied."""
    x, z = an[0], an[2]
    sole(p, side, an, -0.066, 0.173, 0.0440, 0.0125, P_.SOLES)
    line = {
        'ball': [(-0.045, 0.012, 0.082), (-0.030, 0.045, 0.090), (0.004, 0.056, 0.094), (0.036, 0.040, 0.086), (0.052, 0.012, 0.074)],
        'toe': [(-0.010, 0.022, 0.134), (-0.006, 0.050, 0.106), (0.000, 0.074, 0.066), (0.000, 0.100, 0.034)],
        'in': [(-0.040, 0.012, 0.030), (-0.036, 0.050, 0.044), (-0.012, 0.082, 0.052), (0.020, 0.090, 0.024), (0.036, 0.094, -0.010), (0.010, 0.100, -0.040)],
        'out': [(0.046, 0.012, 0.022), (0.040, 0.048, 0.040), (0.012, 0.082, 0.050), (-0.022, 0.092, 0.022), (-0.036, 0.098, -0.010), (-0.010, 0.102, -0.040)],
        'heel': [(-0.030, 0.012, -0.030), (-0.024, 0.055, -0.052), (0.0, 0.066, -0.070), (0.024, 0.055, -0.052), (0.032, 0.012, -0.030)],
    }
    for name, pts in line.items():
        q = np.array(curve([(x + a, b, z + c) for a, b, c in pts], many(2)))
        q, out = onto(f, q, 0.0002)
        p.rest('foot.' + side, 'stone-cloth-brown', ribbon(q, out, {'toe': 0.0085, 'heel': 0.016, 'ball': 0.0145}.get(name, 0.0105), 0.0030, STRAP, 'hide', 0.9 + 0.3 * np.sin(np.arange(len(q)) * 1.9), 0.15).xf(S))
    a = np.arange(many(12)) * TAU / many(12)
    q, out = onto(f, np.stack([x + 0.04 * np.sin(a), 0.1035 + 0.006 * np.cos(a), z - 0.004 + 0.045 * np.cos(a)], 1), 0.0004)
    p.rest('foot.' + side, 'stone-cloth-brown', ribbon(q, out, 0.0130, 0.0034, STRAP, 'hide', 1.0, 0.15, loop=True).xf(S))
    p.rest('foot.' + side, 'stone-bronze', bar([(x + 0.0365, 0.096, z + 0.004), (x + 0.0375, 0.1035, z + 0.004), (x + 0.0365, 0.111, z + 0.004)], [0.0035, 0.0055, 0.0035], 5, 1.3, F.BRONZE, 'metal').xf(S))


def boot(p, side, an, g=1.0, bare=True):
    """The calceus: soft leather to over the ankle, a tongue, laces crossed over it, its top turned down, on a sole of its own."""
    flip = (lambda f: f) if side == 'L' else mirrored                     # noqa: E731
    S = np.diag([1.0 if side == 'L' else -1.0, 1.0, 1.0, 1.0])
    x, z = an[0], an[2]
    shape = blend(0.030, bare_foot(an).fat(0.0045), path([(x, 0.20, z - 0.004), (x, 0.10, z - 0.004)], [0.0420 * g, 0.0365]), path([(x + 0.002, 0.034, z + 0.09), (x + 0.001, 0.026, z + 0.140)], [0.030, 0.0215], ((0, 1, 0), 0.8)), ell((x + 0.004, 0.026, z + 0.128), (0.040, 0.021, 0.036)), path([(x, 0.022, z - 0.03), (x + 0.002, 0.022, z + 0.10)], [0.030, 0.034], ((0, 1, 0), 0.5)))
    creased = shape.shifted(lambda P: 0.0022 * np.sin((P[:, 1] - 0.5 * P[:, 2]) * 260 + 3 * noise(P, 0.03, 4)) * ease(0.055, 0.09, P[:, 1]) * ease(0.15, 0.11, P[:, 1]) + 0.0016 * np.sin(P[:, 2] * 330 + 40 * P[:, 0]) * ease(0.075, 0.09, P[:, 2] - z) * ease(0.115, 0.10, P[:, 2] - z) * (P[:, 1] > 0.03))      # where it bends: over the instep, behind the toes
    cut = within(creased, slab((-1, 0.012, -1), (1, 0.186, 1)), 0.002)
    k = lambda P: np.clip(0.72 + 0.35 * noise(P, 0.035, 2) + 0.35 * ease(0.10, 0.15, P[:, 2] - z) * (P[:, 1] > 0.02) - 0.45 * ease(0.05, 0.018, P[:, 1]), 0, 1)                                    # noqa: E731 (scuffed at the toe, dark by the sole)
    p.rest('foot.' + side, 'stone-cloth-brown', mould(flip(cut), 0.0050, share(330), P_.SOLES, 'hide', k))
    sole(p, side, an, -0.074, 0.176, 0.0490, 0.0145, P_.SOLES, 0.2)
    th = np.arange(many(14)) * TAU / many(14)
    ring = lambda r, y: np.stack([x + np.sin(th) * r, y + 0.010 * np.cos(th) + 0 * th, z - 0.004 + np.cos(th) * r * 1.02], 1)      # noqa: E731
    r = 0.0425 * g
    G = [ring(r - 0.003, 0.150), ring(r + 0.0065, 0.157), ring(r + 0.0060, 0.181), ring(r + 0.0010, 0.188), ring(r - 0.006, 0.172)]
    if bare:
        p.rest('foot.' + side, 'stone-cloth-brown', grid(G, np.repeat([[0.1], [0.75], [1.0], [0.8], [0.0]], len(th), axis=1) + 0.10 * np.sin(3 * th), STRAP, 'hide', wrap=True, away=np.repeat([[x, 0.168, z - 0.004]], len(th) * 5, axis=0) + (np.array(G) * [1, 0, 1]).reshape(-1, 3) * 0 ).xf(S))
    tongue = np.array(curve([(x, 0.066, z + 0.074), (x, 0.094, z + 0.045), (x, 0.150, z + 0.040), (x, 0.204, z + 0.050)], many(2)))
    q, out = onto(shape, tongue[:-1], 0.0012)
    q, out = np.concatenate([q, tongue[-1:]]), np.concatenate([out, out[-1:]])
    p.rest('foot.' + side, 'stone-cloth-brown', ribbon(q, out, [*np.linspace(0.022, 0.030, len(q) - 1), 0.024], 0.0032, STRAP, 'hide', 0.55, 0.1).xf(S))
    for i, y in enumerate((0.078, 0.099, 0.122, 0.146) if bare and P_.RICH > 0.6 else (0.082, 0.112) if bare else (0.078,)):                  # the laces, crossed; under a long robe nobody sees them
        for sg in (-1, 1) if i < 3 else (1,):
            lace = [(x - sg * 0.021, y - 0.008, z + 0.050 - 0.004 * i), (x, y, z + 0.068 - 0.006 * i), (x + sg * 0.021, y + 0.008, z + 0.046 - 0.004 * i)]
            q, out = onto(shape, curve(lace, 2), 0.0044 if sg > 0 else 0.0032)
            p.rest('foot.' + side, 'stone-cloth-cream', bar(q, 0.0019, 3, 0.75, STRAP, 'hide').xf(S))


def deeper(ramp):
    """A dye with more between its folds and its light: after hours every lamp is near, and a pale cloth had neither."""
    dim = lambda c, k: '#' + ''.join('%02x' % round(int(c[i:i + 2], 16) * k) for i in (1, 3, 5))                      # noqa: E731
    return [(dim(d, k), dim(n, q)) for (d, n), k, q in zip(ramp, (0.80, 1.0, 1.0), (0.50, 0.80, 0.86))]


def install():
    for name in list(CLOTH):
        CLOTH[name] = deeper(CLOTH[name])
    P_.tunic_top, P_.sleeve, P_.skirt, P_.legs = tunic_top, sleeve, skirt, legs
    P_.lap, P_.drape, P_.belt, P_.apron, P_.cloak = lap, drape, belt, apron, cloak
