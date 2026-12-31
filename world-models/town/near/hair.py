# Hair that is not the old man's: each head of it by a style, as guides that near.js grows the single hairs round. All of it is worked out on a grown head at rest (skin.py scales).
#   person.json: "hair": {"style": "short", "colour": "#3a2618", "grey": 0, "beard": "stubble", "arms": 1, "line": 0}
#   style  short, tied (long, drawn back into a knot), curly, covered (what a veil or a hood leaves to be seen), none
#   beard  none, stubble; "old" for a full one is the old man's own, in skin.py          line   how much higher the brow is than most, in metres
import numpy as np
from scipy.spatial import cKDTree

import wear
from wear import smooth, unit

# What grows round a guide of each sort, as GROWN in near.js has it for the old man: beard, moustache, head, brows, lashes, arms.
LASHES = dict(flat=0, hairs=2, steps=3, wide=1.0, long=[0.70, 1.10], fat=0.07, wave=0.0, tone=[0.03, 0.22], odd=0)
ARMS = dict(flat=0, hairs=3, steps=2, wide=1.6, long=[0.55, 1.15], fat=0.045, wave=0.050, tone=[0.25, 0.65], odd=0)
STUBBLE = dict(flat=0, hairs=7, steps=1, wide=2.6, long=[0.5, 1.2], fat=0.09, wave=0.0, tone=[0.10, 0.55], odd=0)
HEADS = {
    'short': dict(flat=1, hairs=10, steps=3, wide=1.9, long=[0.60, 1.25], fat=0.075, wave=0.050, tone=[0.25, 0.80], odd=0, stray=0.7),
    'tied': dict(flat=1, hairs=10, steps=4, wide=2.1, long=[0.75, 1.15], fat=0.070, wave=0.012, tone=[0.28, 0.85], odd=0, stray=0.16),
    'curly': dict(flat=1, hairs=9, steps=6, wide=1.8, long=[0.70, 1.25], fat=0.080, wave=0.210, tone=[0.22, 0.75], odd=0, stray=0.45),
}
HEADS['covered'] = HEADS['tied']


def table(who):
    how = who.get('hair', {})
    grey = how.get('grey', 0)
    head = dict(HEADS.get(how.get('style', 'short'), HEADS['short']))
    head['odd'] = grey
    brow = dict(flat=0, hairs=8, steps=2, wide=1.9, long=[0.55, 1.05], fat=0.055, wave=0.020, tone=[0.12, 0.50], odd=grey, stray=0.5)
    return [STUBBLE, STUBBLE, head, brow, LASHES, ARMS]


def dyes(who):
    """Its darkest, its own and its lightest colour, in the light's own numbers."""
    h = who.get('hair', {}).get('colour', '#3a2618')
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
    return [np.round(q, 4).tolist() for q in (c * 0.28, c, np.minimum(c * 1.55 + 0.025, 0.9))]


def scalp(x, y, z, m, line=0.0):
    """Where hair grows on a head that has it all, 0 to 1."""
    ear, eye = m['ear'], m['eye']
    ax = np.abs(x)
    front = smooth(z, ear[2] + 0.018, ear[2] + 0.062)
    brow = eye[1] + 0.060 + line - 0.010 * smooth(ax, 0.015, 0.045) + 0.004 * np.sin(ax * 210)
    side = np.where(z > ear[2] + 0.004, ear[1] - 0.004, ear[1] - 0.004 - 0.046 * smooth(z, ear[2] + 0.002, ear[2] - 0.045))
    edge = side * (1 - front) + brow * front
    k = smooth(y + 0.0035 * np.sin(x * 900) * np.sin(z * 1100 + x * 300), edge - 0.004, edge + 0.013) * smooth(z, ear[2] + 0.120, ear[2] + 0.112)
    pinna = (((ax - ear[0]) / 0.014) ** 2 < 1) & (((y - ear[1]) / 0.037) ** 2 + ((z - ear[2]) / 0.025) ** 2 < 1)
    return k * ~pinna


def browed(x, y, z, m, thickly=1.0):
    """The brows, 0 to 1."""
    eye, ax = m['eye'], np.abs(x)
    t = np.clip((ax - 0.012) / 0.036, 0, 1)
    arch = eye[1] + 0.0200 + 0.0060 * np.sin(2.3 * t) - 0.0080 * t ** 3
    return np.exp(-((y - arch) / (0.0022 + 0.0010 * thickly) / (1.1 - 0.45 * t)) ** 2) * smooth(ax, 0.009, 0.014) * smooth(ax, 0.050, 0.045) * (z > eye[2] - 0.02)


def jaw(x, y, z, m):
    """Where a beard would grow, for stubble and its shade: softer edged than one that is kept."""
    from skin import beard
    return beard(x, y, z, m)


def scattered(R, F, m, q, many=70000):
    T = wear.tris(F)
    T = T[(R[T][..., 1] > m['chin'][1] - 0.06).all(1)]
    A = np.linalg.norm(np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]]), axis=1)
    t = T[q.choice(len(T), many, p=A / A.sum())]
    w = q.dirichlet([1, 1, 1], many)
    NR = wear.normals(R[:13380], wear.tris(F))
    return (R[t] * w[..., None]).sum(1), unit((NR[t] * w[..., None]).sum(1))


def even(P, d, n, q):
    """n of the spots where d is, as far from one another as they come."""
    i = np.flatnonzero(d > q.random(len(d)) * 0.9 + 0.05)
    if len(i) > 24 * n:
        i = q.choice(i, 24 * n, replace=False)
    pick, far = [i[0]], np.linalg.norm(P[i] - P[i[0]], axis=1)
    for _ in range(min(n, len(i)) - 1):
        j = far.argmax()
        pick.append(i[j])
        far = np.minimum(far, np.linalg.norm(P[i] - P[i[j]], axis=1))
    return np.array(pick)


def guides(R, F, M, m, who):
    """Head, brows and stubble: three points each, and what locks() in skin.py gives besides."""
    how = who.get('hair', {})
    style, line = how.get('style', 'short'), how.get('line', 0.0)
    q = np.random.default_rng(how.get('seed', 11))
    P, D = scattered(R, F, m, q)
    x, y, z = P.T
    ear, eye, crown = m['ear'], m['eye'], m['crown']
    skull = cKDTree(P)
    out = {k: [] for k in ('root', 'mid', 'tip', 'side', 'wide', 'sort', 'up')}

    def outside(p, high, most):
        """p, no nearer the skull than high and no farther than most: a straight lock leaves a round head."""
        near = skull.query(p, k=6)[1]
        s, n = P[near].mean(1), unit(D[near].mean(1))
        far = ((p - s) * n).sum(1, keepdims=True)
        return p + n * (np.clip(far, high, np.maximum(high, most)) - far), n

    def put(root, mid, tip, up, across, wide, sort):
        o = np.ones(len(root))[:, None]
        for k, v in (('root', root), ('mid', mid), ('tip', tip)):
            out[k].append(np.c_[v, o] @ M[:3].T)
        turn = M[:3, :3] / np.linalg.norm(M[:3, 0])
        out['side'].append(across @ turn.T)
        out['up'].append(up @ turn.T)
        out['wide'].append(np.broadcast_to(wide, (len(root),)).astype(float))
        out['sort'].append(np.full(len(root), sort))
    tangent = lambda v, n: unit(v - n * (v * n).sum(1, keepdims=True))      # noqa: E731
    if style != 'none':
        d = scalp(x, y, z, m, line)
        if style == 'covered':
            front = scalp(x, y - 0.034, z, m, line)           # a hand's breadth is seen before the veil begins
            d = d * (1 - front) * smooth(z, ear[2] + 0.006, ear[2] + 0.016)
        many = {'short': 1250, 'tied': 1250, 'curly': 1050, 'covered': 420}[style]
        rim = d * (1 - scalp(x, y - 0.016, z, m, line)) * (y > ear[1] + 0.01)      # along the brow they stand closer, or the first finger's breadth is bare
        c = np.concatenate([even(P, d, many, q)] + ([even(P, rim, 300, q)] if style != 'covered' else []))
        p, n, k = P[c], D[c], len(c)
        r = lambda lo, hi: q.uniform(lo, hi, k)[:, None]      # noqa: E731
        edge = 0.35 + 0.65 * smooth(d[c], 0.3, 1.0)[:, None]
        sg = np.where(p[:, 0] >= -0.004, 1.0, -1.0)[:, None]
        high = smooth(p[:, 1], eye[1] + 0.03, crown[1] - 0.01)[:, None]
        if style == 'short':
            whorl = np.array([0.012, crown[1] - 0.012, crown[2] - 0.050])
            way = tangent(p - whorl + np.array([0.02, -0.02, 0.03]), n) + 0.28 * q.standard_normal((k, 3))
            long, lift, height, wide = (0.020 + 0.018 * high) * r(0.8, 1.2) * edge, r(0.25, 0.60), 0.0025, q.uniform(0.010, 0.014, k)
        elif style == 'curly':
            way = tangent(q.standard_normal((k, 3)) + [0, -0.35, 0], n)
            long, lift, height, wide = (0.024 + 0.014 * high) * r(0.7, 1.25) * edge, r(0.7, 1.5), 0.004, q.uniform(0.011, 0.016, k)
        else:
            knot = np.array([0, crown[1] - 0.052, ear[2] - 0.093])
            edge = 0.75 + 0.25 * edge                         # combed hair begins as long as it is anywhere
            part = smooth(np.abs(p[:, 0]), 0.022, 0.002)[:, None] * smooth(p[:, 2], ear[2] + 0.02, ear[2] + 0.06)[:, None]
            aim = knot - p + np.array([0, 0.025, 0]) * smooth(p[:, 2], ear[2], ear[2] + 0.06)[:, None]
            way = tangent(unit(aim) + sg * [0.65, 0, 0] * part, n) + 0.05 * q.standard_normal((k, 3))
            long = np.minimum(r(0.045, 0.062) if style == 'tied' else r(0.026, 0.036), np.linalg.norm(knot - p, axis=1, keepdims=True) * 0.95 + 0.004)
            lift, height, wide = r(0.02, 0.07) * (style == 'tied'), 0.0035 if style == 'tied' else 0.0020, q.uniform(0.011, 0.015, k)
        way = tangent(way, n)
        most = {'short': r(0.004, 0.010), 'curly': r(0.014, 0.026)}.get(style, height + r(0.0, 0.0015))
        root = p - n * 0.0010
        bend = np.cross(n, way) * r(-0.12, 0.12)
        mid, _ = outside(root + unit(way + lift * n) * long * 0.52 + bend * long, height * edge, most)
        tip, up = outside(root + unit(way + 0.45 * lift * n) * long + (np.array([0, -0.12, 0]) * long if style == 'short' else 0), height * edge, most)
        put(root, mid, tip, unit(n + up), unit(np.cross(n, way)), wide * (0.6 + 0.4 * edge[:, 0]), 2)
        if style == 'tied':                                   # the knot: coils of it, laid round
            axis = unit(np.array([0, 0.25, -1.0]))
            at, big = knot + axis * 0.021, 0.030
            u = unit(np.cross(axis, [0, 1.0, 0]))
            v = np.cross(axis, u)
            for ring, (lat, count) in enumerate(((0.05, 46), (0.42, 42), (0.80, 32), (1.16, 18))):
                th = np.arange(count) / count * 2 * np.pi + q.uniform(-0.05, 0.05, count)
                spot = lambda a, g=1.0: at + big * g * (np.outer(np.cos(a), u) + np.outer(np.sin(a), v)) * np.cos(lat) + axis * big * 0.86 * g * np.sin(lat)      # noqa: B023, E731
                g = 1 + 0.045 * np.sin(th * 3 + ring)[:, None]
                a0, a2 = spot(th), spot(th + 0.95)
                a1 = spot(th + 0.475, 1.115)
                rad = unit(a0 - at)
                put(at + (a0 - at) * g, at + (a1 - at) * g, at + (a2 - at) * g, rad, unit(np.cross(rad, unit(a2 - a0))), 0.0125, 2)
    thickly = how.get('brows', 1.0)
    c = even(P, browed(x, y, z, m, thickly), int(210 * min(1.3, thickly)), q)
    p, n, k = P[c], D[c], len(c)
    tt = np.clip((np.abs(p[:, 0]) - 0.012) / 0.036, 0, 1)
    way = tangent(np.stack([np.sign(p[:, 0]) * (0.55 + 0.6 * tt), 0.80 - 1.10 * tt, 0.2 + 0 * tt], 1) + 0.12 * q.standard_normal((k, 3)), n)
    long = q.uniform(0.0060, 0.0090, k)[:, None] * (1 - 0.35 * tt[:, None])
    put(p - n * 0.0004, p + unit(way + 0.16 * n) * long * 0.5, p + unit(way + 0.03 * n) * long, n, unit(np.cross(n, way)), 0.0024, 3)
    if how.get('beard') == 'stubble':
        d = jaw(x, y, z, m)
        c = even(P, d, 620, q)
        p, n, k = P[c], D[c], len(c)
        way = tangent(np.array([[0, -1.0, 0.1]]) + 0.35 * q.standard_normal((k, 3)), n)
        long = q.uniform(0.0016, 0.0032, k)[:, None]
        put(p - n * 0.0003, p + unit(way + 0.7 * n) * long * 0.5, p + unit(way + 0.6 * n) * long, n, unit(np.cross(n, way)), 0.0046, 0)
    print('HAIR', style, [len(v) for v in out['root']])
    return {k: np.concatenate(v) for k, v in out.items()}
