"""What the small boy in the ring of four has that nobody else has: his belt drawn on under the blouse, a little purse, a strap round his left wrist;
on his tunic a brown patch and a little flour; on his skin freckles and dusty shins. shape.py's first lines say how this is called."""
###############
# imports
###############
import json
import math
from collections.abc import Callable

import numpy as np
from hair import browed
from paint import grain, rgb
from scipy import ndimage as nd
from shape import DROP, HIDE, TUNIC_AT, lent
from shape import belt as belted
from wear import TAU, Piece, joined, rod, smooth, swept, unit

###############
# where things lie
###############
PURSE = ((0.05, 0.12), (0.30, 0.15))                          # on the sheet, metres: across and down, and how large
THONG = ((0.40, 0.12), (0.20, 0.03))
BAND = ((0.40, 0.20), (0.24, 0.03))
LASH = ((0.70, 0.12), (0.06, 0.03))
Y = np.array([0, 1.0, 0])
BAG, SMALL, NARROW = -66.0, 0.72, 0.76                        # degrees round from his front; the purse and the belt to a man's
PATCH = (0.052, 0.590, 0.040, 0.0475)                         # metres from his middle and down from the shoulder; half its width and height


###############
# his things
###############
def tied(X: np.ndarray, t: dict) -> np.ndarray:
    """The tunic's corners along the thread it is tied by, one row above it and one below: not the blouse that hangs over them."""
    cut, h, ids, nx = json.loads(str(t['cut'])), float(t['h']), t['ids'], int(t['nx'])
    row, half = round(cut['belt'] / h), round(cut['half'] / h)
    up = [round(0.035 / h * math.cos(math.pi * i * h / (2 * cut['half'])) ** 2) for i in range(-half, half + 1)]
    i = np.concatenate([[ids[0, row - u + k, nx + c], ids[1, row + k, nx + c]] for k in (-1, 0, 1) for c, u in zip(range(-half, half + 1), up)])
    return X[i[i >= 0]]


def soft(P: list, n: int, times: float = 0.9) -> np.ndarray:
    """A line through P with n corners, its bends rounded."""
    t, Q = np.linspace(0, len(P) - 1, n), np.asarray(P, float)
    return np.stack([nd.gaussian_filter1d(np.interp(t, np.arange(len(Q)), Q[:, c]), times, mode='nearest') for c in range(3)], 1)


def round_waist(near: np.ndarray, at: float) -> Callable[..., np.ndarray]:
    """A function of degrees, metres off and metres up that gives a place on his belt."""
    mid = np.array([0.0, (near[:, 2].max() + near[:, 2].min()) / 2])
    deg = np.linspace(-180, 180, 73)[:-1]
    a, r = np.degrees(np.arctan2(near[:, 0], near[:, 2] - mid[1])), np.hypot(near[:, 0], near[:, 2] - mid[1])
    far = np.array([np.percentile(r[np.abs((a - d + 180) % 360 - 180) < 8], 80) for d in deg])
    far = nd.gaussian_filter1d(far, 1.5, mode='wrap') + 0.0015
    return lambda d, off=0.0, dy=0.0: np.array([math.sin(math.radians(d)) * (np.interp(d, deg, far) + off), at - 0.012 * math.cos(math.radians(d)) + dy, mid[1] + math.cos(math.radians(d)) * (np.interp(d, deg, far) + off)])


def purse(on: Callable[..., np.ndarray]) -> Piece:
    """A round of goat leather drawn together with a thong, for knucklebones and a nut or two, hung on his belt."""
    n = np.array([math.sin(math.radians(BAG)), 0, math.cos(math.radians(BAG))])
    s = np.cross(Y, n)
    top = on(BAG, 0.0135, -0.026)
    q, sides = np.random.default_rng(7), 36
    rows = np.array([(0.0140, 0.0170), (0.0122, 0.0120), (0.0090, 0.0050), (0.0080, 0.0), (0.0105, -0.0045), (0.0180, -0.0110), (0.0258, -0.0210), (0.0300, -0.0340), (0.0322, -0.0480), (0.0315, -0.0600), (0.0262, -0.0705), (0.0150, -0.0762), (0.0010, -0.0775)])
    fine = np.linspace(0, len(rows) - 1, 28)
    r, y = [nd.gaussian_filter1d(np.interp(fine, np.arange(len(rows)), rows[:, c]), 0.7, mode='nearest') for c in (0, 1)]
    th = np.linspace(0, TAU, sides + 1)
    pleat = np.cos(8 * th + 0.8 * np.sin(2 * th + 2)) + 0.4 * np.cos(5 * th + 1)
    dents = nd.gaussian_filter(q.standard_normal((28, sides)), (2.6, 3.4), mode=('nearest', 'wrap'))
    dents = np.c_[dents, dents[:, :1]] / dents.std() * 0.0026 * smooth(y, -0.006, -0.03)[:, None]
    wide = r[:, None] * (1 + (0.24 * smooth(y, -0.034, -0.006) + 0.05 * smooth(y, -0.07, -0.03))[:, None] * pleat) + dents
    V = (np.cos(th) * wide)[..., None] * s + (np.sin(th) * wide * 0.66)[..., None] * n + (y[:, None] + 0.0012 * np.sin(2 * th))[..., None] * Y
    ids = np.arange(28 * (sides + 1)).reshape(28, -1)
    a, b, c, d = ids[:-1, :-1].ravel(), ids[:-1, 1:].ravel(), ids[1:, 1:].ravel(), ids[1:, :-1].ravel()
    T, P = np.concatenate([np.stack([a, c, b], 1), np.stack([a, d, c], 1)]), V.reshape(-1, 3)
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    T = T[:, ::-1] if (f * (P[T].mean(1) + 0.03 * Y)).sum() < 0 else T
    uv = np.stack(np.broadcast_arrays(PURSE[0][0] + PURSE[1][0] * th / TAU, PURSE[0][1] + PURSE[1][1] * (0.0170 - y[:, None]) / 0.0945), -1).reshape(-1, 2)
    N = Piece(P, T, uv).N.reshape(28, -1, 3).copy()
    N[:, 0] = N[:, -1] = unit(N[:, 0] + N[:, -1])
    turn = np.linspace(0, 2.15 * TAU, 46)
    parts = [Piece(top + P * SMALL, T, uv, N.reshape(-1, 3)), rod(top + SMALL * (np.outer(np.cos(turn), s) * 0.0098 + np.outer(np.sin(turn), n) * 0.0072 + np.outer(np.linspace(0.0022, -0.0022, 46), Y)), 0.0012, *THONG, 6)]
    k = top + n * 0.0070
    for g, long in ((-1, 0.030), (1, 0.021)):
        parts.append(rod(soft([k, k + s * g * 0.004 + n * 0.002, k + s * g * 0.007 + n * 0.006 - Y * 0.45 * long, k + s * g * 0.008 + n * 0.010 - Y * long], 12), np.r_[np.full(10, 0.0011), 0.0016, 0.0009], *THONG, 6))
        parts.append(rod(soft([top + s * g * 0.006, top + s * g * 0.006 + Y * 0.010 - n * 0.002, on(BAG + g * 2.4, 0.0070, -0.008), on(BAG + g * 2.0, 0.0068, 0.009), on(BAG + g * 1.8, 0.0040, 0.0160), on(BAG + g * 1.8, -0.0020, 0.0150)], 18), 0.0012, *THONG, 6))
    out = joined(parts)
    out.kind[:] = HIDE
    return out


def wristlet(V: np.ndarray, wrist: np.ndarray, elbow: np.ndarray) -> Piece:
    """A strip of pale leather round his left wrist, its two ends knotted on the outside. V: the corners of that arm and hand."""
    way = unit(elbow - wrist)
    c = wrist + way * 0.020
    flat = V - c - np.outer((V - c) @ way, way)
    x = unit(np.cross(way, [0.2, 0.9, 0.1]))
    y = np.cross(way, x)
    near = (np.abs((V - c) @ way) < 0.008) & (np.linalg.norm(flat, axis=1) < 0.045)
    ang, o = np.arctan2(flat[near] @ y, flat[near] @ x) % TAU, np.linalg.norm(flat[near], axis=1)
    i, a = np.argsort(ang), np.linspace(0, TAU, 41)[:-1]
    r = nd.gaussian_filter1d(np.interp(a, ang[i], o[i], period=TAU), 1.0, mode='wrap') + 0.0016
    out = np.outer(np.cos(a), x) + np.outer(np.sin(a), y)
    strap = swept(c + out * r[:, None] + np.outer(0.0020 * np.sin(a + 1), way), out, 0.0115, 0.0020, *BAND, True, bow=0.10)
    j = int((out @ np.array([0.6, 0.5, -0.6])).argmax())
    k, side = c + out[j] * (r[j] + 0.0016), np.cross(way, out[j])
    ends = [swept(soft([k, k + side * g * 0.006 + out[j] * 0.002, k + side * g * 0.012 - Y * 0.006, k + side * g * 0.014 - Y * 0.016], 10), np.tile(out[j], (10, 1)), 0.0050, 0.0014, BAND[0], (0.05, 0.03)) for g in (-1, 1)]
    knot = rod(np.array([k - side * 0.0045, k - side * 0.002, k + side * 0.002, k + side * 0.0045]), [0.0016, 0.0036, 0.0036, 0.0016], BAND[0], (0.03, 0.03), 8)
    piece = joined([strap, knot, *ends])
    piece.kind[:] = HIDE
    return piece


def lashes(V: np.ndarray, J: dict) -> Piece:
    """Fair brown lashes one can see from half a metre: the shared ones are drawn for dark hair, and are lost on him. V: the body's corners, lash strips and all."""
    q, parts = np.random.default_rng(41), []
    low = [set(range(14751, 14760)) | {14765, 14767, 14768, 14770} | set(range(14776, 14785)) | {14792, 14793} | set(range(14818, 14842)) | set(range(14855, 14867))]
    low.append({i + 125 for i in low[0]})
    for g, first, under in (('L', 14742, low[0]), ('R', 14867, low[1])):
        eye = J['eye.' + g]
        for upper, ids in ((True, np.array(sorted(set(range(first, first + 125)) - under))), (False, np.array(sorted(under)))):
            far = np.linalg.norm(V[ids] - eye, axis=1)
            a, e = [V[k[np.argsort(V[k, 0])]] for k in (ids[far < np.quantile(far, 0.20)], ids[far > np.quantile(far, 0.78)])]
            n = 30 if upper else 15
            t = (np.arange(n) + q.uniform(-0.3, 0.3, n)).clip(0, n - 1) / (n - 1)
            root, tip = [np.stack([np.interp(t, np.linspace(0, 1, len(A)), A[:, c]) for c in range(3)], 1) for A in (a, e)]
            way = unit(tip - root + 0.0011 * q.standard_normal((n, 3)))
            for r, w, long in zip(root, way, q.uniform(0.0044, 0.0060, n) if upper else q.uniform(0.0022, 0.0032, n)):
                side, lift = unit(np.cross(w, unit(r - eye))), (0.0011 if upper else -0.0003) * Y
                s = np.linspace(0, 1, 4)[:, None]
                line = r + w * long * s + lift * s**2
                half = (0.00017 if upper else 0.00011) * np.array([1.0, 0.85, 0.55, 0.12])[:, None]
                P = np.concatenate([line - side * half, line + side * half])
                T = [t_ for k in range(3) for t_ in ((k, k + 1, k + 5), (k, k + 5, k + 4))]
                parts.append(Piece(P, T, np.tile([LASH[0][0] + LASH[1][0] / 2, LASH[0][1] + LASH[1][1] / 2], (8, 1)), np.tile(unit(r - eye), (8, 1))))
    out = joined(parts)
    out.kind[:] = HIDE
    return out


def pieces(b: dict, J: dict, share: Callable, X: np.ndarray, Q: np.ndarray, folder: str, size: float) -> dict:
    """Belt, purse and wrist strap, each with the bones it goes with."""
    with np.load(folder + '/tunic.npz') as t:
        near, at = tied(X, t), json.loads(str(t['cut']))['at']
    skin, W = np.arange(len(b['V'])) < 13380, b['W'].astype(float)
    trunk = skin & (share('pelvis', 'spine', 'chest') > 0.95)
    strap = belted(near, np.array([0.0, (near[:, 2].max() + near[:, 2].min()) / 2]), at)
    V = strap.V * [1, 0, 1] + np.outer(at + (strap.V[:, 1] - at) * NARROW, Y)
    girdle = Piece(V, strap.T, strap.uv + [0, DROP], unit(strap.N * [1, 1 / NARROW, 1]), lent(V, None, b['V'], W, trunk, 12), strap.kind)
    on = round_waist(near, at)
    bag = purse(on)
    bag.W = np.tile(lent(on(BAG)[None], None, b['V'], W, trunk, 12), (len(bag.V), 1))
    arm = skin & (share('forearm.L', 'hand.L') > 0.9)
    band = wristlet(b['V'][arm], J['wrist.L'], J['lowerarm01.L'])
    band.W = np.tile(np.eye(len(b['names']))[[str(n) for n in b['names']].index('forearm.L')], (len(band.V), 1))
    hairs = lashes(b['V'], J)
    hairs.W = np.tile(np.eye(len(b['names']))[[str(n) for n in b['names']].index('head')], (len(hairs.V), 1))
    print('LASHES', len(hairs.T), 'triangles; GIRDLE on the sheet', girdle.uv.min(0).round(3), girdle.uv.max(0).round(3))
    print('WAIST', len(near), 'corners from', near.min(0).round(3), 'to', near.max(0).round(3))
    return {'girdle': girdle, 'purse': bag, 'band': band, 'lashes': hairs}


###############
# his skin
###############
def skin(P: np.ndarray, N: np.ndarray, W: np.ndarray, names: list, J: dict, on: np.ndarray) -> tuple:
    """Freckles and a light flush; elbows, knuckles, knees and shins of one who kneels in the dust. Measures are a grown head's (skin.py)."""
    n = len(P)
    noise = lambda size, i: grain(on.shape, size, seed=260 + i)[on]  # noqa: E731
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)  # noqa: E731
    cloud, fine, streak = noise(24, 0), noise(6, 1), noise((3, 16), 3)
    line = np.exp(-(np.minimum(np.abs(noise((2.2, 9), 4)), np.abs(noise((9, 2.2), 5))) / 0.20) ** 2)
    up, tint, laid, much, dull = np.zeros(n), np.ones((n, 3)), np.tile(rgb('#b09c7c'), (n, 1)), np.zeros(n), np.zeros(n)
    eye, x = J['eye.L'], np.abs(P[:, 0])
    face = share('head') * smooth(P[:, 2], eye[2] - 0.05, eye[2] - 0.02)
    ball = lambda c, r, d=0.03: np.exp(-(((x - c[0]) / r[0]) ** 2 + ((P[:, 1] - eye[1] - c[1]) / r[1]) ** 2 + ((P[:, 2] - eye[2] - c[2]) / d) ** 2)) * face  # noqa: E731
    # the photographs' lids are red as from crying: his are not
    lids = np.exp(-(((x - eye[0] - 0.004) / 0.028) ** 2 + ((P[:, 1] - eye[1]) / 0.019) ** 2) ** 2) * face
    # one even fair skin where the photographs are red and blotched; then a light flush on the cheeks alone. His lips are left as they are
    lips = smooth(ball((0.0, -0.0570, 0.02), (0.0260, 0.0100), 0.05), 0.25, 0.60)
    pits = ball((0.0080, -0.0350, 0.035), (0.0055, 0.0040))
    bone = {'eye': eye, 'brow': [np.linspace(0.010, 0.050, 9), [0.015, 0.017, 0.018, 0.019, 0.019, 0.019, 0.019, 0.018, 0.017]]}
    brows = face * browed(P[:, 0], P[:, 1], P[:, 2], bone, 1.0, 0.001)
    even = face * (1 - 0.55 * lips) * (1 - 0.5 * pits).clip(0, 1) * (1 - 0.8 * brows).clip(0, 1) * smooth(np.abs(P[:, 0]), 0.088, 0.072)
    laid, much = np.tile(rgb('#cba686'), (n, 1)) * (1 + 0.010 * cloud + 0.010 * fine + 0.012 * noise(1.5, 8))[:, None], np.maximum(much, 0.80 * even)
    tint *= 1 - 0.17 * ball((0.039, -0.034, 0.008), (0.021, 0.016))[:, None] * (0.85 + 0.15 * smooth(fine, -1, 1))[:, None] * [0.01, 0.13, 0.11]
    # lids and the bone of the brow look down on warm paving, and its light made them orange: cooler by as much
    hollow = np.exp(-(((x - eye[0] + 0.004) / 0.031) ** 2 + ((P[:, 1] - eye[1] - 0.013) / 0.013) ** 2) ** 2) * face
    tint *= 1 + hollow[:, None] * [-0.04, 0.01, 0.30]
    where = np.clip(ball((0.0, -0.022, 0.035), (0.018, 0.012)) + ball((0.030, -0.028, 0.015), (0.024, 0.014)), 0, 1)
    spots = np.maximum(0.60 * smooth(noise(0.9, 6), 1.95, 2.45), 0.60 * smooth(noise(1.3, 7), 2.25, 2.75)) * smooth(where, 0.15, 0.65) * (0.55 + 0.45 * smooth(cloud, -1, 1))
    dot = 0.46 * spots
    laid, much = laid * (1 - smooth(dot, 0.02, 0.10)[:, None]) + rgb('#8f5f42') * smooth(dot, 0.02, 0.10)[:, None], np.maximum(much * (1 - smooth(dot, 0.02, 0.10)), dot)
    # fair brows are lost against the skin: a little more of their own shade under them
    tint *= 1 - 0.28 * brows[:, None] * [0.80, 0.92, 1.0]
    # no wet on nose, mouth and chin: in the sun it stood there in small light flecks
    dull = np.maximum(dull, np.maximum(0.24 * even, 0.24 * lids))
    size = np.linalg.norm(J['wrist.R'] - J['lowerarm01.R']) / 0.262
    for g in 'LR':
        S, E, H = J['upperarm01.' + g], J['lowerarm01.' + g], J['wrist.' + g]
        off = unit(E - (S + H) / 2)
        elbow = share('upperarm.' + g, 'forearm.' + g) * np.exp(-(np.linalg.norm(P - E - off * 0.024 * size, axis=1) / (0.040 * size)) ** 3) * smooth(N @ off, -0.1, 0.6)
        tint *= 1 - elbow[:, None] * [0.07, 0.19, 0.20]
        much, dull, up = np.maximum(much, elbow * (0.18 + 0.20 * line)), np.maximum(dull, 0.22 * elbow), up - 0.00020 * elbow * line
        for f in range(2, 6):
            for j, big in ((1, 1.0), (2, 0.8)):
                K = J[f'finger{f}-{j}.{g}']
                back = unit(np.cross(J['finger2-1.' + g] - J['finger5-1.' + g], J['finger3-1.' + g] - H))
                back = back * -np.sign(back @ (J['finger3-3.' + g] - J['finger3-1.' + g]))
                k = big * share('hand.' + g) * np.exp(-(np.linalg.norm(P - K - back * 0.006 * size, axis=1) / (0.0105 * size)) ** 3) * smooth(N @ back, 0.1, 0.6)
                tint *= 1 - k[:, None] * [0.04, 0.15, 0.15]
                much, up = np.maximum(much, k * (0.08 + 0.16 * line)), up - (0.00035 * k if j == 1 else 0)
        K, A = J['lowerleg01.' + g], J['foot.' + g]
        t = ((P - K) @ (A - K)) / ((A - K) @ (A - K))
        leg = np.clip(share('shin.' + g, 'thigh.' + g), 0, 1) * smooth(t, -0.20, -0.08)
        fore = smooth(N[:, 2], -0.2, 0.7)
        dust = leg * (0.16 + 0.44 * smooth(t, 0.25, 1.0) + 0.14 * fore) * (0.30 + 0.70 * smooth(cloud + 0.8 * streak, -1.0, 1.0))
        knee = leg * np.exp(-((t - 0.02) / 0.13) ** 4) * smooth(N[:, 2], 0.1, 0.7)
        tint *= 1 - knee[:, None] * [0.06, 0.20, 0.22]
        much, dull = np.maximum(much, np.maximum(dust, knee * (0.34 + 0.30 * line))), np.maximum(dull, leg * (0.16 + 0.08 * fore) + 0.06 * knee)
        up = up - 0.00020 * knee * line
        for at, side, wide in (((0.52, 0.55, 0.015),) if g == 'L' else ((0.30, -0.35, 0.012), (0.66, 0.60, 0.016))):
            sore = leg * np.exp(-((((t - at) * np.linalg.norm(A - K)) / (wide * 1.2)) ** 2 + ((N[:, 0] - side) / 0.40) ** 2)) * smooth(N[:, 2], 0.0, 0.4) * (0.75 + 0.25 * smooth(cloud, -1, 1))
            tint *= 1 - 0.50 * sore[:, None] * [0.34, 0.30, 0.14]
    return up, tint, laid, much.clip(0, 1), dull


###############
# the sheet
###############
def place(spot: tuple, x: np.ndarray, y: np.ndarray, k: float, past: float = 0.008) -> tuple:
    """Rows and columns of a place on the sheet, and metres along and down in it."""
    (x0, y0), (w, h) = spot
    r = (slice(max(0, int((y0 - past) * k)), int((y0 + h + past) * k)), slice(max(0, int((x0 - past) * k)), int((x0 + w + past) * k)))
    return r, x[r] - x0, y[r] - y0


def over(base: np.ndarray, colour: str, much: np.ndarray) -> np.ndarray:
    """base with so much of a colour laid on it."""
    return base * (1 - much[..., None]) + rgb(colour) * much[..., None]


def patched(base: np.ndarray, up: np.ndarray, a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A straight piece of brown cloth sewn on with pale thread in running stitches, the wool drawn together from one to the next."""
    px, py, hx, hy = PATCH
    slow, fine = grain(a.shape, 20, seed=301), grain(a.shape, (1.1, 5), (5, 1.1), seed=302)
    u, v = (a - px) - 0.07 * (b - py), (b - py) + 0.07 * (a - px)
    u, v = u + 0.0018 * np.sin(v * 80 + 1), v + 0.0015 * np.sin(u * 95)
    d = np.maximum(np.abs(u) - hx, np.abs(v) - hy)
    on = smooth(d, 0.0008, -0.0008)
    rag = rgb('#6a4c33') * (1 + 0.06 * slow + 0.07 * fine)[..., None]
    base = base * (1 - on[..., None]) + rag * on[..., None]
    step = np.where(np.abs(u) - hx > np.abs(v) - hy, v, u) / 0.0100 + 0.16 * slow
    row = np.exp(-((d + 0.0048) / 0.0010) ** 2)
    stitch, hole = row * smooth(np.abs(step % 1 - 0.5), 0.20, 0.30), np.exp(-((d + 0.0048) / 0.0014) ** 2) * smooth(np.abs(step % 1 - 0.5), 0.30, 0.12)
    base = over(base, '#a8987c', 0.80 * stitch) * (1 - 0.28 * hole - 0.26 * np.exp(-((d - 0.0012) / 0.0016) ** 2))[..., None]
    return over(base, '#85745c', 0.30 * on * smooth(slow + 0.6 * fine, 0.0, 1.8)), up + 0.0011 * on + 0.0006 * stitch - 0.0005 * hole + 0.0004 * np.exp(-(d / 0.009) ** 2) * np.cos(TAU * step)


def marked(base: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """In front: a smear of flour on his belly, and something he ate."""
    slow, fine = grain(a.shape, 16, seed=311), grain(a.shape, 4, seed=312)
    base = over(base, '#cbbfa9', 0.13 * np.exp(-(((a - 0.015) / 0.055) ** 2 + ((b - 0.245) / 0.035) ** 2)) * smooth(slow + 0.8 * fine, 0.0, 1.5))
    spot = np.hypot(a + 0.030, (b - 0.155) * 0.8) / 0.0125 + 0.16 * slow + 0.10 * fine
    return base * (1 - 0.09 * smooth(spot, 1.05, 0.8) - 0.08 * np.exp(-((spot - 1.0) / 0.10) ** 2))[..., None]


def tunic(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> None:
    """His tunic's wool once more: the shared dust is laid out for a man's height and stood on him in clouds."""
    cut, room, wool = json.loads(str(s['cut'])), float(s['room']), rgb(json.loads(str(s['person']))['clothes']['wool'])
    for front, (c, t) in zip((True, False), TUNIC_AT):
        r = (slice(int((t - 0.004) * k), int((t + cut['long'] / room + 0.008) * k)), slice(int((c - cut['sleeve'] / room - 0.002) * k), int((c + cut['sleeve'] / room + 0.002) * k)))
        a, b = (x[r] - c) * (1 if front else -1) * room, (y[r] - t) * room
        cloud, fine = grain(a.shape, 48, seed=320 + front), grain(a.shape, 7, seed=322 + front)
        there = (col[r].sum(-1) > 0.01).astype(float)
        wide = nd.gaussian_filter(col[r], (9, 9, 0)) / np.maximum(nd.gaussian_filter(there, 9), 0.05)[..., None]
        # what is small stays: threads, seams, cords
        grey = (col[r] / np.maximum(wide, 0.02)).mean(-1).clip(0.6, 1.4)
        # the man's bars of thicker yarn, which looked like grain in wood on his small folds
        grey = grey / nd.gaussian_filter(grey, (0, 40)).clip(0.8, 1.2)
        base = wool * (grey * (1 + 0.055 * cloud + 0.035 * fine))[..., None]
        base = over(base, '#85786a', 0.30 * smooth(b, 0.16, 0.0) * smooth(cloud + 0.5 * fine, -1.2, 1.2))
        low = cut['long'] - b
        base = over(base, '#8c7a5c', (0.34 * smooth(low, 0.13, 0.0) + 0.20 * smooth(low, 0.022, 0.004)) * (0.35 + 0.65 * smooth(fine + 0.7 * cloud, -1.0, 1.3)))
        neck = np.hypot(np.maximum(np.abs(a) - cut['slit'], 0), b)
        base = over(base, '#968a74', 0.55 * smooth(neck, 0.0125, 0.0115) * smooth(neck, 0.0045, 0.0055))
        broad = nd.gaussian_filter(high[r], 2.5)
        up = 0.60 * (high[r] - broad) + 0.14 * broad  # a man's creases are too large for him
        if front:
            base, up = patched(marked(base, a, b), up, a, b)
        else:
            sat = np.exp(-(((a) / 0.13) ** 4 + ((b - 0.47) / 0.060) ** 2))  # where he sits down
            base = over(base, '#8e7d63', 0.34 * sat * smooth(cloud + 0.9 * fine, -0.9, 1.3))
        col[r], high[r] = base * there[..., None], up


def paint(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> tuple[np.ndarray, np.ndarray]:
    """The sheet with his tunic, purse and wrist strap on it."""
    col, high = col.copy(), high.copy()
    tunic(s, col, high, x, y, k)
    for spot, dye, seed in ((PURSE, '#6b4528', 331), (THONG, '#8b6b48', 334), (BAND, '#c4a985', 337), (LASH, '#8f6d44', 340)):
        r, a, b = place(spot, x, y, k)
        v = b / spot[1][1]
        ray = np.maximum(grain(a.shape, (16, 1.6), seed=seed) * smooth(v, 0.55, 0.1), 0) if spot is PURSE else 0.0
        edge = smooth(np.minimum(v, 1 - v), 0.16, 0.02) if spot is BAND else 0.0
        grime = 0.34 * smooth(grain(a.shape, 9, seed=seed + 1), 0.0, 1.6)
        col[r] = rgb(dye) * ((1 + 0.05 * grain(a.shape, 1.1, seed=seed + 2)) * (1 - 0.16 * ray) * (1 - grime) * (1 - 0.30 * edge))[..., None]
        high[r] = 0.00010 * grain(a.shape, 1.2, seed=seed + 2) - 0.00045 * ray
    return col, high