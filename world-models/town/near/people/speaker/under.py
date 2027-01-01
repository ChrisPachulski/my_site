"""What lies under the fallen toga. The tunic it hides is taken off, for its hem stood out through the toga behind; its first end is pressed in behind the rest,
and finds its own place on the sheet, where paint.py looks up how much sky it sees.
python3.11 people/speaker/under.py -- TUNIC.npz TOGA.npz, both written over."""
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
# the tunic is kept so far down from the shoulder, metres along the cloth
SEEN = 0.64
# the first end lies so far behind the toga, and heeds it from so near, metres
BEHIND, HEED = 0.008, 0.045


###############
# cut, and pressed in
###############
def outward(P: np.ndarray, X: np.ndarray, tree: cKDTree, mid: float, near: float) -> tuple[np.ndarray, np.ndarray]:
    """Which way is out from him at P, and how far P must go in to lie BEHIND the cloth X that is nearer than near."""
    far, i = tree.query(P, k=6)
    way = (P - [0, 0, mid]) * [1, 0, 1]
    way = way / np.linalg.norm(way, axis=-1, keepdims=True)
    out = ((P[..., None, :] - X[i]) * way[..., None, :]).sum(-1) + BEHIND
    return way, np.where(far < near, np.maximum(out, 0), 0).max(-1)


def cut(tunic: str, toga: str) -> None:
    """Leaves out the squares below SEEN, and the corners that were only theirs; what is left goes in under the toga, but for the toga's own edge, beside which it is seen."""
    t, over = dict(np.load(tunic)), np.load(toga)
    X = over['X'][over['true'][4:-4, 4:-4].ravel()]
    tree, mid = cKDTree(X), float(np.median(X[:, 2]))
    a, b = np.concatenate([t['quads'][:, [k, (k + 1) % 4]] for k in range(4)]).T
    many = np.bincount(a, minlength=len(t['X'])) + np.bincount(b, minlength=len(t['X']))
    was = t['X'].copy()
    for _ in range(5):
        way, go = outward(t['X'], X, tree, mid, 0.022)
        for _ in range(6):
            sum_ = np.bincount(a, go[b], len(go)) + np.bincount(b, go[a], len(go))
            go = np.maximum(go, 0.9 * sum_ / np.maximum(many, 1))
        t['X'] = t['X'] - way * go[:, None]
    print('TUNIC pressed in', int((np.linalg.norm(t['X'] - was, axis=1) > 0.001).sum()), 'corners, at most', np.linalg.norm(t['X'] - was, axis=1).max().round(3))
    keep = (-t['rest'][t['quads']][..., 1] < SEEN).all(1)
    quads, n = t['quads'][keep], len(t['X'])
    used = np.unique(quads)
    new = np.full(n + 1, -1)
    new[used] = np.arange(len(used))
    pin = new[t['pin']]
    for k, a in t.items():
        if a.ndim and len(a) == n:
            t[k] = a[used]
    ids = new[t['ids']]
    ids = ids[:, :np.flatnonzero((ids >= 0).any((0, 2)))[-1] + 1]
    np.savez_compressed(tunic, **{**t, 'quads': new[quads], 'ids': ids, 'of': t['of'][keep], 'pin': pin[pin >= 0]})
    print('TUNIC squares', len(keep), 'kept', int(keep.sum()))


def eased(go: np.ndarray, rounds: int) -> np.ndarray:
    """A push spread to its neighbours on the piece, and nowhere less than it was."""
    out = go
    for _ in range(rounds):
        p = np.pad(out, 1, 'edge')
        out = np.maximum(go, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
    return out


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
cut(where[0], where[1])
tucked(where[1])
