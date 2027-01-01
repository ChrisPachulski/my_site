"""What the poet has that nobody else has (shape.py's first lines say how it is called): a wreath of olive, closed shoes in the place of sandals, and the white of his toga,
which paint.py knows only in the old man's red. Shoes and their paint are the muleteer's (people/mouth-a), darker."""
###############
# imports
###############
import math
import sys

import numpy as np
import shoe as shoes
from paint import grain, rgb
from shape import DROP, HIDE, SIDE
from wear import TAU, Piece, joined, normals, rod, smooth, tris, unit

###############
# places on the sheet, where others have a belt
###############
# each leaf's upper side, one of four, and under it the same leaf from below
LEAF, EACH = (SIDE + 0.02, 1.165 + DROP), (0.190, 0.052)
UNDER = ((SIDE + 0.02, 1.335 + DROP), (0.76, 0.050))
TWIG = ((SIDE + 0.02, 1.300 + DROP), (0.76, 0.030))
Y = np.array([0, 1.0, 0])


###############
# the wreath
###############
def leaf(at: np.ndarray, way: np.ndarray, up: np.ndarray, size: tuple[float, float], bent: float, which: int) -> Piece:
    """One leaf of olive from its stalk: narrow, folded a little along its middle, bent back toward its tip; its two sides."""
    side = unit(np.cross(way, up))
    t = np.array([0.0, 0.10, 0.28, 0.50, 0.72, 0.90, 1.0])
    half = np.array([0.05, 0.42, 0.86, 1.0, 0.80, 0.36, 0.02]) * size[1] / 2
    a = bent * t
    line = at + size[0] * (np.outer(np.sin(a) / max(bent, 1e-3), way) + np.outer((np.cos(a) - 1) / max(bent, 1e-3), up))
    rows = np.stack([line + np.outer(g * half, side) + np.outer(np.abs(g) * half * 0.35, up) for g in (-1, 0, 1)], 1)
    ids = np.arange(len(t) * 3).reshape(-1, 3)
    i, j, k, m = ids[:-1, :-1].ravel(), ids[:-1, 1:].ravel(), ids[1:, 1:].ravel(), ids[1:, :-1].ravel()
    faces = np.concatenate([np.stack([i, j, k], 1), np.stack([i, k, m], 1)])
    f = np.cross(rows.reshape(-1, 3)[faces[:, 1]] - rows.reshape(-1, 3)[faces[:, 0]], rows.reshape(-1, 3)[faces[:, 2]] - rows.reshape(-1, 3)[faces[:, 0]])
    faces = faces if (f @ up).sum() > 0 else faces[:, ::-1]
    out = []
    for under in (0, 1):
        uv = np.stack([np.repeat(LEAF[0] + EACH[0] * (which + 0.04 + 0.92 * t), 3), LEAF[1] + EACH[1] * (under + 0.5) + np.stack([g * half for g in (-1, 0, 1)], 1).ravel() / size[1] * 0.040], 1)
        out.append(Piece(rows.reshape(-1, 3) - up * 0.0005 * under, faces[:, ::-1] if under else faces, uv))
    return joined(out)


def wreath(b: dict, head: np.ndarray) -> Piece:
    """Two twigs tied behind, that go round over the ears and end over the temples, their leaves in pairs; laid on the head at rest, and turned with it."""
    from skin import landmarks      # skin.py reads shape.py, so not before
    rest, V, q = b['rest'], b['V'], np.random.default_rng(63)
    m = landmarks(rest)
    eye, ear = m['eye'], m['ear']
    R = rest[:13380][(head[:13380] > 0.9) & (rest[:13380, 1] > eye[1] + 0.010)]
    R = R[~((np.abs(R[:, 0]) > ear[0] - 0.012) & (np.abs(R[:, 2] - ear[2]) < 0.03) & (R[:, 1] < ear[1] + 0.034))]
    hub = np.array([0, 0, (R[:, 2].max() + R[:, 2].min()) / 2])
    az, far = np.arctan2(R[:, 0], R[:, 2] - hub[2]), np.hypot(R[:, 0], R[:, 2] - hub[2])
    parts = []
    for g in (-1, 1):
        a = np.linspace(math.pi + 0.05, math.radians(30), 40)
        high = eye[1] + np.interp(a, [0.5, 0.9, 1.6, 2.5, 3.2], [0.074, 0.068, 0.056, 0.040, 0.034])
        r = np.array([far[(np.abs((az - g * p + math.pi) % TAU - math.pi) < 0.16) & (np.abs(R[:, 1] - h) < 0.012)].max() for p, h in zip(a, high)])
        r = np.convolve(np.pad(r, 4, 'edge'), np.ones(9) / 9, 'valid') + 0.0125 + 0.0012 * np.sin(a * 9 + g)
        line = np.stack([np.sin(a) * r * g, high + 0.0016 * np.sin(a * 7 + 2 * g), hub[2] + np.cos(a) * r], 1)
        parts.append(rod(line, np.linspace(0.0021, 0.0010, 40), *TWIG, 7))
        ahead = unit(np.gradient(line, axis=0))
        out = unit((line - hub) * [1, 0, 1])
        for n, s in enumerate(np.linspace(1.5, 38.5, 15)):
            i = int(s)
            for over in (-1, 1):
                small = 1 - 0.30 * (n / 14) ** 2
                lift, lean = math.radians(q.uniform(24, 50)) * over, math.radians(q.uniform(8, 26))
                way = unit(ahead[i] * math.cos(lift) + np.cross(out[i], ahead[i]) * math.sin(lift) * np.sign(np.cross(out[i], ahead[i])[1]) + out[i] * math.tan(lean))
                up = unit(out[i] - way * (out[i] @ way) + Y * 0.25 * over + q.normal(0, 0.16, 3))
                up = unit(up - way * (up @ way))
                parts.append(leaf(line[i] + out[i] * 0.0010, way, up, (q.uniform(0.042, 0.056) * small, q.uniform(0.0115, 0.0145) * small), q.uniform(0.1, 0.7), int(q.integers(0, 4))))
    p = joined(parts)
    on = head[:13380] > 0.97
    A, B = rest[:13380][on], V[:13380][on]
    u, d, w = np.linalg.svd((A - A.mean(0)).T @ (B - B.mean(0)))
    turn = (u @ np.diag([1, 1, np.linalg.det(u @ w)]) @ w)
    size = np.sqrt(((B - B.mean(0)) ** 2).sum() / ((A - A.mean(0)) ** 2).sum())
    print('WREATH', len(p.T), 'triangles, head', size.round(4), 'of its size at rest, off by', np.linalg.norm((A - A.mean(0)) @ turn * size + B.mean(0) - B, axis=1).max().round(5))
    p.V, p.N = (p.V - A.mean(0)) @ turn * size + B.mean(0), p.N @ turn
    p.kind[:] = HIDE
    return p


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
    """Shoes where shape.py has put sandals, and the wreath."""
    names, V, F = [str(n) for n in b['names']], b['V'], b['F']
    row = np.eye(len(names))
    skin_, out, N = np.arange(len(V)) < 13380, {}, normals(V, tris(F))
    for k, s in enumerate('LR'):
        p = shoes.shoe(V, F, N, skin_ & (share('foot.' + s, 'shin.' + s) > 0.5) & (V[:, 1] < 0.25), row[names.index('foot.' + s)], k + 9)
        p.uv[:, 1] += DROP
        out['sandal' + s] = p
    crown = wreath(b, share('head'))
    crown.W = np.tile(row[names.index('head')], (len(crown.V), 1))
    return {**out, 'wreath': crown, 'lining': lining(b, J, share)}


###############
# his skin
###############
def photographed(R: np.ndarray, on: np.ndarray) -> np.ndarray:
    """Pores and fine lines of the old man's photograph (MakeHuman's, which the man by the fountain has too) at each spot of the face that is on: how much lighter or darker than round it."""
    import skin as sheets
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    b = np.load(next(a for a in sys.argv if a.endswith('body.npz')))
    img = sheets.mixed(next(a for a in sys.argv if a.rstrip('/').endswith('skins')), {'skin': [['old_caucasian_male', 1.0]]})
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
    """Pale, for he lives indoors, and of one tone from brow to jaw, a little red in cheeks and nose; the old man's pores and lines; lids without the red of the photographs; ink on two fingers.
    Measures are a grown head's (skin.py)."""
    n = len(R)
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)  # noqa: E731
    cloud, fine, tiny = [grain(here.shape, q, seed=p)[here] for q, p in ((22, 471), (4, 472), (1.3, 473))]
    tint, dull = np.ones((n, 3)), np.zeros(n)
    eye, x, y = J['eye.L'], np.abs(R[:, 0]), R[:, 1]
    face = share('head') * smooth(R[:, 2], eye[2] - 0.06, eye[2] - 0.03)
    oval = lambda cx, cy, rx, ry: np.exp(-(((x - eye[0] - cx) / rx) ** 2 + ((y - eye[1] - cy) / ry) ** 2) ** 2) * face  # noqa: E731
    ball = lambda cx, cy, rx, ry: np.exp(-(((x - cx) / rx) ** 2 + ((y - eye[1] - cy) / ry) ** 2)) * face  # noqa: E731
    lips = np.exp(-((R[:, 0] / 0.030) ** 2 + ((y - eye[1] + 0.066) / 0.011) ** 2) ** 2) * face
    laid, much = np.tile(rgb('#cfa78f'), (n, 1)) * (1 + 0.02 * cloud + 0.02 * fine)[:, None], np.zeros(n)
    much = (0.32 * share('neck', 'hand.L', 'hand.R', 'forearm.L', 'forearm.R') + (0.32 + 0.28 * face) * share('head')) * (1 - lips)

    def over(hue: str, w: np.ndarray) -> None:
        """Another colour over what is laid already."""
        nonlocal laid, much
        rest = much * (1 - w)
        laid = (laid * rest[:, None] + rgb(hue) * (1 + 0.03 * fine)[:, None] * w[:, None]) / np.maximum(rest + w, 1e-9)[:, None]
        much = rest + w
    # the light in the sockets is thrown back by skin and comes out orange: cooler paint there, as the dealer has it (people/chat-a), in a paler man's tones
    for up, r, hue, most in ((0.0150, (0.0246, 0.0118), '#c9a48c', 0.80), (0.0070, (0.0226, 0.0068), '#b79d8a', 0.80), (-0.0080, (0.0200, 0.0050), '#c29c86', 0.55)):
        over(hue, most * oval(0.0, up, *r))
    # what looks down has the paving's light and comes out yellow, what looks up the sky's
    down = np.clip(-N[:, 1], -1, 1) * share('head', 'neck')
    tint *= 1 + down[:, None] * [-0.02, 0.01, 0.12]
    some = (0.8 + 0.2 * smooth(cloud, -1, 1))[:, None]
    tint *= 1 - 0.32 * some * ball(0.042, -0.034, 0.021, 0.017)[:, None] * [0.01, 0.14, 0.14]
    # the ears: what stands out furthest from his head at the height of eyes and nose
    level = smooth(np.abs(y - eye[1] + 0.022), 0.045, 0.030) * share('head')
    out = x[level > 0.5].max()
    ear = level * smooth(x, out - 0.022, out - 0.010)
    tint *= 1 - 0.45 * some * ear[:, None] * [0.0, 0.14, 0.13]
    # the nose, which has the sky's light in the porch and came out violet there
    tint *= 1 - 0.60 * some * ball(0.0, -0.038, 0.017, 0.017)[:, None] * [0.0, 0.10, 0.15]
    tint *= 1 - ball(0.0, -0.018, 0.013, 0.026)[:, None] * [-0.03, 0.01, 0.07]
    # measured in the porch: the brow came out paler and greyer than the cheeks, the jaw yellower
    tint *= 1 - (face * smooth(y, eye[1] + 0.012, eye[1] + 0.030))[:, None] * [0.0, 0.035, 0.065]
    tint *= 1 + (face * smooth(y, eye[1] - 0.070, eye[1] - 0.090))[:, None] * [0.0, -0.01, 0.03]
    # the photograph's pores and lines, less where its own brows, lips and lids were
    clear = (1 - lips) * (1 - oval(0.0, 0.001, 0.021, 0.011)) * (1 - 0.6 * oval(0.002, 0.024, 0.030, 0.008))
    on = (share('head', 'neck') > 0.3) & (R[:, 2] > eye[2] - 0.11)
    old = photographed(R, on) * clear
    pits = smooth(tiny, 0.7, 2.0) * (0.35 * face + 0.65 * np.clip(ball(0.0, -0.036, 0.020, 0.022) + ball(0.036, -0.032, 0.022, 0.020), 0, 1)) * clear
    more = 0.0019 * np.clip(old, -0.16, 0.10) - 0.00005 * pits
    tint *= (1 + 0.55 * np.clip(old, -0.16, 0.10) - 0.035 * pits)[:, None] ** [0.8, 1.0, 1.05]
    for f in ('1', '2'):
        d = np.linalg.norm(R - J[f'finger{f}-3.R'], axis=1)
        ink = 0.34 * smooth(d, 0.010, 0.003) * smooth(cloud + fine, -0.6, 0.8) * share('hand.R')
        laid, much = laid * (1 - smooth(ink, 0, 0.1)[:, None]) + rgb('#1d1a22') * smooth(ink, 0, 0.1)[:, None], np.maximum(much * (1 - smooth(ink, 0, 0.1)), ink)
    # paint under tint: what is laid over hides the tint too, so it is tinted as well
    return more, tint, laid * tint, much.clip(0, 0.92), dull


###############
# called by paint.py
###############
def place(at: tuple, size: tuple, x: np.ndarray, y: np.ndarray, k: float) -> tuple:
    """The sheet's rows and columns of a place, and metres along and down in it."""
    r = (slice(int(at[1] * k), int((at[1] + size[1]) * k)), slice(int(at[0] * k), int((at[0] + size[0]) * k)))
    return r, x[r] - at[0], y[r] - at[1]


def dyed(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> None:
    """His toga: the whitest wool there is, chalked for the day, and still the colour of wool in its folds; no purple. A fine cord woven along its edges; the road on its hem."""
    room, at, h = float(s['room']), s['idm'], float(s['hm'])
    mx, my = (np.array(at.shape) - 1) * h
    r = (slice(0, math.ceil((my / room + 0.02) * k)), slice(0, math.ceil((mx / room + 0.02) * k)))
    a, b = (x[r] - 0.01) * room, (y[r] - 0.01) * room
    full = np.array([np.append(np.flatnonzero(np.diff(q) == 0), len(q) - 1)[0] for q in at]) * h
    edge = np.minimum(np.interp(a, np.arange(len(at)) * h, full) - b, b)
    slow, yarn, pick = grain(a.shape, 70, 26, seed=401), grain(a.shape, (0.9, 26), seed=402), grain(a.shape, (26, 0.9), seed=403)
    base = rgb('#cdc6b6') * (1 + 0.022 * slow + 0.007 * yarn + 0.006 * pick)[..., None]
    chalk = 0.30 * smooth(slow + 0.4 * pick, -0.6, 1.2)[..., None]
    base = base * (1 - chalk) + rgb('#dcd8cd') * chalk
    rim = smooth(np.abs(edge - 0.0035), 0.0040, 0.0022)
    base = base * (1 - 0.10 * rim)[..., None]
    low = smooth(np.interp(a, np.arange(len(at)) * h, full) - b, 0.11, 0.0) * smooth(a, 1.95, 1.60) * smooth(slow + 0.6 * pick, -0.7, 1.3)
    base = base * (1 - 0.30 * low[..., None]) + rgb('#9c8c74') * 0.30 * low[..., None]
    col[r] = base
    high[r] = 0.0007 * rim * (0.7 + 0.3 * np.cos(TAU * (a + b) / 0.006)) + 0.00005 * pick
    x0, y0 = SIDE, 2.530 + DROP
    f = (slice(int(y0 * k), int((2.558 + DROP) * k)), slice(int(x0 * k), None))
    col[f] = rgb('#cdc6b6')


def shod(col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> None:
    """His shoes' uppers: dark leather, blacked and rubbed for the day, cracked across the bend, a little dust at the seam."""
    x0, y0, w, h = shoes.UPPER
    r = (slice(int((y0 + DROP - 0.004) * k), int((y0 + DROP + h + 0.004) * k)), slice(int((x0 - 0.02) * k), int((x0 + w + 0.02) * k)))
    t, v = (x[r] - x0) / (w * 0.9), (y[r] - y0 - DROP) / h
    z = t.shape
    base = rgb('#2f1d15') * (1 + 0.08 * grain(z, 1.1, seed=421) + 0.08 * grain(z, (4, 9), seed=422) + 0.10 * grain(z, 26, seed=423))[..., None]
    crack = np.exp(-(grain(z, (9, 1.5), seed=424) / 0.13) ** 2) * np.exp(-((t - 0.695) / 0.055) ** 2) * np.exp(-((v - 0.5) / 0.26) ** 2)
    scuff = np.clip(0.30 * smooth(t + 0.03 * grain(z, 5, seed=425), 0.88, 1.0) + 0.16 * smooth(grain(z, (1.2, 9), seed=426), 1.4, 2.3), 0, 0.8)[..., None]
    base = (base * (1 - scuff) + rgb('#5e4130') * scuff) * (1 - 0.40 * crack[..., None])
    dust = (0.30 * smooth(np.abs(v - 0.5), 0.36, 0.50))[..., None]
    col[r] = base * (1 - dust) + rgb('#94846c') * dust
    high[r] = 0.00020 * grain(z, 1.1, seed=421) - 0.0006 * crack


def leaves(col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> None:
    """Olive: dull dark green above with one pale rib, silver beneath; the third of the four has begun to dry from its tip."""
    for which in range(4):
        for under in (0, 1):
            r, a, b = place((LEAF[0] + EACH[0] * which, LEAF[1] + EACH[1] * under), EACH, x, y, k)
            t, v = a / EACH[0], (b - EACH[1] / 2) / 0.020
            cloud, tiny = grain(a.shape, 9, seed=440 + 2 * which + under), grain(a.shape, 1.0, seed=450 + 2 * which + under)
            c = rgb(('#8f9a7c', '#98a188', '#a09c7e', '#8a967a')[which] if under else ('#46552c', '#3d4d2a', '#5d6233', '#4d5f34')[which])
            c = c * (1 + 0.09 * cloud + 0.06 * tiny + (0.0 if under else 0.10 * np.sign(v)))[..., None]
            rib = smooth(np.abs(v), 0.13, 0.05)[..., None] * (1 - 0.6 * t[..., None])
            c = c * (1 - 0.65 * rib) + rgb('#a5a878') * 0.65 * rib
            dry = (0.75 * smooth(t + 0.05 * cloud, 0.72, 0.95) * (which == 2) + 0.30 * smooth(np.abs(v), 0.80, 1.0))[..., None]
            col[r], high[r] = c * (1 - dry) + rgb('#8a6a3c') * dry, 0.0003 * rib[..., 0] + 0.00005 * tiny
    r, a, b = place(*UNDER, x, y, k)
    col[r] = rgb('#a29d92') * (1 + 0.04 * grain(a.shape, 2, seed=465))[..., None]
    r, a, b = place(*TWIG, x, y, k)
    col[r] = rgb('#6a6148') * (1 + 0.14 * grain(a.shape, (1.2, 14), seed=460))[..., None]
    high[r] = 0.00015 * grain(a.shape, (1.2, 14), seed=460)


def paint(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> tuple[np.ndarray, np.ndarray]:
    """All of it, over what paint.py has laid there."""
    dyed(s, col, high, x, y, k)
    # the bars in the tunic's wool, which are a fleece's, are faint in a white one
    r = (slice(int(1.30 * k), None), slice(0, int((SIDE - 0.01) * k)))
    wool = rgb('#c3bcab')
    there = col[r].sum(-1, keepdims=True) > 0.01
    col[r] = np.where(there, wool + 0.45 * (col[r] - wool), col[r])
    shod(col, high, x, y, k)
    leaves(col, high, x, y, k)
    return col, high