# What the dealer has that nobody else has (shape.py's first lines say how it is called): a heavy purse that hangs by its thongs from his left fist, a gold ring, closed shoes in the place of sandals, and
# the dye of his mantle, which paint.py knows only in the old man's red.
import math

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

import shoe as shoes
from paint import grain, rgb
from shape import BRONZE, DROP, HIDE, SIDE, TUNIC_AT, held
from wear import TAU, Piece, joined, normals, rod, smooth, tris, unit

PURSE, THONG, GOLD = ((SIDE + 0.02, 2.14), (0.40, 0.17)), ((SIDE + 0.45, 2.14), (0.30, 0.030)), ((SIDE + 0.45, 2.20), (0.30, 0.040))      # where each lies on the sheet, in the book roll's place, for he has none
Y = np.array([0, 1.0, 0])
# The bag's outline: how far out, how high over its neck
BAG = np.array([(0.0230, 0.0250), (0.0165, 0.0170), (0.0115, 0.0070), (0.0100, 0.0000), (0.0125, -0.0060), (0.0215, -0.0150), (0.0320, -0.0300), (0.0395, -0.0500), (0.0430, -0.0720), (0.0405, -0.0900), (0.0310, -0.1040), (0.0160, -0.1120), (0.0008, -0.1140)])


def soft(P, n, times=1.3):
    """A line through P with n corners, its bends rounded."""
    t, P = np.linspace(0, len(P) - 1, n), np.asarray(P, float)
    return np.stack([nd.gaussian_filter1d(np.interp(t, np.arange(len(P)), P[:, c]), times, mode='nearest') for c in range(3)], 1)


def purse(J):
    """It hangs straight down from where the fist is closed: pleats at the neck, coins that push the hide out below."""
    q = np.random.default_rng(12)
    c, way, _ = held(J, 'L')
    low = c - way * np.sign(way[1]) * 0.046                   # where the thongs come out under the little finger
    n = unit((J['finger3-1.L'] - J['wrist.L']) * [1, 0, 1])
    s = np.cross(Y, n)
    top = low - Y * 0.052
    sides, rows = 44, 34
    fine = np.linspace(0, len(BAG) - 1, rows)
    r, y = [np.interp(fine, np.arange(len(BAG)), BAG[:, k]) for k in (0, 1)]
    r = nd.gaussian_filter1d(r, 0.8, mode='nearest')
    th = np.linspace(0, TAU, sides + 1)
    pleat = np.cos(11 * th + 0.8 * np.sin(2 * th + 1)) + 0.4 * np.cos(6 * th + 2)
    deep = 0.23 * smooth(y, -0.040, -0.006) + 0.045 * smooth(y, -0.080, -0.035)
    dents = nd.gaussian_filter(q.standard_normal((rows, sides)), (2.6, 3.2), mode=('nearest', 'wrap'))
    dents = np.c_[dents, dents[:, :1]] / dents.std() * 0.0026 * smooth(y, -0.010, -0.045)[:, None]
    R = r[:, None] * (1 + deep[:, None] * pleat) + dents * smooth(y, -0.114, -0.100)[:, None]
    V = top + (np.cos(th) * R)[..., None] * s + (np.sin(th) * R * 0.78)[..., None] * n + (y[:, None] + 0.0015 * np.sin(2 * th + 1))[..., None] * Y
    I = np.arange(rows * (sides + 1)).reshape(rows, -1)       # noqa: E741
    a, b, c_, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    T = np.concatenate([np.stack([a, c_, b], 1), np.stack([a, d, c_], 1)])
    P = V.reshape(-1, 3)
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (f * (P[T].mean(1) - top + 0.05 * Y)).sum() < 0:
        T = T[:, ::-1]
    uv = np.stack(np.broadcast_arrays(PURSE[0][0] + PURSE[1][0] * th / TAU, PURSE[0][1] + PURSE[1][1] * (0.0250 - y[:, None]) / 0.1390), -1).reshape(-1, 2)
    N = Piece(P, T, uv).N.reshape(rows, -1, 3)
    N[:, 0] = N[:, -1] = unit(N[:, 0] + N[:, -1])
    parts = [Piece(P, T, uv, N.reshape(-1, 3))]
    turn = np.linspace(0, 3.1 * TAU, 72)                      # the thong: three times round its neck, and two strands up into the fist
    parts.append(rod(top + np.outer(np.cos(turn), s) * 0.0122 + np.outer(np.sin(turn), n) * 0.0098 + np.outer(np.linspace(0.0048, -0.0048, 72), Y), 0.0017, *THONG, 6))
    up = way * np.sign(way[1])
    for g, out in ((-1, 0.0022), (1, 0.0026)):
        parts.append(rod(soft([top + s * g * 0.011 + n * 0.002, top + s * g * 0.009 + Y * 0.018 + n * 0.006, low + s * g * out - Y * 0.010, low + s * g * 0.0024, c + s * g * 0.0024, c + up * 0.040 + s * g * 0.003], 22, 0.9), 0.0017, *THONG, 6))
    for g, long in ((-1, 0.030), (1, 0.019)):                 # and its ends, out between thumb and finger, each with a knot
        e = c + up * 0.040
        parts.append(rod(soft([e + s * g * 0.003, e + up * 0.006 + s * g * 0.005, e + up * 0.008 + s * g * 0.010 - n * 0.004, e + up * 0.004 + s * g * 0.016 - n * 0.007 - Y * long * 0.4, e + s * g * 0.018 - n * 0.008 - Y * long], 16, 1.0), np.r_[np.full(13, 0.0016), 0.0027, 0.0025, 0.0013], *THONG, 6))
    p = joined(parts)
    p.kind[:] = HIDE
    return p


def ring(b, J, hand):
    """A plain gold hoop on the fourth finger, a little thicker over its back, where it is beaten flat and has a sign cut in."""
    a, c = J['finger4-1.R'], J['finger4-2.R']
    way = unit(c - a)
    mid = a + (c - a) * 0.52
    V = b['V'][:13380][hand[:13380] > 0.5]
    own = np.linalg.norm(V - mid - ((V - mid) @ way)[:, None] * way, axis=1)
    for f in (3, 5):                                          # not the fingers beside it
        p, q = J[f'finger{f}-1.R'], J[f'finger{f}-2.R']
        u = unit(q - p)
        own = np.where(own < np.linalg.norm(V - p - ((V - p) @ u)[:, None] * u, axis=1), own, 9)
    near = V[(np.abs((V - mid) @ way) < 0.004) & (own < 0.014)]
    near = near - way * ((near - mid) @ way)[:, None]
    back = unit(np.cross(J['finger2-1.R'] - J['finger5-1.R'], way))
    back = back * -np.sign(back @ (J['finger4-3.R'] - a - way * ((J['finger4-3.R'] - a) @ way)))
    side = np.cross(way, back)
    t = np.linspace(0, TAU, 41)
    x, y = (near - mid) @ side, (near - mid) @ back
    o = mid + side * (x.max() + x.min()) / 2 + back * (y.max() + y.min()) / 2
    wide, tall = np.ptp(x) / 2 + 0.0008, np.ptp(y) / 2 + 0.0008
    print('RING', len(near), 'corners of the finger,', round(wide * 2000, 1), 'by', round(tall * 2000, 1), 'mm')
    hoop = rod(o + np.outer(np.cos(t), back) * tall + np.outer(np.sin(t), side) * wide, 0.0009 + 0.0004 * (np.cos(t) > 0.6), *GOLD, 9, False)
    k = np.linspace(0, TAU, 25)
    rows = [(0.0040, 0.0006), (0.0042, 0.0014), (0.0034, 0.0020), (0.0001, 0.0018)]
    P = np.concatenate([o + back * (tall + h) + np.outer(np.cos(k), way) * r * 0.85 + np.outer(np.sin(k), side) * r for r, h in rows])
    I = np.arange(len(P)).reshape(len(rows), -1)              # noqa: E741
    i, j, l, m = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()      # noqa: E741
    T = np.concatenate([np.stack([i, j, l], 1), np.stack([i, l, m], 1)])
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (f @ back).sum() < 0:
        T = T[:, ::-1]
    uv = np.concatenate([np.stack([GOLD[0][0] + 0.10 + np.cos(k) * r * 2, GOLD[0][1] + 0.02 + np.sin(k) * r * 2], 1) for r, _ in rows])
    p = joined([hoop, Piece(P, T, uv)])
    p.kind[:] = BRONZE
    return p


def pieces(b, J, share, X, Q, folder, size):
    names, V, F = [str(n) for n in b['names']], b['V'], b['F']
    row = lambda n: np.eye(len(names))[names.index(n)]        # noqa: E731
    skin, out = np.arange(len(V)) < 13380, {}
    # His tunic is kept 9 mm off his right arm, shoulder and breast, where no mantle lies over it: it is sent with a corner in eight and cuts across what is round. All its layers go out, the
    # nearest most and what is 32 mm off not at all, so that none goes through another: pushed out one by one they did, and were then pulled apart right through his arm.
    limb = np.flatnonzero(skin & (share('upperarm.R', 'forearm.R', 'chest') > 0.5))
    n_ = normals(V, tris(F))[limb]
    free = np.flatnonzero((X[:, 0] < 0.02) & (X[:, 1] > 1.12 * size))
    d, i = cKDTree(V[limb]).query(X[free], k=6)
    a = 1 / (d + 1e-3)
    a /= a.sum(1, keepdims=True)
    way = unit((n_[i] * a[..., None]).sum(1))
    off = ((X[free] - (V[limb][i] * a[..., None]).sum(1)) * way).sum(1)
    go = 0.009 * np.clip(1 - off / 0.032, 0, 1.4) * smooth(d[:, 0], 0.050, 0.030) * smooth(X[free][:, 0], 0.02, -0.02) * smooth(X[free][:, 1], 1.12 * size, 1.16 * size)
    X[free] += way * go[:, None]
    print('OFF HIS ARM', int((go > 0.001).sum()), 'corners, at most', round(float(go.max()) * 1000, 1), 'mm')
    bag = purse(J)
    bag.W = np.tile(row('hand.L'), (len(bag.V), 1))
    gold = ring(b, J, share('hand.R'))
    gold.W = np.tile(row('hand.R'), (len(gold.V), 1))
    N = normals(V, tris(F))
    for k, s in enumerate('LR'):                              # they go where shape.py has put sandals
        p = shoes.shoe(V, F, N, skin & (share('foot.' + s, 'shin.' + s) > 0.5) & (V[:, 1] < 0.25), row('foot.' + s), k + 3)
        p.uv[:, 1] += DROP
        out['sandal' + s] = p
    return {**out, 'purse': bag, 'ring': gold}


def place(at, x, y, k, more=0.010):
    """The sheet's rows and columns of a place, and metres along and down in it."""
    (x0, y0), (w, h) = at
    r = (slice(max(0, int((y0 - more) * k)), int((y0 + h + more) * k)), slice(max(0, int((x0 - more) * k)), int((x0 + w + more) * k)))
    return r, x[r] - x0, y[r] - y0


def dyed(s, col, high, x, y, k):
    """His mantle: fleece as it grew, brown and grey spun together, two dark bands woven in along its edges, and the old man's madder gone from it: only how light and how dark it was is kept."""
    room, n = float(s['room']), np.array(s['M'][s['idm']].shape[:2]) - 1
    mx, my = n * float(s['hm'])
    r = (slice(0, math.ceil((my / room + 0.02) * k)), slice(0, math.ceil((mx / room + 0.02) * k)))
    light = (col[r] @ [0.3, 0.55, 0.15]) / (rgb('#4c2b23') @ [0.3, 0.55, 0.15])
    a, b = (x[r] - 0.01) * room, (y[r] - 0.01) * room
    slow, yarn, pick = grain(a.shape, 60, 22, seed=201), grain(a.shape, (0.9, 26), seed=202), grain(a.shape, (26, 0.9), seed=203)
    tone = 0.5 + 0.5 * np.clip(0.50 * slow + 0.17 * yarn + 0.13 * pick, -1, 1)
    base = rgb('#51453a') * (1 - tone[..., None]) + rgb('#75685a') * tone[..., None]
    edge = np.minimum(b, my - b)
    for at, wide in ((0.070, 0.0085), (0.094, 0.0030)):
        band = smooth(np.abs(edge - at) + 0.0005 * pick, wide + 0.0008, wide - 0.0008)[..., None]
        base = base * (1 - band) + rgb('#2c2422') * (1 + 0.08 * yarn)[..., None] * band
    # worn: dust up from the hem, its own wool rubbed to felt where it slides on his arm and hip, lint, and a darn in yarn that was nearly the right colour
    dust = smooth(my - b, 0.20, 0.0) * (0.35 + 0.65 * smooth(slow + 0.5 * pick, -0.8, 1.2))
    base = base * (1 - 0.34 * dust[..., None]) + rgb('#9a8a72') * 0.34 * dust[..., None]
    felt = smooth(grain(a.shape, (18, 34), seed=204) + 0.3 * slow, 1.3, 2.2)[..., None]
    base = base * (1 - 0.22 * felt) + rgb('#8b7e6e') * 0.22 * felt
    lint = nd.gaussian_filter(smooth(grain(a.shape, (0.8, 1.7), seed=205), 3.2, 3.8), 0.9)[..., None]
    base = base * (1 - 0.5 * lint) + rgb('#b9ab95') * 0.5 * lint
    for at, up, w, h in ((1.12, my - 0.31, 0.030, 0.021), (2.05, my - 0.24, 0.018, 0.025)):
        u, v = a - at, b - up
        box = smooth(np.maximum(np.abs(u + 0.002 * np.sin(v * 1700)) / w, np.abs(v + 0.002 * np.sin(u * 1500)) / h), 1.08, 0.88)
        over = nd.gaussian_filter((np.sin(u * TAU / 0.0046) * np.sin(v * TAU / 0.0046) > 0) * 1.0, 0.7)
        base = base * (1 - box[..., None]) + rgb('#6b5a4c') * (0.82 + 0.25 * over)[..., None] * box[..., None]
        high[r] += box * (0.0006 + 0.0006 * over)
    col[r] = base * np.clip(light, 0.6, 1.5)[..., None] ** 0.45
    x0, y0 = SIDE, 2.530 + DROP
    f = (slice(int(y0 * k), int((2.558 + DROP) * k)), slice(int(x0 * k), None))
    col[f] = rgb('#5d5145') * ((col[f] @ [0.3, 0.55, 0.15]) / (rgb('#4f2a22') @ [0.3, 0.55, 0.15]))[..., None]


def shod(col, high, x, y, k):
    """His shoes' uppers: soft brown leather, kept oiled, scuffed at the toe, cracked across the bend, dusty at the seam."""
    x0, y0, w, h = shoes.UPPER
    r = (slice(int((y0 + DROP - 0.004) * k), int((y0 + DROP + h + 0.004) * k)), slice(int((x0 - 0.02) * k), int((x0 + w + 0.02) * k)))
    t, v = (x[r] - x0) / (w * 0.9), (y[r] - y0 - DROP) / h
    z = t.shape
    over = np.exp(-((v - 0.5) / 0.26) ** 2)
    base = rgb('#4a2c1a') * (1 + 0.08 * grain(z, 1.1, seed=221) + 0.08 * grain(z, (4, 9), seed=222) + 0.10 * grain(z, 26, seed=223))[..., None]
    crack = np.exp(-(grain(z, (9, 1.5), seed=224) / 0.13) ** 2) * np.exp(-((t - 0.695) / 0.055) ** 2) * over
    scuff = np.clip(0.45 * smooth(t + 0.03 * grain(z, 5, seed=225), 0.86, 1.0) + 0.28 * smooth(grain(z, (1.2, 9), seed=226), 1.4, 2.3), 0, 0.8)[..., None]
    base = (base * (1 - scuff) + rgb('#7d5a3a') * scuff) * (1 - 0.40 * crack[..., None])
    dust = (0.45 * smooth(np.abs(v - 0.5), 0.34, 0.50) + 0.12 * smooth(grain(z, 12, 5, seed=228), 0.4, 1.8))[..., None]
    col[r] = base * (1 - dust) + rgb('#9c8a70') * dust
    high[r] = 0.00020 * grain(z, 1.1, seed=221) - 0.0006 * crack


def soiled(s, col, x, y, k):
    """His tunic is washed every month and eaten over every day: oil on the breast, a splash of wine, and a right cuff that has lain on many counters. Written on the front alone."""
    room, (c, t) = float(s['room']), TUNIC_AT[0]
    for u, v, size, much, hue in ((-0.030, 0.335, 0.016, 0.20, '#8c7448'), (-0.012, 0.372, 0.008, 0.24, '#8c7448'), (0.052, 0.410, 0.011, 0.18, '#8c7448'), (0.085, 0.300, 0.007, 0.42, '#7a3b3c'), (0.092, 0.322, 0.004, 0.45, '#7a3b3c'), (0.078, 0.333, 0.0028, 0.45, '#7a3b3c')):
        r, a, b = place(((c + u / room - 0.03, t + v / room - 0.03), (0.06, 0.06)), x, y, k)
        d = np.hypot(a - 0.03, (b - 0.03) * 0.85) * room / size + 0.16 * grain(a.shape, 9, seed=int(1000 * v)) + 0.06 * grain(a.shape, 2.5, seed=int(1000 * v) + 1)
        on = much * smooth(d, 1.05, 0.80) * (0.75 + 0.25 * smooth(d, 0.6, 0.95))      # darkest at its edge, where it dried
        col[r] = col[r] * (1 - on[..., None]) + rgb(hue) * on[..., None]


def features(R, J):
    """Where his mouth, chin, ear and nose are, from the spots of his skin alone: skin.py has the whole body to find them by, and here there is none."""
    eye, lips = J['eye.L'], np.array([J[n] for n in J if n.startswith('oris')])
    mid, y, z = np.abs(R[:, 0]) < 0.012, R[:, 1], R[:, 2]
    mouth = np.array([0.0, lips[:, 1].mean(), 0.0])
    mouth[2] = z[mid & (np.abs(y - mouth[1]) < 0.01)].max()
    under = R[mid & (z > mouth[2] - 0.028) & (y < mouth[1]) & (y > mouth[1] - 0.08)]
    head = R[(y > mouth[1]) & (y < eye[1] + 0.04) & (np.abs(z - eye[2]) < 0.16)]
    front = R[mid & (y > mouth[1] + 0.010) & (y < eye[1])]
    m = dict(eye=eye, mouth=mouth, chin=under[under[:, 1].argmin()], ear=head[head[:, 0] > head[:, 0].max() - 0.010].mean(0), nose=front[front[:, 2].argmax()])
    print('FEATURES', {k: v.round(3).tolist() for k, v in m.items()})
    return m


def skin(R, N, W, names, J, here):
    """A man who eats and drinks well: red over nose and cheeks with fine veins, a shine on brow and nose, and a pale dent of his other ring. Measures are a grown head's (skin.py)."""
    n = len(R)
    x, y, z = R.T
    more, tint, laid, much, dull = np.zeros(n), np.ones((n, 3)), np.zeros((n, 3)), np.zeros(n), np.zeros(n)
    mid, fine = [grain(here.shape, q, seed=p)[here] for q, p in ((7, 241), (2.2, 242))]
    eye = J['eye.L']
    head = smooth(W[:, names.index('head')], 0.4, 0.8) * smooth(z, eye[2] - 0.060, eye[2] - 0.030)
    ball = lambda c, r, d=0.03: np.exp(-(((np.abs(x) - c[0]) / r[0]) ** 2 + ((y - eye[1] - c[1]) / r[1]) ** 2 + ((z - eye[2] - c[2]) / d) ** 2)) * head      # noqa: E731
    nose, cheek = ball((0.0, -0.040, 0.04), (0.016, 0.014)), ball((0.043, -0.032, 0.01), (0.020, 0.016), 0.04)
    red = np.clip(0.9 * nose + 0.8 * cheek, 0, 1) * (0.75 + 0.25 * smooth(mid, -1, 1))
    tint *= 1 - red[:, None] * [0.02, 0.15, 0.14]
    lids = ball((0.033, 0.016, 0.0), (0.021, 0.010))            # the sheet's lids are as orange as a burn
    tint *= 1 + lids[:, None] * [-0.04, 0.22, 0.32]
    vein = smooth(np.abs(grain(here.shape, 3.2, seed=243)[here]), 0.07, 0.01) * np.clip(nose + 0.7 * cheek, 0, 1)
    tint *= 1 - vein[:, None] * [0.05, 0.20, 0.17]
    dull -= 0.07 * nose + 0.06 * ball((0.0, 0.045, 0.02), (0.040, 0.018), 0.05) + 0.02 * fine * nose
    from hair import shaded
    from skin import beard
    m = features(R, J)                                        # the hair of his beard that is too fine and too deep down to be drawn singly
    under = np.clip(0.55 * shaded(x, y, z, m) + 0.35 * beard(x, y, z, m), 0, 0.75) * (0.85 + 0.15 * smooth(fine, -1, 1))
    laid[:], much = rgb('#3d2b20'), np.maximum(much, under)
    return more, tint, laid, much, dull


def paint(s, col, high, x, y, k):
    dyed(s, col, high, x, y, k)
    soiled(s, col, x, y, k)
    shod(col, high, x, y, k)
    r, a, b = place(PURSE, x, y, k)                           # darkest and smoothest at the neck, where hands go; pale where coins have pushed for years
    ray = grain(a.shape, (16, 1.6), seed=232) * smooth(b, 0.080, 0.015)
    coins = smooth(grain(a.shape, 9, seed=233), 0.5, 1.6) * smooth(b, 0.065, 0.100)
    grime = smooth(b, 0.070, 0.015) * 0.55
    c = rgb('#4b3526') * (1 + 0.05 * grain(a.shape, 1.1, seed=231) + 0.10 * grain(a.shape, 16, seed=234) - 0.10 * np.maximum(ray, 0))[..., None]
    c = c * (1 - 0.35 * coins[..., None]) + rgb('#7b6047') * 0.35 * coins[..., None]
    col[r] = c * (1 - 0.60 * grime)[..., None]
    high[r] = 0.00010 * grain(a.shape, 1.3, seed=235) - 0.00050 * np.maximum(ray, 0) + 0.0005 * coins
    r, a, b = place(THONG, x, y, k)
    col[r] = rgb('#33221a') * (1 + 0.10 * grain(a.shape, (1.2, 7), seed=236))[..., None]
    high[r] = 0.00008 * grain(a.shape, 1.2, seed=237)
    r, a, b = place(GOLD, x, y, k)
    col[r] = rgb('#b98f3f') * (1 + 0.05 * grain(a.shape, 1.5, seed=238))[..., None]
    d = np.hypot(a - 0.10, b - 0.02)                          # the sign: an ear of corn, as far as anybody can see
    sign = smooth(np.abs(b - 0.02), 0.0012, 0.0006) * (d < 0.0075) + smooth(np.abs(np.abs(b - 0.02) - 0.0022 - 0.25 * ((a - 0.10) % 0.0030)), 0.0007, 0.0003) * (d < 0.0068)
    col[r] *= (1 - 0.55 * np.clip(sign, 0, 1))[..., None]
    high[r] = -0.0004 * np.clip(sign, 0, 1)
    return col, high
