# His own skin, his eyes and his hair, for paint.py: MakeHuman's old man's skin with the shaven scalp painted out, the lines of his years pressed in, laid out again without what the
# clothes cover; and where each lock of the beard and the fringe grows.
import json
import math
import os

import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import wear
from paint import SKIN_PX, frames, grain, laid, opened, rgb, saved, spread      # noqa: F401
from wear import smooth, unit

EYE_AT = (0.955, 0.955, 0.040)                               # the eye's round on the sheet, and half its size


def connected(FT, n):
    link = coo_matrix((np.ones(len(FT) * 3), (np.repeat(FT[:, 0], 3), FT[:, 1:].ravel())), shape=(n, n))
    return connected_components(link, directed=False)[1]


def landmarks(R):
    b = R[:13380]
    e = R[14598:14670]
    eye = (e.max(0) + e.min(0)) / 2
    front = b[(np.abs(b[:, 0]) < 0.02) & (b[:, 1] > eye[1] - 0.10)]
    nose = front[front[:, 2].argmax()]
    mouth = np.array([0.0, (R[15060:15128, 1].min() + R[14992:15060, 1].max()) / 2, 0.0])      # where his teeth meet
    mouth[2] = b[(np.abs(b[:, 0]) < 0.012) & (np.abs(b[:, 1] - mouth[1]) < 0.01)][:, 2].max()
    under = b[(np.abs(b[:, 0]) < 0.012) & (b[:, 2] > mouth[2] - 0.028) & (b[:, 1] < mouth[1]) & (b[:, 1] > mouth[1] - 0.08)]
    chin = under[under[:, 1].argmin()]
    head = b[b[:, 1] > mouth[1]]
    ear = head[head[:, 0] > head[:, 0].max() - 0.010].mean(0)
    crown = head[head[:, 1].argmax()]
    return dict(eye=eye, r=float((e.max(0) - e.min(0)).max() / 2), nose=nose, mouth=mouth, chin=chin, ear=ear, crown=crown)


def main(data, image, b, s, out):
    F, FT = s['skin'], s['skinT']
    lab = connected(FT, len(b['uv']))[FT[:, 0]]                # the mouth's inside and the eyes' are nobody's to see
    dim = (s['sb'][F].mean(1) < 0.16) & (b['W'][F][..., list(b['names']).index('head')].mean(1) > 0.5)      # only in his head: a covered forearm is dim too, and his hand is on it
    keep = np.array([dim[lab == i].mean() < 0.6 for i in range(lab.max() + 1)])[lab]
    print('UNSEEN', int((~keep).sum()))
    F, FT = F[keep], FT[keep]
    R, V, N, W, uv = b['rest'], b['V'], s['NB'], b['W'].astype(float), b['uv'].copy()
    V = V - N * s['sink'][:, None]
    uv[:, 1] = 1 - uv[:, 1]
    names = list(b['names'])
    m = landmarks(R)
    print({k: np.round(v, 3).tolist() for k, v in m.items()})
    eye, nose, mouth, chin, ear, crown = (m[k] for k in ('eye', 'nose', 'mouth', 'chin', 'ear', 'crown'))
    T3, U3 = wear.tris(F), wear.tris(FT)
    head = W[:, names.index('head')]

    # -- his skin on its own sheet, every texel knowing where on him it is
    img = opened(image)
    n = img.shape[0]
    corner = np.arange(len(T3) * 3).reshape(-1, 3)
    G, B = laid(uv[U3].reshape(-1, 2), corner, n, n, 2.0)
    on = G >= 0
    g, w = G[on], B[on]
    at = lambda A: (A[T3[g]] * w.reshape(-1, 3, *[1] * (A.ndim - 1))).sum(1)      # noqa: E731
    P, NN, ish = at(R), unit(at(N)), at(head)
    x, y, z = P.T
    col = img[on].copy()
    cloud, fine, tiny = [grain((n, n), *q, seed=i)[on] for i, q in enumerate(((60, 30), (9, 4), (1.2,)), 31)]
    # bald: what was shaven has the brow's skin
    brow = (np.abs(x) < 0.035) & (y > eye[1] + 0.028) & (y < eye[1] + 0.048) & (z > eye[2] - 0.02)
    tone = np.median(col[brow], axis=0)
    face = smooth(z, ear[2] + 0.022, ear[2] + 0.048) * smooth(y, eye[1] + 0.062, eye[1] + 0.040)
    low = smooth(y, ear[1] - 0.075, ear[1] - 0.115)                                 # the nape under the hair
    lobe = np.exp(-(((np.abs(x) - ear[0]) / 0.016) ** 2 + ((y - ear[1]) / 0.040) ** 2 + ((z - ear[2]) / 0.030) ** 2)) > 0.30
    bare = np.clip(1 - np.maximum(np.maximum(face, low), lobe), 0, 1) * smooth(ish, 0.3, 0.7)
    fill = tone * (1 + 0.035 * cloud + 0.030 * fine + 0.012 * tiny)[:, None] * (1 - 0.05 * smooth(cloud, 0, 1.5)[:, None] * [0, 1, 1])
    spots = smooth(grain((n, n), 4.5, 2.5, seed=40)[on] + 0.5 * cloud, 1.5, 2.6) * smooth(y, eye[1] + 0.01, eye[1] + 0.06)
    fill = fill * (1 - 0.24 * spots[:, None] * [0.6, 1.0, 1.15])
    col = col * (1 - bare[:, None]) + fill * bare[:, None]
    # out of doors all his life: browner and redder, the crown, the nose, the ears and the cheeks most, less under the brow and the chin
    col = col * [0.75, 0.75, 0.74]
    ball = lambda c, r: np.exp(-(((np.abs(x) - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2))      # noqa: E731
    red = 0.75 * ball((0, nose[1], nose[2]), (0.018, 0.018, 0.022)) + 0.55 * ball((0.040, nose[1] + 0.005, nose[2] - 0.035), (0.020, 0.020, 0.03)) + 0.5 * lobe + 0.20 * smooth(y, eye[1] + 0.05, crown[1])
    hands = at(W[:, [names.index(q) for q in ('hand.L', 'hand.R')]].sum(1))
    feet = at(W[:, [names.index(q) for q in ('foot.L', 'foot.R')]].sum(1))
    red = np.clip(red + 0.22 * hands, 0, 1) * (0.75 + 0.25 * smooth(fine, -1, 1))
    col *= 1 - red[:, None] * np.array([0.02, 0.13, 0.13])
    veins = smooth(np.abs(grain((n, n), 5, seed=41)[on]), 0.10, 0.02) * (ball((0.034, nose[1] + 0.004, nose[2] - 0.028), (0.016, 0.014, 0.03)) + ball((0, nose[1], nose[2]), (0.014, 0.012, 0.02)))
    col *= 1 - 0.16 * veins[:, None] * [0.3, 1.0, 0.9]
    dusty = feet * smooth(P[:, 1], 0.12, 0.01) * (0.35 + 0.65 * smooth(fine + cloud, -1, 1.2))
    col = col * (1 - 0.50 * dusty[:, None]) + rgb('#8d7758') * 0.50 * dusty[:, None]

    # -- what is pressed into it, metres
    lum = np.zeros((n, n))
    lum[on] = img[on] @ [0.3, 0.6, 0.1]
    fuzzy = lambda s_: nd.gaussian_filter(lum, s_) / np.maximum(nd.gaussian_filter(on.astype(float), s_), 1e-3)      # noqa: E731
    lines = ((lum - fuzzy(5)) / np.maximum(fuzzy(5), 0.1))[on] * (1 - bare)
    high = 0.0042 * np.clip(nd.gaussian_filter(np.where(on, lum - fuzzy(5), 0), 0.8)[on], -0.10, 0.06) * (1 - bare)
    before = smooth(z, eye[2] - 0.03, eye[2] - 0.005)
    wob = 0.0022 * np.sin(x * 95 + 0.6) + 0.0014 * np.sin(x * 190 + 2.0)
    crease = np.zeros(len(x))
    for i, (h, deep) in enumerate(((0.0290, 0.55), (0.0385, 0.95), (0.0480, 1.0), (0.0575, 0.70), (0.0655, 0.35))):
        d = y - (eye[1] + h - 1.6 * x ** 2 * (1 + 0.4 * i) + wob * (1 if i % 2 else -0.7))
        crease = np.maximum(crease, deep * np.exp(-(d / 0.00115) ** 2) * smooth(np.abs(x), 0.050 - 0.004 * i, 0.026) * (0.55 + 0.45 * smooth(np.sin(x * 130 + i * 2.1), -0.9, 0.2)))
    for sg in (-1, 1):
        crease = np.maximum(crease, 0.9 * np.exp(-((x - sg * (0.0065 + 0.10 * (y - eye[1] - 0.018))) / 0.0011) ** 2) * smooth(y, eye[1] + 0.008, eye[1] + 0.016) * smooth(y, eye[1] + 0.038, eye[1] + 0.026))
    crease *= before
    q = np.stack([np.abs(x) - eye[0] - 0.017, y - eye[1] + 0.002], 1)
    far, a = np.hypot(*q.T), np.arctan2(q[:, 1], np.maximum(q[:, 0], 1e-5))
    crow = np.maximum(0, np.cos(a * 8.0 + 0.5 + 26 * far + 0.5 * np.sin(far * 420))) ** 7 * smooth(far, 0.004, 0.009) * smooth(far, 0.022, 0.009) * (q[:, 0] > 0) * smooth(z, ear[2] + 0.02, ear[2] + 0.05)
    crease = np.maximum(crease, 0.75 * crow)
    neck = smooth(y, chin[1] - 0.004, chin[1] - 0.020) * smooth(y, chin[1] - 0.17, chin[1] - 0.12)
    for i, h in enumerate((0.036, 0.061, 0.090)):
        d = y - (chin[1] - h + 0.30 * (z - eye[2]) + 0.003 * np.sin(x * 60 + i * 2))
        crease = np.maximum(crease, 0.8 * np.exp(-(d / 0.0014) ** 2) * neck * smooth(z, ear[2] - 0.03, ear[2] + 0.01))
    high -= 0.00085 * crease
    high += 0.00012 * grain((n, n), (2.5, 6), (6, 2.5), seed=42)[on]
    col *= (1 - 0.26 * crease)[:, None] ** [0.8, 1.0, 1.05]
    # lashes and the lids' edge; and the shade of hair not yet grown out on the lip, the cheeks and round the back
    lid = np.exp(-(((np.abs(x) - eye[0]) / 0.0165) ** 2 + ((y - eye[1]) / 0.0075) ** 2) ** 2) * smooth(z, eye[2] - 0.004, eye[2] + 0.004)
    col *= 1 - 0.16 * lid[:, None] * [0.7, 1.0, 1.0]
    grey = np.maximum(beard(x, y, z, m), 0.85 * fringe(x, y, z, m))
    dots = smooth(tiny + 0.4 * fine, -0.4, 1.0)
    col = col * (1 - (0.55 * grey * (0.5 + 0.5 * dots))[:, None]) + rgb('#a39a8c') * (0.55 * grey * (0.5 + 0.5 * dots))[:, None]
    shine = 0.36 + 0.24 * smooth(y, eye[1] + 0.02, crown[1] - 0.02) * smooth(ish, 0.4, 0.8) + 0.24 * ball((0, nose[1], nose[2]), (0.014, 0.016, 0.02)) - 0.18 * grey - 0.25 * dusty
    lips = ball((0, mouth[1], mouth[2]), (0.024, 0.0075, 0.02))
    shine += 0.10 * lips
    C, H, S = np.zeros((n, n, 3)), np.zeros((n, n)), np.zeros((n, n))
    C[on], H[on], S[on] = col, high, np.clip(shine, 0, 1)
    spread(C, on, 6)
    spread(H, on, 6)
    spread(S, on, 6)

    # -- laid out again: only what is seen, the head the largest
    part = connected(FT, len(uv))[FT[:, 0]]
    share = lambda f, *q: W[f][:, [names.index(i) for i in q]].sum(1).mean()      # noqa: E731
    boxes = []
    for i in np.unique(part):
        f = np.unique(F[part == i])
        t = np.unique(FT[part == i])
        size = 1.0 if share(f, 'head') > 0.4 else 0.85 if share(f, 'hand.L', 'hand.R') > 0.5 else 0.62 if share(f, 'foot.L', 'foot.R') > 0.5 else 0.5
        boxes.append([i, uv[t].min(0) * n - 2, uv[t].max(0) * n + 2, size, (part == i).sum()])
        print('ISLAND', i, boxes[-1][4], np.round(boxes[-1][2] - boxes[-1][1]).tolist(), size)
    px = SKIN_PX
    k = 0.80
    while True:                                                # shelves, the tallest first, turned on their side where that is lower
        spots, X, Y, high_, ok = {}, 2, 2, 0, True
        for i, a_, b_, size, _ in sorted(boxes, key=lambda q: -max(q[2] - q[1]) * q[3]):
            wh = (b_ - a_) * size * k + 4
            turn = wh[1] > wh[0] and wh[1] > 0.5 * px
            ww, hh = (wh[1], wh[0]) if turn else wh
            if X + ww > px - 2:
                X, Y, high_ = 2, Y + high_, 0
            if X + ww > px - 2 or Y + hh > px - 2 - (100 if X + ww > px - 100 else 0):
                ok = False
                break
            spots[i] = (X, Y, turn, size * k, a_)
            X, high_ = X + ww, max(high_, hh)
        if ok:
            break
        k *= 0.97
    print('LAID at', round(k, 3))
    new = np.zeros_like(uv)
    sheet, hs, ss, full = np.zeros((px, px, 3)), np.zeros((px, px)), np.full((px, px), 0.4), np.zeros((px, px), bool)
    for i, a_, b_, size, _ in boxes:
        x0, y0, turn, kk, _ = spots[i]
        t = np.unique(FT[part == i])
        q = (uv[t] * n - a_) * kk + 2
        new[t] = (q[:, ::-1] if turn else q) + [x0, y0]
        wh = np.ceil((b_ - a_) * kk + 4).astype(int)
        yy, xx = np.mgrid[0:wh[1], 0:wh[0]]
        u_, v_ = (xx + 0.5 - 2) / kk + a_[0] - 0.5, (yy + 0.5 - 2) / kk + a_[1] - 0.5
        soft = 0.42 / kk if kk < 1 else 0
        take = lambda A: nd.map_coordinates(nd.gaussian_filter(A, soft) if soft else A, [v_, u_], order=1, mode='nearest')      # noqa: E731
        c = np.stack([take(C[..., j]) for j in range(3)] + [take(H), take(S), take(on.astype(float))], -1)
        if turn:
            c = c.transpose(1, 0, 2)
        r = (slice(int(y0), int(y0) + c.shape[0]), slice(int(x0), int(x0) + c.shape[1]))
        c = c[:sheet[r].shape[0], :sheet[r].shape[1]]
        sheet[r], hs[r], ss[r], full[r] = c[..., :3], c[..., 3] * 1.0, c[..., 4], c[..., 5] > 0.02
    new /= px
    spread(sheet, full, 8)
    # relief on the new sheet: how many metres a texel is, by the triangles
    tri, tt = wear.tris(F), wear.tris(FT)
    G, B = laid(new[tt].reshape(-1, 2), np.arange(len(tt) * 3).reshape(-1, 3), px, px, 2.0)
    g_ = np.where(G >= 0, G, 0)
    area = np.linalg.norm(np.cross(R[tri[:, 1]] - R[tri[:, 0]], R[tri[:, 2]] - R[tri[:, 0]]), axis=1)
    d1, d2 = new[tt[:, 1]] - new[tt[:, 0]], new[tt[:, 2]] - new[tt[:, 0]]
    step = np.sqrt(area / np.maximum(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]), 1e-12)) / px
    step = np.clip(step, 1e-5, 0.01)[g_]
    gy, gx = np.gradient(hs)
    lean = np.stack([-gx / step, -gy / step], -1).clip(-0.8, 0.8)
    lean[G < 0] = 0
    # the eye: white with its vessels, a grey-blue ring of fibres with a dark rim, the hole
    ex, ey, half = EYE_AT
    r = (slice(int((ey - half) * px), int((ey + half) * px)), slice(int((ex - half) * px), int((ex + half) * px)))
    yy, xx = np.mgrid[r]
    q = np.stack([(xx + 0.5) / px - ex, (yy + 0.5) / px - ey], -1) / half
    d, a = np.hypot(q[..., 0], q[..., 1]), np.arctan2(q[..., 1], q[..., 0])
    iris = 0.300                                               # of the round, whose edge is 105 degrees off the middle
    white = rgb('#a99f92') * (1 - 0.20 * smooth(d, 0.45, 0.8)[..., None] * [0.2, 1.0, 1.0]) * (1 - 0.10 * smooth(np.sin(a * 13 + 3 * np.sin(d * 14)), 0.93, 1.0) * smooth(d, 0.36, 0.5))[..., None]
    fib = 0.5 + 0.5 * np.sin(a * 46 + 2 * np.sin(a * 7)) * smooth(d, 0.07, 0.16)
    ir = rgb('#5d7480') * (0.62 + 0.55 * fib)[..., None] * (1 - 0.70 * smooth(d, iris * 0.80, iris * 0.98)[..., None]) + rgb('#9a7a4a') * (0.30 * np.exp(-((d - 0.13) / 0.035) ** 2))[..., None]
    eyes = np.where((d < iris)[..., None], ir, white)
    blend = smooth(d, iris * 0.93, iris * 1.07)[..., None]
    eyes = np.where((np.abs(d - iris) < iris * 0.07)[..., None], ir * (1 - blend) + white * blend, eyes)
    eyes = eyes * (1 - 0.96 * smooth(d, 0.115, 0.095)[..., None])
    sheet[r], ss[r], lean[r] = eyes, 0.93, 0
    saved(sheet, out + '/skin.png')
    saved(np.dstack([0.5 + 0.5 * lean, ss]), out + '/skin-n.png')

    # -- corners: one for each place on the sheet
    P2, Q2, U2 = wear.rounded(V, F, new, FT)
    T2 = np.concatenate([Q2[:, [0, 1, 2]], Q2[:, [0, 2, 3]]])
    N2 = wear.normals(P2, T2)
    old = np.unique(F)
    far, i = cKDTree(V[old]).query(P2, k=4)
    a = 1 / (far + 1e-4)
    a /= a.sum(1, keepdims=True)
    W2, S2 = (W[old][i] * a[..., None]).sum(1), (s['sb'][old][i] * a).sum(1)
    near = cKDTree(P2)
    main_ = lambda *q: W2[Q2][..., [names.index(i) for i in q]].sum((1, 2)) / 4      # noqa: E731
    head_, hands_, feet_ = main_('head') > 0.5, main_('hand.L', 'hand.R') > 0.5, main_('foot.L', 'foot.R') > 0.5
    parts = []
    for on_, many in ((head_, 5400), (hands_, 3400), (feet_, 1300), (~(head_ | hands_ | feet_), 2200)):
        for _ in range(2):                                    # two rows over into the next: thinned each by itself, they gaped where they met
            touched = np.zeros(len(P2), bool)
            touched[Q2[on_]] = True
            on_ = on_ | touched[Q2].any(1)
        fv = np.unique(Q2[on_])
        to = np.zeros(len(P2), int)
        to[fv] = np.arange(len(fv))
        p, t, u_, _ = wear.thin(P2[fv], to[Q2[on_]], U2[on_], many)
        i = near.query(p)[1]
        parts.append(wear.Piece(p, t, u_, N2[i], W2[i], 0, np.clip(S2[i], 0, 1)))
    skin_ = wear.joined(parts)
    M = b['JM'][list(b['jnames']).index('head')]
    own = np.tile(np.eye(len(names))[names.index('head')], (1, 1))
    skull = wear.tree((V[:13380], F))
    pieces = [skin_]
    for sg in (1, -1):
        c = np.array([sg * eye[0], eye[1], eye[2]])
        rows, sides = 11, 20
        th = np.radians(np.linspace(0, 105, rows))
        ph = np.linspace(0, 2 * math.pi, sides + 1)
        look = wear.unit(np.array([0.0, -0.03, 1.0]))
        right = wear.unit(np.cross([0, 1.0, 0], look))
        up = np.cross(look, right)
        D = np.stack([look * math.cos(t) + (right * math.cos(p) - up * math.sin(p)) * math.sin(t) for t in th for p in ph])
        rr = m['r'] * 0.985 + 0.0007 * np.exp(-(np.repeat(th, sides + 1) / math.radians(28)) ** 4)
        q = c + D * rr[:, None]
        uv_ = np.stack([[ex + half * t / th[-1] * math.cos(p), ey + half * t / th[-1] * math.sin(p)] for t in th for p in ph])
        I = np.arange(rows * (sides + 1)).reshape(rows, -1)   # noqa: E741
        A, B_, C_, D_ = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
        T = np.concatenate([np.stack([A, B_, C_], 1), np.stack([A, C_, D_], 1)])
        area_ = np.linalg.norm(np.cross(q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]]), axis=1)
        T = T[area_ > 1e-10]
        f = np.cross(q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]])
        over = (f * D[T].sum(1)).sum(1) < 0
        T[over] = T[over][:, ::-1]
        q, D = np.c_[q, np.ones(len(q))] @ M[:3].T, D @ M[:3, :3].T
        o = wear.sky(skull, q, D, 48, 0.06, 0.0004)
        pieces.append(wear.Piece(q, T, uv_, D, np.tile(own, (len(q), 1)), 6, np.clip(0.30 + 0.9 * o, 0, 1)))
    whole = wear.joined(pieces)
    hair_ = locks(R, V, N, F, M, m)
    np.savez_compressed(out + '/dressed.npz', names=names, **{'skin.' + q: getattr(whole, q) for q in ('V', 'T', 'uv', 'N', 'W', 'kind', 'open')}, **{'hair.' + q: v for q, v in hair_.items()})
    print('SKIN', len(whole.V), 'corners', len(whole.T), 'triangles; locks', len(hair_['root']))


def beard(x, y, z, m):
    """Where his beard grows, 0 to 1."""
    ear, mouth, nose, chin = m['ear'], m['mouth'], m['nose'], m['chin']
    ax = np.abs(x)
    t = np.clip((z - ear[2] - 0.012) / (mouth[2] - 0.020 - ear[2] - 0.012), 0, 1)
    top = (ear[1] + 0.004) * (1 - t) ** 1.6 + (mouth[1] + 0.006) * (1 - (1 - t) ** 1.6)      # the cheek's line, hollow
    grown = smooth(y, top + 0.004, top - 0.005) * smooth(z, ear[2] + 0.010, ear[2] + 0.019) * smooth(y, chin[1] - 0.040, chin[1] - 0.022)
    lip = smooth(np.abs(y - mouth[1] - 0.0105 + 0.25 * np.maximum(0, ax - 0.014)), 0.0085, 0.0060) * smooth(ax, 0.036, 0.029) * smooth(z, mouth[2] - 0.035, mouth[2] - 0.022)
    open_ = smooth(np.hypot(ax / 0.0290, (y - mouth[1] + 0.001) / 0.0082), 1.12, 0.95) * smooth(z, mouth[2] - 0.03, mouth[2] - 0.02)
    under = smooth(np.hypot((ax - 0.0165) / 0.0085, (y - mouth[1] + 0.0125) / 0.0055), 1.0, 0.7) * 0.6      # and hardly any beside the tuft under the lip
    return np.clip(np.maximum(grown, lip) * (1 - open_) * (1 - under), 0, 1)


def fringe(x, y, z, m):
    """And his hair: from ear to ear round the back."""
    ear, eye = m['ear'], m['eye']
    ax = np.abs(x)
    top = eye[1] + 0.034 + 0.010 * smooth(z, ear[2] - 0.03, ear[2] - 0.09)
    k = smooth(y, top + 0.008, top - 0.008) * smooth(z, ear[2] + 0.030, ear[2] + 0.016) * smooth(y, ear[1] - 0.062, ear[1] - 0.045)
    k = k * np.where(z > ear[2] + 0.002, smooth(y, ear[1] - 0.012, ear[1] + 0.002), 1)
    pinna = (((ax - ear[0]) / 0.013) ** 2 < 1) & (((y - ear[1]) / 0.038) ** 2 + ((z - ear[2]) / 0.026) ** 2 < 1)
    return k * ~pinna


def locks(R, V, N, F, M, m):
    """Each lock by three points, how wide it is, which way its flat lies, and what sort it is: 0 beard, 1 moustache, 2 fringe, 3 brow."""
    q = np.random.default_rng(77)
    T = wear.tris(F)
    T = T[(R[T][..., 1] > m['chin'][1] - 0.06).all(1)]
    A = np.linalg.norm(np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]]), axis=1) / 2
    pick = q.choice(len(T), 90000, p=A / A.sum())
    a, b = q.random((2, len(pick)))
    flip = a + b > 1
    a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
    w = np.stack([1 - a - b, a, b], 1)
    NR = wear.normals(R[:13380], wear.tris(F))
    P, D = (R[T[pick]] * w[..., None]).sum(1), unit((NR[T[pick]] * w[..., None]).sum(1))
    x, y, z = P.T
    sg = np.sign(x)
    mouth, nose, chin, eye, ear = m['mouth'], m['nose'], m['chin'], m['eye'], m['ear']
    is_lip = (y > mouth[1] + 0.002) & (np.abs(x) < 0.036) & (z > mouth[2] - 0.035)
    t = np.clip((np.abs(x) - 0.012) / 0.036, 0, 1)
    arch = eye[1] + 0.0205 + 0.0055 * np.sin(2.3 * t) - 0.0075 * t ** 3
    brow = np.exp(-((y - arch) / 0.0034) ** 2) * (np.abs(x) > 0.010) * (np.abs(x) < 0.049) * (z > eye[2] - 0.02)
    dens = [beard(x, y, z, m) * ~is_lip, beard(x, y, z, m) * is_lip, fringe(x, y, z, m), brow]
    many = [1050, 230, 640, 190]
    out = {k: [] for k in ('root', 'mid', 'tip', 'side', 'wide', 'sort', 'up')}
    for sort, (d, n) in enumerate(zip(dens, many)):
        i = np.flatnonzero(d > q.random(len(d)) * 1.0 + 0.02)
        # evenly: of what fell there, those that keep furthest from each other
        chosen = [i[0]]
        far = np.linalg.norm(P[i] - P[i[0]], axis=1)
        for _ in range(min(n, len(i)) - 1):
            j = far.argmax()
            chosen.append(i[j])
            far = np.minimum(far, np.linalg.norm(P[i] - P[i[j]], axis=1))
        c = np.array(chosen)
        p, u, s_ = P[c], D[c], sg[c]
        k = len(c)
        r = lambda lo, hi: q.uniform(lo, hi, k)[:, None]      # noqa: E731
        o = np.ones(k)
        if sort == 0:
            way = np.stack([0.25 * p[:, 0] / 0.05, -1.0 * o, 0.30 * smooth(p[:, 2], ear[2], mouth[2])], 1)
            tall = 0.020 + 0.022 * smooth(p[:, 1], mouth[1] + 0.01, chin[1] + 0.005) * smooth(np.abs(p[:, 0]), 0.055, 0.015)
            long, lift, wide, curl = tall[:, None] * r(0.8, 1.25), r(0.15, 0.40), r(0.0048, 0.0078), r(-0.5, 0.5)
        elif sort == 1:
            way = np.stack([s_ * (0.35 + 0.9 * smooth(np.abs(p[:, 0]), 0, 0.02)), -1.0 * o, 0.25 * o], 1)
            long, lift, wide, curl = r(0.012, 0.019), r(0.22, 0.42), r(0.0040, 0.0060), r(-0.3, 0.3)
        elif sort == 2:
            way = np.stack([0 * o, -1.0 * o, -0.75 * smooth(p[:, 2], ear[2] - 0.07, ear[2])], 1)
            long, lift, wide, curl = r(0.024, 0.040), r(0.12, 0.40), r(0.0075, 0.0115), r(-0.55, 0.55)
        else:
            tt = np.clip((np.abs(p[:, 0]) - 0.012) / 0.036, 0, 1)
            way = np.stack([s_ * (0.55 + 0.6 * tt), 0.75 - 1.15 * tt, 0.2 * o], 1)
            long, lift, wide, curl = r(0.0080, 0.0125), r(0.15, 0.40), r(0.0015, 0.0025), r(-0.3, 0.3)
        thick = 0.45 + 0.55 * smooth(d[c], 0.15, 0.85)[:, None]      # short and thin where it begins
        long, wide = long * thick, wide * (0.5 + 0.5 * thick)
        way = way + 0.20 * q.standard_normal((k, 3))
        way = unit(way - u * np.minimum((way * u).sum(1, keepdims=True), 0))      # along the skin, or straight off it where that looks down, under the chin
        across = unit(np.cross(u, way) + [1e-3, 0, 0])
        lifted = unit(way + u * lift)
        root = p - u * 0.0012
        mid = root + lifted * long * 0.5 + u * long * 0.10 + across * curl * long * 0.25
        tip = root + unit(way + u * lift * 0.55 + np.array([0, -0.35, 0]) * (sort != 3)) * long + across * curl * long * 0.10
        for name, v in (('root', root), ('mid', mid), ('tip', tip)):
            out[name].append(np.c_[v, o] @ M[:3].T)
        twist = r(-0.6, 0.6)
        out['side'].append(unit(across + u * twist) @ M[:3, :3].T)
        out['up'].append(u @ M[:3, :3].T)
        out['wide'].append(wide[:, 0])
        out['sort'].append(np.full(k, sort))
    return {k: np.concatenate(v) for k, v in out.items()}
