"""What the magistrate who looks on at the tavern table has that nobody else has (shape.py's first lines say how it is called): shoes in the place of sandals, a thin tunic under the tunic, and his skin.
Shoes are the muleteer's (people/mouth-a), the under-tunic is the poet's (people/speaker)."""
###############
# imports
###############
import sys

import hair as hairs
import numpy as np
import shoe as shoes
from paint import grain, rgb
from shape import DROP, HIDE, SIDE
from wear import Piece, normals, smooth, tris

###############
# places on the sheet, where others have a belt
###############
UNDER = ((SIDE + 0.02, 1.335 + DROP), (0.76, 0.050))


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
    # not as wool: shape.py would leave out his skin over it but for a ring at its edge, and check-person.py and check-skin.py would count that ring as skin come through
    p.kind[:] = HIDE
    return p


###############
# called by shape.py
###############
def pieces(b: dict, J: dict, share, X: np.ndarray, Q: np.ndarray, folder: str, size: float) -> dict:
    """Shoes where shape.py has put sandals, and the under-tunic."""
    names, V, F = [str(n) for n in b['names']], b['V'], b['F']
    row = np.eye(len(names))
    skin_, out, N = np.arange(len(V)) < 13380, {}, normals(V, tris(F))
    for k, s in enumerate('LR'):
        p = shoes.shoe(V, F, N, skin_ & (share('foot.' + s, 'shin.' + s) > 0.5) & (V[:, 1] < 0.25), row[names.index('foot.' + s)], k + 21)
        p.uv[:, 1] += DROP
        out['sandal' + s] = p
    return {**out, 'lining': lining(b, J, share)}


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
    tint, dull = np.ones((n, 3)), np.zeros(n)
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
    for up, r, hue, most in ((0.0150, (0.0246, 0.0118), '#c49a84', 0.75), (0.0070, (0.0226, 0.0068), '#b39483', 0.75), (-0.0080, (0.0200, 0.0050), '#bd9180', 0.50)):
        over(hue, most * oval(0.0, up, *r))
    # the beard under the skin, shaved this morning
    low = share('head') * smooth(y, mouth + 0.016, mouth - 0.002) * smooth(R[:, 2], eye[2] - 0.085, eye[2] - 0.060)
    lip = np.exp(-((x / 0.026) ** 4 + ((y - mouth - 0.015) / 0.008) ** 4)) * face
    beard = np.maximum(low, lip) * (1 - lips)
    tint *= 1 - 0.10 * (beard * (0.85 + 0.15 * smooth(tiny, -1, 1)))[:, None] * [1.0, 0.75, 0.45]
    some = (0.8 + 0.2 * smooth(cloud, -1, 1))[:, None]
    tint *= 1 - 0.45 * some * ball(0.044, -0.036, 0.022, 0.018)[:, None] * [0.0, 0.14, 0.22]
    tint *= 1 - 0.50 * some * ball(0.0, -0.038, 0.017, 0.017)[:, None] * [0.0, 0.11, 0.17]
    # the bridge of the nose and the hollows beside it have the sky's light alone, and came out violet
    tint *= 1 - ball(0.014, -0.014, 0.024, 0.016)[:, None] * [-0.03, 0.01, 0.12]
    tint *= 1 - 0.45 * some * (level * smooth(x, out - 0.022, out - 0.010))[:, None] * [0.0, 0.14, 0.13]
    # the photograph's pores and lines, less where its own brows, lips and lids were
    clear = (1 - lips) * (1 - oval(0.0, 0.001, 0.021, 0.011)) * (1 - 0.7 * oval(0.002, 0.024, 0.030, 0.008))
    on = (share('head', 'neck') > 0.3) & (R[:, 2] > eye[2] - 0.11)
    old = photographed(R, on) * clear * bald
    pits = smooth(tiny, 0.7, 2.0) * (0.35 * face + 0.65 * np.clip(ball(0.0, -0.036, 0.020, 0.022) + ball(0.036, -0.032, 0.022, 0.020), 0, 1)) * clear
    more = 0.0021 * np.clip(old, -0.16, 0.10) - 0.00005 * pits
    tint *= (1 + 0.60 * np.clip(old, -0.16, 0.10) - 0.035 * pits)[:, None] ** [0.8, 1.0, 1.05]
    # the barber's nick, on the left side of his jaw
    nick = np.exp(-(((R[:, 0] - 0.034 - 0.3 * (y - mouth + 0.026)) / 0.0005) ** 2 + ((y - mouth + 0.026) / 0.0026) ** 2) ** 2) * face
    over('#8a4034', 0.6 * nick)
    return more, tint, laid * tint, much.clip(0, 0.92), dull
