"""What lies under the fallen toga. The tunic is pressed in, for its hem stood out through the toga behind, and stays whole:
at his left, where the toga's edge is lifted over the arm, one sees in to it. The toga's first end is pressed in behind the rest,
and what is thrown over the shoulder is let out over the strip the toga begins with; the first end finds its own place on the sheet, where paint.py looks up how much sky it sees.
python3.11 people/speaker/under.py -- TOGA.npz, then -- TUNIC.npz TOGA.npz BODY.npz; the tunic and the toga are written over."""
###############
# imports
###############
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np
from scipy.spatial import cKDTree

###############
# how far
###############
# the tunic heeds the toga from so near, metres
UNDER = 0.040
# and never goes nearer to his skin
SKIN = 0.004
# with his arm up it stays so far off it, for shape.py evens that shape out
CLEAR = 0.010
# a pleat's inner side lies so far under the cloth over it, metres, found in so many rounds
LAYER, ROUNDS = 0.004, 5
# the strip the toga begins with, and what is thrown over it, in its rows
BEGUN, THROWN = 46, 200
# how high over the ground that stops, and where it is whole: below his elbow both hang free
LOW = (0.98, 1.10)
# the strip's first edge: what is further before the arm's joint than the first is drawn back to at most so much more, metres
DRAWN = (0.015, 0.030)
# so near the line of his forearm it is let be, and so far from it moved in full, metres
ARM = (0.065, 0.120)
# the lifted right forearm has so much room before the band, metres
ROOM = 0.008
# the first end lies so far behind the toga, and heeds it from so near, metres
BEHIND, HEED = 0.008, 0.045


###############
# pressed in
###############
def outward(P: np.ndarray, X: np.ndarray, tree: cKDTree, mid: float, near: float) -> tuple[np.ndarray, np.ndarray]:
    """Which way is out from him at P, and how far P must go in to lie BEHIND the cloth X that is nearer than near."""
    far, i = tree.query(P, k=6)
    way = (P - [0, 0, mid]) * [1, 0, 1]
    way = way / np.linalg.norm(way, axis=-1, keepdims=True)
    out = ((P[..., None, :] - X[i]) * way[..., None, :]).sum(-1) + BEHIND
    return way, np.where(far < near, np.maximum(out, 0), 0).max(-1)


def surface(body: str, lifted: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """His skin's corners, and which way each looks; lifted: with his arm up."""
    b = np.load(body)
    V, F = b['V'][:13380], b['F'][(b['F'] < 13380).all(1)]
    if lifted:
        V = np.einsum('ij,jkl,il->ik', b['W'][:13380], b['act'], np.c_[V, np.ones(len(V))])[:, :3]
    n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    N = np.stack([sum(np.bincount(F[:, k], n[:, c], len(V)) for k in range(4)) for c in range(3)], 1)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return V, N


def layered(P: np.ndarray, rest: np.ndarray, quads: np.ndarray, V: np.ndarray, N: np.ndarray, skin: cKDTree) -> np.ndarray:
    """A pleat's inner side, which looks at him, lies under the cloth over it that looks out: with his arm up it had come through that in grey spots."""
    a, b = np.concatenate([quads[:, [k, (k + 1) % 4]] for k in range(4)]).T
    many = np.maximum(np.bincount(a, minlength=len(P)) + np.bincount(b, minlength=len(P)), 1)
    P, was = P.copy(), P
    # his right breast, shoulder and sleeve; the neckline is not touched
    here = (P[:, 0] < -0.09) & (P[:, 1] > 1.20)
    for _ in range(ROUNDS):
        n = np.cross(P[quads[:, 2]] - P[quads[:, 0]], P[quads[:, 3]] - P[quads[:, 1]])
        n = np.stack([sum(np.bincount(quads[:, k], n[:, c], len(P)) for k in range(4)) for c in range(3)], 1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        i = skin.query(P)[1]
        out, looks = N[i], (n * N[i]).sum(1)
        inner, outer = np.flatnonzero(here & (looks < -0.15)), np.flatnonzero(here & (looks > 0.15))
        far, j = cKDTree(P[outer]).query(P[inner], k=12, distance_upper_bound=0.014)
        there = np.isfinite(far)
        j = outer[np.where(there, j, 0)]
        # another layer, and not the same one round the bend
        there &= np.linalg.norm(rest[j] - rest[inner][:, None], axis=2) > 0.025
        over = ((P[inner][:, None] - P[j]) * out[inner][:, None]).sum(2) + LAYER
        over = np.where(there & (over < 2.5 * LAYER), np.maximum(over, 0), 0)
        room = np.maximum(((P[inner] - V[i[inner]]) * out[inner]).sum(1) - SKIN, 0)
        down, up = np.zeros(len(P)), np.zeros(len(P))
        down[inner] = np.minimum(over.max(1), room)
        # where he leaves no room under it, the cloth over it goes out instead
        np.maximum.at(up, j.ravel(), np.maximum(over - room[:, None], 0).ravel())
        for _ in range(3):
            down = np.maximum(down, 0.7 * (np.bincount(a, down[b], len(P)) + np.bincount(b, down[a], len(P))) / many)
            up = np.maximum(up, 0.8 * (np.bincount(a, up[b], len(P)) + np.bincount(b, up[a], len(P))) / many)
        P = P + out * (np.where(looks > 0.15, up, 0) - np.where(looks < 0.15, down, 0))[:, None]
    gone = np.linalg.norm(P - was, axis=1)
    print('TUNIC pleats with the arm up laid in order', int((gone > 0.001).sum()), 'corners, at most', gone.max().round(3))
    return P


def pressed(tunic: str, toga: str, body: str) -> None:
    """The tunic in under the toga, but for the toga's own edge, beside which it is seen."""
    t, over = dict(np.load(tunic)), np.load(toga)
    X = over['X'][over['true'][4:-4, 4:-4].ravel()]
    tree, mid = cKDTree(X), float(np.median(X[:, 2]))
    a, b = np.concatenate([t['quads'][:, [k, (k + 1) % 4]] for k in range(4)]).T
    many = np.bincount(a, minlength=len(t['X'])) + np.bincount(b, minlength=len(t['X']))
    was = t['X'].copy()
    for _ in range(8):
        way, go = outward(t['X'], X, tree, mid, UNDER)
        for _ in range(6):
            sum_ = np.bincount(a, go[b], len(go)) + np.bincount(b, go[a], len(go))
            go = np.maximum(go, 0.9 * sum_ / np.maximum(many, 1))
        t['X'] = t['X'] - way * go[:, None]
    V, N = surface(body)
    skin, back = cKDTree(V), np.zeros(len(t['X']), bool)
    # at the neckline too, pressed or not: behind his right shoulder a spot of skin came through it
    b_ = np.load(body)
    neck = b_['J'][[str(n) for n in b_['jnames']].index('neck01')]
    collar = np.linalg.norm(t['X'] - neck, axis=1) < 0.16
    for _ in range(4):
        far, i = skin.query(t['X'])
        out = np.where(far < 0.10, np.maximum(SKIN - ((t['X'] - V[i]) * N[i]).sum(1), 0), 0) * ((np.linalg.norm(t['X'] - was, axis=1) > 0.0005) | collar)
        t['X'] = t['X'] + N[i] * out[:, None]
        back |= out > 0.0005
    print('TUNIC let out again to his skin', int(back.sum()), 'corners')
    print('TUNIC pressed in', int((np.linalg.norm(t['X'] - was, axis=1) > 0.001).sum()), 'corners, at most', np.linalg.norm(t['X'] - was, axis=1).max().round(3))
    # as he lifts his arm it has a second shape: pressed in as much, and under the toga it stays where it is
    k = np.clip((cKDTree(X).query(t['X'])[0] - 0.010) / 0.040, 0, 1)
    t['act'] = t['X'] + (t['act'] - was) * (k * k * (3 - 2 * k))[:, None]
    V, N = surface(body, lifted=True)
    skin, moves, back = cKDTree(V), np.linalg.norm(t['act'] - t['X'], axis=1) > 0.004, np.zeros(len(t['X']))
    for _ in range(6):
        far, i = skin.query(t['act'])
        go = np.where((far < 0.06) & moves, np.maximum(CLEAR - ((t['act'] - V[i]) * N[i]).sum(1), 0), 0)
        for _ in range(3):
            go = np.maximum(go, 0.9 * (np.bincount(a, go[b], len(go)) + np.bincount(b, go[a], len(go))) / np.maximum(many, 1)) * moves
        t['act'] = t['act'] + N[i] * go[:, None]
        back = np.maximum(back, go)
    t['act'] = layered(t['act'], t['rest'], t['quads'], V, N, skin)
    print('TUNIC with the arm up let out', int((back > 0.001).sum()), 'corners, at most', back.max().round(3))
    np.savez_compressed(tunic, **t)


def eased(go: np.ndarray, rounds: int) -> np.ndarray:
    """A push spread to its neighbours on the piece, and nowhere less than it was."""
    out = go
    for _ in range(rounds):
        p = np.pad(out, 1, 'edge')
        out = np.maximum(go, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
    return out


def eased_step(x: np.ndarray, a: float, b: float) -> np.ndarray:
    """0 at a, 1 at b, even between."""
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def over_begun(toga: str, body: str | None = None) -> None:
    """What is thrown over the shoulder goes out over the strip the toga begins with, which it had gone through: under the strip there is his arm, outside it nothing.
    With his body: on top of the shoulder it goes up and not out, and the strip's first edge, which lay on his breast beside the throw, is drawn back under it."""
    t = dict(np.load(toga))
    joint = None
    if body:
        b = np.load(body)
        joint = b['J'][[str(n) for n in b['jnames']].index('upperarm01.L')]
        first = t['true'][:BEGUN].ravel()
        P = t['X'][first]
        ahead = np.maximum(P[:, 2] - joint[2] - DRAWN[0], 0)
        t['X'][first, 2] -= (ahead - DRAWN[1] * np.tanh(ahead / DRAWN[1])) * eased_step(P[:, 1], joint[1] - 0.30, joint[1] - 0.05)
    grid, strip = t['true'][THROWN:], t['X'][t['true'][:BEGUN].ravel()]
    tree, mid = cKDTree(strip), float(np.median(t['X'][t['true'], 2]))
    P = t['X'][grid].copy()
    was = P.copy()
    fade = np.clip((was[..., 1] - LOW[0]) / (LOW[1] - LOW[0]), 0, 1)
    if body:
        # wrist.py has laid it over the forearm: near that nothing moves, or the arm would come through again
        names = [str(n) for n in b['jnames']]
        a, c = [b['J'][names.index(n)] for n in ('lowerarm01.L', 'wrist.L')]
        k = np.clip(((was - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1)[..., None]
        fade = fade * eased_step(np.linalg.norm(was - a - k * (c - a), axis=-1), *ARM)
    for _ in range(5):
        far, i = tree.query(P, k=6)
        way = (P - [0, 0, mid]) * [1, 0, 1]
        way = way / np.linalg.norm(way, axis=-1, keepdims=True)
        if joint is not None:
            k = eased_step(P[..., 1], joint[1] - 0.08, joint[1] + 0.03)[..., None]
            way = way * (1 - k) + np.array([0, 1.0, 0]) * k
            way = way / np.linalg.norm(way, axis=-1, keepdims=True)
        out = ((strip[i] - P[..., None, :]) * way[..., None, :]).sum(-1) + BEHIND
        go = np.where(far < UNDER, np.maximum(out, 0), 0).max(-1)
        P = P + way * (eased(go, 12) * fade)[..., None]
    gone = np.linalg.norm(P - was, axis=-1)
    print('THROWN let out', int((gone > 0.001).sum()), 'of', gone.size, 'corners, at most', gone.max().round(3))
    t['X'][grid] = P
    if body:
        cleared(t, body)
    np.savez_compressed(toga, **t)


def cleared(t: dict, body: str) -> None:
    """The band makes room for his right arm as he lifts it: what lies in it then goes out of it by the shortest way, and its neighbours with it."""
    b, grid = np.load(body), t['true']
    names = [str(n) for n in b['names']]
    V, N = surface(body, lifted=True)
    arm = b['W'][:13380][:, [names.index(n) for n in ('forearm.R', 'hand.R')]].sum(1) > 0.5
    tree, n, P = cKDTree(V[arm]), N[arm], t['X'][grid].copy()
    was = P.copy()
    for _ in range(6):
        far, i = tree.query(P)
        go = np.where(far < 0.05, np.maximum(ROOM - ((P - V[arm][i]) * n[i]).sum(-1), 0), 0)
        go[far > 0.05] = 0
        go = np.stack([eased(np.maximum(go * n[i][..., c] * s, 0), 8) * s for c in range(3) for s in (1, -1)], -1)
        P = P + go[..., ::2] + go[..., 1::2]
    gone = np.linalg.norm(P - was, axis=-1)
    print('BAND makes room for the lifted arm', int((gone > 0.001).sum()), 'corners, at most', gone.max().round(3))
    t['X'][grid] = P


def tucked(toga: str) -> None:
    """Presses the first end in behind the toga, and tells paint.py where on the sheet it lies."""
    t = dict(np.load(toga))
    n, h, rest = t['true'].size, float(t['h']), t['rest'][:, :2]
    lap = np.arange(n, len(rest))
    deep = int((np.diff(rest[lap, 0]) == 0).argmin()) + 1
    grid = lap.reshape(-1, deep)
    mid = float(np.median(t['X'][:n, 2]))
    tree = cKDTree(t['X'][:n])
    P = t['X'][lap].reshape(*grid.shape, 3)
    moved = np.zeros(grid.shape)
    for _ in range(8):
        way, go = outward(P, t['X'][:n], tree, mid, HEED)
        go = eased(go, 12)
        P = P - way * go[..., None]
        moved += go
    print('FIRST END', grid.shape, 'pressed in', int((moved > 0.001).sum()), 'corners, at most', moved.max().round(3))
    X = t['X'].copy()
    X[lap] = P.reshape(-1, 3)
    at, small = rest[grid[0, 0]], (rest[grid[1, 0], 0] - rest[grid[0, 0], 0])
    ids = t['ids'].copy()
    a, b = [np.round((np.arange(m) * h - at[c]) / small).astype(int) for c, m in enumerate(ids.shape)]
    edge = round(0.02 / small)
    on_a, on_b = [np.flatnonzero((q > -edge) & (q < m + edge)) for q, m in zip((a, b), grid.shape)]
    ids[np.ix_(on_a, on_b)] = grid[np.ix_(np.clip(a[on_a], 0, grid.shape[0] - 1), np.clip(b[on_b], 0, grid.shape[1] - 1))]
    np.savez_compressed(toga, **{**t, 'X': X, 'ids': ids})


###############
# run
###############
where = sys.argv[sys.argv.index('--') + 1:]
# called with the toga alone, or with the toga and his body, before shoulder.py, the thrown part is let out; called with all three, after it, the rest is pressed in
if len(where) < 3:
    over_begun(*where)
else:
    pressed(*where)
    tucked(where[1])