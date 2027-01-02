"""The dealer's tunic pressed in under his mantle: where the two lay 4 mm apart, at his back and his left side, it came through the cloak in small pale spots as he moved.
python3.11 people/chat-a/tucked.py TUNIC.npz MANTLE.npz BODY.npz; the tunic is written over, and the mantle stays as it fell."""
###############
# imports
###############
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np
from scipy.spatial import cKDTree

###############
# how far, metres
###############
# so far behind the mantle it lies, and heeds it from so near
BEHIND, HEED = 0.016, 0.045
# never nearer to his skin
SKIN = 0.005
ROUNDS = 8
# at most so much in all, and only from his hips up: lower down both hang free
MOST, LOW = 0.030, (0.80, 0.92)


###############
# pressed in
###############
def surface(body: str) -> tuple[np.ndarray, np.ndarray]:
    """His skin's corners, and which way each looks."""
    b = np.load(body)
    V, F = b['V'][:13380], b['F'][(b['F'] < 13380).all(1)]
    n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    N = np.stack([sum(np.bincount(F[:, k], n[:, c], len(V)) for k in range(4)) for c in range(3)], 1)
    return V, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def tucked(tunic: str, mantle: str, body: str) -> None:
    """Goes in by as much as it lacks, and its neighbours with it, so that no step is seen at the mantle's edge."""
    t, M = dict(np.load(tunic)), np.load(mantle)
    M = M['X'][M['ids'].ravel()]
    V, N = surface(body)
    skin, tree, mid, was = cKDTree(V), cKDTree(M), float(np.median(M[:, 2])), t['X'].copy()
    a, b = np.concatenate([t['quads'][:, [k, (k + 1) % 4]] for k in range(4)]).T
    many = np.maximum(np.bincount(a, minlength=len(was)) + np.bincount(b, minlength=len(was)), 1)
    X = was.copy()
    high = np.clip((was[:, 1] - LOW[0]) / (LOW[1] - LOW[0]), 0, 1)
    for _ in range(ROUNDS):
        far, i = tree.query(X, k=6)
        way = (X - [0, 0, mid]) * [1, 0, 1]
        way /= np.linalg.norm(way, axis=1, keepdims=True) + 1e-12
        out = ((X[:, None] - M[i]) * way[:, None]).sum(-1) + BEHIND
        # what lies well outside the mantle is not under it: his right side and his breast
        go = np.where((far < HEED) & (out < 2.5 * BEHIND), np.maximum(out, 0), 0).max(1)
        for _ in range(4):
            go = np.maximum(go, 0.85 * (np.bincount(a, go[b], len(go)) + np.bincount(b, go[a], len(go))) / many)
        X = X - way * (go * high)[:, None]
        gone = np.linalg.norm(X - was, axis=1)
        X = was + (X - was) * np.minimum(1, MOST / np.maximum(gone, 1e-9))[:, None]
        far, i = skin.query(X)
        low = np.maximum(SKIN - ((X - V[i]) * N[i]).sum(1), 0) * (far < 0.10) * (np.linalg.norm(X - was, axis=1) > 0.0005)
        X = X + N[i] * low[:, None]
    gone = np.linalg.norm(X - was, axis=1)
    print('TUNIC tucked under the mantle', int((gone > 0.001).sum()), 'corners of', len(was), 'at most', gone.max().round(3))
    t['X'], t['act'] = X, t['act'] + X - was
    np.savez_compressed(tunic, **t)


###############
# run
###############
tucked(*sys.argv[1:])
