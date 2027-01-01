# The schoolmaster dressed: his fallen tunic and toga thinned, his shoes, his book roll and the skin that shows, laid on their sheets and painted. In place of shape.py and paint.py, which
# are the old man's: whatever of theirs fits him is taken from there.
#   blender --background --factory-startup --python people/knot-a/dress.py -- MAKEHUMAN SKINS FIGURE.json BODY.npz TUNIC.npz TOGA.npz OUT      writes OUT/shape.npz and OUT/sheets/ for pack.py
# STEP=paint paints him again as he was shaped last; GREY=1 leaves the cloths and the leather of one grey.
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..')]
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402
from scipy import ndimage as nd                              # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

import paint                                                 # noqa: E402
import skin as skin_                                         # noqa: E402
import wear                                                  # noqa: E402
from measures import measures                                # noqa: E402
from paint import grain, opened, rgb, saved                  # noqa: E402
from apart import apart                                      # noqa: E402
from shape import DROP, ROLL, SHEET, SIDE, TABBY, TUNIC_AT, TWILL, cords, evened, given, lent, lines, roll      # noqa: E402
from shoe import EDGE, UPPER, shoe                           # noqa: E402
from wear import Piece, joined, smooth, tris, unit           # noqa: E402

AT = 0.01                                                    # where on the sheet the toga's corner is
LAP = (1.36, 1.90)                                           # and its first end's: over the back of the tunic's skirt, which nobody sees
SEEN = 0.66                                                  # so far down from the shoulder the tunic is kept, metres on a grown man; the rest is under the toga
MANY = dict(toga=18000, tunic=5200)
CREAM, DUN, HIDE_, PAPYRUS = '#b8ab8f', '#6f5d45', '#5a3d28', '#cdb98c'


def of_front(t):
    """Which corners are of the tunic's front."""
    out = np.zeros(len(t['X']), bool)
    out[t['ids'][0][t['ids'][0] >= 0]] = True
    return out


def shaped(figure, b, t, g, out):
    fig = json.load(open(figure))
    names, W, V, F = [str(n) for n in b['names']], b['W'].astype(float), b['V'], b['F']
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    size, broad, _, _ = measures(fig['person'], J)
    made = json.loads(str(t['cut']))                          # as it was cut when it fell
    share = lambda *who: W[:, [names.index(w) for w in who]].sum(1)      # noqa: E731
    row = lambda n: np.eye(len(names))[names.index(n)]        # noqa: E731
    skin = np.arange(len(V)) < 13380
    X, M = wear.eased(t['X'], wear.edges(t['quads']), 10), wear.eased(g['X'], wear.edges(g['quads']), 8)
    M = apart(M, tris(g['quads']), g['rest'] * [1, 1, 5.0], rounds=450, step=0.004, say='toga')      # its folds had gone through each other on his shoulder and breast: seen from near their edges were teeth
    # the two were let fall one after the other: where the tunic still stands out through the toga it is pressed in under it
    N_ = wear.normals(M, tris(g['quads']))
    mid = np.array([0, 0, float(X[:, 2].mean())])
    N_ *= np.where((N_ * ((M - mid) * [1, 0, 1])).sum(1) < 0, -1, 1)[:, None]
    in_ = np.zeros_like(X)
    for _ in range(6):
        far, i = cKDTree(M).query(X + in_)
        go = np.where(far < 0.030, np.maximum(((X + in_ - M[i]) * N_[i]).sum(1) + 0.009, 0), 0)
        in_ = wear.eased(in_ - N_[i] * go[:, None], wear.edges(t['quads']))
    X = X + in_
    NB, NX, NM = wear.normals(V, tris(F)), wear.normals(X, tris(t['quads'])), wear.normals(M, tris(g['quads']))
    all_ = wear.tree((V, F), (X, t['quads']), (M, g['quads']))
    sm, sx, sb = wear.sky(all_, M, NM), wear.sky(all_, X, NX), np.ones(len(V))
    im, ix = wear.sky(all_, M, -NM, 32), wear.sky(all_, X, -NX, 32)
    sb[skin] = wear.sky(all_, V[skin], NB[skin])
    arms = share('forearm.R', 'hand.R', 'hand.L', 'head')
    WX = evened(lent(X, NX, V, W, skin & (arms < 0.05), 8), wear.edges(t['quads']), 24)
    WM = evened(lent(M, NM, V, W, skin & (arms + share('upperarm.R') < 0.05), 8), wear.edges(g['quads']), 90)
    legs = [names.index(n + s) for n in ('thigh', 'shin', 'foot') for s in ('.L', '.R')]
    for w in (WX, WM):                                        # a hem hangs from the hips, whatever a leg does
        w[:, names.index('pelvis')] += w[:, legs].sum(1)
        w[:, legs] = 0

    def cloth(P, Q, uvq, so, si, inner, w, many, kind, rim, kept=None, dear=None):
        """What is seen of a cloth, in light triangles with an edge along its own rims, which are the corners rim."""
        near = np.zeros(len(P), bool)
        near[Q[(np.maximum(so, si * inner)[Q] > 0.012).any(1)].ravel()] = True
        near |= kind == TABBY                                 # the toga whole: what was left out in its folds was seen as teeth under his lifted arm
        for _ in range(2):
            near[Q[near[Q].any(1)].ravel()] = True
        keep = near[Q].all(1) & (True if kept is None else kept[Q].all(1))
        p, T, uv, N = wear.thin(P, Q[keep], uvq[keep], many, dear)
        if kind == TABBY:                                     # and with fewer corners they do it again
            p = apart(p, T, np.c_[uv, 0 * uv[:, :1]], rounds=250, step=0.004, say='toga as sent')
            N = wear.normals(p, T)
        far, i = cKDTree(P).query(p, k=4)
        a = 1 / (far + 1e-4)
        a /= a.sum(1, keepdims=True)
        q = Piece(p, T, uv, N, (w[i] * a[..., None]).sum(1), kind, (so[i] * a).sum(1))
        edge = cKDTree(P[rim]).query(p)[0] < 0.004
        print('CLOTH', kind, len(Q), 'squares, kept', int(keep.sum()), 'in', len(T), 'triangles')
        return wear.rimmed(q, lambda _: edge, kind)

    of, rest, at = t['of'], t['rest'], np.array(TUNIC_AT)
    flat = np.stack([at[of][:, None, 0] + rest[t['quads']][..., 0] * np.where(of == 0, 1, -1)[:, None], at[of][:, None, 1] - rest[t['quads']][..., 1]], -1)
    I, K = t['ids']                                           # noqa: E741
    wide = [np.flatnonzero(I[j] >= 0)[[0, -1]] for j in range(len(I))]
    d = max(j for j in range(len(I)) if I[j, 0] >= 0)
    nx, slit = int(t['nx']), round(made['slit'] / float(t['h']))
    rim_t = np.concatenate([I[0, nx - slit:nx + slit + 1], K[0, nx - slit:nx + slit + 1], *[A[:d + 1, c] for A in (I, K) for c in (0, -1)], I[-1, wide[-1][0]:wide[-1][1] + 1], K[-1, wide[-1][0]:wide[-1][1] + 1]])
    r, ids, idl = g['rest'], g['ids'], g['idl']
    bare = (X[:, 0] > 0.09) & (X[:, 0] < 0.36) & (X[:, 1] > np.where(X[:, 0] > 0.15, 0.20, 0.70) * size) & (X[:, 1] < 1.08 * size)      # below his left forearm one sees in between the toga's two ends
    on = r[:, :2] + np.where(r[:, 2:] > 0.5, LAP, AT)
    around = lambda A: np.concatenate([A[0], A[-1], A[:, 0], A[:, -1]])      # noqa: E731
    pieces = {
        'tunic': cloth(X, t['quads'], flat, sx, ix, 0.8 * (np.abs(rest[:, 0]) > 0.40 * broad), WX, MANY['tunic'], TWILL, rim_t[rim_t >= 0], bare | (-rest[:, 1] < SEEN * size) & ~((rest[:, 0] > 0.125 * size) & (rest[:, 1] < -0.045 * size) & of_front(t) & (cKDTree(M).query(X)[0] < 0.035) & (sx < 0.5))),      # on his left nothing of it is seen: there it only came through between the toga's folds
        'mantle': cloth(M, g['quads'], on[g['quads']], sm, im, 0.8, WM, MANY['toga'], TABBY, np.concatenate([around(ids), around(idl)[len(idl[0]) // 2:]])),
    }
    NV = np.concatenate([NB, np.zeros((len(V) - len(NB), 3))]) if len(NB) < len(V) else NB
    for k, s in enumerate('LR'):
        pieces['sandal' + s] = shoe(V, F, NV, skin & (share('foot.' + s, 'shin.' + s) > 0.5) & (V[:, 1] < 0.25), row('foot.' + s), k + 1)
    pieces['roll'] = roll(J)
    pieces['roll'].W = np.tile(row('hand.L'), (len(pieces['roll'].V), 1))
    every = cords(t, X, NX, WX, pieces['tunic'], made['slit'])
    spun = every[:2]                                          # round his neck and round the right sleeve: the others are under the toga
    pieces['cord'] = joined(spun)
    for n in ('sandalL', 'sandalR', 'roll', 'cord'):
        p = pieces[n]
        p.uv[:, 1] += DROP
        p.open = wear.sky(all_, p.V, p.N, 40, 0.4, 0.006)
        if n.startswith('sandal'):
            p.open = np.maximum(p.open, 0.24)                 # light goes back and forth between a shoe and the paving

    # his skin where it shows
    see = share('head', 'neck') > 0.02
    see |= (V[:, 1] > 1.43 * size) & (np.abs(V[:, 0]) < 0.115 * broad)
    see |= (V[:, 1] > 1.20 * size) & (np.abs(V[:, 0]) < 0.17 * broad) & (V[:, 2] > 0.0)
    see |= share('forearm.R', 'hand.R', 'forearm.L', 'hand.L') > 0.05
    arm = (share('upperarm.R', 'forearm.R', 'hand.R') > 0.3) & (np.linalg.norm(V - J['upperarm01.R'], axis=1) > 0.085 * size)      # so far up that the sleeve, which swings off it as he talks, does not show its end
    see |= arm | (V[:, 1] < 0.45 * size)
    see &= ~((V[:, 1] > 1.38 * size) & (V[:, 0] < -0.115 * broad) & (V[:, 0] > -0.30 * broad) & (share('forearm.R', 'hand.R', 'head', 'neck') < 0.02))      # on top of the shoulder that moves the tunic lies on him whatever he does
    see &= ~((share('foot.L', 'foot.R') > 0.5) & (V[:, 1] < 0.092))      # not what is in his shoes
    see &= skin
    under, i = cKDTree(X).query(V)                            # what is well under the tunic is drawn in a little, or it comes through as he talks
    a, c = np.abs(rest[i][:, 0]), -rest[i][:, 1]
    edge = np.minimum(np.hypot(np.maximum(a - made['slit'], 0), c), np.where(c < made['deep'], np.abs(rest[:, 0]).max() - a, 9))
    sink = 0.018 * smooth(edge, -0.008, 0.030) * (under < 0.06) * (V[:, 1] > 1.0 * size) * smooth(share('head', 'neck', 'upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R', 'hand.L', 'hand.R'), 0.5, 0.1)
    keep = see[F].all(1) & ((sb[F] > 0.015).any(1) | (arm | (share('forearm.L', 'hand.L') > 0.5))[F].all(1))
    print('SKIN squares', int(keep.sum()))
    G = given(fig, WX, X, wear.eased(t['act'], wear.edges(t['quads']), 10) + in_)
    G *= (smooth(np.linalg.norm(G, axis=1), 0.0008, 0.003) * smooth(cKDTree(M).query(X)[0], 0.008, 0.045))[:, None]      # what lies under the toga stays under it
    far, i = cKDTree(X).query(np.concatenate([pieces['tunic'].V, pieces['cord'].V]), k=3)
    a = 1 / (far + 1e-4)
    give = (G[i] * (a / a.sum(1, keepdims=True))[..., None]).sum(1)
    print('GIVES at most', np.linalg.norm(give, axis=1).max().round(3))
    for n, p in pieces.items():
        print(n, len(p.V), 'corners', len(p.T), 'triangles')
    threads = lines([q.line for q in spun], pieces['cord'].V, pieces['cord'].open, give[len(pieces['tunic'].V):])
    rows = {f'{n}.{k}': getattr(p, k) for n, p in pieces.items() for k in ('V', 'T', 'uv', 'N', 'W', 'kind', 'open')}
    np.savez_compressed(out + '/shape.npz', person=json.dumps(fig['person']), who='knot-a', room=1.0, sink=sink, give=give, names=names, skin=F[keep], skinT=b['FT'][keep], sb=sb, NB=NB, X=X, NX=NX, sx=sx, M=M, NM=NM, sm=sm, cut=json.dumps(made), ids=t['ids'], nx=t['nx'], h=t['h'], idg=ids, idl=idl, rest=r, hm=g['h'], **rows, **threads)


def painted(s, sheets):
    # the leather's, the papyrus's and the cords' column is as everybody has it
    col, high, sky, on, lean, wide, down, k = paint.cloths({q: v for q, v in s.items() if q not in ('M', 'NM')})
    h, w = high.shape
    Y, X = (np.mgrid[0:h, 0:w] + 0.5) / k
    cloud, fine = grain((h, w), 90, 40, seed=101), grain((h, w), 11, 5, seed=102)
    pick, end = grain((h, w), (1.6, 60), seed=103), grain((h, w), (60, 1.6), seed=104)
    left = X < SIDE
    on[left], high[left], col[left] = False, 0, np.where((Y > 1.33)[left][:, None], rgb(DUN), rgb(CREAM))      # what is not used costs nothing when it is of one colour
    # -- the tunic: the brown fleece as it came from the sheep, no stripe on it
    XX, NX, SX, H, nx, cut = s['X'], s['NX'], s['sx'], float(s['h']), int(s['nx']), json.loads(str(s['cut']))
    for side in (0, 1):
        far = nd.distance_transform_edt(s['ids'][side] < 0, return_distances=False, return_indices=True)
        I = s['ids'][side][far[0], far[1]]                    # noqa: E741
        c, t = TUNIC_AT[side]
        g = 1 if side == 0 else -1
        r = (slice(int((t - 0.008) * k), min(h, int((t + SEEN + 0.03) * k))), slice(max(0, int((c - cut['sleeve'] - 0.004) * k)), int((c + cut['sleeve'] + 0.004) * k)))
        a, b = (X[r] - c) * g, Y[r] - t
        i, j = b / H, a / H + nx
        at = lambda A: np.stack([nd.map_coordinates(A[..., q], [i, j], order=1, mode='nearest') for q in range(A.shape[-1])], -1)      # noqa: E731,B023
        p, n, o = at(XX[I]), unit(at(NX[I])), at(SX[I][..., None])[..., 0]
        wide[r], down[r], lean[r], sky[r], on[r] = at(np.gradient(XX[I], H, axis=1) * g), at(np.gradient(XX[I], H, axis=0)), n, o, True
        bar = nd.gaussian_filter1d(np.random.default_rng(31 + side).standard_normal(p.shape[0]), 2.4)[:, None]
        base = rgb(DUN) * (1 + 0.055 * cloud[r] + 0.050 * fine[r] + 0.020 * bar + 0.026 * pick[r] + 0.024 * end[r])[..., None]
        base = base * (1 + 0.05 * smooth(cloud[r], 0.2, 1.6)[..., None] * [1.0, 0.4, -0.2])      # some hanks redder
        pale = 0.34 * smooth(n[..., 1], 0.10, 0.85) + 0.16 * smooth(o, 0.55, 0.95) * smooth(fine[r] + cloud[r], -0.5, 1.5)      # forty summers under a colonnade: the shoulders bleached
        base = base * (1 - pale[..., None]) + rgb('#93805f') * pale[..., None]
        neck, cuff = np.hypot(np.maximum(np.abs(a) - cut['slit'], 0), b), np.where(b < cut['deep'] + 0.005, cut['sleeve'] - np.abs(a), 9)
        for d_, wd in ((neck, 0.0045), (cuff, 0.0050)):
            rope = smooth(d_, wd, wd * 0.75) * np.sqrt(np.clip(1 - ((d_ - wd / 2) / (wd / 2)) ** 2, 0, 1))
            high[r] += rope * (0.0008 + 0.0003 * np.cos(2 * math.pi * np.where(d_ is neck, a, b) / 0.0052))
            base *= (1 - 0.18 * np.exp(-((d_ - wd) / 0.0013) ** 2))[..., None]
        grease = 0.24 * np.exp(-(neck / 0.026) ** 2) + 0.16 * smooth(np.hypot((np.abs(a) - 0.43) / 0.07, (b - 0.26) / 0.08) + 0.1 * cloud[r], 1.0, 0.5)
        base *= (1 - grease)[..., None]
        fray = smooth(cuff, 0.010, 0.0) * smooth(grain(a.shape, (3, 1.2), seed=36 + side), 0.4, 1.4)
        base = base * (1 - 0.5 * fray[..., None]) + rgb('#a8977a') * 0.5 * fray[..., None]
        if side == 0:                                         # a square patch on the right shoulder where the toga does not hide it, in a browner wool, sewn on with big stitches
            u, v = a + 0.250, b - 0.120
            u, v = u + 0.09 * v, v - 0.09 * u
            q = np.maximum(np.abs(u) / 0.030, np.abs(v) / 0.034)
            own = smooth(q + 0.012 * fine[r], 1.0, 0.97)
            base = base * (1 - own[..., None]) + rgb('#5b4836') * (1 + 0.06 * fine[r] + 0.05 * end[r])[..., None] * own[..., None]
            seam = np.exp(-((q - 0.90) / 0.028) ** 2) * smooth(np.cos(2 * math.pi * np.where(np.abs(u) / 0.030 > np.abs(v) / 0.034, v, u) / 0.0085), -0.2, 0.3)
            base = base * (1 - 0.65 * seam[..., None]) + rgb('#a89878') * 0.65 * seam[..., None]
            high[r] += 0.0010 * own + 0.0006 * seam - 0.0007 * np.exp(-((q - 1.02) / 0.03) ** 2)
        col[r] = base
    # -- the toga and its first end
    hm, M, NM, sm, rest = float(s['hm']), s['M'], s['NM'], s['sm'], s['rest']
    for ids, (x0, y0), whole in ((s['idg'], (AT, AT), True), (s['idl'], LAP, False)):
        nu, nv = np.array(ids.shape) - 1
        deep = rest[ids[:, -1], 1]
        x1, y1 = nu * hm, deep.max()
        r = (slice(max(0, int((y0 - 0.008) * k)), min(h, int((y0 + y1 + 0.008) * k))), slice(max(0, int((x0 - 0.008) * k)), min(w, int((x0 + x1 + 0.008) * k))))
        a, b = X[r] - x0, Y[r] - y0
        d = np.interp(a, np.arange(nu + 1) * hm, deep)
        i, j = a / hm, b / d * nv
        P = M[ids]
        at = lambda A: np.stack([nd.map_coordinates(A[..., q], [i, j], order=1, mode='nearest') for q in range(A.shape[-1])], -1)      # noqa: E731,B023
        p, n, o = at(P), unit(at(NM[ids])), at(sm[ids][..., None])[..., 0]
        o = nd.gaussian_filter(o, (0.8 * hm * k, 1.7 * hm * k))  # known at every centimetre only: where a shade's edge ran slantwise over the rows it had steps, and was seen as teeth behind his left arm
        if whole:                                                # behind his left arm what is thrown over the shoulder folds over itself: no sun gets into that pleat, and what the shadow's map let in lay there in steps
            in_ = b - np.interp(a, (2.16, 2.19, 2.24, 2.26, 2.36, 2.42), (0.436, 0.444, 0.442, 0.436, 0.404, 0.400))
            o = o * (1 - 0.96 * smooth(in_, 0.062, 0.028) * smooth(in_, -0.028, -0.012) * smooth(a, 2.13, 2.18) * smooth(a, 2.47, 2.42))
        mine = b < d + 0.007
        dv = at(np.gradient(P, axis=1)) * (nv / d)[..., None]
        for A, v in ((wide, at(np.gradient(P, hm, axis=0))), (down, dv), (lean, n), (sky, o)):
            A[r] = np.where(mine[..., None] if A.ndim == 3 else mine, v, A[r])
        on[r] |= mine
        o = nd.gaussian_filter(o, 9)
        # white once, chalked for the holidays and washed at home: warm, clouded, greyer where it is handled
        bar = nd.gaussian_filter1d(np.random.default_rng(51).standard_normal(p.shape[1]), 1.8)[None] * (0.6 + 0.4 * smooth(cloud[r], -1.2, 0.6))
        base = rgb(CREAM) * (1 + 0.032 * cloud[r] + 0.026 * fine[r] + 0.011 * bar + 0.008 * pick[r] + 0.007 * end[r])[..., None]
        base = base * (1 - 0.050 * smooth(cloud[r] + 0.5 * fine[r], 0.3, 1.9)[..., None] * [0.4, 0.9, 1.7])
        chalk = 0.30 * smooth(o, 0.62, 0.98) * smooth(fine[r] + 0.6 * cloud[r], -0.4, 1.4)
        base = base * (1 - chalk[..., None]) + rgb('#cfc6b1') * chalk[..., None]
        grey = 0.10 * smooth(o, 0.45, 0.10)                   # what no fuller got out of the folds
        base = base * (1 - grey[..., None] * [0.8, 1.0, 1.25])
        edge = np.minimum(np.minimum(b, (d - b)), np.minimum(a, x1 - a) if whole else 9)
        band = smooth(edge + 0.0008 * fine[r], 0.0125, 0.0105)      # its selvedge, beaten closer
        rib = 0.5 + 0.5 * np.cos(2 * math.pi * np.where(np.minimum(b, d - b) < edge + 1e-9, a, b) / 0.0030)
        base *= (1 - band * (0.13 + 0.06 * rib))[..., None]
        high[r] += np.where(mine, band * (0.00025 + 0.00015 * rib) + 0.0006 * np.exp(-((edge - 0.0125) / 0.0010) ** 2), 0)
        # the lines it was folded along in the chest, and small creases every way
        up = np.zeros(a.shape)
        q = np.random.default_rng(66 + whole)
        for line in ((a - 0.62, b - 0.44, a - 1.86, b - 0.82) if whole else ()):
            fold = np.exp(-np.abs(line + 0.0014 * fine[r]) / 0.0034) * smooth(cloud[r], -1.4, 0.4)
            up += 0.0019 * fold
            base = base * (1 - 0.045 * fold[..., None])
        for _ in range(300 if whole else 60):
            cx, cy, way, long = q.uniform(0, x1), q.uniform(0, y1), q.uniform(0, math.pi), q.uniform(0.025, 0.11)
            ry, rx = [slice(max(0, int((c - long - z) * k)), max(1, int((c + long - z) * k))) for c, z in ((cy + y0, r[0].start / k), (cx + x0, r[1].start / k))]
            u, v = a[ry, rx] - cx, b[ry, rx] - cy
            along, off = u * math.cos(way) + v * math.sin(way), v * math.cos(way) - u * math.sin(way)
            up[ry, rx] += q.uniform(0.0006, 0.0018) * np.exp(-np.abs(off - q.uniform(-1.4, 1.4) * along ** 2) / 0.0036) * smooth(np.abs(along) / long, 1.0, 0.35)
        # paving dust: the round edge brushes the ground wherever he goes
        low = smooth(p[..., 1] + 0.05 * cloud[r] + 0.03 * fine[r], 0.55, 0.20)
        soil = 0.60 * low ** 1.5 + 0.25 * smooth(d - b, 0.030, 0.0) * smooth(p[..., 1], 0.8, 0.5)
        base = base * (1 - soil[..., None]) + rgb('#8b7759') * soil[..., None]
        if whole:
            # where hands have been: over the left forearm and along the breast's edge, greasy; and ink, for he wipes his pen there
            hand = smooth(b, 0.09, 0.0) * smooth(np.abs(a - 1.75), 0.45, 0.15) * (0.6 + 0.4 * smooth(fine[r], -1, 1))
            base = base * (1 - 0.13 * hand[..., None] * [0.8, 1.0, 1.4])
            for cx, cy, size_, much in ((1.655, 0.325, 0.0022, 0.55), (1.60, 0.352, 0.0016, 0.5), (1.78, 0.52, 0.0030, 0.40)):
                q_ = np.hypot(a - cx, b - cy) / size_ + 0.22 * fine[r]
                ink = much * smooth(q_, 1.15, 0.75) * 0.72 + 0.12 * much * smooth(q_, 2.0, 1.1)      # washed since: brown at its rim
                base = base * (1 - ink[..., None]) + rgb('#3d3530') * ink[..., None]
            # a tear near the round edge, drawn together again
            u, v = a - 1.42, b - (np.interp(1.42, np.arange(nu + 1) * hm, deep) - 0.24)
            u, v = u * 0.88 + v * 0.47, v * 0.88 - u * 0.47
            tear = np.exp(-((v + 0.0012 * np.sin(u * 160)) / 0.0011) ** 2) * smooth(np.abs(u), 0.036, 0.030)
            sew = smooth(np.cos(2 * math.pi * u / 0.0062), 0.1, 0.6) * smooth(np.abs(v), 0.0052, 0.0042) * smooth(np.abs(u), 0.036, 0.032)
            base = base * (1 - 0.35 * tear[..., None]) * (1 - 0.6 * sew[..., None]) + rgb('#8e7c5e') * 0.6 * sew[..., None]
            up += 0.0007 * sew - 0.0008 * tear + 0.0012 * np.exp(-(v / 0.012) ** 2) * np.cos(u * 420) * 0.3 * smooth(np.abs(u), 0.05, 0.02)
        high[r] += np.where(mine, up, 0)
        col[r] = np.where(mine[..., None], base, col[r])
    m = grain((h, w), (6, 16), seed=106) * 0.5 + grain((h, w), (16, 6), seed=107) * 0.5
    high += np.where(on, 0.0008 * np.exp(-(m / 0.35) ** 2) * smooth(cloud, -0.2, 1.2) + 0.00016 * grain((h, w), 4, seed=108), 0)

    # -- his shoes' uppers: one piece of soft leather, scuffed at the toe, dark where the foot sweats, cracked across the bend
    x0, y0, x1, y1 = UPPER[0] - 0.03, UPPER[1] + DROP - 0.004, UPPER[0] + UPPER[2] + 0.02, UPPER[1] + DROP + UPPER[3] + 0.004
    r = (slice(int(y0 * k), int(y1 * k)), slice(int(x0 * k), int(x1 * k)))
    t, v = (X[r] - UPPER[0]) / (UPPER[2] * 0.9), (Y[r] - UPPER[1] - DROP) / UPPER[3]      # heel to toe; round the foot, 0.5 on top
    z = t.shape
    over = np.exp(-((v - 0.5) / 0.26) ** 2)
    base = rgb(HIDE_) * (1 + 0.10 * grain(z, 1.1, seed=121) + 0.10 * grain(z, (4, 9), seed=122) + 0.11 * grain(z, 26, seed=123))[..., None]
    crack = np.exp(-(grain(z, (9, 1.5), seed=124) / 0.13) ** 2) * np.exp(-((t - 0.695) / 0.055) ** 2) * over
    toe = smooth(t + 0.03 * grain(z, 5, seed=125), 0.84, 0.99)
    scuff = np.clip(0.62 * toe + 0.35 * smooth(grain(z, (1.2, 9), seed=126), 1.3, 2.2) + 0.30 * smooth(np.abs(v - 0.5), 0.36, 0.47) * smooth(grain(z, 7, seed=127), -0.6, 1.0), 0, 0.85)[..., None]
    base = base * (1 - scuff) + rgb('#8b6a48') * scuff
    base = base * (1 - 0.45 * crack[..., None])
    dust = 0.50 * smooth(np.abs(v - 0.5), 0.30, 0.50) + 0.22 * smooth(grain(z, 12, 5, seed=128), 0.2, 1.7)
    col[r] = base * (1 - dust[..., None]) + rgb('#9c8a70') * dust[..., None]
    high[r] = 0.00022 * grain(z, 1.1, seed=121) - 0.0007 * crack
    # his roll is paler than the old man's, and has no red strip
    r = (slice(int((1.885 + DROP) * k), int((2.46 + DROP) * k)), slice(int((SIDE + 0.0) * k), w))
    red = r[0], slice(int((SIDE + 0.54) * k), int((SIDE + 0.67) * k))
    y = Y[red] - DROP
    tag = (y > 2.02) & (y < 2.07)
    col[red] = np.where(tag[..., None], rgb('#d2c4a0') * (1 + 0.05 * fine[red])[..., None], col[red])
    body = r[0], slice(int(SIDE * k), int((SIDE + 0.36) * k))
    col[body] = col[body] / rgb('#c9ab74') * rgb(PAPYRUS)
    if os.environ.get('GREY'):
        col[:] = rgb('#a5a5a5')
    saved(col, sheets + '/cloth.png')
    saved(paint.relief(s, None, high, sky, on, lean, wide, down, k), sheets + '/cloth-n.png')


def inked(b, sheets):
    """Ink where forty years of pens have left it: thumb, first and second finger of his right hand, in the creases and along the nails."""
    d = np.load(sheets + '/dressed.npz')
    V, T, uv = d['skin.V'], d['skin.T'], d['skin.uv']
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    sheet = opened(sheets + '/skin.png')
    n = len(sheet)
    much = np.zeros(sheet.shape[:2])
    q = np.random.default_rng(4)
    blot = grain(much.shape, 2.2, 6, seed=141)
    for f, how, reach in (('finger1', 0.55, 0.020), ('finger2', 0.80, 0.022), ('finger3', 0.62, 0.017)):
        a, c = J[f + '-2.R'], J[f + '-3.R']
        tip = c + (c - a) * 0.75
        near = np.linalg.norm(V[T].mean(1) - tip, axis=1)
        for i in np.flatnonzero(near < reach):
            t = uv[T[i]] * n
            x0, y0 = np.floor(t.min(0) - 1).astype(int).clip(0)
            x1, y1 = np.ceil(t.max(0) + 2).astype(int)
            much[y0:y1, x0:x1] = np.maximum(much[y0:y1, x0:x1], how * float(smooth(near[i], reach, reach * 0.35)) * q.uniform(0.7, 1.0))
    much = nd.gaussian_filter(much, 1.6) * smooth(blot, -0.6, 1.1)
    print('INK', int((much > 0.1).sum()), 'dots of skin')
    sheet = sheet * (1 - 0.72 * much[..., None]) + rgb('#2a2622') * 0.72 * much[..., None]
    saved(sheet, sheets + '/skin.png')


def main(data, skins, figure, body_, tunic_, toga_, out):
    sheets = out + '/sheets'
    os.makedirs(sheets, exist_ok=True)
    b = dict(np.load(body_))
    if os.environ.get('STEP') != 'paint':
        shaped(figure, b, np.load(tunic_), np.load(toga_), out)
    s = dict(np.load(out + '/shape.npz'))
    painted(s, sheets)
    skin_.main(data, skins, b, s, sheets, json.load(open(figure))['person'])
    if not os.environ.get('GREY'):
        inked(b, sheets)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
