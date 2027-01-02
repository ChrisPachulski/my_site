"""The long toga of the speaker and of the watcher, after the schoolmaster's short one (people/knot-a/toga.py): to the ankle, its band flat across the breast.
Its first end, before the left leg, is a piece of its own and lies on the sheet over a part of the back. Written as mantle.py writes a mantle, so that shape.py takes it for one.
python3.11 people/speaker/toga.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz MESH_MM, with NEAR_LIBS as make-person.sh has it. Another man's measures: person.json, "toga"."""
###############
# imports
###############
import json
import math
import os
import sys
from unittest.mock import MagicMock

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.append(os.environ['NEAR_LIBS'])
for blenders in ('bpy', 'mathutils', 'mathutils.bvhtree'):
    sys.modules.setdefault(blenders, MagicMock())
import numpy as np                                           # noqa: E402

import cloth                                                 # noqa: E402
from mantle import cloth_unit, hull, smooth                  # noqa: E402
from measures import measures                                # noqa: E402

###############
# how it lies, on the old man
###############
# degrees round him from the front by his left: where it begins, and where it leaves his right side for the left shoulder
BEGIN, FAN = 78, 296
# how high its straight edge is, on the old man
EDGE = [(64, 1.40), (72, 1.46), (84, 1.525), (100, 1.545), (118, 1.53), (140, 1.505), (165, 1.465), (190, 1.405), (225, 1.30), (255, 1.215), (280, 1.185), (300, 1.195)]
HEM = [(64, 0.20), (120, 0.16), (180, 0.15), (240, 0.17), (270, 0.19), (300, 0.16)]
DEEP = [(0, 1.31), (0.5, 1.43), (1.1, 1.49), (1.7, 1.44), (2.3, 1.25), (3.1, 0.74)]
# the band across the breast: how broad, in how many folds; and the pleats it lies in on shoulder and arm
BAND, FOLDS, PLEATS = 0.135, 6, 9
# its first end: from where to where round him, how high it is tucked in, and its hem
LAP = (4, 74, 0.98, 0.14)
# where its corner lies on the sheet and how small: under the end, where the round edge leaves room. Over the back it drew a white slit there
LAP_AT = (3.06, 0.92, 0.58)
# a sweep: how far it hangs down before him, metres, and none as it is: three falls in three it was drawn into a point on his breast; which part of its depth hangs furthest, and how much of it does
SWEEP = (0.0, 0.30, 0.28)
# how far it goes back before it hangs
OVER = 0.10



###############
# laid, and let fall
###############
def toga(figure: str, body_: str, tunic_: str, out: str, mm: str) -> None:
    """Lays it round him and lets it fall; writes its corners, squares and places on the flat piece."""
    h = float(mm) / 1000
    b, t = np.load(body_), np.load(tunic_)
    names, W, V = [str(n) for n in b['names']], b['W'], b['V']
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    person = json.load(open(figure))['person']
    size, broad, _, _ = measures(person, J)
    own_ = person.get('toga', {})
    down, mostly, wide_ = own_.get('sweep', SWEEP)
    hip, shoulder = [(J[k + '.L'][1] + J[k + '.R'][1]) / 2 for k in ('upperleg01', 'upperarm01')]
    on = lambda y: hip + (y - 0.973) * (shoulder - hip) / (1.4615 - 0.973)      # noqa: E731    a height on the old man, on him
    edge, hem, deep = [np.array(q, float).T for q in (EDGE, HEM, own_.get('deep', DEEP))]
    edge[1], hem[1] = on(edge[1]), hem[1] * size
    fine = np.arange(-0.5, 3.4, 0.01)                        # its round edge is one curve
    k = np.exp(-0.5 * (np.arange(-45, 46) / 18.0) ** 2)
    deep = np.stack([fine[45:-45], np.convolve(np.interp(fine, *deep), k / k.sum(), 'valid') * size])
    F = cloth.tris(b['F'])
    share = lambda *who: W[:, [names.index(w) for w in who]].sum(1)      # noqa: E731
    X, FX = (t['X'], cloth.tris(t['quads'])) if 'quads' in t.files else (t['tunic.V'], t['tunic.T'])
    skin = np.arange(len(V)) < 13380
    body = np.flatnonzero(skin)
    own = np.array([int(np.linalg.norm(V[body[::3]] - p, axis=1).argmin()) * 3 for p in X])      # whose skin each corner of the tunic is nearest
    right, left = [share(*(k + s for k in ('upperarm.', 'forearm.', 'hand.'))) for s in 'RL']
    trunk = np.concatenate([V[skin & (right + left + share('head') < 0.4)], X[(right + left)[own] < 0.35]])
    armed = np.concatenate([trunk, V[skin & (share('upperarm.L') > 0.5)], X[left[own] >= 0.35]])
    mid = np.array([0.0, float(np.median(X[np.abs(X[:, 1] - hip) < 0.05][:, 2]))])
    ys = np.arange(0.0, 1.62 * size, 0.01)
    outer = lambda H: np.maximum.accumulate(H[::-1], axis=0)[::-1]      # noqa: E731    what hangs is as far out as whatever it has passed
    A, B = hull(trunk, mid, ys), hull(armed, mid, ys)
    print('MID', mid.round(3), 'SIZE', round(size, 3), *[f'{k} {J[k].round(3).tolist()}' for k in ('neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L')])
    nv = round(deep[1].max() / h)
    share_v = np.arange(nv + 1) / nv                         # each row's part of the way from the straight edge to the round one

    def far_out(H: np.ndarray, deg: np.ndarray, y: np.ndarray) -> np.ndarray:
        """How far out H is there, between its places."""
        i, j = np.asarray(deg) % 360 / 360 * H.shape[1], np.clip(np.asarray(y) / (ys[1] - ys[0]), 0, len(ys) - 1.001)
        i0, j0 = np.floor(i).astype(int), np.floor(j).astype(int)
        u, w = i - i0, j - j0
        at = lambda a, c: H[a, c % H.shape[1]]                # noqa: E731
        return (at(j0, i0) * (1 - u) + at(j0, i0 + 1) * u) * (1 - w) + (at(j0 + 1, i0) * (1 - u) + at(j0 + 1, i0 + 1) * u) * w

    def column(deg: float, wide: float) -> tuple[np.ndarray, np.ndarray]:
        """The sheet's points down one column, from its straight edge to its round one: what is over lies in the band's folds."""
        v = share_v * wide
        top, low = np.interp(deg, *edge), np.interp(deg, *hem)
        k = float(smooth(deg, 170, 145))
        i = np.full(len(ys), deg)
        r = far_out(A, i, ys) * (1 - k) + far_out(B, i, ys) * k
        r[ys > top] = 0
        r = outer(r[:, None])[:, 0] + 0.014
        y = np.linspace(top, 0, 400)
        rr = np.convolve(np.pad(np.interp(y, ys, r), 6, 'edge'), np.ones(13) / 13, 'valid')
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(rr)))])
        spare = max(0.0, wide - float(np.interp(low, y[::-1], s[::-1])))
        long = BAND * size + spare
        part = np.clip(v / long * FOLDS + 0.10 * np.sin(v / long * 9 + deg / 47), 0, FOLDS)
        thick = math.sqrt(max(0.0, 1 - (BAND * size / long) ** 2)) * long / FOLDS / 2 * 0.90
        q = np.where(v < long, v * BAND * size / long, v - spare)
        a = math.radians(deg)
        flat = np.interp(q, s, rr)
        lift = np.where(v < long, (0.5 - 0.5 * np.cos(2 * math.pi * part)) * thick, 0)
        way = np.array([math.sin(a), 0, math.cos(a)])
        return np.stack([mid[0] + way[0] * flat, np.interp(q, s, y), mid[1] + way[2] * flat], 1), lift[:, None] * way

    # -- from his left side round the back to the right: hanging columns, more of them than go round him, in folds that run down from the shoulder
    degs = np.linspace(BEGIN, FAN, 219)
    C = np.array([sum(column(d, 1.28 * size)) for d in degs])
    k = np.exp(-0.5 * (np.arange(-9, 10) / 3.5) ** 2)
    pad = np.concatenate([np.repeat(C[:1], 9, 0), C, np.repeat(C[-1:], 9, 0)])
    C = sum(w * pad[i:i + len(C)] for i, w in enumerate(k / k.sum()))
    pace = np.percentile(np.linalg.norm(np.diff(C, axis=0), axis=2), 60, axis=1)
    slack = 1.03 + 0.42 * smooth(degs, 175, 140) * smooth(degs, 78, 96) + 0.40 * smooth(degs, 140, 165) * smooth(degs, 262, 232)
    far = np.concatenate([[0], np.cumsum(pace * slack[1:])])
    n0 = round(far[-1] / h)
    P0 = np.zeros((n0 + 1, nv + 1, 3))
    for i in range(n0 + 1):
        wide = np.interp(i * h, *deep)
        base, lift = column(float(np.interp(i * h, far, degs)), wide)
        P0[i] = base + lift
    q = np.random.default_rng(12)
    turn = np.cumsum(np.concatenate([[0], np.repeat(1 / q.uniform(0.050, 0.105, 80), round(0.07 / h)) * h]))[:n0 + 1]
    near = np.minimum(np.linalg.norm(np.gradient(P0, axis=0), axis=2) / h, 1)
    a = np.radians(np.interp(np.arange(n0 + 1) * h, far, degs))
    tall = np.sqrt(1 - near ** 2) / np.gradient(turn, h)[:, None] / 2 * 0.85
    P0 += ((0.5 - 0.5 * np.cos(2 * math.pi * turn))[:, None] * tall)[..., None] * np.stack([np.sin(a), 0 * a, np.cos(a)], 1)[:, None]

    # -- across the front: from that column every row its own way to the ridge it is thrown over, which runs from his neck over shoulder and elbow to half way down the forearm
    S, E, Wr, neck = J['upperarm01.L'], J['lowerarm01.L'], J['wrist.L'], J['neck01']
    up = np.array([0, 1.0, 0])
    line = np.array([neck + [0.062 * broad, 0.030 * size, 0], S + up * 0.070 * size - [0.035, 0, 0], S + up * 0.045 * size + [0.045, 0, 0.012], E * 0.55 + S * 0.45 + [0.055, 0, 0.040], E + up * 0.052 + [0.012, 0, 0.020], E + (Wr - E) * 0.55 + up * 0.056])
    gone = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    fine = np.linspace(0, gone[-1], 200)
    line = np.stack([np.interp(fine, gone, line[:, c]) for c in range(3)], 1)
    for _ in range(60):
        line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    R = np.stack([np.interp(share_v ** 1.15 * gone[-1], fine, line[:, c]) for c in range(3)], 1)
    ahead = cloth_unit(np.gradient(R, axis=0))
    to = cloth_unit(np.stack([np.interp(share_v, [0, 0.35, 0.65, 1], c) for c in ([-0.10, 0.02, 0.70, 1.0], [0, 0, 0, 0], [-1.0, -1.0, -0.70, 0.0])], 1))      # which way each row goes on from there
    out_ = cloth_unit(np.cross(to, ahead))
    out_ *= np.where(out_[:, 1:2] < -0.2, -1, 1)
    base, lift = column(FAN, np.interp(n0 * h, *deep))
    m = 90
    tt = np.linspace(0, 1, m + 1)
    ang0, ang1 = math.radians(FAN), np.arctan2(R[:, 0] - mid[0], R[:, 2] - mid[1]) + 2 * math.pi
    path = np.zeros((m + 1, nv + 1, 3))
    r0, r1 = np.hypot(base[:, 0] - mid[0], base[:, 2] - mid[1]), np.hypot(R[:, 0] - mid[0], R[:, 2] - mid[1])
    for i, u in enumerate(tt):
        an, y = ang0 + (ang1 - ang0) * u, base[:, 1] + (R[:, 1] - base[:, 1]) * u ** (1.05 + 3.2 * share_v ** 1.5)      # its round edge stays low and climbs late
        r = np.maximum(far_out(outer(A), np.degrees(an), y) + 0.018 + 0.014 * u + 0.026 * smooth(u, 0.25, 0.55) * smooth(y, on(1.02), on(0.90)), 0)      # and clear of the first end
        k = smooth(u, 0.62, 1.0)                              # and from the belly out to the arm
        r = r * (1 - k) + np.maximum(r1, 0) * k
        r = np.where(u < 0.1, r0 + (r - r0) * u / 0.1, r)
        path[i] = np.stack([mid[0] + np.sin(an) * r, y, mid[1] + np.cos(an) * r], 1)
    for _ in range(8):
        path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
    # the sweep: the rows over his breast hang down between hip and shoulder, and so are longer
    sag = down * size * np.exp(-(((share_v - mostly) / wide_) ** 2))
    hang = np.sin(math.pi * tt ** 0.9) ** 1.3
    low_ = path[..., 1] - hang[:, None] * sag
    an = np.arctan2(path[..., 0] - mid[0], path[..., 2] - mid[1])
    r = np.maximum(np.hypot(path[..., 0] - mid[0], path[..., 2] - mid[1]), far_out(outer(A), np.degrees(an), low_) + 0.022) + (0.045 if down else 0.0) * hang[:, None] * smooth(share_v, mostly + 0.32, mostly - 0.06)      # what hangs over lies outside of what it hangs over
    path = np.stack([mid[0] + np.sin(an) * r, low_, mid[1] + np.cos(an) * r], -1)
    along = np.concatenate([np.zeros((1, nv + 1)), np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=2), axis=0)])
    long = along[-1] * (1.03 + 0.085 * np.sin(math.pi * share_v ** 0.8))      # how far it is to the ridge, row by row: they come to it one after another; with some to spare over the belly, which hangs in long folds
    long = np.convolve(np.pad(long, 12, 'edge'), np.ones(25) / 25, 'valid')
    print('ROUND', round(n0 * h, 3), 'ACROSS', long[[0, nv // 2, -1]].round(3), 'RIDGE', round(gone[-1], 3))
    end = float(os.environ.get('END', 3.50)) * size
    n1 = round(end / h) - n0
    if n1 * h < long.max() + 0.12:
        raise SystemExit('it does not reach over his arm')
    G = np.zeros((n1, nv + 1, 3))
    phase = share_v * PLEATS + 0.16 * np.sin(share_v * 11)
    beat = 0.5 - 0.5 * np.cos(2 * math.pi * phase)
    B_ = outer(B)
    for i in range(n1):
        u = (i + 1) * h
        wide = np.interp(n0 * h + u, *deep)
        for_ = np.minimum(u / long, 1)
        q = np.zeros((nv + 1, 3))
        pos = np.array([np.interp(for_[c] * along[-1, c], along[:, c], np.arange(m + 1)) for c in range(nv + 1)])      # even by its length: laid by turns round him it was crowded on the breast, and was drawn into a knot there
        j = np.minimum(pos.astype(int), m - 1)
        w = (pos - j)[:, None]
        q = path[j, np.arange(nv + 1)] * (1 - w) + path[j + 1, np.arange(nv + 1)] * w
        past = np.maximum(u - long, 0)
        bow = np.minimum(past / OVER, 1)
        q = q + to * (OVER * 0.75 * np.sin(bow * math.pi / 2))[:, None] + up * (0.022 * np.sin(math.pi * bow) - np.maximum(past - OVER * 0.8, 0))[:, None]
        # what hangs behind keeps outside of what is there already
        d = np.degrees(np.arctan2(q[:, 0] - mid[0], q[:, 2] - mid[1])) % 360
        r = np.hypot(q[:, 0] - mid[0], q[:, 2] - mid[1])
        need = np.where((past > OVER * 0.6) & (d > 35) & (d < 200), far_out(B_, d, np.maximum(q[:, 1], 0.05)) + 0.050, 0)
        grow = np.maximum(need / np.maximum(r, 1e-6), 1)
        q[:, 0], q[:, 2] = mid[0] + (q[:, 0] - mid[0]) * grow, mid[1] + (q[:, 2] - mid[1]) * grow
        room = np.minimum(np.linalg.norm(np.gradient(q, axis=0), axis=1) / (wide / nv), 1)
        k = smooth(for_, 0.05, 0.95)
        tall_ = np.sqrt(1 - room ** 2) * wide / PLEATS / 2 * 0.80
        a = np.radians(d)
        side = cloth_unit(np.stack([np.sin(a), 0 * a, np.cos(a)], 1) * (1 - k)[:, None] + out_ * k[:, None]) if u < long.max() else np.where((past > OVER)[:, None], to, out_)
        G[i] = q + lift * (1 - k)[:, None] + side * (beat * tall_ * k)[:, None]
    G = np.concatenate([P0, G])
    k = np.array([1, 2, 3, 2, 1]) / 9                         # the joins between the three
    G[2:-2] = sum(w * G[i:len(G) - 4 + i] for i, w in enumerate(k))
    nu = len(G) - 1
    ids = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1)
    wide = np.interp(np.arange(nu + 1) * h, *deep)
    flat = np.stack([np.repeat(np.arange(nu + 1) * h, nv + 1), (wide[:, None] * share_v).ravel(), np.zeros(ids.size)], 1)
    pair = lambda p, q_: np.stack([p.ravel(), q_.ravel()], 1)      # noqa: E731
    links = np.concatenate([pair(ids[:-1], ids[1:]), pair(ids[:, :-1], ids[:, 1:])])
    across = np.concatenate([pair(ids[:-1, :-1], ids[1:, 1:]), pair(ids[1:, :-1], ids[:-1, 1:])])
    runs = np.concatenate([np.stack([p.ravel(), q_.ravel(), r.ravel()], 1) for p, q_, r in ((ids[:-2], ids[1:-1], ids[2:]), (ids[:, :-2], ids[:, 1:-1], ids[:, 2:]))])
    quads = np.stack([ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]], -1).reshape(-1, 4)
    print('TOGA %.2f by %.2f m' % (nu * h, deep[1].max()), len(flat), 'corners')
    # -- the first end, tucked in at the girdle behind the rest
    d0, d1, top, low = LAP
    top, low = on(top), low * size
    nl = round((top - low) / h)
    y = top - np.arange(nl + 1) * h
    ang = np.linspace(d0, d1, 60)
    r = np.array([outer(far_out(A, np.full(len(ys), d), np.minimum(ys, top))[:, None])[:, 0] for d in ang])
    r = np.stack([np.interp(y, ys, q_) for q_ in r]) + 0.007
    k = np.exp(-0.5 * (np.arange(-6, 7) / 3.0) ** 2)
    r = np.stack([np.convolve(np.pad(r[:, j], 6, 'edge'), k / k.sum(), 'valid') for j in range(nl + 1)], 1)
    a = np.radians(ang)[:, None]
    L = np.stack([mid[0] + np.sin(a) * r, np.broadcast_to(y, r.shape), mid[1] + np.cos(a) * r], -1)
    far_l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=2).max(1) * 1.35)])
    ml = round(far_l[-1] / h)
    pos = np.interp(np.arange(ml + 1) * h, far_l, np.arange(60))
    j = np.minimum(pos.astype(int), 58)
    w = (pos - j)[:, None, None]
    L = L[j] * (1 - w) + L[j + 1] * w
    wave = np.arange(ml + 1) * h / 0.055 + 0.2 * np.sin(np.arange(ml + 1) * h * 17)
    a = np.radians(np.interp(pos, np.arange(60), ang))
    L = L + ((0.5 - 0.5 * np.cos(2 * math.pi * wave)) * 0.055 / 2 * 0.67 * 0.80)[:, None, None] * np.stack([np.sin(a), 0 * a, np.cos(a)], 1)[:, None]
    idl = np.arange((ml + 1) * (nl + 1)).reshape(ml + 1, nl + 1) + len(flat)
    links = np.concatenate([links, pair(idl[:-1], idl[1:]), pair(idl[:, :-1], idl[:, 1:])])
    across = np.concatenate([across, pair(idl[:-1, :-1], idl[1:, 1:]), pair(idl[1:, :-1], idl[:-1, 1:])])
    runs = np.concatenate([runs] + [np.stack([p.ravel(), q_.ravel(), r_.ravel()], 1) for p, q_, r_ in ((idl[:-2], idl[1:-1], idl[2:]), (idl[:, :-2], idl[:, 1:-1], idl[:, 2:]))])
    quads = np.concatenate([quads, np.stack([idl[:-1, :-1], idl[:-1, 1:], idl[1:, 1:], idl[1:, :-1]], -1).reshape(-1, 4)])
    g0, g1 = np.meshgrid(np.arange(ml + 1) * h, np.arange(nl + 1) * h, indexing='ij')
    flat = np.concatenate([flat, np.stack([g0.ravel(), g1.ravel(), np.ones(idl.size)], 1)])
    print('ITS FIRST END', round(ml * h, 3), 'by', round(nl * h, 3))
    begun = np.concatenate([G.reshape(-1, 3), L.reshape(-1, 3)])
    s = cloth.Sheet(begun, flat, links, runs, across, h, weight=0.24, bend=float(os.environ.get('BEND', 2.2e-5)), skew=1.1e-2)
    s.L = np.linalg.norm(flat[s.S[:, 0]] - flat[s.S[:, 1]], axis=1)      # its rows draw together where it is less deep
    Vs, Fs = np.concatenate([V[:13380], X]), np.concatenate([F, FX + 13380])
    # what holds it: the shoulder under its first turn, the ridge of the second, and the hollows of the band's folds, tucked one behind another
    deg_ = np.interp(np.arange(n0 + 1) * h, far, degs)
    first = np.flatnonzero((deg_ > 88) & (deg_ < 108))
    held, firm = [ids[first][:, :max(2, round(0.03 / h))].ravel()], [0.10]
    ridge = n0 + np.round(long / h).astype(int)
    held.append(np.array([ids[min(ridge[j] + i, nu), j] for j in range(nv + 1) for i in range(max(2, round(0.03 / h)))]))
    # firm on the shoulder
    firm.append(np.repeat(0.05 + 0.45 * smooth(share_v, 0.70, 0.45), max(2, round(0.03 / h))))
    # its straight edge is drawn tight from the shoulder round to his right side: left to itself it fell outward and bared his back
    held.append(ids[np.flatnonzero(deg_ > 112)][:, 0])
    firm.append(0.045)
    for d in np.arange(196, FAN + 1, 14):                    # not above: held there, a point of it stood up behind his shoulder
        i = int(np.abs(deg_ - d).argmin())
        w = np.interp(i * h, *deep)
        l_ = np.linalg.norm(column(d, w)[1], axis=1)
        low = [j for j in range(1, nv - 1) if l_[j] <= l_[j - 1] and l_[j] < l_[j + 1]]
        held.append(np.array([ids[min(max(i + e, 0), nu), j] for j in low for e in (-1, 0, 1)]))
        firm.append(0.08 if d < 245 else 0.05)
    low = [j for j in range(1, nv - 1) if (l_ := np.linalg.norm(lift, axis=1))[j] <= l_[j - 1] and l_[j] < l_[j + 1]]
    # and on across the breast, its straight edge with them: left free there the band rose by a hand and gathered in one point
    # on a stout man few of the folds' hollows lie where it rises: he says "hold": every so many threads, down to where, how firmly, and the whole breast is held
    hold = own_.get('hold')
    if hold:
        low = sorted({*low, *range(0, round(hold[1] * nv), hold[0])})
    print('HELD across the breast', len(low), 'rows, down to', max(low), 'of', nv)
    for along_ in np.arange(0.12, 0.90, 0.13):
        rows = n0 + np.round(along_ * long / h).astype(int)
        held.append(np.array([ids[min(rows[j] + e, nu), j] for j in [0, 1, *low] for e in (-1, 0, 1)]))
        firm.append(hold[2] if hold else 0.05)
    held.append(idl[:, :2].ravel())
    firm.append(0.5)
    pin = np.concatenate(held).astype(int)
    pull = np.concatenate([np.broadcast_to(f, len(p)) for p, f in zip(held, firm)])
    pin, one = np.unique(pin, return_index=True)
    pull, goal = pull[one], s.X[pin].copy()
    # it comes to rest with the shoulder let go: held firmly to the end two stiff tips stood beside his neck
    rest_ = np.minimum(pull, np.where(np.isin(pin, held[1]), 0.05, 1))
    soft = s.aB.copy()
    much = float(os.environ.get('SHORT', 1))
    # fallen already: only brought to rest again
    begun_ = os.environ.get('FROM')
    if begun_:
        s.X = np.load(begun_)['X'].copy()
    for stiff, many, damp, k in () if os.environ.get('ROUGH') == '1' else ((10, 30, 0.997, 1), (4, 30, 0.998, 1), (1, 100, 0.9995, 1), (1, 40, 0.996, 0.6), (1, 25, 0.96, 0.6))[3 if begun_ else 0:]:      # and at last it is brought to rest
        s.aB = soft / stiff
        s.run(max(4, round(many * much)), lambda f: (Vs, Fs), lambda f, k=k: (pin, goal, (rest_ if k < 1 else pull) * k), lift=0.006, mu=0.3 if stiff > 1 else 0.55, say=25, steps=30, damp=damp)
    placed = flat.copy()
    lap = idl.ravel()
    placed[lap] = placed[lap] * [LAP_AT[2], LAP_AT[2], 0] + [LAP_AT[0] * size, LAP_AT[1] * size, 0]
    if (placed[lap, 1] < np.interp(placed[lap, 0], *deep) + 0.02).any() or (placed[lap, :2] > placed[:idl[0, 0], :2].max(0)).any():
        raise SystemExit('the first end finds no room on the sheet')
    # paint.py looks a place up by metres down the sheet: this is which corner lies there
    at = np.minimum(np.round(np.arange(nv + 1)[None] * h * nv / wide[:, None]).astype(int), nv)
    np.savez_compressed(out, X=s.X, rest=placed, quads=quads, ids=np.take_along_axis(ids, at, 1), true=ids, h=h, begun=begun)
    print('TOGA fell: its lowest', s.X[:, 1].min().round(3), 'widest', np.ptp(s.X[:, 0]).round(3), 'deepest', np.ptp(s.X[:, 2]).round(3))


###############
# run
###############
toga(*sys.argv[sys.argv.index('--') + 1:])