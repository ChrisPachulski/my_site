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
def cut(tunic: str) -> None:
    """Leaves out the squares below SEEN, and the corners that were only theirs."""
    t = dict(np.load(tunic))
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
    mid = np.array([0.0, float(np.median(t['X'][:n, 2]))])
    tree = cKDTree(t['X'][:n])
    P = t['X'][lap].reshape(*grid.shape, 3)
    moved = np.zeros(grid.shape)
    for _ in range(8):
        far, i = tree.query(P, k=6)
        way = (P - [0, 0, mid[1]]) * [1, 0, 1]
        way = way / np.linalg.norm(way, axis=-1, keepdims=True)
        out = ((P[:, :, None] - t['X'][i]) * way[:, :, None]).sum(-1) + BEHIND
        go = eased(np.where(far < HEED, np.maximum(out, 0), 0).max(-1), 12)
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
cut(where[0])
tucked(where[1])
