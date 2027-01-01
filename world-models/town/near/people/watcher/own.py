"""What the magistrate who looks on at the tavern table has that nobody else has (shape.py's first lines say how it is called): shoes in the place of sandals, a thin tunic under the tunic,
a gold ring, the purple edge of his toga, and his skin. Shoes are the muleteer's (people/mouth-a), the ring is the dealer's (people/chat-a), the under-tunic is the poet's (people/speaker)."""
###############
# imports
###############
import math
import sys

import hair as hairs
import numpy as np
import shoe as shoes
from paint import grain, rgb
from shape import BRONZE, DROP, SIDE, TABBY
from wear import TAU, Piece, joined, normals, rod, smooth, tris, unit

###############
# places on the sheet, where others have a belt
###############
UNDER = ((SIDE + 0.02, 1.335 + DROP), (0.76, 0.050))
# in the book roll's, for he has none
GOLD = ((SIDE + 0.45, 2.20), (0.30, 0.040))
# his toga's first end on the sheet, as toga.py lays it: where it begins, how long and how deep it is there, metres of cloth
LAP = (2.864, 0.861, 0.203, 0.470)
# how broad the purple is
EDGE = 0.032


###############
# the thin tunic under his tunic
###############
def lining(b: dict, J: dict, share) -> Piece:
    """What one sees up his sleeve when he lifts his arm: a second tunic, as close to him as his skin, round the ribs and over the root of the arm."""
    V, F = b['V'], b['F'][(b['F'] < 13380).all(1)]
    trunk, arm = share('chest', 'spine', 'pelvis'), share('upperarm.R')
    far = np.linalg.norm(V - J['upperarm01.R'], axis=1)
    near = far < 0.18
    on = (V[:, 1] > 1.02) & (V[:, 1] < J['neck01'][1] - 0.07) & ((trunk > 0.6) | ((arm > 0.3) & near) | ((trunk + arm > 0.8) & near)) & (V[:, 0] < np.where(V[:, 1] > 1.16, -0.085, 0.04))
    F = F[on[F].all(1)]
    ids, back = np.unique(F, return_inverse=True)
    F, N = back.reshape(-1, 4), normals(V, tris(b['F'][(b['F'] < 13380).all(1)]))[ids]
    P = V[ids] - N * 0.0030
    uv = np.stack([UNDER[0][0] + 0.02 + 2.2 * (P[:, 2] - P[:, 2].min()).clip(0, 0.32), UNDER[0][1] + 0.005 + 0.10 * (1.43 - P[:, 1]).clip(0, 0.4)], 1)
    print('LINING', len(F), 'squares')
    p = Piece(P, np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]), uv, N, b['W'][ids].astype(float))
    # its name says what it is: skin of the arm and the shoulder may lie over it, and 20 mm in from its free edge (check-person.py)
    p.kind[:] = TABBY
    return p


###############
# the ring
###############
def ring(b: dict, J: dict, hand: np.ndarray) -> Piece:
    """A plain gold hoop on the fourth finger, a little thicker over its back, where it is beaten flat and has a sign cut in."""
    a, c = J['finger4-1.R'], J['finger4-2.R']
    way = unit(c - a)
    mid = a + (c - a) * 0.52
    V = b['V'][:13380][hand[:13380] > 0.5]
    own = np.linalg.norm(V - mid - ((V - mid) @ way)[:, None] * way, axis=1)
    # not the fingers beside it
    for f in (3, 5):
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
    ids = np.arange(len(P)).reshape(len(rows), -1)
    a, c, d, e = ids[:-1, :-1].ravel(), ids[:-1, 1:].ravel(), ids[1:, 1:].ravel(), ids[1:, :-1].ravel()
    T = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, e], 1)])
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (f @ back).sum() < 0:
        T = T[:, ::-1]
    uv = np.concatenate([np.stack([GOLD[0][0] + 0.10 + np.cos(k) * r * 2, GOLD[0][1] + 0.02 + np.sin(k) * r * 2], 1) for r, _ in rows])
    p = joined([hoop, Piece(P, T, uv)])
    p.kind[:] = BRONZE
    return p


###############
# called by shape.py
###############
def pieces(b: dict, J: dict, share, X: np.ndarray, Q: np.ndarray, folder: str, size: float) -> dict:
    """Shoes where shape.py has put sandals, the under-tunic and the ring."""
    names, V, F = [str(n) for n in b['names']], b['V'], b['F']
    row = np.eye(len(names))
    skin_, out, N = np.arange(len(V)) < 13380, {}, normals(V, tris(F))
    for k, s in enumerate('LR'):
        p = shoes.shoe(V, F, N, skin_ & (share('foot.' + s, 'shin.' + s) > 0.5) & (V[:, 1] < 0.25), row[names.index('foot.' + s)], k + 21)
        p.uv[:, 1] += DROP
        out['sandal' + s] = p
    gold = ring(b, J, share('hand.R'))
    gold.W = np.tile(row[names.index('hand.R')], (len(gold.V), 1))
    return {**out, 'lining': lining(b, J, share), 'ring': gold}


###############
# his skin
###############
def photographed(R: np.ndarray, on: np.ndarray) -> np.ndarray:
    """Pores and fine lines of the photographs of a man of middle age and an old one (MakeHuman's) at each spot of the face that is on: how much lighter or darker than round it."""
    import skin as sheets
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    b = np.load(next(a for a in sys.argv if a.endswith('body.npz')))
    img = sheets.mixed(next(a for a in sys.argv if a.rstrip('/').endswith('skins')), {'skin': [['middleage_caucasian_male', 0.5], ['old_caucasian_male', 0.5]]})
    n, names = img.shape[0], [str(q) for q in b['names']]
    skull = b['W'][:, [names.index(q) for q in ('head', 'neck')]].sum(1)
    use = (b['F'] < 13380).all(1) & (skull[b['F']].min(1) > 0.3)
    m = sheets.landmarks(b['rest'])
    less = float(m['eye'][0] / 0.030 + (m['crown'][1] - m['eye'][1]) / 0.114) / 2
    uv, T, U = b['uv'] * [1, -1] + [0, 1], tris(b['F'][use]), tris(b['FT'][use])
    G, B = sheets.laid(uv[U].reshape(-1, 2), np.arange(len(T) * 3).reshape(-1, 3), n, n, 2.0)
    there = G >= 0
    P = (b['rest'][T[G[there]]] / less * B[there].reshape(-1, 3, 1)).sum(1)
    lum = np.where(there, img @ [0.3, 0.6, 0.1], 0)
    round_ = nd.gaussian_filter(lum, 5) / np.maximum(nd.gaussian_filter(there.astype(float), 5), 1e-3)
    fine = ((lum - round_) / np.maximum(round_, 0.1))[there]
    far, i = cKDTree(P).query(R[on], k=3)
    near = 1 / (far + 1e-5)
    out = np.zeros(len(R))
    out[on] = (fine[i] * near).sum(1) / near.sum(1) * (far[:, 0] < 0.004)
    print('PHOTOGRAPH', n, 'spots', int(on.sum()), 'of which near one', int((far[:, 0] < 0.004).sum()), 'spread', out[on].std().round(4))
    return out


def skin(R: np.ndarray, N: np.ndarray, W: np.ndarray, names: list, J: dict, here: np.ndarray) -> tuple:
    """Well fed and cared for: one tone, pink in cheeks, nose and ears, shaved this morning and nicked once, heavy lids in the cheek's own tone. Measures are a grown head's (skin.py)."""
    n = len(R)
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)  # noqa: E731
    cloud, fine, tiny = [grain(here.shape, q, seed=p)[here] for q, p in ((22, 571), (4, 572), (1.3, 573))]
    tint, dull, skull = np.ones((n, 3)), np.zeros(n), np.zeros(n)
    eye, x, y = J['eye.L'], np.abs(R[:, 0]), R[:, 1]
    face = share('head') * smooth(R[:, 2], eye[2] - 0.06, eye[2] - 0.03)
    oval = lambda cx, cy, rx, ry: np.exp(-(((x - eye[0] - cx) / rx) ** 2 + ((y - eye[1] - cy) / ry) ** 2) ** 2) * face  # noqa: E731
    ball = lambda cx, cy, rx, ry: np.exp(-(((x - cx) / rx) ** 2 + ((y - eye[1] - cy) / ry) ** 2)) * face  # noqa: E731
    mouth = np.mean([J[q][1] for q in J if q.startswith('oris')])
    lips = np.exp(-((R[:, 0] / 0.028) ** 2 + ((y - mouth) / 0.012) ** 2) ** 2) * face
    level = smooth(np.abs(y - eye[1] + 0.022), 0.045, 0.030) * share('head')
    out = x[level > 0.5].max()
    ear = np.c_[x, y, R[:, 2]][(level > 0.5) & (x > out - 0.010)].mean(0)
    # under hair skin.py has painted the scalp dark, and that stays; the line is person.json's
    bald = 1 - hairs.scalp(R[:, 0], y, R[:, 2], dict(eye=eye, ear=ear), 0.015) * share('head')
    laid = np.tile(rgb('#cfa188'), (n, 1)) * (1 + 0.02 * cloud + 0.02 * fine)[:, None]
    much = (0.30 * share('neck', 'hand.L', 'hand.R', 'forearm.L', 'forearm.R') + (0.30 + 0.22 * face) * share('head')) * (1 - lips) * bald

    def over(hue: str, w: np.ndarray) -> None:
        """Another colour over what is laid already."""
        nonlocal laid, much
        rest = much * (1 - w)
        laid = (laid * rest[:, None] + rgb(hue) * (1 + 0.03 * fine)[:, None] * w[:, None]) / np.maximum(rest + w, 1e-9)[:, None]
        much = rest + w
    # the light in the sockets is thrown back by skin and comes out orange: cooler paint there (people/chat-a)
    for up, r, hue, most in ((0.0150, (0.0246, 0.0118), '#c29a8e', 0.85), (0.0070, (0.0226, 0.0068), '#ae9490', 0.85), (-0.0080, (0.0200, 0.0050), '#bb9086', 0.60)):
        over(hue, most * oval(0.0, up, *r))
    # the beard under the skin, shaved this morning
    low = share('head') * smooth(y, mouth + 0.016, mouth - 0.002) * smooth(R[:, 2], eye[2] - 0.085, eye[2] - 0.060)
    lip = np.exp(-((x / 0.026) ** 4 + ((y - mouth - 0.015) / 0.008) ** 4)) * face
    beard = np.maximum(low, lip) * (1 - lips)
    # nearly grey: what took the red alone away came out violet in the sky's light, and what took the blue alone, orange
    tint *= 1 - (beard * (0.13 + 0.035 * np.clip(tiny, -1.5, 1.5) + 0.02 * np.clip(cloud, -1, 1)))[:, None] * [1.0, 0.94, 0.84]
    some = (0.8 + 0.2 * smooth(cloud, -1, 1))[:, None]
    tint *= 1 - 0.45 * some * ball(0.044, -0.036, 0.022, 0.018)[:, None] * [0.0, 0.09, 0.10]
    # measured in his place: the brow came out paler and greyer than cheeks and chin
    tint *= 1 - (face * smooth(y, eye[1] + 0.012, eye[1] + 0.030))[:, None] * [0.0, 0.045, 0.085]
    tint *= 1 - 0.50 * some * ball(0.0, -0.038, 0.017, 0.017)[:, None] * [0.0, 0.11, 0.17]
    # skin.py keeps a whole oval round the ear free of hair: under dark hair the skull in it showed as a bald patch with a hard edge
    for side in (-1, 1):
        r = np.sqrt(((y - ear[1]) / 0.037) ** 2 + ((R[:, 2] - ear[2]) / 0.025) ** 2)
        mine = (np.sign(R[:, 0]) == side) & (share('head') > 0.5) & (x > ear[0] - 0.022)
        flat = lambda q: np.c_[np.ones(len(q)), q[:, 1] - ear[1], q[:, 2] - ear[2], (q[:, 1] - ear[1]) ** 2, (q[:, 2] - ear[2]) ** 2]  # noqa: E731
        ring = mine & (r > 1.05) & (r < 1.4) & (R[:, 2] < ear[2] + 0.020)
        bone = flat(R) @ np.linalg.lstsq(flat(R[ring]), x[ring], rcond=None)[0]
        skull = np.maximum(skull, mine * smooth(r, 1.25, 1.10) * smooth(x - bone, 0.0050, 0.0025))
    # beside the ear, where scalp() leaves nothing out
    skull *= hairs.scalp(np.full(n, 0.03), y, R[:, 2], dict(eye=eye, ear=ear), 0.015)
    print('SKULL round the ears', int((skull > 0.5).sum()), 'spots')
    over('#7a5a46', 0.95 * skull)
    # the bridge of the nose and the hollows beside it have the sky's light alone, and came out violet
    tint *= 1 - ball(0.014, -0.014, 0.024, 0.016)[:, None] * [-0.03, 0.01, 0.12]
    tint *= 1 - 0.45 * some * (level * smooth(x, out - 0.022, out - 0.010))[:, None] * [0.0, 0.14, 0.13]
    # forty-seven years: two lines across the forehead, and the fold from the wings of the nose past the corners of the mouth
    lines = np.zeros(n)
    for up, deep, wave in ((0.0310, 0.9, 0.0), (0.0425, 1.0, 1.7)):
        d = y - eye[1] - up + 2.0 * x ** 2 - 0.0016 * np.sin(R[:, 0] * 120 + wave) - 0.0008 * cloud
        lines = np.maximum(lines, deep * (0.6 * np.exp(-(d / 0.0010) ** 2) + 0.4 * np.exp(-(d / 0.0032) ** 2)) * smooth(x, 0.046, 0.024))
    t = np.clip((eye[1] - 0.038 - y) / (eye[1] - 0.038 - mouth + 0.014), 0, 1)
    d = x - 0.0195 - 0.0165 * t ** 0.8
    fold = (0.5 * np.exp(-(d / 0.0013) ** 2) + 0.5 * np.exp(-(d / 0.0042) ** 2)) * smooth(y, eye[1] - 0.034, eye[1] - 0.042) * smooth(y, mouth - 0.016, mouth - 0.004)
    lines = np.maximum(lines, fold) * face * (0.75 + 0.25 * smooth(cloud, -0.8, 0.8))
    tint *= (1 - 0.15 * lines)[:, None] ** [0.8, 1.0, 1.05]
    # the photograph's pores and lines, less where its own brows, lips and lids were
    clear = (1 - lips) * (1 - oval(0.0, 0.001, 0.021, 0.011)) * (1 - 0.7 * oval(0.002, 0.024, 0.030, 0.008))
    on = (share('head', 'neck') > 0.3) & (R[:, 2] > eye[2] - 0.11)
    old = photographed(R, on) * clear * bald * (1 - skull)
    pits = smooth(tiny, 0.7, 2.0) * (0.35 * face + 0.65 * np.clip(ball(0.0, -0.036, 0.020, 0.022) + ball(0.036, -0.032, 0.022, 0.020), 0, 1)) * clear
    more = 0.0021 * np.clip(old, -0.16, 0.10) - 0.00005 * pits - 0.00075 * lines
    tint *= (1 + 0.60 * np.clip(old, -0.16, 0.10) - 0.035 * pits)[:, None] ** [0.8, 1.0, 1.05]
    # grey at the temples: near.js greys all of the hair alike, so here it is the roots that are light
    temple = np.maximum(1 - bald, skull) * smooth(R[:, 2], ear[2] + 0.060, ear[2] + 0.030) * smooth(R[:, 2], ear[2] - 0.030, ear[2] - 0.005) * smooth(y, ear[1] + 0.055, ear[1] + 0.030)
    over('#a39a90', 0.75 * temple * (0.6 + 0.4 * smooth(tiny, -1, 1)))
    # the barber's nick, on the left side of his jaw
    nick = np.exp(-(((R[:, 0] - 0.034 - 0.3 * (y - mouth + 0.026)) / 0.0005) ** 2 + ((y - mouth + 0.026) / 0.0026) ** 2) ** 2) * face
    over('#8a4034', 0.6 * nick)
    return more, tint, laid * tint, much.clip(0, 0.92), dull


###############
# called by paint.py
###############
def place(at: tuple, size: tuple, x: np.ndarray, y: np.ndarray, k: float) -> tuple:
    """The sheet's rows and columns of a place, and metres along and down in it."""
    r = (slice(int(at[1] * k), int((at[1] + size[1]) * k)), slice(int(at[0] * k), int((at[0] + size[0]) * k)))
    return r, x[r] - at[0], y[r] - at[1]


def dyed(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> None:
    """His toga: cream wool, clean, and woven into its round edge and both its ends the purple that only who holds an office may wear."""
    room, at, h = float(s['room']), s['idm'], float(s['hm'])
    mx, my = (np.array(at.shape) - 1) * h
    r = (slice(0, math.ceil((my / room + 0.02) * k)), slice(0, math.ceil((mx / room + 0.02) * k)))
    a, b = (x[r] - 0.01) * room, (y[r] - 0.01) * room
    full = np.array([np.append(np.flatnonzero(np.diff(q) == 0), len(q) - 1)[0] for q in at]) * h
    low = np.interp(a, np.arange(len(at)) * h, full) - b
    slow, yarn, pick = grain(a.shape, 70, 26, seed=501), grain(a.shape, (0.9, 26), seed=502), grain(a.shape, (26, 0.9), seed=503)
    base = rgb('#bdb193') * (1 + 0.026 * slow + 0.008 * yarn + 0.007 * pick)[..., None]
    # the first end lies there smaller than it is
    x0, y0, long, deep = LAP
    lap = (a > x0 - 0.01) & (b > y0 - 0.01)
    edge = np.where(lap, np.minimum(y0 + deep - b, a - x0) / 0.58, np.minimum(np.minimum(low, a), mx - a))
    rib = 0.5 + 0.5 * np.cos(TAU * edge / 0.0032)
    purple = smooth(edge + 0.0006 * pick, EDGE + 0.0012, EDGE - 0.0012)
    dye = rgb('#5f1f3c') * (1 + 0.10 * slow + 0.07 * pick + 0.10 * (rib - 0.5))[..., None]
    rubbed = (0.08 + 0.14 * smooth(slow + 0.5 * yarn, 0.2, 1.8))[..., None]
    dye = dye * (1 - rubbed) + base * [0.80, 0.62, 0.66] * rubbed
    base = base * (1 - purple[..., None]) + dye * purple[..., None]
    rim = smooth(np.abs(np.minimum(edge, b) - 0.0030), 0.0036, 0.0020)
    base = base * (1 - 0.10 * rim)[..., None]
    dust = smooth(low, 0.10, 0.0) * smooth(a, 1.80, 1.45) * smooth(slow + 0.6 * pick, -0.5, 1.5) * ~lap
    base = base * (1 - 0.25 * dust[..., None]) + rgb('#94846a') * 0.25 * dust[..., None]
    col[r] = base
    high[r] = 0.0006 * rim + purple * (0.00010 + 0.00012 * rib) + 0.00005 * pick
    x1, y1 = SIDE, 2.530 + DROP
    f = (slice(int(y1 * k), int((2.558 + DROP) * k)), slice(int(x1 * k), None))
    col[f] = rgb('#5f1f3c')


def shod(col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> None:
    """His shoes' uppers: red-brown leather, rubbed for the day, cracked across the bend, a little dust at the seam."""
    x0, y0, w, h = shoes.UPPER
    r = (slice(int((y0 + DROP - 0.004) * k), int((y0 + DROP + h + 0.004) * k)), slice(int((x0 - 0.02) * k), int((x0 + w + 0.02) * k)))
    t, v = (x[r] - x0) / (w * 0.9), (y[r] - y0 - DROP) / h
    z = t.shape
    base = rgb('#4a2519') * (1 + 0.08 * grain(z, 1.1, seed=421) + 0.08 * grain(z, (4, 9), seed=422) + 0.10 * grain(z, 26, seed=423))[..., None]
    crack = np.exp(-(grain(z, (9, 1.5), seed=424) / 0.13) ** 2) * np.exp(-((t - 0.695) / 0.055) ** 2) * np.exp(-((v - 0.5) / 0.26) ** 2)
    scuff = np.clip(0.30 * smooth(t + 0.03 * grain(z, 5, seed=425), 0.88, 1.0) + 0.16 * smooth(grain(z, (1.2, 9), seed=426), 1.4, 2.3), 0, 0.8)[..., None]
    base = (base * (1 - scuff) + rgb('#7a4a32') * scuff) * (1 - 0.40 * crack[..., None])
    dust = (0.30 * smooth(np.abs(v - 0.5), 0.36, 0.50))[..., None]
    col[r] = base * (1 - dust) + rgb('#94846c') * dust
    high[r] = 0.00020 * grain(z, 1.1, seed=421) - 0.0006 * crack


def paint(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> tuple[np.ndarray, np.ndarray]:
    """All of it, over what paint.py has laid there."""
    dyed(s, col, high, x, y, k)
    shod(col, high, x, y, k)
    r, a, b = place(*UNDER, x, y, k)
    col[r] = rgb('#a29d92') * (1 + 0.04 * grain(a.shape, 2, seed=565))[..., None]
    r, a, b = place(*GOLD, x, y, k)
    col[r] = rgb('#b98f3f') * (1 + 0.05 * grain(a.shape, 1.5, seed=538))[..., None]
    high[r] = 0
    return col, high
